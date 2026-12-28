// Cloudflare Pages Function: GET /download/:os (windows | mac)
// Increments server-side download counters in Cloudflare KV (MINNIE_KV)
// and issues an HTTP 302 redirect to the official GitHub Release binary asset.

const DEFAULT_URLS = {
  windows: 'https://github.com/tinobruno/MinnieMoe/releases/latest/download/Minnie-Setup-v2.10-win-x64.exe',
  mac: 'https://github.com/tinobruno/MinnieMoe/releases/latest/download/Minnie-v2.10-macos-arm64.dmg',
};

export async function onRequestGet(context) {
  const { request, env, params } = context;
  const os = (params.os || '').toLowerCase();
  if (os !== 'windows' && os !== 'mac') {
    return new Response('Not found', { status: 404 });
  }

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

    context.waitUntil(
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
