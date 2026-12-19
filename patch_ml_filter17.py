#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter17.py  (DLR 2026-12-18) -- Malaga Live: 7-part hero/header/
# calendar redesign. Idempotent; refuses to write on any failure.
# Pieces land in order; each is skipped if its signature is already present.
# Usage:  python3 patch_ml_filter17.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-20s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-20s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1); print("OK   %s" % name)

# ===== #2  Language pill: "8-languages" before the globe =====================
piece("lang-8languages",
      '_langsel=(\'<span class="langsel" style="position:relative;"><i class="ti ti-world"></i> \'+esc(NATIVE[lang])',
      '_langsel=(\'<span class="langsel" style="position:relative;"><span class="langcount" style="font-weight:700;color:var(--navy);margin-right:2px;">8-languages</span> <i class="ti ti-world"></i> \'+esc(NATIVE[lang])',
      '<span class="langcount" style="font-weight:700;color:var(--navy);margin-right:2px;">8-languages</span>')

# ===== #3  Hero: reorder, #N eyebrow, From-price footer ======================
# 3a) order: candlelight, soho (Concierto), gospel
piece("hero-order",
      '_pri=["candlelight","gospel","soho","sinatra","strauss","cine","symphonic"]',
      '_pri=["candlelight","soho","gospel","sinatra","strauss","cine","symphonic"]',
      '_pri=["candlelight","soho","gospel","sinatra","strauss","cine","symphonic"]')
# 3b) eyebrow -> "#N TOP TRENDING" (n is the 0-based enumerate index)
piece("hero-rank",
      '\'<div class="trending-tag">&#128293; \'+kick+\'</div>\'',
      '\'<div class="trending-tag">&#128293; #\'+str(n+1)+\' \'+kick+\'</div>\'',
      '&#128293; #\'+str(n+1)+\' \'+kick')
# 3c) footer row: From EUR price (left) + existing cta (right)
piece("hero-price-foot",
      '\'<p class="event-meta">\'+esc(s["sub"].get(lang) or s["sub"]["en"])+\'</p></div>\'+cta+\'</article>\')',
      '\'<p class="event-meta">\'+esc(s["sub"].get(lang) or s["sub"]["en"])+\'</p></div>\''
      '\'<div class="hero-foot" style="display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:2px;">\''
      '\'<span class="hero-price" style="color:#cbd5e1;font-size:13.5px;font-weight:700;white-space:nowrap;">\''
      '+({"candlelight":"From \\u20ac13.50","soho":"From \\u20ac30","gospel":"From \\u20ac31"}.get(s["id"],""))+\'</span>\'+cta+\'</div></article>\')',
      '<div class="hero-foot" style="display:flex;align-items:center;justify-content:space-between')
# 3d) cta-btn must not force itself left now that it sits in a flex row
piece("hero-cta-selfreset",
      '.cta-btn{display:inline-block;align-self:flex-start;background-color:var(--coral);',
      '.cta-btn{display:inline-block;align-self:auto;background-color:var(--coral);',
      '.cta-btn{display:inline-block;align-self:auto;background-color:var(--coral);')

# ===== #7  Shelf cards (both shelves): From-price left + Tickets -> right =====
piece("shelf-price-right",
      '\'<div class="tk">\'+esc(u["bt"])+\' \u2192</div></div></a>\')',
      '\'<div class="tkrow" style="display:flex;align-items:center;justify-content:space-between;gap:8px;">\''
      '\'<span class="frm" style="font-size:12px;font-weight:700;color:var(--navy);white-space:nowrap;">\''
      '+((\'From \\u20ac\'+esc(str(f.get("price")))) if f.get("price") else \'\')+\'</span>\''
      '\'<div class="tk">\'+esc(u["bt"])+\' \u2192</div></div></div></a>\')',
      '<div class="tkrow" style="display:flex;align-items:center;justify-content:space-between;gap:8px;">')

# ===== #1 + #6  Header: hide MLE pill, trust line in caption, MLE -> footer ===
# 6) header caption -> plain trust line
piece("header-trust-line",
      """'<div class="hcap">'+esc(BUYERCAP[lang])+'</div>'""",
      """'<div class="hcap">Book at official ticket prices. We never add any fees or markups.</div>'""",
      "Book at official ticket prices. We never add any fees or markups.")
# 1a) CSS: hide the header MLE pill (.hnav), position the footer popup above
piece("header-pill-hide-css",
      ".mlewrap{position:relative;display:inline-block;}",
      ".mlewrap{position:relative;display:inline-block;}.hactions .hnav{display:none}.footnav .mlepop{top:auto;bottom:calc(100% + 8px);right:auto;left:0}",
      ".hactions .hnav{display:none}")
# 1b) add the MLE link (with the SAME popup) to the footer nav
piece("footer-mle-link",
      """'+ml+'</a><span class="fsoc">'+SOCICONS+'</span></nav>'""",
      """'+ml+'</a>'+'<span class="mlewrap"><a href="/mles-request/?lang='+lang+'">'+esc(ORDERMLE[lang])+'</a><span class="mlepop">'+MLES_T.get(lang,MLES_T["en"]).get("pop","")+'</span></span>'+'<span class="fsoc">'+SOCICONS+'</span></nav>'""",
      """<span class="mlewrap"><a href="/mles-request/?lang='+lang+'">'+esc(ORDERMLE[lang])""")

# ===== #4  Quick Pick pill + Area/Genre dropdowns in the live dates calendar ==
# 4-consts) label + count word
piece("qp-consts",
      '_TT_KICK2={"en":"TOP TRENDING","es":"TOP TENDENCIA","de":"TOP-TREND","fr":"TENDANCE","sv":"TOPPTREND","no":"TOPPTREND","da":"TOPTREND","fi":"TOP-TRENDI"}',
      '_TT_KICK2={"en":"TOP TRENDING","es":"TOP TENDENCIA","de":"TOP-TREND","fr":"TENDANCE","sv":"TOPPTREND","no":"TOPPTREND","da":"TOPTREND","fi":"TOP-TRENDI"}\nQP_LBL="Quick Pick: Dates, Area & Genre"\nQP_EV="Events"',
      'QP_LBL="Quick Pick: Dates, Area & Genre"')
# 4-pill) count bar -> Quick Pick trigger pill (keeps #cntlbl for the live count)
piece("qp-pill",
      """'<span class="n disp" id="cntlbl">'+str(n)+' '+esc(u["ev"])+'</span><span class="w">\u00b7 '+esc(win.upper())+'</span>'""",
      """'<button type="button" class="ml-qp" onclick="qpOpen()"><svg class="ml-qp-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4.5" width="18" height="16" rx="2.5"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="8" y1="2.5" x2="8" y2="6"/><line x1="16" y1="2.5" x2="16" y2="6"/><path d="M13 11.1l-3.3 4.4h2.5l-.6 3.1 3.4-4.6h-2.5z" fill="currentColor" stroke="none"/></svg> <span class="ml-qp-lbl">'+QP_LBL+'</span> <span class="ml-qp-sep">\u00b7</span> <span class="n disp" id="cntlbl" data-sfx=" '+QP_EV+'">'+str(n)+' '+QP_EV+'</span> <svg class="ml-qp-arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M9 6l6 6-6 6"/></svg></button>'""",
      '<button type="button" class="ml-qp" onclick="qpOpen()">')
# 4-cntlbl-js) the live count setter -> "N Events" (drop the date range on this pill)
piece("qp-cntlbl-js",
      "var cl=document.getElementById('cntlbl');if(cl){var lbl=shown+' '+EVLBL;if(lo&&hi)lbl+=' \u00b7 '+fmtRange(lo,hi);cl.textContent=lbl;}",
      "var cl=document.getElementById('cntlbl');if(cl){cl.textContent=shown+(cl.getAttribute('data-sfx')||' Events');}",
      "cl.textContent=shown+(cl.getAttribute('data-sfx')||' Events');")
# 4-drops) Area + Genre dropdowns at the top of the dates sheet body
piece("qp-dropdowns",
      '<div class="mlsheet-b"><div class="mlopts" id="dateOpts"></div></div>',
      '<div class="mlsheet-b"><div class="qp-drops"><label class="qp-fld"><span class="qp-lbl">Areas</span><select id="qpArea" class="qp-sel"></select></label><label class="qp-fld"><span class="qp-lbl">Genres</span><select id="qpGenre" class="qp-sel"></select></label></div><div class="mlopts" id="dateOpts"></div></div>',
      '<select id="qpArea" class="qp-sel">')
# 4-wire) openSheet re-syncs the dropdowns from the live cityf/genref and wires them; defines qpOpen()
piece("qp-opensheet-wire",
      'function openSheet(id){var s=$(id),sc=$("mlScrim");if(s)s.classList.add("show");if(sc)sc.classList.add("show");}',
      'function openSheet(id){if(id==="dateSheet"){var _A=document.getElementById("qpArea"),_G=document.getElementById("qpGenre"),_C=document.getElementById("cityf"),_R=document.getElementById("genref");if(_A&&_C){_A.innerHTML=_C.innerHTML;_A.value=_C.value;if(!_A._w){_A._w=1;_A.addEventListener("change",function(){_C.value=_A.value;_C.dispatchEvent(new Event("change",{bubbles:true}));});}}if(_G&&_R){_G.innerHTML=_R.innerHTML;_G.value=_R.value;if(!_G._w){_G._w=1;_G.addEventListener("change",function(){_R.value=_G.value;_R.dispatchEvent(new Event("change",{bubbles:true}));});}}}var s=$(id),sc=$("mlScrim");if(s)s.classList.add("show");if(sc)sc.classList.add("show");}window.qpOpen=function(){openSheet("dateSheet");};',
      'window.qpOpen=function(){openSheet("dateSheet");};')
# 4-css) pill + dropdown styling
piece("qp-css",
      ".evbar{display:flex;align-items:baseline;gap:10px;margin:6px 0 12px;}",
      ".evbar{display:flex;align-items:baseline;gap:10px;margin:6px 0 12px;}.ml-qp{display:inline-flex;align-items:center;gap:9px;padding:9px 16px;background:#162632;border:1px solid var(--coral);border-radius:999px;color:#fff;font:inherit;font-size:13.5px;line-height:1;cursor:pointer;box-shadow:0 2px 12px rgba(232,102,42,.18)}.ml-qp:hover{background:#1d3140}.ml-qp-ic{width:17px;height:17px;color:var(--coral);flex:none}.ml-qp-lbl{font-weight:700}.ml-qp-sep{color:#64748b}.ml-qp .n{font-size:13.5px;color:#cbd5e1}.ml-qp-arr{width:14px;height:14px;color:#94a3b8;flex:none}.qp-drops{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:16px 24px 4px}.qp-fld{display:flex;flex-direction:column;gap:5px}.qp-lbl{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--mut)}.qp-sel{height:38px;padding:0 12px;font:inherit;font-size:13px;font-weight:600;color:var(--navy);background:#f8fafc;border:1px solid var(--line);border-radius:8px}@media(max-width:760px){.qp-drops{grid-template-columns:1fr}}",
      ".ml-qp{display:inline-flex")
# 4-header) dates sheet title -> "Select Dates, Area & Genre"
piece("qp-header",
      "tt.innerHTML=_calWords().title+' <span class=\"mldsum\">'+_calSummary()+'</span>';",
      "tt.innerHTML='Select Dates, Area &amp; Genre <span class=\"mldsum\">'+_calSummary()+'</span>';",
      "tt.innerHTML='Select Dates, Area &amp; Genre")

# ===== #5  Calendar cards -> 5-column tabular layout =========================
# 5-helpers) 12-hour AM/PM time + localized weekday
piece("cal-helpers",
      'QP_EV="Events"',
      'QP_EV="Events"\n'
      'def _ml_ampm(tstr):\n'
      '    import re as _re; out=[]\n'
      '    for part in str(tstr or "").split("\\u00b7"):\n'
      '        part=part.strip(); m=_re.match(r"^(\\d{1,2}):(\\d{2})$",part)\n'
      '        if not m:\n'
      '            if part: out.append(part)\n'
      '            continue\n'
      '        h=int(m.group(1)); mn=m.group(2); ap="AM" if h<12 else "PM"; h12=h%12 or 12\n'
      '        out.append((str(h12) if mn=="00" else str(h12)+":"+mn)+" "+ap)\n'
      '    return " \\u00b7 ".join(out)\n'
      'def _ml_wd(ymd,lang):\n'
      '    try:\n'
      '        import datetime as _dt; d=_dt.date.fromisoformat(str(ymd)[:10]); en=d.strftime("%a")\n'
      '        return WD[lang][EN_WD.index(en)] if ("WD" in globals() and lang in WD and en in EN_WD) else en\n'
      '    except Exception: return ""',
      'def _ml_ampm(tstr):')
# 5-cta) 4 button variants -> uniform 3-colour pills (free=green, get=orange, venue=blue)
piece("cal-cta-free-link",
      'btn=\'<a class="btn btn-sea" href="\'+esc(e["ticket"])+\'" target="_blank" rel="noopener" style="padding:7px 12px;">\'+esc(u["bf"])+\'</a>\'',
      'btn=\'<a class="btn cta3 cta-free" href="\'+esc(e["ticket"])+\'" target="_blank" rel="noopener">\'+esc(u["bf"])+\'</a>\'',
      'class="btn cta3 cta-free" href=')
piece("cal-cta-free-nolink",
      'btn=\'\' if e.get("nolink") else \'<span class="btn btn-sea" style="padding:7px 12px;">\'+esc(u["bf"])+\'</span>\'',
      'btn=\'\' if e.get("nolink") else \'<span class="btn cta3 cta-free">\'+esc(u["bf"])+\'</span>\'',
      '<span class="btn cta3 cta-free">')
piece("cal-cta-tix-link",
      'btn=\'<a class="btn btn-coral" href="\'+esc(e["ticket"])+\'" target="_blank" rel="\'+_rel+\'" style="padding:7px 12px;">\'+esc(_lbl)+\'</a>\'',
      'btn=\'<a class="btn cta3 \'+(\'cta-venue\' if _clar else \'cta-get\')+\'" href="\'+esc(e["ticket"])+\'" target="_blank" rel="\'+_rel+\'">\'+esc(_lbl)+\'</a>\'',
      'class="btn cta3 \'+(\'cta-venue\' if _clar else \'cta-get\')+\'" href=')
piece("cal-cta-tix-nolink",
      'btn=\'\' if e.get("nolink") else \'<span class="btn btn-coral" style="padding:7px 12px;">\'+esc(_lbl)+\'</span>\'',
      'btn=\'\' if e.get("nolink") else \'<span class="btn cta3 \'+(\'cta-venue\' if _clar else \'cta-get\')+\'">\'+esc(_lbl)+\'</span>\'',
      '<span class="btn cta3 \'+(\'cta-venue\' if _clar else \'cta-get\')+\'">')
# 5-date) date box gets weekday + 12h time, and the location column after it
piece("cal-date-loc",
      '\'<div class="date"><div class="d disp">\'+esc(dnum)+\'</div><div class="mo">\'+esc(mon)+\'</div></div>\'',
      '\'<div class="date"><div class="d disp">\'+esc(dnum)+\'</div><div class="mo">\'+esc(mon)+\'</div><div class="dwt">\'+esc((_ml_wd(e.get("ymd",""),lang)+((\' \\u00b7 \'+_ml_ampm(tdisp(e))) if e.get("time") else \'\')).strip())+\'</div></div>\''
      '\'<div class="evloc"><span class="locpill"><svg class="locpin" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>\'+esc(e["city"])+\'</span></div>\'',
      '<div class="evloc"><span class="locpill">')
# 5-body) info(venue/blurb) + genre column + action column(price+heart+cta)
piece("cal-body",
      """'<div class="info">'+festival_header(e,lang)+'<div class="h">'+_evh+'</div>'
                '<div class="meta"><i class="ti ti-map-pin"></i> '+meta+'</div>'
                '<div class="why">'+esc(why)+'</div>'
                '<span class="pill" style="background:#eef2f5;color:var(--sea);">'+esc(gl)+'</span>'
                +('<span class="pill" style="background:#0B5E8A;color:#fff;">'+esc(TH_LBL.get(lang,TH_LBL["en"]))+'</span>' if _muni else '')+_mledraw+'</div>'
                '<div class="act">'+actpill+btn+_calwish+'</div></div>')""",
      """'<div class="info">'+festival_header(e,lang)+'<div class="h">'+_evh+'</div>'
                '<div class="evven">'+esc(e["venue"])+'</div>'
                '<div class="why">'+esc(why)+'</div>'+_mledraw+'</div>'
                '<div class="evgen"><span class="pill" style="background:#eef2f5;color:var(--sea);">'+esc(gl)+'</span>'
                +('<span class="sectag" style="color:#1E3A5F;">'+esc(TH_LBL.get(lang,TH_LBL["en"]))+'</span>' if _muni else '')+'</div>'
                '<div class="act"><span class="evprice">'+(('From \\u20ac'+esc(str(e["price"]))) if (e.get("price") and not e["free"] and "cover" not in str(e.get("price") or "").lower()) else '')+'</span>'+_calwish+btn+'</div></div>')""",
      '<div class="evgen"><span class="pill"')
# 5-css) tabular layout
piece("cal-css",
      ".ev .act{display:flex;flex-direction:column;align-items:flex-end;gap:8px;white-space:nowrap;}",
      ".ev .act{display:flex;flex-direction:row;align-items:center;gap:11px;white-space:nowrap;}"
      ".ev{align-items:flex-start}.ev .date .dwt{font-size:10.5px;font-weight:600;color:var(--mut);margin-top:3px;white-space:nowrap}"
      ".evloc{flex:none;width:150px;padding-top:2px}.locpill{display:inline-flex;align-items:center;gap:5px;max-width:100%;padding:5px 9px;background:#f8fafc;border:1px solid var(--line);border-radius:6px;font-size:12px;font-weight:600;color:var(--navy);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.locpin{width:13px;height:13px;flex:none;color:var(--coral)}"
      ".ev .info .evven{font-size:13px;color:var(--mut);margin:1px 0 3px}.evgen{flex:none;width:180px;display:flex;flex-direction:column;align-items:flex-start;gap:5px;padding-top:2px}.sectag{font-size:11.5px;font-weight:700;padding-left:2px}"
      ".evprice{font-size:13px;font-weight:700;color:var(--navy);white-space:nowrap;min-width:52px;text-align:right}"
      ".cta3{width:150px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;color:#fff;font-size:12.5px;font-weight:700;white-space:nowrap;padding:0}.cta-get{background:var(--coral)}.cta-get:hover{background:#cf561f}.cta-venue{background:#1E4E6E}.cta-venue:hover{background:#163b54}.cta-free{background:#15803D}.cta-free:hover{background:#166534}"
      "@media(max-width:900px){.ev{flex-wrap:wrap}.evloc,.evgen{width:auto}.ev .info{flex-basis:100%;order:3}}",
      ".cta3{width:150px;height:34px")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
