# build_site.py : site/ from out/pdf/* indexes (only feeders that passed all checks get a PDF link)
import json,os,shutil,glob,urllib.parse
O=os.environ.get('OUT','/home/claude/out/pdf'); S=os.environ.get('SITE','/home/claude/site'); MONTH='11-2026'
REG={'r33':('بريدة','33'),'u33':('عنيزة','33'),'m33':('المذنب','33'),'q33':('القبة','33'),'r138':('بريدة','13.8'),'u138':('عنيزة','13.8'),'m138':('المذنب','13.8')}
SKIP={('r33','IC5'),('r33','IC6'),('r33','AW4'),('r33','AW6'),('r33','AW7'),('r33','AW9'),('q33','AW1'),('q33','AW5'),('q33','AW10'),('q33','AW12')}   # AW feeders: network is in the other file; IC5/IC6 (9066) go TO UNAYZAH: pulled from the Unaizah file
HOLD=set(json.load(open('/home/claude/eng/hold.json'))) if os.path.exists('/home/claude/eng/hold.json') else set()   # feeders held back after review
import pickle
names={}
for r in ('r33','u33','m33','q33'):
    for f in pickle.load(open('/home/claude/dxf/%s/feeders33.pkl'%r,'rb')): names[(r,f['feeder'],f['st_no'])]=f.get('st_name','')
shutil.rmtree(S+'/pdf',ignore_errors=True)
# full region maps (region_map.py): vector PDF for the preview + small picture for the page
os.makedirs(S+'/maps',exist_ok=True); os.makedirs(S+'/img',exist_ok=True)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'se-mark.png'),S+'/img/se-mark.png')
for _f in ('icon-180.png','icon-192.png','icon-512.png'): shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),_f),S+'/img/'+_f)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'manifest.json'),S+'/manifest.json')  # home-screen icon  # header logo (was lost in the 30-11 upload)
for fn in glob.glob(os.environ.get('MAPS','/home/claude/out/maps3')+'/*'):
    shutil.copy(fn,S+('/img/' if fn.endswith('.jpg') else '/maps/')+os.path.basename(fn))
DATA=[]; stat={}
for code,(rg,v) in REG.items():
    idx=json.load(open('%s/%s/index_%s.json'%(O,code,code)))
    os.makedirs('%s/pdf/%s'%(S,code),exist_ok=True); n=ok=0
    for r in idx:
        if (code,r['f']) in SKIP: continue
        n+=1; url=''
        good='file' in r and not r.get('err') and not r.get('pdfcheck') and '%s|%s|%s'%(code,r['f'],r['s']) not in HOLD
        if good:
            shutil.copy('%s/%s/%s'%(O,code,r['file']),'%s/pdf/%s/%s'%(S,code,r['file']))
            url='pdf/%s/%s'%(code,urllib.parse.quote(r['file'])); ok+=1
        DATA.append([rg,v,r['f'],r['s'],url,names.get((code,r['f'],r['s']),'')])
    stat[code]=(ok,n)
FILES=[["بريدة","11 - 33KV"],["عنيزة","11 - 33KV"],["المذنب","11 - 33KV"],["القبة","11 - 33KV"],["بريدة","11 - 13.8KV"],["عنيزة","11 - 13.8KV"],["المذنب","11 - 13.8KV"]]
js='const MONTH=%s;\nconst DATA=%s;\nconst FILES=%s;'%(json.dumps(MONTH),json.dumps(DATA,ensure_ascii=False,separators=(',',':')),json.dumps(FILES,ensure_ascii=False))
html=open('/home/claude/eng/site_template.html').read().replace('/*DATA*/',js)
open(S+'/index.html','w').write(html)
print(stat, 'total ok',sum(a for a,b in stat.values()),'of',sum(b for a,b in stat.values()))
