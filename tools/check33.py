import pickle,sys,collections,time,io,contextlib,os
sys.path.insert(0,'/home/claude/eng')
from engine import Region
d=sys.argv[1]
R=Region(d,'33'); e=R.e
F=pickle.load(open(d+'/feeders33.pkl','rb'))
brk={r['breaker']:(r['feeder'],r['st_no']) for r in F}
ns=R.graph([int(v) for v in os.environ.get('UBLOCK','').split(',') if v.strip()]); res={}; t0=time.time()
for r in F:
    k=(r['feeder'],r['st_no'])
    try:
        best=None
        for (cx,cy) in (r.get('cands') or [(r['sx'],r['sy'])]):
            with contextlib.redirect_stdout(io.StringIO()): t_=R.trace(ns,cx,cy)
            if best is None or len(t_['subs'])>len(best['subs']): best=t_
        tr=best; ents=set(tr['ents'])
        try:
            with contextlib.redirect_stdout(io.StringIO()): geo=set(R.select(tr,r['breaker'])['geo'])
        except Exception as ex: geo=set(); print('select err',k,repr(ex)[:120])
        res[k]=dict(ents=ents,geo=geo,nsub=len(tr['subs']),discs=set(tr['discs']),
                    obrk=[brk[b] for b in ents if b in brk and b!=r['breaker']])
    except Exception as ex: res[k]=dict(err=repr(ex)[:200])
print('traced',round(time.time()-t0))
pickle.dump(res,open(d+'/chk33.pkl','wb'))
