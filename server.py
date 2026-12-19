"""HTTP verification service: POST /verify {contract} -> verdict. Stdlib only."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from proofgate import verify
from repair import suggest
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        data=open('playground.html','rb').read(); self.send_response(200); self.send_header('Content-Type','text/html'); self.end_headers(); self.wfile.write(data)
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.path=='/verify':
            v=verify(body); out={"status":v.status,"counterexample":v.counterexample,"receipt":v.receipt}
        elif self.path=='/repair':
            fixed,added=suggest(body); out={"added":added,"contract":fixed,"status":verify(fixed).status}
        else: out={"error":"unknown path"}
        data=json.dumps(out).encode(); self.send_response(200)
        self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(data)
    def log_message(self,*a): pass
if __name__=='__main__': HTTPServer(('0.0.0.0',8787),H).serve_forever()
