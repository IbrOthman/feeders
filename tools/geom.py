import pickle,math,re
e,b,t=pickle.load(open('parsed.pkl','rb'))
def gl(x,c): return [v for k,v in x['g'] if k==c]
def g1(x,c,default=None):
    for k,v in x['g']:
        if k==c: return v
    return default
def clean_mtext(s):
    s=re.sub(r'\\[A-Za-z][^;\\]*;','',s); s=s.replace('\\P',' ').replace('{','').replace('}','')
    s=s.strip()
    try: s=s.encode('latin-1').decode('utf-8','ignore')
    except Exception: pass
    return s
texts=[]
for i,x in enumerate(e):
    if x['type'] in('MTEXT','TEXT'):
        s=''.join(gl(x,3))+(g1(x,1) or '')
        texts.append(dict(i=i,s=clean_mtext(s),x=float(g1(x,10)),y=float(g1(x,20)),h=float(g1(x,40) or 0),col=(g1(x,62) or '').strip()))
pickle.dump(texts,open('texts.pkl','wb'))
