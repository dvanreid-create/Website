#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter2.py  (DLR 2026-12-15)  -- follow-up fixes to the ML circle rail
#   1  strip no longer transparent  (.mlfilter background var(--bg)->#f5f2eb;
#      --bg is undefined on Malaga Live, so it painted clear and collided)
#   2  selections "land cleanly": _mlLand now also offsets by the sticky filter
#      strip height, so results no longer park BEHIND the strip
#   3  search box: autocomplete off (kills the browser's legacy-search dropdown)
#   4  weekend circle = calendar with TWO dots (distinct from Today's one dot)
#   5  Free only circle = euro symbol with a slash (instead of the ticket)
# Anchor-based + idempotent: re-running is safe, and it refuses to write if any
# anchor is missing (so a drifted file never gets half-patched).
# Usage:  python3 patch_ml_filter2.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-26s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-26s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1)
    print("OK   %s" % name)

# 1) strip background -------------------------------------------------------
piece("1-strip-bg",
      ".mlfilter{position:sticky;top:0;z-index:40;background:var(--bg);box-shadow",
      ".mlfilter{position:sticky;top:0;z-index:40;background:#f5f2eb;box-shadow",
      ".mlfilter{position:sticky;top:0;z-index:40;background:#f5f2eb")

# 2) _mlLand also clears the sticky filter strip ----------------------------
piece("2-land-clean",
      "function _mlLand(el,smooth){if(!el)return;var hdr=document.querySelector('header');var hh=hdr?hdr.getBoundingClientRect().height:0;",
      "function _mlLand(el,smooth){if(!el)return;var hdr=document.querySelector('header');var hh=hdr?hdr.getBoundingClientRect().height:0;var _mf=document.getElementById('mlFilter');if(_mf&&getComputedStyle(_mf).position==='sticky')hh+=_mf.getBoundingClientRect().height;",
      "document.getElementById('mlFilter');if(_mf&&getComputedStyle(_mf).position==='sticky')hh+=")

# 3) search autocomplete off (both searchf inputs) --------------------------
piece("3a-search-ac-home",
      '<input id="searchf" type="text" placeholder="',
      '<input id="searchf" type="text" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="',
      '<input id="searchf" type="text" autocomplete="off"')
piece("3b-search-ac-alt",
      '<input type="text" class="search" id="searchf" placeholder="',
      '<input type="text" class="search" id="searchf" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="',
      'class="search" id="searchf" autocomplete="off"')

# 4) add two icons: calDot2 (weekend, 2 dots) + euroNo (free, euro w/ slash) -
piece("4a-icons",
      "var ICON={cal:'",
      ("var ICON={"
       "calDot2:'<rect x=\"3\" y=\"4.5\" width=\"18\" height=\"16\" rx=\"2\"/>"
       "<path d=\"M16 2.5v4M8 2.5v4M3 9.5h18\"/>"
       "<circle cx=\"9.3\" cy=\"15\" r=\"1.25\" fill=\"currentColor\" stroke=\"none\"/>"
       "<circle cx=\"14.7\" cy=\"15\" r=\"1.25\" fill=\"currentColor\" stroke=\"none\"/>',"
       "euroNo:'<path d=\"M17.6 6.3a7 7 0 1 0 0 11.4\"/>"
       "<path d=\"M3.4 10.2h9.6M3.4 13.6h8.6\"/>',"
       "cal:'"),
      "var ICON={calDot2:")

# 4b) weekend uses the 2-dot calendar
piece("4b-weekend-icon",
      'dcirc("weekend","weekend",lWknd,ICON.cal);',
      'dcirc("weekend","weekend",lWknd,ICON.calDot2);',
      'lWknd,ICON.calDot2')

# 4c) Free only uses euro-with-slash
piece("4c-free-icon",
      'var cFree=mk("free",ICON.ticket,lFree);',
      'var cFree=mk("free",ICON.euroNo,lFree);',
      'mk("free",ICON.euroNo')

# 5) Christmas: out of the hero, into the rail as the FIRST circle (red, holly) -
# 5a) marker inside #mlRow so the server-rendered circle is the first child
piece("5a-xmas-marker",
      '<div class="mlrow" id="mlRow"></div>',
      '<div class="mlrow" id="mlRow"><!--XMAS_CIRC--></div>',
      'id="mlRow"><!--XMAS_CIRC-->')
# 5b) home_page: stop putting the pill in the hero; render the xmas circle instead
piece("5b-xmas-inject",
      "T=T.replace('<!--HERO_PILL-->',('' if _bfh else _xmas_top(lang)),1)",
      ("T=T.replace('<!--HERO_PILL-->','',1);"
       "T=T.replace('<!--XMAS_CIRC-->',('' if (_bfh or not _xmas_top_season()) else "
       "'<a class=\"mlcirc mlxmas\" href=\"/'+lang+'/'+XMAS_SLUG[lang]+'/#tickets\">"
       "<span class=\"ccx\"><svg viewBox=\"0 0 40 40\" aria-hidden=\"true\">'+_HOLLY_INNER+'</svg></span>"
       "<span class=\"cl\">'+esc(XMAS_DISP[lang])+'</span></a>'),1)"),
      "T.replace('<!--XMAS_CIRC-->'")
# 5c) CSS for the red Christmas circle
piece("5c-xmas-css",
      ".mlcirc.on .cl{color:var(--coral)}",
      (".mlcirc.on .cl{color:var(--coral)}"
       ".mlcirc.mlxmas .ccx{width:54px;height:54px;border-radius:50%;background:#c30f16;border:1px solid #c30f16;display:grid;place-items:center;position:relative;transition:.12s}"
       ".mlcirc.mlxmas:hover .ccx{filter:brightness(.93)}"
       ".mlcirc.mlxmas .ccx svg{width:30px;height:30px;overflow:visible}"
       ".mlcirc.mlxmas .cl{color:#c30f16}"),
      ".mlcirc.mlxmas .ccx{")
# 6) Free only: bigger euro + slash drawn across the FULL circle diameter -----
piece("6-free-slash",
      ".mlcirc.mlxmas .cl{color:#c30f16}",
      (".mlcirc.mlxmas .cl{color:#c30f16}"
       "#mlc-free .cc svg{width:30px;height:30px}"
       "#mlc-free .cc::after{content:'';position:absolute;left:50%;top:50%;width:52px;height:2px;background:var(--coral);transform:translate(-50%,-50%) rotate(-45deg);border-radius:2px}"
       "#mlc-free.on .cc::after{background:#fff}"),
      "#mlc-free .cc::after{")

# 7) Restore the "Town Hall" option inside the Areas sheet (was skipped) -------
piece("7-townhall-area",
      'if(!o.value||o.value==="__townhall__")continue;var ms=o.value.split(",").map(_slug);var n=0;allEv.forEach(function(el){var cs=_slug(el.getAttribute("data-city")||"");for(var j=0;j<ms.length;j++){var m=ms[j];if(m&&cs.indexOf(m)>=0&&!(m==="malaga"&&cs.indexOf("velez")>=0)){n++;break;}}});',
      'if(!o.value)continue;var n=0;if(o.value==="__townhall__"){allEv.forEach(function(el){if((el.getAttribute("data-townhall")||"")==="1")n++;});}else{var ms=o.value.split(",").map(_slug);allEv.forEach(function(el){var cs=_slug(el.getAttribute("data-city")||"");for(var j=0;j<ms.length;j++){var m=ms[j];if(m&&cs.indexOf(m)>=0&&!(m==="malaga"&&cs.indexOf("velez")>=0)){n++;break;}}});}',
      'if(o.value==="__townhall__"){allEv.forEach(function(el){if((el.getAttribute("data-townhall")')

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail)))
    sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nAll pieces applied -> wrote", P)
