#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter13.py  (DLR 2026-12-16) -- Free circle: 0-euro TICKET icon
#   Replaces the "euro with a slash" Free icon with a ticket showing "0EUR":
#     - new icon = ticket outline + perforation + "0 EUR" text
#     - the diagonal slash overlay is removed
#     - the "0 EUR" text is filled (coral, white when selected)
#   Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter13.py [path-to-build_site.py]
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

# 1) new icon: ticket + "0 EUR" ----------------------------------------------
piece("free-ticket-icon",
      'euroNo:\'<path d="M17.6 6.3a7 7 0 1 0 0 11.4"/><path d="M3.4 10.2h9.6M3.4 13.6h8.6"/>\'',
      'euroNo:\'<rect x="3" y="7.5" width="18" height="9" rx="2"/><line x1="9" y1="7.5" x2="9" y2="16.5" stroke-dasharray="1.5 1.4"/><text x="15.2" y="13.7" font-size="6.4" font-weight="800" text-anchor="middle">0&#8364;</text>\'',
      '<text x="15.2" y="13.7" font-size="6.4" font-weight="800"')

# 2) remove the diagonal slash overlay ---------------------------------------
piece("free-slash-off",
      "#mlc-free .cc::after{content:'';position:absolute;left:50%;top:50%;width:52px;height:2px;background:var(--coral);transform:translate(-50%,-50%) rotate(-45deg);border-radius:2px}",
      "#mlc-free .cc::after{content:none}",
      "#mlc-free .cc::after{content:none}")

# 3) make the "0 EUR" text filled (coral / white when selected) --------------
piece("free-text-fill",
      "#mlc-free .cc svg{width:30px;height:30px}",
      "#mlc-free .cc svg{width:30px;height:30px}#mlc-free .cc svg text{fill:var(--coral);stroke:none}#mlc-free.on .cc svg text{fill:#fff}",
      "#mlc-free .cc svg text{fill:var(--coral);stroke:none}")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
