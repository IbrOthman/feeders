import pickle,math,re
e,b,t=pickle.load(open('parsed.pkl','rb'))
def gl(x,c): return [v for k,v in x['g'] if k==c]
def g1(x,c,d=None):
    for k,v in x['g']:
        if k==c: return v
    return d
def f(x,c,d=0.0):
    v=g1(x,c); return float(v) if v is not None else d
def ent_prims(x, tf=None):
    """return list of ('seg',x1,y1,x2,y2) / ('pt',x,y) in local coords"""
    T=x['type']; out=[]
    if T=='LINE': out.append(('seg',f(x,10),f(x,20),f(x,11),f(x,21)))
    elif T=='LWPOLYLINE':
        xs=[float(v) for v in gl(x,10)]; ys=[float(v) for v in gl(x,20)]
        pts=list(zip(xs,ys))
        closed=int(g1(x,70,'0'))&1
        for i in range(len(pts)-1): out.append(('seg',*pts[i],*pts[i+1]))
        if closed and len(pts)>2: out.append(('seg',*pts[-1],*pts[0]))
    elif T in('ARC','CIRCLE'):
        cx,cy,r=f(x,10),f(x,20),f(x,40)
        a0,a1=(f(x,50),f(x,51)) if T=='ARC' else (0,360)
        if a1<a0: a1+=360
        n=max(4,int((a1-a0)/30)); pts=[(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
        for i in range(n): out.append(('seg',*pts[i],*pts[i+1],(T=='ARC' and i==0, T=='ARC' and i==n-1)))
    elif T=='ELLIPSE':
        cx,cy=f(x,10),f(x,20); mx,my=f(x,11),f(x,21); ra=f(x,40,1)
        pts=[]
        for i in range(13):
            a=2*math.pi*i/12; pts.append((cx+mx*math.cos(a)-my*ra*math.sin(a)*0+(-my)*ra*math.sin(a), cy+my*math.cos(a)+mx*ra*math.sin(a)))
        for i in range(12): out.append(('seg',*pts[i],*pts[i+1]))
    elif T=='SOLID':
        xs=[float(v) for v in gl(x,10)+gl(x,11)+gl(x,12)+gl(x,13)]; ys=[float(v) for v in gl(x,20)+gl(x,21)+gl(x,22)+gl(x,23)]
        for i in range(len(xs)): out.append(('seg',xs[i],ys[i],xs[(i+1)%len(xs)],ys[(i+1)%len(xs)]))
    elif T=='HATCH':
        g=x['g']; n=len(g); k=0; poly=[]
        while k<n:
            c,v=g[k]
            if c==72 and k+1<n and g[k+1][0]==10 and v.strip() in('1','2','3','4'):
                et=v.strip(); d={}
                k+=1
                while k<n and g[k][0] in(10,20,11,21,40,50,51,73) and g[k][0] not in d: d[g[k][0]]=float(g[k][1]); k+=1
                if et=='1': out.append(('seg',d.get(10,0),d.get(20,0),d.get(11,0),d.get(21,0)))
                elif et=='2':
                    cx,cy,r=d.get(10,0),d.get(20,0),d.get(40,0)
                    for j in range(12):
                        a0=math.radians(30*j); a1=math.radians(30*(j+1))
                        out.append(('seg',cx+r*math.cos(a0),cy+r*math.sin(a0),cx+r*math.cos(a1),cy+r*math.sin(a1)))
                continue
            if c==72 and k+1<n and g[k+1][0]==73:  # polyline boundary
                k+=2; pts=[]
                if k<n and g[k][0]==93:
                    cnt=int(g[k][1]); k+=1
                    while k<n and len(pts)<cnt:
                        if g[k][0]==10: px=float(g[k][1])
                        if g[k][0]==20: pts.append((px,float(g[k][1])))
                        if g[k][0] not in(10,20,42): break
                        k+=1
                for j in range(len(pts)): out.append(('seg',*pts[j],*pts[(j+1)%len(pts)]))
                continue
            k+=1
    elif T in('MTEXT','TEXT'):
        h=f(x,40,0.1); raw=(g1(x,1) or ''); txt=re.sub(r'\\[A-Za-z][^;\\]*;','',raw).replace('{','').replace('}','')
        n=max(1,len(txt)); w=0.75*h*n
        ap=int((g1(x,71) or '1').strip() or 1) if T=='MTEXT' else 7
        cx,cy=f(x,10),f(x,20)
        col=(ap-1)%3; row=(ap-1)//3
        cx+= [w/2,0,-w/2][col]; cy+= [-h/2,0,h/2][row]
        rot=0.0
        dx,dy=f(x,11,1.0),f(x,21,0.0)
        if T=='MTEXT' and (dx,dy)!=(1.0,0.0) and g1(x,11) is not None:
            rot=math.atan2(dy,dx)
        if T=='MTEXT' and g1(x,50) is not None: rot=f(x,50)
        if T=='TEXT' and g1(x,50) is not None: rot=math.radians(f(x,50))
        hw,hh=w/2*1.05,h/2*1.05
        c,s_=math.cos(rot),math.sin(rot)
        ox,oy=cx-f(x,10),cy-f(x,20); cx=f(x,10)+ox*c-oy*s_; cy=f(x,20)+ox*s_+oy*c
        pts=[(cx+a*c-bq*s_,cy+a*s_+bq*c) for a,bq in((-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh))]
        for i in range(4): out.append(('seg',*pts[i],*pts[(i+1)%4],(True,True),'tb'))
    elif T=='LEADER':
        xs=[float(v) for v in gl(x,10)]; ys=[float(v) for v in gl(x,20)]
        for i in range(len(xs)-1): out.append(('seg',xs[i],ys[i],xs[i+1],ys[i+1]))
    return out
def insert_prims(x,depth=0):
    name=g1(x,2); B=b.get(name)
    if not B or depth>4: return []
    ix,iy=f(x,10),f(x,20); sx,sy=f(x,41,1),f(x,42,1); rot=math.radians(f(x,50)); bx,by=B['base']
    c,s=math.cos(rot),math.sin(rot)
    def tr(px,py):
        px=(px-bx)*sx; py=(py-by)*sy
        return ix+px*c-py*s, iy+px*s+py*c
    out=[]
    for be in B['ents']:
        ps=insert_prims(be,depth+1) if be['type']=='INSERT' else ent_prims(be)
        for p in ps:
            if p[0]=='seg': out.append(('seg',*tr(p[1],p[2]),*tr(p[3],p[4]))+tuple(p[5:]))
            else: out.append(('pt',*tr(p[1],p[2])))
    return out
P=[]  # (entidx, kind, coords...)
for i,x in enumerate(e):
    if x['type']=='INSERT': ps=insert_prims(x)
    elif x['type'] in('MTEXT','TEXT'):
        txt=re.sub(r'\\[A-Za-z][^;\\]*;','',(g1(x,1) or '')).replace('{','').replace('}','').strip()
        ps=ent_prims(x) if txt in('S','s') else []
    elif x['type']=='POINT': ps=[]
    else: ps=ent_prims(x)
    for p in ps: P.append((i,)+p)
pickle.dump(P,open('prims.pkl','wb'))
print(len(P))
