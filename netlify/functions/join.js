// Adds a waitlist signup to Brevo. Runs on Netlify, so BREVO_API_KEY never reaches the browser.
// Required environment variables (set in Netlify, see README): BREVO_API_KEY, BREVO_LIST_ID.
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const json = (status, body) => ({
  statusCode: status,
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
});

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') return json(405, { error: 'POST only' });

  let data;
  try { data = JSON.parse(event.body || '{}'); } catch { return json(400, { error: 'bad json' }); }
  const email = String(data.email || '').trim().toLowerCase();
  const replaces = String(data.replaces || '').trim().toLowerCase();
  if (email.length > 254 || !EMAIL.test(email)) return json(400, { error: 'bad email' });

  const key = process.env.BREVO_API_KEY;
  const list = Number(process.env.BREVO_LIST_ID);
  if (!key || !list) return json(500, { error: 'Brevo is not configured' });

  const headers = { 'api-key': key, 'content-type': 'application/json', accept: 'application/json' };
  const api = 'https://api.brevo.com/v3/contacts';

  // Create the contact, or update it if it already exists (so repeat signups are harmless)
  const r = await fetch(api, {
    method: 'POST',
    headers,
    body: JSON.stringify({ email, listIds: [list], updateEnabled: true }),
  });
  if (!r.ok && r.status !== 204) return json(502, { error: 'Brevo refused the signup', status: r.status });

  // The signer changed their address: remove the old one so it stops getting emails
  if (replaces && replaces !== email && EMAIL.test(replaces)) {
    await fetch(`${api}/${encodeURIComponent(replaces)}`, { method: 'DELETE', headers }).catch(() => {});
  }

  return json(200, { ok: true });
};
