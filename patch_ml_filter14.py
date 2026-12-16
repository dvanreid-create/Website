#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter14.py  (DLR 2026-12-16) -- Hero cards: equal size + full-bleed
#   Fixes, to match the Gemini design exactly:
#     1) all 3 cards identical width/height  (long title can no longer widen
#        its own column -> images same size, titles on one straight line)
#     2) poster image stretches edge-to-edge left/right (no navy side gaps)
#     3) card clips the full-bleed image to its rounded corners
#   Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter14.py [path-to-build_site.py]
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

# 1) equal columns: repeat(3,1fr) -> repeat(3,minmax(0,1fr)) ------------------
piece("grid-equal",
      ".cards-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin:4px 0 32px}",
      ".cards-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin:4px 0 32px}",
      "repeat(3,minmax(0,1fr));gap:24px;margin:4px 0 32px}")

# 2) poster full-bleed left/right (cancel the card's 20px side padding) -------
piece("poster-fullbleed",
      ".poster-wrapper{width:100%;aspect-ratio:340 / 196;border-radius:0;overflow:hidden;background-color:#0f172a;margin-bottom:18px}",
      ".poster-wrapper{width:auto;margin-left:-20px;margin-right:-20px;aspect-ratio:340 / 196;border-radius:0;overflow:hidden;background-color:#1e2d3f;margin-bottom:11px}",
      "width:auto;margin-left:-20px;margin-right:-20px;aspect-ratio:340 / 196")

# 3) clip the full-bleed image to the card's rounded corners -----------------
piece("card-clip",
      ".event-card{background-color:#1e2d3f;border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;transition:transform 0.2s ease,border-color 0.2s ease}",
      ".event-card{background-color:#1e2d3f;border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:20px;overflow:hidden;display:flex;flex-direction:column;justify-content:space-between;transition:transform 0.2s ease,border-color 0.2s ease}",
      "padding:20px;overflow:hidden;display:flex;flex-direction:column")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
