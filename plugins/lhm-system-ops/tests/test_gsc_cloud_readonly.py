import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location('gsc',Path(__file__).resolve().parents[1]/'assets/task-router/gsc_cloud_readonly.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)

class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.calls=[]
        def execute(*args,**kwargs):
            self.calls.append((args,kwargs));return {'rows':[]}
        self.g=m.ReadOnlyGSC(execute,account_id='bound-account',granted_scopes=[m.SCOPE],scope_verified=True)
        self.q={'site_url':m.PROPERTY,'start_date':'2026-12-10','end_date':'2026-12-16','row_limit':1}

    def test_exact_property_and_account(self):
        self.g.call(m.QUERY,self.q)
        self.assertEqual(self.calls[0][1]['account_id'],'bound-account')

    def test_no_property_variants_or_spoofed_hosts(self):
        for prop in ['sc-domain:mhealth.com.au','https://mhealth.com.au/','https://www.mhealth.com.au.evil/','https://www.mhealth.com.au']:
            with self.assertRaises(ValueError):self.g.call(m.QUERY,{**self.q,'site_url':prop})
        self.assertEqual(self.calls,[])

    def test_no_mutations_or_property_enumeration(self):
        for tool in ['GOOGLE_SEARCH_CONSOLE_ADD_SITE','GOOGLE_SEARCH_CONSOLE_LIST_SITES','COMPOSIO_PROXY_EXECUTE']:
            with self.assertRaises(ValueError):self.g.call(tool,self.q)
        self.assertEqual(self.calls,[])

    def test_no_broad_or_unverified_grant(self):
        for scopes,verified in [([m.SCOPE],False),([m.SCOPE,'https://www.googleapis.com/auth/webmasters'],True)]:
            with self.assertRaises(ValueError):m.ReadOnlyGSC(None,account_id='a',granted_scopes=scopes,scope_verified=verified)

    def test_inspection_host_and_pagination(self):
        with self.assertRaises(ValueError):
            self.g.call(m.INSPECT,{'site_url':m.PROPERTY,'inspection_url':'https://www.mhealth.com.au@evil.test/'})
        with self.assertRaises(ValueError):self.g.call(m.QUERY,{**self.q,'row_limit':True})
        self.g.call(m.QUERY,{**self.q,'start_row':25000})
