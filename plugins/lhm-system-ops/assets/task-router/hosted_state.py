"""Durable hosted dispatch reservation. Ambiguous launches are never retried."""
import fcntl
import json
import os
import re
from pathlib import Path


class HostedState:
    def __init__(self, root):
        self.root=Path(root)
        self.root.mkdir(mode=0o700,parents=True,exist_ok=True)

    def reserve(self, task_id, instruction_id, target, launch):
        if type(task_id) is not int or task_id <= 0 or not re.fullmatch(r'dm[1-9][0-9]*',instruction_id):
            raise ValueError('Durable task/instruction identity required')
        if target not in {'claude_cloud','codex_cloud','antigravity'}:
            raise ValueError('Explicit hosted target required')
        path=self.root/(str(task_id)+'.json')
        with (self.root/(str(task_id)+'.lock')).open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if path.exists():
                old=json.loads(path.read_text())
                if old['instruction_id'] != instruction_id or old['target'] != target:
                    raise ValueError('Task already reserved; reconcile existing executor')
                return old
            state={'task_id':task_id,'instruction_id':instruction_id,'target':target,'status':'launch_unknown'}
            # Persist before external call. Crash/timeout after submit requires
            # provider reconciliation, never an automatic second launch.
            self._write(path,state)
            receipt=launch()
            if receipt.get('status') not in {'submitted','failed','needs_setup','launch_unknown'}:
                raise ValueError('Unverified launch receipt')
            state.update(receipt)
            # External adapters cannot replace the immutable dispatch identity.
            state.update(task_id=task_id,instruction_id=instruction_id,target=target)
            self._write(path,state)
            return state

    def observe(self, task_id, instruction_id, target, receipt):
        path=self.root/(str(task_id)+'.json')
        with (self.root/(str(task_id)+'.lock')).open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            old=json.loads(path.read_text())
            if old['instruction_id']!=instruction_id or old['target']!=target:
                raise ValueError('Observed executor differs from reservation')
            if old.get('thread_id') and old['thread_id']!=receipt.get('thread_id'):
                raise ValueError('Observed Cloud thread changed; reconcile without relaunch')
            if receipt.get('status') not in {'running','needs_review','failed','launch_unknown'}:
                raise ValueError('Unsupported observed state')
            if old.get('status') in {'needs_review','failed'}:
                return old
            old.update(receipt)
            old.update(task_id=task_id,instruction_id=instruction_id,target=target)
            self._write(path,old)
            return old

    def _write(self,path,state):
        tmp=path.with_suffix('.tmp')
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:
            json.dump(state,f);f.flush();os.fsync(f.fileno())
        tmp.replace(path)
        fd=os.open(self.root,os.O_RDONLY)
        try:os.fsync(fd)
        finally:os.close(fd)
