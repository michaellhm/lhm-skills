#!/usr/bin/env node
/** Local review records. Node built-ins only; no Git, network or system installs. */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const REGISTER = '.lhm-review/client-review.json', CONFIG = '.lhm-review/client-config.json';
const PROJECT = 'brain/Project.md', LOCK = '.lhm-review/review.lock';
const hash = value => crypto.createHash('sha256').update(value).digest('hex');
const clone = value => structuredClone(value);
const unique = values => [...new Set(values)];
// Match Python's canonical JSON, including numeric-looking object keys and Unicode.
const compare = (a, b) => {
  const aa = Array.from(a, c => c.codePointAt(0)), bb = Array.from(b, c => c.codePointAt(0));
  for (let i = 0; i < Math.min(aa.length, bb.length); i++) if (aa[i] !== bb[i]) return aa[i] - bb[i];
  return aa.length - bb.length;
};
export function canonical(value) {
  if (Array.isArray(value)) return '[' + value.map(canonical).join(',') + ']';
  if (value && typeof value === 'object') return '{' + Object.keys(value).sort(compare).map(k => JSON.stringify(k) + ':' + canonical(value[k])).join(',') + '}';
  return JSON.stringify(value);
}
export const digest = value => hash(canonical(value));
const equal = (a, b) => canonical(a) === canonical(b);
export function safe(root, relative) {
  root = fs.realpathSync(root);
  if (typeof relative !== 'string' || !relative || path.isAbsolute(relative) || relative.includes('\\') || relative.split('/').some(p => p === '..' || p === '')) throw Error('Use repository-relative paths without ..');
  let current = root;
  for (const part of relative.split('/')) {
    current = path.join(current, part);
    try { if (fs.lstatSync(current).isSymbolicLink()) throw Error('Symlink not allowed: ' + relative); }
    catch (e) { if (e.code !== 'ENOENT') throw e; }
  }
  if (current === root || !current.startsWith(root + path.sep)) throw Error('Path escapes repository');
  return current;
}
export function fingerprint(root, sources) {
  const hashes = Object.create(null);
  for (const source of unique(sources).sort(compare)) {
    const file = safe(root, source);
    if (!fs.existsSync(file) || !fs.statSync(file).isFile()) throw Error('Missing content/dependency: ' + source);
    hashes[source] = hash(fs.readFileSync(file));
  }
  return digest(hashes);
}
export function readRegister(root) {
  const file = safe(root, REGISTER);
  if (!fs.existsSync(file)) return { schema_version: 1, pages: [], releases: [] };
  const reg = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (reg.schema_version !== 1 || !Array.isArray(reg.pages) || !Array.isArray(reg.releases)) throw Error('Unsupported or invalid review register');
  return reg;
}
function walk(root, relative) {
  const folder = safe(root, relative);
  if (!fs.existsSync(folder)) return [];
  const files = [];
  for (const entry of fs.readdirSync(folder, { withFileTypes: true })) {
    const rel = relative + '/' + entry.name;
    const file = safe(root, rel); // Refuse symlinked files AND directories, never follow them.
    if (fs.statSync(file).isDirectory()) files.push(...walk(root, rel));
    else if (fs.statSync(file).isFile()) files.push(rel);
  }
  return files.sort(compare);
}
export function inventory(root, config) {
  if (config.schema_version !== 1 || !config.client) throw Error('Config needs schema_version1 and verified client name');
  const pages = new Map(), gaps = [];
  for (const item of config.pages || []) {
    const p = clone(item), route = p.route;
    if (typeof route !== 'string' || !route.startsWith('/') || /[?#]/.test(route)) throw Error('Page route must be an absolute site path');
    if (pages.has(route)) throw Error('Duplicate route: ' + route);
    p.id ??= route; p.dependencies ??= [];
    if (!p.sources?.length) throw Error('Page has no sources: ' + route);
    pages.set(route, p);
  }
  for (const source of walk(root, 'site/src/pages')) {
    if (!['.astro', '.md', '.mdx', '.html'].includes(path.extname(source))) continue;
    const rel = source.slice('site/src/pages/'.length);
    if (rel.includes('[')) {
      const mapped = [...pages.values()].some(p => [...p.sources, ...p.dependencies].includes(source));
      if (!(config.resolved_dynamic_routes || []).includes(source) || !mapped) gaps.push({ source, reason: 'Dynamic route requires verified complete concrete page mapping' });
      continue;
    }
    const parts = rel.slice(0, -path.extname(rel).length).split('/');
    if (parts.at(-1) === 'index') parts.pop();
    const route = '/' + parts.join('/') + (parts.length ? '/' : '');
    if (pages.has(route)) {
      if (!pages.get(route).sources.includes(source)) throw Error('Duplicate route or incomplete explicit mapping: ' + route);
    } else pages.set(route, { id: route, route, sources: [source], dependencies: [] });
  }
  const conservative = config.dependency_mapping_verified === true ? [] : walk(root, 'site/src');
  const ids = new Set();
  for (const p of pages.values()) {
    if (ids.has(p.id)) throw Error('Duplicate stable page ID');
    ids.add(p.id);
    p.dependencies = unique([...p.dependencies, ...(config.shared_dependencies || []), ...conservative]).filter(s => !p.sources.includes(s)).sort(compare);
    p.fingerprint = fingerprint(root, [...p.sources, ...p.dependencies]);
  }
  return { pages: [...pages.values()].sort((a, b) => compare(a.route, b.route)), gaps, coverage: gaps.length ? 'partial' : 'mapped-routes', dependency_policy: config.dependency_mapping_verified === true ? 'verified' : 'conservative-all-site-src' };
}
export function propose(root, config, release) {
  if (!release.id || typeof release.id !== 'string') throw Error('Release needs stable id');
  const inv = inventory(root, config), reg = readRegister(root), old = new Map(reg.pages.map(p => [p.id, p]));
  const selected = [], excluded = [], outside = [], known = new Set(inv.pages.map(p => p.route));
  if (release.routes != null && release.routes.some(r => !known.has(r))) throw Error('Requested route not found; resolve inventory first');
  for (const item of inv.pages) {
    const p = clone(item), prior = old.get(p.id);
    p.questions = unique([...(prior?.questions || []), ...(release.questions || []), ...(release.page_questions?.[p.route] || [])]);
    p.reason = !prior ? 'new' : prior.fingerprint !== p.fingerprint ? 'changed' : 'pending';
    if ((release.exclude || []).includes(p.route)) excluded.push(p);
    else if (release.routes != null && !release.routes.includes(p.route)) outside.push(p);
    else if (prior?.status !== 'approved' || prior?.approved_fingerprint !== p.fingerprint || !equal(p.questions, prior?.questions || [])) selected.push(p);
  }
  const ids = new Set(inv.pages.map(p => p.id));
  const result = { schema_version: 1, client: config.client, config, release, inventory: inv, selected, excluded, out_of_scope: outside, removed: reg.pages.filter(p => !ids.has(p.id)), register_digest: digest(reg) };
  result.digest = digest(result);
  return result;
}
export function locked(root, operation) {
  const folder = safe(root, '.lhm-review'), created = !fs.existsSync(folder);
  fs.mkdirSync(folder, { recursive: true });
  const file = safe(root, LOCK);
  let fd;
  try { fd = fs.openSync(file, 'wx', 0o600); }
  catch (e) { if (e.code === 'EEXIST') throw Error('Another review writer is active; inspect lock owner before recovery'); throw e; }
  try { fs.writeSync(fd, String(process.pid)); fs.closeSync(fd); fd = undefined; return operation(); }
  finally {
    if (fd !== undefined) fs.closeSync(fd);
    fs.unlinkSync(file);
    if (created) { try { fs.rmdirSync(folder); } catch {} }
  }
}
export function atomicWrite(file, text) {
  const temporary = path.join(path.dirname(file), '.review-' + crypto.randomUUID());
  try {
    fs.writeFileSync(temporary, text, { flag: 'wx', mode: 0o600 });
    fs.renameSync(temporary, file);
  } finally { if (fs.existsSync(temporary)) fs.unlinkSync(temporary); }
}
const STATUS = { approved: 'approved', 'awaiting-review': 'awaiting client review', 'changes-underway': 'changes underway', 'needs-lhm': 'needs LHM', 'needs-reconciliation': 'needs reconciliation' };
export function renderProject(reg) {
  const today = new Date(), date = [today.getFullYear(), String(today.getMonth() + 1).padStart(2, '0'), String(today.getDate()).padStart(2, '0')].join('-');
  const lines = ['---', 'type: project', 'client: ' + JSON.stringify(reg.client || ''), 'updated: ' + date, 'sources: []', '---', '', '# Project', '', 'Generated from .lhm-review/client-review.json. Use review-website to record decisions.', ''];
  const pages = new Map(reg.pages.map(p => [p.id, p]));
  for (const release of reg.releases) {
    lines.push('## Round ' + release.id, '');
    for (const id of release.page_ids || []) {
      const p = pages.get(id); if (!p) continue;
      lines.push(`- [${p.status === 'approved' ? 'x' : ' '}] ${p.route} — ${STATUS[p.status] || p.status}`);
      for (const question of p.questions || []) lines.push('  - ' + question + ': ' + (p.answers?.[question] ?? 'Awaiting answer'));
    }
    lines.push('');
  }
  return lines.join('\n').replace(/\n+$/, '') + '\n';
}
function save(root, reg) {
  const cp = safe(root, CONFIG), jp = safe(root, REGISTER), mp = safe(root, PROJECT);
  fs.mkdirSync(path.dirname(jp), { recursive: true }); fs.mkdirSync(path.dirname(mp), { recursive: true });
  atomicWrite(cp, JSON.stringify(reg.config, null, 2) + '\n');
  atomicWrite(jp, JSON.stringify(reg, null, 2) + '\n');
  atomicWrite(mp, renderProject(reg));
}
export function applyProposal(root, proposal, approval) {
  const { digest: expected, ...content } = proposal;
  if (approval.approved !== true || !approval.operator || !approval.evidence || approval.proposal_digest !== expected || digest(content) !== expected) throw Error('Explicit operator approval matching unchanged proposal is required');
  return locked(root, () => {
    const reg = readRegister(root);
    if (reg.releases.some(r => r.proposal_digest === expected)) {
      if (!equal(inventory(root, proposal.config), proposal.inventory)) throw Error('Content changed after applied release');
      return reg;
    }
    if (digest(reg) !== proposal.register_digest || !equal(propose(root, proposal.config, proposal.release), proposal)) throw Error('Stale proposal; regenerate and review again');
    if (proposal.inventory.gaps.length && approval.acknowledge_partial_coverage !== true) throw Error('Resolve gaps or explicitly acknowledge partial coverage');
    if (reg.releases.some(r => r.id === proposal.release.id)) throw Error('Release ID already used; choose a new revision ID');
    const old = new Map(reg.pages.map(p => [p.id, p])), chosen = new Map(proposal.selected.map(p => [p.id, p])), currentIds = new Set();
    for (const current of proposal.inventory.pages) {
      currentIds.add(current.id);
      const prior = old.get(current.id);
      if (!prior && !chosen.has(current.id)) continue;
      const p = clone(prior || current);
      p.approval_history ??= []; p.answers ??= {}; p.releases ??= [];
      const changed = prior && prior.fingerprint !== current.fingerprint;
      Object.assign(p, current);
      const questionsChanged = chosen.has(current.id) && !equal(chosen.get(current.id).questions, prior?.questions || []);
      if (!prior || changed || questionsChanged || prior.status === 'needs-reconciliation') {
        if (prior?.status === 'approved') p.approval_history.push(Object.fromEntries(['approved_fingerprint', 'approval'].filter(k => k in prior).map(k => [k, prior[k]])));
        p.status = 'awaiting-review'; delete p.approved_fingerprint; delete p.approval;
        if (changed) { p.previous_answers = p.answers; p.answers = {}; }
      }
      if (chosen.has(current.id)) {
        p.questions = chosen.get(current.id).questions;
        if (!p.releases.includes(proposal.release.id)) p.releases.push(proposal.release.id);
      }
      old.set(current.id, p);
    }
    for (const [id, p] of old) if (!currentIds.has(id)) p.status = 'needs-reconciliation';
    Object.assign(reg, { client: proposal.client, config: proposal.config, pages: [...old.values()].sort((a, b) => compare(a.route, b.route)) });
    reg.releases.push({ id: proposal.release.id, page_ids: [...chosen.keys()], operator: approval.operator, evidence: approval.evidence, proposal_digest: expected, coverage: proposal.inventory.coverage });
    save(root, reg); return reg;
  });
}
export function recordReview(root, pageId, status, person, evidence, answers, expectedFingerprint) {
  if (!['approved', 'changes-underway', 'needs-lhm', 'awaiting-review'].includes(status) || !person || !evidence) throw Error('Valid status, explicit person and decision evidence required');
  if (!answers || Array.isArray(answers) || typeof answers !== 'object') throw Error('Answers must be a JSON object');
  return locked(root, () => {
    const reg = readRegister(root), p = reg.pages.find(p => p.id === pageId);
    if (!p || p.status === 'needs-reconciliation') throw Error('Page not available for review');
    const actual = fingerprint(root, [...p.sources, ...p.dependencies]);
    if (actual !== (expectedFingerprint || p.fingerprint)) throw Error('Content changed; preview current content and provide its fingerprint');
    if (Object.keys(answers).some(q => !(p.questions || []).includes(q))) throw Error('Answer refers to an unknown review question');
    for (const other of reg.pages) {
      if (other.id === pageId || other.status === 'needs-reconciliation') continue;
      const latest = fingerprint(root, [...other.sources, ...other.dependencies]);
      if (latest !== other.fingerprint) {
        if (other.approval) { other.approval_history ??= []; other.approval_history.push(other.approval); }
        other.status = 'awaiting-review'; delete other.approved_fingerprint; delete other.approval;
      }
    }
    if (actual !== p.fingerprint) {
      if (p.approval) { p.approval_history ??= []; p.approval_history.push(p.approval); }
      p.previous_answers = p.answers || {}; p.answers = {};
    }
    Object.assign(p, { status, fingerprint: actual }); p.answers ??= {};
    // Assign own keys safely even when a question is named __proto__.
    for (const [key, value] of Object.entries(answers)) Object.defineProperty(p.answers, key, { value, enumerable: true, writable: true, configurable: true });
    if (status === 'approved') {
      if ((p.questions || []).some(q => !Object.hasOwn(p.answers, q))) throw Error('Answer release questions before approval, or record a needs-lhm decision');
      p.approved_fingerprint = actual; p.approval = { person, evidence, at: new Date().toISOString() };
    } else { delete p.approved_fingerprint; delete p.approval; p.decision = { person, evidence }; }
    save(root, reg); return reg;
  });
}
export function main(argv) {
  const [command, ...rest] = argv;
  if (!['scan', 'apply', 'review', 'render', 'fingerprint'].includes(command)) throw Error('Use scan, apply, review, render or fingerprint');
  const names = ['root', 'config', 'release', 'proposal', 'approval', 'answers', 'output', 'page-id', 'status', 'person', 'evidence', 'fingerprint'], args = {};
  for (let i = 0; i < rest.length; i += 2) {
    const key = rest[i].replace(/^--/, '');
    if (!rest[i].startsWith('--') || !names.includes(key) || rest[i + 1] === undefined || Object.hasOwn(args, key)) throw Error('Invalid or duplicate argument: ' + rest[i]);
    args[key] = rest[i + 1];
  }
  if (!args.root) throw Error('--root is required');
  const root = fs.realpathSync(args.root);
  const managed = [REGISTER, CONFIG, PROJECT, LOCK, '.lhm-review/manifest.json', '.lhm-review/workflows.md', '.lhm-review/review_release.mjs', '.lhm-review/review_release.py'].map(p => safe(root, p));
  if (args.output) {
    const requested = path.resolve(args.output);
    // Accept the caller's root spelling (e.g. /var on macOS) without following
    // symlinks below that root. Check canonical destinations before mutation.
    let rel = path.relative(path.resolve(args.root), requested);
    if (rel.startsWith('..' + path.sep) || path.isAbsolute(rel)) rel = path.relative(root, requested);
    const out = safe(root, rel.split(path.sep).join('/'));
    args.output = out;
    if (managed.includes(out)) throw Error('Output cannot overwrite managed review records');
  }
  const load = name => { if (!args[name]) throw Error('--' + name + ' is required'); return JSON.parse(fs.readFileSync(args[name], 'utf8')); };
  let result;
  if (command === 'scan') result = propose(root, load('config'), load('release'));
  else if (command === 'apply') result = applyProposal(root, load('proposal'), load('approval'));
  else if (command === 'review') result = recordReview(root, args['page-id'], args.status, args.person, args.evidence, load('answers'), args.fingerprint);
  else if (command === 'fingerprint') {
    const p = readRegister(root).pages.find(p => p.id === args['page-id']);
    if (!p) throw Error('Unknown page ID');
    result = { fingerprint: fingerprint(root, [...p.sources, ...p.dependencies]) };
  } else result = locked(root, () => {
    const reg = readRegister(root), file = safe(root, PROJECT);
    fs.mkdirSync(path.dirname(file), { recursive: true }); atomicWrite(file, renderProject(reg)); return reg;
  });
  const output = JSON.stringify(result, null, 2) + '\n';
  if (args.output) atomicWrite(path.resolve(args.output), output); else process.stdout.write(output);
}
if (process.argv[1] && fs.realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try { main(process.argv.slice(2)); }
  catch (e) { process.stderr.write('Review operation stopped: ' + e.message + '\n'); process.exitCode = 2; }
}
