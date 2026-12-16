#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter8.py  (DLR 2026-12-16) -- ML Dates calendar: fit WITHOUT scroll
#   The #dateSheet modal was taller than the viewport, so Add to Calendar /
#   Add to Wishlist (at the bottom of the scrolling body) fell below the fold.
#   Fix: (a) tighten vertical size so the whole card fits in 92vh, and
#        (b) pin the action row (sticky bottom) so it is ALWAYS visible.
#   CSS-only; idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter8.py [path-to-build_site.py]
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

# 1) shorter day cells (46 -> 38px) : the grid is the tallest block ----------
piece("1-day-height",
      ".mlday{height:46px;",
      ".mlday{height:38px;",
      ".mlday{height:38px;")

# 2) tighter two-month grid padding + gap -------------------------------------
piece("2-wrap-pad",
      "gap:28px;padding:12px 24px 18px}",
      "gap:20px;padding:6px 24px 8px}",
      "gap:20px;padding:6px 24px 8px}")

# 3) tighter quick-pick row ---------------------------------------------------
piece("3-pre-pad",
      "gap:8px;align-items:center;padding:12px 24px;background:#eef4f9",
      "gap:8px;align-items:center;padding:8px 24px;background:#eef4f9",
      "align-items:center;padding:8px 24px;background:#eef4f9")

# 4) tighter month-tab nav ----------------------------------------------------
piece("4-nav-pad",
      "flex-wrap:wrap;padding:14px 24px 6px}",
      "flex-wrap:wrap;padding:8px 24px 4px}",
      "flex-wrap:wrap;padding:8px 24px 4px}")

# 5) tighter month header margin ---------------------------------------------
piece("5-monh-margin",
      ".mlmon-h{text-align:center;font-size:15px;font-weight:800;color:var(--navy);margin:4px 0 12px;",
      ".mlmon-h{text-align:center;font-size:15px;font-weight:800;color:var(--navy);margin:2px 0 8px;",
      "color:var(--navy);margin:2px 0 8px;")

# 6) tighter legend padding ---------------------------------------------------
piece("6-leg-pad",
      "color:var(--mut);padding:0 24px 14px}",
      "color:var(--mut);padding:2px 24px 8px}",
      "color:var(--mut);padding:2px 24px 8px}")

# 7) PIN the Add-to-Calendar / Add-to-Wishlist row (always visible) -----------
piece("7-act-sticky",
      ".mlcal-act{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:12px 24px 2px;border-top:1px solid var(--line)}",
      ".mlcal-act{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:10px 24px;border-top:1px solid var(--line);position:sticky;bottom:0;background:#fff;z-index:3}",
      "position:sticky;bottom:0;background:#fff;z-index:3}")

# 8) tighter footer (Clear / Show) -------------------------------------------
piece("8-foot-pad",
      "#dateSheet .mlsheet-f{padding:16px 24px;",
      "#dateSheet .mlsheet-f{padding:12px 24px;",
      "#dateSheet .mlsheet-f{padding:12px 24px;")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nAll pieces applied -> wrote", P)
