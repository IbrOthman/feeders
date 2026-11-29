import pickle,collections,sys,os,json
D=sys.argv[1]
E=pickle.load(open(D+'/parsed.pkl','rb'))[0]
res=pickle.load(open(D+'/chk138.pkl','rb'))
bad=collections.defaultdict(set)
_af=D+'/allow138.json'
ALLOW=set(json.load(open(_af))) if os.path.exists(_af) else set()
for k,v in res.items():
    if 'err' in v: bad[k].add('err');continue
    if v['bus'] or v['obox'] or v['nsub']>60000: bad[k].add('leak-station')
    if v['nsub']<40:
        if not any(E[i]['type']=='INSERT' for i in v['ents']) and not v['discs']: bad[k].add('nonet')
        elif not v['discs'] and '%s/%s'%k not in ALLOW: bad[k].add('small')
ok={k:v for k,v in res.items() if 'err' not in v and not v['bus'] and not v['obox'] and v['nsub']<=60000}
own=collections.defaultdict(set)
for k,v in ok.items():
    for x in v['ents']: own[x].add(k)
pc=collections.Counter()
for x,ks in own.items():
    ks=sorted(ks)
    for i in range(len(ks)):
        for j in range(i+1,len(ks)): pc[(ks[i],ks[j])]+=1
for (a,b),c in pc.items():
    if c>=4: bad[a].add('shared');bad[b].add('shared')
nn=sum(1 for v in bad.values() if v=={'nonet'})
print('bad',len(bad)-nn,'nonet',nn,'clean',len(res)-len(bad))
print(collections.Counter(tuple(sorted(s)) for s in bad.values()))
for k,v in sorted(bad.items()):
    if v!={'nonet'}: print('  ',k,sorted(v),res[k].get('nsub'))
pickle.dump(dict(bad),open(D+'/bad138.pkl','wb'))
