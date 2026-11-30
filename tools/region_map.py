# region_map.py <region dir> <out.pdf> : whole region network drawn like the feeder PDFs (for the site's region preview)
import os,sys,pickle,re
d,out=sys.argv[1:3]
E=os.path.dirname(os.path.abspath(__file__))
src=open(E+'/export33.py').read()
rep=[
 ("e,b,t=pickle.load(open('parsed.pkl','rb')); G2=pickle.load(open('g2.pkl','rb')); P=pickle.load(open('prims.pkl','rb'))",""),
 ("trf,selp,feeder,st_no,st_name,outbase,breaker=sys.argv[1:8]; breaker=int(breaker)","feeder='';outbase=_OUT;breaker=0"),
 ("R=pickle.load(open(trf,'rb')); S=pickle.load(open(selp,'rb')); sub=G2['sub']","R={'subs':[]};S=_S;sub=G2['sub']"),
 ("if _buses and _risers:","if False:"),
 ("    if math.hypot(_x-f(e[breaker],10),_y-f(e[breaker],20))>60: continue\n",""),
 ("xs+=[bx-7.5]; ys+=[title_top]",""),
 ("    if H<0.7 or not s: return","    if H<float(os.environ.get('MINH','0.7')) or not s: return\n    _IDX.append((s,round(X,1),round(PH-Y,1)))"),
]
for a,b_ in rep:
    assert a in src,a[:60]; src=src.replace(a,b_)
i0=src.index("lx0,lx1=bx-7.2"); i1=src.index("pickle.dump((sc,ox,oy)")
src=src[:i0]+src[i1:]
src=src.replace("pickle.dump((sc,ox,oy),open(outbase+'_tf.pkl','wb'))\n","")
src=src.replace("fig.savefig(outbase+'.pdf'); fig.savefig(outbase+'_preview.png',dpi=40); plt.close(fig)","fig.savefig(outbase); plt.close(fig)")
e,b,t=pickle.load(open(d+'/parsed.pkl','rb')); G2=pickle.load(open(d+'/g2.pkl','rb')); P=pickle.load(open(d+'/prims.pkl','rb'))
TX=[i for i,x in enumerate(e) if x['type'] in('TEXT','MTEXT')]
GE=[i for i,x in enumerate(e) if x['type'] not in('TEXT','MTEXT')]
_S={'geo':GE,'discs':[],'texts':TX}; _OUT=os.path.abspath(out); _IDX=[]
os.chdir(E)
exec(compile(src,'region_map','exec'))

# search index for the site (Ibrahim 29-11): every label with its place on the page (points, top-left origin)
import json,re as _re
idx={}
for t,X,Y in _IDX:
    t=t.strip()
    if len(_re.sub(r'\W','',t))<2: continue
    idx.setdefault(t,[]).append([X,Y])
json.dump({'w':PW,'h':PH,'t':[[k]+v for k,v in idx.items()]},open(_OUT[:-4]+'.json','w'),ensure_ascii=False,separators=(',',':'))
print('index',len(idx))
