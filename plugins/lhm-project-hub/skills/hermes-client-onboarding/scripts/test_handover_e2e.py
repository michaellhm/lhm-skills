import tempfile
import unittest
from pathlib import Path
from handover_email import classify
from handover_run import process
from handover_apply import apply

class Call:
    def __init__(self, value): self.value=value
    def execute(self): return self.value

class Drive:
    def __init__(self):
        self.rows={}
        self.bodies={}
        self.n=0
        for id,name,parent in [('kd','Knowledge',None),('wd','Workspace',None),('kp','20 Clients','kd'),('wp','Current Clients','wd')]:
            self.rows[id]=dict(id=id,name=name,mimeType='application/vnd.google-apps.folder',parents=[parent] if parent else [])
    def files(self): return self
    def get(self,fileId,**kw): return Call(self.rows[fileId])
    def list(self,q,**kw):
        import re
        parent=re.search("^'([^']+)'",q).group(1)
        name=re.search("name='([^']+)'",q).group(1)
        return Call({'files':[r for r in self.rows.values() if r['name']==name and r['parents']==[parent]]})
    def create(self,body,media_body=None,**kw):
        self.n+=1; id='new'+str(self.n)
        self.rows[id]=dict({'id':id,'mimeType':'text/markdown'},**body)
        if media_body: self.bodies[id]=media_body.getbytes(0,media_body.size())
        return Call({'id':id})
    def get_media(self,fileId,**kw): return Call(self.bodies[fileId])

class EndToEnd(unittest.TestCase):
    def test_message_to_two_roots_and_repeat(self):
        with tempfile.TemporaryDirectory() as td:
            template=Path(td)/'prompt.md';template.write_text('Ask one question at a time.')
            cfg=dict(mode='apply',apply_authorized=True,root_binding_verified=True,state_dir=td,knowledge_clients_parent_id='kp',current_clients_parent_id='wp',knowledge_drive_id='kd',workspace_drive_id='wd',interview_template_path=str(template))
            registry={'qa':dict(name='QA Clinic',verified_identity=True,email_match_aliases=['QA Clinic'],interview_month='2026-12',verified_facts={'contact_name':{'value':'QA Contact','source':'fixture-message'},'reported_services':{'value':'Remedial massage','source':'fixture-message'}})}
            message=dict(sender='marlon@enzango.com',subject='New client website handover QA Clinic',body_text='Website onboarding',message_id='abcdef123456',thread_id='123456abcdef',raw_sha256='a'*64, authentication_results=['mx.google.com; dmarc=pass header.from=enzango.com'])
            event=classify(message,registry); drive=Drive()
            fn=lambda e,r,c: apply(e,r,c,service=drive)
            first=process([event],registry,cfg,fn)[0]
            self.assertTrue(any(b'QA Contact' in body and b'Remedial massage' in body for body in drive.bodies.values()))
            count=len(drive.rows)
            event['message_id']='abcdef654321'
            second=process([event],registry,cfg,fn)[0]
            self.assertEqual(first['status'],'applied')
            self.assertEqual(second['status'],'applied')
            self.assertEqual(count,len(drive.rows))
            self.assertNotEqual(first['knowledge_folder_id'],first['work_folder_id'])
            self.assertEqual(first['codex_project'],'manual_project_creation_required')
            # A readback failure leaves partial outputs discoverable; retry creates no aliases.
            fresh=Drive()
            original=fresh.get_media
            failure={'once':True}
            def interrupted(fileId,**kw):
                if failure['once']:
                    failure['once']=False
                    raise RuntimeError('injected readback failure')
                return original(fileId,**kw)
            fresh.get_media=interrupted
            with self.assertRaises(RuntimeError): apply(event,registry,cfg,service=fresh)
            resumed=apply(event,registry,cfg,service=fresh)
            resumed_count=len(fresh.rows)
            apply(event,registry,cfg,service=fresh)
            self.assertEqual(resumed_count,len(fresh.rows))
            self.assertEqual(resumed['status'],'applied')
            # Invalid template/month and wrong root ancestry cannot write.
            for bad in ({'interview_template_path':str(Path(td)/'absent')}, {'knowledge_drive_id':'wd'}):
                untouched=Drive()
                with self.assertRaises((ValueError,FileNotFoundError)): apply(event,registry,dict(cfg,**bad),service=untouched)
                self.assertEqual(untouched.n,0)
            saved_month=registry['qa']['interview_month']
            registry['qa']['interview_month']='not-a-month'
            untouched=Drive()
            with self.assertRaises(ValueError): apply(event,registry,cfg,service=untouched)
            self.assertEqual(untouched.n,0)
            registry['qa']['interview_month']=saved_month
            # Existing same-name file cannot masquerade as a folder.
            wrong=Drive()
            wrong.rows['collision']=dict(id='collision',name='QA Clinic',mimeType='text/markdown',parents=['kp'])
            with self.assertRaises(ValueError): apply(event,registry,cfg,service=wrong)
            self.assertEqual(wrong.n,0)
            # Different existing prompt content is preserved and reported as conflict.
            prompt_id=next(id for id,row in drive.rows.items() if row['name']=='meeting-coach-prompt.md')
            drive.bodies[prompt_id]=b'Operator edited prompt'
            with self.assertRaises(ValueError): apply(event,registry,cfg,service=drive)
            self.assertEqual(drive.bodies[prompt_id],b'Operator edited prompt')
            # Protected fixture ID cannot be bypassed by renaming the display name.
            protected=dict(event,client_id='preventive-plus')
            protected_registry={'preventive-plus':dict(registry['qa'],name='Alias Display')}
            self.assertEqual(apply(protected,protected_registry,cfg,service=drive)['status'],'read_only_fixture')
            message['sender']='attacker@example.com'
            self.assertIsNone(classify(message,registry))
            registry['qa']['read_only_fixture']=True
            self.assertEqual(fn(event,registry,cfg)['status'],'read_only_fixture')
            self.assertEqual(count,len(drive.rows))

if __name__=='__main__': unittest.main()
