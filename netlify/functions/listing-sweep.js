// listing-sweep — the money step for the self-serve listings (DLR 2026-11-28, LEGAL).
//
// Both "List my event" (€9.99) and "List your video on MLTV" (€19.99) AUTHORIZE the card at checkout
// (Stripe manual capture) — NOTHING is charged yet. This scheduled function is what actually moves money,
// and it does so ONLY on an explicit human decision recorded in Airtable:
//
//   Status = "Approved"  -> CAPTURE the PaymentIntent  -> the customer is charged -> set Paid = TRUE
//   Status = "Declined"  -> CANCEL  the PaymentIntent  -> the hold is released    -> never charged
//   Status = "Pending review" -> do nothing (waiting on Sofia)
//
// It reads the live PaymentIntent status first, so it is fully idempotent (safe to run every few minutes
// and safe to re-run): an already-captured PI is just recorded, an expired/cancelled hold is marked, and
// a wrong charge is impossible because capture only ever fires on a row a human set to "Approved".
//
// Stripe card authorizations expire after ~7 days — if Sofia hasn't approved by then the hold drops on
// Stripe's side (status -> canceled) and this marks the row "auth_expired" (customer never charged).
//
// Runs on a Netlify schedule (see netlify.toml). Uses the SAME Netlify env the other functions use:
//   AIRTABLE_TOKEN (data.records:read + write), STRIPE_SECRET_KEY.  No new secret, nothing on the box.
// Optional: AIRTABLE_BASE, VIDEO_LISTINGS_TABLE, PAID_EVENTS_TABLE.

const BASE = process.env.AIRTABLE_BASE || "appRFxS65uKsCxc03";
const TABLES = [
  process.env.VIDEO_LISTINGS_TABLE || "Video Listings",
  process.env.PAID_EVENTS_TABLE || "Event Listings",
];

const atHeaders = (token) => ({ Authorization: "Bearer " + token, "Content-Type": "application/json" });

async function atList(token, table) {
  // only the rows that carry a live hold awaiting a decision
  const formula = encodeURIComponent('{Capture state}="authorized"');
  const url = "https://api.airtable.com/v0/" + BASE + "/" + encodeURIComponent(table) +
              "?filterByFormula=" + formula + "&pageSize=100";
  const out = [];
  let offset = null;
  do {
    const u = url + (offset ? "&offset=" + offset : "");
    const r = await fetch(u, { headers: atHeaders(token) });
    if (!r.ok) { console.error("[sweep] list failed", table, r.status, await r.text()); return out; }
    const j = await r.json();
    (j.records || []).forEach((rec) => out.push(rec));
    offset = j.offset;
  } while (offset);
  return out;
}

async function atPatch(token, table, recId, fields) {
  const r = await fetch("https://api.airtable.com/v0/" + BASE + "/" + encodeURIComponent(table) + "/" + recId, {
    method: "PATCH",
    headers: atHeaders(token),
    body: JSON.stringify({ fields, typecast: true }),
  });
  if (!r.ok) console.error("[sweep] patch failed", table, recId, r.status, await r.text());
  return r.ok;
}

async function stripeGet(skey, pi) {
  const r = await fetch("https://api.stripe.com/v1/payment_intents/" + encodeURIComponent(pi), {
    headers: { Authorization: "Bearer " + skey },
  });
  const j = await r.json().catch(() => null);
  return { ok: r.ok, status: r.status, body: j };
}

async function stripePost(skey, pi, action) {
  // action = "capture" | "cancel"
  const r = await fetch("https://api.stripe.com/v1/payment_intents/" + encodeURIComponent(pi) + "/" + action, {
    method: "POST",
    headers: { Authorization: "Bearer " + skey, "Content-Type": "application/x-www-form-urlencoded" },
  });
  const j = await r.json().catch(() => null);
  return { ok: r.ok, status: r.status, body: j };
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
// On the first paid transition (go-live), start the 7-day paid run the day AFTER
// the video goes live — the go-live day itself is free. So the run is go-live
// through go-live+7 inclusive (1 free launch day + 7 paid days).
function goLiveRun() {
  const go = madridToday();
  return { "Feature from": go, "Feature until": addDays(go, 7) };
}

exports.handler = async () => {
  const token = (process.env.AIRTABLE_TOKEN || "").trim();
  const skey = (process.env.STRIPE_SECRET_KEY || "").trim();
  if (!token || !skey) { console.error("[sweep] not configured (need AIRTABLE_TOKEN + STRIPE_SECRET_KEY)"); return { statusCode: 500, body: "not configured" }; }

  const summary = { captured: 0, voided: 0, expired: 0, waiting: 0, errors: 0 };

  for (const table of TABLES) {
    let rows = [];
    try { rows = await atList(token, table); } catch (e) { console.error("[sweep] list error", table, e); continue; }

    for (const rec of rows) {
      const f = rec.fields || {};
      const wasPaid = !!f["Paid"]; // only set the paid run on the first transition to Paid
      const status = String(f["Status"] || "").trim();
      const pi = String(f["Stripe PI"] || "").trim();
      try {
        if (!pi) { await atPatch(token, table, rec.id, { "Capture state": "error: no PaymentIntent" }); summary.errors++; continue; }

        // Pending review -> nothing to do yet.
        if (status !== "Approved" && status !== "Declined") { summary.waiting++; continue; }

        // Read the live hold first (idempotent + avoids double-capture errors).
        const g = await stripeGet(skey, pi);
        if (!g.ok) { console.error("[sweep] stripe get failed", pi, g.status, g.body && g.body.error); summary.errors++; continue; }
        const pstat = (g.body && g.body.status) || "";

        if (pstat === "succeeded") {
          // already captured — just reconcile Airtable.
          await atPatch(token, table, rec.id, { "Capture state": "captured", "Paid": true, ...(wasPaid ? {} : goLiveRun()) });
          summary.captured++;
          continue;
        }
        if (pstat === "canceled") {
          // hold already gone: either we voided it, or it expired before approval.
          await atPatch(token, table, rec.id, { "Capture state": status === "Declined" ? "voided" : "auth_expired" });
          if (status === "Declined") summary.voided++; else summary.expired++;
          continue;
        }
        if (pstat === "requires_capture") {
          if (status === "Approved") {
            const c = await stripePost(skey, pi, "capture");
            if (c.ok && c.body && c.body.status === "succeeded") {
              await atPatch(token, table, rec.id, { "Capture state": "captured", "Paid": true, ...(wasPaid ? {} : goLiveRun()) });
              summary.captured++;
            } else {
              console.error("[sweep] capture failed", pi, c.status, c.body && c.body.error);
              summary.errors++;
            }
          } else { // Declined
            const c = await stripePost(skey, pi, "cancel");
            if (c.ok) {
              await atPatch(token, table, rec.id, { "Capture state": "voided" });
              summary.voided++;
            } else {
              console.error("[sweep] cancel failed", pi, c.status, c.body && c.body.error);
              summary.errors++;
            }
          }
          continue;
        }
        // Any other PI status (requires_payment_method / requires_action / processing): leave for next run.
        console.warn("[sweep] PI not actionable yet", pi, pstat, "status=", status);
        summary.waiting++;
      } catch (e) {
        console.error("[sweep] row error", table, rec.id, e);
        summary.errors++;
      }
    }
  }

  console.log("[sweep]", JSON.stringify(summary));
  return { statusCode: 200, body: JSON.stringify(summary) };
};
