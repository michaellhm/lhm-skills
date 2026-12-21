import hashlib
import sys
import time
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'assets/task-router'))
from gsc_http_bridge import Bridge
from gsc_cloud_readonly import ReadOnlyGSC,SCOPE

class HttpBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.calls=[]
        r={'schema_version':1,'accounts':{'agency':{'status':'verified','account_id':'ca_test','auth_config_id':'ac_test','user_id':'test'}},
           'properties':[{'client_id':'clinic-a','property_url':'https://clinic-a.example/','identities':['agency'],'approved':True}]}
        self.token='a'*64
        c=[{'token_sha256':hashlib.sha256(self.token.encode()).hexdigest(),'enabled':True,'expires_at':int(time.time())+60,'task_id':123,'instruction_message_id':'dm123','client_id':'clinic-a','property_url':'https://clinic-a.example/','identity':'agency'}]
        def factory(b):
            return ReadOnlyGSC(lambda *a,**kw:self.calls.append(a),account_id=b['account_id'],granted_scopes=[SCOPE],scope_verified=True,property_url=b['property_url'])
        self.b=Bridge(r,c,factory)

    def test_valid_capability_injects_fixed_property(self):
        r=self.b.dispatch(self.token,'/v1/search-analytics',{'start_date':'2026-12-11','end_date':'2026-12-17','row_limit':1})
        self.assertEqual(r['task_id'],123)
        self.assertEqual(self.calls[0][1]['site_url'],'https://clinic-a.example/')

    def test_no_arbitrary_property_or_route(self):
        for route,args in [('/v1/search-analytics',{'site_url':'https://other.example/'}),('/v1/submit-sitemap',{})]:
            with self.assertRaises(ValueError):self.b.dispatch(self.token,route,args)
        self.assertEqual(self.calls,[])

    def test_bad_token_never_reaches_connector(self):
        with self.assertRaises(PermissionError):self.b.dispatch('b'*64,'/v1/search-analytics',{})
        self.assertEqual(self.calls,[])


    def test_expired_capability_is_denied(self):
        self.b.capabilities[0]['expires_at']=0
        with self.assertRaises(PermissionError):self.b.dispatch(self.token,'/v1/search-analytics',{})
        self.assertEqual(self.calls,[])
