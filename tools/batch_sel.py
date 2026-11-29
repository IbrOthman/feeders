# batch_sel.py <region dir> <mode 33|138> : trace + select every feeder once, save sel_all.pkl (used by batch_pdf.py)
import pickle,sys,collections,io,contextlib,os,time
sys.path.insert(0,'/home/claude/eng')
from engine import Region
d,mode=sys.argv[1],sys.argv[2]
R=Region(d,mode); out={}; t0=time.time()
if mode=='138':
    F=pickle.load(open(d+'/feeders138.pkl','rb')); bad=pickle.load(open(d+'/bad138.pkl','rb'))
    by=collections.defaultdict(list)
    for r in F: by[tuple(r['block'])].append(r)
    for blk,rs in by.items():
        with contextlib.redirect_stdout(io.StringIO()): ns=R.graph(list(blk))
        for r in rs:
            k=(r['feeder'],r['station'])
            if k in out: continue
            if k in bad: out[k]=dict(bad=sorted(bad[k])); continue
            with contextlib.redirect_stdout(io.StringIO()):
                t=R.trace(ns,r['sx'],r['sy']); S=R.select(t,r['box'])
            out[k]=dict(R=t,S=S,breaker=r['box'],st_no=r['station'],st_name='')
else:
    F=pickle.load(open(d+'/feeders33.pkl','rb')); bad=pickle.load(open(d+'/bad33.pkl','rb'))
    with contextlib.redirect_stdout(io.StringIO()): ns=R.graph([int(v) for v in os.environ.get('UBLOCK','').split(',') if v.strip()])
    for r in F:
        k=(r['feeder'],r['st_no'])
        if k in bad: out[k]=dict(bad=sorted(bad[k])); continue
        best=None
        for c in (r.get('cands') or [(r['sx'],r['sy'])]):
            with contextlib.redirect_stdout(io.StringIO()): t=R.trace(ns,*c)
            if best is None or len(t['subs'])>len(best['subs']): best=t
        with contextlib.redirect_stdout(io.StringIO()): S=R.select(best,r['breaker'])
        out[k]=dict(R=best,S=S,breaker=r['breaker'],st_no=r['st_no'],st_name=r.get('st_name',''))
pickle.dump(out,open(d+'/sel_all.pkl','wb'))
print(d,'feeders',len(out),'bad',sum(1 for v in out.values() if 'bad' in v),round(time.time()-t0),'s')
