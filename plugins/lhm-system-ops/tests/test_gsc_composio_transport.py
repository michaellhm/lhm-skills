import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'assets/task-router'))
import gsc_composio_transport as m

class DriverTests(unittest.TestCase):
    def test_binding_and_property(self):
        calls=[]
        def req(method,path,payload=None):
            calls.append((method,path,payload))
            if path.startswith('/connected_accounts/'):
                return {'id':m.ACCOUNT,'status':'ACTIVE','auth_config':{'id':m.AUTH_CONFIG},
                        'state':{'val':{'scope':m.SCOPE}}}
            if path.startswith('/auth_configs/'):return {'scopes':[m.SCOPE]}
            return {'successful':True,'data':{'rows':[]}}
        g=m.Transport('/unused',request=req).facade()
        with self.assertRaises(ValueError):g.call(m.QUERY,{'site_url':'https://other.example/'})
        self.assertEqual(len(calls),2)
        g.call(m.QUERY,{'site_url':'https://www.mhealth.com.au/','start_date':'2026-12-10','end_date':'2026-12-16'})
        self.assertEqual(calls[-1][2]['connected_account_id'],m.ACCOUNT)

    def test_missing_actual_grant_fails_closed(self):
        def req(method,path,payload=None):
            if path.startswith('/connected_accounts/'):
                return {'id':m.ACCOUNT,'status':'ACTIVE','auth_config':{'id':m.AUTH_CONFIG},'state':{'val':{}}}
            return {'scopes':[m.SCOPE]}
        with self.assertRaisesRegex(ValueError,'Granted'):
            m.Transport('/unused',request=req).facade()
