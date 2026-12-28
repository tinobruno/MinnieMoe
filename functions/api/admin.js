// Cloudflare Pages Function: GET /api/admin?key=<ADMIN_KEY>

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const key = url.searchParams.get('key') || '';
  if (!env.ADMIN_KEY || key !== env.ADMIN_KEY) {
    return new Response(JSON.stringify({ error: 'Unauthorized' }), {
      status: 401,
      headers: { 'Content-Type': 'application/json' },
    });
  }

  const kv = env.MINNIE_KV;
  if (!kv) {
    return new Response(JSON.stringify({ error: 'MINNIE_KV binding not configured' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    });
  }

  const [total, win, mac, likes, waitlistKeys, countryKeys, refKeys] = await Promise.all([
    kv.get('downloads:total'),
    kv.get('downloads:windows'),
    kv.get('downloads:mac'),
    kv.get('likes:total'),
    kv.list({ prefix: 'waitlist:', limit: 200 }),
    kv.list({ prefix: 'country:', limit: 100 }),
    kv.list({ prefix: 'ref:', limit: 100 }),
  ]);

  const countries = await Promise.all(
    countryKeys.keys.map(async (k) => ({
      country: k.name.replace('country:', ''),
      downloads: parseInt((await kv.get(k.name)) || '0', 10),
    }))
  );
  countries.sort((a, b) => b.downloads - a.downloads);

  const referrers = await Promise.all(
    refKeys.keys.map(async (k) => ({
      referrer: k.name.replace('ref:', ''),
      downloads: parseInt((await kv.get(k.name)) || '0', 10),
    }))
  );
  referrers.sort((a, b) => b.downloads - a.downloads);

  const waitlist = await Promise.all(
    waitlistKeys.keys.map(async (k) => {
      try {
        return JSON.parse((await kv.get(k.name)) || '{}');
      } catch (_) {
        return { email: k.name.replace('waitlist:', '') };
      }
    })
  );

  return new Response(
    JSON.stringify({
      counters: {
        downloads_total: parseInt(total || '0', 10) || 0,
        downloads_windows: parseInt(win || '0', 10) || 0,
        downloads_mac: parseInt(mac || '0', 10) || 0,
        likes_total: parseInt(likes || '0', 10) || 0,
      },
      top_countries: countries,
      top_referrers: referrers,
      waitlist_count: waitlist.length,
      recent_waitlist: waitlist,
    }),
    { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } }
  );
}

