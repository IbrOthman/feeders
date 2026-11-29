import os
import pickle,collections,math,sys
e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb'))
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
def color(i): return (g1(e[i],62) or '').strip()
sub=G2['sub']; ncoord=G2['ncoord']
def station(i): return (color(i)=='230' or (g1(e[i],2) or '').startswith('HVCB')) and i not in globals().get('_CONDUCT',()) and not (os.environ.get('STRISER')=='1' and (g1(e[i],2) or '').upper().startswith('RISER'))
nadj=collections.defaultdict(list)
ent_nodes=collections.defaultdict(set)
ELL={i for i,x in enumerate(e) if x['type']=='ELLIPSE'}
import os
OPEN={int(v) for v in os.environ.get('OPEN','').split(',') if v.strip()}
ELL|=OPEN
_BLK33={int(v) for v in os.environ.get('BLOCK','').split(',') if v.strip()}   # UBLOCK (Unaizah): entities cut from the graph (BUS B, SCECO border)
def _big(x):
    xs_=[float(v) for k,v in x['g'] if k==10]; ys_=[float(v) for k,v in x['g'] if k==20]
    return max(max(xs_)-min(xs_),max(ys_)-min(ys_))>0.5
FRAME={i for i,x in enumerate(e) if x['type']=='LWPOLYLINE' and int((g1(x,70) or '0').strip() or 0)&1 and _big(x)}
PMT={i:(float(g1(x,10)),float(g1(x,20))) for i,x in enumerate(e) if x['type']=='INSERT' and (g1(x,2) or '').upper().startswith('PMT')}
PMTU={}
for _si,_s in enumerate(sub):
    if _s[0] in PMT and not _s[7]:
        _px,_py=PMT[_s[0]]
        for (_ax,_ay),(_bx,_by) in (((_s[3],_s[4]),(_s[5],_s[6])),((_s[5],_s[6]),(_s[3],_s[4]))):
            if math.hypot(_ax-_px,_ay-_py)<0.005 and math.hypot(_bx-_ax,_by-_ay)>0.03:
                _L=math.hypot(_bx-_ax,_by-_ay); PMTU[_s[0]]=((_bx-_ax)/_L,(_by-_ay)/_L)
def _pmt_ok(si):
    i,n1,n2,x1,y1,x2,y2,tb=sub[si]
    px,py=PMT[i]
    if tb:
        ux,uy=PMTU.get(i,(0,0))
        return max((x1-px)*ux+(y1-py)*uy,(x2-px)*ux+(y2-py)*uy)<0.01
    return min(math.hypot(x1-px,y1-py),math.hypot(x2-px,y2-py))<0.005
for si,(i,n1,n2,*_) in enumerate(sub):
    if station(i) or i in ELL or i in _BLK33: continue
    if i in PMT and not _pmt_ok(si): continue
    if e[i]['type']=='LEADER': continue
    if i in FRAME and i not in globals().get('_CONDUCT',()): continue
    nadj[n1].append((n2,si)); nadj[n2].append((n1,si))
    if e[i]['type'] in('INSERT','MTEXT','TEXT'): ent_nodes[i].update((n1,n2))
for a,b_ in G2.get('zlinks',[]):
    nadj[a].append((b_,None)); nadj[b_].append((a,None))
node_ents=collections.defaultdict(set)
for i,ns in ent_nodes.items():
    for n in ns: node_ents[n].add(i)
for n,js in G2.get('links',{}).items():
    for j in js:
        if j in PMT:
            _ux,_uy=PMTU.get(j,(0,0))
            _dx,_dy=ncoord[n][0]-PMT[j][0],ncoord[n][1]-PMT[j][1]
            if math.hypot(_dx,_dy)>0.2 or _dx*_ux+_dy*_uy>0.01: continue
        if j in ent_nodes and not station(j) and j not in OPEN: node_ents[n].add(j); ent_nodes[j].add(n)
import math as _m
_CUTT=[t_ for t_ in (globals().get('_T') or pickle.load(open('texts.pkl','rb'))) if t_['s'].strip().upper()=='CUT']
lbs=[(i,float(g1(e[i],10)),float(g1(e[i],20))) for i in list(ent_nodes) if (g1(e[i],2) or '').startswith('LBS')]
_gr=collections.defaultdict(list)
for it in lbs: _gr[(int(it[1]//0.5),int(it[2]//0.5))].append(it)
for (i,x,y) in lbs:
    for a in(-1,0,1):
        for c in(-1,0,1):
            for (j,x2,y2) in _gr[(int(x//0.5)+a,int(y//0.5)+c)]:
                if j!=i and _m.hypot(x-x2,y-y2)<0.25:
                    _mx,_my=(x+x2)/2,(y+y2)/2
                    if any(abs(t_['x']-_mx)<0.5 and abs(t_['y']-_my)<0.5 and t_['s'].strip().upper()=='CUT' for t_ in _CUTT): continue
                    for n in list(ent_nodes[j]): ent_nodes[i].add(n); node_ents[n].add(i)
_bars=collections.defaultdict(list)
for _si,_s in enumerate(sub):
    if _s[0] in PMT and not _s[7] and not _pmt_ok(_si): _bars[_s[0]].append(_s[3:7])
_bg2=collections.defaultdict(list)
for _i,_ss in _bars.items():
    for _q in _ss: _bg2[(int(((_q[0]+_q[2])/2)//0.5),int(((_q[1]+_q[3])/2)//0.5))].append((_i,_q))
def _sd(a,b_):
    def pd(px,py,x1,y1,x2,y2):
        dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
        u=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L))
        return math.hypot(px-x1-u*dx,py-y1-u*dy)
    return min(pd(a[0],a[1],*b_),pd(a[2],a[3],*b_),pd(b_[0],b_[1],*a),pd(b_[2],b_[3],*a))
_nb=0
for _i,_ss in list(_bars.items()):
    for _q in _ss:
        _c=(int(((_q[0]+_q[2])/2)//0.5),int(((_q[1]+_q[3])/2)//0.5))
        for _a in(-1,0,1):
            for _b in(-1,0,1):
                for _j,_r in _bg2[(_c[0]+_a,_c[1]+_b)]:
                    if _j>_i and _sd(_q,_r)<0.02:
                        for _n in list(ent_nodes[_j]): ent_nodes[_i].add(_n); node_ents[_n].add(_i)
                        _nb+=1
print('stacked tees',_nb)
deg=collections.Counter()
dirv={}
for si,(i,n1,n2,x1,y1,x2,y2,*_) in enumerate(sub):
    if station(i) or e[i]['type'] not in('LINE','LWPOLYLINE') or i in _BLK33: continue
    deg[n1]+=1; deg[n2]+=1
    L=math.hypot(x2-x1,y2-y1) or 1
    dirv.setdefault(n1,[]).append(((x1-x2)/L,(y1-y2)/L))
    dirv.setdefault(n2,[]).append(((x2-x1)/L,(y2-y1)/L))
dang=[n for n in dirv if deg[n]==1 and not node_ents.get(n) and len(nadj[n])==1]
_g=collections.defaultdict(list)
for n in dang: _g[(int(ncoord[n][0]//0.5),int(ncoord[n][1]//0.5))].append(n)
_seg_grid=collections.defaultdict(list)
for si,s_ in enumerate(sub):
    if e[s_[0]]['type'] in('LINE','LWPOLYLINE'):
        for gx in range(int(min(s_[3],s_[5])//0.5),int(max(s_[3],s_[5])//0.5)+1):
            for gy in range(int(min(s_[4],s_[6])//0.5),int(max(s_[4],s_[6])//0.5)+1): _seg_grid[(gx,gy)].append(si)
def _crosses(ax,ay,bx,by,want=False):
    hits=[]
    for si in _seg_grid[(int(((ax+bx)/2)//0.5),int(((ay+by)/2)//0.5))]:
        x1,y1,x2,y2=sub[si][3:7]
        d=(bx-ax)*(y2-y1)-(by-ay)*(x2-x1)
        if abs(d)<1e-12: continue
        u=((x1-ax)*(y2-y1)-(y1-ay)*(x2-x1))/d; v=((x1-ax)*(by-ay)-(y1-ay)*(bx-ax))/d
        if 0<u<1 and 0<=v<=1:
            if not want: return True
            hits.append(si)
    return hits if want else False
BDOT=[]
for _i,_x in enumerate(e):
    if _x['type']=='HATCH' and color(_i)!='2':
        _hg=_x["g"]
        for _k in range(len(_hg)-3):
            if _hg[_k][0]==72 and _hg[_k][1].strip()=="2" and _hg[_k+1][0]==10:
                _d={c:float(v) for c,v in _hg[_k+1:_k+6] if c in(10,20,40)}
                if _d.get(40,1)<0.2: BDOT.append((_d[10],_d[20],_d[40]))
_bg=collections.defaultdict(list)
for _p in BDOT: _bg[(int(_p[0]//0.5),int(_p[1]//0.5))].append(_p)
njd=0
nhop=0
for n in dang:
    x,y=ncoord[n]; ux,uy=dirv[n][0]
    for a in(-1,0,1):
        for c in(-1,0,1):
            for m in _g[(int(x//0.5)+a,int(y//0.5)+c)]:
                if m<=n: continue
                vx,vy=ncoord[m][0]-x,ncoord[m][1]-y; d=math.hypot(vx,vy)
                if not(0.03<d<0.4): continue
                wx,wy=dirv[m][0]
                if (vx*ux+vy*uy)/d>0.995 and (wx*ux+wy*uy)<-0.995 and _crosses(x,y,ncoord[m][0],ncoord[m][1]):
                    nadj[n].append((m,None)); nadj[m].append((n,None)); nhop+=1
                    mx,my=(x+ncoord[m][0])/2,(y+ncoord[m][1])/2
                    if any(math.hypot(px-mx,py-my)<=pr+0.03 for px,py,pr in _bg[(int(mx//0.5),int(my//0.5))]):
                        for si in _crosses(x,y,ncoord[m][0],ncoord[m][1],True):
                            for k_ in (sub[si][1],sub[si][2]): nadj[n].append((k_,None)); nadj[k_].append((n,None))
                        njd+=1
print('hop bridges',nhop,'junction dots',njd)
_jgrid=collections.defaultdict(list)
for si,s_ in enumerate(sub):
    i=s_[0]
    if station(i) or i in ELL or s_[7] or e[i]['type'] not in('LINE','LWPOLYLINE','INSERT') or i in _BLK33: continue
    if i in PMT and not _pmt_ok(si): continue
    if i in FRAME: continue
    for gx in range(int(min(s_[3],s_[5])//0.5),int(max(s_[3],s_[5])//0.5)+1):
        for gy in range(int(min(s_[4],s_[6])//0.5),int(max(s_[4],s_[6])//0.5)+1): _jgrid[(gx,gy)].append(si)
# RULE NEARJOIN (Unaizah refs UZ3/UZ13, 11-2026)
_NJ=float(os.environ.get('NEARJOIN','0') or 0)
nnj=0
NJLOG=[]
if _NJ>0:
    _okn=set(n for n in nadj)
    _sdang=[n for n in dirv if deg[n]==1 and len(nadj[n])>=1 and node_ents.get(n) and all(e[j]['type'] in('MTEXT','TEXT') for j in node_ents[n])]
    for n in list(dang)+_sdang:
        _L=_NJ+(0.15 if n in _sdang else 0)
        x,y=ncoord[n]; ux,uy=dirv[n][0]; _l=math.hypot(ux,uy)
        if _l<1e-9: continue
        ux,uy=ux/_l,uy/_l
        _own=sub[nadj[n][0][1]] if nadj.get(n) and nadj[n][0][1] is not None else None
        if _own is None or math.hypot(_own[5]-_own[3],_own[6]-_own[4])<0.1: continue
        ex,ey=x+ux*_L,y+uy*_L; best=None
        for gx in range(int(min(x,ex)//0.5)-1,int(max(x,ex)//0.5)+2):
            for gy in range(int(min(y,ey)//0.5)-1,int(max(y,ey)//0.5)+2):
                for si in _jgrid.get((gx,gy),()):
                    i,n1,n2,x1,y1,x2,y2=sub[si][:7]
                    _own=[sub[k][0] for _,k in nadj[n] if k is not None]
                    if n in(n1,n2) or i in _own: continue
                    d=(ex-x)*(y2-y1)-(ey-y)*(x2-x1)
                    if abs(d)<1e-12: continue
                    u=((x1-x)*(y2-y1)-(y1-y)*(x2-x1))/d; v=((x1-x)*(ey-y)-(y1-y)*(ex-x))/d
                    if 0<u<=1 and -1e-9<=v<=1+1e-9 and (best is None or u<best[0]): best=(u,si)
        if best:
            si=best[1]; m=sub[si][1]
            NJLOG.append((n,m,'ray'))
            nadj[n].append((m,None)); nadj[m].append((n,None)); nnj+=1
            continue
        for a in(-1,0,1):
            for c in(-1,0,1):
                for m in _g[(int(x//0.5)+a,int(y//0.5)+c)]:
                    if m==n: continue
                    vx,vy=ncoord[m][0]-x,ncoord[m][1]-y; d=math.hypot(vx,vy)
                    if not(0<d<=_NJ): continue
                    wx,wy=dirv[m][0]; _lw=math.hypot(wx,wy) or 1; wx,wy=wx/_lw,wy/_lw
                    if (vx*ux+vy*uy)/d>0.995 and (wx*ux+wy*uy)<-0.995:
                        NJLOG.append((n,m,'col'))
                        nadj[n].append((m,None)); nadj[m].append((n,None)); nnj+=1
print('near joins',nnj)
# RULE NEARJOIN-ISLAND (Unaizah UZ1 ref 11-2026, transformer 52001)
if _NJ>0 and os.environ.get('ISLAND','1')=='1':
    _par={}
    def _f(a):
        while _par.get(a,a)!=a:
            _par[a]=_par.get(_par[a],_par[a]); a=_par[a]
        return a
    def _u(a,b):
        a,b=_f(a),_f(b)
        if a!=b: _par[a]=b
    for n,lst in nadj.items():
        for m,_ in lst: _u(n,m)
    for j,ns_ in ent_nodes.items():
        ns_=list(ns_)
        for k in ns_[1:]: _u(ns_[0],k)
    comp=collections.defaultdict(set)
    for n in (range(len(ncoord)) if isinstance(ncoord,list) else ncoord):
        if n in nadj or n in node_ents: comp[_f(n)].add(n)
    _dtn=set(n for v in G2['disc_touch'].values() for n in v)
    nis=0
    for r,ns_ in comp.items():
        if len(ns_)>150 or len(ns_)<6: continue
        if any(n in _dtn for n in ns_): continue
        if not any(sub[nadj[n][0][1]][0] in ent_nodes and e[sub[nadj[n][0][1]][0]]['type']=='INSERT' for n in ns_ if nadj.get(n) and nadj[n][0][1] is not None) and not any(node_ents.get(n) for n in ns_): continue
        best=None
        for n in ns_:
            x,y=ncoord[n]
            for a in(-1,0,1):
                for c in(-1,0,1):
                    for si in _jgrid.get((int(x//0.5)+a,int(y//0.5)+c),()):
                        i,n1,n2,x1,y1,x2,y2=sub[si][:7]
                        if e[i]['type'] not in('LINE','LWPOLYLINE') or _f(n1)==r: continue
                        dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
                        if L<1e-12: continue
                        t_=max(0,min(1,((x-x1)*dx+(y-y1)*dy)/L)); d=math.hypot(x1+t_*dx-x,y1+t_*dy-y)
                        if d<=_NJ and (best is None or d<best[0]): best=(d,n,n1)
        if best:
            nadj.setdefault(best[1],[]).append((best[2],None)); nadj.setdefault(best[2],[]).append((best[1],None)); nis+=1
    print('island joins',nis)
nell=0
_eb={}
for si,s_ in enumerate(sub):
    if s_[0] in ELL and s_[0] not in OPEN:
        b_=_eb.setdefault(s_[0],[9e9,9e9,-9e9,-9e9]); b_[0]=min(b_[0],s_[3],s_[5]); b_[1]=min(b_[1],s_[4],s_[6]); b_[2]=max(b_[2],s_[3],s_[5]); b_[3]=max(b_[3],s_[4],s_[6])
for i,(x0,y0,x1,y1) in _eb.items():
    ends=[]
    for n,dl in dirv.items():
        x,y=ncoord[n]
        if x0-0.03<=x<=x1+0.03 and y0-0.03<=y<=y1+0.03:
            for d_ in dl: ends.append((n,x,y,d_))
    for a in range(len(ends)):
        for c in range(a+1,len(ends)):
            n,x,y,(ux,uy)=ends[a]; m,x2,y2,(wx,wy)=ends[c]
            if n==m or ux*wx+uy*wy>-0.99: continue
            vx,vy=x2-x,y2-y
            if abs(vx*uy-vy*ux)<0.05 and vx*ux+vy*uy>0: nadj[n].append((m,None)); nadj[m].append((n,None)); nell+=1
print('ellipse crossings',nell)
import os
for _cp in [c for c in os.environ.get('NOCROSS','').split(';') if c.strip()]:
    _cx,_cy=map(float,_cp.split(','))
    _n=min(range(len(ncoord)),key=lambda n:(ncoord[n][0]-_cx)**2+(ncoord[n][1]-_cy)**2)
    _ents=collections.defaultdict(list)
    for m,si in nadj[_n]:
        if si is not None: _ents[sub[si][0]].append((m,si))
    _keep=None
    for _i,_l in _ents.items():
        if _keep is None: _keep=_i; continue
        _new=len(ncoord); ncoord.append((_cx,_cy))
        for m,si in _l:
            nadj[_n].remove((m,si)); nadj[m]=[(k if k!=_n else _new,s2) if s2==si else (k,s2) for k,s2 in nadj[m]]; nadj[_new].append((m,si))
    print('nocross at',_cx,_cy,'entities',list(_ents))
# RULE DOTPORT33 (Ibrahim QW3 ref, SMRT 4543)
import os as _o3
if _o3.environ.get('DOTPORT33','0')=='1':
    _LT=('LINE','LWPOLYLINE')
    _rg=collections.defaultdict(list)
    for (i,n1,n2,x1,y1,x2,y2,*_) in sub:
        if i in ent_nodes and 'RMU' in (g1(e[i],2) or '').upper(): _rg[(int(((x1+x2)/2)//0.5),int(((y1+y2)/2)//0.5))].append((i,x1,y1,x2,y2))
    def _ds(px,py,x1,y1,x2,y2):
        dx,dy=x2-x1,y2-y1;L=dx*dx+dy*dy
        u=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L));return math.hypot(px-x1-u*dx,py-y1-u*dy)
    _lg=collections.defaultdict(list)
    for (i,n1,n2,x1,y1,x2,y2,*_) in sub:
        if e[i]['type'] in _LT and not station(i):
            for nn,xx,yy in((n1,x1,y1),(n2,x2,y2)): _lg[(int(xx//0.5),int(yy//0.5))].append((nn,i,xx,yy))
    _dpc=0
    for _,dx,dy,dr in G2['discs']:
        units=set()
        for a in(-1,0,1):
            for c in(-1,0,1):
                for (i,x1,y1,x2,y2) in _rg[(int(dx//0.5)+a,int(dy//0.5)+c)]:
                    if _ds(dx,dy,x1,y1,x2,y2)<dr+0.1: units.add(i)
        for u in units:
            cand=[]
            for a in(-1,0,1):
                for c in(-1,0,1):
                    for (nn,i,xx,yy) in _lg[(int(dx//0.5)+a,int(dy//0.5)+c)]:
                        d=math.hypot(xx-dx,yy-dy)
                        if d<dr+0.25 and (nn in ent_nodes[u] or u in node_ents.get(nn,()) or any(si is not None and sub[si][0]==u for _,si in nadj.get(nn,()))): cand.append((d,nn,i))
            if not cand: continue
            cand.sort(); d0,nn,i=cand[0]
            if len(cand)>1 and cand[1][0]-d0<0.03 and cand[1][2]!=i: continue
            for (d,m,j) in cand:
                if j==i:
                    ent_nodes[u].discard(m); node_ents[m].discard(u); _dpc+=1
                    mv=[(o,si) for o,si in nadj[m] if si is not None and sub[si][0]==u]
                    if mv:
                        m2=len(ncoord); ncoord.append(ncoord[m])
                        nadj[m]=[t for t in nadj[m] if t not in mv]; nadj[m2]=[(m2 if o==m else o,si) for o,si in mv]
                        for o,si in mv:
                            if o!=m: nadj[o]=[(m2 if (x_==m and s2==si) else x_,s2) for x_,s2 in nadj[o]]
                        ent_nodes[u].add(m2); node_ents[m2].add(u)
print('dotport33',globals().get('_dpc'))
_circ=[] if __import__('os').environ.get('CIRCLEPAIR','0')!='1' else [(i,float(g1(x,10)),float(g1(x,20)),float(g1(x,40))) for i,x in enumerate(e) if x['type']=='CIRCLE' and float(g1(x,40) or 1)<0.06]
_ncp=0
_cn=collections.defaultdict(set)
_cids={c[0] for c in _circ}
for (i,n1,n2,*_) in sub:
    if i in _cids: _cn[i].update((n1,n2))
for a_ in range(len(_circ)):
    for b_ in range(a_+1,len(_circ)):
        i,x,y,r=_circ[a_]; j,x2,y2,r2=_circ[b_]
        if math.hypot(x-x2,y-y2)<0.35 and _cn.get(i) and _cn.get(j):
            p,q=next(iter(_cn[i])),next(iter(_cn[j])); nadj[p].append((q,None)); nadj[q].append((p,None)); _ncp+=1
print('circle pairs',_ncp)
# RULE DOTSYM (Ibrahim UJ2)
if __import__('os').environ.get('DOTSYM','1')=='1':
    _ds_n=0
    _dg=collections.defaultdict(list)
    for d in G2['discs']: _dg[(int(d[1]//0.5),int(d[2]//0.5))].append(d)
    for i,x in enumerate(e):
        if x['type']!='INSERT' or i not in ent_nodes: continue
        nm=(g1(x,2) or '').upper()
        if 'RMU' in nm or nm.startswith(('PF','HVCB','CB')): continue
        try: X,Y=float(g1(x,10)),float(g1(x,20))
        except Exception: continue
        hit=False
        for a in(-1,0,1):
            for c in(-1,0,1):
                for d in _dg.get((int(X//0.5)+a,int(Y//0.5)+c),()):
                    if math.hypot(d[1]-X,d[2]-Y)<d[3]+0.03: hit=True
        if hit:
            for n in list(ent_nodes[i]): node_ents[n].discard(i)
            ent_nodes[i]=set(); _ds_n+=1
disc_of_node=collections.defaultdict(set)
for di,ns in G2['disc_touch'].items():
    for n in ns: disc_of_node[n].add(di)
def _blk(i): return b.get(g1(e[i],2) or '',{'ents':[]})['ents'] if e[i]['type']=='INSERT' else []
def _dest(i):
    return any(be['type'] in('MTEXT','TEXT') for be in _blk(i)) and all(be['type'] in('MTEXT','TEXT','LINE') for be in _blk(i)) and not station(i)
def _smallbox(i):
    bl=_blk(i)
    if len(bl)!=4 or any(be['type']!='LINE' for be in bl) or (g1(e[i],2) or '').upper().startswith(('HVCB','LBS','PMT')): return False
    xs=[float(g1(be,c)) for be in bl for c in (10,11)]; ys=[float(g1(be,c)) for be in bl for c in (20,21)]
    return max(xs)-min(xs)<0.4 and max(ys)-min(ys)<0.4
def nearest_node(x,y):
    return min(range(len(ncoord)),key=lambda n:(ncoord[n][0]-x)**2+(ncoord[n][1]-y)**2)
def trace(sx,sy):
    s=nearest_node(sx,sy); seen={s}; q=collections.deque([s]); subs=set(); discs=set(); ents_done=set()
    while q:
        n=q.popleft()
        discs|=disc_of_node.get(n,set())
        nb=list(nadj[n])
        for i in node_ents.get(n,()):
            if i in ents_done: continue
            ents_done.add(i)
            for m in ent_nodes[i]: nb.append((m,None))
        for m,si in nb:
            if si is not None: subs.add(si)
            if m not in seen: seen.add(m); q.append(m)
    return subs,discs,seen
if __name__=="__main__" and len(sys.argv)==4:
    sx,sy=float(sys.argv[1]),float(sys.argv[2])
    subs,discs,seen=trace(sx,sy)
    ents={sub[s][0] for s in subs}
    ext_subs=set(); ext_ents=set()
    for d in discs:
        for n0 in G2['disc_touch'].get(d,()):
            if n0 in seen: continue
            path=[]; n=n0; prev=None; L=0.0; vis={n0}; via=[]
            while L<6:
                _ne=set(node_ents.get(n,()))
                for m_,si_ in nadj[n]:
                    if si_ is None: _ne|=node_ents.get(m_,set())
                hit=[i for i in _ne if (g1(e[i],2) or '').upper().startswith(('RISER','ARROW')) or _dest(i)]
                if hit: ext_subs|=set(path); ext_ents|=set(hit)|set(via); break
                other=[i for i in node_ents.get(n,()) if not (g1(e[i],2) or '').upper().startswith('LBS') and i not in via]
                bx_=[i for i in other if _smallbox(i) and i not in via]
                if bx_ and len(bx_)==len(other):
                    via+=bx_; far=[m for i in bx_ for m in ent_nodes[i] if m not in vis and nadj[m]]
                    nxt=None
                    for m in far:
                        for m2,si2 in nadj[m]:
                            if si2 is not None and e[sub[si2][0]]['type'] in('LINE','LWPOLYLINE') and m2 not in vis: nxt=m
                    if nxt is None: break
                    vis.update(ent_nodes[bx_[0]]); n=nxt; vis.add(n); continue
                if other: break
                nb=[(m,si) for m,si in nadj[n] if si is not None and m not in vis]
                if len(nb)!=1: break
                m,si=nb[0]; path.append(si); s=sub[si]; L+=((s[5]-s[3])**2+(s[6]-s[4])**2)**.5; vis.add(m); n=m
    print('beyond-dot extensions',len(ext_ents))
    print(len(subs),len(discs),len(ents))
    pickle.dump(dict(subs=subs|ext_subs,discs=discs,ents=ents|ext_ents,ext_ents=ext_ents),open(sys.argv[3],'wb'))
