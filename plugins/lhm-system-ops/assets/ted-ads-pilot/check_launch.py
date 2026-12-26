"""Run the offline fixture through the installed MCP launcher and inspect flags only."""
import json
from pathlib import Path
import subprocess
import sys
import os

HERE = Path(__file__).resolve().parent
FLAG = b'--disable-blink-features=AutomationControlled'


def check():
    runtime=Path('/run/lhm-ted-ads-browser-fixture')
    if os.geteuid()==0 or Path(os.environ['RUNTIME_DIRECTORY'])!=runtime or 'STATE_DIRECTORY' in os.environ:
        raise RuntimeError('Only the offline temporary service can run this test')
    env=dict(DISPLAY=':73',XAUTHORITY=os.environ['CREDENTIALS_DIRECTORY']+'/xauth',
             HOME=str(runtime),XDG_RUNTIME_DIR=str(runtime),PATH='/usr/local/bin:/usr/bin:/bin',LANG='C.UTF-8')
    args=['/opt/lhm-desktop/node_modules/.bin/playwright-mcp','--browser','chrome','--sandbox',
          '--config',str(HERE/'playwright.json'),'--user-data-dir',str(runtime/'empty'),
          '--idle-timeout','3600000','--output-dir',str(runtime)]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,env=env,cwd=runtime,text=True)
    def request(method,params,seq=None):
        msg=dict(jsonrpc='2.0',method=method,params=params)
        if seq:
            msg['id']=seq
        proc.stdin.write(json.dumps(msg)+'\n')
        proc.stdin.flush()
        if not seq:
            return
        for line in proc.stdout:
            response=json.loads(line)
            if response.get('id')==seq:
                if 'error' in response or response['result'].get('isError'):
                    raise RuntimeError('Offline browser failed')
                return
        raise RuntimeError('No browser response')
    try:
        request('initialize',dict(protocolVersion='2025-06-18',capabilities={},
                                  clientInfo=dict(name='offline-fixture',version='1')),1)
        request('notifications/initialized',{})
        request('tools/call',dict(name='browser_navigate',arguments={'url':'about:blank'}),2)
        group=Path('/proc/self/cgroup').read_text().strip().split('::')[-1].lstrip('/')
        found=False
        for pid in (Path('/sys/fs/cgroup')/group/'cgroup.procs').read_text().splitlines():
            path=Path('/proc')/pid
            try:
                if (path/'comm').read_text().strip()!='chrome':
                    continue
                flags=(path/'cmdline').read_bytes().split(b'\0')
            except FileNotFoundError:
                continue
            if any(x.startswith(b'--type=') for x in flags):
                continue
            found=True
            if any(x in flags for x in (FLAG,b'--no-sandbox',b'--test-type')):
                raise RuntimeError('Unexpected Chrome launch override')
        if not found:
            raise RuntimeError('No main Chrome process')
        print('Offline MCP launched Chrome without the unsupported flag or sandbox bypass.')
    finally:
        proc.stdin.close()
        proc.wait(timeout=12)
        proc.stdout.close()


if __name__=='__main__':
    if sys.argv[1:]==['fixture']:
        check()
    else:
        import desktop_session as d
        cmd=d.command(True,True)
        cmd[-2]=str(HERE/'check_launch.py')
        subprocess.run(cmd,check=True,timeout=65)
