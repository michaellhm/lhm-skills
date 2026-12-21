"""Account-bound Composio driver behind the property facade; never expose directly."""
import json
import os
import stat
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPRedirectHandler
from gsc_cloud_readonly import ReadOnlyGSC, SCOPE, QUERY, INSPECT

ACCOUNT = 'ca_YGvxE2ji9qlM'
AUTH_CONFIG = 'ac_GfY6Jku4-0SK'
USER = 'pg-test-6e45232f-2c16-4e16-96ee-f8cf6ad981e7'
BASE = 'https://backend.composio.dev/api/v3.1'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('Composio credential redirects are forbidden')


class Transport:
    def __init__(self, secret_path, request=None):
        self.secret_path = Path(secret_path)
        self.request = request or self._request
        self.verified = False

    def _request(self, method, suffix, payload=None):
        fd=os.open(self.secret_path,os.O_RDONLY|os.O_NOFOLLOW)
        with os.fdopen(fd) as f:
            st=os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode) or st.st_mode & 0o077 or st.st_size > 4096:
                raise ValueError('Owner-only bounded credential file required')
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
        account=self.request('GET','/connected_accounts/'+ACCOUNT)
        auth=self.request('GET','/auth_configs/'+AUTH_CONFIG)
        if (account.get('id') != ACCOUNT or account.get('status','').upper() != 'ACTIVE'
                or account.get('auth_config',{}).get('id') != AUTH_CONFIG):
            raise ValueError('Active account/auth-config binding differs')
        # Exact grant evidence is mandatory. Configured/requested scopes alone
        # do not prove what an existing Google token can access.
        val=account.get('state',{}).get('val',{})
        scopes=val.get('scope',val.get('scopes'))
        if isinstance(scopes,str):scopes=scopes.replace(',',' ').split()
        if not isinstance(scopes,list) or set(scopes)!={SCOPE}:
            raise ValueError('Granted read-only scope unavailable or broader than approved')
        configured=auth.get('scopes')
        if isinstance(configured,str):configured=configured.replace(',',' ').split()
        if configured != [SCOPE]:
            raise ValueError('Configured scope differs from verified grant')
        self.verified=True
        return ReadOnlyGSC(self.execute,account_id=ACCOUNT,granted_scopes=scopes,scope_verified=True)

    def execute(self,tool,arguments,*,account_id):
        if not self.verified or account_id != ACCOUNT or tool not in {QUERY,INSPECT}:
            raise ValueError('Verified bounded transport required')
        result=self.request('POST','/tools/execute/'+tool,
                            {'connected_account_id':ACCOUNT,'user_id':USER,'arguments':arguments})
        if result.get('successful') is not True:
            raise RuntimeError('Read-only GSC query failed; provider detail retained upstream')
        return result.get('data',{})
