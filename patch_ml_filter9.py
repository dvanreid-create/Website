#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter9.py  (DLR 2026-12-16) -- Venues circle: highlight when active
#   The Venues circle is an <a class="mlcirc"> nav link with NO id and NO active
#   class, so it never highlights. Its href already toggles (goes to the venues
#   page, and back to /#tickets when you're already there). This adds:
#     - id="mlc-ven"
#     - the "on" class when you're on the venues page (ONVEN)
#   Result: on the venues page the circle is highlighted (orange); clicking it
#   returns to events and it de-highlights. (Genres + Areas already highlight.)
#   Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter9.py [path-to-build_site.py]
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

piece("ven-highlight",
      'a.className="mlcirc";a.href=(ONVEN?',
      'a.className="mlcirc"+(ONVEN?" on":"");a.id="mlc-ven";a.href=(ONVEN?',
      'a.id="mlc-ven"')

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
