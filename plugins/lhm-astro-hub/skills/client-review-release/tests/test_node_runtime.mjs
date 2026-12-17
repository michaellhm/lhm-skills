import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { locked, safe, main, canonical, propose, applyProposal, recordReview } from '../scripts/review_release.mjs';
const cli = fileURLToPath(new URL('../scripts/review_release.mjs', import.meta.url));
function fixture(t) {
 const root = fs.mkdtempSync(path.join(os.tmpdir(), 'node-review-'));
 t.after(() => fs.rmSync(root, { recursive: true, force: true }));
 fs.mkdirSync(path.join(root, 'site/src/pages'), { recursive: true });
 fs.writeFileSync(path.join(root, 'site/src/pages/index.astro'), '<h1>Home</h1>');
 return root;
}
test('native Node lock refuses concurrent writers and cleans up after errors', t => {
 const root = fixture(t);
 assert.throws(() => locked(root, () => { assert.throws(() => locked(root, () => {}), /Another review writer/); throw Error('fixture error'); }), /fixture error/);
 assert.equal(fs.existsSync(path.join(root, '.lhm-review/review.lock')), false);
 assert.equal(fs.existsSync(path.join(root, '.lhm-review')), false);
});
test('symlink and path escapes are refused', t => {
 const root = fixture(t);
 fs.symlinkSync(os.tmpdir(), path.join(root, 'escape'));
 assert.throws(() => safe(root, '../out'), /relative/);
 assert.throws(() => safe(root, 'escape/file'), /Symlink/);
 fs.symlinkSync(path.join(root, 'site/src/pages'), path.join(root, 'site/src/pages/linked'));
 assert.throws(() => propose(root, {schema_version:1,client:'Clinic'}, {id:'first'}), /Symlink/);
});
test('CLI rejects managed output before any mutation', t => {
 const root = fixture(t);
 fs.writeFileSync(path.join(root, 'config.json'), JSON.stringify({schema_version:1,client:'Clinic'}));
 fs.writeFileSync(path.join(root, 'release.json'), JSON.stringify({id:'first'}));
 for (const file of ['client-config.json','client-review.json','manifest.json','workflows.md','review_release.mjs']) {
  const result = spawnSync(process.execPath, [cli,'scan','--root',root,'--config',path.join(root,'config.json'),'--release',path.join(root,'release.json'),'--output',path.join(root,'.lhm-review',file)],{encoding:'utf8'});
  assert.equal(result.status,2); assert.match(result.stderr,/managed review/);
 }
 assert.equal(fs.existsSync(path.join(root,'.lhm-review')),false);
});
test('review requires explicit evidence, current content and all release answers', t => {
 const root=fixture(t), p=propose(root,{schema_version:1,client:'Clinic'},{id:'first',questions:['Design?','Content?']});
 applyProposal(root,p,{approved:true,proposal_digest:p.digest,operator:'Operator',evidence:'fixture approval'});
 const before=fs.readFileSync(path.join(root,'.lhm-review/client-review.json'),'utf8');
 assert.throws(()=>recordReview(root,'/','approved','Client','',{'Design?':'Yes','Content?':'Yes'}),/evidence/);
 assert.throws(()=>recordReview(root,'/','approved','Client','explicit approval',{'Design?':'Yes'}),/Answer release/);
 assert.equal(fs.readFileSync(path.join(root,'.lhm-review/client-review.json'),'utf8'),before);
 fs.writeFileSync(path.join(root,'site/src/pages/index.astro'),'Changed after preview');
 assert.throws(()=>recordReview(root,'/','approved','Client','explicit approval',{'Design?':'Yes','Content?':'Yes'}),/Content changed/);
});
test('canonical keys preserve numeric ordering and Unicode; unknown flags fail', () => {
 assert.equal(canonical({'2':'two','10':'ten'}),'{"10":"ten","2":"two"}');
 assert.throws(()=>main(['review','--root','.', '--unexpected','yes']),/Invalid/);
});

test('CLI runs through an alias of its own file path', t => {
 const root=fixture(t), alias=path.join(root,'review-alias.mjs');
 fs.symlinkSync(cli,alias);
 const result=spawnSync(process.execPath,[alias,'scan','--root',root,'--config',path.join(root,'missing.json'),'--release',path.join(root,'missing-release.json')],{encoding:'utf8'});
 assert.equal(result.status,2); assert.match(result.stderr,/ENOENT/);
});
