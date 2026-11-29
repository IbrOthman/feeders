import os,re
import pickle,math,collections,sys,re,os
e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb')); T=pickle.load(open('texts.pkl','rb'))
trf,outp=sys.argv[1],sys.argv[2]; breaker=int(sys.argv[3]) if len(sys.argv)>3 else None
R=pickle.load(open(trf,'rb')); sub=G2['sub']
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
def color(i): return (g1(e[i],62) or '').strip()
def station(i): return (color(i)=='230' or (g1(e[i],2) or '').startswith('HVCB')) and i not in globals().get('_CONDUCT',()) and not (os.environ.get('STRISER')=='1' and (g1(e[i],2) or '').upper().startswith('RISER'))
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
            if e[i]['type']=='ARC' or (g1(e[i],2) or '').upper().startswith('CONN1_2'): continue
            for c in cells(*s[3:7],0): g[c].append(si)
    return g
def ent_len(i): return sum(math.hypot(sub[si][5]-sub[si][3],sub[si][6]-sub[si][4]) for si in subs_by_ent.get(i,()))
LEAFT=('INSERT','HATCH','LINE','LWPOLYLINE','LEADER','CIRCLE','SOLID','ELLIPSE')
leaf=set()
for rnd in range(2):
    grid=build_grid(sel|leaf)
    for i,x in enumerate(e):
        if i in sel or i in leaf or x['type'] not in LEAFT or station(i): continue
        if x['type'] in('LINE','LWPOLYLINE','ARC') and ent_len(i)>0.6: continue
        if x['type']=='HATCH' and color(i)=='2': continue
        if (g1(x,2) or '').upper().startswith('BYPASS'): continue
        if (g1(x,2) or '').upper().startswith('CONN1_2'): continue
        if (g1(x,2) or '').upper().startswith('PMT'):
            _px,_py=float(g1(x,10)),float(g1(x,20)); _hit=False
            for c in cells(_px,_py,_px,_py,0.05):
                for sj in grid.get(c,()):
                    if segdist((_px,_py,_px,_py),sub[sj][3:7])<=0.05 and sub[sj][0]!=i: _hit=True; break
                if _hit: break
            if not _hit: continue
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
    if x['type']!='INSERT' or i in sel or i in leaf or station(i): continue
    px,py=float(g1(x,10)),float(g1(x,20))
    for d in discs:
        cx,cy,r=dc[d]
        if math.hypot(px-cx,py-cy)<r+0.08: leaf.add(i); break
added=[]; dotblk=set()
for i,x in enumerate(e):
    if x['type']!='INSERT' or i in sel or i in leaf or station(i): continue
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
FRM=[]
for i,x in enumerate(e):
    if x['type']=='LWPOLYLINE' and int((g1(x,70) or '0').strip() or 0)&1 and not station(i):
        xs_=[float(v) for k,v in x['g'] if k==10]; ys_=[float(v) for k,v in x['g'] if k==20]
        if xs_ and max(xs_)-min(xs_)<4 and max(ys_)-min(ys_)<4: FRM.append((i,min(xs_),min(ys_),max(xs_),max(ys_)))
def _inside(px,py,f,m=0.0): return f[1]-m<=px<=f[3]+m and f[2]-m<=py<=f[4]+m
anch=[(dc[d][0],dc[d][1]) for d in discs]+[(float(g1(e[i],10)),float(g1(e[i],20))) for i in sel if e[i]['type']=='INSERT']
frames=[f for f in FRM if any(_inside(px,py,f,-0.01) for px,py in anch)]
frame_txt=set()
for f in frames:
    leaf.add(f[0])
    for i,x in enumerate(e):
        if i in sel or i in leaf or station(i) or x['type'] in('MTEXT','TEXT'): continue
        ss=[sub[si] for si in subs_by_ent.get(i,()) if not sub[si][7]]
        if ss and all(_inside(s[3],s[4],f,0.02) and _inside(s[5],s[6],f,0.02) for s in ss):
            if x['type']=='HATCH' and color(i)=='2': discs.add(i)
            else: leaf.add(i)
    for tt in T:
        if tt['s'] and (_inside(tt['x'],tt['y'],f,0.0) or (f[1]-0.2<=tt['x']<=f[3]+0.2 and f[4]<tt['y']<f[4]+0.6)): frame_txt.add(tt['i'])
print('frames',[(f[0],round(f[1],2),round(f[2],2)) for f in frames])
allsel=sel|leaf|discs
allgrid=collections.defaultdict(list)
import os as _ot
_TINY=float(_ot.environ.get('TINYSKIP','0') or 0)
_ecnt=collections.Counter()
for x_ in sub: _ecnt[x_[0]]+=math.hypot(x_[5]-x_[3],x_[6]-x_[4])
for si,s in enumerate(sub):
    if s[7] or e[s[0]]['type'] in('MTEXT','TEXT','ARC'): continue
    if _TINY and e[s[0]]['type']=='LINE' and _ecnt[s[0]]<_TINY: continue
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
_PM=[]
for _i,_x in enumerate(e):
    if _x['type']=='INSERT' and (g1(_x,2) or '').upper().startswith('PMT'):
        _px,_py=float(g1(_x,10)),float(g1(_x,20)); _u=None
        for _si in subs_by_ent.get(_i,()):
            _s=sub[_si]
            if _s[7]: continue
            for (_ax,_ay),(_bx,_by) in (((_s[3],_s[4]),(_s[5],_s[6])),((_s[5],_s[6]),(_s[3],_s[4]))):
                if math.hypot(_ax-_px,_ay-_py)<0.005 and math.hypot(_bx-_ax,_by-_ay)>0.03:
                    _L=math.hypot(_bx-_ax,_by-_ay); _u=((_bx-_ax)/_L,(_by-_ay)/_L)
        if _u is None: continue
        _ux,_uy=_u; _PM.append((_i,_px+0.079*_ux,_py+0.079*_uy,_ux,_uy))
_pg=collections.defaultdict(list)
for _p in _PM: _pg[(int(_p[1]//0.5),int(_p[2]//0.5))].append(_p)
def _pmt_owner(tt):
    cx,cy=tbox(tt); best=None
    for a in(-1,0,1):
        for c in(-1,0,1):
            for (i,bx,by,ux,uy) in _pg[(int(cx//0.5)+a,int(cy//0.5)+c)]:
                al=(cx-bx)*ux+(cy-by)*uy; pe=abs(-(cx-bx)*uy+(cy-by)*ux)
                if -0.02<al<0.45 and pe<0.08:
                    d=math.hypot(al,pe)
                    if best is None or d<best[0]: best=(d,i)
    if best is None: return None
    return best[1] in leaf or best[1] in sel
_LB=[(i,float(g1(x,10)),float(g1(x,20))) for i,x in enumerate(e) if x['type']=='INSERT' and (g1(x,2) or '').upper().startswith('LBS') and (g1(x,62) or '').strip() in('1','10','12')]
def _lbs_near(tt):
    cx,cy=tbox(tt); best=None
    for (i,x,y) in _LB:
        d=math.hypot(x-cx,y-cy)
        if d<0.7 and (best is None or d<best[0]): best=(d,i)
    return best[1] if best else None
_stg=collections.defaultdict(list)
for _s in sub:
    if not _s[7] and station(_s[0]):
        for c in cells(*_s[3:7],0): _stg[c].append(_s)
def _near_station(tt):
    cx,cy=tbox(tt)
    for (px,py) in ((tt['x'],tt['y']),(cx,cy)):
      for c in cells(px,py,px,py,1.5):
        for _s in _stg.get(c,()):
            if segdist((px,py,px,py),_s[3:7])<1.5: return True
    return False
tsel=set(); tinfo={}; tsubs=set(R['subs'])
def is_sel_sub(si):
    i=sub[si][0]
    return (i in leaf) or (i==breaker) or (si in tsubs) or (i in sel and e[i]['type'] not in('LINE','LWPOLYLINE'))
for tt in T:
    if not tt['s']: continue
    if tt['i'] in allsel: tsel.add(tt['i']); continue
    if tt['h']>=0.2 and _near_station(tt): continue
    dsi_=[None]; dai_=[None]; dun_=[9]
    def _dd(pts):
      ds=9; da=9
      for (cx,cy) in pts:
        for c in cells(cx,cy,cx,cy,0.75):
          for si in allgrid.get(c,()):
              d=segdist((cx,cy,cx,cy),sub[si][3:7])
              if d<da: da=d; dai_[0]=sub[si][0]
              if d<ds and is_sel_sub(si): ds=d; dsi_[0]=sub[si][0]
              if not is_sel_sub(si) and sub[si][0] not in allsel and d<dun_[0]: dun_[0]=d
        for i,(dx,dy,r) in dcent.items():
          if abs(dx-cx)<1 and abs(dy-cy)<1:
              d=max(0,math.hypot(dx-cx,dy-cy)-r)
              if d<da: da=d; dai_[0]=('disc',i)
              if i in discs and d<ds: ds=d; dsi_[0]=('disc',i)
      return ds,da
    ds,da=_dd(tpts(tt)[:1])
    ok=(ds<0.6 and ds<=da+float(os.environ.get('SELTOL','0.045'))) or (ds<1.0 and ds<=da+1e-9)
    if not ok and len(tt['s'])>=8 and da>0.5:
        d2,a2=_dd(tpts(tt))
        if d2<0.25 and d2<=a2+1e-9: ok=True; ds,da=d2,a2
    if ok and ds>da+1e-9 and dai_[0] is not None and not isinstance(dsi_[0],tuple):
        _o=dai_[0]
        if (isinstance(_o,tuple) and _o[1] not in discs) or (not isinstance(_o,tuple) and _o not in allsel and e[_o]['type']=='INSERT' and not station(_o)): ok=False
    _po=_pmt_owner(tt) if re.match(r'^\d{4,}$',tt['s'].strip()) else None
    if _po is False: ok=False
    if _po is True and not ok and ds<0.5 and not (dai_[0] is not None and not isinstance(dai_[0],tuple) and dai_[0] not in allsel and e[dai_[0]]['type']=='INSERT'): ok=True
    if tt['col']=='1':
        _lb=_lbs_near(tt)
        if _lb is not None: ok = _lb in allsel
    if ok and tt['s'].isdigit() and ds>0.45 and dun_[0]<ds+0.1: ok=False
    if ok and dsi_[0] in dotblk and (ds>=0.4 or re.match(r'^B\d+\s+Z\d+',tt['s'].strip())): ok=False
    tinfo[tt['i']]=(ds,da)
    if ok: tsel.add(tt["i"])
if breaker is not None:
    bx0,by0=float(g1(e[breaker],10)),float(g1(e[breaker],20))
    for tt in T:
        if math.hypot(tt['x']-bx0,tt['y']-by0)<0.5 and (tt['x']<=bx0+0.1 or (tt['s'].isdigit() and tt['y']<by0)):
            cx,cy=tbox(tt); best=(9,None)
            for c in cells(cx,cy,cx,cy,0.75):
                for si in allgrid.get(c,()):
                    d=segdist((cx,cy,cx,cy),sub[si][3:7])
                    if d<best[0]: best=(d,sub[si][0])
            if best[1] is not None and best[1] not in allsel and best[1]!=breaker and not station(best[1]) and tt['i'] not in tsel: continue
            tsel.add(tt['i'])
tsel|=frame_txt
for i in leaf:
    x=e[i]
    if x['type']!='LEADER': continue
    xs_=[float(v) for k,v in x['g'] if k==10]; ys_=[float(v) for k,v in x['g'] if k==20]
    if len(xs_)<2 or i in dotlead: continue
    fx_,fy_=xs_[-1],ys_[-1]
    for tt in T:
        if tt['s'] and min(math.hypot(tt['x']-fx_,tt['y']-fy_),math.hypot(tbox(tt)[0]-fx_,tbox(tt)[1]-fy_))<0.35: tsel.add(tt['i'])
for i,(fx_,fy_) in dotlead.items():
    for tt in T:
        if tt['s'] and abs(tt['x']-fx_)<0.7 and -0.6<tt['y']-fy_<0.25: tsel.add(tt['i'])
_alld=[(i,cx,cy,r) for (i,cx,cy,r) in G2['discs']]
for tt in T:
    if (tt['i'] in tsel and os.environ.get('SMRTLEFT')!='1') or tt['s'].upper()!='SMRT': continue
    near=min(_alld,key=lambda d:math.hypot(d[1]-tt['x'],d[2]-tt['y']))
    if near[0] in discs and math.hypot(near[1]-tt['x'],near[2]-tt['y'])<0.75:
        tsel.add(tt['i'])
        def _span(o):
            cx,_=tbox(o); w=0.7*(o['h'] or 0.1)*1.43*max(1,len(o['s'])); return cx-w/2,cx+w/2
        a0,a1=_span(tt); best=None
        for o in T:
            if o['s'] and o['i']!=tt['i'] and abs(o['x']-tt['x'])<0.8 and 0<tt['y']-o['y']<0.3:
                b0,b1=_span(o); ov=(min(a1,b1)-max(a0,b0))/max(1e-6,a1-a0)
                k=(ov,-(tt['y']-o['y']))
                if ov>0 and (best is None or k>best[0]): best=(k,o['i'])
        if best: tsel.add(best[1])
        if os.environ.get('SMRTLEFT')=='1':
            best=None
            for o in T:
                if o['s'] and o['i']!=tt['i'] and '-' in o['s'] and any(c.isdigit() for c in o['s']) and abs(o['y']-tt['y'])<0.12:
                    b0,b1=_span(o)
                    if -0.6<a0-b1<0.8 and b0<a0 and (best is None or abs(a0-b1)<best[0]): best=(abs(a0-b1),o['i'])
            if best: tsel.add(best[1])
# RULE DOTDATA (Ibrahim, MB8 11-2026)
if os.environ.get('DOTDATA')=='1':
    for d in discs:
        cx,cy,r=dc[d]
        for j,x in enumerate(e):
            if x['type']!='INSERT' or 'RMU' not in (g1(x,2) or '').upper(): continue
            sl=_SBE.get(j,()) if isinstance(_SBE,dict) else ()
            if not sl: continue
            if min(segdist((cx,cy,cx,cy),G2['sub'][k][3:7]) for k in sl)>r+0.12: continue
            sel.add(j)
            xs=[v for k in sl for v in (G2['sub'][k][3],G2['sub'][k][5])]; ys=[v for k in sl for v in (G2['sub'][k][4],G2['sub'][k][6])]
            bx0,bx1,by0,by1=min(xs),max(xs),min(ys),max(ys)
            best=None
            for tt in T:
                if not re.fullmatch(r'\d{5}',tt['s'].strip()): continue
                dx=max(bx0-tt['x'],0,tt['x']-bx1); dy=max(by0-tt['y'],0,tt['y']-by1); dd=math.hypot(dx,dy)
                if dd<0.6 and (best is None or dd<best[0]): best=(dd,tt['i'])
            if best: tsel.add(best[1])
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
_ex={int(v) for v in os.environ.get('EXCLUDE','').split(',') if v.strip()}
tsel-=_ex; leaf-=_ex
# RULE BAYDATA (Ibrahim MB8 27-11)
if breaker is not None and os.environ.get('BAYDATA','1')=='1':
    _bs=[G2['sub'][k] for k in (_SBE.get(breaker,()) if isinstance(_SBE,dict) else ())]
    if _bs:
        _bx=[v for q in _bs for v in (q[3],q[5])]; _by=[v for q in _bs for v in (q[4],q[6])]
        _cx,_cy=(min(_bx)+max(_bx))/2,(min(_by)+max(_by))/2
        _win=[tt for tt in T if -0.15<=tt['x']-_cx<=0.65 and -0.45<=tt['y']-_cy<=0.65 and re.fullmatch(r'\d{3}',tt['s'].strip())]
        _anc={tt['s'].strip()[:2] for tt in _win if tt['i'] in tsel}
        for tt in _win:
            if tt['i'] in tsel or tt['s'].strip()[:2] not in _anc: continue
            tsel.add(tt['i'])
        for _j,_x in _NE:
            if _j in sel or _j in leaf or _x['type'] not in('LINE','LWPOLYLINE') or station(_j): continue
            _ss=[G2['sub'][k] for k in _SBE.get(_j,())]
            if _ss and all(_cx-0.05<=min(q[3],q[5]) and max(q[3],q[5])<=_cx+0.65 and _cy-0.8<=min(q[4],q[6]) and max(q[4],q[6])<=_cy+0.8 for q in _ss): leaf.add(_j)
pickle.dump(dict(geo=sel|leaf,traced=sel,leaf=leaf,discs=discs,texts=tsel,tinfo=tinfo),open(outp,'wb'))
print('traced',len(sel),'leaf',len(leaf),'discs',len(discs),'texts',len(tsel))
