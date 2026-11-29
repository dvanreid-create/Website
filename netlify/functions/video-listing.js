// video-listing — self-serve "List your video on MLTV" purchase for malagalivepulse.com.
//
// One product: feature ONE YouTube video on the MLTV strip for 7 days — €19.99, ONE-TIME
// (Stripe mode=payment). Modelled on event-listing.js.
//
// Flow:
//   1) Validate the submission (+ Turnstile, fail-open). Extract the 11-char YouTube id.
//   2) YouTube oEmbed check: a private / removed / embedding-disabled video (401/403/404) is
//      REJECTED before any row or payment. A soft error is recorded as "could not verify".
//   3) Create a "Pending review" row in the Airtable "Video Listings" table (Feature from = today
//      Málaga, Feature until = +6 days = a 7-day run). An automation emails sofia@ for approve/decline.
//   4) Create a Stripe Checkout Session (mode=payment, €19.99). Returns { url } to redirect.
//   5) stripe-webhook.js flips "Paid" = TRUE on payment. merge_paid_videos.py injects ONLY
//      Approved + Paid rows (within their window) as Promoted clips at the front of MLTV.
//
// Netlify env: AIRTABLE_TOKEN, STRIPE_SECRET_KEY
// Optional:    AIRTABLE_BASE, SITE_URL, VIDEO_LISTING_CENTS, CURRENCY, TURNSTILE_SECRET,
//              VIDEO_LISTINGS_TABLE

const BASE     = process.env.AIRTABLE_BASE || "appRFxS65uKsCxc03";
const TABLE    = process.env.VIDEO_LISTINGS_TABLE || "Video Listings";
const SITE     = process.env.SITE_URL || "https://malagalivepulse.com";
const CENTS    = parseInt(process.env.VIDEO_LISTING_CENTS || "1999", 10);    // €19.99
const CURRENCY = (process.env.CURRENCY || "eur").toLowerCase();
const LANGS    = ["en","es","de","fr","sv","no","da","fi"];

const json = (code, obj) => ({ statusCode: code, headers: { "Content-Type": "application/json" }, body: JSON.stringify(obj) });
const t = (v) => (v == null ? "" : String(v).trim());

function ytId(u) {
  const m = String(u || "").match(/(?:youtu\.be\/|[?&]v=|\/shorts\/|\/embed\/|\/live\/)([A-Za-z0-9_-]{11})/);
  return m ? m[1] : "";
}
function madridToday() {
  const p = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Madrid", year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(new Date());
  const g = (ty) => (p.find((x) => x.type === ty) || {}).value;
  return g("year") + "-" + g("month") + "-" + g("day");
}
function addDays(ymd, n) {
  const d = new Date(ymd + "T12:00:00Z");
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

exports.handler = async (event) => {
  if (event.httpMethod !== "POST") return json(405, { error: "method" });
  const token  = t(process.env.AIRTABLE_TOKEN);
  const stripe = t(process.env.STRIPE_SECRET_KEY);
  if (!token || !stripe) { console.error("not configured"); return json(500, { error: "not configured" }); }

  let d = {};
  try { d = JSON.parse(event.body || "{}"); } catch { return json(400, { error: "bad json" }); }

  // ---- fields from list-video.html ----
  const artist = t(d.artist).slice(0, 160);
  const videoUrl = t(d.video_url || d.video).slice(0, 500);
  const where  = t(d.where).slice(0, 80);
  const name   = t(d.name).slice(0, 80);
  const email  = t(d.email);
  const lang   = LANGS.indexOf(t(d.lang).toLowerCase()) >= 0 ? t(d.lang).toLowerCase() : "en";
  const vid    = ytId(videoUrl);

  // ---- validation ----
  if (!artist || !videoUrl || !where || !name || !email) return json(400, { error: "missing required fields" });
  if (!vid) return json(400, { error: "badlink", reason: "not a YouTube link" });
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return json(400, { error: "bad email" });

  // ---- Cloudflare Turnstile (anti-bot) — fail-open if not configured ----
  const tsSecret = t(process.env.TURNSTILE_SECRET);
  if (tsSecret) {
    let okTs = false;
    try {
      const params = new URLSearchParams({ secret: tsSecret, response: t(d.turnstile) });
      const ip = (event.headers && (event.headers["x-nf-client-connection-ip"] || event.headers["client-ip"])) || "";
      if (ip) params.append("remoteip", ip);
      const vr = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: params });
      const vj = await vr.json(); okTs = !!(vj && vj.success);
    } catch (e) { console.error("turnstile verify error", e); okTs = false; }
    if (!okTs) return json(400, { error: "captcha" });
  }

  // ---- YouTube check: public, embeddable, and ≤ 5 minutes ----
  // If YOUTUBE_API_KEY is set, use the Data API (gives duration + status) and ENFORCE the 5-min cap;
  // otherwise fall back to oEmbed (validity/embeddability only, no length check). Private/removed/
  // embedding-disabled -> "badlink"; over the cap -> "toolong". A soft/transport error is not blocked.
  let linkStatus = "unchecked";
  const MAXSEC = parseInt(process.env.VIDEO_MAX_SECONDS || "300", 10);   // 5 minutes
  const ytKey  = t(process.env.YOUTUBE_API_KEY);
  const toSec  = (d) => { const m = /PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d || ""); return m ? (parseInt(m[1] || 0) * 3600 + parseInt(m[2] || 0) * 60 + parseInt(m[3] || 0)) : 0; };
  let checked = false;
  if (ytKey) {
    try {
      const ac = new AbortController(); const timer = setTimeout(() => ac.abort(), 8000);
      let dr;
      try { dr = await fetch("https://www.googleapis.com/youtube/v3/videos?part=contentDetails,status&id=" + vid + "&key=" + encodeURIComponent(ytKey), { signal: ac.signal }); }
      finally { clearTimeout(timer); }
      const dj = await dr.json();
      const item = (dj.items || [])[0];
      if (!item) return json(400, { error: "badlink", reason: "not found" });
      const st = item.status || {};
      if (st.privacyStatus && st.privacyStatus !== "public") return json(400, { error: "badlink", reason: "not public" });
      if (st.embeddable === false) return json(400, { error: "badlink", reason: "embedding disabled" });
      const secs = toSec((item.contentDetails || {}).duration);
      if (secs > MAXSEC) return json(400, { error: "toolong", seconds: secs, maxSeconds: MAXSEC });
      linkStatus = "OK (public, embeddable, " + Math.floor(secs / 60) + "m" + ("0" + (secs % 60)).slice(-2) + "s)";
      checked = true;
    } catch (e) { /* Data API hiccup -> fall through to oEmbed */ }
  }
  if (!checked) {
    try {
      const oe = "https://www.youtube.com/oembed?format=json&url=" + encodeURIComponent("https://www.youtube.com/watch?v=" + vid);
      const ac = new AbortController(); const timer = setTimeout(() => ac.abort(), 8000);
      let resp;
      try { resp = await fetch(oe, { method: "GET", signal: ac.signal, headers: { "User-Agent": "Mozilla/5.0 (compatible; MalagaLiveBot/1.0; +https://malagalivepulse.com)" } }); }
      finally { clearTimeout(timer); }
      const code = resp.status;
      if (code === 401 || code === 403 || code === 404) return json(400, { error: "badlink", status: code });
      if (code === 200) linkStatus = "OK (public & embeddable" + (ytKey ? "" : "; length not checked") + ")";
      else              linkStatus = "could not verify — HTTP " + code;
    } catch (e) {
      linkStatus = "could not verify — " + (e && e.name === "AbortError" ? "timeout" : "unreachable");
    }
  }

  // ---- 1) create the Pending-review row ----
  const from = madridToday();
  const until = addDays(from, 6);   // today + 6 = a 7-day run (inclusive)
  let recordId;
  const fields = {
    "Artist": artist, "YouTube link": videoUrl, "Based in": where,
    "Contact name": name, "Contact email": email,
    "Status": "Pending review", "Paid": false,
    "Feature from": from, "Feature until": until,
    "Language": lang, "Fee": CENTS / 100, "Link check": linkStatus
  };
  try {
    const r = await fetch("https://api.airtable.com/v0/" + BASE + "/" + encodeURIComponent(TABLE), {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ records: [{ fields }], typecast: true })
    });
    const j = await r.json();
    if (!r.ok) { console.error("airtable create", j); return json(502, { error: "airtable" }); }
    recordId = j.records[0].id;
  } catch (e) { console.error(e); return json(502, { error: "airtable" }); }

  // ---- 2) Stripe Checkout, ONE-TIME €19.99 ----
  const p = new URLSearchParams();
  p.append("mode", "payment");
  // AUTHORIZE ONLY — do NOT charge at checkout. The card is authorized (a hold); the money is captured
  // ONLY after Sofia marks the row "Approved" (listing-sweep.js captures) and voided if declined. This is
  // what makes the form's promise true: "charged ONLY if approved". (DLR 2026-11-28, legal.)
  p.append("payment_intent_data[capture_method]", "manual");
  p.append("managed_payments[enabled]", "false");
  p.append("payment_method_types[0]", "card");
  p.append("billing_address_collection", "required");
  p.append("tax_id_collection[enabled]", "true");
  p.append("allow_promotion_codes", "true");
  p.append("line_items[0][quantity]", "1");
  p.append("line_items[0][price_data][currency]", CURRENCY);
  p.append("line_items[0][price_data][unit_amount]", String(CENTS));
  p.append("line_items[0][price_data][product_data][name]", "Málaga Live — MLTV video listing (1 week)");
  p.append("line_items[0][price_data][product_data][description]", (artist + " · one week on MLTV").slice(0, 250));
  p.append("customer_email", email);
  p.append("success_url", SITE + "/list-video.html?paid=1");
  p.append("cancel_url", SITE + "/list-video.html?canceled=1");
  p.append("client_reference_id", recordId);
  p.append("metadata[airtable_id]", recordId);
  p.append("metadata[flow]", "video_listing");

  let session;
  try {
    const sr = await fetch("https://api.stripe.com/v1/checkout/sessions", {
      method: "POST",
      headers: { Authorization: "Bearer " + stripe, "Content-Type": "application/x-www-form-urlencoded" },
      body: p.toString()
    });
    const txt = await sr.text();
    try { session = JSON.parse(txt); } catch { session = null; }
    if (!sr.ok || !session || !session.url) { console.error("stripe error", sr.status, txt); return json(502, { error: "stripe" }); }
  } catch (e) { console.error("stripe request failed", e); return json(502, { error: "stripe" }); }

  // record the session id on the row (non-fatal)
  try {
    await fetch("https://api.airtable.com/v0/" + BASE + "/" + encodeURIComponent(TABLE) + "/" + recordId, {
      method: "PATCH",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ fields: { "Notes": "Stripe session " + session.id } })
    });
  } catch (e) { /* non-fatal */ }

  return json(200, { url: session.url });
};
