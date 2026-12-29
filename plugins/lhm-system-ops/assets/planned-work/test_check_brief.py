import unittest

from check_brief import check


class Brief(unittest.TestCase):
    brief = ('<p>Ted, please use Claude Code for private drafts only.</p>'
             '<p>PW-27-20261229 · Prepared by Codex for Michael.</p>')

    def test_plain_text_and_paragraphs(self):
        check('27', '20261229', self.brief)
        check('27', '20261229', self.brief.replace('<p>', '').replace('</p>', ' '))

    def test_trigger_before_registration(self):
        for mention in ('@Ted', '&#64;Ted', '＠Ted', '&amp;#64;Ted',
                        '<span class="user-link" _id="13">Ted</span>',
                        '&lt;span&gt;Ted&lt;/span&gt;'):
            with self.subTest(mention=mention):
                self.assertRaises(ValueError, check, '27', '20261229',
                                  self.brief.replace('Ted', mention))

    def test_conflicting_identity_or_scope(self):
        for body in (self.brief + ' PW-28-20261229', self.brief.replace('27-', '28-'),
                     self.brief.replace('private', 'published'),
                     self.brief.replace('Codex', 'someone'),
                     self.brief.replace('Claude', 'someone')):
            self.assertRaises(ValueError, check, '27', '20261229', body)

    def test_draft_scope_before_posting(self):
        for sentence in ('Do not replay that intake.', 'do&nbsp;not publish',
                         'Do   NOT change settings.', 'Never relaunch.', "Don't restart.",
                         'Don’t start.', 'Implement now.', 'Execute.', 'Approved.', 'Approve.',
                         'Publish.'):
            with self.subTest(sentence=sentence):
                self.assertRaisesRegex(ValueError, 'Preserve all holds', check,
                                       '27', '20261229', self.brief + '<p>' + sentence + '</p>')

    def test_diagnostic_work_with_explicit_limits(self):
        check('27', '20261229', self.brief + '<p>Read-only checks. No live actions, '
              'budget changes, submissions, spending, publication or contact.</p>')
