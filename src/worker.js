// Cloudflare Worker + Static Assets Entrypoint for minniemoe.ai (Wrangler v4)
// Serves /download/:os, /api/stats, /api/like, /api/waitlist, /api/admin
// and delegates all static files to ./public via env.ASSETS.

const DEFAULT_URLS = {
  windows: 'https://github.com/tinobruno/MinnieMoe/releases/latest/download/Minnie-Setup-v2.10-win-x64.exe',
  mac: 'https://github.com/tinobruno/MinnieMoe/releases/latest/download/Minnie-v2.10-macos-arm64.dmg',
};

function jsonRes(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
    },
  });
}

async function hashIp(ip, salt) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`${salt}:${ip}`));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

async function fetchGitHubReleaseCounts() {
  try {
    const res = await fetch('https://api.github.com/repos/tinobruno/MinnieMoe/releases?per_page=20', {
      headers: {
        'User-Agent': 'minniemoe-ai-worker',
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

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname;
    const method = request.method.toUpperCase();

    // 1. GET /download/windows | /download/mac
    if (method === 'GET' && (path === '/download/windows' || path === '/download/mac')) {
      const os = path.endsWith('/windows') ? 'windows' : 'mac';
      const targetUrl =
        (os === 'windows' ? env.WIN_INSTALLER_URL : env.MAC_INSTALLER_URL) || DEFAULT_URLS[os];

      if (env.MINNIE_KV) {
        const kv = env.MINNIE_KV;
        const country = request.headers.get('CF-IPCountry') || 'XX';
        const refHost = (() => {
          try {
            const r = request.headers.get('Referer');
            return r ? new URL(r).hostname : 'direct';
          } catch (_) {
            return 'direct';
          }
        })();

        const inc = async (key) => {
          const cur = parseInt((await kv.get(key)) || '0', 10) || 0;
          await kv.put(key, String(cur + 1));
        };

        ctx.waitUntil(
          Promise.all([
            inc('downloads:total'),
            inc(`downloads:${os}`),
            inc(`country:${country}`),
            inc(`ref:${refHost}`),
          ])
        );
      }

      return Response.redirect(targetUrl, 302);
    }

    // 2. GET /api/stats
    if (method === 'GET' && path === '/api/stats') {
      const gh = await fetchGitHubReleaseCounts();
      const kv = env.MINNIE_KV;
      if (!kv) {
        return jsonRes({
          downloads_total: gh.total,
          downloads_windows: gh.windows,
          downloads_mac: gh.mac,
          likes_total: 0,
          liked: false,
          checksums: env.RELEASE_CHECKSUMS || null,
        });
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

      return jsonRes({
        downloads_total: Math.max(parseInt(total || '0', 10) || 0, gh.total),
        downloads_windows: Math.max(parseInt(win || '0', 10) || 0, gh.windows),
        downloads_mac: Math.max(parseInt(mac || '0', 10) || 0, gh.mac),
        likes_total: parseInt(likes || '0', 10) || 0,
        liked: Boolean(likedMarker),
        checksums: env.RELEASE_CHECKSUMS || null,
      });
    }

    // 3. POST /api/like
    if (method === 'POST' && path === '/api/like') {
      const kv = env.MINNIE_KV;
      if (!kv) {
        return jsonRes({ ok: true, liked: true, likes_total: 1 });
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

      return jsonRes({ ok: true, liked, likes_total: likesTotal });
    }

    // 4. POST /api/waitlist
    if (method === 'POST' && path === '/api/waitlist') {
      let body = {};
      try {
        body = await request.json();
      } catch (_) {}

      const email = String(body.email || '').trim().toLowerCase();
      if (!email.includes('@') || !email.includes('.') || email.length > 180) {
        return jsonRes({ ok: false, error: 'Invalid email' }, 400);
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

      return jsonRes({ ok: true });
    }

    // 5. GET /api/admin?key=<ADMIN_KEY>
    if (method === 'GET' && path === '/api/admin') {
      const key = url.searchParams.get('key') || '';
      if (!env.ADMIN_KEY || key !== env.ADMIN_KEY) {
        return jsonRes({ error: 'Unauthorized' }, 401);
      }

      const kv = env.MINNIE_KV;
      if (!kv) {
        return jsonRes({ error: 'MINNIE_KV binding not configured' }, 500);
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

      return jsonRes({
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
      });
    }

    // 6. Static Assets fallback (./public)
    if (env.ASSETS) {
      return env.ASSETS.fetch(request);
    }

    return new Response('Not found', { status: 404 });
  },
};
