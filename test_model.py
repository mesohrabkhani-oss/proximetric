import unittest, math, random
from itertools import combinations
from model import solve, validate, ZONES, SEPARATION, EDGE, MAX_ASPECT

class TestModel(unittest.TestCase):
    def test_invalid(self):
        for x in [[-1,0,0,0],[7,0,0,0],[0,13,0,0],[1.5,0,0,0],[True,0,0,0],[1,2]]:
            with self.assertRaises(ValueError):solve(x)
    def test_empty(self):
        r=solve([0,0,0,0]);self.assertEqual(r['occupancy'],1);self.assertAlmostEqual(r['area'],.25)
    def test_reproducible(self):
        self.assertEqual(solve([2,4,6,3]),solve([2,4,6,3]))
    def test_geometry(self):
        rng=random.Random(32)
        cases=[[6,12,12,12],[6,0,0,0],[0,12,0,0],[0,0,12,0],[0,0,0,12],[1,1,1,1],[2,4,6,3],[0,0,0,1],[0,1,0,0]]
        cases += [[rng.randrange(7),*(rng.randrange(13) for _ in range(3))] for _ in range(12)]
        for c in cases:
            with self.subTest(c=c):
                r=solve(c); p=r['points'];x0,y0,x1,y1=r['bounds']
                self.assertEqual(len(p),sum(c)+1)
                self.assertEqual([sum(t['zone']==z for t in p) for z in range(4)],c)
                self.assertEqual(sum(t['zone']==-1 for t in p),1)
                for t in p:
                    x,y=t['x'],t['y']; z=t['zone']
                    self.assertTrue(x0+EDGE-1e-8<=x<=x1-EDGE+1e-8 and y0+EDGE-1e-8<=y<=y1-EDGE+1e-8)
                    if z>=0:
                        lo,hi=ZONES[z]; self.assertTrue(lo<=math.hypot(x,y)<hi)
                    else:self.assertAlmostEqual(math.hypot(x,y),0)
                for a,b in combinations(p,2):self.assertGreaterEqual(math.hypot(a['x']-b['x'],a['y']-b['y']),SEPARATION-1e-8)
                self.assertAlmostEqual(r['area'],(x1-x0)*(y1-y0));self.assertLessEqual(max(r['width']/r['length'],r['length']/r['width']),MAX_ASPECT+1e-8)
                self.assertLessEqual(r['area'],r['baseline_area']+1e-8)
                self.assertAlmostEqual(r['area_per_person'],r['area']/len(p))
if __name__=='__main__': unittest.main(verbosity=2)
