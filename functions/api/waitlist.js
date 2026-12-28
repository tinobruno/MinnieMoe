// Cloudflare Pages Function: POST /api/waitlist

export async function onRequestPost({ request, env }) {
  let body = {};
  try {
    body = await request.json();
  } catch (_) {}

  const email = String(body.email || '').trim().toLowerCase();
  if (!email.includes('@') || !email.includes('.') || email.length > 180) {
    return new Response(JSON.stringify({ ok: false, error: 'Invalid email' }), {
      status: 400,
      headers: { 'Content-Type': 'application/json' },
    });
  }

  if (env.MINNIE_KV) {
    const record = {
      email,
      os: String(body.os || 'unknown').slice(0, 32),
      source: String(body.source || 'web').slice(0, 32),
      country: request.headers.get('CF-IPCountry') || 'XX',
      ts: Date.now(),
    };
    await env.MINNIE_KV.put(`waitlist:${email}`, JSON.stringify(record));
  }

  return new Response(JSON.stringify({ ok: true }), {
    headers: { 'Content-Type': 'application/json' },
  });
}

