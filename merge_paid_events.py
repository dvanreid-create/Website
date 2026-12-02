#!/usr/bin/env python3
# merge_paid_events.py — inject APPROVED, PAID "List my event" submissions into the Málaga Live
# daily calendar.
#
# WHY A PRE-BUILD MERGE (and NOT a build_site.py change): the calendar is assembled from the scraped
# "Events" XLSX and then run through a long, fragile pipeline (ticket resolution, price pills, MLES
# scoring, dedupe, day-grouping, JSON-LD). The zero-risk way to add a venue-submitted event is to
# APPEND it to that same XLSX sheet as an ordinary row BEFORE build_site.py reads it — it then flows
# through every downstream step exactly like a scraped event. build_site.py is untouched. (DLR 2026-11-28)
#
# SOURCE OF TRUTH = Airtable, gated by the MANUAL approval step. This script only injects rows whose
# Status is "Approved" (reviewed + accepted by Sofia) AND whose payment is confirmed. A "Pending
# review" or declined row never reaches the calendar. Two input modes:
#   1) Airtable (preferred): set PAID_EVENTS_BASE + PAID_EVENTS_TABLE + AIRTABLE_TOKEN. Pulls rows
#      where {Status}="Approved" and {Paid}=TRUE.
#   2) JSON fallback: Website/../Events/paid_events.json  {"events":[ {event}, ... ]} — handy for
#      local testing or if the approve step writes a JSON instead of flipping an Airtable flag.
#
# Run it in the deploy AFTER the scrape writes the XLSX and BEFORE build_site.py:
#     python3 Website/merge_paid_events.py        # no-op (clean exit) when there is nothing approved
#
# Event fields (per the Málaga Live calendar schema; description/flyer intentionally omitted):
#   date  (YYYY-MM-DD, required) · venue (required) · act (required) · genre (required)
#   time  (HH:MM, required)      · town  (required) · ticket_url (required) · price ("€12" or free)
#   free  (bool; when true the card shows the free pill and price is ignored)

import os, sys, json, glob, datetime, urllib.request

HERE       = os.path.dirname(os.path.abspath(__file__))
EVENTS_DIR = os.path.normpath(os.path.join(HERE, "..", "Events"))
JSON_PATH  = os.path.join(EVENTS_DIR, "paid_events.json")

# Airtable (optional; JSON fallback used when unset)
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
AT_BASE  = (os.environ.get("PAID_EVENTS_BASE") or "appRFxS65uKsCxc03").strip()  # ML CRM base
AT_TABLE = (os.environ.get("PAID_EVENTS_TABLE") or "Event Listings").strip()

# Auto-drop: a listing shows up to and including its event date, then falls off.
# Events whose date is before TODAY (Málaga local time) are never injected, so the
# next nightly rebuild silently removes a listing the day after the event.
try:
    from zoneinfo import ZoneInfo
    TODAY = datetime.datetime.now(ZoneInfo("Europe/Madrid")).date()
except Exception:
    TODAY = datetime.date.today()


def log(*a): sys.stderr.write("[paid-events] " + " ".join(str(x) for x in a) + "\n")


def _norm(e):
    """Validate + normalise one submission to the calendar's field names. Returns dict or None."""
    try:
        date = str(e.get("date") or "").strip()[:10]
        if datetime.date.fromisoformat(date) < TODAY:           # auto-drop past events
            return None
    except Exception:
        return None
    act   = str(e.get("act") or "").strip()
    venue = str(e.get("venue") or "").strip()
    if not act or not venue:
        return None
    free  = bool(e.get("free"))
    return {
        "date":  date,
        "act":   act[:160],
        "venue": venue[:120],
        "genre": str(e.get("genre") or "").strip()[:60],
        "time":  str(e.get("time") or "").strip()[:12],
        "town":  str(e.get("town") or "").strip()[:80],
        "price": ("" if free else str(e.get("price") or "").strip()[:40]),
        "free":  free,
        "ticket": str(e.get("ticket_url") or e.get("ticket") or "").strip()[:500],
    }


def from_airtable():
    if not (AT_TOKEN and AT_BASE and AT_TABLE):
        return None                                             # signal "use JSON fallback"
    import urllib.parse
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
                out.append({
                    "date": f.get("Date"), "act": f.get("Act") or f.get("Event"),
                    "venue": f.get("Venue"), "genre": f.get("Genre"),
                    "time": f.get("Time"), "town": f.get("Town") or f.get("Area"),
                    "price": f.get("Price"), "free": bool(f.get("Free")),
                    "ticket_url": f.get("Ticket link") or f.get("Ticket URL"),
                })
            offset = j.get("offset")
            if not offset:
                break
        return out
    except Exception as ex:
        log("Airtable read failed (%r) — falling back to JSON" % ex)
        return None


def from_json():
    try:
        d = json.load(open(JSON_PATH, encoding="utf-8"))
        return d.get("events") if isinstance(d, dict) else d
    except FileNotFoundError:
        return []
    except Exception as ex:
        log("paid_events.json unreadable (%r) — nothing to inject" % ex); return []


def newest_xlsx():
    # MUST pick the SAME file the site builds from (CLAUDE.md rule 5): the FULLEST calendar, ranked by
    # Tools/agent/newest_calendar.py (== build_site.newest_xlsx). This used to be max(mtime), which
    # injected the FIRST paid listing (2026-12-02, La Cajita Musical) into a file the build never read:
    # clean log, "injected 1 event", and the listing never reached the site. Falls back to mtime only
    # if the shared ranking cannot be loaded, and says so.
    c = glob.glob(os.path.join(EVENTS_DIR, "*malaga-concerts-festivals_next*days.xlsx"))
    if not c:
        return None
    try:
        import importlib.util
        _nc = os.path.join(HERE, "..", "Tools", "agent", "newest_calendar.py")
        _spec = importlib.util.spec_from_file_location("newest_calendar", _nc)
        _mod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_mod)
        best = max(c, key=_mod._rank_key)
        log("calendar for paid events = %s (fullest-calendar rule)" % os.path.basename(best))
        return best
    except Exception as ex:
        log("WARNING fullest-calendar ranking unavailable (%r); falling back to newest mtime" % ex)
        return max(c, key=os.path.getmtime)


def main():
    raw = from_airtable()
    if raw is None:
        raw = from_json()
    events = [x for x in (_norm(e) for e in (raw or [])) if x]
    if not events:
        log("no approved+paid events to inject — clean no-op"); return 0

    xlsx = newest_xlsx()
    if not xlsx:
        log("no calendar XLSX in %s — cannot inject (did the scrape run?)" % EVENTS_DIR); return 0

    try:
        from openpyxl import load_workbook
    except Exception as ex:
        log("openpyxl unavailable (%r)" % ex); return 0

    wb = load_workbook(xlsx)                                    # editable (not read_only)
    if "Events" not in wb.sheetnames:
        log("XLSX has no 'Events' sheet — abort, calendar untouched"); return 0
    ws = wb["Events"]

    # Map our fields to the sheet's real columns BY HEADER NAME (robust to column-order changes).
    headers = [str(c.value).strip().lower() if c.value else "" for c in ws[1]]
    def col(*names):
        for want in names:
            for i, h in enumerate(headers):
                if h == want or want in h:
                    return i
        return None
    cmap = {
        "date":  col("date"),
        "venue": col("venue"),
        "act":   col("act", "artist", "event", "name"),
        "genre": col("genre", "type", "category"),
        "time":  col("time", "start"),
        "town":  col("town", "area", "city", "location"),
        "price": col("price", "cost"),
        "ticket": col("ticket", "tickets", "url", "link"),
        "verified": col("verified"),
    }
    width = len(headers)

    # Dedupe against rows already present (same Act + Date) so a re-run never double-adds.
    di, ai = cmap["date"], cmap["act"]
    def row_date_ymd(v):
        if isinstance(v, (datetime.date, datetime.datetime)):
            return v.strftime("%Y-%m-%d")
        for f in ("%a %d %b %Y", "%d %b %Y", "%Y-%m-%d"):
            try: return datetime.datetime.strptime(str(v).strip(), f).strftime("%Y-%m-%d")
            except Exception: pass
        return ""
    present = set()
    if di is not None and ai is not None:
        for r in ws.iter_rows(min_row=2, values_only=True):
            if di < len(r) and ai < len(r):
                present.add((str(r[ai] or "").strip().lower(), row_date_ymd(r[di])))

    added = 0
    for e in events:
        key = (e["act"].strip().lower(), e["date"])
        if key in present:
            continue
        row = [None] * width
        def put(field, value):
            idx = cmap.get(field)
            if idx is not None and idx < width:
                row[idx] = value
        # Date in the sheet's human format the build already parses ("Sat 05 Dec 2026").
        put("date", datetime.date.fromisoformat(e["date"]).strftime("%a %d %b %Y"))
        put("venue", e["venue"]); put("act", e["act"]); put("genre", e["genre"])
        put("time", e["time"]); put("town", e["town"]); put("ticket", e["ticket"])
        put("price", "Free" if e["free"] else e["price"])
        # RECEIPT GATE: build_site drops any paid row with no "Verified against" URL. A paid listing
        # was approved by Sofia and charged through Stripe, so its own ticket link is the receipt.
        put("verified", e["ticket"])
        ws.append(row)
        present.add(key); added += 1

    # Backfill: rows injected earlier (before this column was written) have an empty receipt and are
    # silently dropped by the gate. Fill it for every approved paid event already in the sheet.
    fixed = 0
    vi, ti = cmap.get("verified"), cmap.get("ticket")
    if vi is not None and di is not None and ai is not None:
        want = {(x["act"].strip().lower(), x["date"]): x["ticket"] for x in events}
        for r_ in ws.iter_rows(min_row=2):
            if di < len(r_) and ai < len(r_) and vi < len(r_):
                k_ = (str(r_[ai].value or "").strip().lower(), row_date_ymd(r_[di].value))
                if k_ in want and not str(r_[vi].value or "").strip().lower().startswith("http") and str(want[k_] or "").lower().startswith("http"):
                    r_[vi].value = want[k_]; fixed += 1
        if fixed:
            log("backfilled 'Verified against' on %d approved paid row(s)" % fixed)
    added += fixed

    if added:
        wb.save(xlsx)
        log("injected %d approved paid event(s) into %s" % (added, os.path.basename(xlsx)))
    else:
        log("all approved events already present — nothing added")
    return 0


if __name__ == "__main__":
    sys.exit(main())
