# batch_pdf.py <region dir> <mode 33|138> <outdir> <MM-YYYY> : one PDF per feeder from sel_all.pkl, then pdfcheck + labelcheck
import pickle,sys,os,re,collections,subprocess,json,time,io,contextlib
d,mode,outdir,month=sys.argv[1:5]
os.makedirs(outdir,exist_ok=True)
E='/home/claude/eng'
if mode=='138': os.environ['N138']='1'
src=open(E+('/export138.py' if mode=='138' else '/export33.py')).read()
src=src.replace("e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb')); P=pickle.load(open('prims.pkl','rb'))","")
src=src.replace("R=pickle.load(open(trf,'rb')); S=pickle.load(open(selp,'rb')); sub=G2['sub']","sub=G2['sub']")
src=src.replace("prims_by=collections.defaultdict(list)\nfor p in P: prims_by[p[0]].append(p)","prims_by=_PB")
src=src.replace("allsubs=collections.defaultdict(int)\nfor s in sub:\n    if not s[7]: allsubs[s[0]]+=1","allsubs=_AS")
src=re.sub(r"^pickle\.dump\(\(sc,ox,oy\).*$","",src,flags=re.M)
src=src.replace("fig.savefig(outbase+'.pdf'); fig.savefig(outbase+'_preview.png',dpi=40); plt.close(fig)","fig.savefig(outbase+'.pdf'); plt.close(fig)")
assert '_PB' in src and "_preview" not in src
code=compile(src,'export','exec')
e,b,t=pickle.load(open(d+'/parsed.pkl','rb')); G2=pickle.load(open(d+'/g2.pkl','rb')); T=pickle.load(open(d+'/texts.pkl','rb'))
P=pickle.load(open(d+'/prims.pkl','rb')); _PB=collections.defaultdict(list)
for p in P: _PB[p[0]].append(p)
_AS=collections.defaultdict(int)
for s in G2['sub']:
    if not s[7]: _AS[s[0]]+=1
sys.path.insert(0,E); import labelcheck
ALL=pickle.load(open(d+'/sel_all.pkl','rb'))
only=set(os.environ.get('ONLY','').split(',')) if os.environ.get('ONLY') else None
os.chdir(E)   # fonts
idx=[]; t0=time.time()
tok=lambda s:set(w for w in re.findall(r'[A-Za-z0-9\-/]+',s) if re.search(r'\d{3,}',w))
g=lambda x,c:''.join(v for k,v in x['g'] if k==c)
def allowed_of(S,extra):
    al=set(extra)
    for i in S['texts']: al|=tok(re.sub(r'\\[A-Za-z][^;\\]*;','',g(e[i],1)+g(e[i],3)))
    def walk(name,dd=0):
        for be in b.get(name,{'ents':[]})['ents']:
            if be['type'] in('TEXT','MTEXT'): al.update(tok(re.sub(r'\\[A-Za-z][^;\\]*;','',g(be,1)+g(be,3))))
            if be['type']=='INSERT' and dd<4: walk(g(be,2),dd+1)
    for i in S['geo']:
        if e[i]['type']=='INSERT': walk(g(e[i],2))
    return al
def FR(S,extra):
    out=set(re.findall(r'[A-Za-z0-9]+',' '.join(extra)))
    for i in S['texts']: out|=set(re.findall(r'[A-Za-z0-9]+',re.sub(r'\\[A-Za-z][^;\\]*;','',g(e[i],1)+g(e[i],3))))
    def walk(name,dd=0):
        for be in b.get(name,{'ents':[]})['ents']:
            if be['type'] in('TEXT','MTEXT'): out.update(re.findall(r'[A-Za-z0-9]+',re.sub(r'\\[A-Za-z][^;\\]*;','',g(be,1)+g(be,3))))
            if be['type']=='INSERT' and dd<4: walk(g(be,2),dd+1)
    for i in S['geo']:
        if e[i]['type']=='INSERT': walk(g(e[i],2))
    return out
def split_ok(w,frag):
    # a printed word is fine when it is only neighbouring feeder labels run together by the PDF text reader
    parts=[p for p in re.split(r'[-/]',w) if p]
    def seg(p):
        ok=[True]+[False]*len(p)
        for i in range(len(p)):
            if ok[i]:
                for j in range(i+1,len(p)+1):
                    q=p[i:j]
                    if q in frag or (not re.search(r'\d{3,}',q) and any(q in f_ for f_ in frag)): ok[j]=True
        return ok[-1]
    return all(seg(p) for p in parts)
for (feeder,st),v in sorted(ALL.items()):
    if only and feeder not in only: continue
    if os.environ.get('ONLYST') and st!=os.environ['ONLYST']: continue
    rec=dict(f=feeder,s=st)
    if 'bad' in v: rec['bad']=v['bad']; idx.append(rec); continue
    base=feeder.replace('/','.')+('_'+st if mode=='138' else '')+' -'+month
    if mode=='33' and sum(1 for (f2,s2) in ALL if f2==feeder)>1: base=feeder.replace('/','.')+'_'+st+' -'+month
    out=os.path.join(outdir,base)
    st_name=v['st_name'] if mode=='33' else ''
    sys.argv=['x','-','-',feeder,v['st_no'],st_name,out,str(v['breaker'])]
    ns=dict(e=e,b=b,t=t,G2=G2,R=v['R'],S=v['S'],_PB=_PB,_AS=_AS,__name__='exp')
    try:
        with contextlib.redirect_stdout(io.StringIO()): exec(code,ns)
        pdf=out+'.pdf'
        got=tok(subprocess.run(['pdftotext',pdf,'-'],capture_output=True,text=True).stdout)
        extra=ns.get('st_texts',[])+[feeder,v['st_no']]+([ns.get('STNO','')] if mode=='138' else [])
        al=allowed_of(v['S'],extra); frag=set(FR(v['S'],extra))
        badn=sorted(w for w in got-al if not split_ok(w,frag))
        warn=labelcheck.check(e,G2,T,v['S'])
        rec.update(file=os.path.basename(pdf),kb=os.path.getsize(pdf)//1024,pdfcheck=badn,labelwarn=warn)
    except Exception as ex:
        rec['err']=repr(ex)[:200]
    idx.append(rec)
    if len(idx)%25==0: print(len(idx),round(time.time()-t0),flush=True)
json.dump(idx,open(os.path.join(outdir,'index_%s.json'%os.path.basename(d)),'w'),ensure_ascii=False,indent=0)
print('done',len(idx),round(time.time()-t0),'s','errors',sum(1 for r in idx if 'err' in r),'pdfcheck fails',sum(1 for r in idx if r.get('pdfcheck')),'label warns',sum(1 for r in idx if r.get('labelwarn')))
