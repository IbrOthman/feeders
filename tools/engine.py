"""Batch feeder selection engine: loads a region once, builds the trace graph once per BLOCK set,
runs find/trace/select for many feeders fast (select limited to entities near the feeder)."""
import math
import pickle,collections,math,re,os,sys,time
class Region:
    def __init__(self,d,mode,tfile=None,sfile=None):
        self.d=d; self.mode=mode
        tfile=tfile or ('trace2.py' if mode=='138' else 'trace33.py'); sfile=sfile or ('select2.py' if mode=='138' else 'select33.py')   # mode '138' or '33'
        self.e,self.b,self.t=pickle.load(open(d+'/parsed.pkl','rb'))
        self.G2=pickle.load(open(d+'/g2.pkl','rb')); self.T=pickle.load(open(d+'/texts.pkl','rb'))
        sub=self.G2['sub']
        self.subs_by_ent=collections.defaultdict(list)
        for si,s in enumerate(sub): self.subs_by_ent[s[0]].append(si)
        G=0.25
        def cells(x1,y1,x2,y2,pad):
            for gx in range(int(math.floor((min(x1,x2)-pad)/G)),int(math.floor((max(x1,x2)+pad)/G))+1):
                for gy in range(int(math.floor((min(y1,y2)-pad)/G)),int(math.floor((max(y1,y2)+pad)/G))+1): yield (gx,gy)
        self.allgrid=collections.defaultdict(list)
        e=self.e
        _TINY=float(os.environ.get('TINYSKIP','0') or 0)   # Unaizah: a stray speck of line (< TINYSKIP long) does not own a label
        _el=collections.Counter()
        for s in sub: _el[s[0]]+=math.hypot(s[5]-s[3],s[6]-s[4])
        for si,s in enumerate(sub):
            if s[7] or e[s[0]]['type'] in('MTEXT','TEXT','ARC'): continue
            if _TINY and e[s[0]]['type']=='LINE' and _el[s[0]]<_TINY: continue
            if s[0] in self.decor(): continue   # DECOR: marker blocks (filled circle + note) never own a label
            for c in cells(*s[3:7],0): self.allgrid[c].append(si)
        self.ebox={}
        for i,ss in self.subs_by_ent.items():
            xs=[v for si in ss for v in (sub[si][3],sub[si][5])]; ys=[v for si in ss for v in (sub[si][4],sub[si][6])]
            self.ebox[i]=(min(xs),min(ys),max(xs),max(ys))
        for i,x in enumerate(e):
            if i in self.ebox: continue
            xs=[float(v) for k,v in x['g'] if k==10]; ys=[float(v) for k,v in x['g'] if k==20]
            if xs and ys: self.ebox[i]=(min(xs),min(ys),max(xs),max(ys))
        self.egrid=collections.defaultdict(list)
        for i,(x0,y0,x1,y1) in self.ebox.items():
            for gx in range(int(x0//5),int(x1//5)+1):
                for gy in range(int(y0//5),int(y1//5)+1): self.egrid[(gx,gy)].append(i)
        self.tsrc=open(os.path.dirname(os.path.abspath(__file__))+'/'+tfile).read()
        ssrc=open(os.path.dirname(os.path.abspath(__file__))+'/'+sfile).read()
        self.ssrc=self._prep_select(ssrc)
        self.graphs={}
    def _prep_select(self,s):
        s=s.replace("e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb')); T=pickle.load(open('texts.pkl','rb'))","")
        s=s.replace("R=pickle.load(open(trf,'rb')); sub=G2['sub']","sub=G2['sub']")
        s=s.replace("for si,s in enumerate(sub): subs_by_ent[s[0]].append(si)","subs_by_ent=_SBE")
        a=s.index("allgrid=collections.defaultdict(list)\n"); b=s.index("dcent=",a)
        s=s[:a]+"allgrid=_AG\n"+s[b:]
        s=s.replace("enumerate(e)","_NE")
        i=s.index("pickle.dump(dict(geo="); j=s.index("\n",i)
        s=s[:i]+"RESULT=dict(geo=sel|leaf,traced=sel,leaf=leaf,discs=discs,texts=tsel)"+s[j:]
        s=re.sub(r"^print\(.*$","",s,flags=re.M)
        s=s.replace("    print('owner rule:","    pass #")
        return s
    def graph(self,block):
        key=tuple(sorted(block))
        if key in self.graphs: return self.graphs[key]
        if self.mode=='138': os.environ['N138']='1'
        else: os.environ.pop('N138',None); os.environ.pop('TEXTGAP',None)
        if self.mode=='138' and os.environ.get('GRAY','0')=='1':
            if not hasattr(self,'_gray'):
                self._gray=[i for i,x in enumerate(self.e) if x['type'] in('LINE','LWPOLYLINE','ARC') and (dict(x['g']).get(62) or '').strip()=='94']
            key=tuple(sorted(set(key)|set(self._gray)))
        os.environ['BLOCK']=','.join(map(str,key))
        src=self.tsrc
        src=src.replace("e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb'))","")
        src=src.split('if __name__=="__main__"')[0]
        ns=dict(e=self.e,b=self.b,t=self.t,G2=self.G2,_T=self.T,_CONDUCT=self.conduct(),__name__='trace_mod')
        import io,contextlib
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,'trace2','exec'),ns)
        if os.environ.get('XCROSS','1' if self.mode=='138' else '0')=='1': self._split_x(ns)
        self._cuts(ns)
        self.graphs={key:ns}
        return ns
    def decor(self):
        """DECOR=1 (Unaizah 13.8): anonymous *U blocks with no line work (filled marker + note text)."""
        if hasattr(self,'_decor'): return self._decor
        self._decor=set()
        if os.environ.get('DECOR','0')=='1':
            def hasline(nm):
                return any(be['type'] in('LINE','LWPOLYLINE','ARC','POLYLINE') for be in self.b.get(nm,{'ents':[]})['ents'])
            for i,x in enumerate(self.e):
                if x['type']=='INSERT':
                    nm=(dict(x['g']).get(2) or '').strip()
                    if nm.startswith('*U') and not hasline(nm): self._decor.add(i)
        return self._decor
    def conduct(self):
        """Entities in station colour inside a 'conduct_box' (per-region exceptions) are network, not the source station."""
        if hasattr(self,'_conduct'): return self._conduct
        import json; self._conduct=set()
        fn=os.path.join(self.d,'exceptions%s.json'%self.mode)
        if os.path.exists(fn):
            for bx in json.load(open(fn)).get('conduct_box',[]):
                x0,y0,x1,y1=bx['box']
                for i,ss in self.subs_by_ent.items():
                    sub=self.G2['sub']
                    if ss and all(x0<=min(sub[k][3],sub[k][5]) and max(sub[k][3],sub[k][5])<=x1 and y0<=min(sub[k][4],sub[k][6]) and max(sub[k][4],sub[k][6])<=y1 for k in ss): self._conduct.add(i)
        return self._conduct
    def _cuts(self,ns):
        """Manual exceptions (Element IDs), each confirmed from a reference drawing by Ibrahim."""
        import json
        fn=os.path.join(self.d,'exceptions%s.json'%self.mode)
        if not os.path.exists(fn): fn=os.path.join(os.path.dirname(os.path.abspath(__file__)),'exceptions%s.json'%self.mode)
        if not os.path.exists(fn): return
        if not hasattr(self,'_h2i'): self._h2i={dict(x['g']).get(5):i for i,x in enumerate(self.e)}
        sub=self.G2['sub']; nc=self.G2['ncoord']; nadj=ns['nadj']; ne=ns['node_ents']; en=ns['ent_nodes']
        J=json.load(open(fn))
        for c in J.get('join',[]):
            A=self._h2i.get(c['a']); B=self._h2i.get(c['b'])
            if A is None or B is None: continue
            na=[s_[1] for s_ in sub if s_[0]==A][:1]; nb=[s_[1] for s_ in sub if s_[0]==B][:1]
            if na and nb: nadj[na[0]].append((nb[0],None)); nadj[nb[0]].append((na[0],None))
        for c in J.get('joinxy',[]):
            x1,y1,x2,y2=c['xy']
            def _nn(x,y):
                best=None
                for n in nadj:
                    if n>=len(nc): continue
                    d=math.hypot(nc[n][0]-x,nc[n][1]-y)
                    if d<0.02 and nadj.get(n) and (best is None or (-len(nadj[n]),d)<(-len(nadj[best[1]]),best[0])): best=(d,n)
                return best and best[1]
            p,q=_nn(x1,y1),_nn(x2,y2)
            if p is not None and q is not None: nadj[p].append((q,None)); nadj[q].append((p,None))
        for c in J.get('cut',[]):
            A=self._h2i.get(c['a']); B=self._h2i.get(c['b'])
            if A is None or B is None: continue
            for X,Y in ((A,B),(B,A)):
                if self.e[X]['type'] in('INSERT','MTEXT','TEXT'):
                    for n in list(nadj):
                        if any(si is not None and sub[si][0]==Y for _,si in nadj[n]) and X in ne.get(n,()):
                            ne[n].discard(X); en[X].discard(n)
            hasA=lambda k:any(si is not None and sub[si][0]==A for _,si in nadj.get(k,()))
            hasB=lambda k:any(si is not None and sub[si][0]==B for _,si in nadj.get(k,()))
            for n in list(nadj):
                if hasA(n) and not hasB(n):
                    for o,si in list(nadj[n]):
                        if si is None and hasB(o) and not hasA(o):
                            nadj[n]=[t for t in nadj[n] if t!=(o,None)]; nadj[o]=[t for t in nadj[o] if t!=(n,None)]
            for n in list(nadj):
                ed=nadj[n]
                if any(si is not None and sub[si][0]==A for _,si in ed) and any(si is not None and sub[si][0]==B for _,si in ed):
                    m=len(nc); nc.append(nc[n])
                    mv=[(o,si) for o,si in ed if si is not None and sub[si][0]==B]
                    nadj[n]=[t for t in ed if t not in mv]; nadj[m]=[(m if o==n else o,si) for o,si in mv]
                    for o,si in mv:
                        if o!=n: nadj[o]=[(m if (x==n and s2==si) else x,s2) for x,s2 in nadj[o]]
    def _split_x(self,ns):
        """RULE XCROSS (Ibrahim, S2105 8842): two lines that cross each other in the middle (X, no hop,
        both continue straight through) are NOT connected. Only a line that ENDS on another line connects."""
        sub=self.G2['sub']; e=self.e; nadj=ns['nadj']; node_ents=ns.get('node_ents',{})
        zl=set()
        for a,b_ in self.G2.get('zlinks',[]): zl.add(a); zl.add(b_)
        nc=self.G2['ncoord']; nsplit=0
        for n in list(nadj):
            ed=nadj[n]
            if len(ed)!=4 or n in zl or node_ents.get(n): continue
            if any(si is None for _,si in ed): continue
            ents=collections.Counter(sub[si][0] for _,si in ed)
            if len(ents)!=2 or set(ents.values())!={2}: continue
            if any(e[i]['type'] not in('LINE','LWPOLYLINE') for i in ents): continue
            j=sorted(ents)[1]; m=len(nc); nc.append(nc[n]); nsplit+=1
            keep=[(o,si) for o,si in ed if sub[si][0]!=j]; mv=[(o,si) for o,si in ed if sub[si][0]==j]
            nadj[n]=keep; nadj[m]=mv
            for o,si in mv:
                nadj[o]=[(m if (x==n and s2==si) else x,s2) for x,s2 in nadj[o]]
        ns['_nsplit']=nsplit
        # RULE HOPAPEX (S675/S1075 7813)
        if os.environ.get('HOPAPEX','1')=='1':
            nap=0
            for n in list(nadj):
                ed=nadj[n]
                if n>=len(nc): continue
                arcs=collections.defaultdict(list); lines=[]
                for o,si in ed:
                    if si is None or o==n: continue
                    i=sub[si][0]
                    if e[i]['type']=='ARC': arcs[i].append((o,si))
                    elif e[i]['type'] in('LINE','LWPOLYLINE'): lines.append((o,si))
                hit=[i for i,v in arcs.items() if len(v)==2 and float(dict(e[i]['g']).get(40) or 9)<0.3]
                if len(hit)!=1 or len(arcs)!=1 or len(lines)<2: continue
                dirs=[]
                for o,si in lines:
                    dx,dy=nc[o][0]-nc[n][0],nc[o][1]-nc[n][1]; L=math.hypot(dx,dy)
                    if L>1e-9: dirs.append((dx/L,dy/L))
                if not any(a[0]*b[0]+a[1]*b[1]<-0.999 for a in dirs for b in dirs): continue
                i=hit[0]; m=len(nc); nc.append(nc[n])
                mv=[(o,si) for o,si in ed if si is not None and sub[si][0]==i]
                nadj[n]=[t for t in ed if t not in mv]; nadj[m]=[(m if o==n else o,si) for o,si in mv]
                for o,si in mv:
                    if o!=n: nadj[o]=[(m if (x==n and s2==si) else x,s2) for x,s2 in nadj[o]]
                nap+=1
            ns['_napex']=nap
    def trace(self,ns,sx,sy):
        if not hasattr(self,'_tmain'):
            src=self.tsrc.split('if __name__=="__main__" and len(sys.argv)==4:\n')[1]
            import textwrap
            src=textwrap.dedent(src)
            src=src.replace("sx,sy=float(sys.argv[1]),float(sys.argv[2])","")
            src=re.sub(r"^print\(.*$","",src,flags=re.M)
            src=src.replace("pickle.dump(dict(subs=subs|ext_subs,discs=discs,ents=ents|ext_ents,ext_ents=ext_ents),open(sys.argv[3],'wb'))","RESULT=dict(subs=subs|ext_subs,discs=discs,ents=ents|ext_ents,ext_ents=ext_ents)")
            assert 'RESULT=' in src
            self._tmain=compile(src,'trace_main','exec')
        ns['sx']=sx; ns['sy']=sy
        exec(self._tmain,ns)
        if self.mode=='138' and os.environ.get('POCKET','1')=='1': self._pocket(ns)
        return ns['RESULT']
    def _pocket(self,ns):
        """RULE POCKET (Ibrahim ref S1875 7802, 27-11)."""
        R=ns['RESULT']; seen=ns['seen']; nadj=ns['nadj']; ne=ns['node_ents']; en=ns['ent_nodes']
        sub=self.G2['sub']; nc=self.G2['ncoord']; DT=self.G2['disc_touch']; D=self.G2['discs']
        dof=ns['disc_of_node']; ED=ns.get('ENT_DISC',set())
        RP=float(os.environ.get('POCKETR','2.0')); LIM=400
        add_s=set(); add_e=set(); xl=set()
        for d in R['discs']:
            _,cx,cy,_r=D[d]
            for n0 in DT.get(d,()):
                if n0 in seen: continue
                vis={n0}; q=[n0]; ss=set(); ok=True
                while q and ok:
                    n=q.pop()
                    if math.hypot(nc[n][0]-cx,nc[n][1]-cy)>RP: ok=False; break
                    nb=list(nadj.get(n,()))
                    for i in ne.get(n,()):
                        if i in ED: continue
                        nb+=[(m,None) for m in en[i]]
                    for m,si in nb:
                        if si is not None: ss.add(si)
                        if m in vis or m in seen: continue
                        if dof.get(m) and d not in dof[m]:
                            if not (dof[m] <= set(R['discs'])): ok=False
                            continue
                        vis.add(m); q.append(m)
                    if len(ss)>LIM: ok=False
                if ok and ss: add_s|=ss; add_e|={sub[k][0] for k in ss}
                elif not ok and os.environ.get('DOTBAR','1')=='1':
                    E=self.e; LT=('LINE','LWPOLYLINE'); n=n0; prev=None; walk=set(); pdir=None
                    for _ in range(12):
                        ls=[(m,si) for m,si in nadj.get(n,()) if si is not None and E[sub[si][0]]['type'] in LT and m!=prev and m not in seen]
                        if not ls: break
                        dirs=[]
                        for m,si in ls:
                            dx,dy=nc[m][0]-nc[n][0],nc[m][1]-nc[n][1]; L=math.hypot(dx,dy) or 1; dirs.append((dx/L,dy/L,m,si))
                        if pdir is None:
                            if len(ls)!=1: break
                            pdir=dirs[0][:2]
                        st=[t for t in dirs if abs(t[0]*pdir[0]+t[1]*pdir[1])>0.99]
                        pp=[t for t in dirs if abs(t[0]*pdir[0]+t[1]*pdir[1])<0.05]
                        if pp:
                            for t in pp:
                                bar=sub[t[3]][0]
                                bs=[k for k in self.subs_by_ent[bar]]
                                if all(math.hypot(sub[k][3]-cx,sub[k][4]-cy)<1.0 and math.hypot(sub[k][5]-cx,sub[k][6]-cy)<1.0 for k in bs):
                                    add_s|=set(bs); add_e.add(bar)
                                    bn={x for k in bs for x in (sub[k][1],sub[k][2])}
                                    for x in bn:
                                        for m,si in nadj.get(x,()):
                                            if si is None or m in seen or sub[si][0]==bar or sub[si][0] in add_e: continue
                                            j=sub[si][0]
                                            if si in walk or any(sub[w][0]==j for w in walk): continue
                                            xl.add(j)
                                            for y in (sub[si][1],sub[si][2]): xl|=set(ne.get(y,()))
                            add_s|=walk; add_e|={sub[k][0] for k in walk}
                            break
                        if len(st)!=1 or math.hypot(nc[n][0]-cx,nc[n][1]-cy)>0.6: break
                        walk.add(st[0][3]); prev=n; n=st[0][2]
        if add_s:
            R['subs']=set(R['subs'])|add_s; R['ents']=set(R['ents'])|add_e
            R['ext_ents']=set(R.get('ext_ents',()))|add_e
            R['pocket_ents']=add_e-{sub[k][0] for k in ns['subs']}
        for j in list(xl):
            if self.e[j]['type'] not in('LINE','LWPOLYLINE'): continue
            a0,b0,a1,b1=self.ebox[j]
            for gx in range(int((a0-0.06)//5),int((a1+0.06)//5)+1):
                for gy in range(int((b0-0.06)//5),int((b1+0.06)//5)+1):
                    for i in self.egrid.get((gx,gy),()):
                        if self.e[i]['type']!='INSERT' or i in R['ents']: continue
                        c0,d0,c1,d1=self.ebox[i]
                        if c0<=a1+0.06 and c1>=a0-0.06 and d0<=b1+0.06 and d1>=b0-0.06 and (c1-c0)<0.4 and (d1-d0)<0.4: xl.add(i)
        R['xleaf']=xl-set(R['ents'])
        ns['_pocket']=len(add_s)
    def select(self,R,breaker,M=6.0):
        sub=self.G2['sub']; e=self.e
        xs=[v for si in R['subs'] for v in (sub[si][3],sub[si][5])]; ys=[v for si in R['subs'] for v in (sub[si][4],sub[si][6])]
        if breaker is not None:
            bb=self.ebox.get(breaker)
            if bb: xs+=[bb[0],bb[2]]; ys+=[bb[1],bb[3]]
        x0,y0,x1,y1=min(xs)-M,min(ys)-M,max(xs)+M,max(ys)+M
        near=set()
        for gx in range(int(x0//5),int(x1//5)+1):
            for gy in range(int(y0//5),int(y1//5)+1): near.update(self.egrid.get((gx,gy),()))
        near={i for i in near if not(self.ebox[i][2]<x0 or self.ebox[i][0]>x1 or self.ebox[i][3]<y0 or self.ebox[i][1]>y1)}
        NE=[(i,e[i]) for i in sorted(near)]
        NT=[tt for tt in self.T if x0<=tt['x']<=x1 and y0<=tt['y']<=y1]
        if self.mode=='138': os.environ['N138']='1'; os.environ['TEXTGAP']='1'
        else: os.environ.pop('N138',None); os.environ.pop('TEXTGAP',None)
        ns=dict(e=e,b=self.b,t=self.t,G2=self.G2,T=NT,R=R,_SBE=self.subs_by_ent,_AG=self.allgrid,_NE=NE,_CONDUCT=self.conduct(),_DECOR=self.decor(),__name__='sel')
        sys.argv=['select2.py','-','-']+([str(breaker)] if breaker is not None else [])
        exec(compile(self.ssrc,'select2','exec'),ns)
        return ns['RESULT']

import fakempl
fakempl.install()
def _prep_export(s):
    s=s.replace("e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb')); P=pickle.load(open('prims.pkl','rb'))","")
    s=s.replace("R=pickle.load(open(trf,'rb')); S=pickle.load(open(selp,'rb')); sub=G2['sub']","sub=G2['sub']")
    s=s.replace("prims_by=collections.defaultdict(list)\nfor p in P: prims_by[p[0]].append(p)","prims_by=_PB")
    s=s.replace("allsubs=collections.defaultdict(int)\nfor s in sub:\n    if not s[7]: allsubs[s[0]]+=1","allsubs=_AS")
    s=re.sub(r"^pickle\.dump\(\(sc,ox,oy\).*$","",s,flags=re.M)
    s=re.sub(r"^print\(.*$","",s,flags=re.M)
    s=re.sub(r"^(\s+)print\('station feed.*$",r"\1pass",s,flags=re.M)
    s=re.sub(r"^(\s+)print\('cut',.*$",r"\1pass",s,flags=re.M)
    assert '_PB' in s and '_AS' in s
    return s
def _export_init(self,src_path):
    if not hasattr(self,'_PB'):
        P=pickle.load(open(self.d+'/prims.pkl','rb'))
        self._PB=collections.defaultdict(list)
        for p in P: self._PB[p[0]].append(p)
        self._AS=collections.defaultdict(int)
        for s in self.G2['sub']:
            if not s[7]: self._AS[s[0]]+=1
    self.esrc=_prep_export(open(src_path).read())
def export(self,R,S,feeder,st_no,st_name,breaker):
    fakempl.reset()
    if self.mode=='138': os.environ['N138']='1'
    else: os.environ.pop('N138',None); os.environ.pop('TEXTGAP',None)
    sys.argv=['export2.py','-','-',feeder,st_no,st_name,'-',str(breaker)]
    ns=dict(e=self.e,b=self.b,t=self.t,G2=self.G2,R=R,S=S,_PB=self._PB,_AS=self._AS,__name__='exp')
    cwd=os.getcwd(); os.chdir(os.path.dirname(os.path.abspath(__file__)))
    try: exec(compile(self.esrc,'export2','exec'),ns)
    finally: os.chdir(cwd)
    rec=fakempl.REC
    return dict(W=rec['W'],H=rec['H'],L=list(rec['L']),F=list(rec['F']),C=list(rec['C']),T=list(rec['T']))
Region.export_init=_export_init; Region.export=export
