#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter3.py  (DLR 2026-12-15) -- round-3 fixes to the ML circle rail
#  1  "Free only" circle label -> "Free" (localised, 8 langs)
#  2  Add Folk & Country + Reggae to the genre list (so the sheet counts reconcile
#     to the stated total) -- WITHOUT touching GENRE_ORDER (no reclassification)
#  3  Christmas concerts = an in-page TOGGLE FILTER like Today/This weekend
#     (data-xmas on events + xmasOn engine state + circle toggles/highlights/lands,
#      and un-selects on a second click) instead of a link to a separate page
#  4  Clean landings for hash pages (#tickets / #venues on venue + christmas +
#     deep-link pages): measured offset = header + sticky strip, not a fixed guess
#  5  Venues circle toggles: on the venues page it goes back to the events list
#     (/<lang>/#tickets, landed cleanly); on event-less pages every circle escapes home
#  6  Dates sheet de-cluttered: date pills grouped under month headers
# Anchor-based + idempotent. Refuses to write if any anchor is missing.
# Usage:  python3 patch_ml_filter3.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-24s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-24s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1)
    print("OK   %s" % name)

# 1) Free label -------------------------------------------------------------
piece("1-free-label",
      'var lFree=clean(txt(freeChip,"Free")),lVen=clean(txt(vpill,"Venues"));',
      'var _FREE={en:"Free",es:"Gratis",de:"Gratis",fr:"Gratuit",sv:"Gratis",no:"Gratis",da:"Gratis",fi:"Ilmainen"};var lFree=(_FREE[LANG]||"Free"),lVen=clean(txt(vpill,"Venues"));',
      'var _FREE={en:"Free"')

# 2a) include present genres that aren't in GENRE_ORDER (folk-&-country, reggae) -
piece("2a-genres-list",
      'genres=[g for g in GENRE_ORDER if g in present]',
      'genres=[g for g in GENRE_ORDER if g in present]+[g for g in sorted(present) if g not in GENRE_ORDER]',
      'if g not in GENRE_ORDER]')

# 2b) labels for the two added genres ---------------------------------------
piece("2b-genre-labels",
      ' "mixed":{"en":"Mixed","es":"Mixto","de":"Gemischt","fr":"Mixte","sv":"Blandat","no":"Blandet","da":"Blandet","fi":"Sekalainen"},',
      ' "mixed":{"en":"Mixed","es":"Mixto","de":"Gemischt","fr":"Mixte","sv":"Blandat","no":"Blandet","da":"Blandet","fi":"Sekalainen"},\n "folk-&-country":{"en":"Folk & Country","es":"Folk y country","de":"Folk & Country","fr":"Folk & country","sv":"Folk & country","no":"Folk & country","da":"Folk & country","fi":"Folk & country"},\n "reggae":{"en":"Reggae","es":"Reggae","de":"Reggae","fr":"Reggae","sv":"Reggae","no":"Reggae","da":"Reggae","fi":"Reggae"},',
      '"folk-&-country":{"en":"Folk & Country"')

# 3a) tag Christmas events with data-xmas -----------------------------------
piece("3a-data-xmas",
      '''+(' data-townhall="1"' if (_muni or _th_tag(e)) else '')+' data-search="'+srch+'">''',
      '''+(' data-townhall="1"' if (_muni or _th_tag(e)) else '')+(' data-xmas="1"' if _xmas_pred(e) else '')+' data-search="'+srch+'">''',
      '''data-xmas="1"' if _xmas_pred(e)''')

# 3b) engine state ----------------------------------------------------------
piece("3b-xmas-state",
      "var dateMode='', freeOn=false, expanded=false, fArea=null, thOn=false;",
      "var dateMode='', freeOn=false, expanded=false, fArea=null, thOn=false, xmasOn=false;",
      "thOn=false, xmasOn=false;")

# 3c) matches() honours xmasOn ----------------------------------------------
piece("3c-xmas-match",
      "if(thOn&&(el.getAttribute('data-townhall')||'')!=='1')return false;",
      "if(thOn&&(el.getAttribute('data-townhall')||'')!=='1')return false;\n  if(xmasOn&&(el.getAttribute('data-xmas')||'')!=='1')return false;",
      "if(xmasOn&&(el.getAttribute('data-xmas')")

# 3d) anyFilter + expose a toggle the rail can call -------------------------
piece("3d-xmas-expose",
      "function anyFilter(){return !!((searchf&&searchf.value.trim())||(genref&&genref.value)||(cityf&&cityf.value)||(datef&&datef.value)||freeOn||dateMode||thOn||(fArea&&fArea.length));}",
      "function anyFilter(){return !!((searchf&&searchf.value.trim())||(genref&&genref.value)||(cityf&&cityf.value)||(datef&&datef.value)||freeOn||dateMode||thOn||xmasOn||(fArea&&fArea.length));}\nwindow.__mlXmasState=function(){return xmasOn;};window.__mlXmas=function(v){xmasOn=(v===undefined?!xmasOn:!!v);apply();if(xmasOn){_evScroll();}return xmasOn;};",
      "window.__mlXmas=function(v)")

# 3e) reset xmasOn on "load all" ---------------------------------------------
piece("3e-xmas-reset",
      "if(lb)lb.addEventListener('click',function(){dateMode='';freeOn=false;expanded=true;",
      "if(lb)lb.addEventListener('click',function(){dateMode='';freeOn=false;xmasOn=false;expanded=true;",
      "freeOn=false;xmasOn=false;expanded=true;")

# 3f) rail: EVLESS/ONVEN flags + Christmas circle toggle wiring --------------
piece("3f-xmas-wire",
      'var allEv=[].slice.call(document.querySelectorAll(".ev"));',
      'var allEv=[].slice.call(document.querySelectorAll(".ev"));'
      'var EVLESS=(allEv.length===0);var ONVEN=/\\/venues(\\/|$)/.test(location.pathname);'
      '(function(){var xc=document.querySelector("#mlRow .mlxmas");if(!xc)return;'
      'if(EVLESS){xc.setAttribute("href","/"+LANG+"/");return;}'
      'if(typeof window.__mlXmas==="function"){xc.addEventListener("click",function(e){e.preventDefault();'
      'var on=window.__mlXmas();xc.classList.toggle("on",on);var cc=xc.querySelector(".ccx");if(cc){var b=cc.querySelector(".cbadge");'
      'if(on&&!b){b=document.createElement("span");b.className="cbadge";b.textContent="1";cc.appendChild(b);}else if(!on&&b){b.remove();}}});}})();',
      'var EVLESS=(allEv.length===0);')

# 3g) date circles escape home on event-less pages --------------------------
piece("3g-dcirc-evless",
      'function dcirc(id,m,label,icon){var b=mk(id,icon,label);b.addEventListener("click",function(){var c=chip(m);if(c)c.click();sync();});}',
      'function dcirc(id,m,label,icon){var b=mk(id,icon,label);b.addEventListener("click",function(){if(EVLESS){location.href="/"+LANG+"/";return;}var c=chip(m);if(c)c.click();sync();});}',
      'function(){if(EVLESS){location.href="/"+LANG+"/";return;}var c=chip(m)')

# 3h) genre/area/date circles escape home on event-less pages ---------------
piece("3h-gen-evless",
      'cGen.addEventListener("click",function(){openSheet("genSheet");});',
      'cGen.addEventListener("click",function(){if(EVLESS){location.href="/"+LANG+"/";return;}openSheet("genSheet");});',
      '{if(EVLESS){location.href="/"+LANG+"/";return;}openSheet("genSheet")')
piece("3h-area-evless",
      'cArea.addEventListener("click",function(){openSheet("areaSheet");});',
      'cArea.addEventListener("click",function(){if(EVLESS){location.href="/"+LANG+"/";return;}openSheet("areaSheet");});',
      '{if(EVLESS){location.href="/"+LANG+"/";return;}openSheet("areaSheet")')
piece("3h-date-evless",
      'cDate.addEventListener("click",function(){openSheet("dateSheet");});',
      'cDate.addEventListener("click",function(){if(EVLESS){location.href="/"+LANG+"/";return;}openSheet("dateSheet");});',
      '{if(EVLESS){location.href="/"+LANG+"/";return;}openSheet("dateSheet")')

# 3i) Free circle escape home on event-less pages ---------------------------
piece("3i-free-evless",
      'var freeState=false;var cFree=mk("free",ICON.euroNo,lFree);cFree.addEventListener("click",function(){if(freeChip)freeChip.click();freeState=!freeState;sync();});',
      'var freeState=false;var cFree=mk("free",ICON.euroNo,lFree);cFree.addEventListener("click",function(){if(EVLESS){location.href="/"+LANG+"/";return;}if(freeChip)freeChip.click();freeState=!freeState;sync();});',
      'function(){if(EVLESS){location.href="/"+LANG+"/";return;}if(freeChip)freeChip.click()')

# 3j) Venues circle toggles back to events when already on the venues page ---
piece("3j-venues-toggle",
      'if(vpill){var a=document.createElement("a");a.className="mlcirc";a.href=vpill.getAttribute("href")||"#";a.innerHTML=svg(ICON.venue)+\'<span class="cl">\'+lVen+\'</span>\';row.appendChild(a);}',
      'if(vpill){var a=document.createElement("a");a.className="mlcirc";a.href=(ONVEN?("/"+LANG+"/#tickets"):(vpill.getAttribute("href")||"#"));a.innerHTML=svg(ICON.venue)+\'<span class="cl">\'+lVen+\'</span>\';row.appendChild(a);}',
      'a.href=(ONVEN?("/"+LANG+"/#tickets")')

# 4) measured clean landing for any hash target (venue/christmas/deep-link) --
piece("4-hash-land",
      'setTimeout(upd,0);setTimeout(upd,500);})();',
      'setTimeout(upd,0);setTimeout(upd,500);})();'
      '(function(){var h=location.hash;if(!h||h.length<2)return;var el;try{el=document.querySelector(h);}catch(e){return;}if(!el)return;'
      'function land(){var hd=document.querySelector("header"),mf=document.getElementById("mlFilter");'
      'var off=(hd?hd.getBoundingClientRect().height:0)+((mf&&getComputedStyle(mf).position==="sticky")?mf.getBoundingClientRect().height:0)+12;'
      'var y=Math.max(0,Math.round(el.getBoundingClientRect().top+window.pageYOffset-off));window.scrollTo(0,y);}'
      'setTimeout(land,80);setTimeout(land,350);setTimeout(land,800);})();',
      'var h=location.hash;if(!h||h.length<2)return;')

# 6) Dates sheet: group date pills under month headers ----------------------
piece("6-dates-months",
      'function fillDate(){var box=$("dateOpts");if(!box||!datef)return;var t=new Date();var today=t.getFullYear()+"-"+("0"+(t.getMonth()+1)).slice(-2)+"-"+("0"+t.getDate()).slice(-2);var m={};allEv.forEach(function(el){var d=el.getAttribute("data-date")||"";if(d&&d>=today)m[d]=(m[d]||0)+1;});var ks=Object.keys(m).sort();var h="";ks.forEach(function(d){var p=d.split("-");var lab=String(+p[2])+" "+(MON[+p[1]-1]||"");var sel=datef.value===d;h+=\'<button type="button" class="mlopt\'+(sel?" sel":"")+\'" data-v="\'+d+\'">\'+lab+\'<span class="n">\'+m[d]+\'</span></button>\';});box.innerHTML=h;box.querySelectorAll(".mlopt").forEach(function(b){b.onclick=function(){var v=b.getAttribute("data-v");datef.value=(datef.value===v?"":v);datef.dispatchEvent(new Event("change",{bubbles:true}));fillDate();sync();};});}',
      'function fillDate(){var box=$("dateOpts");if(!box||!datef)return;var t=new Date();var today=t.getFullYear()+"-"+("0"+(t.getMonth()+1)).slice(-2)+"-"+("0"+t.getDate()).slice(-2);var m={};allEv.forEach(function(el){var d=el.getAttribute("data-date")||"";if(d&&d>=today)m[d]=(m[d]||0)+1;});var ks=Object.keys(m).sort();function moName(y,mo){try{return new Intl.DateTimeFormat(LANG,{month:"long",year:"numeric"}).format(new Date(y,mo,1));}catch(e){return (MON[mo]||"")+" "+y;}}var h="",cur="";ks.forEach(function(d){var p=d.split("-");var key=p[0]+"-"+p[1];if(key!==cur){cur=key;h+=\'<div class="mlmoh">\'+moName(+p[0],+p[1]-1)+\'</div>\';}var sel=datef.value===d;h+=\'<button type="button" class="mlopt\'+(sel?" sel":"")+\'" data-v="\'+d+\'">\'+String(+p[2])+\'<span class="n">\'+m[d]+\'</span></button>\';});box.innerHTML=h;box.querySelectorAll(".mlopt").forEach(function(b){b.onclick=function(){var v=b.getAttribute("data-v");datef.value=(datef.value===v?"":v);datef.dispatchEvent(new Event("change",{bubbles:true}));fillDate();sync();};});}',
      'function moName(y,mo){')

# 7) CSS: month header + Christmas selected ring ----------------------------
piece("7-css",
      "#mlc-free.on .cc::after{background:#fff}",
      "#mlc-free.on .cc::after{background:#fff}"
      ".mlmoh{width:100%;font-weight:800;color:var(--navy);font-size:13px;margin:12px 4px 2px}"
      ".mlcirc.mlxmas.on .ccx{box-shadow:0 0 0 3px #fff,0 0 0 5px #c30f16}",
      ".mlmoh{width:100%")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail)))
    sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nAll pieces applied -> wrote", P)
