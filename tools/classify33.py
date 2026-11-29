import pickle,collections,sys
d=sys.argv[1]
res=pickle.load(open(d+'/chk33.pkl','rb')); E=pickle.load(open(d+'/parsed.pkl','rb'))[0]
bad=collections.defaultdict(set)
for k,v in res.items():
    if 'err' in v: bad[k].add('err'); continue
    if v['obrk'] or v['nsub']>60000: bad[k].add('leak')
    if v['nsub']<40:
        if not any(E[i]['type']=='INSERT' for i in v['ents']): bad[k].add('nonet')
        elif not v['discs'] and not any((dict(E[i]['g']).get(2) or '').upper().startswith(('RISER','ARROW')) for i in v['ents']): bad[k].add('small')
ok={k:v for k,v in res.items() if 'err' not in v and v['nsub']<=60000}
own=collections.defaultdict(set)
for k,v in ok.items():
    for x in v['ents']: own[x].add(k)
pc=collections.Counter()
LT33=('LINE','LWPOLYLINE','ARC')
for x,ks in own.items():
    if E[x]['type'] not in LT33: continue
    ks=sorted(ks)
    for i in range(len(ks)):
        for j in range(i+1,len(ks)): pc[(ks[i],ks[j])]+=1
for (a,b),c in pc.items():
    if c>=10 and a[0]!=b[0] and not (a[0].startswith(b[0]+'-') or b[0].startswith(a[0]+'-')):
        bad[a].add('shared'); bad[b].add('shared')
nn=sum(1 for v in bad.values() if v=={'nonet'})
print('total',len(res),'bad',len(bad)-nn,'nonet',nn,'clean',len(res)-len(bad))
for k,v in sorted(bad.items()): print('  ',k,sorted(v),res[k].get('nsub'),res[k].get('obrk','')[:4] if 'obrk' in res[k] else res[k].get('err'))
pickle.dump(dict(bad),open(d+'/bad33.pkl','wb'))
