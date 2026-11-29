# every number printed in the PDF must come from the feeder's own selection (its texts, symbol texts, title)
import pickle,re,subprocess,sys
pdf,D,selp,extra=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4:]
e,b,t=pickle.load(open(D+'/parsed.pkl','rb')); S=pickle.load(open(selp,'rb'))
tok=lambda s:set(w for w in re.findall(r'[A-Za-z0-9\-/]+',s) if re.search(r'\d{3,}',w))
g=lambda x,c:''.join(v for k,v in x['g'] if k==c)
allowed=set(extra)
for i in S['texts']: allowed|=tok(re.sub(r'\\[A-Za-z][^;\\]*;','',g(e[i],1)+g(e[i],3)))
def walk(name,d=0):
    for be in b.get(name,{'ents':[]})['ents']:
        if be['type'] in('TEXT','MTEXT'): allowed.update(tok(re.sub(r'\\[A-Za-z][^;\\]*;','',g(be,1)+g(be,3))))
        if be['type']=='INSERT' and d<4: walk(g(be,2),d+1)
for i in S['geo']:
    if e[i]['type']=='INSERT': walk(g(e[i],2))
got=tok(subprocess.run(['pdftotext',pdf,'-'],capture_output=True,text=True).stdout)
bad=sorted(got-allowed)
print('PDF numbers',len(got),'not from the feeder:',bad if bad else 'none')
sys.exit(1 if bad else 0)
