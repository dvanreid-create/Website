#!/usr/bin/env python3
"""Inject paid 'List your video on MLTV' submissions into the MLTV strip (Website/tv.json).

Runs on the box inside site_deploy.sh, AFTER refresh_tv.py has (re)written tv.json and BEFORE
build_site.py reads it. Reads the Airtable 'Video Listings' table for rows that are
Status=Approved AND Paid AND still inside their feature window (Feature until >= today, Málaga),
and PREPENDS them to tv.json's clips as Promoted front clips, so a paid video is guaranteed a
slot in the 6-clip strip for its 7 days. A past-window listing is simply not injected, so the
next nightly rebuild removes it automatically.

FAIL-SAFE: any error leaves tv.json exactly as it was (never crashes the build).

Env: AIRTABLE_TOKEN   (needs data.records:read)
     VIDEO_LISTINGS_BASE   (default appRFxS65uKsCxc03)
     VIDEO_LISTINGS_TABLE  (default "Video Listings")
"""
import os, sys, re, json, datetime, urllib.parse, urllib.request

HERE    = os.path.dirname(os.path.abspath(__file__))
TV_JSON = os.path.join(HERE, "tv.json")

def _airtable_token():
    """Env first; else the box secret file (cron jobs don't get AIRTABLE_TOKEN in their env — the
    mailers read it from this same file). Lets the merge work on the cron path, not just the push path."""
    t = (os.environ.get("AIRTABLE_TOKEN") or "").strip()
    if t:
        return t
    root = os.environ.get("ML_ROOT") or os.path.dirname(HERE)
    sec = os.environ.get("ML_SECRET") or os.path.join(root, "Metricool-API-token_SECRET_keep-private.txt")
    try:
        for ln in open(sec, encoding="utf-8"):
            ln = ln.strip()
            if ln.startswith("AIRTABLE_TOKEN="):
                return ln.split("=", 1)[1].strip()
    except Exception:
        pass
    return ""

AT_TOKEN = _airtable_token()
AT_BASE  = (os.environ.get("VIDEO_LISTINGS_BASE") or "appRFxS65uKsCxc03").strip()
AT_TABLE = (os.environ.get("VIDEO_LISTINGS_TABLE") or "Video Listings").strip()

try:
    from zoneinfo import ZoneInfo
    TODAY = datetime.datetime.now(ZoneInfo("Europe/Madrid")).date()
except Exception:
    TODAY = datetime.date.today()


def log(*a): sys.stderr.write("[paid-videos] " + " ".join(str(x) for x in a) + "\n")


def yt_id(u):
    m = re.search(r"(?:youtu\.be/|[?&]v=|/shorts/|/embed/|/live/)([A-Za-z0-9_-]{11})", str(u or ""))
    return m.group(1) if m else ""


def from_airtable():
    if not AT_TOKEN:
        return []
    formula = 'AND({Status}="Approved",{Paid}=TRUE())'
    url = ("https://api.airtable.com/v0/" + AT_BASE + "/" + urllib.parse.quote(AT_TABLE)
           + "?filterByFormula=" + urllib.parse.quote(formula) + "&pageSize=100")
    out, offset = [], None
    try:
        while True:
            u = url + ("&offset=" + offset if offset else "")
            req = urllib.request.Request(u, headers={"Authorization": "Bearer " + AT_TOKEN})
            j = json.load(urllib.request.urlopen(req, timeout=30))
            for rec in j.get("records", []):
                f = rec.get("fields", {})
                out.append(f)
            offset = j.get("offset")
            if not offset:
                break
        return out
    except Exception as ex:
        log("Airtable read failed (%r) — injecting nothing" % ex)
        return []


def to_clip(f):
    """Validate one Approved+Paid row and turn it into an MLTV clip, or None."""
    vid = yt_id(f.get("YouTube link") or f.get("YouTube") or "")
    act = str(f.get("Artist") or "").strip()
    if not vid or not act:
        return None
    # window check: show up to and including 'Feature until'
    until = str(f.get("Feature until") or "").strip()[:10]
    if until:
        try:
            if datetime.date.fromisoformat(until) < TODAY:
                return None
        except Exception:
            pass
    where = str(f.get("Based in") or "").strip()[:80]
    return {"act": act[:160], "yt": vid, "where": ("Promoted · " + where) if where else "Promoted", "promoted": True}


def main():
    clips = [c for c in (to_clip(f) for f in from_airtable()) if c]

    # de-dupe the current approved+paid set by video id, keep first
    seen, paid = set(), []
    for c in clips:
        if c["yt"] in seen:
            continue
        seen.add(c["yt"]); paid.append(c)

    # Paid videos lead the strip in ALPHABETICAL order (DLR 2026-11-28): the 6-clip pill window and the
    # side "All videos" list both take the promoted clips in the order they sit at the front of tv.json,
    # so sorting here is what makes the paid pills/list read A→Z. (The page JS re-sorts too, belt-and-braces.)
    paid.sort(key=lambda c: c["act"].strip().lower())

    if not os.path.exists(TV_JSON):
        if not paid:
            log("no tv.json and nothing approved+paid — nothing to do")
            return 0
        tv = {}
    else:
        try:
            tv = json.load(open(TV_JSON, encoding="utf-8"))
        except Exception as ex:
            log("tv.json unreadable (%r) — leaving as-is" % ex); return 0
    if not isinstance(tv, dict):
        tv = {}
    existing = [c for c in tv.get("clips", []) if isinstance(c, dict)]

    # Rebuild the clip list: STRIP every previously-injected promoted clip (so a video that was
    # deleted / un-approved / out of window DROPS on the next build, not just on a full refresh),
    # plus any clip that duplicates a current paid one, then PREPEND the current paid set.
    paid_ids  = {c["yt"] for c in paid}
    paid_acts = {c["act"].strip().lower() for c in paid}
    kept = [c for c in existing
            if not c.get("promoted")
            and c.get("yt") not in paid_ids
            and str(c.get("act", "")).strip().lower() not in paid_acts]

    new_clips = paid + kept
    if new_clips == existing:
        log("no change (%d promoted)" % len(paid))
        return 0
    tv["clips"] = new_clips
    try:
        json.dump(tv, open(TV_JSON, "w", encoding="utf-8"), ensure_ascii=False)
        log("promoted clips now: %s" % (", ".join(c["act"] for c in paid) or "(none)"))
    except Exception as ex:
        log("tv.json write failed (%r) — left unchanged" % ex)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as ex:
        log("fatal (%r) — no-op" % ex)
        sys.exit(0)
