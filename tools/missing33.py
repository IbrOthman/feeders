# missing33.py <region dir> : every 33 kV breaker (HVCB) that has a network going out of it but no feeder in the list
# (Ibrahim 29-11: run this every month after the lists are built; anything printed needs a look)
import pickle,sys,io,contextlib,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from engine import Region
d=sys.argv[1]
R=Region(d,'33'); e=R.e; sub=R.G2['sub']
F=pickle.load(open(d+'/feeders33.pkl','rb')); used={f['breaker'] for f in F}
KNOWN={int(v) for v in os.environ.get('KNOWN','').split(',') if v.strip()}
g=lambda x,c:next((v for k,v in x['g'] if k==c),None)
with contextlib.redirect_stdout(io.StringIO()): ns=R.graph([int(v) for v in os.environ.get('UBLOCK','').split(',') if v.strip()])
H=[i for i,x in enumerate(e) if x['type']=='INSERT' and (g(x,2) or '').startswith('HVCB') and i not in used and i not in KNOWN and i in R.ebox]
A=pickle.load(open(d+'/sel_all.pkl','rb'))
seen_subs=set()
for v in A.values():
    if 'R' in v: seen_subs|=set(v['R']['subs'])
n=0
for b in H:
    x0,y0,x1,y1=R.ebox[b]; best=0
    for s in sub:
        if e[s[0]]['type'] in('LINE','LWPOLYLINE') and not s[7] and not R.e[s[0]].get('_st'):
            for px,py in ((s[3],s[4]),(s[5],s[6])):
                if x0-0.05<=px<=x1+0.05 and y0-0.05<=py<=y1+0.05:
                    with contextlib.redirect_stdout(io.StringIO()): t=R.trace(ns,px,py)
                    new=len(set(t['subs'])-seen_subs)
                    if new>len(t['subs'])*0.5: best=max(best,new)
    if best>=40:
        n+=1; print('breaker',b,'at',round((x0+x1)/2,2),round((y0+y1)/2,2),'network pieces',best)
print(d,'breakers with a network and no feeder:',n)
