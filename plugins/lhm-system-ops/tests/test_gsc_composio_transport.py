import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'assets/task-router'))
import gsc_composio_transport as m

ACCOUNT='ca_test'
AUTH_CONFIG='ac_test'
BINDING={'account_id':ACCOUNT,'auth_config_id':AUTH_CONFIG,'user_id':'test-user','property_url':'https://www.mhealth.com.au/'}

class DriverTests(unittest.TestCase):
    def test_binding_and_property(self):
        calls=[]
        def req(method,path,payload=None):
            calls.append((method,path,payload))
            if path.startswith('/connected_accounts/'):
                return {'id':ACCOUNT,'status':'ACTIVE','auth_config':{'id':AUTH_CONFIG},
                        'state':{'val':{'scope':m.SCOPE}}}
            if path.startswith('/auth_configs/'):return {'credentials':{'scopes':[m.SCOPE]},'tool_access_config':{'tools_available_for_execution':[m.QUERY,m.INSPECT]}}
            return {'successful':True,'data':{'rows':[]}}
        g=m.Transport('/unused',request=req,binding=BINDING).facade()
        with self.assertRaises(ValueError):g.call(m.QUERY,{'site_url':'https://other.example/'})
        self.assertEqual(len(calls),2)
        g.call(m.QUERY,{'site_url':'https://www.mhealth.com.au/','start_date':'2026-12-10','end_date':'2026-12-16'})
        self.assertEqual(calls[-1][2]['connected_account_id'],ACCOUNT)

    def test_missing_actual_grant_fails_closed(self):
        def req(method,path,payload=None):
            if path.startswith('/connected_accounts/'):
                return {'id':ACCOUNT,'status':'ACTIVE','auth_config':{'id':AUTH_CONFIG},'state':{'val':{}}}
            return {'credentials':{'scopes':[m.SCOPE]},'tool_access_config':{'tools_available_for_execution':[m.QUERY,m.INSPECT]}}
        with self.assertRaisesRegex(ValueError,'Granted'):
            m.Transport('/unused',request=req,binding=BINDING).facade()

class CredentialFileTests(unittest.TestCase):
    def test_group_readable_ordinary_file_is_rejected(self):
        import tempfile,os
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'key';p.write_text('test-key');p.chmod(0o440)
            with self.assertRaises(ValueError):
                m.Transport(p,binding=BINDING)._request('GET','/test')

    def test_protected_systemd_credential_is_accepted(self):
        import tempfile,os,json
        from unittest.mock import patch
        from types import SimpleNamespace
        class Response:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,*args):return b'{"status":"ok"}'
        class Opener:
            def open(self,*args,**kwargs):return Response()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'key';p.write_text('test-key');p.chmod(0o440)
            real=os.fstat
            def metadata(fd):
                st=real(fd)
                return SimpleNamespace(st_mode=st.st_mode,st_size=st.st_size,st_nlink=st.st_nlink,st_uid=0,st_gid=os.getegid())
            with patch.dict(os.environ,{'CREDENTIALS_DIRECTORY':d}),patch.object(m.os,'fstat',side_effect=metadata),patch.object(m,'build_opener',return_value=Opener()):
                self.assertEqual(m.Transport(p,binding=BINDING)._request('GET','/test'),{'status':'ok'})
