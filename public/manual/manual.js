/* ==========================================================================
   minniemoe.ai/manual — Interactive UI Theme Switcher, Instant Search (⌘K),
   Retina Screenshot Lightbox, Mobile Drawer & Scroll-Spy TOC
   ========================================================================== */

(function () {
  const THEME_KEY = 'minnie_manual_ui_theme';
  let currentUiTheme = 'light';
  let searchIndex = null;
  let searchFocusedIdx = 0;
  let activeLightboxImgEl = null;

  function getSavedUiTheme() {
    try {
      const v = localStorage.getItem(THEME_KEY);
      if (v === 'light' || v === 'dark') return v;
    } catch (_) {}
    return 'light';
  }

  function applyUiScreenshotTheme(theme) {
    currentUiTheme = theme === 'dark' ? 'dark' : 'light';
    try {
      localStorage.setItem(THEME_KEY, currentUiTheme);
    } catch (_) {}

    // Swap every rendered WebUI screenshot across the page
    document.querySelectorAll('img.manual-theme-img').forEach((img) => {
      const nextSrc = img.getAttribute(`data-${currentUiTheme}`);
      if (nextSrc && img.getAttribute('src') !== nextSrc) {
        img.setAttribute('src', nextSrc);
      }
    });

    // Update header & lightbox pill buttons
    document.querySelectorAll('[data-set-ui-theme]').forEach((btn) => {
      const t = btn.getAttribute('data-set-ui-theme');
      btn.classList.toggle('active', t === currentUiTheme);
    });

    // Update per-figure mini toggle buttons
    document.querySelectorAll('.ui-mini-toggle').forEach((btn) => {
      btn.textContent = currentUiTheme === 'light' ? '🌙 View Dark UI' : '☀️ View Light UI';
    });

    // Update open lightbox image if active
    const lbImg = document.getElementById('manual-lightbox-img');
    if (lbImg && activeLightboxImgEl) {
      const lbSrc = activeLightboxImgEl.getAttribute(`data-${currentUiTheme}`);
      if (lbSrc) lbImg.src = lbSrc;
    }
  }

  window.setManualUiTheme = function (theme) {
    applyUiScreenshotTheme(theme);
  };

  window.toggleManualUiTheme = function (ev) {
    if (ev) ev.stopPropagation();
    applyUiScreenshotTheme(currentUiTheme === 'light' ? 'dark' : 'light');
  };

  /* ---------------- Retina Lightbox ---------------- */
  function openManualLightbox(imgEl, captionText) {
    const lb = document.getElementById('manual-lightbox');
    const lbImg = document.getElementById('manual-lightbox-img');
    const lbTitle = document.getElementById('manual-lightbox-title');
    if (!lb || !lbImg || !imgEl) return;
    activeLightboxImgEl = imgEl;
    lbImg.src = imgEl.getAttribute(`data-${currentUiTheme}`) || imgEl.src;
    if (lbTitle) lbTitle.textContent = captionText || imgEl.alt || 'Minnie Studio UI';
    lb.classList.remove('hidden');
  }

  window.closeManualLightbox = function (ev) {
    const lb = document.getElementById('manual-lightbox');
    if (!lb) return;
    if (!ev || ev.target === lb || ev.currentTarget.classList.contains('lightbox-close-btn')) {
      lb.classList.add('hidden');
      activeLightboxImgEl = null;
    }
  };

  /* ---------------- Instant Full-Text Search (Ctrl+K / ⌘K) ---------------- */
  async function ensureSearchIndex() {
    if (searchIndex) return searchIndex;
    try {
      const res = await fetch('/manual/search-index.json');
      if (res.ok) {
        searchIndex = await res.json();
      }
    } catch (_) {
      searchIndex = [];
    }
    return searchIndex || [];
  }

  window.openManualSearch = async function () {
    const modal = document.getElementById('manual-search-modal');
    const inp = document.getElementById('manual-search-input');
    if (!modal || !inp) return;
    modal.classList.remove('hidden');
    inp.focus();
    inp.select();
    await ensureSearchIndex();
    renderSearchResults(inp.value);
  };

  window.closeManualSearch = function (ev) {
    const modal = document.getElementById('manual-search-modal');
    if (!modal) return;
    if (!ev || ev.target === modal) {
      modal.classList.add('hidden');
    }
  };

  function renderSearchResults(rawQuery) {
    const box = document.getElementById('manual-search-results');
    if (!box) return;
    const list = searchIndex || [];
    const q = String(rawQuery || '').trim().toLowerCase();
    const tokens = q.split(/\s+/).filter(Boolean);

    let matches = [];
    if (tokens.length === 0) {
      matches = list.slice(0, 12);
    } else {
      const scored = [];
      for (const item of list) {
        const titleL = (item.title || '').toLowerCase();
        const chL = (item.chapter || '').toLowerCase();
        const bodyL = (item.text || '').toLowerCase();
        const kwL = (item.keywords || '').toLowerCase();
        let score = 0;
        let allHit = true;
        for (const t of tokens) {
          let hit = false;
          if (titleL.includes(t)) { score += 18; hit = true; }
          if (kwL.includes(t)) { score += 12; hit = true; }
          if (chL.includes(t)) { score += 7; hit = true; }
          if (bodyL.includes(t)) { score += 4; hit = true; }
          if (!hit) { allHit = false; break; }
        }
        if (allHit && score > 0) scored.push({ item, score });
      }
      scored.sort((a, b) => b.score - a.score);
      matches = scored.slice(0, 16).map((x) => x.item);
    }

    searchFocusedIdx = 0;
    if (matches.length === 0) {
      box.innerHTML = `<div class="search-empty">No manual sections matched "<strong>${escapeHtml(rawQuery)}</strong>". Try terms like <code>Model Hub</code>, <code>Fix</code>, <code>3D</code>, <code>WhatsApp</code>, <code>Swarm</code>, or <code>Memory</code>.</div>`;
      return;
    }

    box.innerHTML = matches
      .map(
        (m, idx) => `
        <a href="${escapeHtml(m.url)}" class="search-hit${idx === 0 ? ' focused' : ''}" data-hit-idx="${idx}" onclick="document.getElementById('manual-search-modal').classList.add('hidden')">
          <div class="search-hit-meta">${escapeHtml(m.chapter)}</div>
          <div class="search-hit-title">${escapeHtml(m.title)}</div>
          <div class="search-hit-snippet">${escapeHtml(m.snippet)}</div>
        </a>`
      )
      .join('');
  }

  function escapeHtml(s) {
    return String(s || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* ---------------- Scroll-Spy On-Page TOC & Mobile Sidebar ---------------- */
  function initScrollSpyAndNav() {
    const toggleBtn = document.getElementById('manual-sidebar-toggle');
    const sidebar = document.getElementById('manual-sidebar');
    if (toggleBtn && sidebar) {
      toggleBtn.addEventListener('click', () => sidebar.classList.toggle('open'));
      sidebar.querySelectorAll('a').forEach((a) => {
        a.addEventListener('click', () => sidebar.classList.remove('open'));
      });
    }

    // Wire figure zoom clicks
    document.querySelectorAll('.ui-figure-stage').forEach((stage) => {
      stage.addEventListener('click', () => {
        const img = stage.querySelector('img');
        const fig = stage.closest('.ui-figure');
        const pathTxt = fig?.querySelector('.ui-figure-path')?.textContent?.trim() || '';
        openManualLightbox(img, pathTxt);
      });
    });

    // Wire search input
    const sInp = document.getElementById('manual-search-input');
    if (sInp) {
      sInp.addEventListener('input', () => renderSearchResults(sInp.value));
      sInp.addEventListener('keydown', (e) => {
        const hits = Array.from(document.querySelectorAll('#manual-search-results .search-hit'));
        if (!hits.length) return;
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          searchFocusedIdx = (searchFocusedIdx + 1) % hits.length;
          hits.forEach((h, i) => h.classList.toggle('focused', i === searchFocusedIdx));
          hits[searchFocusedIdx].scrollIntoView({ block: 'nearest' });
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          searchFocusedIdx = (searchFocusedIdx - 1 + hits.length) % hits.length;
          hits.forEach((h, i) => h.classList.toggle('focused', i === searchFocusedIdx));
          hits[searchFocusedIdx].scrollIntoView({ block: 'nearest' });
        } else if (e.key === 'Enter' && hits[searchFocusedIdx]) {
          e.preventDefault();
          window.location.assign(hits[searchFocusedIdx].getAttribute('href'));
          document.getElementById('manual-search-modal')?.classList.add('hidden');
        }
      });
    }

    // Global keyboard shortcuts (Ctrl+K / Cmd+K / Esc)
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        window.openManualSearch();
      } else if (e.key === '/' && !['INPUT', 'TEXTAREA'].includes(document.activeElement?.tagName || '')) {
        e.preventDefault();
        window.openManualSearch();
      } else if (e.key === 'Escape') {
        document.getElementById('manual-search-modal')?.classList.add('hidden');
        document.getElementById('manual-lightbox')?.classList.add('hidden');
      }
    });

    // Scroll-spy for right-hand "On This Page" links
    const tocLinks = Array.from(document.querySelectorAll('.onpage-toc-list a'));
    const sections = tocLinks
      .map((a) => document.getElementById((a.getAttribute('href') || '').replace('#', '')))
      .filter(Boolean);

    if (sections.length > 0) {
      const onScroll = () => {
        let activeId = sections[0].id;
        const threshold = window.scrollY + 120;
        for (const sec of sections) {
          if (sec.offsetTop <= threshold) activeId = sec.id;
        }
        tocLinks.forEach((a) => {
          a.classList.toggle('active', a.getAttribute('href') === `#${activeId}`);
        });
      };
      window.addEventListener('scroll', onScroll, { passive: true });
      onScroll();
    }
  }

  // Initialize immediately on DOMContentLoaded
  document.addEventListener('DOMContentLoaded', () => {
    applyUiScreenshotTheme(getSavedUiTheme());
    initScrollSpyAndNav();
  });
})();

