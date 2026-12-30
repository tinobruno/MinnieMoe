/* ==========================================================================
   minniemoe.ai — Cortical Ring Hero Canvas (from tinobruno.eu), Tabs, Lightbox,
   Download Redirect Modal, 1-Click Like Counter & Waitlist
   ========================================================================== */

const state = {
  downloadsTotal: 0,
  downloadsWindows: 0,
  downloadsMac: 0,
  downloadsLinux: 0,
  likesTotal: 0,
  liked: false,
  checksums: null,
  latestVersion: null,
};

function formatNum(n) {
  return Number(n || 0).toLocaleString();
}

/* 1. Prioritize Windows vs macOS vs Linux CTA based on visitor OS */
function prioritizeVisitorOS() {
  const ua = (navigator.userAgent || '').toLowerCase();
  const winBtn = document.getElementById('btn-dl-windows');
  const macBtn = document.getElementById('btn-dl-mac');
  const linBtn = document.getElementById('btn-dl-linux');
  const navDl = document.getElementById('nav-download-btn');
  const row = document.getElementById('hero-cta-row');
  if (!winBtn || !macBtn || !row) return;

  const isMac = ua.includes('mac os') || ua.includes('macintosh');
  const isLinux = !isMac && ua.includes('linux') && !ua.includes('android');

  if (isMac) {
    macBtn.classList.remove('btn-soft');
    macBtn.classList.add('btn-dark');
    winBtn.classList.remove('btn-dark');
    winBtn.classList.add('btn-soft');
    row.insertBefore(macBtn, winBtn);
    if (navDl) {
      navDl.href = '/download/mac';
      navDl.onclick = (e) => handleDownloadClick(e, 'mac');
    }
  } else if (isLinux && linBtn) {
    linBtn.classList.remove('btn-soft');
    linBtn.classList.add('btn-dark');
    winBtn.classList.remove('btn-dark');
    winBtn.classList.add('btn-soft');
    row.insertBefore(linBtn, winBtn);
    if (navDl) {
      navDl.href = '/download/linux';
      navDl.onclick = (e) => handleDownloadClick(e, 'linux');
    }
  } else if (navDl) {
    navDl.href = '/download/windows';
    navDl.onclick = (e) => handleDownloadClick(e, 'windows');
  }
}

/* 2. Render Live Counters & Like State */
function renderStats() {
  const dlEl = document.getElementById('hero-downloads-count');
  if (dlEl) dlEl.textContent = formatNum(state.downloadsTotal);

  for (const id of ['nav-like-count', 'hero-like-count', 'modal-like-count']) {
    const el = document.getElementById(id);
    if (el) el.textContent = formatNum(state.likesTotal);
  }

  for (const id of ['nav-heart-icon', 'hero-heart-icon', 'modal-heart-icon']) {
    const el = document.getElementById(id);
    if (el) el.textContent = state.liked ? '♥' : '♡';
  }

  for (const id of ['nav-like-btn', 'hero-like-btn', 'modal-like-btn']) {
    const el = document.getElementById(id);
    if (el) el.classList.toggle('liked', Boolean(state.liked));
  }

  const modalText = document.getElementById('modal-like-text');
  if (modalText) {
    modalText.textContent = state.liked ? 'Thank you for liking Minnie!' : 'Tap to Like Minnie';
  }
  const heroLabel = document.getElementById('hero-like-label');
  if (heroLabel) {
    heroLabel.textContent = state.liked ? 'Liked' : 'Like Minnie';
  }

  if (state.checksums) {
    const pre = document.getElementById('checksum-pre');
    if (pre) pre.textContent = state.checksums;
  }
  if (state.latestVersion) {
    const titleEl = document.getElementById('dl-modal-title');
    if (titleEl) titleEl.textContent = `Thank you for downloading Minnie v${state.latestVersion}`;
    const csHead = document.querySelector('.checksum-drawer-head span');
    if (csHead) csHead.textContent = `Official v${state.latestVersion} Release SHA-256 Checksums`;
  }
}

async function fetchGitHubDownloadsDirect() {
  try {
    const res = await fetch('https://api.github.com/repos/tinobruno/MinnieMoe/releases?per_page=100', {
      headers: { Accept: 'application/vnd.github+json' },
    });
    if (!res.ok) return null;
    const releases = await res.json();
    if (!Array.isArray(releases)) return null;
    let total = 0;
    let windows = 0;
    let mac = 0;
    let linux = 0;
    for (const rel of releases) {
      if (rel && rel.draft) continue;
      for (const asset of (rel && rel.assets) || []) {
        const name = String(asset.name || '').toLowerCase();
        if (name.endsWith('.txt') || name.endsWith('.sha256') || name.endsWith('.md')) continue;
        const n = Number(asset.download_count || 0);
        total += n;
        if (name.includes('linux') || name.endsWith('.deb') || name.endsWith('.tar.gz') || name.endsWith('.appimage')) linux += n;
        else if (name.includes('win') || name.endsWith('.exe') || name.endsWith('.zip')) windows += n;
        else if (name.includes('mac') || name.endsWith('.dmg')) mac += n;
      }
    }
    return { total, windows, mac, linux };
  } catch (_) {
    return null;
  }
}

async function fetchStats() {
  try {
    const [statsRes, gh] = await Promise.all([
      fetch('/api/stats', { cache: 'no-store' }).catch(() => null),
      fetchGitHubDownloadsDirect(),
    ]);
    let apiTotal = 0;
    let apiWin = 0;
    let apiMac = 0;
    let apiLin = 0;
    if (statsRes && statsRes.ok) {
      const data = await statsRes.json();
      apiTotal = data.downloads_total ?? 0;
      apiWin = data.downloads_windows ?? 0;
      apiMac = data.downloads_mac ?? 0;
      apiLin = data.downloads_linux ?? 0;
      state.likesTotal = data.likes_total ?? 0;
      state.liked = Boolean(data.liked || localStorage.getItem('minnie_liked') === '1');
      if (data.checksums) state.checksums = data.checksums;
      if (data.latest_version) state.latestVersion = data.latest_version;
    }
    const ghTotal = gh ? gh.total : 0;
    const ghWin = gh ? gh.windows : 0;
    const ghMac = gh ? gh.mac : 0;
    const ghLin = gh ? gh.linux : 0;

    state.downloadsWindows = Math.max(state.downloadsWindows, apiWin, ghWin);
    state.downloadsMac = Math.max(state.downloadsMac, apiMac, ghMac);
    state.downloadsLinux = Math.max(state.downloadsLinux, apiLin, ghLin);
    state.downloadsTotal = Math.max(
      state.downloadsTotal,
      apiTotal,
      ghTotal,
      state.downloadsWindows + state.downloadsMac + state.downloadsLinux
    );
    renderStats();
  } catch (_) {}
}

async function toggleLike() {
  try {
    const res = await fetch('/api/like', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: state.liked ? 'unlike' : 'like' }),
    });
    if (res.ok) {
      const data = await res.json();
      state.likesTotal = data.likes_total ?? state.likesTotal;
      state.liked = Boolean(data.liked);
      localStorage.setItem('minnie_liked', state.liked ? '1' : '0');
      renderStats();
    }
  } catch (_) {
    state.liked = !state.liked;
    state.likesTotal = Math.max(0, state.likesTotal + (state.liked ? 1 : -1));
    renderStats();
  }
}

function handleDownloadClick(ev, os) {
  ev.preventDefault();
  const dlUrl = `/download/${os}`;

  const tipWin = document.getElementById('tip-windows');
  const tipMac = document.getElementById('tip-mac');
  const tipLin = document.getElementById('tip-linux');
  if (tipWin && tipMac) {
    tipWin.classList.toggle('hidden', os !== 'windows');
    tipMac.classList.toggle('hidden', os !== 'mac');
  }
  if (tipLin) {
    tipLin.classList.toggle('hidden', os !== 'linux');
  }

  state.downloadsTotal += 1;
  renderStats();

  const counterLine = document.getElementById('dl-modal-counter-line');
  if (counterLine) {
    counterLine.innerHTML = `You are Downloader <strong>#${formatNum(state.downloadsTotal)}</strong>! While your installer finishes downloading (<a href="${dlUrl}" id="dl-retry-link">click here if it didn't start</a>), support independent <strong>AI4ALL</strong> in one click:`;
  }

  const modal = document.getElementById('download-modal');
  if (modal) modal.classList.remove('hidden');

  window.location.assign(dlUrl);
  setTimeout(fetchStats, 1800);
}

function closeDownloadModal() {
  const modal = document.getElementById('download-modal');
  if (modal) modal.classList.add('hidden');
}

function toggleChecksumBox() {
  const box = document.getElementById('checksum-box');
  if (box) box.classList.toggle('hidden');
}

async function copyShareLink() {
  const btn = document.getElementById('copy-share-btn');
  try {
    await navigator.clipboard.writeText('https://minniemoe.ai');
    if (btn) {
      const prev = btn.textContent;
      btn.textContent = '✓ Copied';
      setTimeout(() => { btn.textContent = prev; }, 2000);
    }
  } catch (_) {}
}

async function submitWaitlist(ev, source) {
  ev.preventDefault();
  const input = document.getElementById(`${source}-waitlist-email`);
  const msg = document.getElementById(`${source}-waitlist-msg`);
  if (!input || !input.value) return;

  const email = input.value.trim();
  const ua = navigator.userAgent || '';
  const os = /Mac/i.test(ua) ? 'mac' : (/Win/i.test(ua) ? 'windows' : (/Linux/i.test(ua) && !/Android/i.test(ua) ? 'linux' : 'other'));

  try {
    const res = await fetch('/api/waitlist', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email,
        os,
        source,
        notify_releases: source === 'modal' || source === 'release_updates',
      }),
    });
    if (res.ok) {
      input.value = '';
      if (msg) {
        msg.textContent =
          source === 'modal'
            ? "✓ Subscribed! We'll email you when new Minnie releases & model packs drop."
            : '✓ Added to the minniemoe.net & Mobile early-access list.';
      }
    } else if (msg) {
      msg.textContent = 'Could not save right now — please try again.';
    }
  } catch (_) {
    if (msg) msg.textContent = '✓ Saved — thank you!';
  }
}

/* 3. Tabs, Mobile Nav & Lightbox (Matches tinobruno.eu) */
function initTabsAndLightbox() {
  const menuBtn = document.getElementById('mobile-menu-btn');
  const navLinks = document.getElementById('nav-links');
  if (menuBtn && navLinks) {
    menuBtn.addEventListener('click', () => navLinks.classList.toggle('open'));
    navLinks.querySelectorAll('a').forEach((a) => {
      a.addEventListener('click', () => navLinks.classList.remove('open'));
    });
  }

  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const group = btn.getAttribute('data-tab-group');
      const target = btn.getAttribute('data-tab-target');
      document.querySelectorAll(`.tab-btn[data-tab-group="${group}"]`).forEach((b) => b.classList.remove('active'));
      document.querySelectorAll(`.tab-panel[data-tab-panel-group="${group}"]`).forEach((p) => p.classList.remove('active'));
      btn.classList.add('active');
      const panel = document.getElementById(target);
      if (panel) panel.classList.add('active');
    });
  });

  const lb = document.getElementById('lightbox-modal');
  const lbImg = document.getElementById('lightbox-img');
  const lbCap = document.getElementById('lightbox-caption');
  document.querySelectorAll('[data-lightbox-src]').forEach((el) => {
    el.addEventListener('click', () => {
      if (!lb || !lbImg) return;
      lbImg.src = el.getAttribute('data-lightbox-src');
      if (lbCap) lbCap.textContent = el.getAttribute('data-lightbox-caption') || '';
      lb.classList.add('open');
    });
  });
}

function closeLightbox(ev) {
  const lb = document.getElementById('lightbox-modal');
  if (!lb) return;
  if (!ev || ev.target === lb) {
    lb.classList.remove('open');
  }
}

/* 4. Cortical Ring Neurons Hero Canvas (Exact Pastel Daylight Mode from tinobruno.eu) */
function initCorticalRingCanvas() {
  const canvas = document.getElementById('hero-particles-canvas');
  if (!canvas || !canvas.getContext) return;
  const ctx = canvas.getContext('2d');
  let width = 0;
  let height = 0;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const textZone = { cx: 0, cy: 0, rx: 390, ry: 180 };

  const SIGNAL_PALETTE = [
    { hex: '#8da9dc', rgb: '141, 169, 220' },
    { hex: '#a5a6d6', rgb: '165, 166, 214' },
    { hex: '#8cbdd4', rgb: '140, 189, 212' },
    { hex: '#b4becd', rgb: '180, 190, 205' },
  ];

  const neurons = [];
  const signals = [];

  function updateTextZone() {
    const heroContent = canvas.parentElement.querySelector('.hero-content');
    const canvasRect = canvas.getBoundingClientRect();
    if (heroContent && canvasRect.width > 0) {
      const hcRect = heroContent.getBoundingClientRect();
      textZone.cx = hcRect.left - canvasRect.left + hcRect.width * 0.5;
      textZone.cy = hcRect.top - canvasRect.top + hcRect.height * 0.46;
      textZone.rx = Math.min(hcRect.width * 0.48, 435);
      textZone.ry = Math.min(hcRect.height * 0.48, 195);
    } else {
      textZone.cx = width * 0.5;
      textZone.cy = Math.min(height * 0.28, 260);
      textZone.rx = Math.min(width * 0.36, 400);
      textZone.ry = 175;
    }
  }

  function resize() {
    const rect = canvas.parentElement.getBoundingClientRect();
    width = rect.width;
    height = rect.height;
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    updateTextZone();
  }

  function quadPoint(x0, y0, cx, cy, x1, y1, t) {
    const inv = 1 - t;
    return {
      x: inv * inv * x0 + 2 * inv * t * cx + t * t * x1,
      y: inv * inv * y0 + 2 * inv * t * cy + t * t * y1,
    };
  }

  function createNeurons() {
    resize();
    const count = width < 640 ? 38 : 74;
    neurons.length = 0;
    signals.length = 0;
    for (let i = 0; i < count; i++) {
      const depth = 0.45 + Math.random() * 0.55;
      const palette = SIGNAL_PALETTE[i % SIGNAL_PALETTE.length];
      const angle = (i / count) * Math.PI * 2 + (Math.random() - 0.5) * 0.35;
      const ringScale = 0.55 + Math.random() * 1.25;
      let x = textZone.cx + Math.cos(angle) * (textZone.rx * ringScale);
      let y = textZone.cy + Math.sin(angle) * (textZone.ry * ringScale * 1.15);
      x = Math.max(24, Math.min(width - 24, x));
      y = Math.max(24, Math.min(height - 24, y));
      const speed = (0.14 + Math.random() * 0.22) * depth * (i % 2 === 0 ? 1 : -1);
      neurons.push({
        id: i,
        x,
        y,
        vx: -Math.sin(angle) * speed + (Math.random() - 0.5) * 0.12,
        vy: Math.cos(angle) * speed + (Math.random() - 0.5) * 0.12,
        depth,
        baseRadius: (1.9 + Math.random() * 2.2) * depth,
        palette,
        activation: 0,
        lastFired: -1000,
      });
    }
  }

  function getControlPoint(n1, n2) {
    const mx = (n1.x + n2.x) * 0.5;
    const my = (n1.y + n2.y) * 0.5;
    const bend = ((n1.id * 7 + n2.id * 13) % 2 === 0 ? 1 : -1) * 0.12;
    return { cx: mx - (n2.y - n1.y) * bend, cy: my + (n2.x - n1.x) * bend };
  }

  function fireNeuron(sourceIdx, now, generation) {
    const src = neurons[sourceIdx];
    if (!src || now - src.lastFired < 520) return;
    src.lastFired = now;
    src.activation = 1.0;
    const maxDist = width < 640 ? 135 : 210;
    const neighbors = [];
    for (let j = 0; j < neurons.length; j++) {
      if (j === sourceIdx) continue;
      const dist = Math.hypot(neurons[j].x - src.x, neurons[j].y - src.y);
      if (dist < maxDist && now - neurons[j].lastFired > 420) {
        neighbors.push({ idx: j, dist });
      }
    }
    neighbors.sort(() => Math.random() - 0.5);
    const limit = Math.min(neighbors.length, generation === 0 ? 3 : generation === 1 ? 2 : 1);
    for (let k = 0; k < limit && signals.length <= 55; k++) {
      signals.push({
        from: sourceIdx,
        to: neighbors[k].idx,
        progress: 0,
        speed: (1.85 + Math.random() * 1.15) / Math.max(neighbors[k].dist, 60),
        rgb: src.palette.rgb,
        generation,
      });
    }
  }

  createNeurons();
  window.addEventListener('resize', createNeurons);

  let lastFire = 0;
  function loop(now) {
    ctx.clearRect(0, 0, width, height);
    const maxDist = width < 640 ? 135 : 210;

    if (now - lastFire > 380 && neurons.length > 0) {
      lastFire = now;
      fireNeuron(Math.floor(Math.random() * neurons.length), now, 0);
    }

    for (const n of neurons) {
      n.x += n.vx;
      n.y += n.vy;
      const ndx = (n.x - textZone.cx) / Math.max(textZone.rx, 1);
      const ndy = (n.y - textZone.cy) / Math.max(textZone.ry, 1);
      const normDist = Math.hypot(ndx, ndy);
      if (normDist < 0.42 && normDist > 0.001) {
        const push = (0.42 - normDist) * 0.45;
        n.x += (ndx / normDist) * push;
        n.y += (ndy / normDist) * push;
      } else if (normDist > 2.15) {
        n.x -= (ndx / normDist) * 0.22;
        n.y -= (ndy / normDist) * 0.22;
      }
      if (n.x < 20) { n.x = 20; n.vx = Math.abs(n.vx); }
      if (n.x > width - 20) { n.x = width - 20; n.vx = -Math.abs(n.vx); }
      if (n.y < 20) { n.y = 20; n.vy = Math.abs(n.vy); }
      if (n.y > height - 20) { n.y = height - 20; n.vy = -Math.abs(n.vy); }
      n.activation *= 0.94;
    }

    for (let i = 0; i < neurons.length; i++) {
      const n1 = neurons[i];
      for (let j = i + 1; j < neurons.length; j++) {
        const n2 = neurons[j];
        const dist = Math.hypot(n2.x - n1.x, n2.y - n1.y);
        if (dist < maxDist) {
          const mx = (n1.x + n2.x) * 0.5;
          const my = (n1.y + n2.y) * 0.5;
          const midNorm = Math.hypot((mx - textZone.cx) / textZone.rx, (my - textZone.cy) / textZone.ry);
          const textFade = midNorm < 0.9 ? 0.55 + 0.45 * (midNorm / 0.9) : 1.0;
          const proximity = 1 - dist / maxDist;
          const boost = Math.max(n1.activation, n2.activation);
          const alpha = (proximity * 0.16 + boost * proximity * 0.22) * textFade;
          const cp = getControlPoint(n1, n2);
          ctx.beginPath();
          ctx.moveTo(n1.x, n1.y);
          ctx.quadraticCurveTo(cp.cx, cp.cy, n2.x, n2.y);
          ctx.strokeStyle = boost > 0.12
            ? `rgba(${n1.palette.rgb}, ${alpha.toFixed(3)})`
            : `rgba(180, 190, 205, ${alpha.toFixed(3)})`;
          ctx.lineWidth = 0.85 + boost * 0.8;
          ctx.stroke();
        }
      }
    }

    for (let s = signals.length - 1; s >= 0; s--) {
      const sig = signals[s];
      const n1 = neurons[sig.from];
      const n2 = neurons[sig.to];
      if (!n1 || !n2) { signals.splice(s, 1); continue; }
      sig.progress += sig.speed;
      if (sig.progress >= 1) {
        n2.activation = 1.0;
        if (sig.generation < 3 && Math.random() < 0.72) {
          fireNeuron(sig.to, now, sig.generation + 1);
        }
        signals.splice(s, 1);
        continue;
      }
      const cp = getControlPoint(n1, n2);
      const steps = 7;
      for (let k = 0; k < steps; k++) {
        const t0 = Math.max(0, sig.progress - (k / steps) * 0.14);
        const t1 = Math.max(0, sig.progress - ((k + 1) / steps) * 0.14);
        const p0 = quadPoint(n1.x, n1.y, cp.cx, cp.cy, n2.x, n2.y, t0);
        const p1 = quadPoint(n1.x, n1.y, cp.cx, cp.cy, n2.x, n2.y, t1);
        ctx.beginPath();
        ctx.moveTo(p0.x, p0.y);
        ctx.lineTo(p1.x, p1.y);
        ctx.strokeStyle = `rgba(${sig.rgb}, ${((1 - k / steps) * 0.46).toFixed(3)})`;
        ctx.lineWidth = (1 - k / steps) * 2.2 + 0.5;
        ctx.stroke();
      }
      const head = quadPoint(n1.x, n1.y, cp.cx, cp.cy, n2.x, n2.y, sig.progress);
      ctx.beginPath();
      ctx.arc(head.x, head.y, 2.3, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${sig.rgb}, 0.62)`;
      ctx.fill();
    }

    for (const n of neurons) {
      const r = n.baseRadius + n.activation * 1.8;
      if (n.activation > 0.05) {
        ctx.beginPath();
        ctx.arc(n.x, n.y, r + 4.8 * n.activation, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${n.palette.rgb}, ${(n.activation * 0.16).toFixed(3)})`;
        ctx.fill();
      }
      ctx.beginPath();
      ctx.arc(n.x, n.y, Math.max(1.2, r), 0, Math.PI * 2);
      ctx.fillStyle = `rgba(${n.palette.rgb}, ${Math.min(0.55, 0.22 * n.depth + n.activation * 0.34).toFixed(3)})`;
      ctx.fill();
    }

    requestAnimationFrame(loop);
  }

  requestAnimationFrame(loop);
}

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    closeDownloadModal();
    closeLightbox();
  }
});

document.addEventListener('DOMContentLoaded', () => {
  prioritizeVisitorOS();
  initTabsAndLightbox();
  initCorticalRingCanvas();
  fetchStats();
});
