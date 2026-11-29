import unittest, math, json
from model import solve, solve_json

def matrix(n,f):return [[None if i==j else f(min(i,j),max(i,j)) for j in range(n)] for i in range(n)]

class TestModel(unittest.TestCase):
    def check_geometry(self,r,m,a):
        self.assertEqual(r['status'],'ok');p=r['points'];n=len(m);self.assertEqual(len(p),n);self.assertEqual(len(r['pairs']),n*(n-1)//2)
        x0,y0,x1,y1=r['bounds'];self.assertAlmostEqual((x1-x0)/(y1-y0),a);self.assertAlmostEqual(r['area'],(x1-x0)*(y1-y0));self.assertAlmostEqual(r['area_per_person'],r['area']/n)
        self.assertLessEqual(r['area'],r['baseline_area']+1e-7)
        for q in p:
            self.assertGreaterEqual(q['x']-x0,.25-1e-7);self.assertGreaterEqual(x1-q['x'],.25-1e-7);self.assertGreaterEqual(q['y']-y0,.25-1e-7);self.assertGreaterEqual(y1-q['y'],.25-1e-7)
        lo=[.4,.45,1.2,3.7];hi=[.45,1.2,3.7,math.inf];lookup={(x['i'],x['j']):x for x in r['pairs']}
        for i in range(n):
            for j in range(i+1,n):
                d=math.hypot(p[i]['x']-p[j]['x'],p[i]['y']-p[j]['y']);z=m[i][j]
                self.assertGreaterEqual(d,lo[z]-1e-7);self.assertLess(d,hi[z]);self.assertAlmostEqual(d,lookup[i+1,j+1]['distance']);self.assertEqual(z,lookup[i+1,j+1]['zone'])
    def test_two_people_all_zones_ratios(self):
        for z in range(4):
            for a in (1,1.5,2,3,5):
                m=matrix(2,lambda i,j:z);self.check_geometry(solve(m,a),m,a)
    def test_mixed(self):
        for n in (4,6,10,16):
            for a in (1,2,5):
                m=matrix(n,lambda i,j:1 if i//2==j//2 else 2 if n<=6 else 3);self.check_geometry(solve(m,a),m,a)
    def test_all_social_and_public(self):
        for n,z in ((8,2),(12,3),(16,3)):
            m=matrix(n,lambda i,j:z);self.check_geometry(solve(m,2),m,2)
    def test_triangle_contradiction(self):
        m=matrix(3,lambda i,j:0 if j-i==1 else 3);r=solve(m,2);self.assertEqual(r['status'],'infeasible');self.assertNotIn('area',r)
    def test_search_failure(self):
        m=matrix(6,lambda i,j:0);r=solve(m,2);self.assertEqual(r['status'],'not_found');self.assertNotIn('area',r)
    def test_bad_inputs(self):
        for m,a in [([[None]],2),([[None,1],[2,None]],2),([[None,True],[True,None]],2),([[None,0],[0,None]],6),([[None,0],[0,None]],float('nan')),([[None,5],[5,None]],2)]:
            with self.assertRaises(ValueError):solve(m,a)
    def test_reproducibility_and_json(self):
        m=matrix(6,lambda i,j:1 if i//2==j//2 else 2);r=solve(m,2);self.assertEqual(r,solve(m,2));self.assertEqual(r,json.loads(solve_json(json.dumps({'matrix':m,'aspect':2}))))
if __name__=='__main__':unittest.main()
