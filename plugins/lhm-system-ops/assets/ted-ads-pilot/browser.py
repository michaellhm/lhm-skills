"""A single ephemeral MCP connection, accessible only to the scoped foreground pilot."""
import json
from pathlib import Path
import select
import subprocess
import time


class Session:
    def __init__(self,c):
        self.target=json.dumps({k:c[k] for k in ('customer','name','conversion','label')})
        self.js=Path(__file__).with_name('ads.js').read_text()
        self.seq=0

    def __enter__(self):
        self.proc=subprocess.Popen([
            'systemd-run','--quiet','--pipe','--collect','--wait','--unit=lhm-ted-ads-browser',
            '-p','User=claudeworker','-p','NoNewPrivileges=yes','-p','ProtectHome=yes',
            '-p','PrivateTmp=yes','-p','ProtectSystem=strict','-p','RuntimeMaxSec=1080',
            '-p','TemporaryFileSystem=/run/lhm-browser-job',
            '-p','BindReadOnlyPaths=/run/lhm-browser-private/agent.sock:/run/lhm-browser-job/agent.sock',
            '/opt/lhm-desktop/agent-stdio'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,text=True)
        try:
            self.rpc('initialize',dict(protocolVersion='2025-06-18',capabilities={},
                                       clientInfo=dict(name='ted-ads',version='1')))
            self.rpc('notifications/initialized',{},notify=True)
            self.tool('browser_navigate',{'url':'https://ads.google.com/aw/conversions'})
            return self
        except BaseException:
            self.__exit__()
            raise

    def __exit__(self,*args):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            self.proc.terminate()
            self.proc.wait(timeout=8)
        self.proc.stdout.close()

    def rpc(self,method,params,notify=False):
        req=dict(jsonrpc='2.0',method=method,params=params)
        if not notify:
            self.seq+=1
            req['id']=self.seq
        self.proc.stdin.write(json.dumps(req)+'\n')
        self.proc.stdin.flush()
        if notify:
            return
        deadline=time.monotonic()+45
        while time.monotonic()<deadline:
            if not select.select([self.proc.stdout],[],[],max(0,deadline-time.monotonic()))[0]:
                break
            response=json.loads(self.proc.stdout.readline(2_000_000))
            if response.get('id')==self.seq:
                return response['result']
        raise TimeoutError()

    def tool(self,name,args):
        result=self.rpc('tools/call',dict(name=name,arguments=args))
        if result.get('isError'):
            raise RuntimeError('MCP call failed')
        return result

    def act(self,step):
        code='() => ('+self.js+')('+self.target+','+json.dumps(step)+')'
        result=self.tool('browser_evaluate',{'function':code})
        # Never persist the page, URLs, tool responses, cookies or user text.
        for item in result['content']:
            text=item.get('text','')
            if text.startswith('### Result\n'):
                return json.loads(text.splitlines()[1])
        raise ValueError('No browser result')

    def probe(self):
        # A probe only establishes browser availability. It cannot select or save.
        return 'waiting_for_google' if self.act('ready')!='ready' else 'browser_review_required'

    def ready(self):
        print('Sign in to Google in the temporary Chrome window. Select the LHM Ads account, open '
              'Goals > Conversions > Summary and leave settings untouched. Return here and press '
              'Return to let Ted continue. The browser expires after five idle minutes.',flush=True)
        if input().strip():
            return False
        return self.act('ready')=='ready'

    def prepare(self):
        for step,ok in [('open','opened'),('settings','settings'),('edit','edit'),
                        ('expand','expand'),('select','selected')]:
            if self.act(step)!=ok:
                return False
            time.sleep(1.5)
        return True

    def confirm(self):
        return self.act('confirm')=='confirmed'

    def save_once(self):
        if self.act('save')!='submitted':
            raise RuntimeError('No confirmed submission')
