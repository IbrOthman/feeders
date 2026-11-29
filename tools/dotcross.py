# dotcross.py <region dir>... : flags feeders whose trace reaches both sides of one of its yellow open points
import pickle,sys,math
for d in sys.argv[1:]:
    G2=pickle.load(open(d+'/g2.pkl','rb')); E=pickle.load(open(d+'/parsed.pkl','rb'))[0]; A=pickle.load(open(d+'/sel_all.pkl','rb')); sub=G2['sub']; nc=G2['ncoord']
    D=G2['discs']; DT=G2['disc_touch']; bad=[]
    for k,v in A.items():
        if 'bad' in v: continue
        R=v['R']; ext={s for s in R['subs']}
        nodes=set()
        for s in R['subs']: nodes.add(sub[s][1]); nodes.add(sub[s][2])
        for di in R['discs']:
            _,cx,cy,r=D[di]
            t=[n for n in DT.get(di,()) if n in nodes and n<len(nc)]
            ins={}
            for sidx in R['subs']:
                q=sub[sidx]
                if E[q[0]]['type']=='INSERT':
                    for n in (q[1],q[2]):
                        if n in t: ins.setdefault(n,set()).add(q[0])
            # sides: directions of touching nodes from the dot centre
            dirs=[]
            for n in t:
                dx,dy=nc[n][0]-cx,nc[n][1]-cy; L=math.hypot(dx,dy) or 1; dirs.append((dx/L,dy/L))
            pair=[(t[i],t[j]) for i in range(len(t)) for j in range(len(t)) if dirs[i][0]*dirs[j][0]+dirs[i][1]*dirs[j][1]<-0.5]
            if any(ins.get(a,set())&ins.get(b,set()) for a,b in pair): bad.append((k,di,round(cx,2),round(cy,2),sorted({(dict(E[i]['g']).get(2),dict(E[i]['g']).get(5)) for a,b in pair for i in ins.get(a,set())&ins.get(b,set())})))
    print(d.split('/')[-1],len(bad)); [print('  ',b) for b in bad]
