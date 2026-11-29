# patch_site_v2.py : sharp zoom viewer, full region maps in the viewer, English button, WhatsApp logo
import re
P='/home/claude/eng/site_template.html'
s=open('/tmp/site_template_v1.html').read()
def R(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:80]); s=s.replace(a,b)

# ---------- CSS
R(".vw canvas{position:absolute;left:0;top:0;transform-origin:0 0;user-select:none}",
  ".vw canvas{position:absolute;left:0;top:0;transform-origin:0 0;user-select:none}\n.vw #hq{width:100%;height:100%;transform:none;pointer-events:none;visibility:hidden}")
R(".rmaps img{",".rmaps{cursor:zoom-in}\n.rmaps img{")
R(".cnt{position:absolute;bottom:10px;left:10px;",
  ".mapv{position:absolute;top:10px;left:10px;display:flex;align-items:center;gap:6px;font-family:inherit;font-size:13px;font-weight:800;color:#1340B8;background:#fff;border:1.5px solid #C9D4E6;border-radius:10px;padding:6px 12px;min-height:40px;cursor:pointer;box-shadow:0 2px 6px rgba(16,40,90,.12)}\n"
  ".lang{font-family:inherit;font-size:14px;font-weight:800;color:#1340B8;background:#fff;border:0;border-radius:999px;min-width:44px;min-height:36px;padding:0 12px;cursor:pointer;box-shadow:0 1px 4px rgba(0,20,80,.25)}\n"
  ".hdr{display:flex;align-items:center;gap:8px}\n"
  ".cnt{position:absolute;bottom:10px;left:10px;")
R(".btn.wa{border-color:#1FB57A;color:#0B7356}",".btn.wa{border-color:#25D366;color:#0B7356}\n.btn.wa svg{color:#25D366}")
# english layout: the page flips to left-to-right
R("@media (max-width:640px){",
  "html[dir=ltr] .inp input{padding:11px 40px 11px 14px}html[dir=ltr] .inp svg{left:auto;right:13px}html[dir=ltr] .fname{text-align:left}html[dir=ltr] .reg .muted{text-align:left}html[dir=ltr] .cnt,html[dir=ltr] .zm{left:auto;right:12px}html[dir=ltr] .mapv{left:auto;right:10px}html[dir=ltr] .stripe{transform:scaleX(-1)}\n@media (max-width:640px){")

# ---------- HTML (texts get data-t keys)
R('<span class="upd" id="upd"></span>','<span class="hdr"><span class="upd" id="upd"></span><button type="button" class="lang" id="lang" aria-label="English">EN</button></span>')
R('<h1 class="ttl">مغذيات الشبكة الهوائية</h1>','<h1 class="ttl" data-t="title">مغذيات الشبكة الهوائية</h1>')
R('<span class="sub">شبكات 33 و 13.8 ك.ف — القصيم</span>','<span class="sub" data-t="sub">شبكات 33 و 13.8 ك.ف — القصيم</span>')
R('<h2 class="h2">المنطقة</h2>','<h2 class="h2" data-t="region">المنطقة</h2>')
R('<div class="rmaps"><img id="map" alt=""><div class="cnt" id="cnt"></div></div>',
  '<div class="rmaps" id="rmaps"><img id="map" alt=""><button type="button" class="mapv" id="mapv"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/><path d="M11 8v6M8 11h6"/></svg><span data-t="mapview">معاينة مخطط المنطقة</span></button><div class="cnt" id="cnt"></div></div>')
R('<h2 class="h2">المغذي</h2>','<h2 class="h2" data-t="feeder">المغذي</h2>')
R('<input id="q" placeholder="اكتب اسم المغذي"','<input id="q" data-tp="ph" placeholder="اكتب اسم المغذي"')
R('</svg>سحب المغذي</button>','</svg><span data-t="pull">سحب المغذي</span></button>')
R('<p class="note">في 13.8 ك.ف اسم المغذي يتكرر بين المحطات، اختر المحطة من القائمة.</p>','<p class="note" data-t="note">في 13.8 ك.ف اسم المغذي يتكرر بين المحطات، اختر المحطة من القائمة.</p>')
R('<span class="muted" id="fm">اختر المنطقة واكتب اسم المغذي</span>','<span class="muted" id="fm" data-t="pick">اختر المنطقة واكتب اسم المغذي</span>')
R('</svg>معاينة</button>','</svg><span data-t="view">معاينة</span></button>')
WA='<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52s.198-.298.298-.497c.099-.198.05-.371-.025-.52s-.669-1.612-.916-2.207c-.242-.579-.487-.5-.669-.51a13 13 0 0 0-.57-.01c-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074s2.096 3.2 5.077 4.487c.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413s.248-1.289.173-1.413c-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.82 9.82 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.82 11.82 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.9 11.9 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.82 11.82 0 0 0-3.48-8.413"/></svg>'
s=re.sub(r'(<a class="btn wa" id="bWa"[^>]*>)<svg.*?</svg>واتساب</a>',lambda m:m.group(1)+WA+'<span data-t="wa">واتساب</span></a>',s,flags=re.S)
assert 'data-t="wa"' in s
R('</svg>إيميل</a>','</svg><span data-t="mail">إيميل</span></a>')
R('<h2 class="h2">ملفات الشبكة</h2>','<h2 class="h2" data-t="files">ملفات الشبكة</h2>')
R('<button type="button" id="ovx">إغلاق</button>','<button type="button" id="ovx" data-t="close">إغلاق</button>')
R('<canvas id="cv"></canvas><div class="ld" id="ld">جاري فتح المخطط…</div>','<canvas id="cv"></canvas><canvas id="hq"></canvas><div class="ld" id="ld">جاري فتح المخطط…</div>')

# ---------- JS: language
R('let reg="بريدة",vol="33",cur=null;','''let reg="بريدة",vol="33",cur=null,LANG="ar";
try{if(localStorage.getItem("lang")==="en")LANG="en";}catch(_){}
const RN={"بريدة":"Buraydah","عنيزة":"Unaizah","المذنب":"Al-Mithnab","القبة":"Al-Qubbah"};
const TX={ar:{title:"مغذيات الشبكة الهوائية",sub:"شبكات 33 و 13.8 ك.ف — القصيم",region:"المنطقة",mapview:"معاينة مخطط المنطقة",feeder:"المغذي",ph:"اكتب اسم المغذي",pull:"سحب المغذي",
 note:"في 13.8 ك.ف اسم المغذي يتكرر بين المحطات، اختر المحطة من القائمة.",pick:"اختر المنطقة واكتب اسم المغذي",view:"معاينة",wa:"واتساب",mail:"إيميل",files:"ملفات الشبكة",close:"إغلاق",
 upd:"تحديث",kv:"ك.ف",avail:n=>`<b>${n[0]}</b> مغذي متوفر من ${n[1]}`,st:"محطة",na:"غير متوفر",nf:"غير موجود",naNow:"غير متوفر حالياً",ok:"متوفر",
 notFound:(r,v)=>"ما لقينا مغذي بهالاسم في "+r+" "+v+" ك.ف",noNet:"هذا المغذي ما له شبكة في الملف، أو ما نجح في الفحص، فما يطلع له مخطط.",
 dup:"الاسم موجود في أكثر من محطة. اختر المحطة من القائمة.",share:"مخطط المغذي",opening:"جاري فتح المخطط…",fail:"ما قدرنا نفتح المخطط هنا. افتحه من زر PDF.",mapT:(r,v)=>"مخطط شبكة "+r+" "+v+" ك.ف",lang:"EN",langL:"English"},
 en:{title:"Overhead Network Feeders",sub:"33 & 13.8 kV networks — Qassim",region:"Region",mapview:"View region map",feeder:"Feeder",ph:"Type the feeder name",pull:"Get feeder",
 note:"In 13.8 kV a feeder name repeats between stations, pick the station from the list.",pick:"Pick the region and type the feeder name",view:"Preview",wa:"WhatsApp",mail:"Email",files:"Network files",close:"Close",
 upd:"Updated",kv:"kV",avail:n=>`<b>${n[0]}</b> of ${n[1]} feeders available`,st:"Station",na:"not available",nf:"Not found",naNow:"Not available",ok:"Available",
 notFound:(r,v)=>"No feeder with this name in "+r+" "+v+" kV",noNet:"This feeder has no network in the file, or it did not pass the check, so it has no drawing.",
 dup:"This name is in more than one station. Pick the station from the list.",share:"Feeder drawing",opening:"Opening the drawing…",fail:"Could not open the drawing here. Open it with the PDF button.",mapT:(r,v)=>r+" "+v+" kV network",lang:"ع",langL:"العربية"}};
const T=k=>TX[LANG][k];
const RG=r=>LANG==="en"?(RN[r]||r):r;
function setLang(){
  document.documentElement.lang=LANG;document.documentElement.dir=LANG==="en"?"ltr":"rtl";document.title=T("title");
  document.querySelectorAll("[data-t]").forEach(x=>{x.textContent=T(x.dataset.t);});
  $("#q").placeholder=T("ph");$("#q").setAttribute("aria-label",T("ph"));
  const lb=$("#lang");lb.textContent=T("lang");lb.setAttribute("aria-label",T("langL"));lb.lang=LANG==="en"?"ar":"en";
  $("#upd").innerHTML=T("upd")+" <span dir=\\"ltr\\">"+esc(MONTH)+"</span>";
  $("#files").innerHTML=FILES.map(f=>`<div class="reg"><div class="rico">${ico}</div><div><b>${esc(RG(f[0]))}</b><span class="muted">${esc(f[1])}</span></div></div>`).join("");
}''')
R('$("#upd").innerHTML="تحديث <span dir=\\"ltr\\">"+esc(MONTH)+"</span>";\n','')
R('$("#files").innerHTML=FILES.map(f=>`<div class="reg"><div class="rico">${ico}</div><div><b>${esc(f[0])}</b><span class="muted">${esc(f[1])}</span></div></div>`).join("");\n','')
R('data-r="${esc(r)}" aria-pressed="${r===reg}">${esc(r)}</button>','data-r="${esc(r)}" aria-pressed="${r===reg}">${esc(RG(r))}</button>')
R('$("#cnt").innerHTML=`<b>${ok}</b> مغذي متوفر من ${n.length}`;','$("#cnt").innerHTML=T("avail")([ok,n.length]);')
R('m.alt="مخطط شبكة "+reg+" "+vol+" ك.ف";','m.alt=T("mapT")(RG(reg),vol);')
R('<span>محطة ${esc(d[3])}${d[5]?" "+esc(d[5]):""}${d[4]?"":" · غير متوفر"}</span>','<span>${T("st")} ${esc(d[3])}${d[5]?" "+esc(d[5]):""}${d[4]?"":" · "+T("na")}</span>')
R('msg("الاسم موجود في أكثر من محطة. اختر المحطة من القائمة.");','msg(T("dup"));')
R('fm.textContent="ما لقينا مغذي بهالاسم في "+reg+" "+vol+" ك.ف";fs.className="st no";fs.textContent="غير موجود";',
  'fm.textContent=T("notFound")(RG(reg),vol);fs.className="st no";fs.textContent=T("nf");')
R('fm.textContent=d[0]+" · "+d[1]+" ك.ف · محطة "+d[3]+(d[5]?" "+d[5]:"");','fm.textContent=RG(d[0])+" · "+d[1]+" "+T("kv")+" · "+T("st")+" "+d[3]+(d[5]?" "+d[5]:"");')
R('fs.className="st no";fs.textContent="غير متوفر حالياً";msg("هذا المغذي ما له شبكة في الملف، أو ما نجح في الفحص، فما يطلع له مخطط.");',
  'fs.className="st no";fs.textContent=T("naNow");msg(T("noNet"));')
R('fs.className="st ok";fs.textContent="متوفر";','fs.className="st ok";fs.textContent=T("ok");')
R('const txt=encodeURIComponent("مخطط المغذي "+d[2]+" — محطة "+d[3]+" ("+d[0]+" "+d[1]+" ك.ف)\\n"+abs);',
  'const txt=encodeURIComponent(T("share")+" "+d[2]+" — "+T("st")+" "+d[3]+" ("+RG(d[0])+" "+d[1]+" "+T("kv")+")\\n"+abs);')
R('mailto:?subject="+encodeURIComponent("مخطط المغذي "+d[2])','mailto:?subject="+encodeURIComponent(T("share")+" "+d[2])')
R('function show(d,raw){\n  cur=null;','function show(d,raw){\n  cur=null;LAST=[d,raw];')

# ---------- JS: viewer with sharp re-render of the visible part
i0=s.index('const ov=$("#ov")'); i1=s.index('$("#bView").addEventListener')
s=s[:i0]+'''const ov=$("#ov"),vw=$("#vw"),cv=$("#cv"),hq=$("#hq");let s=1,x=0,y=0,fit=1,CW=0,CH=0,job=0,PG=null,K=1,hjob=0,htask=null,htm=0;const pts=new Map();let last=null,d0=0,s0=1;
const apply=()=>{cv.style.transform=`translate(${x}px,${y}px) scale(${s})`;hq.style.visibility="hidden";if(htask){try{htask.cancel();}catch(_){}htask=null;}clearTimeout(htm);htm=setTimeout(sharp,160);};
// when zoomed in, draw only the visible part again at full sharpness (the PDF stays vector)
async function sharp(){
  if(!PG||ov.hidden)return;const dpr=Math.min(window.devicePixelRatio||1,2);if(s*dpr<=1.05)return;
  const W=vw.clientWidth,H=vw.clientHeight,my=++hjob;
  const tmp=document.createElement("canvas");tmp.width=Math.round(W*dpr);tmp.height=Math.round(H*dpr);
  const c=tmp.getContext("2d");c.fillStyle="#fff";c.fillRect(0,0,tmp.width,tmp.height);
  const vp=PG.getViewport({scale:K*s*dpr,offsetX:x*dpr,offsetY:y*dpr});
  htask=PG.render({canvasContext:c,viewport:vp});
  try{await htask.promise;}catch(_){return;}
  if(my!==hjob)return;htask=null;
  hq.width=tmp.width;hq.height=tmp.height;hq.getContext("2d").drawImage(tmp,0,0);hq.style.visibility="visible";
}
const reset=()=>{if(!CW)return;const W=vw.clientWidth,H=vw.clientHeight;fit=Math.min(W/CW,H/CH);s=fit;x=(W-CW*s)/2;y=(H-CH*s)/2;apply();};
const zoomAt=(f,cx,cy)=>{const ns=Math.min(Math.max(s*f,fit*.8),fit*80);x=cx-(cx-x)*ns/s;y=cy-(cy-y)*ns/s;s=ns;apply();};
new ResizeObserver(reset).observe(vw);
async function render(url){
  const my=++job;PG=null;$("#ld").textContent=T("opening");$("#ld").hidden=false;cv.style.visibility="hidden";hq.style.visibility="hidden";
  try{
    const pdf=await pdfjsLib.getDocument({url,disableFontFace:true}).promise;const pg=await pdf.getPage(1);
    const v0=pg.getViewport({scale:1});const k=Math.min(3800/Math.max(v0.width,v0.height),(innerWidth<700?2.6:4));
    const vp=pg.getViewport({scale:k});cv.width=Math.floor(vp.width);cv.height=Math.floor(vp.height);CW=cv.width;CH=cv.height;
    const ctx=cv.getContext("2d");ctx.fillStyle="#fff";ctx.fillRect(0,0,CW,CH);
    await pg.render({canvasContext:ctx,viewport:vp}).promise;
    if(my!==job)return;PG=pg;K=k;reset();cv.style.visibility="visible";$("#ld").hidden=true;
    if(G&&!RM)G.from(cv,{opacity:0,duration:.35});
  }catch(err){if(my===job)$("#ld").textContent=T("fail");}
}
function openView(url,name){$("#ovt").textContent=name;$("#ovp").href=url;ov.hidden=false;
  if(cv.dataset.u!==url){cv.dataset.u=url;render(url);}else reset();
  if(G&&!RM)G.from(vw,{scale:.96,opacity:0,duration:.3});$("#ovx").focus();}
$("#bView").addEventListener("click",()=>{if(cur)openView(cur.url,cur.name);});
const mapOpen=()=>{const code=MAPS[reg+"|"+vol];if(code)openView("maps/"+code+".pdf",RG(reg)+" "+vol+" kV");};
$("#rmaps").addEventListener("click",mapOpen);
'''+s[s.index('const close=()=>'):]
R('const close=()=>{ov.hidden=true;$("#bView").focus();};','const close=()=>{ov.hidden=true;hq.style.visibility="hidden";};')
R('draw(false);\nif(G&&!RM){','''let LAST=null;
$("#lang").addEventListener("click",()=>{LANG=LANG==="en"?"ar":"en";try{localStorage.setItem("lang",LANG);}catch(_){}setLang();draw(false);if(LAST)show(LAST[0],LAST[1]);
  if(G&&!RM)G.fromTo("main .card",{opacity:.3,y:6},{opacity:1,y:0,duration:.35,stagger:.05});});
setLang();
draw(false);
if(G&&!RM){''')
open(P,'w').write(s); print('ok',len(s))
