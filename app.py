"""WSGI application: only the HTML and numerical API are publicly served."""
import json
from pathlib import Path
from model import solve

HTML = (Path(__file__).resolve().parent / 'public' / 'index.html').read_bytes()
MAX_BYTES = 16384

def application(environ, start_response):
    method = environ.get('REQUEST_METHOD', 'GET')
    path = environ.get('PATH_INFO', '/')
    def respond(status, payload, content_type='application/json; charset=utf-8', extra=()):
        if not isinstance(payload, bytes):
            payload = json.dumps(payload, allow_nan=False).encode('utf-8')
        headers = [('Content-Type', content_type), ('Content-Length', str(len(payload))),
                   ('X-Content-Type-Options', 'nosniff'), ('Cache-Control', 'no-store'),
                   ('Referrer-Policy', 'no-referrer'), ('X-Frame-Options', 'DENY'), *extra]
        start_response(status, headers)
        return [b'' if method == 'HEAD' else payload]
    if path in ('/', '/index.html') and method in ('GET','HEAD'):
        return respond('200 OK', HTML, 'text/html; charset=utf-8')
    if path == '/health' and method in ('GET','HEAD'):
        return respond('200 OK', {'status':'ok'})
    if path != '/api/solve':
        return respond('404 Not Found', {'error':'Not found'})
    if method != 'POST':
        return respond('405 Method Not Allowed', {'error':'Use POST'}, extra=(('Allow','POST'),))
    if environ.get('CONTENT_TYPE','').split(';')[0].strip().lower() != 'application/json':
        return respond('415 Unsupported Media Type', {'error':'Use application/json'})
    try:
        n = int(environ.get('CONTENT_LENGTH','0'))
    except (TypeError,ValueError):
        return respond('400 Bad Request', {'error':'Invalid request length'})
    if not 0 < n <= MAX_BYTES:
        return respond('413 Payload Too Large', {'error':'Invalid request size'})
    try:
        data = json.loads(environ['wsgi.input'].read(n))
        if not isinstance(data, dict) or set(data) != {'matrix','aspect'}:
            raise ValueError('Expected matrix and aspect.')
        result = solve(data['matrix'], data['aspect'])
        return respond('200 OK', result)
    except (ValueError,TypeError,KeyError,RecursionError) as exc:
        # Do not return arbitrary exception text or submitted source strings.
        return respond('400 Bad Request', {'error':'Invalid matrix or aspect. Use 2–16 occupants, symmetric zones and a ratio of 1–5.'})
    except Exception:
        return respond('500 Internal Server Error', {'error':'Calculation failed. Please retry.'})

if __name__ == '__main__':
    from wsgiref.simple_server import make_server
    print('Local preview: http://127.0.0.1:8765/', flush=True)
    with make_server('127.0.0.1', 8765, application) as server:
        server.serve_forever()
