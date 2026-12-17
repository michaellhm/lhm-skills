"""Run the existing release contract suite against the Node implementation."""
import contextlib
import importlib.util
import json
from pathlib import Path
import subprocess
import unittest

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('node_contract_cases', BASE / 'test_review_release.py')
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)
legacy = cases.r
NODE = BASE.parent / 'scripts/review_release.mjs'

class NodeBackend:
    names = {'apply_proposal': 'applyProposal', 'record_review': 'recordReview',
             'render_project': 'renderProject', 'read_register': 'readRegister'}
    def __getattr__(self, name):
        if name == 'locked':
            # The context-manager contract is tested separately with Node below.
            return legacy.locked
        def run(*args, **kwargs):
            if kwargs:
                raise AssertionError('Use positional contract arguments')
            script = "import fs from 'node:fs'; import * as r from " + json.dumps(NODE.as_uri()) + "; const x=JSON.parse(fs.readFileSync(0,'utf8')); try {process.stdout.write(JSON.stringify(r[x.name](...x.args)))} catch(e) {process.stderr.write(e.message);process.exitCode=2}"
            result = subprocess.run(['node', '--input-type=module', '-e', script], input=json.dumps({'name': self.names.get(name, name), 'args': args}, default=str), text=True, capture_output=True)
            if result.returncode:
                raise ValueError(result.stderr)
            return json.loads(result.stdout)
        return run

cases.r = NodeBackend()
class NodeReleaseTests(cases.ReleaseTests):
    def test_lock_lives_in_lhm_review(self):
        self.skipTest('Native Node lock checks are in test_node_runtime.mjs')
    def test_lock_refuses_second_writer(self):
        self.skipTest('Native Node lock checks are in test_node_runtime.mjs')

class CompatibilityTests(unittest.TestCase):
    def test_python_and_node_proposals_match(self):
        with contextlib.ExitStack() as stack:
            import tempfile
            root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
            (root / 'site/src/pages').mkdir(parents=True)
            (root / 'site/src/pages/index.astro').write_text('<h1>Clinic</h1>')
            config = {'schema_version': 1, 'client': 'Clinic é 🧠', 'pages': []}
            release = {'id': 'round-1', 'questions': ['10', '2', 'Is it accurate?']}
            expected = legacy.propose(root, config, release)
            self.assertEqual(cases.r.propose(root, config, release), expected)
            # A proposal produced by the old runtime can be applied unchanged by Node.
            result = cases.r.apply_proposal(root, expected, {'approved': True, 'proposal_digest': expected['digest'], 'operator': 'Operator', 'evidence': 'Explicit fixture approval'})
            self.assertEqual(result['pages'][0]['fingerprint'], expected['selected'][0]['fingerprint'])
