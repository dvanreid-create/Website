#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter11.py  (DLR 2026-12-16) -- ML hero final polish to match Gemini
#   1 brand orange: hero title + eyebrow + CTA use var(--coral) (#E8662A), not
#     Gemini's generic #e67e22/#d97724
#   2 titles never wrap: white-space:nowrap + auto-shrink JS so every title
#     fits ONE line (max 28px). This also removes the button gap (uniform cards).
#   Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter11.py [path-to-build_site.py]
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

# 1) event-title: brand colour + nowrap + clip (auto-fit JS controls size) -----
piece("title-brand-nowrap",
      ".event-title{font-family:'Anton',sans-serif;font-size:28px;line-height:1.25;color:#e67e22;text-transform:uppercase;letter-spacing:0.02em;margin-bottom:8px;padding-top:2px}",
      ".event-title{font-family:'Anton',sans-serif;font-size:28px;line-height:1.15;color:var(--coral);text-transform:uppercase;letter-spacing:0.02em;margin-bottom:8px;white-space:nowrap;overflow:hidden}",
      "color:var(--coral);text-transform:uppercase;letter-spacing:0.02em;margin-bottom:8px;white-space:nowrap")

# 2) eyebrow brand colour -----------------------------------------------------
piece("eyebrow-brand",
      "letter-spacing:0.06em;color:#e67e22;text-transform:uppercase;margin-bottom:12px",
      "letter-spacing:0.06em;color:var(--coral);text-transform:uppercase;margin-bottom:12px",
      "letter-spacing:0.06em;color:var(--coral);text-transform:uppercase;margin-bottom:12px")

# 3) CTA brand colour ---------------------------------------------------------
piece("cta-brand",
      "align-self:flex-start;background-color:#d97724;color:#ffffff;text-decoration:none",
      "align-self:flex-start;background-color:var(--coral);color:#ffffff;text-decoration:none",
      "align-self:flex-start;background-color:var(--coral);color:#ffffff")

piece("cta-brand-hover",
      ".cta-btn:hover{background-color:#c26518}",
      ".cta-btn:hover{background-color:#cf561f}",
      ".cta-btn:hover{background-color:#cf561f}")

# 4) auto-fit script: shrink each title until it fits ONE line ----------------
piece("title-autofit",
      'return \'<style>\'+_TT_GRID_CSS+\'</style><div class="cards-grid">\'+\'\'.join(cards)+\'</div>\'',
      'return \'<style>\'+_TT_GRID_CSS+\'</style><div class="cards-grid">\'+\'\'.join(cards)+\'</div>\''
      '+\'<script>(function(){function f(){var ts=document.querySelectorAll(".event-title");'
      'for(var i=0;i<ts.length;i++){var t=ts[i];t.style.fontSize="28px";'
      'var g=0;while(t.scrollWidth>t.clientWidth+1&&parseFloat(t.style.fontSize)>13&&g<60){'
      't.style.fontSize=(parseFloat(t.style.fontSize)-0.5)+"px";g++;}}}'
      'if(document.fonts&&document.fonts.ready){document.fonts.ready.then(f);}'
      'f();window.addEventListener("resize",f);window.addEventListener("load",f);})();</script>\'',
      '<script>(function(){function f(){var ts=document.querySelectorAll(".event-title")')

# 5) Candlelight CTA -> Fever buy page for the event (not the on-site grid) ----
piece("candlelight-fever",
      '"name_default":"Candlelight Christmas","grid":True,',
      '"name_default":"Candlelight Christmas","url":"https://fever.pxf.io/c/7440720/1928078/16345?prodsku=364215&u=https%3A%2F%2Ffeverup.com%2Fm%2F364215&intsrc=CATF_15532",',
      'prodsku=364215')

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
