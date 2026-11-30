# stcheck.py <region dir> <33|138> <outdir> : one picture per station: every breaker we pull is ringed in green
# with the name we give it, so the name can be compared with the label written in the drawing.
import pickle,sys,os,collections,math,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d,mode,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
e=pickle.load(open(d+'/parsed.pkl','rb'))[0]; P=pickle.load(open(d+'/prims.pkl','rb')); T=pickle.load(open(d+'/texts.pkl','rb'))
F=pickle.load(open(d+('/feeders138.pkl' if mode=='138' else '/feeders33.pkl'),'rb'))
seg=collections.defaultdict(list)
for p in P:
    if p[1]=='seg': seg[p[0]].append(p[2:6])
col={'1':'r','2':'y','5':'b','230':'m','3':'g'}
g=lambda x,c:next((v for k,v in x['g'] if k==c),None)
by=collections.defaultdict(list)
for f in F: by[f['station'] if mode=='138' else f['st_no']].append(f)
for st,fs in sorted(by.items()):
    B=[f['box'] if mode=='138' else f['breaker'] for f in fs]
    pts=[(x,y) for b in B for q in seg[b] for (x,y) in ((q[0],q[1]),(q[2],q[3]))]
    x0,x1=min(p[0] for p in pts)-1.2,max(p[0] for p in pts)+1.2; y0,y1=min(p[1] for p in pts)-1.0,max(p[1] for p in pts)+1.0
    W=x1-x0; H=y1-y0; fw=min(40,max(14,W*1.6)); fh=fw*H/W
    fig=plt.figure(figsize=(fw,fh)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.axis('off')
    for p in P:
        if p[1]!='seg' or not(x0-1<p[2]<x1+1 and y0-1<p[3]<y1+1): continue
        c=(g(e[p[0]],62) or '7').strip(); ax.plot([p[2],p[4]],[p[3],p[5]],color=col.get(c,'k'),lw=0.5)
    sc=fw*72/W
    for t in T:
        if x0<t['x']<x1 and y0<t['y']<y1 and t['s']: ax.text(t['x'],t['y'],t['s'],fontsize=max(3,t['h']*sc*0.9),color='k')
    for f,b in zip(fs,B):
        q=seg[b]; bx=(min(min(a[0],a[2]) for a in q)+max(max(a[0],a[2]) for a in q))/2; byy=(min(min(a[1],a[3]) for a in q)+max(max(a[1],a[3]) for a in q))/2
        ax.add_patch(plt.Circle((bx,byy),0.22,fill=False,ec='#00b050',lw=2.2))
        ax.text(bx,byy-0.42,f['feeder'],fontsize=max(6,0.16*sc),color='#00a040',ha='center',va='top',weight='bold',bbox=dict(fc='#eaffea',ec='#00b050',lw=0.8,pad=1))
    fig.savefig('%s/%s.png'%(out,st.replace('/','_')),dpi=int(os.environ.get('DPI','60'))); plt.close(fig)
print(len(by),'stations')
