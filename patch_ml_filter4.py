#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter4.py  (DLR 2026-12-15) -- ML HERO redesign, Gemini spec VERBATIM
#  1  Top-Trending hero: scrolling carousel -> Gemini's static 3-up card grid,
#     using Gemini's EXACT classes + CSS (.cards-grid/.event-card/.trending-tag/
#     .poster-wrapper/.event-title/.event-meta/.cta-btn) populated from slide data.
#     Card eyebrow text = "TOP TRENDING".
#  2  Intro uses Gemini's .hero-description: "Current calendar includes <linked
#     acts> and more. ..." — each act name links + lands on that act in the calendar.
#  3  .heroact click handler (sets the search + lands cleanly).
# Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter4.py [path-to-build_site.py]
# ---------------------------------------------------------------------------
import sys
P = sys.argv[1] if len(sys.argv) > 1 else "Website/build_site.py"
s = open(P, encoding="utf-8").read()
orig = s
fail = []

def piece(name, anchor, new, sig):
    global s
    if sig in s:
        print("OK   %-22s (already applied)" % name); return
    if anchor not in s:
        print("FAIL %-22s (anchor not found)" % name); fail.append(name); return
    s = s.replace(anchor, new, 1); print("OK   %s" % name)

def span(name, start_mark, end_mark, new, sig):
    global s
    if sig in s:
        print("OK   %-22s (already applied)" % name); return
    i = s.find(start_mark)
    if i < 0: print("FAIL %-22s (start not found)" % name); fail.append(name); return
    j = s.find(end_mark, i)
    if j < 0: print("FAIL %-22s (end not found)" % name); fail.append(name); return
    s = s[:i] + new + s[j+len(end_mark):]; print("OK   %s" % name)

# 1) constants: kick label + Gemini's EXACT hero CSS (verbatim) + lead-in -----
CONSTS = (
'_TT_KICK2={"en":"TOP TRENDING","es":"TOP TENDENCIA","de":"TOP-TREND","fr":"TENDANCE","sv":"TOPPTREND","no":"TOPPTREND","da":"TOPTREND","fi":"TOP-TRENDI"}\n'
'_TT_GRID_CSS=('
"\"@import url('https://fonts.googleapis.com/css2?family=Anton&display=swap');\""
'".cards-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin:4px 0 32px}"'
'".event-card{background-color:#1e2d3f;border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;transition:transform 0.2s ease,border-color 0.2s ease}"'
'".event-card:hover{transform:translateY(-4px);border-color:rgba(230,126,34,0.5)}"'
'".trending-tag{font-size:11px;font-weight:700;letter-spacing:0.06em;color:#e67e22;text-transform:uppercase;margin-bottom:12px;display:flex;align-items:center;gap:6px}"'
'".poster-wrapper{width:100%;aspect-ratio:16 / 10;border-radius:10px;overflow:hidden;background-color:#0f172a;margin-bottom:18px}"'
'".poster-wrapper img{width:100%;height:100%;object-fit:cover;display:block}"'
"\".event-title{font-family:'Anton',sans-serif;font-size:28px;line-height:1.1;color:#e67e22;text-transform:uppercase;letter-spacing:0.02em;margin-bottom:8px}\""
'".event-meta{font-size:14px;color:#cbd5e1;margin-bottom:20px}"'
'".cta-btn{display:inline-block;align-self:flex-start;background-color:#d97724;color:#ffffff;text-decoration:none;font-size:12px;font-weight:700;letter-spacing:0.05em;text-transform:uppercase;padding:12px 20px;border-radius:999px;transition:background-color 0.2s ease}"'
'".cta-btn:hover{background-color:#c26518}"'
'".hero-description{max-width:780px;font-size:15px;line-height:1.6;color:#cbd5e1}"'
'".heroact{color:#e67e22;text-decoration:none;font-weight:600}.heroact:hover{text-decoration:underline}"'
'"@media (max-width:900px){.cards-grid{grid-template-columns:1fr}}")\n'
'LEAD_NEW={"en":"Current calendar includes","es":"El calendario actual incluye","de":"Der aktuelle Kalender umfasst","fr":"Le calendrier actuel inclut","sv":"Den aktuella kalendern inkluderar","no":"Den aktuelle kalenderen inkluderer","da":"Den aktuelle kalender inkluderer","fi":"Nykyinen kalenteri sisältää"}\n'
'def tt_hero_html(lang):'
)
piece("1-constants", "def tt_hero_html(lang):", CONSTS, "_TT_GRID_CSS=(")

# 2) hero render: carousel -> Gemini 3-up card grid (exact classes) ----------
GRID = (
'        kick=esc(_TT_KICK2.get(lang,_TT_KICK2["en"]))\n'
'        cards=[]\n'
'        for n,s in enumerate(sl):\n'
'            nm=s["name"]\n'
'            if isinstance(nm,dict): nm=nm.get(lang) or s.get("name_default") or nm.get("es","")\n'
'            tag="h1" if n==0 else "h2"\n'
'            if s.get("grid"):\n'
'                cta=(\'<a class="cta-btn" href="/\'+lang+\'/candlelight/#grid" data-tthero="1" data-tt="\'+s["id"]+\'" onclick="if(window.mlOpenGrid&amp;&amp;mlOpenGrid(\\\'cl\\\'))return false">\'+esc(btn)+\' &rarr;</a>\')\n'
'            else:\n'
'                cta=(\'<a class="cta-btn" href="\'+s["url"]+\'" target="_blank" rel="sponsored noopener" data-tthero="1" data-tt="\'+s["id"]+\'">\'+esc(btn)+\' &rarr;</a>\')\n'
'            cards.append(\'<article class="event-card" data-tt="\'+s["id"]+\'"><div>\'\n'
'                         \'<div class="trending-tag">&#128293; \'+kick+\'</div>\'\n'
'                         \'<div class="poster-wrapper"><img src="\'+s["photo"]+\'" alt="\'+esc(nm)+\'"\'+(\' loading="lazy"\' if n else \'\')+\'></div>\'\n'
'                         \'<\'+tag+\' class="event-title">\'+esc(nm.upper())+\'</\'+tag+\'>\'\n'
'                         \'<p class="event-meta">\'+esc(s["sub"].get(lang) or s["sub"]["en"])+\'</p></div>\'+cta+\'</article>\')\n'
"        return '<style>'+_TT_GRID_CSS+'</style><div class=\"cards-grid\">'+''.join(cards)+'</div>'"
)
span("2-hero-grid",
     '        kick=\'<div class="k">&#128293; \'+esc(_TT_KICK.get(lang,_TT_KICK["en"]))+\'</div>\'',
     "        return ''.join(out)", GRID, 'class="cards-grid">')

# 3) intro: Gemini .hero-description, reworded + linked act names -------------
INTRO = (
'        _after=INTRO_TAIL.get(lang,INTRO_TAIL["en"])\n'
'        _ai=_after.find("{acts}")\n'
'        _after=(_after[_ai+len("{acts}"):] if _ai>=0 else "").replace(\'{n}\',str(n)).replace(\'{win}\',esc(win.title()))\n'
'        _actlink=", ".join(\'<a class="heroact" href="/\'+lang+\'/#tickets" data-q="\'+esc(x)+\'">\'+esc(x)+\'</a>\' for x in _names[:8]) or esc("top touring acts")\n'
'        _tt=esc(LEAD_NEW.get(lang,LEAD_NEW["en"]))+\' \'+_actlink+_after\n'
'        _introHTML=\'<p class="hero-description rx-soft">\'+_tt+\'</p>\'+(\'\' if _tth else _buypill)'
)
span("3-intro-link",
     '        _tt=INTRO_TAIL.get(lang,INTRO_TAIL["en"])',
     "_introHTML='<p class=\"intro rx-soft\">'+_tt+'</p>'+('' if _tth else _buypill)",
     INTRO, '_actlink=", ".join(')

# 4) HOME_JS: .heroact click handler (filter + clean landing) ----------------
piece("4-heroact-js",
      "if(searchf)searchf.addEventListener('input',apply);",
      "if(searchf)searchf.addEventListener('input',apply);"
      "document.addEventListener('click',function(e){var a=e.target&&e.target.closest&&e.target.closest('.heroact');if(a){e.preventDefault();var q=a.getAttribute('data-q')||'';if(searchf){searchf.value=q;searchf.dispatchEvent(new Event('input',{bubbles:true}));}}},true);",
      "e.target.closest('.heroact')")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
if s == orig:
    print("\n(no changes needed)"); sys.exit(0)
open(P, "w", encoding="utf-8").write(s)
print("\nAll pieces applied -> wrote", P)
