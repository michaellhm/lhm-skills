"""Account-bound Composio driver behind the property facade; never expose directly."""
import json
import os
import re
import stat
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPRedirectHandler
from gsc_cloud_readonly import ReadOnlyGSC, SCOPE, QUERY, INSPECT

BASE = 'https://backend.composio.dev/api/v3.1'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('Composio credential redirects are forbidden')


class Transport:
    def __init__(self, secret_path, request=None, *, binding):
        self.binding = dict(binding)
        if set(self.binding) != {'account_id','auth_config_id','user_id','property_url'}:
            raise ValueError('Exact registry binding required')
        self.account_id = self.binding['account_id']
        self.auth_config_id = self.binding['auth_config_id']
        self.user_id = self.binding['user_id']
        if any(not re.fullmatch(r'[A-Za-z0-9_-]{1,180}',str(value)) for value in [self.account_id,self.auth_config_id,self.user_id]):
            raise ValueError('Invalid provider binding identifier')
        self.secret_path = Path(secret_path)
        self.request = request or self._request
        self.verified = False

    def _request(self, method, suffix, payload=None):
        fd=os.open(self.secret_path,os.O_RDONLY|os.O_NOFOLLOW)
        with os.fdopen(fd) as f:
            st=os.fstat(f.fileno())
            credential_dir=os.environ.get('CREDENTIALS_DIRECTORY')
            directory=self.secret_path.parent.stat()
            managed_credential=bool(
                credential_dir and self.secret_path.parent.resolve()==Path(credential_dir).resolve()
                and st.st_uid==0 and st.st_gid in {0,os.getegid()}
                and stat.S_IMODE(st.st_mode)==0o440
                and directory.st_uid in {0,os.geteuid()}
                and not directory.st_mode & 0o022)
            if (not stat.S_ISREG(st.st_mode) or st.st_size>4096 or st.st_nlink!=1
                    or (st.st_mode & 0o077 and not managed_credential)):
                raise ValueError('Owner-only file or protected systemd credential required')
            key=f.read().strip()
        if not key or '\n' in key:
            raise ValueError('Invalid bridge credential')
        req=Request(BASE+suffix,method=method,
                    data=json.dumps(payload).encode() if payload is not None else None,
                    headers={'x-api-key':key,'Content-Type':'application/json'})
        try:
            with build_opener(NoRedirect()).open(req,timeout=30) as response:
                raw=response.read(1048577)
                if len(raw)>1048576:raise ValueError('Oversized Composio response')
                return json.loads(raw)
        except HTTPError as exc:
            # Never include provider response bodies, request headers or secrets.
            raise RuntimeError('Composio request failed with HTTP '+str(exc.code)) from None

    def facade(self):
        account=self.request('GET','/connected_accounts/'+self.account_id)
        auth=self.request('GET','/auth_configs/'+self.auth_config_id)
        if (account.get('id') != self.account_id or account.get('status','').upper() != 'ACTIVE'
                or account.get('auth_config',{}).get('id') != self.auth_config_id):
            raise ValueError('Active account/auth-config binding differs')
        # Exact grant evidence is mandatory. Configured/requested scopes alone
        # do not prove what an existing Google token can access.
        val=account.get('state',{}).get('val',{})
        scopes=val.get('scope',val.get('scopes'))
        if isinstance(scopes,str):scopes=scopes.replace(',',' ').split()
        if not isinstance(scopes,list) or set(scopes)!={SCOPE}:
            raise ValueError('Granted read-only scope unavailable or broader than approved')
        configured=auth.get('credentials',{}).get('scopes')
        if isinstance(configured,str):configured=configured.replace(',',' ').split()
        if configured != [SCOPE]:
            raise ValueError('Configured scope differs from verified grant')
        allowed=auth.get('tool_access_config',{}).get('tools_available_for_execution')
        if not isinstance(allowed,list) or set(allowed)!={QUERY,INSPECT}:
            raise ValueError('Composio execution allowlist differs')
        self.verified=True
        return ReadOnlyGSC(self.execute,account_id=self.account_id,granted_scopes=scopes,scope_verified=True,property_url=self.binding['property_url'])

    def execute(self,tool,arguments,*,account_id):
        if not self.verified or account_id != self.account_id or tool not in {QUERY,INSPECT}:
            raise ValueError('Verified bounded transport required')
        result=self.request('POST','/tools/execute/'+tool,
                            {'connected_account_id':self.account_id,'user_id':self.user_id,'arguments':arguments})
        if result.get('successful') is not True:
            raise RuntimeError('Read-only GSC query failed; provider detail retained upstream')
        return result.get('data',{})
