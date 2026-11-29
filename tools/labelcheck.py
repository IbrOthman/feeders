# warns when a symbol (transformer, package, switch) in the feeder has no number next to it
import pickle,math,re,collections,sys
def check(e,G,T,S):
    geo=set(S['geo']);st=set(S['texts'])
    bb=collections.defaultdict(lambda:[9e9,9e9,-9e9,-9e9])
    for s in G['sub']:
        if s[0] in geo:
            q=bb[s[0]];q[0]=min(q[0],s[3],s[5]);q[1]=min(q[1],s[4],s[6]);q[2]=max(q[2],s[3],s[5]);q[3]=max(q[3],s[4],s[6])
    sel=[t for t in T if t['i'] in st and re.search(r'\d{3,}',t['s'])]
    warn=[]
    for i in geo:
        if e[i]['type']!='INSERT' or i not in bb: continue
        nm=(dict(e[i]['g']).get(2) or '').strip()
        if nm.startswith('*U'): continue
        q=bb[i];cx,cy=(q[0]+q[2])/2,(q[1]+q[3])/2
        if any(math.hypot(t['x']-cx,t['y']-cy)<0.7 for t in sel): continue
        cand=[t for t in T if t['i'] not in st and re.search(r'\d{3,}',t['s']) and math.hypot(t['x']-cx,t['y']-cy)<0.7]
        if cand: warn.append((nm,round(cx,2),round(cy,2),[t['s'] for t in cand]))
    return warn
if __name__=='__main__':
    D,selp=sys.argv[1],sys.argv[2]
    e=pickle.load(open(D+'/parsed.pkl','rb'))[0];G=pickle.load(open(D+'/g2.pkl','rb'));T=pickle.load(open(D+'/texts.pkl','rb'))
    w=check(e,G,T,pickle.load(open(selp,'rb')))
    print('symbols with an unpicked number beside them:',w if w else 'none')
    sys.exit(1 if w else 0)
