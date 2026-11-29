import pickle,math,collections,os
e,b,t=pickle.load(open('parsed.pkl','rb')); P=pickle.load(open('prims.pkl','rb'))
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
def color(i): return (g1(e[i],62) or '').strip()
TOL=0.035; G=0.25
# discs
discs=[]
for i,x in enumerate(e):
    if x['type']=='HATCH' and color(i)=='2':
        g=x['g']
        for k in range(len(g)-3):
            if g[k][0]==72 and g[k][1].strip()=='2' and g[k+1][0]==10:
                d={c:float(v) for c,v in g[k+1:k+6] if c in(10,20,40)}
                discs.append((i,d[10],d[20],d[40]))
disc_ents={d[0] for d in discs}
segs=[(p[0],p[2],p[3],p[4],p[5]) for p in P if p[1]=='seg' and p[0] not in disc_ents]
istb=[(len(p)>7 and p[7]=='tb') for p in P if p[1]=='seg' and p[0] not in disc_ents]
flags=[(p[6] if len(p)>6 else (True,True)) for p in P if p[1]=='seg' and p[0] not in disc_ents]
grid=collections.defaultdict(list)
def cells(x1,y1,x2,y2,pad):
    for gx in range(int(math.floor((min(x1,x2)-pad)/G)),int(math.floor((max(x1,x2)+pad)/G))+1):
        for gy in range(int(math.floor((min(y1,y2)-pad)/G)),int(math.floor((max(y1,y2)+pad)/G))+1):
            yield (gx,gy)
for k,s in enumerate(segs):
    for c in cells(*s[1:],TOL): grid[c].append(k)
def proj(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
    if L==0: return 0,math.hypot(px-x1,py-y1)
    u=((px-x1)*dx+(py-y1)*dy)/L; uc=max(0,min(1,u))
    return u,math.hypot(px-x1-uc*dx,py-y1-uc*dy)
params=[ {0.0,1.0} for _ in segs]
tlinks=[]
for k,(i,x1,y1,x2,y2) in enumerate(segs):
    for fl,(px,py) in zip(flags[k],((x1,y1),(x2,y2))):
        if not fl: continue
        for k2 in grid[(int(math.floor(px/G)),int(math.floor(py/G)))]:
            if k2==k: continue
            u,d=proj(px,py,*segs[k2][1:])
            if d<=TOL:
                uc=max(0.0,min(1.0,u))
                if 0<uc<1: params[k2].add(uc)
                x1b,y1b,x2b,y2b=segs[k2][1:]
                tlinks.append(((px,py),(x1b+(x2b-x1b)*uc,y1b+(y2b-y1b)*uc)))
# RULE SGAP (Unaizah 33, SGAP=<gap>): an 'S' letter (fuse/sectionalizer) written in a gap of the line:
# the two line ends on either side of the S text box join through it (only when both ends point into the box, collinear).
SG=float(os.environ.get('SGAP','0') or 0)
nsg=0
if SG>0:
    LT0=('LINE','LWPOLYLINE')
    sbox={}
    for k,(i,x1,y1,x2,y2) in enumerate(segs):
        if istb[k] and e[i]['type'] in('MTEXT','TEXT'):
            q=sbox.setdefault(i,[9e9,9e9,-9e9,-9e9]); q[0]=min(q[0],x1,x2); q[1]=min(q[1],y1,y2); q[2]=max(q[2],x1,x2); q[3]=max(q[3],y1,y2)
    eg=collections.defaultdict(list)
    for k,(i,x1,y1,x2,y2) in enumerate(segs):
        if e[i]['type'] not in LT0: continue
        L=math.hypot(x2-x1,y2-y1)
        if L<1e-9: continue
        for (px,py),(ox,oy) in (((x1,y1),(x2,y2)),((x2,y2),(x1,y1))):
            eg[(int(px//0.5),int(py//0.5))].append((px,py,(px-ox)/L,(py-oy)/L))
    for i,(x0,y0,x1_,y1_) in sbox.items():
        cx,cy=(x0+x1_)/2,(y0+y1_)/2; R=max(x1_-x0,y1_-y0)/2+SG
        ends=[]
        for a in(-1,0,1):
            for c in(-1,0,1):
                for (px,py,ux,uy) in eg.get((int(cx//0.5)+a,int(cy//0.5)+c),()):
                    if x0-SG<=px<=x1_+SG and y0-SG<=py<=y1_+SG and ((cx-px)*ux+(cy-py)*uy)>0: ends.append((px,py,ux,uy))
        for p in range(len(ends)):
            for q in range(p+1,len(ends)):
                ax,ay,ux,uy=ends[p]; bx_,by_,wx,wy=ends[q]
                if ux*wx+uy*wy>-0.99: continue
                vx,vy=bx_-ax,by_-ay
                if abs(vx*uy-vy*ux)<0.03 and vx*ux+vy*uy>0: tlinks.append(((ax,ay),(bx_,by_))); nsg+=1
    print('sgap joins',nsg)
# interior crossings between LINE/LWPOLYLINE segments
LT=('LINE','LWPOLYLINE')
def inter(a,bq):
    x1,y1,x2,y2=a; x3,y3,x4,y4=bq
    d=(x2-x1)*(y4-y3)-(y2-y1)*(x4-x3)
    if abs(d)<1e-12: return None
    u=((x3-x1)*(y4-y3)-(y3-y1)*(x4-x3))/d; v=((x3-x1)*(y2-y1)-(y3-y1)*(x2-x1))/d
    if 0<u<1 and 0<v<1: return u,v
    return None
ncross=0
for c,ks in grid.items():
    ks=[k for k in ks if e[segs[k][0]]['type'] in LT]
    for a in range(len(ks)):
        for bb_ in range(a+1,len(ks)):
            k1,k2=ks[a],ks[bb_]
            if segs[k1][0]==segs[k2][0]: continue
            r=inter(segs[k1][1:],segs[k2][1:])
            if r: params[k1].add(r[0]); params[k2].add(r[1]); ncross+=1
print('crossings',ncross)
cut=[[] for _ in segs]
dgrid=collections.defaultdict(list)
for di,(i,cx,cy,r) in enumerate(discs):
    for c in cells(cx-r,cy-r,cx+r,cy+r,TOL): dgrid[c].append(di)
for k,(i,x1,y1,x2,y2) in enumerate(segs):
    cand=set()
    for c in cells(x1,y1,x2,y2,0): cand.update(dgrid.get(c,()))
    for di in cand:
        _,cx,cy,r=discs[di]; R=r+TOL
        dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
        if L==0: continue
        u,d=proj(cx,cy,x1,y1,x2,y2)
        if d>R: continue
        uu=((cx-x1)*dx+(cy-y1)*dy)/(L*L)
        h=math.sqrt(max(0,R*R-d*d))/L
        a,bq=uu-h,uu+h
        if bq<0 or a>1: continue
        cut[k].append((max(0,a),min(1,bq),di))
        params[k].add(max(0,a)); params[k].add(min(1,bq))
node_id={}; ncoord=[]
STOL=0.002
def node(x,y):
    key=(round(x/STOL),round(y/STOL))
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            n=node_id.get((key[0]+dx,key[1]+dy))
            if n is not None: return n
    n=len(ncoord); node_id[key]=n; ncoord.append((x,y)); return n
sub=[]  # (ent, n1, n2, x1,y1,x2,y2,tb)
disc_touch=collections.defaultdict(set)
for k,(i,x1,y1,x2,y2) in enumerate(segs):
    ps=sorted(params[k])
    for a,bq in zip(ps,ps[1:]):
        if bq-a<1e-9: continue
        m=(a+bq)/2
        inside=[di for (ca,cb,di) in cut[k] if ca-1e-9<=m<=cb+1e-9]
        ax,ay=x1+(x2-x1)*a,y1+(y2-y1)*a; bx,by=x1+(x2-x1)*bq,y1+(y2-y1)*bq
        n1,n2=node(ax,ay),node(bx,by)
        if inside:
            for di in inside: disc_touch[di].update((n1,n2))
            continue
        sub.append((i,n1,n2,ax,ay,bx,by,istb[k]))
zl=[(node(*a),node(*b_)) for a,b_ in tlinks]
zl=[(a,b_) for a,b_ in zl if a!=b_]
print('zlinks',len(zl))
print(len(discs),len(sub),len(ncoord))
TOLI=0.05
ins_types=('INSERT','MTEXT','TEXT')
iseg=[(k,s) for k,s in enumerate(segs) if e[s[0]]['type'] in ins_types]
ig=collections.defaultdict(list)
for k,s in iseg:
    for c in cells(*s[1:],TOLI): ig[c].append(k)
links=collections.defaultdict(set)
for (i,n1,n2,x1,y1,x2,y2,_tb) in sub:
    if e[i]['type'] in ins_types: continue
    for n,(px,py) in ((n1,(x1,y1)),(n2,(x2,y2))):
        for k2 in ig.get((int(math.floor(px/G)),int(math.floor(py/G))),()):
            j=segs[k2][0]
            if proj(px,py,*segs[k2][1:])[1]<=TOLI: links[n].add(j)
pickle.dump(dict(discs=discs,sub=sub,ncoord=ncoord,disc_touch=dict(disc_touch),zlinks=zl,links=dict(links)),open('g2.pkl','wb'))
print('links',len(links))
