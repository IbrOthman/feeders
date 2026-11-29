import pickle,sys
src,dst,k=sys.argv[1],sys.argv[2],float(sys.argv[3])
e,b,t=pickle.load(open(src,'rb'))
fm=lambda v:'%.6f'%(float(v)*k)
for x in e:
    T=x['type']; g=[]
    has41=has42=False
    for c,v in x['g']:
        try:
            if 10<=c<=18 or 20<=c<=28: v=fm(v)
            elif c==40 and T in('TEXT','MTEXT','CIRCLE','ARC','HATCH'): v=fm(v)
            elif c==41 and T=='MTEXT': v=fm(v)
            elif c in(41,42) and T=='INSERT': v=fm(v); has41|=c==41; has42|=c==42
        except ValueError: pass
        g.append((c,v))
    if T=='INSERT':
        if not has41: g.append((41,fm(1)))
        if not has42: g.append((42,fm(1)))
    x['g']=g
pickle.dump((e,b,t),open(dst,'wb'))
