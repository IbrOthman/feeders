import os as _om
if _om.environ.get('N138'): _om.environ.setdefault('TEXTGAP','1')   # MODE138: 13.8 kV mode = N138=1 (implies TEXTGAP)
import pickle,collections,math,sys
e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb'))
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
def color(i): return (g1(e[i],62) or '').strip()
sub=G2['sub']; ncoord=G2['ncoord']
import os as _ost
# RULE FIELD230 (Unaizah 13.8, S3805 8829): maroon (230) PF/ROOM/RMU symbols are field equipment, not station; station = HVCB only when DECOR=1
_ST230=_ost.environ.get('DECOR','0')!='1'
def station(i): return (_ST230 and color(i)=='230') or (g1(e[i],2) or '').startswith('HVCB')
nadj=collections.defaultdict(list)
ent_nodes=collections.defaultdict(set)
import os as _o0
BLOCK={int(v) for v in _o0.environ.get('BLOCK','').split(',') if v.strip()}
if _o0.environ.get('DECOR','0')=='1':
    def _hasline(nm,d=0):
        for be in b.get(nm,{'ents':[]})['ents']:
            if be['type'] in('LINE','LWPOLYLINE','ARC','POLYLINE'): return True
        return False
    _DEC={i for i,x in enumerate(e) if x['type']=='INSERT' and (g1(x,2) or '').startswith('*U') and not _hasline(g1(x,2))}
else: _DEC=set()
ELL={i for i,x in enumerate(e) if x['type']=='ELLIPSE'}|BLOCK
for si,(i,n1,n2,*_) in enumerate(sub):
    if station(i) or i in ELL or i in _DEC: continue
    nadj[n1].append((n2,si)); nadj[n2].append((n1,si))
    if e[i]['type'] in('INSERT','MTEXT','TEXT'): ent_nodes[i].update((n1,n2))
for a,b_ in G2.get('zlinks',[]):
    nadj[a].append((b_,None)); nadj[b_].append((a,None))
node_ents=collections.defaultdict(set)
for i,ns in ent_nodes.items():
    for n in ns: node_ents[n].add(i)
# RULE HOPLINK (S3005/S3605 8828)
_hopdrop=set()
if _o0.environ.get('HOPLINK','1')=='1':
    import math as _mh
    _hg=collections.defaultdict(list); _hoparc=set()
    for _i,_x in enumerate(e):
        if _x['type']=='ARC':
            _r=float(g1(_x,40) or 0)
            if 0.1<_r<0.23:
                _cx,_cy=float(g1(_x,10)),float(g1(_x,20)); _a1=_mh.radians(float(g1(_x,50) or 0)); _a2=_mh.radians(float(g1(_x,51) or 0))
                _ux,_uy=_mh.cos(_a2)-_mh.cos(_a1),_mh.sin(_a2)-_mh.sin(_a1); _L=_mh.hypot(_ux,_uy) or 1
                _hg[(int(_cx//0.5),int(_cy//0.5))].append((_cx,_cy,_ux/_L,_uy/_L)); _hoparc.add(_i)
    _ndir=collections.defaultdict(list)
    for (i,n1,n2,x1,y1,x2,y2,*_) in sub:
        if e[i]['type'] in('LINE','LWPOLYLINE'):
            L=_mh.hypot(x2-x1,y2-y1)
            if L>0: _ndir[n1].append(((x2-x1)/L,(y2-y1)/L)); _ndir[n2].append(((x2-x1)/L,(y2-y1)/L))
    for n in list(_ndir):
        x,y=ncoord[n]
        for a in(-1,0,1):
            for c in(-1,0,1):
                for (cx,cy,ux,uy) in _hg.get((int(x//0.5)+a,int(y//0.5)+c),()):
                    if _mh.hypot(x-cx,y-cy)<float(_o0.environ.get('HOPR','0.27')) and any(abs(ux*vy-uy*vx)<0.1 for vx,vy in _ndir.get(n,())) and abs((x-cx)*uy-(y-cy)*ux)<0.05:
                        _hopdrop.add(n)
if _o0.environ.get('HOPLINK','1')=='1':
    for (i,n1,n2,*_) in sub:
        if i in _hoparc: _hopdrop.add(n1); _hopdrop.add(n2)
if _o0.environ.get('HOPLINK','1')=='1':
    _arcch={}
    for (i,n1,n2,*_) in sub:
        if i in _hoparc:
            _x=e[i]; _a1=_mh.radians(float(g1(_x,50) or 0)); _a2=_mh.radians(float(g1(_x,51) or 0))
            _ux,_uy=_mh.cos(_a2)-_mh.cos(_a1),_mh.sin(_a2)-_mh.sin(_a1); _L=_mh.hypot(_ux,_uy) or 1
            _arcch[n1]=_arcch[n2]=(_ux/_L,_uy/_L)
    _nh=0
    for n,(ux,uy) in _arcch.items():
        for m,si in list(nadj.get(n,())):
            if si is not None: continue
            dirs=_ndir.get(m,())
            if dirs and all(abs(ux*vy-uy*vx)>0.7 for vx,vy in dirs):
                nadj[n]=[t for t in nadj[n] if t!=(m,None)]; nadj[m]=[t for t in nadj[m] if t!=(n,None)]; _nh+=1
# RULE HOPGAP (S605 8828)
if _o0.environ.get('HOPGAP','1')=='1':
    _eg=collections.defaultdict(list)
    for (i,n1,n2,x1,y1,x2,y2,*_) in sub:
        if e[i]['type'] in('LINE','LWPOLYLINE') and i not in BLOCK:
            for nn,xx,yy in((n1,x1,y1),(n2,x2,y2)): _eg[(int(xx//0.5),int(yy//0.5))].append((nn,xx,yy))
    _ae={}
    for (i,n1,n2,*_) in sub:
        if i in _hoparc: _ae[n1]=_ae.get(n1,0)+1; _ae[n2]=_ae.get(n2,0)+1
    _hg2=0; _bridges=[]
    for n,c in _ae.items():
        if c!=1: continue
        x,y=ncoord[n]
        if any(si is None for _,si in nadj.get(n,())) or any(sub[si][0] not in _hoparc for _,si in nadj.get(n,()) if si is not None): continue
        best=None
        for a in(-1,0,1):
            for b in(-1,0,1):
                for (m,xx,yy) in _eg.get((int(x//0.5)+a,int(y//0.5)+b),()):
                    d=_mh.hypot(xx-x,yy-y)
                    if 0<d<0.06 and (best is None or d<best[0]):
                        ch=_arcch.get(n); dirs=_ndir.get(m,())
                        if ch and dirs and all(abs(ch[0]*vy-ch[1]*vx)<0.3 for vx,vy in dirs): best=(d,m)
        if best: nadj[n].append((best[1],None)); nadj[best[1]].append((n,None)); _hg2+=1; _bridges.append((n,best[1]))
def _hasins(m): return any(si is not None and e[sub[si][0]]['type']=='INSERT' for _,si in nadj.get(m,()))
for n in _hopdrop:
    _z=[m for m,si in nadj[n] if si is None and _hasins(m)]
    if _z:
        nadj[n]=[t for t in nadj[n] if not (t[1] is None and t[0] in _z)]
        for m in _z: nadj[m]=[t for t in nadj[m] if not (t[1] is None and t[0]==n)]
    _ins=[(m,si) for m,si in nadj[n] if si is not None and e[sub[si][0]]['type']=='INSERT']
    if not _ins: continue
    _m2=len(ncoord); ncoord.append(ncoord[n])
    nadj[n]=[t for t in nadj[n] if t not in _ins]; nadj[_m2]=[(_m2 if m==n else m,si) for m,si in _ins]; _ins=[t for t in _ins if t[0]!=n]
    for m,si in _ins: nadj[m]=[(_m2 if (x_==n and s2==si) else x_,s2) for x_,s2 in nadj[m]]
    for i in list(ent_nodes):
        if n in ent_nodes[i] and any(sub[si][0]==i for _,si in _ins): ent_nodes[i].discard(n); ent_nodes[i].add(_m2); node_ents[n].discard(i); node_ents[_m2].add(i)
for n,js in G2.get('links',{}).items():
    if n in _hopdrop: continue
    for j in js:
        if j in ent_nodes and not station(j): node_ents[n].add(j); ent_nodes[j].add(n)
# RULE HOPSYM (Unaizah 7857 S275/S375, 27-11)
if _o0.environ.get('DECOR','0')=='1' and _o0.environ.get('HOPLINK','1')=='1':
    _nhs=0
    _sbe_=collections.defaultdict(list)
    for k,s_ in enumerate(sub): _sbe_[s_[0]].append(k)
    for _i in _hoparc:
        _x=e[_i]; _cx,_cy=float(g1(_x,10)),float(g1(_x,20)); _a1=_mh.radians(float(g1(_x,50) or 0)); _a2=_mh.radians(float(g1(_x,51) or 0))
        _ux,_uy=_mh.cos(_a2)-_mh.cos(_a1),_mh.sin(_a2)-_mh.sin(_a1); _L=_mh.hypot(_ux,_uy) or 1; _ux,_uy=_ux/_L,_uy/_L
        for _j,_ns in list(ent_nodes.items()):
            if e[_j]['type']!='INSERT' or station(_j): continue
            _px,_py=float(g1(e[_j],10)),float(g1(e[_j],20))
            if abs((_px-_cx)*_ux+(_py-_cy)*_uy)>0.12 or _mh.hypot(_px-_cx,_py-_cy)>0.5: continue
            for n in list(_ns):
                x,y=ncoord[n]
                along=(x-_cx)*_ux+(y-_cy)*_uy; perp=abs((x-_cx)*_uy-(y-_cy)*_ux)
                if perp<0.05 and 0.12<abs(along)<0.45:
                    ent_nodes[_j].discard(n); node_ents[n].discard(_j); _nhs+=1
            _jn={nn for (i_,n1_,n2_,*_r) in [sub[k] for k in _sbe_.get(_j,())] for nn in (n1_,n2_)}
            for n in list(_jn):
                for m,si in list(nadj.get(n,())):
                    if si is not None or m in _jn: continue
                    x,y=ncoord[m]; along=(x-_cx)*_ux+(y-_cy)*_uy; perp=abs((x-_cx)*_uy-(y-_cy)*_ux)
                    if perp<0.08 and 0.12<abs(along)<0.45:
                        nadj[n]=[t for t in nadj[n] if t!=(m,None)]; nadj[m]=[t for t in nadj[m] if t!=(n,None)]; _nhs+=1
    print('hop-axis symbols cut',_nhs)
import math as _m
lbs=[(i,float(g1(e[i],10)),float(g1(e[i],20))) for i in list(ent_nodes) if (g1(e[i],2) or '').startswith('LBS')]
_gr=collections.defaultdict(list)
for it in lbs: _gr[(int(it[1]//0.5),int(it[2]//0.5))].append(it)
for (i,x,y) in lbs:
    for a in(-1,0,1):
        for c in(-1,0,1):
            for (j,x2,y2) in _gr[(int(x//0.5)+a,int(y//0.5)+c)]:
                if j!=i and _m.hypot(x-x2,y-y2)<0.25:
                    for n in list(ent_nodes[j]): ent_nodes[i].add(n); node_ents[n].add(i)
deg=collections.Counter()
dirv={}
for si,(i,n1,n2,x1,y1,x2,y2,*_) in enumerate(sub):
    if station(i) or e[i]['type'] not in('LINE','LWPOLYLINE'): continue
    if i in BLOCK and _o0.environ.get('BLOCKDIR','1')=='1': continue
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
import os as _os
ntg=0
if _os.environ.get('TEXTGAP'):
    _T=globals().get('_T') or pickle.load(open('texts.pkl','rb'))
    _tg=collections.defaultdict(list)
    for _t in _T: _tg[(int(_t['x']//0.5),int(_t['y']//0.5))].append(_t)
    _dg=collections.defaultdict(list)
    for _d in G2['discs']: _dg[(int(_d[1]//0.5),int(_d[2]//0.5))].append(_d)
    def _near(grid,x,y):
        for a in(-2,-1,0,1,2):
            for c in(-2,-1,0,1,2):
                yield from grid[(int(x//0.5)+a,int(y//0.5)+c)]
    for n in dang:
        x,y=ncoord[n]; ux,uy=dirv[n][0]
        for a in(-1,0,1):
            for c in(-1,0,1):
                for m in _g[(int(x//0.5)+a,int(y//0.5)+c)]:
                    if m<=n or any(k==m for k,_ in nadj[n]): continue
                    vx,vy=ncoord[m][0]-x,ncoord[m][1]-y; d=math.hypot(vx,vy)
                    if not(0.03<d<0.5): continue
                    wx,wy=dirv[m][0]
                    if (vx*ux+vy*uy)/d>0.999 and (wx*ux+wy*uy)<-0.999:
                        mx,my=(x+ncoord[m][0])/2,(y+ncoord[m][1])/2
                        if any(math.hypot(dx-mx,dy-my)<=dr+d/2+0.02 for _,dx,dy,dr in _near(_dg,mx,my)): continue
                        if _o0.environ.get('DECOR','0')=='1' and any(math.hypot(dx-mx,dy-my)<=dr+d/2+0.25 for _,dx,dy,dr in _near(_dg,mx,my)): continue
                        if not any(abs(t_['x']-mx)<0.8 and abs(t_['y']-my)<1.3 for t_ in _near(_tg,mx,my)): continue
                        nadj[n].append((m,None)); nadj[m].append((n,None)); ntg+=1
    _di={id(d):k for k,d in enumerate(G2['discs'])}
    ndt=0
    for n in dang:
        x,y=ncoord[n]; ux,uy=dirv[n][0]
        for d_ in _near(_dg,x,y):
            _,dx,dy,dr=d_; vx,vy=dx-x,dy-y; along=vx*ux+vy*uy; lat=abs(vx*uy-vy*ux)
            if 0<along<dr+0.3 and lat<dr*0.8:
                k=_di[id(d_)]
                if n not in G2['disc_touch'].setdefault(k,set()): G2['disc_touch'][k].add(n); ndt+=1
    print('disc gap touches',ndt)
print('text gaps',ntg)
nell=0
_eb={}
for si,s_ in enumerate(sub):
    if s_[0] in ELL:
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
disc_of_node=collections.defaultdict(set)
for di,ns in G2['disc_touch'].items():
    for n in ns: disc_of_node[n].add(di)
def nearest_node(x,y):
    return min(range(len(ncoord)),key=lambda n:(ncoord[n][0]-x)**2+(ncoord[n][1]-y)**2)
for _c in _o0.environ.get('CUT','').split(';'):
    if not _c.strip(): continue
    _a,_b=[tuple(map(float,p.split(','))) for p in _c.split('|')]
    _na,_nb=nearest_node(*_a),nearest_node(*_b)
    nadj[_na]=[t_ for t_ in nadj[_na] if t_[0]!=_nb]; nadj[_nb]=[t_ for t_ in nadj[_nb] if t_[0]!=_na]
    print('cut',_na,_nb)
for _c in _o0.environ.get('CUTNODE','').split(';'):
    if not _c.strip(): continue
    _n0=nearest_node(*map(float,_c.split(',')))
    for _m,_si in nadj[_n0]: nadj[_m]=[t_ for t_ in nadj[_m] if t_[0]!=_n0]
    nadj[_n0]=[]
    for _i in list(node_ents.get(_n0,())): ent_nodes[_i].discard(_n0)
    node_ents[_n0]=set(); print('cutnode',_n0,ncoord[_n0])
def _dseg(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1;L=dx*dx+dy*dy
    u=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L));return math.hypot(px-x1-u*dx,py-y1-u*dy)
_dgr=collections.defaultdict(list)
for _d in G2['discs']: _dgr[(int(_d[1]//0.5),int(_d[2]//0.5))].append(_d)
ENT_DISC=set()
for s_ in sub:
    if e[s_[0]]['type']!='INSERT' or s_[0] in ENT_DISC: continue
    mx,my=(s_[3]+s_[5])/2,(s_[4]+s_[6])/2
    for a in(-1,0,1):
        for c in(-1,0,1):
            for _,dx,dy,dr in _dgr[(int(mx//0.5)+a,int(my//0.5)+c)]:
                if _dseg(dx,dy,*s_[3:7])<dr+0.08: ENT_DISC.add(s_[0])
# RULE DOTPORT (Ibrahim, S1505 8842 ref)
if _o0.environ.get('DOTPORT','1')=='1':
    _LT=('LINE','LWPOLYLINE')
    _ng=collections.defaultdict(list)
    for si_,s_ in enumerate(sub):
        if e[s_[0]]['type'] in _LT and not station(s_[0]):
            for nn,(xx,yy) in ((s_[1],(s_[3],s_[4])),(s_[2],(s_[5],s_[6]))): _ng[(int(xx//0.5),int(yy//0.5))].append((nn,s_[0],xx,yy))
    _dp=0
    _isub=collections.defaultdict(list)
    for s_ in sub:
        if s_[0] in ENT_DISC: _isub[s_[0]].append(s_)
    def _dlist_near(i):
        out=[]
        for s_ in _isub[i]:
            mx,my=(s_[3]+s_[5])/2,(s_[4]+s_[6])/2
            for a in(-1,0,1):
                for c in(-1,0,1):
                    for d in _dgr[(int(mx//0.5)+a,int(my//0.5)+c)]:
                        if d not in out and _dseg(d[1],d[2],*s_[3:7])<d[3]+0.08: out.append(d)
        return out
    for i in [i for i in ENT_DISC if 'RMU' in (g1(e[i],2) or '').upper()]:
        ok=True; opened=set()
        for _,dx,dy,dr in [d for d in _dlist_near(i)]:
            cand={}
            for a_ in(-1,0,1):
                for c_ in(-1,0,1):
                    for nn,ent,xx,yy in _ng[(int(dx//0.5)+a_,int(dy//0.5)+c_)]:
                        dd=math.hypot(xx-dx,yy-dy)
                        if dd<dr+0.08 and (ent not in cand or dd<cand[ent][0]): cand[ent]=(dd,nn,xx,yy)
            if len(cand)<2: ok=False; break
            P=[(v[2],v[3]) for v in cand.values()]
            mx_=sum(p[0] for p in P)/len(P); my_=sum(p[1] for p in P)/len(P)
            sxx=sum((p[0]-mx_)**2 for p in P); syy=sum((p[1]-my_)**2 for p in P); sxy=sum((p[0]-mx_)*(p[1]-my_) for p in P)
            ang=0.5*math.atan2(2*sxy,sxx-syy); ux_,uy_=math.cos(ang),math.sin(ang)
            sc=sorted((abs((v[2]-dx)*ux_+(v[3]-dy)*uy_),ent) for ent,v in cand.items())
            if len(sc)>1 and sc[1][0]-sc[0][0]<0.05: ok=False; break
            opened.add((sc[0][1],cand[sc[0][1]][1]))
        if not ok or not opened: continue
        ENT_DISC.discard(i); _dp+=1
        for ent,nn in opened:
            for n in list(ent_nodes[i]):
                if any(si is not None and sub[si][0]==ent for _,si in nadj[n]) or n==nn:
                    ent_nodes[i].discard(n); node_ents[n].discard(i)
    print('dotport',_dp)
print('symbols on dots',len(ENT_DISC))
def trace(sx,sy):
    s=nearest_node(sx,sy); seen={s}; q=collections.deque([s]); subs=set(); discs=set(); ents_done=set()
    while q:
        n=q.popleft()
        discs|=disc_of_node.get(n,set())
        nb=list(nadj[n])
        for i in node_ents.get(n,()):
            if i in ents_done: continue
            ents_done.add(i)
            if i in ENT_DISC: continue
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
            path=[]; n=n0; prev=None; L=0.0; vis={n0}
            while L<6:
                hit=[i for i in node_ents.get(n,()) if (g1(e[i],2) or '').upper().startswith(('RISER','ARROW'))]
                if hit: ext_subs|=set(path); ext_ents|=set(hit); break
                other=[i for i in node_ents.get(n,()) if not (g1(e[i],2) or '').upper().startswith('LBS')]
                if other: break
                nb=[(m,si) for m,si in nadj[n] if si is not None and m not in vis]
                if len(nb)!=1: break
                m,si=nb[0]; path.append(si); s=sub[si]; L+=((s[5]-s[3])**2+(s[6]-s[4])**2)**.5; vis.add(m); n=m
    print('beyond-dot extensions',len(ext_ents))
    print(len(subs),len(discs),len(ents))
    pickle.dump(dict(subs=subs|ext_subs,discs=discs,ents=ents|ext_ents,ext_ents=ext_ents),open(sys.argv[3],'wb'))
