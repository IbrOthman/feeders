"""Enumerate 33 kV feeders. MODE=b (Buraidah, enum33) or MODE=m (Mithnab/Qaba, enum33m: label-HVCB pairing, DXMAX)."""
import os,pickle,math,re,collections,sys
DXMAX=float(os.environ.get("DXMAX","0.6")); MODE=os.environ.get('MODE','b')
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
FEED=re.compile(r'^[A-Z]{1,4}\d[\w/\-\.]*$')
def run(d):
    e,b,t=pickle.load(open(d+'/parsed.pkl','rb')); T=pickle.load(open(d+'/texts.pkl','rb')); G2=pickle.load(open(d+'/g2.pkl','rb'))
    sub=G2['sub']
    def station(i): return (g1(e[i],62) or '').strip()=='230' or (g1(e[i],2) or '').startswith('HVCB')
    H=[(i,float(g1(x,10)),float(g1(x,20))) for i,x in enumerate(e) if x['type']=='INSERT' and (g1(x,2) or '').startswith('HVCB')]
    sbe=collections.defaultdict(list)
    for si,s in enumerate(sub): sbe[s[0]].append(si)
    sgrid=collections.defaultdict(list)
    for si,s in enumerate(sub):
        if station(s[0]) or s[7]: continue
        for (px,py) in ((s[3],s[4]),(s[5],s[6])): sgrid[(int(px//1),int(py//1))].append((px,py,s[0]))
    labels=[tt for tt in T if FEED.match(tt['s'].replace(' ','')) and tt['h']<0.3]
    stl=[]
    for tt in T:
        raw=re.sub(r'\\[A-Za-z]','',tt['s']).strip()
        if tt['col']=='5' and tt['h']>=0.25:
            m=re.search(r'\b(\d{4})\b',raw)
            stl.append((tt,raw,m.group(1) if m else None))
    pairs_sel=[]
    if MODE=='b':
        for tt in labels:
            br=min(H,key=lambda h:math.hypot(h[1]-tt['x'],h[2]-tt['y']))
            if math.hypot(br[1]-tt['x'],br[2]-tt['y'])>1.2: continue
            pairs_sel.append((tt,br))
    else:
        _stn=[s for s in stl if s[2]]
        Hs=[h for h in H if any(math.hypot(h[1]-s[0]['x'],h[2]-s[0]['y'])<15 for s in _stn)]
        pairs=[]
        for tt in labels:
            if not re.fullmatch(r'[A-Z]{1,3}\d{1,2}',tt['s'].replace(' ','')): continue
            for h in Hs:
                dx=abs(h[1]-tt['x']); dy=h[2]-tt['y']
                if dx<DXMAX and 0.2<abs(dy)<2.3: pairs.append((math.hypot(dx,dy),tt,h))
        pairs.sort(key=lambda p:p[0]); _ul=set(); _ub=set()
        for dd,tt,h in pairs:
            if id(tt) in _ul or h[0] in _ub: continue
            _ul.add(id(tt)); _ub.add(h[0]); pairs_sel.append((tt,h))
    out=[]
    for tt,br in pairs_sel:
        bx=[c for si in sbe[br[0]] for c in(sub[si][3],sub[si][5])]; by=[c for si in sbe[br[0]] for c in(sub[si][4],sub[si][6])]
        if not bx: continue
        x0,x1,y0,y1=min(bx)-0.05,max(bx)+0.05,min(by)-0.05,max(by)+0.05
        cands=set()
        for gx in range(int(x0//1),int(x1//1)+1):
            for gy in range(int(y0//1),int(y1//1)+1):
                for (px,py,i) in sgrid.get((gx,gy),()):
                    if x0<=px<=x1 and y0<=py<=y1: cands.add((round(px,4),round(py,4)))
        if not cands: continue
        sx,sy=sorted(cands,key=lambda c:c[1])[0]
        nums=[(math.hypot(s[0]['x']-br[1],s[0]['y']-br[2]),s) for s in stl if s[2]]
        st_no=st_name=''
        if nums:
            dmin,(S,raw,num)=min(nums,key=lambda z:z[0])
            if dmin<15:
                st_no=num; rest=re.sub(r'S/S|\d{4}','',raw).strip()
                if rest: st_name=rest
                else:
                    nm=[s for s in stl if not s[2] and not re.search(r'\d',s[1]) and math.hypot(s[0]['x']-S['x'],s[0]['y']-S['y'])<1.5]
                    if nm: st_name=min(nm,key=lambda s:math.hypot(s[0]['x']-S['x'],s[0]['y']-S['y']))[1]
        out.append(dict(feeder=tt['s'].replace(' ',''),breaker=br[0],sx=sx,sy=sy,cands=sorted(cands),st_no=st_no,st_name=st_name,dist=math.hypot(br[1]-tt['x'],br[2]-tt['y'])))
    best={}
    for r in out:
        k=r['breaker']
        if k not in best or r['dist']<best[k]['dist']: best[k]=r
    byname={}
    for r in best.values():
        k=(r['feeder'],r['st_no'])
        if k not in byname or r['dist']<byname[k]['dist']: byname[k]=r
    return sorted(byname.values(),key=lambda r:r['feeder'])
if __name__=='__main__':
    F=run(sys.argv[1]); print(len(F))
    pickle.dump(F,open(sys.argv[2],'wb'))
