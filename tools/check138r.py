import pickle,sys,collections,json,time
sys.path.insert(0,'/home/claude/eng')
from engine import Region
import os
D=sys.argv[1]
R=Region(D, '138')
F=pickle.load(open(D+'/feeders138.pkl','rb'))
e=R.e
allblock=set(); boxes={}
for r in F:
    allblock.update(r['block']); boxes[r['box']]=(r['feeder'],r['station'])
by=collections.defaultdict(list)
for r in F: by[tuple(r['block'])].append(r)
res={}; t0=time.time()
for blk,rs in by.items():
    ns=R.graph(list(blk)); own=set(blk)
    for r in rs:
        k=(r['feeder'],r['station'])
        try:
            tr=R.trace(ns,r['sx'],r['sy'])
            ents=set(tr['ents'])-set(tr.get('pocket_ents',()))
            sub=R.G2['sub']; deg=collections.Counter()
            for si in tr['subs']:
                if e[sub[si][0]]['type'] in('LINE','LWPOLYLINE','ARC'): deg[sub[si][1]]+=1; deg[sub[si][2]]+=1
            dt=set().union(*R.G2['disc_touch'].values()) if not hasattr(R,'_dt') else R._dt; R._dt=dt
            nadj=ns['nadj']; ne=ns['node_ents']
            dang=[]
            for n,d in deg.items():
                if d!=1 or n in dt or ne.get(n): continue
                if any(si is None or e[sub[si][0]]['type'] not in('LINE','LWPOLYLINE','ARC') for _,si in nadj.get(n,())): continue
                dang.append(R.G2['ncoord'][n])
            try: _geo=set(R.select(tr,r['box'])['geo'])
            except Exception: _geo=set()
            res[k]=dict(geo=_geo,dang=dang,ents=ents,nsub=len(tr['subs']),discs=set(tr['discs']),
                        bus=len(ents&(allblock-own)), obox=[boxes[b] for b in ents&set(boxes) if b!=r['box']])
        except Exception as ex: res[k]=dict(err=repr(ex)[:150])
print('traced',round(time.time()-t0))
pickle.dump(res,open(D+'/chk138.pkl','wb'))
