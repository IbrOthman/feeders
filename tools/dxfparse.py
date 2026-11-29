import sys, pickle
def groups(path):
    with open(path,encoding='latin-1') as f:
        while True:
            c=f.readline()
            if not c: break
            v=f.readline().rstrip('\r\n')
            yield int(c.strip()), v
def parse(path):
    ents=[]; blocks={}; sec=None; cur=None; curblock=None; tables=[]
    def flush(cur):
        t=cur['type']
        if t in('SECTION','ENDSEC','EOF'): return
        if sec=='ENTITIES': ents.append(cur)
        elif sec=='BLOCKS':
            if t=='BLOCK': pass
            elif t=='ENDBLK': pass
            elif curblock is not None: blocks[curblock]['ents'].append(cur)
        elif sec=='TABLES': tables.append(cur)
    for c,v in groups(path):
        if c==0:
            if cur is not None:
                flush(cur)
                if cur['type']=='ENDBLK': curblock=None
                if cur['type']=='ENDSEC': sec=None
            cur={'type':v,'g':[]}
            continue
        if cur is None: continue
        if cur['type']=='SECTION' and c==2: sec=v
        cur['g'].append((c,v))
        if cur['type']=='BLOCK' and c==2:
            curblock=v; blocks[v]={'ents':[],'base':(0,0)}
        if cur['type']=='BLOCK' and c==10: blocks[curblock]['base']=(float(v),blocks[curblock]['base'][1])
        if cur['type']=='BLOCK' and c==20: blocks[curblock]['base']=(blocks[curblock]['base'][0],float(v))
    return ents,blocks,tables
e,b,t=parse(sys.argv[1])
# OCSFIX: entities with extrusion (0,0,-1) are stored with X mirrored -> convert to world coordinates
def fix(x):
    g=x['g']; d=dict(g)
    if not d.get(230,'').strip().startswith('-1'): return 0
    ty=x['type']; ng=[]
    if ty=='ARC':
        a0=float(d.get(50,0)); a1=float(d.get(51,0))
        for k,v in g:
            if k==10: v=repr(-float(v))
            elif k==50: v=repr((180-a1)%360)
            elif k==51: v=repr((180-a0)%360)
            elif k==230: v='1.0'
            ng.append((k,v))
    elif ty=='INSERT':
        for k,v in g:
            if k==10: v=repr(-float(v))
            elif k==50: v=repr((-float(v))%360)
            elif k==230: v='1.0'
            ng.append((k,v))
        if any(k==41 for k,_ in ng): ng=[(k,repr(-float(v)) if k==41 else v) for k,v in ng]
        else:
            i=[n for n,(k,_) in enumerate(ng) if k==20][0]; ng.insert(i+2,(41,'-1.0'))
    elif ty in('SOLID','LINE','CIRCLE','TEXT','MTEXT','POINT','LWPOLYLINE'):
        for k,v in g:
            if k in(10,11,12,13): v=repr(-float(v))
            elif k==230: v='1.0'
            ng.append((k,v))
    else: return 0
    x['g']=ng; return 1
print('ocs fixed',sum(fix(x) for x in e)+sum(fix(z) for bl in b.values() for z in bl['ents']))
pickle.dump((e,b,t),open('parsed.pkl','wb'))
import collections
print(len(e),len(b)); print(collections.Counter(x['type'] for x in e))
