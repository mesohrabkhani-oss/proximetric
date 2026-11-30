import unittest, io, json
from app import application
from model import solve

class AppTests(unittest.TestCase):
    def request(self, path, method='GET', data=None):
        body=json.dumps(data).encode() if data is not None else b''
        env={'PATH_INFO':path,'REQUEST_METHOD':method,'CONTENT_LENGTH':str(len(body)), 'CONTENT_TYPE':'application/json','wsgi.input':io.BytesIO(body)}
        headers=[]
        payload=b''.join(application(env,lambda s,h:headers.append((s,h))))
        return headers[0][0],payload
    def test_page(self):
        status,body=self.request('/')
        self.assertEqual(status,'200 OK')
        self.assertIn(b'/api/solve',body)
        for marker in (b'python-source',b'pyodide',b'def solve(',b'def project('): self.assertNotIn(marker,body)
    def test_theory_section(self):
        status,body=self.request("/")
        self.assertEqual(status,"200 OK")
        self.assertIn(b"03 / Theoretical foundation",body)
        self.assertIn(b"Proxemics: the language of human distance",body)
        self.assertNotIn(b"03 / Model assumptions",body)
        self.assertNotIn(b"04 / Computational method",body)
        self.assertIn(b"geometric only",body)
    def test_no_source_routes(self):
        for path in ('/model.py','/app.py','/test_model.py','/README.md','/.git/config','/public/index.html','/../model.py','/index.template'):
            self.assertEqual(self.request(path)[0],'404 Not Found')
    def test_valid_result(self):
        m=[[None,1],[1,None]]
        status,body=self.request('/api/solve','POST',{'matrix':m,'aspect':2})
        self.assertEqual(status,'200 OK');self.assertEqual(json.loads(body),solve(m,2))
    def test_invalid(self):
        self.assertEqual(self.request('/api/solve','POST',{'matrix':[],'aspect':2})[0],'400 Bad Request')
        self.assertEqual(self.request('/api/solve')[0],'405 Method Not Allowed')
    def test_conflict(self):
        m=[[None,0,3],[0,None,0],[3,0,None]]
        status,body=self.request('/api/solve','POST',{'matrix':m,'aspect':2})
        self.assertEqual(status,'200 OK');self.assertEqual(json.loads(body)['status'],'infeasible')
if __name__=='__main__':unittest.main()
