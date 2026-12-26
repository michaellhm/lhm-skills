"""One attended connection. Only an enrolled Ads console can reopen the private profile."""
import json
from pathlib import Path
import select
import subprocess
import time
import sys
import desktop_session as desktop


class Session:
    def __init__(self,c,*,attended=False):
        self.persistent = attended and desktop.enrolled(c)
        self.until = c["until"]
        self.target=json.dumps({k:c[k] for k in ('customer','name','conversion','label')})
        self.js=Path(__file__).with_name('ads.js').read_text()
        self.seq=0
        self.conversion=c['conversion']
        self.settings=False
        self.attested=False

    def __enter__(self):
        self.deadline = time.monotonic() + desktop.LIMIT
        self.proc=subprocess.Popen(desktop.command(self.persistent),
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,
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
            self.proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.proc.terminate()
            self.proc.wait(timeout=15)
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
        # Responses stay in memory. The operator never exports profile data.
        for item in result['content']:
            text=item.get('text','')
            if text.startswith('### Result\n'):
                return json.loads(text.splitlines()[1])
        raise ValueError('No browser result')

    def probe(self):
        # A probe only establishes browser availability. It cannot select or save.
        return 'waiting_for_google' if self.act('ready')!='ready' else 'browser_review_required'

    def ready(self, heartbeat):
        profile = 'Reusable Ted Ads profile' if self.persistent else 'Temporary Chrome profile'
        print(profile + '. Up to one hour from launch. Sign in only if Google asks. '
              'Select the approved customer and open the exact conversion. '
              'Type check for read-only status, cancel to stop, or press Return to continue.',
              flush=True)
        next_check = time.monotonic() + 300
        while self.proc.poll() is None:
            now = time.monotonic()
            left = min(self.deadline - now, self.until - time.time() - 120)
            if left <= 0:
                return False
            if now >= next_check:
                next_check = now + 300
                heartbeat()
                continue
            if not select.select([sys.stdin], [], [], min(left, next_check-now))[0]:
                continue
            line = sys.stdin.readline()
            if not line or time.monotonic() >= self.deadline or time.time()+120 >= self.until:
                return False
            if line.strip() == 'check':
                print('Ads page:', self.act('ready'), flush=True)
                continue
            if self.persistent and line.strip()=='inspect':
                print('Settings:',self.act('attended_inspect'),flush=True)
                continue
            if self.persistent and line=='prepare '+self.conversion+'\n':
                result=self.act('attended_inspect')
                if result!='primary_ready':
                    print('Settings:',result,flush=True)
                    continue
                self.settings=True
                return True
            # The original path only accepts a bare Return.
            return line in ('\n', '\r\n') and self.act('ready')=='ready'
        return False

    def review_settings(self):
        # Never accept Return or a previous console command as final review.
        import secrets
        if not self.persistent or self.act('attended_select')!='selected':
            return False
        time.sleep(1.5)
        if self.act('attended_confirm')!='confirmed':
            return False
        challenge='save '+self.conversion+' '+secrets.token_hex(3)
        print('Secondary selected only. Verify the exact action and editor on screen. '
              'Within 120 seconds type '+challenge+' or cancel.',flush=True)
        end=min(time.monotonic()+120,self.deadline-90,time.monotonic()+self.until-time.time()-120)
        if not select.select([sys.stdin],[],[],max(0,end-time.monotonic()))[0]:
            return False
        line=sys.stdin.readline()
        self.attested=(time.monotonic()<end and line==challenge+'\n'
                       and self.act('attended_confirm')=='confirmed')
        return self.attested

    def prepare(self):
        if self.settings:
            return self.review_settings()
        for step,ok in [('open','opened'),('settings','settings'),('edit','edit'),
                        ('expand','expand'),('select','selected')]:
            if self.act(step)!=ok:
                return False
            time.sleep(1.5)
        return True

    def confirm(self):
        if self.settings:
            return (self.attested and self.persistent and time.monotonic()<self.deadline
                    and self.act('attended_confirm')=='confirmed')
        return self.act('confirm')=='confirmed'

    def save_once(self):
        step='save'
        if self.settings:
            if not self.attested or not self.persistent or time.monotonic()>=self.deadline:
                raise RuntimeError('Attended review required')
            self.attested=False
            step='attended_save'
        if self.act(step)!='submitted':
            raise RuntimeError('No confirmed submission')
