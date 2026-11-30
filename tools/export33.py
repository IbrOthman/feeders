import os,pickle,math,re,collections,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
matplotlib.rcParams['lines.scale_dashes']=False
matplotlib.rcParams['pdf.fonttype']=int(os.environ.get('PDFFONT','3'))
from matplotlib.collections import LineCollection
import matplotlib.font_manager as fm
TITLEFONT='TitleBold.ttf'
fm.fontManager.addfont(TITLEFONT); CAIRO=fm.FontProperties(fname=TITLEFONT)
import colorsys
LIB=os.environ.get('TXTFONT','Inter-Light.ttf')
fm.fontManager.addfont(LIB); THIN=fm.FontProperties(fname=LIB)
from fontTools.ttLib import TTFont as _TT
_tt=_TT(LIB); _cmap=_tt.getBestCmap(); _hm=_tt['hmtx']; _upm=_tt['head'].unitsPerEm
def _adv(ch):
    g=_cmap.get(ord(ch)); return (_hm[g][0]/_upm) if g else 0.6
e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb')); P=pickle.load(open('prims.pkl','rb'))
trf,selp,feeder,st_no,st_name,outbase,breaker=sys.argv[1:8]; breaker=int(breaker)
R=pickle.load(open(trf,'rb')); S=pickle.load(open(selp,'rb')); sub=G2['sub']
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
def gl(x,c): return [v for k,v in x['g'] if k==c]
def f(x,c,d=0.0):
    v=g1(x,c); return float(v) if v is not None else d
ACI={'0':'#000000','1':'#f00000','2':'#e6d800','3':'#00b400','4':'#00c8c8','5':'#0000ff','6':'#d200d2','7':'#000000','10':'#f00000','12':'#c00000','14':'#b00000','30':'#ff8000','92':'#00b400','94':'#00b400','172':'#008080','230':'#fe0060','212':'#a0005f','9':'#808080'}
def aci(v):
    v=str(v).strip()
    if v in ACI: return ACI[v]
    try: n=int(v)
    except: return '#000000'
    if 10<=n<=249:
        h=((n//10)-1)*15/360.0; lvl=[1.0,0.8,0.65,0.5,0.35][(n%10)//2]
        r,g,b_=colorsys.hsv_to_rgb(h,0.5 if n%2 else 1.0,lvl); return '#%02x%02x%02x'%(int(r*255),int(g*255),int(b_*255))
    return '#808080' if n>=250 else '#000000'
def col(x): return aci(g1(x,62) or '7')
LT={'DGN Style 4':(0,(7.92,3,2.04,3)),'DGN Style 2':(0,(6,3)),'DGN Style 3':(0,(1.5,3)),'DGN Style 5':(0,(7.92,3,2.04,3,2.04,3)),'DGN Style 7':(0,(7.92,3,2.04,3))}
prims_by=collections.defaultdict(list)
for p in P: prims_by[p[0]].append(p)
tr=collections.defaultdict(list)
for si in R['subs']: tr[sub[si][0]].append(si)
allsubs=collections.defaultdict(int)
for s in sub:
    if not s[7]: allsubs[s[0]]+=1
geo=set(S['geo']); discs=set(S['discs']); texts=set(S['texts'])
st_ly=None; st_box=None; st_texts=[]
def _segs(i): return [p for p in prims_by[i] if p[1]=='seg']
def _is230(i): return (g1(e[i],62) or '').strip()=='230'
_bx,_by=f(e[breaker],10),f(e[breaker],20)
_buses=[i for i,x in enumerate(e) if x['type']=='LINE' and _is230(i) and abs(f(x,20)-f(x,21))<1e-3 and 0<f(x,20)-_by<0.5 and min(f(x,10),f(x,11))-0.05<_bx<max(f(x,10),f(x,11))+0.05]
_risers=[i for i,x in enumerate(e) if x['type']=='INSERT' and (g1(x,2) or '').upper().startswith('RISER') and abs(f(x,10)-_bx)<1.0 and any(abs(f(x,20)-f(e[k],20))<0.03 for k in _buses)]
if _buses and _risers:
    lb=_buses[0]; rs=_risers[0]; rx,ry=f(e[rs],10),f(e[rs],20)
    box_cands=[i for i,x in enumerate(e) if x['type']=='INSERT' and (g1(x,2) or '').upper().startswith('HVCB') and abs(f(x,10)-rx)<2.5 and 0<f(x,20)-ry<4]
    lines=[i for i,x in enumerate(e) if x['type']=='LINE' and not _is230(i) and abs(f(x,10)-rx)<2.5 and -0.1<f(x,20)-ry<4]
    def bb(i):
        q=_segs(i); xs_=[v for p in q for v in (p[2],p[4])]; ys_=[v for p in q for v in (p[3],p[5])]
        return min(xs_),min(ys_),max(xs_),max(ys_)
    chain={rs}; front=[(rx,ry)]; found=None
    while front and found is None:
        px,py=front.pop()
        for i in lines:
            if i in chain: continue
            x=e[i]; a=(f(x,10),f(x,20)); c=(f(x,11),f(x,21))
            for p_,o_ in ((a,c),(c,a)):
                if math.hypot(p_[0]-px,p_[1]-py)<0.01: chain.add(i); front.append(o_)
        for i in box_cands:
            X0_,Y0_,X1_,Y1_=bb(i)
            if X0_-0.02<=px<=X1_+0.02 and Y0_-0.02<=py<=Y1_+0.02: found=i
    if found is not None:
        st_box=found; X0_,Y0_,X1_,Y1_=bb(found)
        cx_=min(min(f(e[i],10),f(e[i],11)) for i in chain if e[i]['type']=='LINE')
        for i in lines:
            x=e[i]
            if min(f(x,10),f(x,11))>=cx_-0.05 and max(f(x,10),f(x,11))<=X1_+0.05 and min(f(x,20),f(x,21))>=Y0_-1.5 and max(f(x,20),f(x,21))<=Y1_+1.0: chain.add(i)
        tops=[max(f(e[i],20),f(e[i],21)) for i in chain if e[i]['type']=='LINE']
        st_ly=max(tops); chain.add(found)
        bl=e[lb]
        if abs(f(bl,10)-f(bl,11))<2.5: chain.add(lb)
        geo|=chain
        bcx,bcy=(X0_+X1_)/2,(Y0_+Y1_)/2
        hv=[((bb(j)[0]+bb(j)[2])/2,(bb(j)[1]+bb(j)[3])/2) for j,x in enumerate(e) if x['type']=='INSERT' and (g1(x,2) or '').upper().startswith('HVCB') and abs(f(x,10)-bcx)<3 and abs(f(x,20)-bcy)<3 and _segs(j)]
        for i,x in enumerate(e):
            if x['type'] not in('TEXT','MTEXT'): continue
            tx,ty=f(x,10),f(x,20); d=math.hypot(tx-bcx,ty-bcy)
            raw=re.sub(r'\\[A-Za-z][^;\\]*;','',g1(x,1) or '').strip()
            if d<0.6 and raw.isdigit() and min(math.hypot(tx-hx,ty-hy) for hx,hy in hv)>=d-1e-6: texts.add(i); st_texts.append(raw)
        print('station feed: box',found,'lines',len(chain),'upper bus y',round(st_ly,2),'labels',st_texts)
import os
MV=None; MVB=[]
if os.environ.get('MOVE'):
    _bx,_d=os.environ['MOVE'].split('|'); _d=tuple(map(float,_d.split(',')))
    MVB=[tuple(map(float,q.split(','))) for q in _bx.split(';')]; MV=(0,0,0,0)+_d
def inb(x,y): return MV is not None and any(a<=x<=c and b_<=y<=d for a,b_,c,d in MVB)
def anchor(i):
    x=e[i]
    if x['type'] in('TEXT','MTEXT','INSERT') or not prims_by[i]: return f(x,10),f(x,20)
    p=[q for q in prims_by[i] if q[1]=='seg']
    if not p: return f(x,10),f(x,20)
    return sum(q[2] for q in p)/len(p), sum(q[3] for q in p)/len(p)
def mvpt(x,y): return (x+MV[4],y+MV[5]) if inb(x,y) else (x,y)
CUR=[None]
xs=[];ys=[]
for i in geo|discs:
    if e[i]['type'] in('LINE','LWPOLYLINE') and i in tr and len(tr[i])<allsubs[i]: continue
    for p in prims_by[i]:
        if p[1]=='seg': xs+=[p[2],p[4]]; ys+=[p[3],p[5]]
for si in R['subs']: xs+=[sub[si][3],sub[si][5]]; ys+=[sub[si][4],sub[si][6]]
for i in texts:   # keep every label on the page (text extents, not only line work)
    x_=e[i]
    if x_['type'] not in('MTEXT','TEXT'): continue
    _h=f(x_,40,0.1); _n=len(re.sub(r'\\[A-Za-z][^;\\]*;','',g1(x_,1) or '').strip()); _w=0.7*_h*1.43*max(1,_n)
    _x,_y=f(x_,10),f(x_,20)
    if math.hypot(_x-f(e[breaker],10),_y-f(e[breaker],20))>60: continue
    xs+=[_x-_w,_x+_w]; ys+=[_y-_h*1.2,_y+_h*1.2]
if MV is not None:
    _p=[mvpt(a,b_) for a,b_ in zip(xs,ys)]; xs=[q[0] for q in _p]; ys=[q[1] for q in _p]
bx,by=f(e[breaker],10),f(e[breaker],20)
TH=0.75
TLY=st_ly if st_ly is not None else by+1.15
if st_ly is None:
    _near=[(sub[si][4]+sub[si][6])/2 for si in R['subs'] if math.hypot((sub[si][3]+sub[si][5])/2-bx,(sub[si][4]+sub[si][6])/2-by)<0.6]
    # Ibrahim 30-11 (IC5 9066): a long first line has its middle far away, so also look at line ends touching the breaker
    if not _near: _near=[sub[si][k] for si in R['subs'] for k in (4,6) if math.hypot(sub[si][k-1]-bx,sub[si][k]-by)<0.9]
    if _near and sum(_near)/len(_near)>by: TLY=by-0.5
# Ibrahim 28-11: station on the outside, feeder name on the inside (the side the feeder runs to)
_nr=[(sub[si][4]+sub[si][6])/2 for si in R['subs'] if math.hypot((sub[si][3]+sub[si][5])/2-bx,(sub[si][4]+sub[si][6])/2-by)<1.5]
FUP=bool(_nr) and sorted(_nr)[len(_nr)//2]>by+0.05
title_top=TLY+2*0.55+0.55
xs+=[bx-7.5]; ys+=[title_top]
if FUP: ys+=[TLY-1.8,TLY+1.3]
import os, bisect
COMPACT=os.environ.get('COMPACT','0')=='1'
def _ident(v): return v
FX=FY=_ident
xs=[FX(v) for v in xs]; ys=[FY(v) for v in ys]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
PW,PH=3168,2448; margin=90
sc=min((PW-2*margin)/(x1-x0),(PH-2*margin)/(y1-y0))
ox=(PW-sc*(x1-x0))/2-sc*x0; oy=(PH-sc*(y1-y0))/2-sc*y0
def tp(x,y):
    if MV is not None:
        if CUR[0] is None: x,y=mvpt(x,y)
        elif CUR[0]: x,y=x+MV[4],y+MV[5]
    return ox+sc*FX(x), oy+sc*FY(y)
fig=plt.figure(figsize=(44,34)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,PW); ax.set_ylim(0,PH); ax.axis('off')
groups=collections.defaultdict(list)
CUTS=[]
def addseg(c,style,x1_,y1_,x2_,y2_):
    if MV is not None and CUR[0] is None and inb(x1_,y1_)!=inb(x2_,y2_):
        if inb(x1_,y1_): x1_,y1_,x2_,y2_=x2_,y2_,x1_,y1_
        lo,hi=0.0,1.0
        for _ in range(40):
            m=(lo+hi)/2
            if inb(x1_+(x2_-x1_)*m,y1_+(y2_-y1_)*m): hi=m
            else: lo=m
        bx_,by_=x1_+(x2_-x1_)*lo,y1_+(y2_-y1_)*lo; ix_,iy_=x1_+(x2_-x1_)*hi,y1_+(y2_-y1_)*hi
        L=math.hypot(x2_-x1_,y2_-y1_) or 1; ux,uy=(x2_-x1_)/L,(y2_-y1_)/L
        groups[(c,style)].append([tp(x1_,y1_),tp(bx_,by_)]); groups[(c,style)].append([tp(ix_,iy_),tp(x2_,y2_)])
        CUTS.append((bx_,by_,ix_+MV[4],iy_+MV[5],ux,uy,c)); return
    groups[(c,style)].append([tp(x1_,y1_),tp(x2_,y2_)])
fills=[]
for i in geo|discs:
    x=e[i]; T_=x['type']
    if T_ in('MTEXT','TEXT'): continue
    CUR[0]=None if T_ in('LINE','LWPOLYLINE') else inb(*anchor(i))
    c=col(x); lt=g1(x,6) or 'Continuous'
    style=LT.get(lt,'solid') if T_ in('LINE','LWPOLYLINE') else 'solid'
    if T_ in('LINE','LWPOLYLINE') and i in tr and len(tr[i])<allsubs[i]:
        for si in tr[i]:
            s=sub[si]
            if not s[7]: addseg(c,style,*s[3:7])
        continue
    if T_=='SOLID':
        pts=[(f(x,10),f(x,20)),(f(x,11),f(x,21)),(f(x,13,f(x,12)),f(x,23,f(x,22))),(f(x,12),f(x,22))]
        fills.append(([tp(*q) for q in pts],c)); continue
    if T_=='HATCH':
        pts=[(p[2],p[3]) for p in prims_by[i] if p[1]=='seg']
        if pts: fills.append(([tp(*q) for q in pts],c))
        continue
    if T_=='LEADER':
        xs_=[float(v) for v in gl(x,10)]; ys_=[float(v) for v in gl(x,20)]
        if len(xs_)>=2:
            dx,dy=xs_[1]-xs_[0],ys_[1]-ys_[0]; L=math.hypot(dx,dy) or 1; ux,uy=dx/L,dy/L; al,aw=0.09,0.03
            bx_,by_=xs_[0]+ux*al,ys_[0]+uy*al
            fills.append(([tp(xs_[0],ys_[0]),tp(bx_-uy*aw,by_+ux*aw),tp(bx_+uy*aw,by_-ux*aw)],c))
    for p in prims_by[i]:
        if p[1]!='seg' or (len(p)>7 and p[7]=='tb'): continue
        addseg(c,style,*p[2:6])
for (c,st),segs in groups.items():
    ax.add_collection(LineCollection(segs,colors=c,linewidths=0.48,linestyles=[st],zorder=2))
for pts,c in fills:
    ax.add_patch(plt.Polygon(pts,closed=True,color=c,zorder=3,lw=0))
def track_of(raw):
    m=re.search(r'\\T([0-9.]+);',raw or '')
    return float(m.group(1)) if m else 1.0
def clean(s):
    s=re.sub(r'\\[A-Za-z][^;\\]*;','',s).replace('\\P','\n').replace('{','').replace('}','')
    # Ibrahim 29-11: MicroStation underline/overline codes (\L \l \O \o \K \k, %%u %%o) are formatting, never text
    s=re.sub(r'\\[LlOoKk]','',s); s=re.sub(r'%%[uUoO]','',s)
    try: s=s.encode('latin-1').decode('utf-8','ignore')
    except Exception: pass
    s='\n'.join(l.strip() for l in s.split('\n') if l.strip())
    s=s.replace('%%d','°').replace('%%D','°').replace('%%c','Ø').replace('%%C','Ø').replace('%%p','±').replace('%%P','±').strip()
    return s
TB=[]
# Ibrahim 30-11: letters must sit close together like MicroStation (no stretching to fill the cell)
CHW=float(os.environ.get('CHWV','0'))
def draw_text(s,x,y,h,rot,ap,c,fp=None,z=4,T=1.0):
    if '\n' in s:
        # Ibrahim 30-11: text written on several lines in MicroStation stays on several lines (SMRT / AW12B-2 / SW-1)
        L=s.split('\n'); n=len(L); step=h*5/3; ha=(ap-1)%3; va=(ap-1)//3
        top={0:0.0,1:((n-1)*step+h)/2,2:(n-1)*step+h}[va]
        r=math.radians(rot); dx,dy=math.sin(r),-math.cos(r)
        for k,l in enumerate(L):
            o=k*step-top
            draw_text(l,x+dx*o,y+dy*o,h,rot,1+ha,c,fp,z,T)
        return
    X,Y=tp(x,y); H=h*sc
    if H<0.7 or not s: return
    ha=(ap-1)%3; va=(ap-1)//3
    if fp is not None or any('؀'<=ch<='ۿ' for ch in s):
        kw=dict(fontproperties=fp) if fp is not None else dict(family='DejaVu Sans')
        ax.text(X,Y,s,fontsize=H/0.727,rotation=rot,ha=['left','center','right'][ha],va=['top','center','baseline'][va],color=c,rotation_mode='anchor',zorder=z,**kw); return
    fs=H/0.727
    g=[_adv(ch)*fs for ch in s]
    target=CHW*H*T*len(s)
    extra=max(0.0,(target-sum(g))/len(s))
    advs=[a+extra for a in g]
    W=sum(advs)-extra
    r=math.radians(rot); ux,uy=math.cos(r),math.sin(r); vx,vy=-uy,ux
    dx0=[0,-W/2,-W][ha]; dy0=[-H,-H/2,0][va]
    px,py=X+ux*dx0+vx*dy0, Y+uy*dx0+vy*dy0
    _c=[(X+ux*dx0+vx*dy0+ux*a_+vx*b_,Y+uy*dx0+vy*dy0+uy*a_+vy*b_) for a_ in (0,W) for b_ in (0,H)]
    TB.append((min(p[0] for p in _c),min(p[1] for p in _c),max(p[0] for p in _c),max(p[1] for p in _c)))
    if os.environ.get('STRETCH'):
        # Ibrahim 30-11: letters were spaced out; widen each letter to fill its MicroStation cell instead of leaving gaps
        from matplotlib.textpath import TextPath
        from matplotlib.patches import PathPatch
        from matplotlib.transforms import Affine2D
        for ch,ga,a in zip(s,g,advs):
            if ch!=' ':
                k=min(a/ga,1.6) if ga>0 else 1.0
                tpth=TextPath((0,0),ch,size=fs,prop=THIN)
                tr=Affine2D().scale(k*0.98,1).rotate_deg(rot).translate(px,py)
                ax.add_patch(PathPatch(tr.transform_path(tpth),color=c,lw=0,zorder=z))
            px+=ux*a; py+=uy*a
        ax.text(X,Y,s,fontsize=fs*0.5,alpha=0,rotation=rot,ha=['left','center','right'][ha],va=['top','center','baseline'][va],rotation_mode='anchor')
        return
    for ch,a in zip(s,advs):
        if ch!=' ': ax.text(px,py,ch,fontproperties=THIN,fontsize=fs,rotation=rot,ha='left',va='baseline',color=c,rotation_mode='anchor',zorder=z)
        px+=ux*a; py+=uy*a
def _draw_block(x,outer,depth=0):
    B=b.get(g1(x,2))
    if not B or depth>4: return
    ix,iy=f(x,10),f(x,20); sx,sy=f(x,41,1),f(x,42,1); rot=f(x,50); bbx,bby=B['base']
    cc,ss=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    def trf_(px,py):
        px=(px-bbx)*sx; py=(py-bby)*sy
        return outer(ix+px*cc-py*ss, iy+px*ss+py*cc)
    for be in B['ents']:
        if be['type']=='INSERT':
            _draw_block(be,trf_,depth+1); continue
        if depth==0: continue
        if be['type'] in('MTEXT','TEXT'):
            txt=clean(''.join(gl(be,3))+(g1(be,1) or ''))
            tx,ty=trf_(f(be,10),f(be,20)); ap=int((g1(be,71) or '1').strip() or 1) if be['type']=='MTEXT' else 7
            p0=trf_(0,0); p1=trf_(1,0); p2=trf_(0,1)
            a=f(be,50) if (be['type']=='MTEXT' and g1(be,50) is not None) else (math.radians(f(be,50)) if be['type']=='TEXT' else 0.0)
            vx,vy=(p1[0]-p0[0])*math.cos(a)+(p2[0]-p0[0])*math.sin(a),(p1[1]-p0[1])*math.cos(a)+(p2[1]-p0[1])*math.sin(a)
            hs_=math.hypot(p2[0]-p0[0],p2[1]-p0[1])
            bc=(g1(be,62) or '0').strip(); tc=col(e_top[0]) if bc in('0','256') else aci(bc)
            draw_text(txt,tx,ty,f(be,40,0.1)*hs_,math.degrees(math.atan2(vy,vx)),ap,tc,T=track_of(g1(be,1)))
e_top=[None]
for i in geo:
    x=e[i]
    if x['type']!='INSERT': continue
    B=b.get(g1(x,2))
    if not B: continue
    e_top[0]=x
    _draw_block(x,lambda px,py:(px,py))
    ix,iy=f(x,10),f(x,20); sx,sy=f(x,41,1),f(x,42,1); rot=f(x,50); bbx,bby=B['base']; CUR[0]=inb(ix,iy)
    cc,ss=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    def trf_(px,py):
        px=(px-bbx)*sx; py=(py-bby)*sy
        return ix+px*cc-py*ss, iy+px*ss+py*cc
    for be in B['ents']:
        if be['type'] in('MTEXT','TEXT'):
            txt=clean(''.join(gl(be,3))+(g1(be,1) or ''))
            tx,ty=trf_(f(be,10),f(be,20)); ap=int((g1(be,71) or '1').strip() or 1) if be['type']=='MTEXT' else 7
            bc=(g1(be,62) or '0').strip(); tc=col(x) if bc in('0','256') else aci(bc)
            if be['type']=='MTEXT':
                a=f(be,50) if g1(be,50) is not None else (math.atan2(f(be,21),f(be,11,1)) if g1(be,11) is not None else 0.0)
            else: a=math.radians(f(be,50))
            dx,dy=math.cos(a)*sx,math.sin(a)*sy
            r2=math.degrees(math.atan2(dx*ss+dy*cc,dx*cc-dy*ss))
            draw_text(txt,tx,ty,f(be,40,0.1)*abs(sy),r2,ap,tc,T=track_of(g1(be,1)))
        elif be['type']=='SOLID':
            q=[trf_(f(be,10),f(be,20)),trf_(f(be,11),f(be,21)),trf_(f(be,13,f(be,12)),f(be,23,f(be,22))),trf_(f(be,12),f(be,22))]
            bc=(g1(be,62) or '0').strip(); ax.add_patch(plt.Polygon([tp(*p) for p in q],closed=True,color=col(x) if bc in('0','256') else aci(bc),zorder=3,lw=0))
        elif be['type']=='3DFACE':
            q=[trf_(f(be,10),f(be,20)),trf_(f(be,11),f(be,21)),trf_(f(be,12),f(be,22)),trf_(f(be,13,f(be,12)),f(be,23,f(be,22)))]
            bc=(g1(be,62) or '0').strip(); ax.add_patch(plt.Polygon([tp(*p) for p in q],closed=True,fill=False,edgecolor=col(x) if bc in('0','256') else aci(bc),zorder=3,lw=0.35))
        elif be['type']=='HATCH':
            g=be['g']
            for k in range(len(g)-1):
                if g[k][0]==72 and g[k][1].strip()=='2' and g[k+1][0]==10:
                    d={cc_:float(v) for cc_,v in g[k+1:k+6] if cc_ in(10,20,40)}
                    X,Y=tp(*trf_(d[10],d[20])); bc=(g1(be,62) or '0').strip()
                    ax.add_patch(plt.Circle((X,Y),d[40]*abs(sx)*sc,color=col(x) if bc in('0','256') else aci(bc),zorder=3))
for i in texts:
    x=e[i]
    if x['type'] not in('MTEXT','TEXT'): continue
    CUR[0]=inb(f(x,10),f(x,20))
    txt=clean(''.join(gl(x,3))+(g1(x,1) or ''))
    if not txt: continue
    ap=int((g1(x,71) or '1').strip() or 1) if x['type']=='MTEXT' else 7
    rot=0.0
    if x['type']=='MTEXT' and g1(x,11) is not None: rot=math.degrees(math.atan2(f(x,21),f(x,11,1)))
    if g1(x,50) is not None: rot=math.degrees(f(x,50)) if x['type']=='MTEXT' else f(x,50)
    draw_text(txt,f(x,10),f(x,20),f(x,40,0.1),rot,ap,col(x),T=track_of(''.join(gl(x,3))+(g1(x,1) or '')))
CUR[0]=False
for k,(bx_,by_,jx,jy,ux,uy,c) in enumerate(CUTS):
    for (px_,py_,sgn) in ((bx_,by_,1),(jx+ux*0.16,jy+uy*0.16,1)):
        al,aw=0.16,0.07; dx_,dy_=ux*sgn,uy*sgn
        tipx,tipy=px_,py_
        basex,basey=tipx-dx_*al,tipy-dy_*al
        ax.add_patch(plt.Polygon([tp(tipx,tipy),tp(basex-dy_*aw,basey+dx_*aw),tp(basex+dy_*aw,basey-dx_*aw)],closed=True,color=c,zorder=6,lw=0))
    for (px_,py_) in ((bx_+0.2,by_-0.07),(jx-0.25,jy-0.07)): draw_text(str(k+1),px_,py_,0.16,0,5,'#f00000',T=1.43)
    print('cut',k+1,round(bx_,2),round(by_,2),'->',round(jx,2),round(jy,2))
def _segs_cross(bx0,by0,bx1,by1):
    n=0
    for segs in groups.values():
        for (p,q) in segs:
            if max(p[0],q[0])<bx0 or min(p[0],q[0])>bx1 or max(p[1],q[1])<by0 or min(p[1],q[1])>by1: continue
            # segment vs box (clip test)
            t0,t1=0.0,1.0; dx,dy=q[0]-p[0],q[1]-p[1]; ok=True
            for pp,qq in ((-dx,p[0]-bx0),(dx,bx1-p[0]),(-dy,p[1]-by0),(dy,by1-p[1])):
                if pp==0:
                    if qq<0: ok=False; break
                else:
                    r=qq/pp
                    if pp<0: t0=max(t0,r)
                    else: t1=min(t1,r)
            if ok and t0<=t1: n+=1
    for pts,c in fills:
        xs_=[p[0] for p in pts]; ys_=[p[1] for p in pts]
        if not(max(xs_)<bx0 or min(xs_)>bx1 or max(ys_)<by0 or min(ys_)>by1): n+=1
    for (a0,b0,a1,b1) in TB:
        if not(a1<bx0 or a0>bx1 or b1<by0 or b0>by1): n+=1
    return n
def place_name(X0,Y0,up):
    # Ibrahim 29-11: the big feeder name never sits on the network: pick the free spot on the feeder's side of the pink line
    fs=TH*sc*1.3; w=0.52*fs*len(feeder); h=0.74*fs; m=0.22*fs
    bxp=tp(bx,by)[0]; step=0.6*sc
    cxp=tp(cxs,ly)[0]
    # Ibrahim 29-11 (2): as close to the breaker as the free space allows
    xs_c=[bxp-0.25*sc-w-j*0.3*sc for j in range(12)]+[bxp+0.25*sc+j*0.3*sc for j in range(8)]
    bY=tp(bx,by)[1]
    best=None
    for k,dy in enumerate((0,0.5,1,1.5,2,3)):
        for j,xc in enumerate(xs_c):
            yb=(Y0+dy*step) if up else (Y0-dy*step-h)
            if xc<10 or xc+w>PW-10 or yb<10 or yb+h>PH-10: continue
            sc_=_segs_cross(xc-m,yb-m,xc+w+m,yb+h+m)
            d=abs((xc+w/2)-bxp)+abs((yb+h/2)-bY)
            key=(sc_>0,d)
            if best is None or key<best[0]: best=(key,xc,yb)
    if best is None: return X0,Y0
    return best[1],(best[2] if up else best[2]+h)
lx0,lx1=bx-7.2,bx+0.9; ly=TLY
X0,Y=tp(lx0,ly); X1,_=tp(lx1,ly)
ax.plot([X0,X1],[Y,Y],color='#fe0060',lw=1.6,zorder=5)
cxs=(lx0+lx1)/2-0.6
if FUP:
    draw_text(st_no,cxs,ly-0.8,0.55,0,8,'#0000ff',T=1.43)
    draw_text(st_name,cxs,ly-0.8-0.55-0.22,0.55,0,8,'#0000ff',T=1.43)
    uX0,uY=tp(cxs-2.6,ly-1.7); uX1,_=tp(cxs+2.6,ly-1.7); ax.plot([uX0,uX1],[uY,uY],color='#0000ff',lw=1.2,zorder=5)
    X,Y=tp(lx0+0.2,ly+0.15)
    X,Y=place_name(X,Y,True)
    ax.text(X,Y,feeder,fontproperties=CAIRO,fontsize=TH*sc*1.3,ha='left',va='bottom',color='black',zorder=5)
else:
    draw_text(st_no,cxs,ly+0.25+0.55+0.22,0.55,0,8,'#0000ff',T=1.43)
    draw_text(st_name,cxs,ly+0.25,0.55,0,8,'#0000ff',T=1.43)
    uX0,uY=tp(cxs-2.6,ly+0.12); uX1,_=tp(cxs+2.6,ly+0.12); ax.plot([uX0,uX1],[uY,uY],color='#0000ff',lw=1.2,zorder=5)
    X,Y=tp(lx0+0.2,ly-0.15)
    if st_box is not None: X,Y=tp(max(f(e[st_box],10),bx)+0.6,ly-0.35)
    X,Y=place_name(X,Y,False)
    ax.text(X,Y,feeder,fontproperties=CAIRO,fontsize=TH*sc*1.3,ha='left',va='top',color='black',zorder=5)
pickle.dump((sc,ox,oy),open(outbase+'_tf.pkl','wb'))
fig.savefig(outbase+'.pdf'); fig.savefig(outbase+'_preview.png',dpi=40); plt.close(fig)
print('scale',round(sc,1),'extent',round(x0,2),round(y0,2),round(x1,2),round(y1,2))
