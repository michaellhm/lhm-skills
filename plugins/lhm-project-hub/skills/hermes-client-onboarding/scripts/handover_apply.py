"""On-demand apply adapter. No scheduler, no client-facing Brain or Codex mutation."""
import fcntl
import importlib.util
import json
import hashlib
from pathlib import Path
import sys

SHARED = Path(__file__).resolve().parents[2] / 'drive-artifact-delivery/scripts'
sys.path.insert(0, str(SHARED))
from drive_delivery import folder, deliver, metadata

def apply(event, registry, config, service=None):
    client = registry.get(event.get('client_id'), {})
    name = client.get('name', '')
    if client.get('read_only_fixture') or event.get('client_id','').casefold().replace('_','-') == 'preventive-plus' or name.casefold() == 'preventive plus': return {'status':'read_only_fixture','steps':[]}
    if event.get('verified_sender') != 'marlon@enzango.com' or event.get('classification') != 'new-client-handover': return {'status':'ignored','steps':[]}
    if not client.get('verified_identity') or not name or not event.get('message_id') or not event.get('thread_id'): raise ValueError('Verified identity and source required')
    if '/' in name or name in ('.','..'): raise ValueError('Unsafe client name')
    import re
    month=client.get('interview_month')
    if not month or not re.fullmatch(r'\d{4}-\d{2}',month): raise ValueError('Verified interview month required')
    template=Path(config['interview_template_path']).read_text()
    facts=client.get('verified_facts', {})
    allowed={'website','contact_name','contact_email','phone','location','reported_services','reported_scope'}
    if not isinstance(facts,dict) or set(facts)-allowed: raise ValueError('Unapproved profile fields')
    fact_lines=[]
    for field, fact in facts.items():
        if not isinstance(fact,dict) or not isinstance(fact.get('value'),str) or not isinstance(fact.get('source'),str): raise ValueError('Sourced fact required')
        if any('\n' in fact[k] or len(fact[k])>1000 for k in ('value','source')): raise ValueError('Unsafe fact')
        fact_lines.append(field.replace('_',' ').title()+': '+fact['value']+' (source: '+fact['source']+')')
    facts_text='\n'.join(fact_lines)
    if not config.get('apply_authorized') or not config.get('root_binding_verified'): raise ValueError('Apply authorization and root binding required')
    kp, wp = config['knowledge_clients_parent_id'], config['current_clients_parent_id']
    if kp == wp: raise ValueError('Separate roots required')
    if service is None:
        spec = importlib.util.spec_from_file_location('existing_google', config.get('google_api_path','/opt/data/skills/productivity/google-workspace/scripts/google_api.py'))
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        service = module.build_service('drive','v3')
    for parent, expected in ((kp,'20 Clients'),(wp,'Current Clients')):
        if metadata(service,parent)['name'] != expected: raise ValueError('Wrong parent name')
    # Parent IDs and shared drive IDs must be registered out of band, never from mail.
    from drive_delivery import verify_parent
    verify_parent(service,kp,config['knowledge_drive_id'])
    verify_parent(service,wp,config['workspace_drive_id'])
    state = Path(config['state_dir']); state.mkdir(parents=True,exist_ok=True)
    key = hashlib.sha256(event['client_id'].encode()).hexdigest()
    with (state/(key+'.lock')).open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        def mapped(field,parent):
            if client.get(field):
                verify_parent(service,client[field],parent)
                if metadata(service,client[field])['mimeType'] != 'application/vnd.google-apps.folder': raise ValueError('Mapped client is not folder')
                return client[field]
            return folder(service,parent,name,parent)['id']
        knowledge = mapped('knowledge_folder_id',kp); work = mapped('work_folder_id',wp)
        receipts=[]
        source = 'Source handover message: '+event['message_id']+'; thread: '+event['thread_id']
        source += '\nWork folder: https://drive.google.com/drive/folders/'+work+'\n'+facts_text
        from drive_delivery import exact
        profile_names=[n for n in ('Profile.md','client_profile.md') if exact(service,knowledge,n)]
        if len(profile_names)>1: raise ValueError('Ambiguous canonical profile')
        profile_name=client.get('profile_filename') or (profile_names[0] if profile_names else 'Profile.md')
        overview_name=client.get('overview_filename') or metadata(service,knowledge)['name']+'.md'
        for field,label in (('overview_file_id','overview'),('profile_file_id','profile')):
            if client.get(field):
                registered=metadata(service,client[field])
                if registered.get('parents') != [knowledge]: raise ValueError('Registered knowledge parent mismatch')
                if label=='overview': overview_name=registered['name']
                else: profile_name=registered['name']
        # Existing knowledge always wins: do not overwrite or duplicate a canonical record.
        from drive_delivery import exact
        for filename, body in ((overview_name, '# '+name+'\n\n'+source+'\n\nFinance owner: Marlon. Commercial terms remain reported and unverified.\n'),(profile_name,'# '+name+' profile\n\n'+source+'\n\n> gap: Interview pending; services, staff, credentials and public wording require confirmation.\n')):
            existing=exact(service,knowledge,filename)
            if existing:
                observed=metadata(service,existing['id'])
                if observed.get('parents') != [knowledge]: raise ValueError('Knowledge parent mismatch')
                body=service.files().get_media(fileId=existing['id'],supportsAllDrives=True).execute()
                receipts.append({'step':'knowledge','action':'preserved_existing','file_id':existing['id'],'parent_folder_id':knowledge,'file_name':observed['name'],'readback_byte_count':len(body),'readback_sha256':hashlib.sha256(body).hexdigest()})
            else: receipts.append(deliver(service,knowledge,filename,body.encode(),kp))
        service_root=folder(service,work,'playbook-strategy-session',wp)['id']
        month=client.get('interview_month')
        import re
        if not month or not re.fullmatch(r'\d{4}-\d{2}',month): raise ValueError('Verified interview month required')
        month_root=folder(service,service_root,month,wp)['id']
        prompt=template
        prompt='# '+name+' website interview\n\n'+source+'\n\n'+prompt
        prior_prompt=exact(service,month_root,'meeting-coach-prompt.md')
        if prior_prompt:
            observed=metadata(service,prior_prompt['id'])
            if observed.get('parents') != [month_root]: raise ValueError('Prompt parent mismatch')
            body=service.files().get_media(fileId=prior_prompt['id'],supportsAllDrives=True).execute()
            if not body.decode('utf-8').startswith('# '+name+' website interview\n'): raise ValueError('Existing prompt identity conflict')
            receipts.append(deliver(service,month_root,'meeting-coach-prompt.md',body,wp))
        else:
            receipts.append(deliver(service,month_root,'meeting-coach-prompt.md',prompt.encode(),wp))
        result={'status':'applied','environment':config.get('environment','unlabelled'),'source_roots':{'knowledge':kp,'work':wp},'source_message':event['message_id'],'source_thread':event['thread_id'],'knowledge_folder_id':knowledge,'work_folder_id':work,'receipts':receipts,'codex_project':'manual_project_creation_required','codex_chat':'pending_verified_project_and_connector'}
        target=state/(key+'.json'); temp=state/(key+'.tmp');temp.write_text(json.dumps(result,indent=2));temp.replace(target)
        return result
