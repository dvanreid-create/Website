#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter6.py  (DLR 2026-12-16) -- ML hero: match Gemini's render exactly
#   Keeps Gemini's EXACT colours/fonts (#e67e22 title+tag, #d97724 CTA, #cbd5e1
#   text, Anton titles). Fixes only what deviated from Gemini's render:
#     1 all cards <h2>  (first card was <h1> -> fit() forced 48px/nowrap/cut-off,
#       and blew out column 1) -> 28px, equal columns, no cut-off
#     2 card order = Candlelight, Alabama Gospel, Concierto
#     3 posters = rectangles (border-radius 10px -> 0)
#     4 titles not clipped (Anton needs line-height headroom)
#     5 artist names = underlined links (not orange)
#     6 counter pill = Gemini's .event-pill colours
# Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter6.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-22s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-22s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1); print("OK   %s" % name)

# 1) all cards <h2> ---------------------------------------------------------
piece("1-all-h2",
      '            tag="h1" if n==0 else "h2"',
      '            tag="h2"  # all cards h2 (Gemini design)',
      'tag="h2"  # all cards h2 (Gemini design)')

# 2) card order = Gemini (Candlelight, Alabama Gospel, Concierto) ----------
piece("2-card-order",
      '    return [s for s in _TT_SLIDES if s["from"]<=_t<=s["until"]][:3]',
      '    _a=[s for s in _TT_SLIDES if s["from"]<=_t<=s["until"]]\n'
      '    _pri=["candlelight","gospel","soho","sinatra","cine"]\n'
      '    _a.sort(key=lambda s:_pri.index(s["id"]) if s["id"] in _pri else 99)\n'
      '    return _a[:3]',
      '_pri=["candlelight","gospel","soho"')

# 3) posters = rectangles (no rounding) -----------------------------------
piece("3-poster-rect",
      'aspect-ratio:16 / 10;border-radius:10px;overflow:hidden',
      'aspect-ratio:340 / 196;border-radius:0;overflow:hidden',
      'aspect-ratio:340 / 196;border-radius:0')

# 4) titles not clipped (Anton line-height headroom) ----------------------
piece("4-title-clip",
      'font-size:28px;line-height:1.1;color:#e67e22;text-transform:uppercase;letter-spacing:0.02em;margin-bottom:8px',
      'font-size:28px;line-height:1.25;color:#e67e22;text-transform:uppercase;letter-spacing:0.02em;margin-bottom:8px;padding-top:2px',
      'line-height:1.25;color:#e67e22')

# 5) artist names = underlined links (not orange) -------------------------
piece("5-heroact-underline",
      '.heroact{color:#e67e22;text-decoration:none;font-weight:600}.heroact:hover{text-decoration:underline}',
      '.heroact{color:inherit;text-decoration:underline;text-underline-offset:2px;font-weight:600}.heroact:hover{color:#ffffff}',
      '.heroact{color:inherit;text-decoration:underline')

# 6) counter pill = Gemini's .event-pill ----------------------------------
piece("6-pill",
      '"@media (max-width:900px){.cards-grid{grid-template-columns:1fr}}")',
      '".hero-eyebrow{background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.15);color:#cbd5e1;border-radius:999px;padding:6px 14px;font-size:12px;font-weight:600;letter-spacing:0.05em}"'
      '".hero-eyebrow .he-dot{width:8px;height:8px;background-color:#22c55e;border-radius:50%}"'
      '"@media (max-width:900px){.cards-grid{grid-template-columns:1fr}}")',
      '.hero-eyebrow{background:rgba(255,255,255,0.08)')

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nApplied -> wrote", P)
