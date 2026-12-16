#!/usr/bin/env python3
# patch_ml_filter3.py  (DLR 2026-12-15) -- round-3 ML rail fixes
#  Free label; +Folk&Country/+Reggae genres; Christmas toggle-filter; measured
#  clean landings; Venues toggle; event-less-page escape; Dates = dual-month
#  CALENDAR (Gemini design) with quick-picks, month tabs, range select, live
#  count, legend; date-range engine support; "All dates" circle label.
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []
def piece(name, anchor, new, sig):
    global s
    if sig in s: print("OK   %-24s (already applied)" % name); return
    if anchor not in s: print("FAIL %-24s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1); print("OK   %s" % name)

piece("1-free-label",
  'var lFree=clean(txt(freeChip,"Free")),lVen=clean(txt(vpill,"Venues"));',
  'var _FREE={en:"Free",es:"Gratis",de:"Gratis",fr:"Gratuit",sv:"Gratis",no:"Gratis",da:"Gratis",fi:"Ilmainen"};var lFree=(_FREE[LANG]||"Free"),lVen=clean(txt(vpill,"Venues"));',
  'var _FREE={en:"Free"')

piece("2a-genres-list",
  'genres=[g for g in GENRE_ORDER if g in present]',
  'genres=[g for g in GENRE_ORDER if g in present]+[g for g in sorted(present) if g not in GENRE_ORDER]',
  'if g not in GENRE_ORDER]')

piece("2b-genre-labels",
  ' "mixed":{"en":"Mixed","es":"Mixto","de":"Gemischt","fr":"Mixte","sv":"Blandat","no":"Blandet","da":"Blandet","fi":"Sekalainen"},',
  ' "mixed":{"en":"Mixed","es":"Mixto","de":"Gemischt","fr":"Mixte","sv":"Blandat","no":"Blandet","da":"Blandet","fi":"Sekalainen"},\n "folk-&-country":{"en":"Folk & Country","es":"Folk y country","de":"Folk & Country","fr":"Folk & country","sv":"Folk & country","no":"Folk & country","da":"Folk & country","fi":"Folk & country"},\n "reggae":{"en":"Reggae","es":"Reggae","de":"Reggae","fr":"Reggae","sv":"Reggae","no":"Reggae","da":"Reggae","fi":"Reggae"},',
  '"folk-&-country":{"en":"Folk & Country"')

piece("3a-data-xmas",
  "+(' data-townhall=\"1\"' if (_muni or _th_tag(e)) else '')+' data-search=\"'+srch+'\">",
  "+(' data-townhall=\"1\"' if (_muni or _th_tag(e)) else '')+(' data-xmas=\"1\"' if _xmas_pred(e) else '')+' data-search=\"'+srch+'\">",
  "data-xmas=\"1\"' if _xmas_pred(e)")

piece("3b-state",
  "fArea=null, thOn=false, xmasOn=false;",
  "fArea=null, thOn=false, xmasOn=false, dateFrom='', dateTo='';",
  "xmasOn=false, dateFrom='', dateTo='';")

piece("3c-xmas-match",
  "if(thOn&&(el.getAttribute('data-townhall')||'')!=='1')return false;",
  "if(thOn&&(el.getAttribute('data-townhall')||'')!=='1')return false;\n  if(xmasOn&&(el.getAttribute('data-xmas')||'')!=='1')return false;",
  "if(xmasOn&&(el.getAttribute('data-xmas')")

piece("3cr-range-match",
  "if(datef&&datef.value&&dd!==datef.value)return false;",
  "if(datef&&datef.value&&dd!==datef.value)return false;\n  if(dateFrom&&dd<dateFrom)return false;\n  if(dateTo&&dd>dateTo)return false;",
  "if(dateFrom&&dd<dateFrom)return false;")

piece("3d1-anyfilter-range",
  "||thOn||xmasOn||(fArea&&fArea.length));}",
  "||thOn||xmasOn||dateFrom||dateTo||(fArea&&fArea.length));}",
  "||xmasOn||dateFrom||dateTo||")
piece("3d2-daterange-expose",
  "window.__mlXmas=function(v){xmasOn=(v===undefined?!xmasOn:!!v);apply();if(xmasOn){_evScroll();}return xmasOn;};",
  "window.__mlXmas=function(v){xmasOn=(v===undefined?!xmasOn:!!v);apply();if(xmasOn){_evScroll();}return xmasOn;};"
  "window.__mlDateState=function(){return !!(dateFrom||dateTo||(datef&&datef.value));};window.__mlDateRange=function(a,b){dateFrom=a||'';dateTo=b||'';if(datef){datef.value='';}dateMode='';document.querySelectorAll('.chip[data-mode]').forEach(function(o){o.classList.remove('chip-on');o.classList.add('chip-off');});apply();if(dateFrom||dateTo){_evScroll();}return true;};",
  "window.__mlDateRange=function(a,b)")

piece("3e-reset",
  "dateMode='';freeOn=false;xmasOn=false;expanded=true;",
  "dateMode='';freeOn=false;xmasOn=false;dateFrom='';dateTo='';expanded=true;",
  "xmasOn=false;dateFrom='';dateTo='';expanded=true;")

piece("3cm-chip-clear",
  "var m=ch.getAttribute('data-mode');",
  "var m=ch.getAttribute('data-mode');dateFrom='';dateTo='';",
  "data-mode');dateFrom='';dateTo='';")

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

piece("3g-dcirc-evless",
  'function dcirc(id,m,label,icon){var b=mk(id,icon,label);b.addEventListener("click",function(){var c=chip(m);if(c)c.click();sync();});}',
  'function dcirc(id,m,label,icon){var b=mk(id,icon,label);b.addEventListener("click",function(){if(EVLESS){location.href="/"+LANG+"/";return;}var c=chip(m);if(c)c.click();sync();});}',
  'function(){if(EVLESS){location.href="/"+LANG+"/";return;}var c=chip(m)')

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

piece("3la-alldates-label",
  'var cDate=mk("date",ICON.cal,T.dates);',
  'var _ALLD={en:"All dates",es:"Por fecha",de:"Alle Termine",fr:"Toutes les dates",sv:"Alla datum",no:"Alle datoer",da:"Alle datoer",fi:"Kaikki päivät"};var cDate=mk("date",ICON.cal,(_ALLD[LANG]||"All dates"));',
  'var _ALLD={en:"All dates"')

piece("3i-free-evless",
  'var freeState=false;var cFree=mk("free",ICON.euroNo,lFree);cFree.addEventListener("click",function(){if(freeChip)freeChip.click();freeState=!freeState;sync();});',
  'var freeState=false;var cFree=mk("free",ICON.euroNo,lFree);cFree.addEventListener("click",function(){if(EVLESS){location.href="/"+LANG+"/";return;}if(freeChip)freeChip.click();freeState=!freeState;sync();});',
  'function(){if(EVLESS){location.href="/"+LANG+"/";return;}if(freeChip)freeChip.click()')

piece("3j-venues-toggle",
  'if(vpill){var a=document.createElement("a");a.className="mlcirc";a.href=vpill.getAttribute("href")||"#";a.innerHTML=svg(ICON.venue)+\'<span class="cl">\'+lVen+\'</span>\';row.appendChild(a);}',
  'if(vpill){var a=document.createElement("a");a.className="mlcirc";a.href=(ONVEN?("/"+LANG+"/#tickets"):(vpill.getAttribute("href")||"#"));a.innerHTML=svg(ICON.venue)+\'<span class="cl">\'+lVen+\'</span>\';row.appendChild(a);}',
  'a.href=(ONVEN?("/"+LANG+"/#tickets")')

piece("4-hash-land",
  'setTimeout(upd,0);setTimeout(upd,500);})();',
  'setTimeout(upd,0);setTimeout(upd,500);})();'
  '(function(){var h=location.hash;if(!h||h.length<2)return;var el;try{el=document.querySelector(h);}catch(e){return;}if(!el)return;'
  'function land(){var hd=document.querySelector("header"),mf=document.getElementById("mlFilter");'
  'var off=(hd?hd.getBoundingClientRect().height:0)+((mf&&getComputedStyle(mf).position==="sticky")?mf.getBoundingClientRect().height:0)+12;'
  'var y=Math.max(0,Math.round(el.getBoundingClientRect().top+window.pageYOffset-off));window.scrollTo(0,y);}'
  'setTimeout(land,80);setTimeout(land,350);setTimeout(land,800);})();',
  'var h=location.hash;if(!h||h.length<2)return;')

piece("5-sync-badge",
  'badge("date",datef&&datef.value);',
  'badge("date",(window.__mlDateState?window.__mlDateState():(datef&&datef.value)));',
  'window.__mlDateState?window.__mlDateState()')

piece("6-calendar", "function bindClear(id,fn){", 'var _calFrom="",_calTo="",_calStart=0;\nvar _CALW={en:{show:"Show",today:"Today",tomorrow:"Tomorrow",weekend:"This weekend",nextweekend:"Next weekend",month:"This month",title:"Select Dates",all:"All upcoming dates",events:"events",event:"event",qp:"Quick pick:",shows:"Shows that day",busy:"Busy live music day",hint:"Click once for a single day, or click a start and end date for a range."},\n es:{show:"Mostrar",today:"Hoy",tomorrow:"Mañana",weekend:"Este finde",nextweekend:"Próximo finde",month:"Este mes",title:"Elegir fechas",all:"Todas las fechas",events:"eventos",event:"evento",qp:"Atajos:",shows:"Eventos ese día",busy:"Día con muchos conciertos",hint:"Haz clic en un día, o en una fecha de inicio y otra de fin para un rango."},\n de:{show:"Anzeigen",today:"Heute",tomorrow:"Morgen",weekend:"Dieses Wochenende",nextweekend:"Nächstes Wochenende",month:"Dieser Monat",title:"Daten wählen",all:"Alle Termine",events:"Events",event:"Event",qp:"Schnellwahl:",shows:"Events an dem Tag",busy:"Viele Konzerte",hint:"Einmal klicken für einen Tag, oder Start- und Enddatum für einen Zeitraum."},\n fr:{show:"Afficher",today:"Aujourd\'hui",tomorrow:"Demain",weekend:"Ce week-end",nextweekend:"Week-end prochain",month:"Ce mois-ci",title:"Choisir les dates",all:"Toutes les dates",events:"événements",event:"événement",qp:"Accès rapide\xa0:",shows:"Événements ce jour",busy:"Journée très chargée",hint:"Cliquez sur un jour, ou sur une date de début et de fin pour une période."},\n sv:{show:"Visa",today:"Idag",tomorrow:"Imorgon",weekend:"I helgen",nextweekend:"Nästa helg",month:"Denna månad",title:"Välj datum",all:"Alla datum",events:"evenemang",event:"evenemang",qp:"Snabbval:",shows:"Evenemang den dagen",busy:"Full livemusikdag",hint:"Klicka en gång för en dag, eller ett start- och slutdatum för ett intervall."},\n no:{show:"Vis",today:"I dag",tomorrow:"I morgen",weekend:"I helgen",nextweekend:"Neste helg",month:"Denne måneden",title:"Velg datoer",all:"Alle datoer",events:"arrangementer",event:"arrangement",qp:"Hurtigvalg:",shows:"Arrangementer den dagen",busy:"Travel livemusikkdag",hint:"Klikk én gang for én dag, eller start- og sluttdato for et intervall."},\n da:{show:"Vis",today:"I dag",tomorrow:"I morgen",weekend:"Weekend",nextweekend:"Næste weekend",month:"Denne måned",title:"Vælg datoer",all:"Alle datoer",events:"begivenheder",event:"begivenhed",qp:"Hurtigvalg:",shows:"Begivenheder den dag",busy:"Travl livemusikdag",hint:"Klik én gang for én dag, eller en start- og slutdato for et interval."},\n fi:{show:"Näytä",today:"Tänään",tomorrow:"Huomenna",weekend:"Viikonloppu",nextweekend:"Ensi viikonloppu",month:"Tässä kuussa",title:"Valitse päivät",all:"Kaikki päivät",events:"tapahtumaa",event:"tapahtuma",qp:"Pikavalinta:",shows:"Tapahtumia sinä päivänä",busy:"Vilkas musiikkipäivä",hint:"Napsauta yhtä päivää tai alku- ja loppupäivää aikavälille."}};\nfunction _calWords(){return _CALW[LANG]||_CALW.en;}\nvar _ACTW={en:{cal:"Add to Calendar",wish:"Add to Wishlist"},es:{cal:"A\\u00f1adir al calendario",wish:"A\\u00f1adir a favoritos"},de:{cal:"Zum Kalender",wish:"Zur Wunschliste"},fr:{cal:"Ajouter au calendrier",wish:"Ajouter aux favoris"},sv:{cal:"L\\u00e4gg i kalender",wish:"L\\u00e4gg i \\u00f6nskelista"},no:{cal:"Legg i kalender",wish:"Legg i \\u00f8nskeliste"},da:{cal:"Tilf\\u00f8j til kalender",wish:"Tilf\\u00f8j til \\u00f8nskeliste"},fi:{cal:"Lis\\u00e4\\u00e4 kalenteriin",wish:"Lis\\u00e4\\u00e4 toivelistalle"}};\nfunction _actW(){return _ACTW[LANG]||_ACTW.en;}\nfunction _matchEvs(a,b){b=b||a;return allEv.filter(function(ev){var d=ev.getAttribute("data-date")||"";return d&&d>=a&&d<=b;});}\nfunction _icsEsc(s){var B=String.fromCharCode(92);return String(s||"").split(B).join(B+B).split(";").join(B+";").split(",").join(B+",").split(String.fromCharCode(10)).join(B+"n");}\nfunction _icsAddDays(iso,n){var p=iso.split("-");var dt=new Date(+p[0],+p[1]-1,+p[2]+n);return dt.getFullYear()+("0"+(dt.getMonth()+1)).slice(-2)+("0"+dt.getDate()).slice(-2);}\nfunction downloadICS(){var from=_calFrom,to=_calTo||_calFrom;if(!from)return;var evs=_matchEvs(from,to);var now=new Date().toISOString().replace(/[-:]/g,"").split(".")[0]+"Z";var L=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Malaga Live//Events//EN","CALSCALE:GREGORIAN"];if(evs.length>30){L.push("BEGIN:VEVENT","UID:malagalive-sum-"+now+"@malagalivepulse.com","DTSTAMP:"+now,"DTSTART;VALUE=DATE:"+from.replace(/-/g,""),"DTEND;VALUE=DATE:"+_icsAddDays(to,1),"SUMMARY:"+_icsEsc("M\\u00e1laga Live: "+evs.length+" concerts"),"DESCRIPTION:"+_icsEsc("https://malagalivepulse.com/"+LANG+"/"),"END:VEVENT");}else{evs.forEach(function(ev,i){var w=ev.querySelector(".wish");var d=ev.getAttribute("data-date")||from;var nm=(w&&w.getAttribute("data-nm"))||"Event";var loc=(w&&w.getAttribute("data-pr"))||"M\\u00e1laga, Spain";var url=(w&&w.getAttribute("data-u"))||"https://malagalivepulse.com";L.push("BEGIN:VEVENT","UID:malagalive-"+i+"-"+now+"@malagalivepulse.com","DTSTAMP:"+now,"DTSTART;VALUE=DATE:"+d.replace(/-/g,""),"DTEND;VALUE=DATE:"+_icsAddDays(d,1),"SUMMARY:"+_icsEsc(nm),"LOCATION:"+_icsEsc(loc),"URL:"+_icsEsc(url),"DESCRIPTION:"+_icsEsc(url),"END:VEVENT");});}L.push("END:VCALENDAR");var blob=new Blob([L.join(String.fromCharCode(13,10))],{type:"text/calendar;charset=utf-8"});var a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="malaga-live-"+from+(to!==from?("-to-"+to):"")+".ics";document.body.appendChild(a);a.click();document.body.removeChild(a);}\nfunction addRangeToWishlist(){var evs=_matchEvs(_calFrom,_calTo);var n=0;evs.forEach(function(ev){var w=ev.querySelector(".wish");if(w&&!w.classList.contains("on")){w.click();n++;}});return n;}\nfunction _ciso(y,m,d){return y+"-"+("0"+m).slice(-2)+"-"+("0"+d).slice(-2);}\nfunction _cfmt(iso){var p=iso.split("-");try{return new Intl.DateTimeFormat(LANG,{month:"short",day:"numeric"}).format(new Date(+p[0],+p[1]-1,+p[2]));}catch(e){return iso;}}\nfunction _calData(){var t=new Date();var today=t.getFullYear()+"-"+("0"+(t.getMonth()+1)).slice(-2)+"-"+("0"+t.getDate()).slice(-2);var cnt={};allEv.forEach(function(el){var d=el.getAttribute("data-date")||"";if(d&&d>=today)cnt[d]=(cnt[d]||0)+1;});var ks=Object.keys(cnt).sort();var months=[],seen={};ks.forEach(function(d){var ym=d.slice(0,7);if(!seen[ym]){seen[ym]=1;months.push(ym);}});return {today:today,cnt:cnt,months:months};}\nfunction _calCount(a,b){if(!a)return allEv.length;b=b||a;var D=_calData().cnt,tot=0;for(var k in D){if(k>=a&&k<=b)tot+=D[k];}return tot;}\nfunction _calMonLabel(ym,short){var y=+ym.slice(0,4),mo=+ym.slice(5,7);try{if(short){var mn=new Intl.DateTimeFormat(LANG,{month:"short"}).format(new Date(y,mo-1,1));return mn.replace(".","")+" \'"+String(y).slice(2);}return new Intl.DateTimeFormat(LANG,{month:"long",year:"numeric"}).format(new Date(y,mo-1,1));}catch(e){return ym;}}\nfunction _calSummary(){var W=_calWords();if(!_calFrom)return W.all+" ("+allEv.length+" "+W.events+")";var n=_calCount(_calFrom,_calTo);if(!_calTo||_calTo===_calFrom)return _cfmt(_calFrom)+" · "+n+" "+(n===1?W.event:W.events);return _cfmt(_calFrom)+" – "+_cfmt(_calTo)+" · "+n+" "+W.events;}\nfunction _calPresets(today){var W=_calWords();var t=new Date(today+"T00:00:00");function iso(dt){return dt.getFullYear()+"-"+("0"+(dt.getMonth()+1)).slice(-2)+"-"+("0"+dt.getDate()).slice(-2);}var tom=new Date(t);tom.setDate(t.getDate()+1);var dow=(t.getDay()+6)%7;var fri=new Date(t);fri.setDate(t.getDate()+(4-dow));var sun=new Date(fri);sun.setDate(fri.getDate()+2);var nfri=new Date(fri);nfri.setDate(fri.getDate()+7);var nsun=new Date(nfri);nsun.setDate(nfri.getDate()+2);var mlast=new Date(t.getFullYear(),t.getMonth()+1,0);return [{l:W.today,a:today,b:today},{l:W.tomorrow,a:iso(tom),b:iso(tom)},{l:W.weekend,a:iso(fri),b:iso(sun)},{l:W.nextweekend,a:iso(nfri),b:iso(nsun)},{l:W.month,a:today,b:iso(mlast)}];}\nfunction _calMonth(ym,info,WD){var y=+ym.slice(0,4),mo=+ym.slice(5,7);var first=new Date(y,mo-1,1);var off=(first.getDay()+6)%7;var dim=new Date(y,mo,0).getDate();var eff=_calTo||_calFrom;var h=\'<div class="mlmon"><div class="mlmon-h">\'+_calMonLabel(ym,false)+\'</div><div class="mlwk">\';for(var i=0;i<7;i++){h+=\'<span\'+(i>=5?\' class="we"\':\'\')+\'>\'+WD[i]+\'</span>\';}h+=\'</div><div class="mlgrid">\';for(var e=0;e<off;e++)h+=\'<div class="mlday emp"></div>\';for(var d=1;d<=dim;d++){var iso=_ciso(y,mo,d);var c=info.cnt[iso]||0;var dis=(c===0||iso<info.today);var cls="mlday"+(dis?" dis":"");if(_calFrom){if(iso===_calFrom&&iso===eff)cls+=" rs re";else if(iso===_calFrom)cls+=" rs";else if(iso===eff)cls+=" re";else if(iso>_calFrom&&iso<eff)cls+=" ir";}h+=\'<button type="button" class="\'+cls+\'" data-v="\'+iso+\'"\'+(dis?" disabled":"")+\'><span class="dn">\'+d+\'</span><span class="db\'+(c>=14?" hi":"")+\'">\'+(c>0?c:"")+\'</span></button>\';}h+=\'</div></div>\';return h;}\nfunction _calCTA(){var sh=$("dateShow");if(sh){var W=_calWords();sh.textContent=_calFrom?(W.show+" "+_calCount(_calFrom,_calTo)):W.show;}var tt=$("dateSheetT");if(tt){tt.innerHTML=_calWords().title+\' <span class="mldsum">\'+_calSummary()+\'</span>\';}}\nfunction fillDate(){var box=$("dateOpts");if(!box)return;var info=_calData();var months=info.months;if(!months.length){box.innerHTML="";return;}var W=_calWords();var perView=(window.innerWidth<=760?1:2);if(_calStart>months.length-perView)_calStart=Math.max(0,months.length-perView);if(_calStart<0)_calStart=0;var WD=[];for(var i=0;i<7;i++){try{WD.push(new Intl.DateTimeFormat(LANG,{weekday:"short"}).format(new Date(2024,0,1+i)).replace(".",""));}catch(e){WD.push(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][i]);}}\n var P=_calPresets(info.today);var h=\'<div class="mlcal-pre"><span class="mlcal-ql">\'+W.qp+\'</span>\';P.forEach(function(p){var act=(_calFrom===p.a&&(_calTo||_calFrom)===p.b)?" act":"";h+=\'<button type="button" class="mlpre\'+act+\'" data-a="\'+p.a+\'" data-b="\'+p.b+\'">\'+p.l+\'</button>\';});h+=\'</div>\';\n h+=\'<div class="mlcal-nav"><div class="mlcal-tabs">\';months.forEach(function(ym,idx){var act=(idx>=_calStart&&idx<_calStart+perView)?" act":"";h+=\'<button type="button" class="mltab\'+act+\'" data-i="\'+idx+\'">\'+_calMonLabel(ym,true)+\'</button>\';});h+=\'</div><div class="mlcal-arr"><button type="button" class="mlarr" data-d="-1"\'+(_calStart<=0?" disabled":"")+\'>&#8249;</button><button type="button" class="mlarr" data-d="1"\'+(_calStart>=months.length-perView?" disabled":"")+\'>&#8250;</button></div></div>\';\n h+=\'<div class="mlcal-wrap">\';for(var v=0;v<perView;v++){var ym=months[_calStart+v];if(ym)h+=_calMonth(ym,info,WD);}h+=\'</div>\';\n h+=\'<div class="mlcal-leg"><span class="mllg"><span class="mldot">4</span>\'+W.shows+\'</span><span class="mllg"><span class="mldot hi">15+</span>\'+W.busy+\'</span><span class="mllg">\'+W.hint+\'</span></div>\';if(_calFrom){var A=_actW();h+=\'<div class="mlcal-act"><button type="button" class="mlact" id="mlAddCal">📅 \'+A.cal+\'</button><button type="button" class="mlact" id="mlAddWish">♥ \'+A.wish+\'</button></div>\';}\n box.innerHTML=h;\n box.querySelectorAll(".mlpre").forEach(function(b){b.onclick=function(){_calFrom=b.getAttribute("data-a");_calTo=b.getAttribute("data-b");fillDate();};});\n box.querySelectorAll(".mltab").forEach(function(b){b.onclick=function(){_calStart=Math.min(+b.getAttribute("data-i"),months.length-perView);fillDate();};});\n box.querySelectorAll(".mlarr").forEach(function(b){b.onclick=function(){if(b.disabled)return;_calStart+=(+b.getAttribute("data-d"));fillDate();};});\n box.querySelectorAll(".mlday:not(.dis):not(.emp)").forEach(function(b){b.onclick=function(){var iso=b.getAttribute("data-v");if(!_calFrom||(_calFrom&&_calTo)){_calFrom=iso;_calTo="";}else{if(iso<_calFrom){_calTo=_calFrom;_calFrom=iso;}else{_calTo=iso;}}fillDate();};});var _ac=$("mlAddCal");if(_ac)_ac.onclick=downloadICS;var _aw=$("mlAddWish");if(_aw)_aw.onclick=function(){addRangeToWishlist();};\n _calCTA();}' + "\nfunction bindClear(id,fn){", 'function _calData(){')

piece("7-dateclear",
  'bindClear("dateClear",function(){if(datef){datef.value="";datef.dispatchEvent(new Event("change",{bubbles:true}));}fillDate();sync();});',
  'bindClear("dateClear",function(){_calFrom="";_calTo="";if(datef){datef.value="";}if(typeof window.__mlDateRange==="function"){window.__mlDateRange("","");}fillDate();sync();});',
  'bindClear("dateClear",function(){_calFrom="";_calTo="";')

piece("8-dateshow",
  'fillGen();fillArea();fillDate();sync();',
  '(function(){var _ds=$("dateShow");if(_ds)_ds.addEventListener("click",function(){if(typeof window.__mlDateRange==="function"){window.__mlDateRange(_calFrom,_calTo);}sync();});})();fillGen();fillArea();fillDate();sync();',
  'var _ds=$("dateShow");if(_ds)_ds.addEventListener')

piece("9-css", "#mlc-free.on .cc::after{background:#fff}", '#mlc-free.on .cc::after{background:#fff}#dateSheet{top:50%;left:50%;right:auto;bottom:auto;transform:translate(-50%,-50%);max-width:840px;width:calc(100% - 32px);max-height:92vh;border-radius:16px}#dateSheet .mlsheet-h{padding:18px 24px;border-bottom:1px solid var(--line)}#dateSheet .mlsheet-b{padding:0}#dateSheet .mlsheet-f{padding:16px 24px;gap:16px;justify-content:space-between;align-items:center}#dateSheet .mlsclear{padding:11px 24px;border-radius:999px;flex:none;min-width:120px;background:#fff;border:1px solid var(--line);color:var(--navy);font-weight:700}#dateSheet .mlsshow{padding:12px 32px;border-radius:999px;flex:1;max-width:320px;background:var(--coral);border:1px solid var(--coral);color:#fff;font-weight:700}#dateOpts{display:block}.mldsum{font-size:13px;font-weight:600;color:var(--coral);background:#fdece3;padding:4px 10px;border-radius:999px;vertical-align:middle;margin-left:8px;white-space:nowrap}.mlcal-pre{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:12px 24px;background:#eef4f9;border-bottom:1px solid var(--line)}.mlcal-ql{font-size:12px;font-weight:700;color:var(--mut);text-transform:uppercase;letter-spacing:.5px;margin-right:4px}.mlpre{padding:6px 14px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--navy);font-size:13px;font-weight:600;cursor:pointer;font-family:inherit}.mlpre:hover{border-color:var(--coral);color:var(--coral)}.mlpre.act{background:var(--navy);border-color:var(--navy);color:#fff}.mlcal-nav{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:14px 24px 6px}.mlcal-tabs{display:flex;gap:6px;flex-wrap:wrap}.mltab{padding:5px 12px;border-radius:8px;border:1px solid transparent;background:#eef0f2;color:var(--mut);font-size:13px;font-weight:700;cursor:pointer;font-family:inherit}.mltab.act{background:#fdece3;color:var(--coral);border-color:rgba(232,102,42,.3)}.mlcal-arr{display:flex;gap:6px}.mlarr{width:32px;height:32px;border-radius:8px;border:1px solid var(--line);background:#fff;font-size:16px;cursor:pointer;color:var(--navy);font-family:inherit}.mlarr:disabled{opacity:.35;cursor:not-allowed}.mlcal-wrap{display:grid;grid-template-columns:1fr 1fr;gap:28px;padding:12px 24px 18px}.mlmon-h{text-align:center;font-size:15px;font-weight:800;color:var(--navy);margin:4px 0 12px;text-transform:capitalize}.mlwk{display:grid;grid-template-columns:repeat(7,1fr);text-align:center;margin-bottom:6px}.mlwk span{font-size:11px;font-weight:700;color:var(--mut);text-transform:uppercase;padding:4px 0}.mlwk span.we{color:#c30f16}.mlgrid{display:grid;grid-template-columns:repeat(7,1fr);row-gap:4px}.mlday{height:46px;display:flex;flex-direction:column;align-items:center;justify-content:center;border:0;background:transparent;cursor:pointer;border-radius:10px;font-family:inherit;padding:0}.mlday.emp{cursor:default}.mlday.dis{cursor:not-allowed}.mlday.dis .dn{color:#cbd2d9}.mlday:not(.emp):not(.dis):hover{background:#f0f2f4}.mlday .dn{font-size:14px;font-weight:600;color:var(--navy);line-height:1.2}.mlday .db{font-size:10px;font-weight:600;color:var(--mut);margin-top:2px;line-height:1;height:11px}.mlday .db.hi{color:var(--coral);font-weight:700}.mlday.ir{background:#fdece3;border-radius:0}.mlday.rs,.mlday.re{background:var(--coral)}.mlday.rs{border-radius:10px 0 0 10px}.mlday.re{border-radius:0 10px 10px 0}.mlday.rs.re{border-radius:10px}.mlday.rs .dn,.mlday.re .dn,.mlday.rs .db,.mlday.re .db{color:#fff}.mlcal-leg{display:flex;align-items:center;gap:18px;flex-wrap:wrap;font-size:12px;color:var(--mut);padding:0 24px 14px}.mllg{display:flex;align-items:center;gap:6px}.mldot{font-size:10px;font-weight:700;color:var(--mut);background:#eef0f2;padding:2px 6px;border-radius:4px}.mldot.hi{color:var(--coral);background:#fdece3}@media(max-width:760px){.mlcal-wrap{grid-template-columns:1fr}}.mlcal-act{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:12px 24px 2px;border-top:1px solid var(--line)}.mlact{display:inline-flex;align-items:center;gap:7px;padding:9px 16px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--navy);font-size:13px;font-weight:700;cursor:pointer;font-family:inherit}.mlact:hover{border-color:var(--coral);color:var(--coral)}.mlcirc.mlxmas.on .ccx{box-shadow:0 0 0 3px #fff,0 0 0 5px #c30f16}', ".mlcal-pre{display:flex")

# --- repair: the already-deployed CAL has backslash-mangled _icsEsc + join (double-parse). Fix in place. ---
piece("rep-icsesc", 'function _icsEsc(s){return String(s||"").replace(/\\\\/g,"\\\\\\\\").replace(/;/g,"\\\\;").replace(/,/g,"\\\\,").replace(/\\n/g,"\\\\n");}', 'function _icsEsc(s){var B=String.fromCharCode(92);return String(s||"").split(B).join(B+B).split(";").join(B+";").split(",").join(B+",").split(String.fromCharCode(10)).join(B+"n");}', 'var B=String.fromCharCode(92)')
piece("rep-join",   'L.join("\\r\\n")', 'L.join(String.fromCharCode(13,10))', 'L.join(String.fromCharCode(13,10))')

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P,"w",encoding="utf-8").write(s)
print("\nAll pieces applied -> wrote", P)
