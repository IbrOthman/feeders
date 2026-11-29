# crop.py <region dir> x0 y0 x1 y1 out.png [highlight ids comma]
import pickle,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6]); out=sys.argv[6]; hl=set(int(v) for v in (sys.argv[7].split(',') if len(sys.argv)>7 and sys.argv[7] else []))
e=pickle.load(open(d+'/parsed.pkl','rb'))[0]; P=pickle.load(open(d+'/prims.pkl','rb')); T=pickle.load(open(d+'/texts.pkl','rb')); G2=pickle.load(open(d+'/g2.pkl','rb'))
col={'1':'r','2':'y','5':'b','230':'m','3':'g'}
fig=plt.figure(figsize=(12,12*(y1-y0)/(x1-x0))); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.axis('off')
for p in P:
    if p[1]!='seg': continue
    if not (x0-1<p[2]<x1+1 and y0-1<p[3]<y1+1): continue
    c=(dict(e[p[0]]['g']).get(62) or '7').strip()
    ax.plot([p[2],p[4]],[p[3],p[5]],color='orange' if p[0] in hl else col.get(c,'k'),lw=2 if p[0] in hl else 0.6)
for (i,cx,cy,r) in G2['discs']:
    if x0<cx<x1 and y0<cy<y1: ax.add_patch(plt.Circle((cx,cy),r,color='gold',zorder=5))
for t in T:
    if x0<t['x']<x1 and y0<t['y']<y1: ax.text(t['x'],t['y'],t['s'],fontsize=max(4,t['h']*600/(x1-x0)),color='k')
fig.savefig(out,dpi=100)
