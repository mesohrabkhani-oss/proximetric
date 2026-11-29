"""PROXIMETRIC: deterministic reference-centred geometric packing prototype.
No dependencies beyond Python's standard library. Distances in metres.
"""
import math
import json
import random
from itertools import combinations

ZONES = ((0.0, .45), (.45, 1.20), (1.20, 3.70), (3.70, math.inf))
NAMES = ('Intimate', 'Personal', 'Social', 'Public')
LIMITS = (6, 12, 12, 12)
SEPARATION = .40
EDGE = .25
MAX_ASPECT = 2.5
EPS = 1e-8

def validate(counts):
    if not isinstance(counts, (tuple, list)) or len(counts) != 4:
        raise ValueError('Enter four whole-number counts.')
    if any(type(n) is not int or n < 0 for n in counts):
        raise ValueError('Counts must be non-negative whole numbers.')
    if counts[0] > 6:
        raise ValueError('More than six people in the intimate ring cannot fit around one reference person with the assumed 0.40 m separation.')
    if any(n > lim for n, lim in zip(counts, LIMITS)):
        raise ValueError('This prototype supports up to 12 people in each outer zone.')
    return tuple(counts)

def rect(points):
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    x0,y0,x1,y1=min(xs)-EDGE,min(ys)-EDGE,max(xs)+EDGE,max(ys)+EDGE
    w,h=x1-x0,y1-y0
    if w>MAX_ASPECT*h:
        pad=(w/MAX_ASPECT-h)/2; y0-=pad;y1+=pad
    elif h>MAX_ASPECT*w:
        pad=(h/MAX_ASPECT-w)/2; x0-=pad;x1+=pad
    return (x0,y0,x1,y1)

def area(b):
    return (b[2]-b[0])*(b[3]-b[1])

def fits(x,y,points):
    return all((x-p[0])**2+(y-p[1])**2 >= (SEPARATION-EPS)**2 for p in points)

def ring_baseline(counts, phases=(0,0,0,0)):
    # Constructive feasible starting point for all supported inputs.
    points=[(0.,0.,-1)]
    for z,(n,r,phase) in enumerate(zip(counts,(.44,.88,1.55,3.71),phases)):
        for j in range(n):
            theta=phase+math.tau*j/n
            points.append((r*math.cos(theta), r*math.sin(theta), z))
    return points

def rotated(points, a):
    c,s=math.cos(a),math.sin(a)
    return [(x*c-y*s,x*s+y*c,z) for x,y,z in points]

def hull(points):
    p=sorted(set((x,y) for x,y,_ in points))
    if len(p)<2: return p
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[]; hi=[]
    for q in p:
        while len(lo)>=2 and cross(lo[-2],lo[-1],q)<=0:lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(hi)>=2 and cross(hi[-2],hi[-1],q)<=0:hi.pop()
        hi.append(q)
    return lo[:-1]+hi[:-1]

def orient(points):
    # Test hull-edge orientations and padded rectangular envelopes.
    h=hull(points)
    angles=[0.]
    if len(h)>1:
        angles += [-math.atan2(v[1]-u[1],v[0]-u[0]) for u,v in zip(h,h[1:]+h[:1])]
    return min((rotated(points,a) for a in angles),key=lambda p:area(rect(p)))

def pool(z,phase):
    radii=((.401,.42,.44),(.46,.60,.75,.90,1.05,1.19),
           (1.21,1.45,1.75,2.10,2.50,3.0,3.45,3.69),
           (3.71,3.95,4.25,4.65,5.10,5.60,6.20)) [z]
    out=[]
    for r in radii:
        n=max(18, math.ceil(math.tau*r/.24))
        for i in range(n):
            a=phase+math.tau*i/n
            out.append((r*math.cos(a),r*math.sin(a),z))
    return out

def greedy(counts, rng, variant):
    points=[(0.,0.,-1)]
    for z,n in enumerate(counts):
        if not n:continue
        candidates=pool(z,rng.uniform(0,math.tau))
        rng.shuffle(candidates)
        for _ in range(n):
            x0,y0,x1,y1=rect(points)
            def score(p):
                x,y,_=p
                w=max(x1,x+EDGE)-min(x0,x-EDGE)
                h=max(y1,y+EDGE)-min(y0,y-EDGE)
                # Different search biases yield a variety of compact rectangles.
                return max(w,h/MAX_ASPECT)*max(h,w/MAX_ASPECT)+variant*(w+h)**2 + .002*(x*x+y*y)
            best=None; bestscore=math.inf
            for p in candidates:
                s=score(p)
                if s<bestscore and fits(p[0],p[1],points):
                    best,bestscore=p,s
            if best is None:return None
            points.append(best)
    return orient(points)

def check(points, counts):
    assert len(points)==1+sum(counts)
    assert sum(z==-1 for x,y,z in points)==1
    assert any(z==-1 and abs(x)<EPS and abs(y)<EPS for x,y,z in points)
    for z,n in enumerate(counts):
        assert sum(p[2]==z for p in points)==n
    for x,y,z in points:
        if z>=0:
            r=math.hypot(x,y); lo,hi=ZONES[z]
            assert lo-EPS<=r<hi+EPS
    for p,q in combinations(points,2):
        assert math.hypot(p[0]-q[0],p[1]-q[1])>=SEPARATION-EPS

def solve(counts):
    counts=validate(counts)
    rng=random.Random(2406)
    base=orient(ring_baseline(counts)); check(base,counts)
    best=base; evaluated=1
    if sum(counts):
        for i in range(12):
            p=orient(ring_baseline(counts,[rng.uniform(0,math.tau) for _ in range(4)]))
            check(p,counts);evaluated+=1
            if area(rect(p))<area(rect(best)):best=p
        for i in range(10):
            p=greedy(counts,rng,(0.,.025,.10)[i%3])
            if p is None:continue
            check(p,counts);evaluated+=1
            if area(rect(p))<area(rect(best)):best=p
    check(best,counts)
    b=rect(best);w=b[2]-b[0];h=b[3]-b[1];n=len(best)
    return {'counts':list(counts),'occupancy':n,'area':w*h,'width':w,'length':h,
            'area_per_person':w*h/n,'baseline_area':area(rect(base)),
            'candidates':evaluated,'bounds':list(b),
            'points':[{'x':x,'y':y,'zone':z} for x,y,z in best],
            'separation':SEPARATION,'edge':EDGE,'max_aspect':MAX_ASPECT,'algorithm':'deterministic ring + greedy search'}

def solve_json(counts_json):
    return json.dumps(solve(json.loads(counts_json)),allow_nan=False)

if __name__=='__main__':
    import sys
    print(json.dumps(solve([int(x) for x in sys.argv[1:]] if len(sys.argv)>1 else [2,4,6,3]),indent=2))
