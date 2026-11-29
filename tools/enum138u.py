"""Enumerate all 13.8 kV feeders of a region: (feeder label, station no.) -> box, start, BLOCK set."""
import pickle,math,re,collections
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
norm=lambda s: re.sub(r'[\s\-_]','',s).upper()
def run(d):
    e,b,t=pickle.load(open(d+'/parsed.pkl','rb')); T=pickle.load(open(d+'/texts.pkl','rb')); P=pickle.load(open(d+'/prims.pkl','rb'))
    col=lambda i:(g1(e[i],62) or '').strip()
    seg={}
    for p in P:
        if p[1]=='seg': seg.setdefault(p[0],[]).append(p[2:6])
    def bbox(i):
        s=seg.get(i,[])
        if not s: return None
        xs=[v for q in s for v in (q[0],q[2])]; ys=[v for q in s for v in (q[1],q[3])]
        return min(xs),min(ys),max(xs),max(ys)
    def pd(px,py,q):
        x1,y1,x2,y2=q; dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
        u=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L)); return math.hypot(px-x1-u*dx,py-y1-u*dy)
    def bd(i,px,py):
        x0,y0,x1,y1=bbox(i); return math.hypot(max(x0-px,0,px-x1),max(y0-py,0,py-y1))
    stations=[tt for tt in T if col(tt['i'])=='5' and tt['h']>=0.5 and re.match(r'\d{4}\b',re.sub(r'%%[uU]|\\L','',tt['s']).strip())]
    labels=[tt for tt in T if re.fullmatch(r'S\d{2,5}',norm(tt['s']))]
    thick=('80','100','70','60','50','53','140','158','200')
    BUSALL=[i for i,x in enumerate(e) if x['type'] in('LINE','LWPOLYLINE') and col(i)=='1' and (g1(x,370) or '').strip() in thick and bbox(i)]
    REDALL=[i for i,x in enumerate(e) if col(i)=='1' and x['type'] in('INSERT','LINE','LWPOLYLINE') and bbox(i) and (bbox(i)[2]-bbox(i)[0])<0.8 and (bbox(i)[3]-bbox(i)[1])<0.8]
    LINES=[i for i,x in enumerate(e) if x['type'] in('LINE','LWPOLYLINE') and col(i)!='1']
    lgrid=collections.defaultdict(list)
    for i in LINES:
        for q in seg.get(i,[]):
            for (px,py) in ((q[0],q[1]),(q[2],q[3])): lgrid[(int(px//1),int(py//1))].append((i,q))
    out=[]
    for S in stations:
        bus=[i for i in BUSALL if math.hypot((bbox(i)[0]+bbox(i)[2])/2-S['x'],(bbox(i)[1]+bbox(i)[3])/2-S['y'])<30]
        busseg=[q for i in bus for q in seg[i]]
        if not busseg: continue
        def near_bus(i,tol=0.6): return any(min(pd(a,c,q) for q in busseg)<tol for (a,c,_,_) in seg.get(i,[])[:8])
        red=[i for i in REDALL if i not in bus and math.hypot(bbox(i)[0]-S['x'],bbox(i)[1]-S['y'])<35 and near_bus(i)]
        boxes=[i for i in red if e[i]['type']=='INSERT' or (e[i]['type']=='LWPOLYLINE' and len(seg[i])>=4)]
        blk=sorted(set(bus)|set(red))
        for L in labels:
            if math.hypot(L['x']-S['x'],L['y']-S['y'])>=25 or not boxes: continue
            if min(stations,key=lambda Z:math.hypot(L['x']-Z['x'],L['y']-Z['y'])) is not S: continue
            for box in [i for i in boxes if bd(i,L['x'],L['y'])<=1.2]:
                x0,y0,x1,y1=bbox(box); cand=[]
                for gx in range(int((x0-0.1)//1),int((x1+0.1)//1)+1):
                    for gy in range(int((y0-0.1)//1),int((y1+0.1)//1)+1):
                        for i,q in lgrid.get((gx,gy),()):
                            if i in bus: continue
                            for (px,py),(ox,oy) in (((q[0],q[1]),(q[2],q[3])),((q[2],q[3]),(q[0],q[1]))):
                                if x0-0.04<=px<=x1+0.04 and y0-0.04<=py<=y1+0.04 and not(x0-0.04<=ox<=x1+0.04 and y0-0.04<=oy<=y1+0.04):
                                    cand.append((min(pd(px,py,b_) for b_ in busseg),px,py,i))
                if not cand: continue
                _,sx,sy,li=max(cand)
                dist=math.hypot(L['x']-S['x'],L['y']-S['y'])
                out.append(dict(feeder=norm(L['s']),station=re.match(r'\d{4}',re.sub(r'%%[uU]|\\L','',S['s']).strip()).group(0),box=box,sx=sx,sy=sy,block=blk,label=L['i'],dist=dist,bd=bd(box,L['x'],L['y'])))
    out.sort(key=lambda r:r['bd']); ul=set(); ub=set(); res=[]
    for r in out:
        if r['label'] in ul or r['box'] in ub: continue
        ul.add(r['label']); ub.add(r['box']); res.append(r)
    return sorted(res,key=lambda r:(r['station'],r['feeder']))
if __name__=='__main__':
    import sys,time
    t0=time.time(); F=run(sys.argv[1]); print(len(F),'feeders',round(time.time()-t0,1),'s')
    import collections as C; print(C.Counter(r['station'] for r in F).most_common(40))
    pickle.dump(F,open(sys.argv[2],'wb'))
