"""Loopback-only HTTPS-upstream facade; capability binds one task/client/property."""
import hashlib
import hmac
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from gsc_registry import binding
from gsc_cloud_readonly import QUERY, INSPECT
from gsc_composio_transport import Transport


class Bridge:
    def __init__(self, registry, capabilities, factory):
        self.registry, self.capabilities, self.factory = registry, capabilities, factory

    def dispatch(self, bearer, route, arguments):
        if not isinstance(bearer,str) or not 32 <= len(bearer) <= 256:
            raise PermissionError('Invalid capability')
        digest=hashlib.sha256(bearer.encode()).hexdigest()
        matches=[c for c in self.capabilities if hmac.compare_digest(c['token_sha256'],digest)]
        if len(matches)!=1:
            raise PermissionError('Invalid capability')
        cap=matches[0]
        if cap.get('enabled') is not True or type(cap.get('expires_at')) is not int or cap['expires_at'] <= time.time():
            raise PermissionError('Disabled capability')
        if not isinstance(arguments,dict) or 'site_url' in arguments:
            raise ValueError('Property is fixed by the task capability')
        tool={'/v1/search-analytics':QUERY,'/v1/url-inspection':INSPECT}.get(route)
        if tool is None:
            raise ValueError('Unsupported read-only route')
        b=binding(self.registry,client_id=cap['client_id'],property_url=cap['property_url'],identity=cap['identity'])
        result=self.factory(b).call(tool,{**arguments,'site_url':b['property_url']})
        return {'task_id':cap['task_id'],'instruction_message_id':cap['instruction_message_id'],
                'client_id':cap['client_id'],'property_url':b['property_url'],'data':result}


def handler(bridge):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass  # No request headers, credentials, arguments or data in access logs.

        def do_POST(self):
            self.connection.settimeout(40)
            auth=self.headers.get('Authorization','')
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=32768 or not auth.startswith('Bearer '):
                    raise PermissionError()
                body=json.loads(self.rfile.read(size))
                result=bridge.dispatch(auth[7:],self.path,body)
                code=200
            except PermissionError:
                code,result=401,{'error':'unauthorised'}
            except (ValueError,KeyError,TypeError):
                code,result=400,{'error':'invalid bounded request'}
            except Exception:
                code,result=502,{'error':'upstream check failed'}
            raw=json.dumps(result).encode()
            self.send_response(code)
            self.send_header('Content-Type','application/json')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
    return Handler


def main():
    # systemd LoadCredential keeps Composio key and bearer hashes outside the VM.
    credentials=Path(os.environ['CREDENTIALS_DIRECTORY'])
    config=json.loads((credentials/'bridge.json').read_text())
    bridge=Bridge(config['registry'],config['capabilities'],
                  lambda b:Transport(credentials/'composio.key',binding=b).facade())
    # Public exposure must be an explicitly approved HTTPS proxy, never this bind.
    ThreadingHTTPServer(('127.0.0.1',8743),handler(bridge)).serve_forever()


if __name__=='__main__':
    main()
