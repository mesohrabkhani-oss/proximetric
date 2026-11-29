"""PROXIMETRIC 03: symmetric pairwise interval constraints, deterministic heuristic.
All distances in metres. No third-party Python dependencies.
"""
import math, random, json
from itertools import combinations

NAMES=('Intimate','Personal','Social','Public')
LOW=(.40,.45,1.20,3.70)
HIGH=(.45,1.20,3.70,math.inf)
EDGE=.25
BODY=.40
# Interior safety margin for the numerical search, not a Hall threshold.
MARGIN=.0002
TOL=1e-7
MAX_N=16

def validate(matrix, aspect):
    if not isinstance(matrix,list) or not 2<=len(matrix)<=MAX_N:
        raise ValueError('Use 2 to 16 people.')
    n=len(matrix)
    if any(not isinstance(row,list) or len(row)!=n for row in matrix):
        raise ValueError('Matrix must be square.')
    for i in range(n):
        for j in range(n):
            v=matrix[i][j]
            if i==j:
                if v is not None: raise ValueError('Diagonal must be null.')
            elif type(v) is not int or v not in range(4) or v!=matrix[j][i]:
                raise ValueError('Every pair needs one symmetric zone (0–3).')
    if type(aspect) not in (int,float) or not math.isfinite(aspect) or not 1<=aspect<=5:
        raise ValueError('Aspect ratio must be between 1 and 5.')
    return n,float(aspect)

def constraints(matrix):
    return [(i,j,LOW[matrix[i][j]],HIGH[matrix[i][j]]) for i,j in combinations(range(len(matrix)),2)]

def triangle_conflict(m):
    # A certificate using true bounds; strict upper endpoints only strengthen it.
    n=len(m)
    for i,j in combinations(range(n),2):
        lo=LOW[m[i][j]]
        for k in range(n):
            if k in (i,j):continue
            h1,h2=HIGH[m[i][k]],HIGH[m[j][k]]
            if math.isfinite(h1+h2) and lo>=h1+h2-TOL and lo>=h1+h2:
                return [i+1,k+1,j+1]
    return None

def valid(p,cs):
    for i,j,lo,hi in cs:
        d=math.hypot(p[i][0]-p[j][0],p[i][1]-p[j][1])
        if d<lo-TOL or d>=hi: return False
    return True

def envelope(p,aspect):
    # Horizontal long side; rectangle has exact specified aspect and edge margin.
    xs=[q[0] for q in p];ys=[q[1] for q in p]
    w=max(xs)-min(xs)+2*EDGE;h=max(ys)-min(ys)+2*EDGE
    w=max(w,aspect*h);h=w/aspect
    cx=(max(xs)+min(xs))/2;cy=(max(ys)+min(ys))/2
    return [cx-w/2,cy-h/2,cx+w/2,cy+h/2]

def area(b):return (b[2]-b[0])*(b[3]-b[1])

def orient(p,a):
    best=None;ba=math.inf
    for k in range(36):
        t=math.pi*k/36;c=math.cos(t);s=math.sin(t)
        q=[[x*c-y*s,x*s+y*c] for x,y in p];b=envelope(q,a);v=area(b)
        if v<ba: best,ba=q,v
    return best,ba

def project(p,cs,rng,sweeps,box=None):
    """Alternating pair-distance projections, optionally inside fixed box.
    Search uses slightly interior intervals; returned layouts checked separately.
    """
    p=[list(q) for q in p];order=list(cs)
    if box:
        hx,hy=box
        def clamp(q):q[0]=max(-hx,min(hx,q[0]));q[1]=max(-hy,min(hy,q[1]))
        for q in p:clamp(q)
    for step in range(sweeps):
        rng.shuffle(order)
        for i,j,lo,hi in order:
            a,b=p[i],p[j];dx=b[0]-a[0];dy=b[1]-a[1];d=math.hypot(dx,dy)
            low=lo+MARGIN;high=hi-MARGIN
            if low<=d<=high:continue
            if d<1e-12:
                t=rng.random()*math.tau;dx,dy,d=math.cos(t),math.sin(t),1.;target=low;delta=target/2
            else:
                target=low if d<low else high;delta=(target-d)/(2*d)
            a[0]-=delta*dx;a[1]-=delta*dy;b[0]+=delta*dx;b[1]+=delta*dy
            if box:clamp(a);clamp(b)
        if step%5==0 and valid(p,cs):return p
    return p if valid(p,cs) else None

def initial(n,cs,rng,k):
    avg=sum((lo+hi)/2 if math.isfinite(hi) else lo+.3 for _,_,lo,hi in cs)/len(cs)
    if k%3==0:
        radius=max(.3,avg*n/(2*math.pi));labels=list(range(n));rng.shuffle(labels)
        return [[radius*math.cos(math.tau*j/n),radius*math.sin(math.tau*j/n)] for j in labels]
    if k%3==1:
        return [[rng.uniform(-avg,avg),rng.uniform(-avg,avg)] for _ in range(n)]
    # Build a distance-aware initial chain by placing each new person on sampled points.
    p=[[0.,0.]];bounds={(i,j):(lo,hi) for i,j,lo,hi in cs}
    for j in range(1,n):
        def penalty(q):
            v=0.
            for i,r in enumerate(p):
                lo,hi=bounds[i,j];d=math.hypot(q[0]-r[0],q[1]-r[1]);v+=max(lo-d,0,d-hi)**2
            return v
        cand=[]
        for _ in range(90):
            i=rng.randrange(j);lo,hi=bounds[i,j];r=rng.uniform(lo,hi if math.isfinite(hi) else lo+2);t=rng.random()*math.tau
            cand.append([p[i][0]+r*math.cos(t),p[i][1]+r*math.sin(t)])
        p.append(min(cand,key=penalty))
    return p

def solve(matrix,aspect=2):
    n,a=validate(matrix,aspect);cs=constraints(matrix);rng=random.Random(7331)
    common={'matrix':matrix,'occupancy':n,'target_aspect':a,'separation':BODY,'edge':EDGE,'pair_count':len(cs)}
    conflict=triangle_conflict(matrix)
    if conflict:
        return dict(common,status='infeasible',message=f'Triangle contradiction: P{conflict[0]}–P{conflict[1]}–P{conflict[2]}. The two shorter upper bounds cannot reach the third lower bound.',certificate=conflict)
    best=None;bestarea=math.inf;feasible=0;attempts=0;baseline=None
    for k in range(24):
        attempts+=1;p=project(initial(n,cs,rng,k),cs,rng,420)
        if p is None:continue
        feasible+=1;p,v=orient(p,a)
        if baseline is None:baseline=v
        if v<bestarea:best,bestarea=p,v
    if best is None:
        return dict(common,status='not_found',message='No valid layout found within the search budget. This does not prove infeasibility. Review the pairwise zones.',attempts=attempts)
    # Tighten the room by repeated bounded projections; keep every validated improvement.
    for factor in (.88,.94,.97,.985):
        failures=0
        for _ in range(12):
            b=envelope(best,a);cx=(b[0]+b[2])/2;cy=(b[1]+b[3])/2
            w=(b[2]-b[0])*factor;h=w/a
            if min(w,h)<=2*EDGE:break
            p=[[ (x-cx)*factor,(y-cy)*factor] for x,y in best]
            attempts+=1;q=project(p,cs,rng,360,(w/2-EDGE,h/2-EDGE))
            if q is None:
                failures+=1
                if failures>=3:break
                continue
            feasible+=1;q,v=orient(q,a)
            if v<bestarea-1e-9:best,bestarea=q,v;failures=0
            else:break
    b=envelope(best,a);w=b[2]-b[0];h=b[3]-b[1]
    if not valid(best,cs):raise RuntimeError('Internal geometry validation failed.')
    if any(not (b[0]+EDGE-TOL<=x<=b[2]-EDGE+TOL and b[1]+EDGE-TOL<=y<=b[3]-EDGE+TOL) for x,y in best):raise RuntimeError('Envelope validation failed.')
    pairs=[{'i':i+1,'j':j+1,'zone':matrix[i][j],'distance':math.hypot(best[i][0]-best[j][0],best[i][1]-best[j][1])} for i,j,_,_ in cs]
    return dict(common,status='ok',area=w*h,width=h,length=w,area_per_person=w*h/n,bounds=b,points=[{'id':i+1,'x':p[0],'y':p[1]} for i,p in enumerate(best)],pairs=pairs,baseline_area=baseline,attempts=attempts,feasible_candidates=feasible,actual_aspect=w/h)

def solve_json(payload):
    d=json.loads(payload);return json.dumps(solve(d['matrix'],d['aspect']),allow_nan=False)
