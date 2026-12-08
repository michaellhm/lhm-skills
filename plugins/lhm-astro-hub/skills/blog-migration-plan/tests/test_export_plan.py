import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/export_plan.py'
spec = importlib.util.spec_from_file_location('blog_migration_export', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def row(slug='guide', action='keep', destination=None):
    url = 'https://example.test/' + slug + '/'
    return dict(source_url=url, source_kind='current_post', title='Guide', topic='Exercise',
                useful_content='Practical exercise question', action=action,
                destination=destination or url, destination_readiness='built', rationale='Distinct useful question',
                priority='P1', evidence_refs=['cms'], uncertainties=['Backlinks unavailable'],
                clinical_review='Clinician review pending', image_rights='Unverified')


def plan(rows=None):
    return dict(schema_version=1, source_origin='https://example.test', target_origin='https://example.test',
                scope='Synthetic current posts and aliases; not whole-site',
                evidence=[dict(id='cms', source='CMS export', retrieved_at='2026-12-08')],
                periods={'recent_au': dict(start='2026-09-07', end='2026-12-05', country='aus', type='web',
                         data_state='final', timezone='America/Los_Angeles', property='https://example.test/')},
                urls=rows or [row()])


class ExportTests(unittest.TestCase):
    def test_export_preserves_missing_and_zero_and_blocks_placeholder(self):
        a = row(); a['gsc'] = {'recent_au': dict(status='returned_row', clicks=0, impressions=12)}
        b = row('old', 'combine', a['source_url']); b['destination_readiness'] = 'placeholder'
        b['gsc'] = {'recent_au': dict(status='no_returned_row', clicks=None, impressions=None)}
        c = row('obsolete', 'retire'); c.update(destination=None, destination_readiness='not_applicable')
        with tempfile.TemporaryDirectory() as tmp:
            result = module.export(plan([a, b, c]), tmp)
            self.assertEqual(result['proposed_301s'], 1)
            original = json.loads((Path(tmp)/'migration-inventory.json').read_text())
            self.assertEqual(original['urls'][0]['gsc']['recent_au']['clicks'], 0)
            self.assertIsNone(original['urls'][1]['gsc']['recent_au']['clicks'])
            redirects = list(csv.DictReader((Path(tmp)/'proposed-301-redirects-DRAFT.csv').read_text().splitlines()))
            self.assertEqual(redirects[0]['approved_for_implementation'], 'NO')
            self.assertIn('unfinished', redirects[0]['deployment_blockers'])
            all_rows = list(csv.DictReader((Path(tmp)/'proposed-url-dispositions-DRAFT.csv').read_text().splitlines()))
            self.assertEqual([r['proposed_http_status'] for r in all_rows], ['200','301','404_or_410_pending_review'])
            self.assertEqual(all_rows[2]['destination'], '')

    def test_rejects_cycles_chains_and_retired_targets(self):
        for target in [row('b', 'combine', 'https://example.test/a/'), row('b', 'combine', 'https://example.test/c/')]:
            with self.assertRaises(module.PlanError): module.validate(plan([row('a', 'combine', target['source_url']), target]))
        retired=row('b','retire');retired.update(destination=None,destination_readiness='not_applicable')
        with self.assertRaises(module.PlanError): module.validate(plan([row('a','combine',retired['source_url']),retired]))

    def test_rejects_conflicts_wrong_origin_and_fabricated_missing_metrics(self):
        cases=[plan([row(),row()]),plan([row('a','combine','https://unrelated.test/')])]
        x=plan();x['urls'][0]['gsc']={'recent_au':dict(status='unavailable',clicks=0,impressions=0)};cases.append(x)
        x=plan();x['urls'][0]['evidence_refs']=['invented'];cases.append(x)
        for x in cases:
            with self.assertRaises(module.PlanError): module.validate(x)

    def test_cross_domain_retained_url_and_query_variant_are_explicit(self):
        a=row();a['source_url']+='?view=print';a['destination']='https://new.example.test/guide/'
        p=plan([a]);p['target_origin']='https://new.example.test'
        module.validate(p)
        self.assertEqual(module.disposition(a)['proposed_http_status'],'301')
        self.assertTrue(a['source_url'].endswith('?view=print'))

    def test_failure_does_not_create_pack_and_existing_pack_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'out';bad=plan();bad['urls'][0]['destination_readiness']='fiction'
            with self.assertRaises(module.PlanError):module.export(bad,out)
            self.assertFalse(out.exists())
            module.export(plan(),out);before=(out/'migration-inventory.json').read_bytes()
            with self.assertRaises(module.PlanError):module.export(plan(),out)
            self.assertEqual(before,(out/'migration-inventory.json').read_bytes())

    def test_empty_redirect_csv_and_formula_safety(self):
        a=row();a['title']='=HYPERLINK("https://example.test")'
        with tempfile.TemporaryDirectory() as tmp:
            module.export(plan([a]),tmp)
            self.assertEqual(list(csv.DictReader((Path(tmp)/'proposed-301-redirects-DRAFT.csv').read_text().splitlines())),[])
            inventory=list(csv.DictReader((Path(tmp)/'migration-inventory.csv').read_text().splitlines()))
            self.assertTrue(inventory[0]['title'].startswith("'="))
            self.assertEqual(json.loads((Path(tmp)/'migration-inventory.json').read_text())['urls'][0]['title'],a['title'])


if __name__=='__main__':unittest.main()
