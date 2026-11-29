import os as _o_dec
import os as _om
if _om.environ.get('N138'): _om.environ.setdefault('TEXTGAP','1')   # MODE138: 13.8 kV mode = N138=1 (implies TEXTGAP)
import re
import pickle,math,collections,sys,re
e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb')); T=pickle.load(open('texts.pkl','rb'))
trf,outp=sys.argv[1],sys.argv[2]; breaker=int(sys.argv[3]) if len(sys.argv)>3 else None
R=pickle.load(open(trf,'rb')); sub=G2['sub']
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
def color(i): return (g1(e[i],62) or '').strip()
import os as _ost
_ST230=_ost.environ.get('DECOR','0')!='1'
def station(i): return (_ST230 and color(i)=='230') or (g1(e[i],2) or '').startswith('HVCB')
G=0.25
def cells(x1,y1,x2,y2,pad):
    for gx in range(int(math.floor((min(x1,x2)-pad)/G)),int(math.floor((max(x1,x2)+pad)/G))+1):
        for gy in range(int(math.floor((min(y1,y2)-pad)/G)),int(math.floor((max(y1,y2)+pad)/G))+1): yield (gx,gy)
def segdist(a,b_):
    def pd(px,py,x1,y1,x2,y2):
        dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
        u=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L))
        return math.hypot(px-x1-u*dx,py-y1-u*dy)
    x1,y1,x2,y2=a; x3,y3,x4,y4=b_
    d=(x2-x1)*(y4-y3)-(y2-y1)*(x4-x3)
    if abs(d)>1e-12:
        u=((x3-x1)*(y4-y3)-(y3-y1)*(x4-x3))/d; v=((x3-x1)*(y2-y1)-(y3-y1)*(x2-x1))/d
        if 0<=u<=1 and 0<=v<=1: return 0.0
    return min(pd(x1,y1,*b_),pd(x2,y2,*b_),pd(x3,y3,*a),pd(x4,y4,*a))
subs_by_ent=collections.defaultdict(list)
for si,s in enumerate(sub): subs_by_ent[s[0]].append(si)
sel=set(sub[si][0] for si in R['subs'])|set(R.get('ext_ents',()))
if breaker is not None: sel.add(breaker)
TR=set(R['subs'])
def build_grid(ents):
    g=collections.defaultdict(list)
    for i in ents:
        for si in subs_by_ent.get(i,()):
            if i in sel and i!=breaker and si not in TR: continue
            s=sub[si]
            if s[7]: continue
            if (_o_dec.environ.get('DECOR')=='1' or _o_dec.environ.get('HOPLEAF')=='1') and e[s[0]]['type']=='ARC': continue
            for c in cells(*s[3:7],0): g[c].append(si)
    return g
def ent_len(i): return sum(math.hypot(sub[si][5]-sub[si][3],sub[si][6]-sub[si][4]) for si in subs_by_ent.get(i,()))
LEAFT=('INSERT','HATCH','LINE','LWPOLYLINE','LEADER','CIRCLE','SOLID','ELLIPSE')
leaf=set()
for rnd in range(2):
    grid=build_grid(sel|leaf)
    for i,x in enumerate(e):
        if i in sel or i in leaf or x['type'] not in LEAFT or station(i): continue
        if i in R.get('xleaf',()): continue
        if x['type'] in('LINE','LWPOLYLINE','ARC') and ent_len(i)>0.6: continue
        if x['type']=='HATCH' and color(i)=='2': continue
        if (g1(x,2) or '').upper().startswith('BYPASS'): continue
        hit=False
        tol=0.15 if x['type']=='LEADER' else 0.05
        for si in subs_by_ent.get(i,()):
            s=sub[si]
            for c in cells(*s[3:7],tol):
                for sj in grid.get(c,()):
                    if segdist(s[3:7],sub[sj][3:7])<=tol: hit=True; break
                if hit: break
            if hit: break
        if hit: leaf.add(i)
grid=build_grid(sel|leaf)
discs=set(G2['discs'][d][0] for d in R['discs'])
for (i,cx,cy,r) in G2['discs']:
    if i in discs: continue
    for c in cells(cx-r,cy-r,cx+r,cy+r,0.06):
        for sj in grid.get(c,()):
            s=sub[sj]
            if segdist((cx,cy,cx,cy),s[3:7])<=r+0.06: discs.add(i); break
        if i in discs: break
dc={i:(cx,cy,r) for (i,cx,cy,r) in G2['discs']}
for i,x in enumerate(e):
    if x['type']!='INSERT' or i in sel or i in leaf or station(i) or i in R.get('xleaf',()): continue
    px,py=float(g1(x,10)),float(g1(x,20))
    for d in discs:
        cx,cy,r=dc[d]
        if math.hypot(px-cx,py-cy)<r+0.08: leaf.add(i); break
added=[]; dotblk=set()
for i,x in enumerate(e):
    if x['type']!='INSERT' or i in sel or i in leaf or station(i) or i in R.get('xleaf',()): continue
    ss=[sub[si] for si in subs_by_ent.get(i,()) if not sub[si][7]]
    if not ss: continue
    xs_=[v for s in ss for v in (s[3],s[5])]; ys_=[v for s in ss for v in (s[4],s[6])]
    if max(xs_)-min(xs_)>0.8 or max(ys_)-min(ys_)>0.8: continue
    for d in discs:
        cx,cy,r=dc[d]
        if abs(cx-xs_[0])>1.5 or abs(cy-ys_[0])>1.5: continue
        if any(segdist((cx,cy,cx,cy),s[3:7])<=r+0.04 for s in ss): leaf.add(i); dotblk.add(i); added.append((i,g1(x,2))); break
print('blocks on dots',added)
dotlead={}
for i,x in enumerate(e):
    if x['type']!='LEADER' or i in sel or i in leaf: continue
    xs_=[float(v) for k,v in x['g'] if k==10]; ys_=[float(v) for k,v in x['g'] if k==20]
    if len(xs_)<2: continue
    for d in discs:
        cx,cy,r=dc[d]
        for (ax_,ay_),(fx_,fy_) in (((xs_[0],ys_[0]),(xs_[-1],ys_[-1])),((xs_[-1],ys_[-1]),(xs_[0],ys_[0]))):
            if math.hypot(ax_-cx,ay_-cy)<=r+0.15: leaf.add(i); dotlead[i]=(fx_,fy_)
print('dot leaders',len(dotlead))
allsel=sel|leaf|discs
allgrid=collections.defaultdict(list)
for si,s in enumerate(sub):
    if s[7] or e[s[0]]['type'] in('MTEXT','TEXT','ARC'): continue
    for c in cells(*s[3:7],0): allgrid[c].append(si)
dcent={i:(cx,cy,r) for (i,cx,cy,r) in G2['discs']}
def tbox(tt):
    x=e[tt['i']]; h=tt['h'] or 0.1; n=max(1,len(tt['s'])); w=0.75*h*n
    ap=int((g1(x,71) or '1').strip() or 1) if x['type']=='MTEXT' else 7
    col=(ap-1)%3; row=(ap-1)//3
    cx=tt['x']+[w/2,0,-w/2][col]; cy=tt['y']+[-h/2,0,h/2][row]
    if x['type']=='MTEXT' and g1(x,11) is not None:
        ang=math.atan2(float(g1(x,21) or 0),float(g1(x,11) or 1)); ox,oy=cx-tt['x'],cy-tt['y']
        cx=tt['x']+ox*math.cos(ang)-oy*math.sin(ang); cy=tt['y']+ox*math.sin(ang)+oy*math.cos(ang)
    return cx,cy
def tpts(tt):
    cx,cy=tbox(tt); x=e[tt['i']]; h=tt['h'] or 0.1
    mT=re.search(r'\\T([0-9.]+);',g1(x,1) or ''); w=0.7*h*(float(mT.group(1)) if mT else 1.0)*max(1,len(tt['s']))
    ang=0.0
    if x['type']=='MTEXT' and g1(x,11) is not None: ang=math.atan2(float(g1(x,21) or 0),float(g1(x,11) or 1))
    ux,uy=math.cos(ang),math.sin(ang)
    return [(cx+k*w/2*ux,cy+k*w/2*uy) for k in (0,-0.5,0.5,-0.95,0.95)]
tsel=set(); tinfo={}; tsubs=set(R['subs'])
def is_sel_sub(si):
    i=sub[si][0]
    return (i in leaf) or (i==breaker) or (si in tsubs) or (i in sel and e[i]['type'] not in('LINE','LWPOLYLINE'))
for tt in T:
    if not tt['s']: continue
    if tt['i'] in allsel: tsel.add(tt['i']); continue
    dsi_=[None]; dai_=[None]
    def _dd(pts):
      ds=9; da=9
      for (cx,cy) in pts:
        for c in cells(cx,cy,cx,cy,0.75):
          for si in allgrid.get(c,()):
              d=segdist((cx,cy,cx,cy),sub[si][3:7])
              if d<da: da=d; dai_[0]=sub[si][0]
              if d<ds and is_sel_sub(si): ds=d; dsi_[0]=sub[si][0]
        for i,(dx,dy,r) in dcent.items():
          if abs(dx-cx)<1 and abs(dy-cy)<1:
              d=max(0,math.hypot(dx-cx,dy-cy)-r)
              if d<da: da=d; dai_[0]=('disc',i)
              if i in discs and d<ds: ds=d; dsi_[0]=('disc',i)
      return ds,da
    ds,da=_dd(tpts(tt)[:1])
    ok=(ds<0.6 and ds<=da+0.045) or (ds<1.0 and ds<=da+1e-9)
    if not ok and len(tt['s'])>=8 and da>0.5:
        d2,a2=_dd(tpts(tt))
        if d2<0.25 and d2<=a2+1e-9: ok=True; ds,da=d2,a2
    if ok and ds>da+1e-9 and dai_[0] is not None and not isinstance(dsi_[0],tuple):
        _o=dai_[0]
        if (isinstance(_o,tuple) and _o[1] not in discs) or (not isinstance(_o,tuple) and _o not in allsel and e[_o]['type']=='INSERT' and not station(_o)): ok=False
    if ok and dsi_[0] in dotblk and (ds>=0.4 or re.match(r'^B\d+\s+Z\d+',tt['s'].strip())): ok=False
    tinfo[tt['i']]=(ds,da)
    if ok: tsel.add(tt["i"])
if breaker is not None:
    bx0,by0=float(g1(e[breaker],10)),float(g1(e[breaker],20))
    for tt in T:
        if math.hypot(tt['x']-bx0,tt['y']-by0)<0.5 and tt['x']<=bx0+0.1:
            cx,cy=tbox(tt); best=(9,None)
            for c in cells(cx,cy,cx,cy,0.75):
                for si in allgrid.get(c,()):
                    d=segdist((cx,cy,cx,cy),sub[si][3:7])
                    if d<best[0]: best=(d,sub[si][0])
            _lineonly=bool(_om.environ.get('N138')) and best[1] is not None and e[best[1]]['type'] in('LINE','LWPOLYLINE')
            if best[1] is not None and best[1] not in allsel and best[1]!=breaker and not station(best[1]) and tt['i'] not in tsel and not _lineonly: continue
            tsel.add(tt['i'])
for i,(fx_,fy_) in dotlead.items():
    for tt in T:
        if tt['s'] and abs(tt['x']-fx_)<0.7 and -0.6<tt['y']-fy_<0.25: tsel.add(tt['i'])
_alld=[(i,cx,cy,r) for (i,cx,cy,r) in G2['discs']]
for tt in T:
    if tt['i'] in tsel or tt['s'].upper()!='SMRT': continue
    near=min(_alld,key=lambda d:math.hypot(d[1]-tt['x'],d[2]-tt['y']))
    if near[0] in discs and math.hypot(near[1]-tt['x'],near[2]-tt['y'])<0.75:
        tsel.add(tt['i'])
        for o in T:
            if o['s'] and o['i']!=tt['i'] and abs(o['x']-tt['x'])<0.8 and 0<tt['y']-o['y']<0.3: tsel.add(o['i'])
_DC=globals().get('_DECOR',set())
if _DC:
    import math as _mdn
    _sel_ins=[(float(g1(e[i],10)),float(g1(e[i],20))) for i in sel if e[i]['type']=='INSERT' and i not in _DC]
    for i in _DC:
        X,Y=float(g1(e[i],10)),float(g1(e[i],20))
        if any(abs(X-a)<1 and abs(Y-c)<1 and _mdn.hypot(X-a,Y-c)<0.9 for a,c in _sel_ins): sel.add(i)
Tby={tt['i']:tt for tt in T}
for tt in T:
    if tt['i'] in tsel or not tt['s']: continue
    if tt['s'].upper().startswith(('SMRT','SN ')):
        for o in T:
            if o['i'] in tsel and abs(o['x']-tt['x'])<0.8 and 0<tt['y']-o['y']<0.3: tsel.add(tt['i']); break
import os
if os.environ.get('TEXTGAP'):
    for tt in T:
        if tt['i'] in tsel or not tt['s'] or not tt['s'].upper().startswith(('SMRT','SN ')): continue
        for o in T:
            if o['i'] in tsel and re.fullmatch(r'\d{2,6}',o['s'].strip()) and abs(o['x']-tt['x'])<0.4 and 0<abs(tt['y']-o['y'])<0.5:
                tsel.add(tt['i']); break
    for tt in T:
        if tt['i'] in tsel or not tt['s'] or len(tt['s'])>12: continue
        for o in T:
            if o['i'] in tsel and o['s'].upper().startswith('SMRT') and abs(o['x']-tt['x'])<0.4 and 0<tt['y']-o['y']<0.5 and not re.fullmatch(r'\d+',tt['s'].strip()):
                tsel.add(tt['i']); break
import os
if os.environ.get('N138'):
    for tt in T:
        if tt['i'] in tsel or not tt['s'] or not tt['s'].upper().startswith(('SMRT','SN ')): continue
        for o in T:
            if o['i'] in tsel and re.fullmatch(r'\d{2,6}',o['s'].strip()) and abs(o['x']-tt['x'])<0.4 and 0<abs(tt['y']-o['y'])<0.5:
                tsel.add(tt['i']); break
    for tt in T:
        if tt['i'] in tsel or not tt['s'] or len(tt['s'])>12: continue
        for o in T:
            if o['i'] in tsel and o['s'].upper().startswith('SMRT') and abs(o['x']-tt['x'])<0.4 and 0<tt['y']-o['y']<0.5 and not re.fullmatch(r'\d+',tt['s'].strip()):
                tsel.add(tt['i']); break
if os.environ.get('N138'):
    _num=lambda o: re.fullmatch(r'\d{2,6}',o['s'].strip())
    for tt in list(T):
        if tt['i'] in tsel and tt['s'].upper().startswith('SMRT'):
            mine=any(o['i'] in tsel and _num(o) and abs(o['x']-tt['x'])<0.4 and 0<abs(tt['y']-o['y'])<0.5 for o in T)
            other=any(o['i'] not in tsel and _num(o) and abs(o['x']-tt['x'])<0.3 and 0<abs(tt['y']-o['y'])<0.5 for o in T)
            if other and not mine: tsel.discard(tt['i'])
if os.environ.get('N138') or os.environ.get('OWNER'):
    _bb={}
    for s_ in sub:
        i_=s_[0]
        if s_[7] or e[i_]['type']!='INSERT' or station(i_): continue
        b_=_bb.setdefault(i_,[9e9,9e9,-9e9,-9e9]); b_[0]=min(b_[0],s_[3],s_[5]); b_[1]=min(b_[1],s_[4],s_[6]); b_[2]=max(b_[2],s_[3],s_[5]); b_[3]=max(b_[3],s_[4],s_[6])
    _og=collections.defaultdict(list)
    for i_,b_ in _bb.items():
        for gx in range(int(b_[0]//1)-1,int(b_[2]//1)+2):
            for gy in range(int(b_[1]//1)-1,int(b_[3]//1)+2): _og[(gx,gy)].append(i_)
    def _bd(px,py,b_): return math.hypot(max(b_[0]-px,0,px-b_[2]),max(b_[1]-py,0,py-b_[3]))
    _pulled=set(sel)|set(leaf)
    def _owner(tt):
        best=(9,None)
        for (px,py) in tpts(tt):
            for i_ in _og[(int(px//1),int(py//1))]:
                d=_bd(px,py,_bb[i_])
                if d<best[0]: best=(d,i_)
        return best if best[0]<0.8 else (9,None)
    _num=lambda o: re.fullmatch(r'\d{2,6}',o['s'].strip())
    _own={}
    for tt in T:
        if tt['s'] and (_num(tt) or tt['s'].strip().upper()=='S'): _own[tt['i']]=_owner(tt)[1]
    for tt in T:
        if tt['s'] and not _num(tt) and tt['s'].upper().startswith(('SMRT','SN ')) and len(tt['s'])<=12 and tt['i'] not in _own:
            c=[(math.hypot(o['x']-tt['x'],o['y']-tt['y']),o['i']) for o in T if o['i'] in _own and _own[o['i']] is not None and abs(o['x']-tt['x'])<0.6 and 0<abs(o['y']-tt['y'])<0.6]
            _own[tt['i']]=_own[min(c)[1]] if c else _owner(tt)[1]
    _drop=[i for i in tsel if _own.get(i) is not None and _own[i] not in _pulled]
    _add=[tt['i'] for tt in T if tt['i'] not in tsel and _own.get(tt['i']) is not None and _own[tt['i']] in _pulled]
    for tt in T:
        if tt['i'] in tsel and tt['s'].strip().upper()=='S' and _owner(tt)[0]>0.3: _drop.append(tt['i'])
    for i in _drop: tsel.discard(i)
    for i in _add: tsel.add(i)
    print('owner rule: dropped',len(_drop),'added',len(_add), [tx['s'] for tx in T if tx['i'] in _drop][:12])
import os
_ex={int(v) for v in os.environ.get('EXCLUDE','').split(',') if v.strip()}
tsel-=_ex; leaf-=_ex
pickle.dump(dict(geo=sel|leaf,traced=sel,leaf=leaf,discs=discs,texts=tsel,tinfo=tinfo),open(outp,'wb'))
print('traced',len(sel),'leaf',len(leaf),'discs',len(discs),'texts',len(tsel))
