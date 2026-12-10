#!/usr/bin/env python3
"""Scoped future-report prompt update; no reviews, messages or schedule changes."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

WORKER_HASH = '4560ca26f29ec5973c5a327d54a72cb48dba98ca3fcc8306d28f7cfcbe369363'
DELIVERY_HASH = 'ef10630a569b8601cdbfdd958fed38955cff3892be2a1e4bb3e238836771cc2d'
RECAP = ('Include a short What we learned since last review section immediately after Highlights, '
         'about 60-120 words in three to five plain-language bullets: what we actually changed and expected, '
         'what worked, what did not, what is not applied or too early or cannot assess, and what that means '
         'for this review. A detailed table alone is not enough; put it below the recap. '
         'Preserve evidence gaps and do not invent expectations, implementation or causation. '
         'Include the same recap in the BasicOps Discussion after Performance summary and before Proposed actions. '
         'Keep the existing five-field ads_digest unchanged. ')
JOB_ID = 'b0ec0fbc005c'


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Live prompt contract changed; reconcile before updating')
    return text.replace(old, new, 1)


def build(worker, delivery, prompt, reference):
    marker = "gsc_system_prompt = "+chr(39)*3
    worker = once(worker, marker,
        'google_ads_user_prompt += ' + repr('\n\nFuture review commentary contract (place this recap before any detailed learning table):\n' + reference) + '\n\n' + marker)
    delivery = once(delivery, '\nREPORT CONTENT\n---\n{report}',
        '\nLearning recap for BasicOps: ' + RECAP + '\n\nREPORT CONTENT\n---\n{report}')
    prompt = once(prompt, "Include last month's changes and outcomes beside Highlights and use them in recommendations. ", RECAP + "Use the supporting change-outcome evidence in recommendations. ")
    compile(worker, 'lhm-claude-worker', 'exec')
    compile(delivery, 'lhm-monthly-delivery-dispatcher', 'exec')
    return worker, delivery, prompt


def atomic(path, text):
    temp = path.with_name(path.name + '.commentary.tmp')
    temp.write_text(text)
    shutil.copystat(path, temp)
    info = path.stat(); os.chown(temp, info.st_uid, info.st_gid)
    os.replace(temp, path)


def edit_cron(prompt):
    subprocess.run(['docker','exec','--user','hermes','-e',
        'HERMES_HOME=/opt/data/profiles/lhm_google_ads','hermes','hermes','cron','edit',
        JOB_ID,'--prompt',prompt],check=True,stdout=subprocess.DEVNULL)


def install(release, commit):
    if os.geteuid()!=0 or len(commit)!=40 or any(c not in '0123456789abcdef' for c in commit):
        raise ValueError('Root and verified full source commit required')
    reference=(release/'plugins/lhm-marketing-hub/skills/google-ads-monthly-review/references/learning-commentary.md').read_text()
    worker=Path('/usr/local/libexec/lhm-claude-worker')
    delivery=Path('/usr/local/libexec/lhm-monthly-delivery-dispatcher')
    for path, expected in [(worker,WORKER_HASH),(delivery,DELIVERY_HASH)]:
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError('Predecessor changed: '+path.name)
    jobs=Path('/home/hermes/.hermes/profiles/lhm_google_ads/cron/jobs.json')
    job=next(j for j in json.loads(jobs.read_text())['jobs'] if j['id']==JOB_ID)
    updated=build(worker.read_text(),delivery.read_text(),job['prompt'],reference)
    backup=Path('/var/lib/lhm-task-router')/('ads-commentary-backup-'+commit[:12]);backup.mkdir(mode=0o700)
    for path in (worker,delivery):shutil.copy2(path,backup/path.name)
    (backup/'cron-job.json').write_text(json.dumps(job,indent=2)+'\n')
    try:
        atomic(worker,updated[0]);atomic(delivery,updated[1]);edit_cron(updated[2])
        after=next(j for j in json.loads(jobs.read_text())['jobs'] if j['id']==JOB_ID)
        assert after['prompt']==updated[2]
        for field in ('enabled','schedule','deliver','model','provider'):
            assert after.get(field)==job.get(field),field
        assert worker.read_text()==updated[0] and delivery.read_text()==updated[1]
        receipt={'source_commit':commit,'job_id':JOB_ID,'schedule_and_delivery_settings_preserved':True,
                 'backup':str(backup),'worker_sha256':hashlib.sha256(worker.read_bytes()).hexdigest(),
                 'delivery_sha256':hashlib.sha256(delivery.read_bytes()).hexdigest(),
                 'existing_reports_rewritten':False,'reviews_started':False,'emails_sent':False}
        (backup/'installation-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print(json.dumps(receipt))
    except BaseException:
        atomic(worker,(backup/worker.name).read_text());atomic(delivery,(backup/delivery.name).read_text())
        edit_cron(job['prompt'])
        raise


if __name__=='__main__':install(Path(sys.argv[1]).resolve(),sys.argv[2])
