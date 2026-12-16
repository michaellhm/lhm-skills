"""Shared bounded Google Drive provisioning/delivery; uses existing operator auth."""
import hashlib
import io

def metadata(service, file_id):
    value = service.files().get(fileId=file_id, supportsAllDrives=True, fields='id,name,mimeType,parents,trashed').execute()
    if value.get('trashed'): raise ValueError('Trashed destination')
    return value

def verify_parent(service, child, ancestor):
    seen = set()
    while child != ancestor:
        if child in seen: raise ValueError('Ancestry cycle')
        seen.add(child)
        parents = metadata(service, child).get('parents', [])
        if len(parents) != 1: raise ValueError('Unverified ancestry')
        child = parents[0]
    try:
        root = metadata(service, ancestor)
    except Exception:
        root = service.drives().get(driveId=ancestor, fields='id,name').execute()
        if root.get('id') != ancestor: raise ValueError('Wrong shared drive root')
        return
    if root['mimeType'] != 'application/vnd.google-apps.folder': raise ValueError('Root is not folder')

def exact(service, parent, name):
    if not name or '/' in name or name in ('.', '..'): raise ValueError('Unsafe name')
    escaped = name.replace('\\', '\\\\').replace("'", "\\'")
    response = service.files().list(q=f"'{parent}' in parents and trashed=false and name='{escaped}'", supportsAllDrives=True, includeItemsFromAllDrives=True, fields='files(id,name,mimeType,parents),nextPageToken,incompleteSearch', pageSize=1000).execute()
    if response.get('nextPageToken') or response.get('incompleteSearch'): raise ValueError('Incomplete exact search')
    rows = response.get('files', [])
    if len(rows) > 1: raise ValueError('Ambiguous exact destination')
    return rows[0] if rows else None

def folder(service, parent, name, ancestor):
    verify_parent(service, parent, ancestor)
    value = exact(service, parent, name)
    if not value:
        value = service.files().create(body={'name':name, 'mimeType':'application/vnd.google-apps.folder', 'parents':[parent]}, supportsAllDrives=True, fields='id').execute()
    observed = metadata(service, value['id'])
    if observed['name'] != name or observed.get('parents') != [parent] or observed['mimeType'] != 'application/vnd.google-apps.folder': raise ValueError('Folder readback mismatch')
    return observed

def deliver(service, parent, name, content, ancestor):
    verify_parent(service, parent, ancestor)
    value = exact(service, parent, name)
    action = 'already_existed'
    if not value:
        from googleapiclient.http import MediaIoBaseUpload
        value = service.files().create(body={'name':name, 'parents':[parent]}, media_body=MediaIoBaseUpload(io.BytesIO(content), mimetype='text/markdown', resumable=False), supportsAllDrives=True, fields='id').execute()
        action = 'created'
    observed = metadata(service, value['id'])
    body = service.files().get_media(fileId=value['id'], supportsAllDrives=True).execute()
    if observed['name'] != name or observed.get('parents') != [parent] or body != content: raise ValueError('Existing conflict or readback mismatch')
    digest = hashlib.sha256(body).hexdigest()
    return dict(artefact_state='delivered', file_id=value['id'], parent_folder_id=parent, file_name=name, source_byte_count=len(content), readback_byte_count=len(body), source_sha256=digest, readback_sha256=digest, action=action, url='https://drive.google.com/file/d/'+value['id']+'/view')
