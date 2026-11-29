// event-listing — self-serve "List my event" purchase for malagalivepulse.com.
//
// One product: list ONE music event in the Málaga Live daily calendar — €9.99, ONE-TIME
// (Stripe mode=payment). No tiers, no caps, no subscription. Adapted from create-ad-checkout.js.
//
// Flow:
//   1) Validate the submission (+ Turnstile, fail-open).
//   2) Create a "Pending review" row in the Airtable "Event Listings" table. An Airtable
//      automation on new Pending-review rows emails sofia@malagalivepulse.com for approve/decline.
//   3) Create a Stripe Checkout Session (mode=payment, €9.99). Returns { url } to redirect.
//   4) stripe-webhook.js flips the row's "Paid" = TRUE on payment (still "Pending review" until
//      Sofia approves). merge_paid_events.py injects ONLY Approved + Paid rows into the calendar.
//
// Netlify env: AIRTABLE_TOKEN, STRIPE_SECRET_KEY
// Optional:    AIRTABLE_BASE, SITE_URL, EVENT_LISTING_CENTS, CURRENCY, TURNSTILE_SECRET,
//              PAID_EVENTS_TABLE

const BASE     = process.env.AIRTABLE_BASE || "appRFxS65uKsCxc03";          // ML CRM base
const TABLE    = process.env.PAID_EVENTS_TABLE || "Event Listings";
const SITE     = process.env.SITE_URL || "https://malagalivepulse.com";
const CENTS    = parseInt(process.env.EVENT_LISTING_CENTS || "999", 10);    // €9.99
const CURRENCY = (process.env.CURRENCY || "eur").toLowerCase();
const LANGS    = ["en","es","de","fr","sv","no","da","fi"];

const json = (code, obj) => ({ statusCode: code, headers: { "Content-Type": "application/json" }, body: JSON.stringify(obj) });
const t = (v) => (v == null ? "" : String(v).trim());

exports.handler = async (event) => {
  if (event.httpMethod !== "POST") return json(405, { error: "method" });
  const token  = t(process.env.AIRTABLE_TOKEN);
  const stripe = t(process.env.STRIPE_SECRET_KEY);
  if (!token || !stripe) { console.error("not configured"); return json(500, { error: "not configured" }); }

  let d = {};
  try { d = JSON.parse(event.body || "{}"); } catch { return json(400, { error: "bad json" }); }

  // ---- fields from list-event.html ----
  const act    = t(d.act).slice(0, 160);
  const venue  = t(d.venue).slice(0, 120);
  const town   = t(d.town).slice(0, 80);
  const date   = t(d.date).slice(0, 10);
  const time   = t(d.time).slice(0, 12);
  const genre  = t(d.genre).slice(0, 60);
  const free   = false;                       // free events are not accepted — paid listings only
  const price  = t(d.price).slice(0, 40);
  const ticket = t(d.ticket_url || d.ticket).slice(0, 500);
  const name   = t(d.name).slice(0, 80);
  const email  = t(d.email);
  const lang   = LANGS.indexOf(t(d.lang).toLowerCase()) >= 0 ? t(d.lang).toLowerCase() : "en";

  // ---- validation (mirrors the form's required set) ----
  if (!act || !venue || !town || !date || !time || !genre || !price || !ticket || !name || !email)
    return json(400, { error: "missing required fields" });
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || isNaN(Date.parse(date))) return json(400, { error: "bad date" });
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return json(400, { error: "bad email" });
  if (!/^https?:\/\/\S+\.\S+/i.test(ticket)) return json(400, { error: "bad ticket link" });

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

  // ---- ticket-link reachability check ----
  // GET the link (browser UA, 8s timeout). A clearly-dead link (404/410) is REJECTED before
  // any row or payment, so the venue fixes it first. A site that blocks bots (401/403/429) or a
  // network/timeout error is NOT blocked — it is recorded as "could not verify" for Sofia to judge.
  let linkStatus = "unchecked";
  try {
    const ac = new AbortController();
    const timer = setTimeout(() => ac.abort(), 8000);
    let resp;
    try {
      resp = await fetch(ticket, {
        method: "GET", redirect: "follow", signal: ac.signal,
        headers: { "User-Agent": "Mozilla/5.0 (compatible; MalagaLiveBot/1.0; +https://malagalivepulse.com)" }
      });
    } finally { clearTimeout(timer); }
    const code = resp.status;
    if (code === 404 || code === 410) return json(400, { error: "badlink", status: code });
    if (code >= 200 && code < 400)            linkStatus = "OK (" + code + ")";
    else if (code === 401 || code === 403 || code === 429) linkStatus = "could not verify — site blocked the check (" + code + ")";
    else                                       linkStatus = "could not verify — HTTP " + code;
  } catch (e) {
    linkStatus = "could not verify — " + (e && e.name === "AbortError" ? "timeout" : "unreachable");
  }

  // ---- 1) create the Pending-review row ----
  let recordId;
  const fields = {
    "Act": act, "Venue": venue, "Town": town, "Date": date, "Time": time, "Genre": genre,
    "Price": price || undefined, "Free": free, "Ticket link": ticket, "Link check": linkStatus,
    "Contact name": name, "Contact email": email,
    "Status": "Pending review", "Paid": false, "Language": lang, "Fee": CENTS / 100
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

  // ---- 2) Stripe Checkout, ONE-TIME €9.99 ----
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
  p.append("line_items[0][price_data][product_data][name]", "Málaga Live — event listing");
  p.append("line_items[0][price_data][product_data][description]", (act + " · " + venue + " · " + date).slice(0, 250));
  p.append("customer_email", email);
  p.append("success_url", SITE + "/list-event.html?paid=1");
  p.append("cancel_url", SITE + "/list-event.html?canceled=1");
  p.append("client_reference_id", recordId);
  p.append("metadata[airtable_id]", recordId);
  p.append("metadata[flow]", "event_listing");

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
