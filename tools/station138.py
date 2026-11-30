# station138.py <region dir> <list pkl> : which station each 13.8 feeder really belongs to, by its busbar
# (Ibrahim 29-11: a station number written far away, or two stations side by side, must not mix feeders)
# bus pieces that touch, or are joined by a bus coupler box, are one station; the station number is the
# blue station label closest to that busbar group.
import pickle,math,re,collections,sys
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
def run(d,F):
    e,b,t=pickle.load(open(d+'/parsed.pkl','rb')); T=pickle.load(open(d+'/texts.pkl','rb')); P=pickle.load(open(d+'/prims.pkl','rb'))
    col=lambda i:(g1(e[i],62) or '').strip()
    seg=collections.defaultdict(list)
    for p in P:
        if p[1]=='seg': seg[p[0]].append(p[2:6])
    def pd(px,py,q):
        x1,y1,x2,y2=q; dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
        u=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L)); return math.hypot(px-x1-u*dx,py-y1-u*dy)
    def sd(a,q):
        return min(pd(a[0],a[1],q),pd(a[2],a[3],q),pd(q[0],q[1],a),pd(q[2],q[3],a))
    thick=('80','100','70','60','50','53','140','158','200')
    BUS=[i for i,x in enumerate(e) if x['type'] in('LINE','LWPOLYLINE') and col(i)=='1' and (g1(x,370) or '').strip() in thick and seg[i]]
    RED=[i for i,x in enumerate(e) if col(i)=='1' and x['type'] in('INSERT','LWPOLYLINE') and seg[i] and i not in BUS]
    par={i:i for i in BUS}
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    def u(a,c): par[f(a)]=f(c)
    grid=collections.defaultdict(list)
    for i in BUS:
        for q in seg[i]:
            for gx in range(int(min(q[0],q[2])//1)-1,int(max(q[0],q[2])//1)+2):
                for gy in range(int(min(q[1],q[3])//1)-1,int(max(q[1],q[3])//1)+2): grid[(gx,gy)].append((i,q))
    for i in BUS:
        for q in seg[i]:
            for gx in range(int(min(q[0],q[2])//1),int(max(q[0],q[2])//1)+1):
                for gy in range(int(min(q[1],q[3])//1),int(max(q[1],q[3])//1)+1):
                    for j,r in grid[(gx,gy)]:
                        if j!=i and f(i)!=f(j) and sd(q,r)<0.03: u(i,j)
    # bus coupler: a red box that touches two different bus groups on the same line
    for i in RED:
        xs=[v for q in seg[i] for v in (q[0],q[2])]; ys=[v for q in seg[i] for v in (q[1],q[3])]
        x0,y0,x1,y1=min(xs),min(ys),max(xs),max(ys)
        if x1-x0>1.2 or y1-y0>0.6: continue
        hit=set()
        for j,r in grid[(int((x0+x1)/2//1),int((y0+y1)/2//1))]:
            for (px,py) in ((r[0],r[1]),(r[2],r[3])):
                if x0-0.03<=px<=x1+0.03 and y0-0.03<=py<=y1+0.03: hit.add(f(j))
        hit=list(hit)
        for k in hit[1:]: u(hit[0],k)
    groups=collections.defaultdict(list)
    for i in BUS: groups[f(i)]+= seg[i]
    st=[tt for tt in T if col(tt['i'])=='5' and tt['h']>=0.5 and re.match(r'\d{4}\b',re.sub(r'%%[uU]|\\L','',tt['s']).strip())]
    def gdist(tt,g): return min(pd(tt['x'],tt['y'],q) for q in groups[g])
    gname={}
    for g in groups:
        c=min(((gdist(tt,g),tt) for tt in st),key=lambda z:z[0])
        # the station number belongs to the closest busbar: if another busbar is closer to that label, it is not ours
        mine=min(groups,key=lambda h:gdist(c[1],h))==g
        gname[g]=(re.match(r'\d{4}',re.sub(r'%%[uU]|\\L','',c[1]['s']).strip()).group(0) if mine else None,round(c[0],1))
    out=[]
    for r in F:
        bx=r['box']; xs=[v for q in seg[bx] for v in (q[0],q[2])]; ys=[v for q in seg[bx] for v in (q[1],q[3])]
        cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
        best=min(((pd(cx,cy,q),g) for g in groups for q in groups[g] if abs(q[1]-cy)<3 or abs(q[3]-cy)<3),default=(9,None),key=lambda z:z[0])
        out.append((r,best[1],gname.get(best[1])))
    return out,gname
if __name__=='__main__':
    d,lp=sys.argv[1],sys.argv[2]
    F=pickle.load(open(lp,'rb')); out,gname=run(d,F)
    n=0
    for r,g,nm in out:
        if nm is None or nm[0] is None or nm[0]!=r['station']:
            n+=1; print(r['feeder'],r['station'],'->',nm, 'box',r['box'],round(r['sx'],1),round(r['sy'],1))
    print('differences',n,'of',len(F))
