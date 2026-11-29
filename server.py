"""Local, offline preview. Run python server.py and open the printed URL."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json
import os
from model import solve

class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path != '/api/solve': self.send_error(404);return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=2048:raise ValueError('Invalid request size')
            data=json.loads(self.rfile.read(size));result=solve(data['counts'],data['aspect']) if isinstance(data,dict) else solve(data);status=200
        except (ValueError,TypeError,KeyError) as e:result={'error':str(e)};status=400
        data=json.dumps(result,allow_nan=False).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    print('Open http://127.0.0.1:8765/?local=1',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
