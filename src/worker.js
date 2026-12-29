// Cloudflare Worker + Static Assets Entrypoint for minniemoe.ai (Wrangler v4)
// Serves /download/:os, /api/stats, /api/like, /api/waitlist, /api/admin
// and delegates all static files to ./public via env.ASSETS.

const DEFAULT_URLS = {
  windows: 'https://github.com/tinobruno/MinnieMoe/releases/latest/download/Minnie-Setup-v2.10-win-x64.exe',
  mac: 'https://github.com/tinobruno/MinnieMoe/releases/latest/download/Minnie-v2.10-macos-arm64.dmg',
  linux: 'https://github.com/tinobruno/MinnieMoe/releases/latest/download/Minnie-v2.10-linux-amd64.deb',
};

const BOT_UA_RE =
  /bot|crawl|spider|slurp|archiver|curl|wget|python|go-http-client|java\/|axios|node-fetch|undici|headless|phantom|lighthouse|pagespeed|gtmetrix|facebookexternalhit|facebot|linkedinbot|twitterbot|slackbot|discordbot|whatsapp|telegrambot|applebot|bingpreview|embedly|quora|pinterest|uptimerobot|pingdom|statuscake|datadog|censys|shodan|zgrab|scanner/i;

function isBotOrPrefetch(request) {
  const ua = (request.headers.get('User-Agent') || '').trim();
  if (!ua || ua.length < 12 || BOT_UA_RE.test(ua)) return true;

  const purpose = (
    request.headers.get('Purpose') ||
    request.headers.get('Sec-Purpose') ||
    request.headers.get('X-Purpose') ||
    request.headers.get('X-Moz') ||
    ''
  ).toLowerCase();
  if (purpose.includes('prefetch') || purpose.includes('preview') || purpose.includes('prerender')) {
    return true;
  }
  return false;
}

function usesGitHubReleases(env) {
  const w = (env.WIN_INSTALLER_URL || DEFAULT_URLS.windows).toLowerCase();
  const m = (env.MAC_INSTALLER_URL || DEFAULT_URLS.mac).toLowerCase();
  const l = (env.LINUX_INSTALLER_URL || DEFAULT_URLS.linux).toLowerCase();
  return (
    w.includes('github.com/tinobruno/minniemoe/') ||
    m.includes('github.com/tinobruno/minniemoe/') ||
    l.includes('github.com/tinobruno/minniemoe/')
  );
}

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
    if (!res.ok) {
      return { ok: false, hasReleases: false, hasWin: false, hasMac: false, hasLinux: false, total: 0, windows: 0, mac: 0, linux: 0 };
    }
    const releases = await res.json();
    let total = 0;
    let windows = 0;
    let mac = 0;
    let linux = 0;
    let hasAssets = false;
    let hasWin = false;
    let hasMac = false;
    let hasLinux = false;
    if (Array.isArray(releases)) {
      for (const rel of releases) {
        if (rel.draft) continue;
        for (const asset of rel.assets || []) {
          const name = String(asset.name || '').toLowerCase();
          if (name.endsWith('.txt') || name.endsWith('.sha256') || name.endsWith('.md')) continue;
          hasAssets = true;
          const n = Number(asset.download_count || 0);
          total += n;
          if (name.includes('linux') || name.endsWith('.deb') || name.endsWith('.tar.gz') || name.endsWith('.appimage')) {
            hasLinux = true;
            linux += n;
          } else if (name.includes('win') || name.endsWith('.exe') || name.endsWith('.zip')) {
            hasWin = true;
            windows += n;
          } else if (name.includes('mac') || name.endsWith('.dmg')) {
            hasMac = true;
            mac += n;
          }
        }
      }
    }
    return { ok: true, hasReleases: hasAssets, hasWin, hasMac, hasLinux, total, windows, mac, linux };
  } catch (_) {
    return { ok: false, hasReleases: false, hasWin: false, hasMac: false, hasLinux: false, total: 0, windows: 0, mac: 0, linux: 0 };
  }
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname;
    const method = request.method.toUpperCase();

    // 1. GET/HEAD /download/windows | /download/mac | /download/linux
    if (
      (method === 'GET' || method === 'HEAD') &&
      (path === '/download/windows' || path === '/download/mac' || path === '/download/linux')
    ) {
      const os = path.endsWith('/windows') ? 'windows' : path.endsWith('/mac') ? 'mac' : 'linux';
      const targetUrl =
        (os === 'windows'
          ? env.WIN_INSTALLER_URL
          : os === 'mac'
            ? env.MAC_INSTALLER_URL
            : env.LINUX_INSTALLER_URL) || DEFAULT_URLS[os];

      // Only log human GET clicks in MINNIE_KV (skip crawlers/prefetchers/HEAD, and skip missing OS assets / 404s)
      if (method === 'GET' && env.MINNIE_KV && !isBotOrPrefetch(request)) {
        ctx.waitUntil(
          (async () => {
            if (usesGitHubReleases(env)) {
              const gh = await fetchGitHubReleaseCounts();
              if (gh.ok) {
                const osReady = os === 'windows' ? gh.hasWin : os === 'mac' ? gh.hasMac : gh.hasLinux;
                if (!gh.hasReleases || !osReady) return; // Asset not uploaded yet — don't count 404 clicks
              }
            }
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

            await Promise.all([
              inc('downloads:total'),
              inc(`downloads:${os}`),
              inc(`country:${country}`),
              inc(`ref:${refHost}`),
            ]);
          })()
        );
      }

      return Response.redirect(targetUrl, 302);
    }

    // 2. GET /api/stats
    // Combines instant bot-filtered MINNIE_KV human clicks with GitHub Releases download_count
    // via Math.max() once a real release asset exists (auto-purging pre-release 404 hits).
    if (method === 'GET' && path === '/api/stats') {
      const gh = await fetchGitHubReleaseCounts();
      const ghMode = usesGitHubReleases(env);
      const kv = env.MINNIE_KV;

      if (!kv) {
        return jsonRes({
          downloads_total: gh.total,
          downloads_windows: gh.windows,
          downloads_mac: gh.mac,
          downloads_linux: gh.linux,
          likes_total: 0,
          liked: false,
          checksums: env.RELEASE_CHECKSUMS || null,
        });
      }

      const ip = request.headers.get('CF-Connecting-IP') || '0.0.0.0';
      const ipHash = await hashIp(ip, env.IP_HASH_SALT || 'minniemoe-ai4all-2026');

      const [total, win, mac, lin, likes, likedMarker] = await Promise.all([
        kv.get('downloads:total'),
        kv.get('downloads:windows'),
        kv.get('downloads:mac'),
        kv.get('downloads:linux'),
        kv.get('likes:total'),
        kv.get(`like:${ipHash}`),
      ]);

      const kvTotal = parseInt(total || '0', 10) || 0;
      const kvWin = parseInt(win || '0', 10) || 0;
      const kvMac = parseInt(mac || '0', 10) || 0;
      const kvLin = parseInt(lin || '0', 10) || 0;

      // Auto-purge any pre-release crawler hits stored in KV before the first GitHub Release exists
      const preReleaseEmpty = ghMode && gh.ok && !gh.hasReleases;
      if (preReleaseEmpty && (kvTotal > 0 || kvWin > 0 || kvMac > 0 || kvLin > 0)) {
        ctx.waitUntil(
          Promise.all([
            kv.put('downloads:total', '0'),
            kv.put('downloads:windows', '0'),
            kv.put('downloads:mac', '0'),
            kv.put('downloads:linux', '0'),
          ])
        );
      }

      const pubWin = preReleaseEmpty ? 0 : Math.max(kvWin, gh.windows);
      const pubMac = preReleaseEmpty ? 0 : Math.max(kvMac, gh.mac);
      const pubLin = preReleaseEmpty ? 0 : Math.max(kvLin, gh.linux);
      const pubTotal = preReleaseEmpty ? 0 : Math.max(kvTotal, gh.total, pubWin + pubMac + pubLin);

      return jsonRes({
        downloads_total: pubTotal,
        downloads_windows: pubWin,
        downloads_mac: pubMac,
        downloads_linux: pubLin,
        likes_total: parseInt(likes || '0', 10) || 0,
        liked: Boolean(likedMarker),
        checksums: env.RELEASE_CHECKSUMS || null,
      });
    }

    // 3. POST /api/like
    if (method === 'POST' && path === '/api/like') {
      if (isBotOrPrefetch(request)) {
        return jsonRes({ ok: false, error: 'Automated requests ignored' }, 403);
      }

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

    // 5. GET /api/admin?key=<ADMIN_KEY>[&reset_downloads=1]
    if (method === 'GET' && path === '/api/admin') {
      const key = url.searchParams.get('key') || '';
      if (!env.ADMIN_KEY || key !== env.ADMIN_KEY) {
        return jsonRes({ error: 'Unauthorized' }, 401);
      }

      const kv = env.MINNIE_KV;
      if (!kv) {
        return jsonRes({ error: 'MINNIE_KV binding not configured' }, 500);
      }

      if (url.searchParams.get('reset_downloads') === '1') {
        const [cKeys, rKeys] = await Promise.all([
          kv.list({ prefix: 'country:', limit: 200 }),
          kv.list({ prefix: 'ref:', limit: 200 }),
        ]);
        await Promise.all([
          kv.put('downloads:total', '0'),
          kv.put('downloads:windows', '0'),
          kv.put('downloads:mac', '0'),
          ...cKeys.keys.map((k) => kv.delete(k.name)),
          ...rKeys.keys.map((k) => kv.delete(k.name)),
        ]);
      }

      const [gh, total, win, mac, likes, waitlistKeys, countryKeys, refKeys] = await Promise.all([
        fetchGitHubReleaseCounts(),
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
        github_release_downloads: {
          has_releases: gh.hasReleases,
          total: gh.total,
          windows: gh.windows,
          mac: gh.mac,
        },
        kv_click_counters: {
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
