// Cloudflare Pages Function: POST /api/like

async function hashIp(ip, salt) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`${salt}:${ip}`));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

export async function onRequestPost({ request, env }) {
  const kv = env.MINNIE_KV;
  if (!kv) {
    return new Response(JSON.stringify({ ok: true, liked: true, likes_total: 1 }), {
      headers: { 'Content-Type': 'application/json' },
    });
  }

  let body = {};
  try {
    body = await request.json();
  } catch (_) {}

  const ip = request.headers.get('CF-Connecting-IP') || '0.0.0.0';
  const ipHash = await hashIp(ip, env.IP_HASH_SALT || 'minniemoe-ai4all-2026');
  const key = `like:${ipHash}`;

  const existing = await kv.get(key);
  let likesTotal = parseInt((await kv.get('likes:total')) || '0', 10) || 0;
  let liked = Boolean(existing);

  if (body.action === 'unlike' && existing) {
    await kv.delete(key);
    likesTotal = Math.max(0, likesTotal - 1);
    await kv.put('likes:total', String(likesTotal));
    liked = false;
  } else if (body.action !== 'unlike' && !existing) {
    await kv.put(key, String(Date.now()));
    likesTotal += 1;
    await kv.put('likes:total', String(likesTotal));
    liked = true;
  }

  return new Response(JSON.stringify({ ok: true, liked, likes_total: likesTotal }), {
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
  });
}

