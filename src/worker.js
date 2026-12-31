// Cloudflare Worker + Static Assets Entrypoint for minniemoe.ai (Wrangler v4)
// Serves /download/:os, /api/version, /api/stats, /api/like, /api/waitlist, /api/admin
// and delegates all static files to ./public via env.ASSETS.

const DEFAULT_VERSION = '2.11.1';
const DEFAULT_URLS = {
  windows: 'https://github.com/tinobruno/MinnieMoe/releases/download/v2.11.1/Minnie-Setup-v2.11.1-win-x64.exe',
  mac: 'https://github.com/tinobruno/MinnieMoe/releases/download/v2.10.1/Minnie-v2.10.1-macos-arm64.dmg',
  linux: 'https://github.com/tinobruno/MinnieMoe/releases/download/v2.10.1/Minnie-v2.10.1-linux-amd64.deb',
};

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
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

function jsonRes(payload, status = 200, withCors = false) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      ...(withCors ? CORS_HEADERS : {}),
    },
  });
}

async function hashIp(ip, salt) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`${salt}:${ip}`));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

function cleanSemver(tag) {
  return String(tag || '').trim().replace(/^[vV]+/, '') || DEFAULT_VERSION;
}

function parseSemverTuple(ver) {
  const clean = cleanSemver(ver).split('-')[0];
  const parts = clean.split('.').map((n) => parseInt(n, 10) || 0);
  return [parts[0] || 0, parts[1] || 0, parts[2] || 0];
}

function compareSemver(a, b) {
  const ta = parseSemverTuple(a);
  const tb = parseSemverTuple(b);
  for (let i = 0; i < 3; i++) {
    if (ta[i] !== tb[i]) return ta[i] - tb[i];
  }
  return 0;
}

function extractSha256ForAsset(asset, releaseBody) {
  // 1. GitHub REST API native digest field ("sha256:<64-hex>")
  const digest = String(asset.digest || '').trim().toLowerCase();
  if (digest.startsWith('sha256:') && /^[0-9a-f]{64}$/.test(digest.slice(7))) {
    return digest.slice(7);
  }
  // 2. Fallback: match "<64-hex>  <asset.name>" in release markdown body
  if (releaseBody && asset.name) {
    const escaped = String(asset.name).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const re = new RegExp(`\\b([0-9a-fA-F]{64})\\s+\\*?${escaped}\\b`);
    const m = String(releaseBody).match(re);
    if (m && m[1]) return m[1].toLowerCase();
  }
  return '';
}

function summarizeReleaseBody(body) {
  if (!body) return '';
  const lines = String(body)
    .split(/\r?\n/)
    .map((l) => l.replace(/^[#>*\-\s]+/, '').trim())
    .filter((l) => l && !/^[0-9a-f]{64}\s+/i.test(l) && !l.startsWith('|'));
  return lines.slice(0, 3).join(' • ').slice(0, 280);
}

async function fetchGitHubReleaseSnapshot() {
  const empty = {
    ok: false,
    hasReleases: false,
    hasWin: false,
    hasMac: false,
    hasLinux: false,
    total: 0,
    windows: 0,
    mac: 0,
    linux: 0,
    latestTag: `v${DEFAULT_VERSION}`,
    latestVersion: DEFAULT_VERSION,
    latestName: `Minnie v${DEFAULT_VERSION}`,
    publishedAt: '',
    summary: '',
    releaseUrl: 'https://github.com/tinobruno/MinnieMoe/releases/latest',
    latestAssets: { windows: null, windows_portable: null, mac: null, linux: null, linux_portable: null },
    checksumLines: [],
  };

  try {
    const res = await fetch('https://api.github.com/repos/tinobruno/MinnieMoe/releases?per_page=100', {
      headers: {
        'User-Agent': 'minniemoe-ai-worker',
        Accept: 'application/vnd.github+json',
      },
      cf: { cacheTtl: 60, cacheEverything: true },
    });
    if (!res.ok) return empty;
    const releases = await res.json();
    if (!Array.isArray(releases)) return empty;

    // Sort non-draft releases newest SemVer / published_at first
    const published = releases
      .filter((r) => r && !r.draft && !r.prerelease)
      .sort((a, b) => {
        const cmp = compareSemver(b.tag_name, a.tag_name);
        if (cmp !== 0) return cmp;
        return Date.parse(b.published_at || 0) - Date.parse(a.published_at || 0);
      });

    let total = 0;
    let windows = 0;
    let mac = 0;
    let linux = 0;
    let hasAssets = false;
    let hasWin = false;
    let hasMac = false;
    let hasLinux = false;

    const latestAssets = { windows: null, windows_portable: null, mac: null, linux: null, linux_portable: null };

    // Sum download counts across ALL non-draft releases (including pre-releases if any)
    for (const rel of releases) {
      if (!rel || rel.draft) continue;
      for (const asset of rel.assets || []) {
        const name = String(asset.name || '');
        const low = name.toLowerCase();
        if (low.endsWith('.txt') || low.endsWith('.sha256') || low.endsWith('.md') || low.endsWith('.sig')) continue;
        hasAssets = true;
        const n = Number(asset.download_count || 0);
        total += n;
        if (low.includes('linux') || low.endsWith('.deb') || low.endsWith('.tar.gz') || low.endsWith('.appimage')) {
          hasLinux = true;
          linux += n;
        } else if (low.includes('win') || low.endsWith('.exe') || low.endsWith('.zip')) {
          hasWin = true;
          windows += n;
        } else if (low.includes('mac') || low.endsWith('.dmg') || low.endsWith('.pkg')) {
          hasMac = true;
          mac += n;
        }
      }
    }

    // Resolve the newest installer asset per OS (scanning newest published release first)
    for (const rel of published) {
      const tag = String(rel.tag_name || `v${DEFAULT_VERSION}`);
      const ver = cleanSemver(tag);
      const body = String(rel.body || '');
      for (const asset of rel.assets || []) {
        const name = String(asset.name || '');
        const low = name.toLowerCase();
        if (!asset.browser_download_url) continue;
        const info = {
          version: ver,
          tag,
          filename: name,
          direct_url: asset.browser_download_url,
          sha256: extractSha256ForAsset(asset, body),
          size_bytes: Number(asset.size || 0),
          published_at: rel.published_at || '',
        };
        if (!latestAssets.windows && low.endsWith('.exe') && (low.includes('setup') || low.includes('minnie') || low.includes('moecher'))) {
          latestAssets.windows = info;
        } else if (!latestAssets.windows_portable && low.endsWith('.zip') && low.includes('win')) {
          latestAssets.windows_portable = info;
        } else if (!latestAssets.mac && low.endsWith('.dmg')) {
          latestAssets.mac = info;
        } else if (!latestAssets.linux && low.endsWith('.deb')) {
          latestAssets.linux = info;
        } else if (!latestAssets.linux_portable && low.includes('linux') && (low.endsWith('.tar.gz') || low.endsWith('.appimage'))) {
          latestAssets.linux_portable = info;
        }
      }
    }
    if (!latestAssets.linux && latestAssets.linux_portable) {
      latestAssets.linux = latestAssets.linux_portable;
    }

    const head = published[0] || null;
    const checksumLines = [];
    const seenChecksums = new Set();
    for (const key of ['windows', 'windows_portable', 'mac', 'linux', 'linux_portable']) {
      const a = latestAssets[key];
      if (a && a.sha256 && !seenChecksums.has(a.filename)) {
        seenChecksums.add(a.filename);
        checksumLines.push(`${a.sha256}  ${a.filename}`);
      }
    }

    return {
      ok: true,
      hasReleases: hasAssets,
      hasWin,
      hasMac,
      hasLinux,
      total,
      windows,
      mac,
      linux,
      latestTag: head ? String(head.tag_name || `v${DEFAULT_VERSION}`) : `v${DEFAULT_VERSION}`,
      latestVersion: head ? cleanSemver(head.tag_name) : DEFAULT_VERSION,
      latestName: head ? String(head.name || head.tag_name || `Minnie v${DEFAULT_VERSION}`) : `Minnie v${DEFAULT_VERSION}`,
      publishedAt: head ? String(head.published_at || '') : '',
      summary: head ? summarizeReleaseBody(head.body) : '',
      releaseUrl: head && head.html_url ? head.html_url : 'https://github.com/tinobruno/MinnieMoe/releases/latest',
      latestAssets,
      checksumLines,
    };
  } catch (_) {
    return empty;
  }
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname;
    const method = request.method.toUpperCase();

    if (method === 'OPTIONS' && path === '/api/version') {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }

    // 0. GET /api/version — Anonymous Zero-Telemetry Release & SHA-256 Feed for Minnie Update Checker
    if ((method === 'GET' || method === 'HEAD') && path === '/api/version') {
      const gh = await fetchGitHubReleaseSnapshot();
      const buildOsEntry = (osKey, fallbackUrl) => {
        const found = gh.latestAssets[osKey];
        if (found) {
          return {
            version: found.version,
            tag: found.tag,
            filename: found.filename,
            url: `https://minniemoe.ai/download/${osKey === 'windows_portable' ? 'windows' : osKey}`,
            direct_url: found.direct_url,
            sha256: found.sha256 || '',
            size_bytes: found.size_bytes || 0,
            published_at: found.published_at || gh.publishedAt || '',
          };
        }
        return {
          version: gh.latestVersion || DEFAULT_VERSION,
          tag: gh.latestTag || `v${DEFAULT_VERSION}`,
          filename: fallbackUrl.split('/').pop() || '',
          url: `https://minniemoe.ai/download/${osKey === 'windows_portable' ? 'windows' : osKey}`,
          direct_url: fallbackUrl,
          sha256: '',
          size_bytes: 0,
          published_at: gh.publishedAt || '',
        };
      };

      return jsonRes(
        {
          ok: true,
          latest_version: gh.latestVersion || DEFAULT_VERSION,
          tag: gh.latestTag || `v${DEFAULT_VERSION}`,
          release_name: gh.latestName || `Minnie v${gh.latestVersion || DEFAULT_VERSION}`,
          published_at: gh.publishedAt || '',
          summary: gh.summary || '',
          release_url: gh.releaseUrl || 'https://github.com/tinobruno/MinnieMoe/releases/latest',
          assets: {
            windows: buildOsEntry('windows', env.WIN_INSTALLER_URL || DEFAULT_URLS.windows),
            ...(gh.latestAssets.windows_portable ? { windows_portable: gh.latestAssets.windows_portable } : {}),
            mac: buildOsEntry('mac', env.MAC_INSTALLER_URL || DEFAULT_URLS.mac),
            linux: buildOsEntry('linux', env.LINUX_INSTALLER_URL || DEFAULT_URLS.linux),
            ...(gh.latestAssets.linux_portable ? { linux_portable: gh.latestAssets.linux_portable } : {}),
          },
        },
        200,
        true
      );
    }

    // 1. GET/HEAD /download/windows | /download/mac | /download/linux
    // Dynamically resolves the newest published GitHub Release asset for that OS so visitors
    // always receive the latest version without overwriting old release tags.
    if (
      (method === 'GET' || method === 'HEAD') &&
      (path === '/download/windows' || path === '/download/mac' || path === '/download/linux')
    ) {
      const os = path.endsWith('/windows') ? 'windows' : path.endsWith('/mac') ? 'mac' : 'linux';
      const gh = await fetchGitHubReleaseSnapshot();
      const dynamicAsset = gh.ok ? gh.latestAssets[os] : null;
      const fallbackUrl =
        (os === 'windows'
          ? env.WIN_INSTALLER_URL
          : os === 'mac'
            ? env.MAC_INSTALLER_URL
            : env.LINUX_INSTALLER_URL) || DEFAULT_URLS[os];
      const targetUrl = (dynamicAsset && dynamicAsset.direct_url) || fallbackUrl;

      // Only log human GET clicks in MINNIE_KV (skip crawlers/prefetchers/HEAD, and skip missing OS assets / 404s)
      if (method === 'GET' && env.MINNIE_KV && !isBotOrPrefetch(request)) {
        ctx.waitUntil(
          (async () => {
            if (gh.ok) {
              const osReady = os === 'windows' ? gh.hasWin : os === 'mac' ? gh.hasMac : gh.hasLinux;
              if (!gh.hasReleases || !osReady) return; // Asset not uploaded yet — don't count 404 clicks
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
    // Monotonically combines cumulative GitHub Releases download_count (across ALL tags),
    // optional historical baseline offsets, bot-filtered MINNIE_KV clicks, and stored high-water marks
    // so lifetime downloads strictly accumulate forever and never reset on updates.
    if (method === 'GET' && path === '/api/stats') {
      const gh = await fetchGitHubReleaseSnapshot();
      const kv = env.MINNIE_KV;
      const autoChecksums =
        env.RELEASE_CHECKSUMS || (gh.checksumLines.length > 0 ? gh.checksumLines.join('\n') : null);

      if (!kv) {
        return jsonRes({
          downloads_total: gh.total,
          downloads_windows: gh.windows,
          downloads_mac: gh.mac,
          downloads_linux: gh.linux,
          likes_total: 0,
          liked: false,
          latest_version: gh.latestVersion || DEFAULT_VERSION,
          release_tag: gh.latestTag || `v${DEFAULT_VERSION}`,
          checksums: autoChecksums,
        });
      }

      const ip = request.headers.get('CF-Connecting-IP') || '0.0.0.0';
      const ipHash = await hashIp(ip, env.IP_HASH_SALT || 'minniemoe-ai4all-2026');

      const [
        total,
        win,
        mac,
        lin,
        hwTotalRaw,
        hwWinRaw,
        hwMacRaw,
        hwLinRaw,
        offTotalRaw,
        offWinRaw,
        offMacRaw,
        offLinRaw,
        likes,
        likedMarker,
      ] = await Promise.all([
        kv.get('downloads:total'),
        kv.get('downloads:windows'),
        kv.get('downloads:mac'),
        kv.get('downloads:linux'),
        kv.get('highwater:total'),
        kv.get('highwater:windows'),
        kv.get('highwater:mac'),
        kv.get('highwater:linux'),
        kv.get('offset:total'),
        kv.get('offset:windows'),
        kv.get('offset:mac'),
        kv.get('offset:linux'),
        kv.get('likes:total'),
        kv.get(`like:${ipHash}`),
      ]);

      const kvTotal = parseInt(total || '0', 10) || 0;
      const kvWin = parseInt(win || '0', 10) || 0;
      const kvMac = parseInt(mac || '0', 10) || 0;
      const kvLin = parseInt(lin || '0', 10) || 0;

      const hwTotal = parseInt(hwTotalRaw || '0', 10) || 0;
      const hwWin = parseInt(hwWinRaw || '0', 10) || 0;
      const hwMac = parseInt(hwMacRaw || '0', 10) || 0;
      const hwLin = parseInt(hwLinRaw || '0', 10) || 0;

      const offTotal = parseInt(offTotalRaw || '0', 10) || 0;
      const offWin = parseInt(offWinRaw || '0', 10) || 0;
      const offMac = parseInt(offMacRaw || '0', 10) || 0;
      const offLin = parseInt(offLinRaw || '0', 10) || 0;

      const pubWin = Math.max(hwWin, kvWin, gh.windows + offWin);
      const pubMac = Math.max(hwMac, kvMac, gh.mac + offMac);
      const pubLin = Math.max(hwLin, kvLin, gh.linux + offLin);
      const pubTotal = Math.max(hwTotal, kvTotal, gh.total + offTotal, pubWin + pubMac + pubLin);

      // Persist monotonic high-water marks so counts can never decrease even if an old asset is removed
      const hwUpdates = [];
      if (pubTotal > hwTotal) hwUpdates.push(kv.put('highwater:total', String(pubTotal)));
      if (pubWin > hwWin) hwUpdates.push(kv.put('highwater:windows', String(pubWin)));
      if (pubMac > hwMac) hwUpdates.push(kv.put('highwater:mac', String(pubMac)));
      if (pubLin > hwLin) hwUpdates.push(kv.put('highwater:linux', String(pubLin)));
      if (hwUpdates.length > 0) {
        ctx.waitUntil(Promise.all(hwUpdates));
      }

      return jsonRes({
        downloads_total: pubTotal,
        downloads_windows: pubWin,
        downloads_mac: pubMac,
        downloads_linux: pubLin,
        likes_total: parseInt(likes || '0', 10) || 0,
        liked: Boolean(likedMarker),
        latest_version: gh.latestVersion || DEFAULT_VERSION,
        release_tag: gh.latestTag || `v${DEFAULT_VERSION}`,
        checksums: autoChecksums,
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
        let prev = {};
        try {
          prev = JSON.parse((await env.MINNIE_KV.get(`waitlist:${email}`)) || '{}');
        } catch (_) {}
        const src = String(body.source || prev.source || 'web').slice(0, 32);
        const notifyReleases = Boolean(
          prev.notify_releases || body.notify_releases || src === 'modal' || src === 'release_updates'
        );
        const record = {
          email,
          os: String(body.os || prev.os || 'unknown').slice(0, 32),
          source: src,
          notify_releases: notifyReleases,
          country: request.headers.get('CF-IPCountry') || prev.country || 'XX',
          ts: Date.now(),
        };
        await env.MINNIE_KV.put(`waitlist:${email}`, JSON.stringify(record));
      }

      return jsonRes({ ok: true });
    }

    // 5. GET /api/admin?key=<ADMIN_KEY>[&set_offset_total=N][&set_offset_windows=N][&reset_downloads=1]
    if (method === 'GET' && path === '/api/admin') {
      const key = url.searchParams.get('key') || '';
      if (!env.ADMIN_KEY || key !== env.ADMIN_KEY) {
        return jsonRes({ error: 'Unauthorized' }, 401);
      }

      const kv = env.MINNIE_KV;
      if (!kv) {
        return jsonRes({ error: 'MINNIE_KV binding not configured' }, 500);
      }

      for (const field of ['total', 'windows', 'mac', 'linux']) {
        const paramVal = url.searchParams.get(`set_offset_${field}`);
        if (paramVal !== null && /^\d+$/.test(paramVal)) {
          await kv.put(`offset:${field}`, paramVal);
        }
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
          kv.put('downloads:linux', '0'),
          kv.put('highwater:total', '0'),
          kv.put('highwater:windows', '0'),
          kv.put('highwater:mac', '0'),
          kv.put('highwater:linux', '0'),
          ...cKeys.keys.map((k) => kv.delete(k.name)),
          ...rKeys.keys.map((k) => kv.delete(k.name)),
        ]);
      }

      const [
        gh,
        total,
        win,
        mac,
        lin,
        hwTotal,
        hwWin,
        hwMac,
        hwLin,
        offTotal,
        offWin,
        offMac,
        offLin,
        likes,
        waitlistKeys,
        countryKeys,
        refKeys,
      ] = await Promise.all([
        fetchGitHubReleaseSnapshot(),
        kv.get('downloads:total'),
        kv.get('downloads:windows'),
        kv.get('downloads:mac'),
        kv.get('downloads:linux'),
        kv.get('highwater:total'),
        kv.get('highwater:windows'),
        kv.get('highwater:mac'),
        kv.get('highwater:linux'),
        kv.get('offset:total'),
        kv.get('offset:windows'),
        kv.get('offset:mac'),
        kv.get('offset:linux'),
        kv.get('likes:total'),
        kv.list({ prefix: 'waitlist:', limit: 500 }),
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
      const releaseSubscribers = waitlist.filter((w) => w && w.notify_releases);

      return jsonRes({
        latest_release: {
          version: gh.latestVersion,
          tag: gh.latestTag,
          assets: gh.latestAssets,
        },
        github_release_downloads: {
          has_releases: gh.hasReleases,
          total: gh.total,
          windows: gh.windows,
          mac: gh.mac,
          linux: gh.linux,
        },
        highwater_counters: {
          total: parseInt(hwTotal || '0', 10) || 0,
          windows: parseInt(hwWin || '0', 10) || 0,
          mac: parseInt(hwMac || '0', 10) || 0,
          linux: parseInt(hwLin || '0', 10) || 0,
        },
        baseline_offsets: {
          total: parseInt(offTotal || '0', 10) || 0,
          windows: parseInt(offWin || '0', 10) || 0,
          mac: parseInt(offMac || '0', 10) || 0,
          linux: parseInt(offLin || '0', 10) || 0,
        },
        kv_click_counters: {
          downloads_total: parseInt(total || '0', 10) || 0,
          downloads_windows: parseInt(win || '0', 10) || 0,
          downloads_mac: parseInt(mac || '0', 10) || 0,
          downloads_linux: parseInt(lin || '0', 10) || 0,
          likes_total: parseInt(likes || '0', 10) || 0,
        },
        top_countries: countries,
        top_referrers: referrers,
        waitlist_count: waitlist.length,
        release_subscribers_count: releaseSubscribers.length,
        release_subscribers: releaseSubscribers,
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
