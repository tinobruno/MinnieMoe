// Cloudflare Pages Function: GET /api/stats
// Merges MINNIE_KV counters with live authoritative GitHub Release download_count
// from https://api.github.com/repos/tinobruno/MinnieMoe/releases (cached 60s at edge).

async function hashIp(ip, salt) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`${salt}:${ip}`));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

async function fetchGitHubReleaseCounts() {
  try {
    const res = await fetch('https://api.github.com/repos/tinobruno/MinnieMoe/releases?per_page=20', {
      headers: {
        'User-Agent': 'minniemoe-ai-stats',
        Accept: 'application/vnd.github+json',
      },
      cf: { cacheTtl: 60, cacheEverything: true },
    });
    if (!res.ok) return { total: 0, windows: 0, mac: 0 };
    const releases = await res.json();
    let total = 0;
    let windows = 0;
    let mac = 0;
    if (Array.isArray(releases)) {
      for (const rel of releases) {
        for (const asset of rel.assets || []) {
          const n = Number(asset.download_count || 0);
          const name = String(asset.name || '').toLowerCase();
          if (name.endsWith('.txt') || name.endsWith('.sha256')) continue;
          total += n;
          if (name.includes('win') || name.endsWith('.exe') || name.endsWith('.zip')) {
            windows += n;
          } else if (name.includes('mac') || name.endsWith('.dmg')) {
            mac += n;
          }
        }
      }
    }
    return { total, windows, mac };
  } catch (_) {
    return { total: 0, windows: 0, mac: 0 };
  }
}

export async function onRequestGet({ request, env }) {
  const gh = await fetchGitHubReleaseCounts();
  const kv = env.MINNIE_KV;

  if (!kv) {
    return new Response(
      JSON.stringify({
        downloads_total: gh.total,
        downloads_windows: gh.windows,
        downloads_mac: gh.mac,
        likes_total: 0,
        liked: false,
        checksums: env.RELEASE_CHECKSUMS || null,
      }),
      { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } }
    );
  }

  const ip = request.headers.get('CF-Connecting-IP') || '0.0.0.0';
  const ipHash = await hashIp(ip, env.IP_HASH_SALT || 'minniemoe-ai4all-2026');

  const [total, win, mac, likes, likedMarker] = await Promise.all([
    kv.get('downloads:total'),
    kv.get('downloads:windows'),
    kv.get('downloads:mac'),
    kv.get('likes:total'),
    kv.get(`like:${ipHash}`),
  ]);

  const kvTotal = parseInt(total || '0', 10) || 0;
  const kvWin = parseInt(win || '0', 10) || 0;
  const kvMac = parseInt(mac || '0', 10) || 0;

  return new Response(
    JSON.stringify({
      downloads_total: Math.max(kvTotal, gh.total),
      downloads_windows: Math.max(kvWin, gh.windows),
      downloads_mac: Math.max(kvMac, gh.mac),
      likes_total: parseInt(likes || '0', 10) || 0,
      liked: Boolean(likedMarker),
      checksums: env.RELEASE_CHECKSUMS || null,
    }),
    { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } }
  );
}
