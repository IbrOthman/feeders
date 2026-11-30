# fix138.py <region dir> <wide list pkl> : apply checked name/station fixes (fix138.json) to feeders138.pkl
# a box listed in fix138.json gets that name+station; boxes missing from the list are taken from the wide list (enum with a bigger station reach)
import json,pickle,sys
d,wide=sys.argv[1],sys.argv[2]
F=pickle.load(open(d+'/feeders138.pkl','rb')); W={f['box']:f for f in pickle.load(open(wide,'rb'))}
J=json.load(open(d+'/fix138.json'))
by={f['box']:f for f in F}
for box,name,st in J['set']:
    f=dict(by.get(box) or W[box]); f['feeder']=name; f['station']=st; by[box]=f
F=sorted(by.values(),key=lambda r:(r['station'],r['feeder']))
dup=[k for k in {(f['feeder'],f['station']) for f in F} if sum(1 for f in F if (f['feeder'],f['station'])==k)>1]
assert not dup,dup
pickle.dump(F,open(d+'/feeders138.pkl','wb')); print(len(F),'feeders')
