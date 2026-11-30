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
    # Ibrahim 30-11: notes written beside a feeder's own breaker (e.g. "D.C WITH S475" under S375) are that feeder's data
    import re as _re
    TT=pickle.load(open(d+'/texts.pkl','rb'))
    for t_ in TT:
        if not _re.search(r'D\.?C\s+WITH',t_['s'],_re.I): continue
        best=None
        for r in F:
            k=(r['feeder'],r['station'])
            if 'S' not in out.get(k,{}): continue
            dd=((r['sx']-t_['x'])**2+(r['sy']-t_['y'])**2)**0.5
            if dd<0.8 and (best is None or dd<best[0]): best=(dd,k)
        if best: out[best[1]]['S']['texts'].add(t_['i'])
    # Ibrahim 30-11 (S775 7855): a yellow dot inside a customer unit frame (e.g. V2-C-Q-H-0024) is taken with the whole frame,
    # everything drawn inside it and its title (same rule as 33 kV)
    _P=pickle.load(open(d+'/prims.pkl','rb')); _E=R.e
    _segs=collections.defaultdict(list)
    for p_ in _P:
        if p_[1]=='seg': _segs[p_[0]].append(p_[2:6])
    _g1=lambda x,c:next((v for k,v in x['g'] if k==c),None)
    _FRM=[]
    for i_,x_ in enumerate(_E):
        if x_['type']=='LWPOLYLINE' and int((_g1(x_,70) or '0').strip() or 0)&1:
            xs_=[float(v) for k,v in x_['g'] if k==10]; ys_=[float(v) for k,v in x_['g'] if k==20]
            if xs_ and 0.3<max(xs_)-min(xs_)<4 and 0.3<max(ys_)-min(ys_)<4: _FRM.append((i_,min(xs_),min(ys_),max(xs_),max(ys_)))
    _ins=lambda px,py,f,m=0.0: f[1]-m<=px<=f[3]+m and f[2]-m<=py<=f[4]+m
    for k,v in out.items():
        if 'S' not in v: continue
        S_=v['S']
        for dsc in list(S_['discs']):
            q=_segs.get(dsc)
            if not q: continue
            cx=sum(a[0] for a in q)/len(q); cy=sum(a[1] for a in q)/len(q)
            for f in _FRM:
                if not _ins(cx,cy,f,-0.01) or f[3]-f[1]>3.5: continue
                S_['leaf'].add(f[0]); S_['geo'].add(f[0])
                for i_,ss in _segs.items():
                    if i_ in S_['geo'] or i_ in S_['leaf'] or i_==f[0]: continue
                    if all(_ins(a[0],a[1],f,0.02) and _ins(a[2],a[3],f,0.02) for a in ss):
                        S_['leaf'].add(i_); S_['geo'].add(i_)
                for t_ in TT:
                    if t_['s'] and (_ins(t_['x'],t_['y'],f) or (f[1]-0.2<=t_['x']<=f[3]+0.2 and f[4]<t_['y']<f[4]+0.6)): S_['texts'].add(t_['i'])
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
