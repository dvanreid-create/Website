#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter16.py  (DLR 2026-12-16) -- Hero polish round 2
#   1) Free icon: proper TICKET shape with inward V-notches + "0 EUR"
#      (replaces the plain rectangle from patch13 to match the Gemini design)
#   2) Card titles: all three render at ONE uniform size (the smallest that
#      fits the longest title) so they line up -- no more big/small mix
#   3) Poster images: tiny scale crop removes the thin navy edge band
#      top/bottom of each image
#   Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter16.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-16s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-16s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1); print("OK   %s" % name)

# 1) Free icon -> notched ticket ---------------------------------------------
piece("free-ticket-notch",
      'euroNo:\'<rect x="3" y="7.5" width="18" height="9" rx="2"/><line x1="9" y1="7.5" x2="9" y2="16.5" stroke-dasharray="1.5 1.4"/><text x="15.2" y="13.7" font-size="6.4" font-weight="800" text-anchor="middle">0&#8364;</text>\'',
      'euroNo:\'<path d="M5.3 8.2H18.7A1.6 1.6 0 0 1 20.3 9.8V11.1A1.45 1.45 0 0 0 20.3 13.9V14.2A1.6 1.6 0 0 1 18.7 15.8H5.3A1.6 1.6 0 0 1 3.7 14.2V13.9A1.45 1.45 0 0 0 3.7 11.1V9.8A1.6 1.6 0 0 1 5.3 8.2Z"/><text x="12" y="14.2" font-size="6.6" font-weight="800" text-anchor="middle">0&#8364;</text>\'',
      'A1.45 1.45 0 0 0 20.3 13.9')

# 2) uniform title size (all titles -> smallest fitted size) -----------------
piece("title-uniform",
      'function f(){var ts=document.querySelectorAll(".event-title");for(var i=0;i<ts.length;i++){var t=ts[i];t.style.fontSize="28px";var g=0;while(t.scrollWidth>t.clientWidth+1&&parseFloat(t.style.fontSize)>13&&g<60){t.style.fontSize=(parseFloat(t.style.fontSize)-0.5)+"px";g++;}}}',
      'function f(){var ts=document.querySelectorAll(".event-title");var mn=28;for(var i=0;i<ts.length;i++){var t=ts[i];t.style.fontSize="28px";var sz=28,g=0;while(t.scrollWidth>t.clientWidth+1&&sz>13&&g<60){sz-=0.5;t.style.fontSize=sz+"px";g++;}if(sz<mn)mn=sz;}for(var k=0;k<ts.length;k++){ts[k].style.fontSize=mn+"px";}}',
      'var mn=28;for(var i=0;i<ts.length;i++)')

# 3) crop the thin navy edge band off each poster ----------------------------
piece("poster-edge-crop",
      '.poster-wrapper img{width:100%;height:100%;object-fit:cover;display:block}',
      '.poster-wrapper img{width:100%;height:100%;object-fit:cover;display:block;transform:scale(1.10)}',
      'object-fit:cover;display:block;transform:scale(1.10)')

# 4) search chip: attach to the count (#cntlbl) -- .subbar does not exist on ML
piece("selchip-container",
      "var sub=document.querySelector('.subbar');if(!sub||!searchf)return;var box=document.getElementById('mlchips');if(!box){box=document.createElement('span');box.className='selchips';box.id='mlchips';sub.appendChild(box);}",
      "var cl=document.getElementById('cntlbl');var sub=cl?cl.parentNode:null;if(!sub||!searchf)return;var box=document.getElementById('mlchips');if(!box){box=document.createElement('span');box.className='selchips';box.id='mlchips';if(cl.nextSibling)sub.insertBefore(box,cl.nextSibling);else sub.appendChild(box);}",
      "var cl=document.getElementById('cntlbl');var sub=cl?cl.parentNode:null")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
