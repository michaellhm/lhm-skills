import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'assets/task-router'))
from gsc_registry import binding
from gsc_cloud_readonly import ReadOnlyGSC,SCOPE,QUERY

class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.r={'schema_version':1,'accounts':{'agency':{'status':'verified','account_id':'ca_one','auth_config_id':'ac_one','user_id':'u_one'}},
                'properties':[{'client_id':'clinic-a','property_url':'https://clinic-a.example/','identities':['agency'],'approved':True}]}

    def test_task_binding_is_explicit(self):
        b=binding(self.r,client_id='clinic-a',property_url='https://clinic-a.example/',identity='agency')
        self.assertEqual(b['account_id'],'ca_one')
        with self.assertRaises(ValueError):binding(self.r,client_id='clinic-b',property_url='https://clinic-a.example/',identity='agency')
        with self.assertRaises(ValueError):binding(self.r,client_id='clinic-a',property_url='https://other.example/',identity='agency')

    def test_pending_identity_is_not_access(self):
        self.r['accounts']['agency']['status']='pending'
        with self.assertRaises(ValueError):binding(self.r,client_id='clinic-a',property_url='https://clinic-a.example/',identity='agency')

    def test_general_facade_rejects_cross_client_before_network(self):
        calls=[]
        g=ReadOnlyGSC(lambda *a,**k:calls.append(a),account_id='ca_one',granted_scopes=[SCOPE],scope_verified=True,property_url='https://clinic-a.example/')
        with self.assertRaises(ValueError):g.call(QUERY,{'site_url':'https://clinic-b.example/'})
        self.assertEqual(calls,[])
        g.call(QUERY,{'site_url':'https://clinic-a.example/','start_date':'2026-12-10','end_date':'2026-12-16'})
        self.assertEqual(len(calls),1)
