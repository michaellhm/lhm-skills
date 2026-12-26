from pathlib import Path
import hashlib
import sys

ORIGINAL='ea78d31066744d0b3cf632785c5bed8b96cf7e9543410252309ed54dc858499c'
MARK='    return Router(PROFILE, QUEUE, bridge.basicops)'
OVERLAY='''
class StatusRouter(Router):
    """Supplement provider status. This field never authorises work."""
    def status(self, task_id):
        result = super().status(task_id)
        import os, stat, time
        try:
            path = PROFILE/'task-router-state'/'ted-ads-pilot.status'
            fd = os.open(path, os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW)
            with os.fdopen(fd) as f:
                info = os.fstat(fd)
                if info.st_uid or not stat.S_ISREG(info.st_mode) or info.st_mode & 0o022 or info.st_size>2048:
                    return result
                view=json.load(f)
            if (view['request']==result['request_id'] and view['thread']==result['thread_id']
                    and view['task']==task_id and view['provider']=='claude'):
                if time.time()-view['checked_at']>900 and not view.get('stopped') and view['phase']!='secondary_verified':
                    view['phase']='stale_check_required'
                result['ted_supervision']=view
        except (OSError,KeyError,TypeError,ValueError):
            pass
        return result

'''

def patched(data):
    if hashlib.sha256(data).hexdigest()!=ORIGINAL:
        raise ValueError('Ted source drift')
    new=data.decode().replace('def instance():',OVERLAY+'def instance():').replace(MARK,MARK.replace('Router(', 'StatusRouter('))
    compile(new, 'server.py','exec')
    return new.encode()

if __name__=='__main__':
    sys.stdout.buffer.write(patched(Path(sys.argv[1]).read_bytes()))
