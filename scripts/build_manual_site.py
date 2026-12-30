#!/usr/bin/env python3
"""
Compiles the Official Minnie User Manual static pages and client-side search index
into `public/manual/`:
  - public/manual/index.html
  - public/manual/01-getting-started.html .. 12-settings-and-mcp.html
  - public/manual/search-index.json
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
MINNIEMOE_ROOT = SCRIPT_DIR.parent
MANUAL_OUT_DIR = MINNIEMOE_ROOT / "public" / "manual"

sys.path.insert(0, str(SCRIPT_DIR))
from manual_content_p1 import CHAPTERS_PART_1  # noqa: E402
from manual_content_p2 import CHAPTERS_PART_2  # noqa: E402

ALL_CHAPTERS = CHAPTERS_PART_1 + CHAPTERS_PART_2

BRAND_SVG = """<svg class="brand-mark-svg" viewBox="0 0 1024 1024" aria-hidden="true">
  <rect x="44" y="44" width="936" height="936" rx="212" fill="#121317" />
  <g transform="translate(512, 516) scale(0.96) translate(-512, -525)">
    <path d="M 228.3 768 L 215.6 282 L 512 488 L 808.4 282 L 795.7 768" fill="none" stroke="#ffffff" stroke-width="38" stroke-linejoin="round" stroke-linecap="round"/>
    <path d="M 336.1 544.8 C 321.0 535.6, 311.4 523.8, 308.6 511.9 C 317.6 521.2, 328.6 529.7, 347.1 535.6 Z" fill="#ffffff"/>
    <path d="M 323.8 569.8 C 310.7 564.6, 301.8 555.4, 299.0 544.8 C 308.6 552.1, 318.3 558.0, 332.0 559.3 Z" fill="#ffffff"/>
    <ellipse cx="387" cy="637" rx="81" ry="131" fill="#ffffff"/>
    <ellipse cx="387" cy="641.6" rx="34" ry="64" fill="#121317"/>
    <path d="M 687.9 544.8 C 703.0 535.6, 712.6 523.8, 715.4 511.9 C 706.4 521.2, 695.4 529.7, 676.9 535.6 Z" fill="#ffffff"/>
    <path d="M 700.2 569.8 C 713.3 564.6, 722.2 555.4, 725.0 544.8 C 715.4 552.1, 705.7 558.0, 692.0 559.3 Z" fill="#ffffff"/>
    <ellipse cx="637" cy="637" rx="81" ry="131" fill="#ffffff"/>
    <g transform="translate(637, 641.6)">
      <path d="M -32.34 -19.78 A 34 64 0 1 1 -32.34 19.78 L 8.84 0 Z" fill="#121317"/>
    </g>
  </g>
</svg>"""


def esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def strip_html(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw or "")
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def group_chapters_by_part():
    parts: list[tuple[str, list[dict]]] = []
    seen: dict[str, list[dict]] = {}
    for ch in ALL_CHAPTERS:
        p = ch["part"]
        if p not in seen:
            seen[p] = []
            parts.append((p, seen[p]))
        seen[p].append(ch)
    return parts


def render_head(page_title: str, description: str, canonical_path: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en-US">
<!--
  Official Minnie User Manual — Generated repeatably from MinnieTheMoEcher-DEV WebUI
  Copyright (c) 2026 Tino Bruno — Sovereign Artificial Intelligence Lab • Brussels, Belgium
  https://minniemoe.ai | https://tinobruno.eu
-->
<head>
  <meta charset="utf-8" />
  <meta http-equiv="X-UA-Compatible" content="IE=edge" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(description)}" />
  <meta property="og:title" content="{esc(page_title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="https://minniemoe.ai{esc(canonical_path)}" />
  <meta property="og:image" content="https://minniemoe.ai/og-card.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="canonical" href="https://minniemoe.ai{esc(canonical_path)}" />
  <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:opsz,wght@8..144,400..700&family=Google+Sans+Code:wght@400;500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />
  <link rel="stylesheet" href="/manual/manual.css" />
</head>"""


def render_header() -> str:
    return f"""  <header class="site-header manual-header">
    <div class="nav-inner">
      <div class="manual-header-left">
        <button type="button" class="manual-sidebar-toggle" id="manual-sidebar-toggle" aria-label="Toggle Manual Chapters">
          <span>☰</span><span>Chapters</span>
        </button>
        <a href="/manual/" class="brand-logo" title="Minnie User Manual Home">
          {BRAND_SVG}
          <span class="brand-name">Minnie</span>
          <span class="brand-badge">USER MANUAL • v2.10</span>
        </a>
        <a href="/" class="manual-home-crumb" title="Back to minniemoe.ai Home">← minniemoe.ai</a>
      </div>

      <button type="button" class="manual-search-trigger" onclick="openManualSearch()" aria-label="Search User Manual">
        <span class="search-lbl">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <span>Search functions, tabs, tools...</span>
        </span>
        <span class="kbd-pill">Ctrl K</span>
      </button>

      <div class="nav-cta-group">
        <div class="ui-theme-pill" role="group" aria-label="Minnie UI Screenshot Theme">
          <button type="button" class="active" data-set-ui-theme="light" onclick="setManualUiTheme('light')" title="Show Minnie UI screenshots in Light Mode">☀️ Light UI</button>
          <button type="button" data-set-ui-theme="dark" onclick="setManualUiTheme('dark')" title="Show Minnie UI screenshots in Dark Studio Mode">🌙 Dark UI</button>
        </div>
        <a href="/#download" class="btn btn-sm btn-dark">Download</a>
      </div>
    </div>
  </header>"""


def render_sidebar(active_slug: str | None) -> str:
    groups = group_chapters_by_part()
    overview_cls = " active" if active_slug is None else ""
    out = [
        '    <aside class="manual-sidebar" id="manual-sidebar" aria-label="Manual Navigation">',
        '      <div class="sidebar-part-group">',
        '        <div class="sidebar-part-label">User Manual</div>',
        '        <ul class="sidebar-chapter-list">',
        f'          <li><a href="/manual/" class="sidebar-chapter-link{overview_cls}"><span class="sidebar-ch-num">00</span><span>Manual Overview &amp; Fast Start</span></a></li>',
        "        </ul>",
        "      </div>",
    ]
    for part_title, ch_list in groups:
        out.append('      <div class="sidebar-part-group">')
        out.append(f'        <div class="sidebar-part-label">{esc(part_title)}</div>')
        out.append('        <ul class="sidebar-chapter-list">')
        for ch in ch_list:
            is_act = ch["slug"] == active_slug
            act_cls = " active" if is_act else ""
            url = f"/manual/{ch['slug']}.html"
            out.append("          <li>")
            out.append(
                f'            <a href="{esc(url)}" class="sidebar-chapter-link{act_cls}">'
                f'<span class="sidebar-ch-num">{esc(ch["num"])}</span>'
                f'<span>{esc(ch["short_title"])}</span></a>'
            )
            if is_act and ch.get("sections"):
                out.append('            <ul class="sidebar-subnav">')
                for sec in ch["sections"]:
                    clean_sec = re.sub(r"^\d+\.\s*", "", sec["title"])
                    out.append(f'              <li><a href="#{esc(sec["id"])}">{esc(clean_sec)}</a></li>')
                out.append("            </ul>")
            out.append("          </li>")
        out.append("        </ul>")
        out.append("      </div>")
    out.append("    </aside>")
    return "\n".join(out)


def render_figure(fig: dict) -> str:
    scene = fig["scene"]
    light_src = f"/manual/assets/{scene}.light.webp"
    dark_src = f"/manual/assets/{scene}.dark.webp"
    path_txt = fig.get("path", "Minnie Studio")
    caption = fig.get("caption", "")
    callouts = fig.get("callouts", [])

    callouts_html = ""
    if callouts:
        items = []
        for num, label, desc in callouts:
            items.append(
                f"""            <div class="ui-callout-item">
              <span class="ui-callout-badge">{esc(num)}</span>
              <div><strong>{esc(label)}</strong>{esc(desc)}</div>
            </div>"""
            )
        callouts_html = f'\n          <div class="ui-callouts">\n' + "\n".join(items) + "\n          </div>"

    return f"""        <figure class="ui-figure">
          <div class="ui-figure-bar">
            <div class="ui-figure-path">
              <span class="ui-dots" aria-hidden="true"><i></i><i></i><i></i></span>
              <span>{esc(path_txt)}</span>
            </div>
            <div class="ui-figure-actions">
              <button type="button" class="ui-mini-toggle" onclick="toggleManualUiTheme(event)">🌙 View Dark UI</button>
              <span class="ui-zoom-hint">🔍 Click to zoom</span>
            </div>
          </div>
          <div class="ui-figure-stage">
            <img class="manual-theme-img" src="{esc(light_src)}" data-light="{esc(light_src)}" data-dark="{esc(dark_src)}" alt="{esc(path_txt)}" loading="lazy" />
          </div>
          <figcaption class="ui-figure-caption">{esc(caption)}</figcaption>{callouts_html}
        </figure>"""


def render_modals_and_footer() -> str:
    return """  <!-- Instant Search Modal (Ctrl+K / ⌘K) -->
  <div id="manual-search-modal" class="manual-modal-backdrop hidden" role="dialog" aria-modal="true" aria-label="Search Minnie User Manual" onclick="closeManualSearch(event)">
    <div class="manual-search-dialog" onclick="event.stopPropagation()">
      <div class="search-input-row">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input type="search" id="manual-search-input" placeholder="Search Minnie features (e.g. Model Hub, Fix, 3D GLB, WhatsApp, Swarm, Memory, MCP)..." autocomplete="off" />
        <button type="button" class="kbd-pill" onclick="closeManualSearch()" style="cursor:pointer;">Esc</button>
      </div>
      <div id="manual-search-results" class="search-results-box"></div>
    </div>
  </div>

  <!-- Full-Resolution 2x Retina Screenshot Lightbox -->
  <div id="manual-lightbox" class="manual-lightbox hidden" role="dialog" aria-modal="true" aria-label="Zoomed UI Screenshot" onclick="closeManualLightbox(event)">
    <div class="lightbox-toolbar" onclick="event.stopPropagation()">
      <span class="lightbox-title" id="manual-lightbox-title">Minnie Studio UI</span>
      <div style="display:flex;align-items:center;gap:0.6rem;">
        <div class="ui-theme-pill">
          <button type="button" class="active" data-set-ui-theme="light" onclick="setManualUiTheme('light')">☀️ Light UI</button>
          <button type="button" data-set-ui-theme="dark" onclick="setManualUiTheme('dark')">🌙 Dark UI</button>
        </div>
        <button type="button" class="lightbox-close-btn" onclick="closeManualLightbox(event)">Close ✕</button>
      </div>
    </div>
    <img id="manual-lightbox-img" src="" alt="Zoomed Minnie UI" onclick="event.stopPropagation()" />
  </div>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-bottom" style="border-top:none;padding-top:0;">
        <div>&copy; 2026 Tino Bruno • Sovereign AI Lab • Brussels, Belgium (<a href="https://minniemoe.ai">minniemoe.ai</a> · <a href="https://tinobruno.eu" target="_blank" rel="noopener">tinobruno.eu</a>)</div>
        <div><a href="/">Home</a> · <a href="/manual/">User Manual</a> · <a href="/#download">Download Minnie v2.10</a></div>
      </div>
    </div>
  </footer>

  <script src="/manual/manual.js"></script>
</body>
</html>"""


def build_chapter_page(idx: int, ch: dict) -> str:
    prev_ch = ALL_CHAPTERS[idx - 1] if idx > 0 else None
    next_ch = ALL_CHAPTERS[idx + 1] if idx + 1 < len(ALL_CHAPTERS) else None

    pills_html = "".join(f'<span class="chapter-pill">{esc(p)}</span>' for p in ch.get("pills", []))

    sections_html = []
    onpage_links = []
    for sec in ch["sections"]:
        sid = sec["id"]
        stitle = sec["title"]
        clean_toc = re.sub(r"^\d+\.\s*", "", stitle)
        onpage_links.append(f'          <li><a href="#{esc(sid)}">{esc(clean_toc)}</a></li>')

        fig_block = render_figure(sec["figure"]) if sec.get("figure") else ""
        after_block = sec.get("after_html", "")
        sections_html.append(
            f"""      <section class="manual-section" id="{esc(sid)}">
        <h2>{esc(stitle)} <a href="#{esc(sid)}" class="sec-anchor" aria-label="Permalink">#</a></h2>
        {sec.get("html", "")}
{fig_block}
        {after_block}
      </section>"""
        )

    prev_card = (
        f'<a href="/manual/{esc(prev_ch["slug"])}.html" class="pager-card prev">'
        f'<span class="pager-dir">← Previous • Chapter {esc(prev_ch["num"])}</span>'
        f'<span class="pager-title">{esc(prev_ch["title"])}</span></a>'
        if prev_ch
        else '<a href="/manual/" class="pager-card prev"><span class="pager-dir">← Manual Home</span><span class="pager-title">All 12 Chapters Overview</span></a>'
    )
    next_card = (
        f'<a href="/manual/{esc(next_ch["slug"])}.html" class="pager-card next">'
        f'<span class="pager-dir">Next • Chapter {esc(next_ch["num"])} →</span>'
        f'<span class="pager-title">{esc(next_ch["title"])}</span></a>'
        if next_ch
        else '<a href="/#download" class="pager-card next"><span class="pager-dir">Ready to Try Minnie? →</span><span class="pager-title">Download Minnie v2.10 (€0.00 Forever)</span></a>'
    )

    head = render_head(
        f"Chapter {ch['num']}: {ch['title']} — Minnie User Manual",
        ch["lead"],
        f"/manual/{ch['slug']}.html",
    )

    return "\n".join(
        [
            head,
            '<body class="manual-body">',
            render_header(),
            '  <div class="manual-shell">',
            render_sidebar(ch["slug"]),
            '    <main class="manual-main">',
            '      <div class="chapter-hero">',
            f'        <div class="chapter-eyebrow"><span>{esc(ch["eyebrow"])}</span></div>',
            f'        <h1 class="chapter-title">{esc(ch["title"])}</h1>',
            f'        <p class="chapter-lead">{esc(ch["lead"])}</p>',
            f'        <div class="chapter-pills">{pills_html}</div>',
            "      </div>",
            "\n".join(sections_html),
            '      <nav class="chapter-pager" aria-label="Chapter Pagination">',
            f"        {prev_card}",
            f"        {next_card}",
            "      </nav>",
            "    </main>",
            '    <aside class="manual-onpage-toc" aria-label="On This Page">',
            '      <div class="onpage-toc-title">On This Page</div>',
            '      <ul class="onpage-toc-list">',
            "\n".join(onpage_links),
            "      </ul>",
            "    </aside>",
            "  </div>",
            render_modals_and_footer(),
        ]
    )


def build_hub_index_page() -> str:
    head = render_head(
        "Minnie User Manual (v2.10) — Complete Visual Function-by-Function Guide",
        "Official illustrated user manual for Minnie Personal AI Studio: 1-Click Model Hub, Private Chat & Vision, Self-Healing Apps, 3D Studio, Creative Studio, Logged-In Browser, Agent Studio, and LAN Swarm.",
        "/manual/",
    )

    groups = group_chapters_by_part()
    parts_html = []
    for idx, (part_title, ch_list) in enumerate(groups, start=1):
        cards = []
        for ch in ch_list:
            thumb = ch["thumb"]
            light_img = f"/manual/assets/{thumb}.light.webp"
            dark_img = f"/manual/assets/{thumb}.dark.webp"
            cards.append(
                f"""          <a href="/manual/{esc(ch['slug'])}.html" class="hub-chapter-card">
            <div class="hub-card-thumb">
              <img class="manual-theme-img" src="{esc(light_img)}" data-light="{esc(light_img)}" data-dark="{esc(dark_img)}" alt="{esc(ch['title'])}" loading="lazy" />
            </div>
            <div class="hub-card-body">
              <div class="hub-card-num">CHAPTER {esc(ch['num'])}</div>
              <h3>{esc(ch['title'])}</h3>
              <p>{esc(ch['lead'])}</p>
            </div>
          </a>"""
            )
        parts_html.append(
            f"""      <section class="hub-part-section">
        <div class="hub-part-head">
          <div class="hub-part-eyebrow">SECTION 0{idx}</div>
          <h2 class="hub-part-title">{esc(part_title)}</h2>
        </div>
        <div class="hub-chapters-grid">
{chr(10).join(cards)}
        </div>
      </section>"""
        )

    hero_fig = render_figure(
        {
            "scene": "01_hub_categories",
            "path": "Minnie Desktop Studio → First-Launch Hub (Try the ☀️ Light UI / 🌙 Dark UI Toggle Above!)",
            "caption": "Every screenshot in this manual is rendered directly from Minnie's live WebUI in both Light and Dark themes. Use the toggle in the top bar anytime to match how you run Minnie.",
            "callouts": [],
        }
    )

    return "\n".join(
        [
            head,
            '<body class="manual-body">',
            render_header(),
            '  <div class="manual-shell is-hub">',
            render_sidebar(None),
            '    <main class="manual-main">',
            '      <div class="chapter-hero">',
            '        <div class="chapter-eyebrow"><span>OFFICIAL VISUAL USER MANUAL • MINNIE v2.10 • AI4ALL</span></div>',
            '        <h1 class="chapter-title">Everything Minnie can do, shown screen by screen.</h1>',
            '        <p class="chapter-lead">Welcome to the complete, plain-language guide to <strong>Minnie</strong> — your private personal AI computer for Windows and Apple Silicon Mac. Browse all 12 illustrated chapters below, press <code>Ctrl+K</code> (or <code>/</code>) to jump to any button or feature, and toggle between <strong>☀️ Light UI</strong> and <strong>🌙 Dark UI</strong> screenshots at any time.</p>',
            '        <div style="display:flex;gap:0.75rem;flex-wrap:wrap;margin-top:1.45rem;">',
            '          <a href="/manual/01-getting-started.html" class="btn btn-dark">Start at Chapter 01: First Launch →</a>',
            '          <button type="button" class="btn btn-soft" onclick="openManualSearch()">🔍 Search All Functions (Ctrl K)</button>',
            "        </div>",
            "      </div>",
            hero_fig,
            "\n".join(parts_html),
            "    </main>",
            "  </div>",
            render_modals_and_footer(),
        ]
    )


def build_search_index() -> list[dict]:
    entries = []
    for ch in ALL_CHAPTERS:
        ch_label = f"Chapter {ch['num']} • {ch['short_title']}"
        ch_url = f"/manual/{ch['slug']}.html"
        entries.append(
            {
                "chapter": ch_label,
                "title": ch["title"],
                "url": ch_url,
                "keywords": " ".join(ch.get("pills", [])),
                "snippet": ch["lead"][:190],
                "text": ch["lead"],
            }
        )
        for sec in ch["sections"]:
            body_txt = strip_html(sec.get("html", "") + " " + sec.get("after_html", ""))
            callout_txt = ""
            if sec.get("figure") and sec["figure"].get("callouts"):
                callout_txt = " ".join(f"{lbl}: {dsc}" for _, lbl, dsc in sec["figure"]["callouts"])
            full_txt = f"{body_txt} {callout_txt}".strip()
            snippet = body_txt[:185] + ("..." if len(body_txt) > 185 else "")
            entries.append(
                {
                    "chapter": ch_label,
                    "title": sec["title"],
                    "url": f"{ch_url}#{sec['id']}",
                    "keywords": sec.get("keywords", ""),
                    "snippet": snippet,
                    "text": full_txt,
                }
            )
    return entries


def build_sitemap_xml() -> str:
    urls = [
        ("https://minniemoe.ai/", "1.0"),
        ("https://minniemoe.ai/manual/", "0.9"),
    ]
    for ch in ALL_CHAPTERS:
        urls.append((f"https://minniemoe.ai/manual/{ch['slug']}.html", "0.8"))
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, prio in urls:
        lines.append(f"  <url><loc>{esc(loc)}</loc><priority>{prio}</priority></url>")
    lines.append("</urlset>\n")
    return "\n".join(lines)


def compile_manual_site():
    MANUAL_OUT_DIR.mkdir(parents=True, exist_ok=True)
    (MANUAL_OUT_DIR / "index.html").write_text(build_hub_index_page(), encoding="utf-8")
    print(f"Built {MANUAL_OUT_DIR / 'index.html'}")

    for idx, ch in enumerate(ALL_CHAPTERS):
        out_path = MANUAL_OUT_DIR / f"{ch['slug']}.html"
        out_path.write_text(build_chapter_page(idx, ch), encoding="utf-8")
        print(f"Built {out_path.name}")

    idx_data = build_search_index()
    idx_path = MANUAL_OUT_DIR / "search-index.json"
    idx_path.write_text(json.dumps(idx_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Built {idx_path.name} ({len(idx_data)} searchable sections)")

    sitemap_path = MINNIEMOE_ROOT / "public" / "sitemap.xml"
    sitemap_path.write_text(build_sitemap_xml(), encoding="utf-8")
    print(f"Built {sitemap_path.name} ({2 + len(ALL_CHAPTERS)} URLs)")


if __name__ == "__main__":
    compile_manual_site()

