"""Fake matplotlib that records drawing calls in page coordinates (points) for the web renderer."""
import sys,types,json
REC={'L':[],'F':[],'C':[],'T':[],'W':0,'H':0}
class FontProperties:
    def __init__(self,fname=None,**k): self.fname=fname
def _fontkey(fp,kw):
    if fp is not None:
        n=(fp.fname or '').lower()
        if 'title' in n: return 'B'
        if 'medium' in n: return 'M'
        return 'L'
    return 'D'
class LineCollection:
    def __init__(self,segs,colors=None,linewidths=0.5,linestyles=None,zorder=0): self.segs=segs; self.c=colors; self.lw=linewidths; self.ls=linestyles
class Polygon:
    def __init__(self,pts,closed=True,color=None,zorder=0,lw=0,fill=True,edgecolor=None): self.pts=pts; self.c=color or edgecolor; self.fill=fill
class Circle:
    def __init__(self,xy,r,color=None,zorder=0): self.xy=xy; self.r=r; self.c=color
def r1(v): return round(float(v),1)
class Ax:
    def set_xlim(self,*a): REC['W']=a[1]
    def set_ylim(self,*a): REC['H']=a[1]
    def axis(self,*a): pass
    def add_collection(self,lc):
        st=lc.ls[0] if lc.ls else 'solid'
        dash=None if st=='solid' else list(st[1])
        flat=[]
        for (a,b) in lc.segs: flat+= [r1(a[0]),r1(a[1]),r1(b[0]),r1(b[1])]
        REC['L'].append([lc.c,dash,lc.lw,flat])
    def add_patch(self,p):
        if isinstance(p,Circle): REC['C'].append([r1(p.xy[0]),r1(p.xy[1]),round(p.r,2),p.c])
        else:
            flat=[]
            for q in p.pts: flat+=[r1(q[0]),r1(q[1])]
            REC['F'].append([p.c,flat,1 if p.fill else 0])
    def text(self,x,y,s,fontsize=10,rotation=0,ha='left',va='baseline',color='#000',rotation_mode=None,zorder=0,fontproperties=None,**kw):
        REC['T'].append([r1(x),r1(y),round(fontsize,2),round(rotation,1),color,_fontkey(fontproperties,kw),s,ha[0],va[0]])
    def plot(self,xs,ys,color='#000',lw=1,zorder=0):
        REC['L'].append([color,None,lw,[r1(xs[0]),r1(ys[0]),r1(xs[1]),r1(ys[1])]])
class Fig:
    def add_axes(self,*a): return Ax()
    def savefig(self,*a,**k): pass
def figure(figsize=None): return Fig()
def close(*a): pass
def install():
    mpl=types.ModuleType('matplotlib'); mpl.use=lambda *a:None; mpl.rcParams={}
    plt=types.ModuleType('matplotlib.pyplot'); plt.figure=figure; plt.Polygon=Polygon; plt.Circle=Circle; plt.close=close
    col=types.ModuleType('matplotlib.collections'); col.LineCollection=LineCollection
    fm=types.ModuleType('matplotlib.font_manager'); fm.fontManager=types.SimpleNamespace(addfont=lambda *a:None); fm.FontProperties=FontProperties
    mpl.pyplot=plt; mpl.collections=col; mpl.font_manager=fm
    sys.modules.update({'matplotlib':mpl,'matplotlib.pyplot':plt,'matplotlib.collections':col,'matplotlib.font_manager':fm})
def reset():
    for k in ('L','F','C','T'): REC[k]=[]
