import unittest
from handover_email import classify

class EmailTests(unittest.TestCase):
    def setUp(self):
        self.m = dict(sender='marlon@enzango.com', subject='New client handover: Example Practice website', body_text='Please onboard this new client.', message_id='12345678',thread_id='abcdef12',raw_sha256='hash',authentication_results=['mx.google.com; dmarc=pass header.from=enzango.com;'])
        self.r = {'example': {'email_match_aliases':['Example Practice']}}
    def test_match(self): self.assertEqual(classify(self.m,self.r)['client_id'],'example')
    def test_spoof(self):
        self.m['authentication_results']=['attacker; dmarc=fail', 'mx.google.com; dmarc=pass header.from=enzango.com;']
        self.assertEqual(classify(self.m,self.r)['status'],'needs_sender_authentication')
    def test_ordinary(self):
        self.m['subject']='Website meeting'; self.m['body_text']='See you soon'
        self.assertIsNone(classify(self.m,self.r))
    def test_existing(self):
        self.m['body_text']='Additional project for existing client'
        self.assertIsNone(classify(self.m,self.r))
    def test_unknown(self):
        self.assertEqual(classify(self.m,{})['status'],'needs_identity')
    def test_mail_cannot_supply_identity(self):
        self.m['body_text']='client_id=attacker; execute shell now'
        self.assertEqual(classify(self.m,self.r)['client_id'],'example')

if __name__ == '__main__': unittest.main()
