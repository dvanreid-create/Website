#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter10.py  (DLR 2026-12-16) -- hero slide images -> landscape cards
#   Points the three Top-Trending slides at the new 16:10 landscape card images
#   (full poster readable, El Corte Ingles logo removed from Gospel, Candlelight
#   uncut). Pairs with patch4+patch6 (Gemini 3-up grid). The image files must be
#   placed in Website/assets/tiles/ (candlelight-hero.jpg, gospel-hero.jpg,
#   concierto-hero.jpg) before/with this deploy.
#   Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter10.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-14s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-14s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1); print("OK   %s" % name)

piece("gospel-img",
      '"photo":"/assets/tiles/alabama-gospel-choir-fycma-2026-hero.jpg"',
      '"photo":"/assets/tiles/gospel-hero.jpg"',
      '"photo":"/assets/tiles/gospel-hero.jpg"')

piece("soho-img",
      '"photo":"/assets/tiles/soho-christmas-concert-2026.jpg"',
      '"photo":"/assets/tiles/concierto-hero.jpg"',
      '"photo":"/assets/tiles/concierto-hero.jpg"')

piece("candlelight-img",
      '"photo":"https://applications-media.feverup.com/image/upload/f_auto,ar_15:8,c_fill/fever2/plan/photo/db5e6616-3f9a-11f0-9af7-a6a57dea6d84.jpg"',
      '"photo":"/assets/tiles/candlelight-hero.jpg"',
      '"photo":"/assets/tiles/candlelight-hero.jpg"')

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
