#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter12.py  (DLR 2026-12-16) -- active-filter chip (Malaga Dine style)
#   Shows the active search term (e.g. the artist you clicked in the hero) as a
#   removable chip in the results header ("N MUSIC EVENTS ..."), exactly like
#   Malaga Dine's "22 restaurants  Asian x". Clicking the chip's x clears the
#   search -> back to the full list (prior state).
#   Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter12.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-12s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-12s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1); print("OK   %s" % name)

# 1) CSS: Dine-style chip (copied from malaga-dine .selchip) -------------------
piece("selchip-css",
      ".si{flex:1;min-width:230px;display:flex;align-items:center;gap:9px;background:#fff;border-radius:11px;padding:12px 15px;color:var(--mut);font-size:14px;}",
      ".si{flex:1;min-width:230px;display:flex;align-items:center;gap:9px;background:#fff;border-radius:11px;padding:12px 15px;color:var(--mut);font-size:14px;}"
      ".selchips{display:inline-flex;flex-wrap:wrap;gap:7px;align-items:center;margin-left:10px;vertical-align:middle}"
      ".selchip{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1px solid var(--line);border-radius:16px;padding:3px 5px 3px 11px;font-size:12.5px;font-weight:600;color:var(--navy);line-height:1.2}"
      ".selchip .selx{border:0;background:#eef1f3;color:#5f6b78;width:18px;height:18px;border-radius:50%;cursor:pointer;font-size:14px;line-height:1;display:inline-flex;align-items:center;justify-content:center;padding:0}"
      ".selchip .selx:hover{background:var(--coral);color:#fff}",
      ".selchip{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1px solid var(--line);border-radius:16px;padding:3px 5px 3px 11px")

# 2) JS: build the chip in the .subbar header, clear on x ----------------------
piece("selchip-js",
      "if(searchf)searchf.addEventListener('input',apply);",
      "if(searchf)searchf.addEventListener('input',apply);"
      "(function(){var sub=document.querySelector('.subbar');if(!sub||!searchf)return;"
      "var box=document.getElementById('mlchips');"
      "if(!box){box=document.createElement('span');box.className='selchips';box.id='mlchips';sub.appendChild(box);}"
      "function render(){box.innerHTML='';var v=searchf.value&&searchf.value.trim();if(!v)return;"
      "var c=document.createElement('span');c.className='selchip';c.appendChild(document.createTextNode(v+' '));"
      "var x=document.createElement('button');x.type='button';x.className='selx';x.innerHTML='&times;';x.setAttribute('aria-label','Clear');"
      "x.onclick=function(){searchf.value='';searchf.dispatchEvent(new Event('input',{bubbles:true}));};"
      "c.appendChild(x);box.appendChild(c);}"
      "searchf.addEventListener('input',render);render();})();",
      "var box=document.getElementById('mlchips');")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
