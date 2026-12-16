#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter.py  (DLR 2026-12-15)
# Replace Malaga Live's 8 hero filter chips (Today / This weekend / This week /
# All genres / All areas / All dates / Free only / Venues) with a Dine-style
# scrolling CIRCLE-rail filter: tap circles for Today/weekend/week/Free/Venues,
# sheet circles (genres/areas/dates) that open a bottom sheet of option pills
# with per-option counts + Clear/Show, an always-visible mobile scroll bar, the
# whole strip pinned (sticky) above the results, and the blue hero ending right
# after the Christmas pill.
#
# It does NOT change the filter engine: the existing #genref / #cityf / #datef /
# #freeChip controls and the .chip[data-mode] date chips stay in the DOM (hidden
# inside .hchips); the circles just drive them + dispatch the same events, so
# HOME_JS is untouched. Anchor-based (no line numbers) + idempotent.
#
# Usage:  python3 patch_ml_filter.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-22s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-22s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1)
    print("OK   %s" % name)

# ---- 1) CSS: rail + circles + sheets + mobile bar (append after .hchips rule) ----
CSS_ANCHOR = ".hchips{display:flex;flex-wrap:wrap;gap:8px;align-items:center;}"
CSS_ADD = '''
/* ===== Circle filter rail + sheets (ported from Malaga Dine, DLR 2026-12-15) ===== */
.mlfilter{position:sticky;top:0;z-index:40;background:#f5f2eb;box-shadow:0 8px 12px -12px rgba(0,0,0,.3)}
.mlfin{display:flex;align-items:center;gap:14px;padding:12px 0 0}
.mlfilter .hsearch{margin:0;flex:none;width:min(340px,42vw)}
.mlfilter .hsearch .si{flex:none;width:100%;box-sizing:border-box;border:1px solid var(--line);background:#fff;color:var(--mut)}
.mlfilter .hchips{display:none!important}
.mlrow{flex:1;min-width:0;display:flex;gap:4px;overflow-x:scroll;padding:4px 2px 12px;scrollbar-width:thin;scrollbar-color:#c9c2b4 #eef0f2;scroll-behavior:smooth}
.mlrow::-webkit-scrollbar{height:9px}.mlrow::-webkit-scrollbar-track{background:#eef0f2;border-radius:5px}.mlrow::-webkit-scrollbar-thumb{background:#c9c2b4;border-radius:5px}
.mlcirc{flex:none;width:76px;display:flex;flex-direction:column;align-items:center;gap:6px;cursor:pointer;background:none;border:0;padding:2px 0;font-family:inherit;text-decoration:none}
.mlcirc .cc{width:54px;height:54px;border-radius:50%;border:1px solid var(--line);background:#fff;display:grid;place-items:center;transition:.12s;position:relative}
.mlcirc .cc svg{width:24px;height:24px;stroke:var(--coral);fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.mlcirc .cl{font-size:11px;font-weight:700;color:var(--navy);text-align:center;line-height:1.1;max-width:76px}
.mlcirc:hover .cc{border-color:var(--coral)}
.mlcirc.on .cc{background:var(--coral);border-color:var(--coral)}.mlcirc.on .cc svg{stroke:#fff}.mlcirc.on .cl{color:var(--coral)}
.mlcirc .cbadge{position:absolute;top:-4px;right:-4px;background:var(--sea);color:#fff;font-size:10px;font-weight:800;min-width:17px;height:17px;border-radius:9px;display:grid;place-items:center;padding:0 4px;border:2px solid var(--bg)}
.mlbar{display:none}
.mlscrim{position:fixed;inset:0;background:rgba(10,20,28,.45);z-index:9998;display:none}.mlscrim.show{display:block}
.mlsheet{position:fixed;left:0;right:0;bottom:0;max-width:720px;margin:0 auto;background:#fff;border-radius:18px 18px 0 0;z-index:9999;transform:translateY(100%);transition:transform .24s;max-height:82vh;display:none;flex-direction:column;box-shadow:0 -10px 40px rgba(0,0,0,.28)}
.mlsheet.show{display:flex;transform:translateY(0)}
.mlsheet-h{display:flex;align-items:center;justify-content:space-between;padding:16px 18px 4px}
.mlsheet-h h3{font-size:20px;margin:0;color:var(--navy);font-weight:800}
.mlsheet-x{background:none;border:0;font-size:26px;line-height:1;cursor:pointer;color:var(--mut);font-family:inherit}
.mlsheet-b{overflow-y:auto;padding:6px 14px}
.mlopts{display:flex;flex-wrap:wrap;gap:8px;padding:6px 4px 10px}
.mlopt{border:1px solid var(--line);background:#fff;border-radius:22px;padding:8px 13px;font-size:13.5px;font-weight:700;color:var(--navy);cursor:pointer;line-height:1.2;font-family:inherit}
.mlopt.sel{background:var(--coral);color:#fff;border-color:var(--coral)}
.mlopt .n{color:var(--mut);font-weight:700;margin-left:5px}.mlopt.sel .n{color:#fff}
.mlsheet-f{display:flex;gap:10px;padding:12px 16px;border-top:1px solid var(--line)}
.mlsheet-f button{flex:1;border-radius:12px;padding:12px;font-weight:800;font-family:inherit;cursor:pointer;font-size:14px}
.mlsclear{background:#fff;border:1px solid var(--line);color:var(--navy)}
.mlsshow{background:var(--coral);border:1px solid var(--coral);color:#fff}
@media(max-width:1000px){
 .mlfin{flex-wrap:wrap;gap:8px;padding:10px 0 0}
 .mlfilter .hsearch{width:100%;order:-1}
 .mlrow{scrollbar-width:none}.mlrow::-webkit-scrollbar{display:none;width:0;height:0}
 .mlbar{display:block;position:relative;width:100%;order:3;height:6px;margin:0 2px 10px;border-radius:6px;background:#e9ecef;overflow:hidden}
 .mlbar i{position:absolute;top:0;left:0;height:100%;width:25%;background:#c9c2b4;border-radius:6px}
}'''
piece("1-css", CSS_ANCHOR, CSS_ANCHOR + CSS_ADD, ".mlfilter{position:sticky")

# ---- 2) MOCK_TEMPLATE: move search+chips out of hero into a sticky .mlfilter strip,
#         end the hero after the Christmas pill (<!--HERO_PILL-->), add rail + sheets ----
MOCK_OLD = ('<div class="hsearch">\n'
'      <label class="si"><i class="ti ti-search"></i> Search act or venue…</label>\n'
'      <div class="hchips">\n'
'        <span class="chip chip-on">Today</span>\n'
'        <span class="chip chip-off">This weekend</span>\n'
'        <span class="chip chip-off">This week</span>\n'
'        <span class="chip chip-off"><i class="ti ti-music"></i> All genres <i class="ti ti-chevron-down"></i></span>\n'
'        <span class="chip chip-off"><i class="ti ti-map-pin"></i> All areas <i class="ti ti-chevron-down"></i></span>\n'
'        <span class="chip" style="background:#FAECE7;color:var(--coral);"><i class="ti ti-check"></i> Free only</span>\n'
'      </div>\n'
'    </div>\n'
'  </div>\n'
'</div>\n'
'\n'
'<div class="wrap">\n'
'  <div class="grid">')
MOCK_NEW = ('<!--HERO_PILL-->\n'
'  </div>\n'
'</div>\n'
'\n'
'<div class="mlfilter" id="mlFilter"><div class="wrap mlfin">\n'
'    <div class="hsearch">\n'
'      <label class="si"><i class="ti ti-search"></i> Search act or venue…</label>\n'
'      <div class="hchips">\n'
'        <span class="chip chip-on">Today</span>\n'
'        <span class="chip chip-off">This weekend</span>\n'
'        <span class="chip chip-off">This week</span>\n'
'        <span class="chip chip-off"><i class="ti ti-music"></i> All genres <i class="ti ti-chevron-down"></i></span>\n'
'        <span class="chip chip-off"><i class="ti ti-map-pin"></i> All areas <i class="ti ti-chevron-down"></i></span>\n'
'        <span class="chip" style="background:#FAECE7;color:var(--coral);"><i class="ti ti-check"></i> Free only</span>\n'
'      </div>\n'
'    </div>\n'
'    <div class="mlrow" id="mlRow"></div>\n'
'    <div class="mlbar" aria-hidden="true"><i></i></div>\n'
'</div></div>\n'
'<div class="mlscrim" id="mlScrim"></div>\n'
'<div class="mlsheet" id="genSheet"><div class="mlsheet-h"><h3 id="genSheetT">Genres</h3><button class="mlsheet-x" type="button" aria-label="Close">&times;</button></div><div class="mlsheet-b"><div class="mlopts" id="genOpts"></div></div><div class="mlsheet-f"><button type="button" class="mlsclear" id="genClear">Clear</button><button type="button" class="mlsshow" id="genShow">Show</button></div></div>\n'
'<div class="mlsheet" id="areaSheet"><div class="mlsheet-h"><h3 id="areaSheetT">Areas</h3><button class="mlsheet-x" type="button" aria-label="Close">&times;</button></div><div class="mlsheet-b"><div class="mlopts" id="areaOpts"></div></div><div class="mlsheet-f"><button type="button" class="mlsclear" id="areaClear">Clear</button><button type="button" class="mlsshow" id="areaShow">Show</button></div></div>\n'
'<div class="mlsheet" id="dateSheet"><div class="mlsheet-h"><h3 id="dateSheetT">Dates</h3><button class="mlsheet-x" type="button" aria-label="Close">&times;</button></div><div class="mlsheet-b"><div class="mlopts" id="dateOpts"></div></div><div class="mlsheet-f"><button type="button" class="mlsclear" id="dateClear">Clear</button><button type="button" class="mlsshow" id="dateShow">Show</button></div></div>\n'
'\n'
'<div class="wrap">\n'
'  <div class="grid">')
piece("2-markup", MOCK_OLD, MOCK_NEW, 'class="mlrow" id="mlRow"')

# ---- 3) home_page: Christmas pill now goes in the hero at <!--HERO_PILL--> ----
PILL_OLD = '''T=T.replace('<div class="hsearch">',('' if _bfh else _xmas_top(lang))+'<div class="hsearch">',1)'''
PILL_NEW = '''T=T.replace('<!--HERO_PILL-->',('' if _bfh else _xmas_top(lang)),1)'''
piece("3-pill", PILL_OLD, PILL_NEW, "T.replace('<!--HERO_PILL-->'")

# ---- 4) RAIL_JS constant (defined just before home_page) ----
RAIL_JS_SRC = '''RAIL_JS = """<script>
(function(){
function $(id){return document.getElementById(id);}
var row=$("mlRow"); if(!row) return;
var genref=$("genref"),cityf=$("cityf"),datef=$("datef"),freeChip=$("freeChip");
var vpill=document.querySelector(".mlfilter .vpill");
function chip(m){return document.querySelector('.mlfilter .chip[data-mode="'+m+'"]');}
var LANG=(document.documentElement.lang||"en");
var LBL={en:{clear:"Clear",show:"Show",genres:"Genres",areas:"Areas",dates:"Dates"},es:{clear:"Borrar",show:"Mostrar",genres:"Géneros",areas:"Zonas",dates:"Fechas"},de:{clear:"Löschen",show:"Anzeigen",genres:"Genres",areas:"Orte",dates:"Daten"},fr:{clear:"Effacer",show:"Afficher",genres:"Genres",areas:"Zones",dates:"Dates"},sv:{clear:"Rensa",show:"Visa",genres:"Genrer",areas:"Områden",dates:"Datum"},no:{clear:"Tøm",show:"Vis",genres:"Sjangere",areas:"Områder",dates:"Datoer"},da:{clear:"Ryd",show:"Vis",genres:"Genrer",areas:"Områder",dates:"Datoer"},fi:{clear:"Tyhjennä",show:"Näytä",genres:"Genret",areas:"Alueet",dates:"Päivät"}};
var T=LBL[LANG]||LBL.en;
var MON=window.__MON||["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"];
var allEv=[].slice.call(document.querySelectorAll(".ev"));
function _fold(x){return (x||"").toLowerCase().replace(/[áàâä]/g,"a").replace(/[éèêë]/g,"e").replace(/[íìîï]/g,"i").replace(/[óòôö]/g,"o").replace(/[úùûü]/g,"u").replace(/ñ/g,"n").replace(/ç/g,"c");}
function _slug(x){return _fold(x).replace(/[^a-z0-9]+/g,"-").replace(/^-+|-+$/g,"");}
var ICON={cal:'<rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M16 2.5v4M8 2.5v4M3 9.5h18"/>',calDot:'<rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M16 2.5v4M8 2.5v4M3 9.5h18"/><circle cx="12" cy="15" r="1.5" fill="currentColor" stroke="none"/>',calWk:'<rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M16 2.5v4M8 2.5v4M3 9.5h18M7 14h10"/>',music:'<circle cx="6.5" cy="17.5" r="2.5"/><circle cx="17.5" cy="15.5" r="2.5"/><path d="M9 17.5V6l11-2v11.5"/>',pin:'<path d="M12 21s-6.5-5-6.5-10.5A6.5 6.5 0 0 1 18.5 10.5C18.5 16 12 21 12 21z"/><circle cx="12" cy="10.3" r="2.4"/>',ticket:'<path d="M4 8.5A1.5 1.5 0 0 1 5.5 7h13A1.5 1.5 0 0 1 20 8.5a1.5 1.5 0 0 0 0 3 1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 11.5a1.5 1.5 0 0 0 0-3z"/><path d="M9 7v9.5"/>',venue:'<path d="M3.5 21h17M5.5 21V7l6.5-3.5L18.5 7v14M9.5 11h.01M14.5 11h.01M9.5 15h.01M14.5 15h.01"/>'};
function svg(p){return '<span class="cc"><svg viewBox="0 0 24 24">'+p+'</svg></span>';}
function mk(id,icon,label){var b=document.createElement("button");b.type="button";b.className="mlcirc";b.id="mlc-"+id;b.innerHTML=svg(icon)+'<span class="cl">'+label+'</span>';row.appendChild(b);return b;}
function txt(el,fb){return (el&&(el.textContent||"").trim())||fb;}
function clean(x){return (x||"").replace(/^[^0-9A-Za-zÀ-ſ]+/,"").trim();}
var lToday=txt(chip("today"),"Today"),lWknd=txt(chip("weekend"),"This weekend"),lWeek=txt(chip("week"),"This week");
var lFree=clean(txt(freeChip,"Free")),lVen=clean(txt(vpill,"Venues"));
function openSheet(id){var s=$(id),sc=$("mlScrim");if(s)s.classList.add("show");if(sc)sc.classList.add("show");}
function closeSheets(){var l=document.querySelectorAll(".mlsheet");for(var i=0;i<l.length;i++)l[i].classList.remove("show");var sc=$("mlScrim");if(sc)sc.classList.remove("show");}
function dcirc(id,m,label,icon){var b=mk(id,icon,label);b.addEventListener("click",function(){var c=chip(m);if(c)c.click();sync();});}
dcirc("today","today",lToday,ICON.calDot);dcirc("weekend","weekend",lWknd,ICON.cal);dcirc("week","week",lWeek,ICON.calWk);
var cGen=mk("gen",ICON.music,T.genres);cGen.addEventListener("click",function(){openSheet("genSheet");});
var cArea=mk("area",ICON.pin,T.areas);cArea.addEventListener("click",function(){openSheet("areaSheet");});
var cDate=mk("date",ICON.cal,T.dates);cDate.addEventListener("click",function(){openSheet("dateSheet");});
var freeState=false;var cFree=mk("free",ICON.ticket,lFree);cFree.addEventListener("click",function(){if(freeChip)freeChip.click();freeState=!freeState;sync();});
if(vpill){var a=document.createElement("a");a.className="mlcirc";a.href=vpill.getAttribute("href")||"#";a.innerHTML=svg(ICON.venue)+'<span class="cl">'+lVen+'</span>';row.appendChild(a);}
function setT(id,t){var e=$(id);if(e)e.textContent=t;}
setT("genSheetT",T.genres);setT("areaSheetT",T.areas);setT("dateSheetT",T.dates);
["genClear","areaClear","dateClear"].forEach(function(id){setT(id,T.clear);});
["genShow","areaShow","dateShow"].forEach(function(id){setT(id,T.show);});
var sc=$("mlScrim");if(sc)sc.addEventListener("click",closeSheets);
document.querySelectorAll(".mlsheet-x,.mlsshow").forEach(function(x){x.addEventListener("click",closeSheets);});
document.addEventListener("keydown",function(e){if(e.key==="Escape")closeSheets();});
function fillGen(){var box=$("genOpts");if(!box||!genref)return;var h="";for(var i=0;i<genref.options.length;i++){var o=genref.options[i];if(!o.value)continue;var n=0;allEv.forEach(function(el){if((el.getAttribute("data-genre")||"")===o.value)n++;});if(!n)continue;var sel=genref.value===o.value;h+='<button type="button" class="mlopt'+(sel?" sel":"")+'" data-v="'+o.value+'">'+o.text+'<span class="n">'+n+'</span></button>';}box.innerHTML=h;box.querySelectorAll(".mlopt").forEach(function(b){b.onclick=function(){var v=b.getAttribute("data-v");genref.value=(genref.value===v?"":v);genref.dispatchEvent(new Event("change",{bubbles:true}));fillGen();sync();};});}
function fillArea(){var box=$("areaOpts");if(!box||!cityf)return;var h="";for(var i=0;i<cityf.options.length;i++){var o=cityf.options[i];if(!o.value||o.value==="__townhall__")continue;var ms=o.value.split(",").map(_slug);var n=0;allEv.forEach(function(el){var cs=_slug(el.getAttribute("data-city")||"");for(var j=0;j<ms.length;j++){var m=ms[j];if(m&&cs.indexOf(m)>=0&&!(m==="malaga"&&cs.indexOf("velez")>=0)){n++;break;}}});if(!n)continue;var sel=cityf.value===o.value;h+='<button type="button" class="mlopt'+(sel?" sel":"")+'" data-v="'+o.value.replace(/"/g,"&quot;")+'">'+o.text+'<span class="n">'+n+'</span></button>';}box.innerHTML=h;box.querySelectorAll(".mlopt").forEach(function(b){b.onclick=function(){var v=b.getAttribute("data-v");cityf.value=(cityf.value===v?"":v);cityf.dispatchEvent(new Event("change",{bubbles:true}));fillArea();sync();};});}
function fillDate(){var box=$("dateOpts");if(!box||!datef)return;var t=new Date();var today=t.getFullYear()+"-"+("0"+(t.getMonth()+1)).slice(-2)+"-"+("0"+t.getDate()).slice(-2);var m={};allEv.forEach(function(el){var d=el.getAttribute("data-date")||"";if(d&&d>=today)m[d]=(m[d]||0)+1;});var ks=Object.keys(m).sort();var h="";ks.forEach(function(d){var p=d.split("-");var lab=String(+p[2])+" "+(MON[+p[1]-1]||"");var sel=datef.value===d;h+='<button type="button" class="mlopt'+(sel?" sel":"")+'" data-v="'+d+'">'+lab+'<span class="n">'+m[d]+'</span></button>';});box.innerHTML=h;box.querySelectorAll(".mlopt").forEach(function(b){b.onclick=function(){var v=b.getAttribute("data-v");datef.value=(datef.value===v?"":v);datef.dispatchEvent(new Event("change",{bubbles:true}));fillDate();sync();};});}
function bindClear(id,fn){var e=$(id);if(e)e.addEventListener("click",fn);}
bindClear("genClear",function(){if(genref){genref.value="";genref.dispatchEvent(new Event("change",{bubbles:true}));}fillGen();sync();});
bindClear("areaClear",function(){if(cityf){cityf.value="";cityf.dispatchEvent(new Event("change",{bubbles:true}));}fillArea();sync();});
bindClear("dateClear",function(){if(datef){datef.value="";datef.dispatchEvent(new Event("change",{bubbles:true}));}fillDate();sync();});
function badge(id,on){var c=$("mlc-"+id);if(!c)return;var cc=c.querySelector(".cc");var old=cc.querySelector(".cbadge");if(old)old.remove();c.classList.toggle("on",!!on);if(on){var sp=document.createElement("span");sp.className="cbadge";sp.textContent="1";cc.appendChild(sp);}}
function onState(id,m){var c=chip(m);var e=$("mlc-"+id);if(e)e.classList.toggle("on",!!(c&&c.classList.contains("chip-on")));}
function sync(){onState("today","today");onState("weekend","weekend");onState("week","week");badge("gen",genref&&genref.value);badge("area",cityf&&cityf.value);badge("date",datef&&datef.value);var f=$("mlc-free");if(f)f.classList.toggle("on",!!freeState);}
if(genref)genref.addEventListener("change",function(){fillGen();sync();});
if(cityf)cityf.addEventListener("change",function(){fillArea();sync();});
if(datef)datef.addEventListener("change",function(){fillDate();sync();});
fillGen();fillArea();fillDate();sync();
function stick(){var hd=document.querySelector("header"),mf=$("mlFilter");if(hd&&mf)mf.style.top=Math.round(hd.getBoundingClientRect().height)+"px";}
stick();window.addEventListener("resize",stick);window.addEventListener("load",stick);
(function(){var bar=document.querySelector(".mlbar");if(!bar)return;var th=bar.querySelector("i");function upd(){var sw=row.scrollWidth,cw=row.clientWidth;if(sw<=cw+2){th.style.width="100%";th.style.left="0";return;}var w=Math.max(cw/sw*100,14),ml=100-w;th.style.width=w+"%";th.style.left=((row.scrollLeft/(sw-cw))*ml)+"%";}row.addEventListener("scroll",upd,{passive:true});window.addEventListener("resize",upd);setTimeout(upd,0);setTimeout(upd,500);})();
})();
</script>"""
'''
HP_ANCHOR = "def home_page(lang,order,groups,cities,genres,n,featured,disco='',seo=None):"
piece("4-railjs", HP_ANCHOR, RAIL_JS_SRC + "\n" + HP_ANCHOR, "RAIL_JS = \"\"\"<script>\n(function(){")

# ---- 5) emit RAIL_JS right after HOME_JS in the home_page output ----
EMIT_OLD = "+HOME_JS+'<script>'+JS_SPECIAL+"
EMIT_NEW = "+HOME_JS+RAIL_JS+'<script>'+JS_SPECIAL+"
piece("5-emit", EMIT_OLD, EMIT_NEW, "+HOME_JS+RAIL_JS+")

# ---- 6) MLTV eyebrow -> "FANS FROM 100+ COUNTRIES — Showcase your video" (CTA = link) ----
import re
_TAG_NEW = 'TV_TAG={"en":"Fans from 100+ countries","es":"Fans de más de 100 países","de":"Fans aus über 100 Ländern","fr":"Des fans de plus de 100 pays","sv":"Fans i över 100 länder","no":"Fans i over 100 land","da":"Fans i over 100 lande","fi":"Faneja yli 100 maasta"}'
_CTA_NEW = 'TV_CTA={"en":"Showcase your video","es":"Muestra tu vídeo","de":"Zeig dein Video","fr":"Présentez votre clip","sv":"Visa din video","no":"Vis videoen din","da":"Vis din video","fi":"Esittele videosi"}'
if '"en":"Showcase your video"' in s:
    print("OK   6-mltv                 (already applied)")
else:
    _s2 = re.sub(r'TV_TAG=\{[^\n]*\}', _TAG_NEW, s, count=1)
    _s2 = re.sub(r'TV_CTA=\{[^\n]*\}', _CTA_NEW, _s2, count=1)
    if _s2 == s:
        print("FAIL 6-mltv                 (TV_TAG/TV_CTA line not found)"); fail.append("6-mltv")
    else:
        s = _s2; print("OK   6-mltv")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail)))
    sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nAll pieces applied -> wrote", P)
