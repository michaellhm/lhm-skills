import copy
import json
from pathlib import Path
import tempfile
import unittest

import client_context as ctx
import install_context as install


class Packet(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name).resolve()
        self.task = self.root/'task'
        self.task.mkdir()
        self.prefix = '20 Clients/Example/'
        self.client = self.root/self.prefix
        self.project = self.client/'project-management'
        (self.project/'meetings').mkdir(parents=True)
        self.req = dict(client_id='example', client={'vault_prefix':self.prefix},
                        request_id='ted-route-71-dm12', provider='claude',
                        title='Review website', handoff_mode='provider_conversation')
        for n in ['Example','Goals','Current Projects','client_profile','Master Playbook']:
            (self.client/(n+'.md')).write_text('Complete task facts for testing 🦋\n'*1200)
        (self.project/'Website Rebuild.md').write_text('xyzw'*15641)
        (self.project/'Website Migration.md').write_text('Migration')
        (self.project/'meetings/December-notes.md').write_text('Website changes')
        (self.project/'Google Ads.md').write_text('ad facts')

    def packet(self, extra=()):
        return ctx.packet(self.root, 'example', self.prefix, self.req['request_id'], 'web', extra)

    def test_selection_and_lossless_read(self):
        name, files, m = self.packet()
        self.assertEqual(len(m['sources']), 8)
        self.assertGreater(m['total_bytes'], 160000)
        self.assertFalse(m['gaps'])
        for entry in m['sources']:
            self.assertNotIn('Google Ads', entry['source'])
            self.assertEqual(b''.join(files[p] for p in entry['parts']),
                             (self.client/entry['source']).read_bytes())
        self.assertTrue(all(len(f)<=ctx.LIMIT for f in files.values()))
        self.assertTrue(all(len(line)<=1500 for f in files.values() for line in f.decode().splitlines()))
        self.assertIn('December-notes.md', str(m))
        self.assertEqual(self.packet()[0],name)
        (self.client/'Goals.md').write_text('new revision')
        self.assertNotEqual(name,self.packet()[0])

    def test_gaps_and_privacy(self):
        (self.client/'Goals.md').unlink()
        (self.client/'Example.md').write_text('password: examplevalue')
        (self.project/'Website Rebuild.md').write_bytes(b'x'*512001)
        (self.project/'Website symlink.md').symlink_to(self.project/'Google Ads.md')
        _, files, m = self.packet()
        self.assertEqual(len(m['gaps']),4)
        self.assertNotIn(b'examplevalue',b''.join(files.values()))
        self.assertNotIn(b'ad facts',b''.join(files.values()))

    def test_bounds(self):
        for path in ('../foreign.md','/outside.md','secret.md','a/../../b.md','foo.txt'):
            self.assertRaises(ValueError,self.packet,[path])
        (self.client/'Extra.md').write_bytes(b'x'*500000)
        self.assertIn('Extra.md',self.packet(['Extra.md'])[2]['gaps'])

    def test_identity(self):
        for prefix in ('20 Clients/../Other','30 Projects/Example','/Example','20 Clients/./'):
            self.assertRaises(ValueError,ctx.packet,self.root,'example',prefix,self.req['request_id'],'web')

    def test_dispatch(self):
        self.assertTrue(ctx.applies(self.req))
        for v in (dict(provider='codex'),dict(title='Google Ads'),dict(resume_thread_id='other'),
                  dict(execution_target='hosted'),dict(feedback_authority='other')):
            self.assertFalse(ctx.applies(dict(self.req, **v)))
        self.assertEqual(ctx.topic(dict(self.req,title='Google Ads website traffic')),'ads')
        sources,gaps,ref=ctx.prepare(self.req,self.task,self.root)
        self.assertFalse(gaps)
        self.assertIn(str(self.task/ref),ctx.launch_note(self.task))
        self.assertTrue(all((self.task/s['snapshot']).is_file() for s in sources))

    def test_repeat_and_tamper(self):
        name, files, _ = self.packet()
        ctx.stage(self.task,name,files)
        ctx.stage(self.task,name,files)
        (self.task/name/'note-001.md').write_text('tamper')
        self.assertRaises(ValueError,ctx.stage,self.task,name,files)

    def test_extract(self):
        text='## Google Ads\nCampaign\n### Costs\nRevenue\n## Website\nGoal\nx@example.test\n'
        clean,n,_=ctx.scoped(text,'web')
        self.assertEqual(n,5)
        self.assertEqual(clean,'[Withheld 4 lines]\n## Website\nGoal\n[Withheld 1 lines]\n')

    def test_preserve_review_state(self):
        text='Under Review https://example.com/0443456789123\nMobile 0400 123 456\n'
        self.assertEqual(ctx.scoped(text,'web'),('Under Review [reference withheld]\n[Withheld 1 lines]\n',1,1))

    def test_residual_mail_references(self):
        text = 'Under Review\nSent draft r12345678901234567890\nMessage xyz1234abcdefabcd\n'
        clean,n,_=ctx.scoped(text,'web')
        self.assertEqual(n,2)
        self.assertIn('Under Review',clean)
        self.assertNotIn('1234',clean)
        self.assertRaises(ValueError,ctx.scoped,'draft r12345678901234567890','web')

    def test_mixed_playbook(self):
        text = ('## Brand voice\nUse plain language\nPersonal goal and clinical hours\n'
                'GTM-ABCDE12\n## KEY TESTIMONIALS AND STORY THEMES\n### Feedback\n'
                'Example from a review\n## Website\n- "Our sample patient quote."\nRebuild\n')
        clean,n,_=ctx.scoped(text,'web')
        self.assertEqual(n,6)
        self.assertIn('Use plain language',clean)
        self.assertIn('Rebuild',clean)
        for value in ['GTM','Personal','Feedback','Example','sample']:
            self.assertNotIn(value,clean)

    def test_private_references(self):
        text='Goal https://mail.google.com/mail/1234567890 and website\n/home/user/a\nAds performance\nID 123456789\n'
        clean,n,count=ctx.scoped(text,'web')
        self.assertEqual((n,count),(2,2))
        self.assertTrue('Goal' in clean and 'website' in clean)
        for value in ['google','/home','Ads','123456']:
            self.assertNotIn(value,clean)

    def test_wrong_deployment(self):
        for n in install.BASE:
            self.assertRaises(ValueError,install.patch,n,b'different')


class Evidence(unittest.TestCase):
    def setUp(self):
        self.call = dict(timestamp='2026-12-29T01:00:00Z',sessionId='id',cwd='/work',type='assistant',uuid='call',
                         message=dict(content=[dict(type='tool_use', name='Read', id='a',
                                                     input=dict(file_path='/files/test.md'))]))
        self.result = dict(timestamp='2026-12-29T01:00:00Z',sessionId='id',cwd='/work',type='user',sourceToolAssistantUUID='call',
                           message=dict(content=[dict(type='tool_result',tool_use_id='a',content='1\tcomplete')]),
                           toolUseResult=dict(type='text',file=dict(filePath='/files/test.md',startLine=1,
                                                                  numLines=1,totalLines=1,content='complete')))

    def proof(self,*rows):
        return ctx.verified_reads(rows,'id',Path('/work'),Path('/files'),{'test.md':b'complete'},1)

    def test_exact(self):
        self.assertEqual(self.proof(self.call,self.result),{'test.md':'a'})

    def test_fresh_bound_reads(self):
        for change in (dict(timestamp='1970-01-01T00:00:00Z'),dict(sourceToolAssistantUUID='other')):
            self.assertFalse(self.proof(self.call,dict(self.result,**change)))
        boundary=dict(self.result,type='system',subtype='compact_boundary')
        self.assertFalse(self.proof(self.call,self.result,boundary))
        self.assertFalse(self.proof(self.call,boundary,self.result))

    def test_unpaired(self):
        self.assertFalse(self.proof(self.result,self.call))
        for change in (dict(sessionId='wrong'),dict(cwd='/other'),dict(isSidechain=True),dict(agentId='a')):
            self.assertFalse(self.proof(dict(self.call,**change), self.result))
            self.assertFalse(self.proof(self.call, dict(self.result,**change)))

    def test_partial_and_stale(self):
        for change in (dict(startLine=2),dict(totalLines=2),dict(content='old'),dict(filePath='/elsewhere')):
            r=copy.deepcopy(self.result)
            r['toolUseResult']['file'].update(change)
            self.assertFalse(self.proof(self.call,r))

    def test_failure_or_claim(self):
        for change in (dict(is_error=True),dict(content=''),dict(tool_use_id='other')):
            r=copy.deepcopy(self.result)
            r['message']['content'][0].update(change)
            self.assertFalse(self.proof(self.call,r))
        self.assertFalse(self.proof(self.call,dict(self.result,toolUseResult='read all')))
        self.call['message']['content'][0]['input']['limit']=1
        self.assertFalse(self.proof(self.call,self.result))


if __name__ == '__main__':
    unittest.main()
