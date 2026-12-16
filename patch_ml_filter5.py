#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# patch_ml_filter5.py  (DLR 2026-12-15) -- Wishlist "Clear all" (one click)
#   Adds a localized "Clear all" button to the Wishlist drawer so a multi-day
#   calendar add (or any batch) can be emptied in one click instead of tapping
#   the "x" on each event. Reuses the existing load/save/updBadge/render pipeline.
# Idempotent; refuses to write on any failure.
# Usage:  python3 patch_ml_filter5.py [path-to-build_site.py]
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

# 1) localized "Clear all" dict (after _WISH_BACK_ML) ------------------------
piece("1-clearall-dict",
      '"fi":"↓ Takaisin siihen kohtaan"}',
      '"fi":"↓ Takaisin siihen kohtaan"}\n'
      '_WISH_CLEARALL_ML={"en":"Clear all","es":"Vaciar todo","de":"Alle löschen","fr":"Tout effacer","sv":"Rensa alla","no":"Tøm alle","da":"Ryd alle","fi":"Tyhjennä kaikki"}',
      '_WISH_CLEARALL_ML=')

# 2) inject clearall into window.MLWISH -------------------------------------
piece("2-clearall-cfg",
      "+ ',back:' + json.dumps(_WISH_BACK_ML.get(lang,_WISH_BACK_ML[\"en\"])) + '};</script>')",
      "+ ',back:' + json.dumps(_WISH_BACK_ML.get(lang,_WISH_BACK_ML[\"en\"]))"
      " + ',clearall:' + json.dumps(_WISH_CLEARALL_ML.get(lang,_WISH_CLEARALL_ML[\"en\"])) + '};</script>')",
      "',clearall:' + json.dumps(_WISH_CLEARALL_ML")

# 3) render(): add the Clear all button above the list ----------------------
piece("3-clearall-render",
      "  b.innerHTML=backHtml+h;",
      "  var _clr='<button class=\"wishclearall\" type=\"button\">'+esc(C.clearall||\"Clear all\")+'</button>';b.innerHTML=backHtml+_clr+h;",
      "backHtml+_clr+h")

# 4) delegated click handler for Clear all ----------------------------------
piece("4-clearall-click",
      '  var rm=e.target.closest(".wishrm");if(rm){',
      '  var ca=e.target.closest(".wishclearall");if(ca){e.preventDefault();save([]);updBadge();render();return;}\n'
      '  var rm=e.target.closest(".wishrm");if(rm){',
      '.wishclearall");if(ca)')

# 5) CSS for the Clear all button -------------------------------------------
piece("5-clearall-css",
      "  .wishrm:hover{color:var(--coral)}",
      "  .wishrm:hover{color:var(--coral)}\n"
      "  .wishclearall{display:block;margin:0 0 8px auto;background:none;border:0;color:var(--mut);font-size:12.5px;font-weight:700;cursor:pointer;text-decoration:underline;text-underline-offset:2px;font-family:inherit;padding:2px 4px}\n"
      "  .wishclearall:hover{color:var(--coral)}",
      ".wishclearall{display:block")

if fail:
    print("\n*** %d piece(s) FAILED: %s -- file NOT written ***" % (len(fail), ", ".join(fail))); sys.exit(1)
open(P, "w", encoding="utf-8").write(s)
print("\nAll pieces applied -> wrote", P)
