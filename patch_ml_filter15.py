#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter15.py  (DLR 2026-12-16) -- Hero title: Gemini font + colour
#   To match the Gemini design exactly:
#     1) title font  Anton (ultra-heavy)  ->  Oswald 600 (narrower, lighter)
#     2) title colour  vivid coral #e8662a  ->  faded orange #ef8a4e
#        (measured from the interior of Gemini's title strokes)
#   Button fill stays coral (Gemini button measured ~#d75e2d = coral) -- untouched.
#   Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter15.py [path-to-build_site.py]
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

# 1) load Oswald instead of Anton for the hero grid --------------------------
piece("font-import",
      "@import url('https://fonts.googleapis.com/css2?family=Anton&display=swap');",
      "@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&display=swap');",
      "family=Oswald:wght@500;600;700")

# 2) title: Oswald 600, faded orange -----------------------------------------
piece("title-font-color",
      "event-title{font-family:'Anton',sans-serif;font-size:28px;line-height:1.15;color:var(--coral);text-transform:uppercase;letter-spacing:0.02em;margin-bottom:8px;white-space:nowrap;overflow:hidden}",
      "event-title{font-family:'Oswald',sans-serif;font-weight:600;font-size:28px;line-height:1.15;color:#ef8a4e;text-transform:uppercase;letter-spacing:0.02em;margin-bottom:8px;white-space:nowrap;overflow:hidden}",
      "font-family:'Oswald',sans-serif;font-weight:600;font-size:28px;line-height:1.15;color:#ef8a4e")

# 3) "TOP TRENDING" eyebrow: same faded peachy orange ------------------------
piece("eyebrow-color",
      "trending-tag{font-size:11px;font-weight:700;letter-spacing:0.06em;color:var(--coral);text-transform:uppercase;margin-bottom:12px;display:flex;align-items:center;gap:6px}",
      "trending-tag{font-size:11px;font-weight:700;letter-spacing:0.06em;color:#ef8a4e;text-transform:uppercase;margin-bottom:12px;display:flex;align-items:center;gap:6px}",
      "letter-spacing:0.06em;color:#ef8a4e;text-transform:uppercase")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
