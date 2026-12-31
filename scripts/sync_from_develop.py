#!/usr/bin/env python3
"""
Smart Feature-Diff, UI Coverage Auditor & Auto-Sync Engine for the Minnie User Manual.

Triggered automatically by:
  1. Git `pre-push` hook in `MinnieTheMoEcher-DEV` whenever pushing `develop`
  2. Antigravity AI agents (via `.agents/rules/minniemoe-manual-sync.md`)
  3. GitHub Actions CI workflow (`.github/workflows/sync-user-manual.yml`)

What it does:
  - Extracts the live UI & feature surface inventory from `MinnieTheMoEcher-DEV`
    (Preview tabs, Creative workflows, Agent Studio sub-tabs, Server sub-tabs,
    Settings tabs, Modals, Launcher categories/packs, and Built-in Agent tools).
  - Detects any BRAND-NEW features/tabs/tools not yet documented in `DOCUMENTED_SURFACES`
    and writes `scripts/UNDOCUMENTED_FEATURES.md` if new prose/scenes are needed.
  - Computes SHA-256 content hashes of `launcher_hub.hpp` and `web/*` so pure backend
    CUDA/CPU commits take <0.2s (zero unnecessary Chrome runs), while any UI change
    selectively re-renders Light & Dark 2x Retina screenshots and rebuilds `/manual/`.
  - With `--commit`, creates a clean local commit in `MinnieMoe` WITHOUT pushing to
    live `minniemoe.ai`, leaving production deployment under explicit user control.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
MINNIEMOE_ROOT = SCRIPT_DIR.parent
DEFAULT_DEV_REPO = MINNIEMOE_ROOT.parent / "MinnieTheMoEcher"
STATE_FILE = SCRIPT_DIR / ".manual_sync_state.json"
UNDOCUMENTED_REPORT = SCRIPT_DIR / "UNDOCUMENTED_FEATURES.md"

sys.path.insert(0, str(SCRIPT_DIR))
import build_manual_site  # noqa: E402
import capture_webui  # noqa: E402

# ==============================================================================
# Authoritative Registry of Documented Minnie Features (Chapters 01 – 12)
# Whenever a brand-new tab, workflow, sub-tab, modal, pack, or agent tool is added
# to MinnieTheMoEcher-DEV, document it in manual_content_p1/p2.py + capture_webui.py
# and register its ID below to mark it covered.
# ==============================================================================
DOCUMENTED_SURFACES: dict[str, list[str]] = {
    "preview_tabs": [
        "tab-3d",
        "tab-agents",
        "tab-browser",
        "tab-code",
        "tab-console",
        "tab-creative",
        "tab-playlists",
        "tab-preview",
        "tab-retrieved",
        "tab-server",
        "tab-settings",
        "tab-swarm",
    ],
    "creative_workflows": [
        "audiovisual_storyboard",
        "image_edit_inpaint",
        "text_or_image_to_video",
        "text_to_audio_sfx",
        "text_to_image",
        "text_to_music",
        "text_to_speech",
    ],
    "agent_subtabs": [
        "agents-pane-gallery",
        "agents-pane-gateway",
        "agents-pane-graph",
        "agents-pane-hub",
        "agents-pane-memory",
        "agents-pane-oauth",
        "agents-pane-scheduler",
    ],
    "server_subtabs": [
        "server-subtab-experts",
        "server-subtab-kv",
        "server-subtab-perf",
        "server-subtab-status",
    ],
    "settings_tabs": [
        "settings-tab-agentic",
        "settings-tab-general",
    ],
    "top_modals": [
        "agent-designer-modal",
        "agent-details-modal",
        "agent-publish-modal",
        "agent-run-modal",
        "agentic-auth-modal",
        "captcha-verification-modal",
        "confirm-clear-chat-modal",
        "image-lightbox-modal",
        "lan-companion-modal",
        "mcp-server-modal",
        "oauth-provider-config-card",
        "photo-texture-crop-modal",
        "schedule-editor-card",
        "swarm-pipeline-consent-modal",
        "swarm-pipeline-create-modal",
    ],
    "launcher_categories": [
        "all",
        "business",
        "coding",
        "creative",
        "education",
        "science",
    ],
    "creative_packs": [
        "creative_audio_suite",
        "creative_fast_image",
        "creative_flux_dev",
        "creative_flux_edit",
        "creative_flux_image",
        "creative_video_16gb",
        "creative_video_ltx",
        "creative_video_pro",
    ],
    "agent_tools": [
        "browser_action",
        "create_3d_model",
        "edit_file",
        "execute_command",
        "fetch_url",
        "inspect_live_preview",
        "invoke_agent",
        "list_directory",
        "queue_oauth_action",
        "read_file",
        "record_video",
        "search_files",
        "search_past_chats",
        "send_notification",
        "web_search",
        "write_file",
    ],
}


def git_out(repo: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return res.stdout.strip() if res.returncode == 0 else ""


def hash_files(paths: list[Path]) -> str:
    h = hashlib.sha256()
    for p in sorted(paths):
        if p.is_file():
            h.update(p.name.encode("utf-8"))
            h.update(b"\0")
            h.update(p.read_bytes())
            h.update(b"\0")
    return h.hexdigest()[:24]


def compute_source_fingerprints(dev_repo: Path) -> dict[str, str]:
    launcher_hpp = dev_repo / "installer" / "shared" / "launcher_hub.hpp"
    web_dir = dev_repo / "web"
    web_files = [
        web_dir / "index.html",
        web_dir / "style.css",
        web_dir / "script.js",
        web_dir / "favicon.svg",
    ]
    manual_gen_files = [
        SCRIPT_DIR / "capture_webui.py",
        SCRIPT_DIR / "mock_moecher_data.py",
        SCRIPT_DIR / "manual_content_p1.py",
        SCRIPT_DIR / "manual_content_p2.py",
        SCRIPT_DIR / "build_manual_site.py",
        MINNIEMOE_ROOT / "public" / "manual" / "manual.css",
        MINNIEMOE_ROOT / "public" / "manual" / "manual.js",
    ]
    return {
        "launcher_hash": hash_files([launcher_hpp]),
        "webui_hash": hash_files(web_files),
        "generator_hash": hash_files(manual_gen_files),
    }


def extract_live_surfaces(dev_repo: Path) -> dict[str, list[str]]:
    html_txt = (dev_repo / "web" / "index.html").read_text(encoding="utf-8")
    js_txt = (dev_repo / "web" / "script.js").read_text(encoding="utf-8")
    hpp_txt = (dev_repo / "installer" / "shared" / "launcher_hub.hpp").read_text(encoding="utf-8")

    # Top-level modal dialogs (role="dialog" / role="alertdialog" / agentic-modal-overlay / photo-crop-modal-backdrop)
    top_modals = set()
    for m in re.finditer(
        r'<div[^>]+(?:class="[^"]*(?:agentic-modal-overlay|agentic-modal-backdrop|photo-crop-modal-backdrop|image-lightbox-modal)[^"]*"[^>]*id="([^"]+)"|id="([^"]+)"[^>]*class="[^"]*(?:agentic-modal-overlay|agentic-modal-backdrop|photo-crop-modal-backdrop|image-lightbox-modal)[^"]*")',
        html_txt,
    ):
        mid = m.group(1) or m.group(2)
        if mid:
            top_modals.add(mid)

    m_tools = re.search(r"ALL_AGENT_TOOLS\s*=\s*\[(.*?)\]", js_txt, re.S)
    tools = sorted(set(re.findall(r"'([a-z0-9_]+)'", m_tools.group(1)))) if m_tools else []

    return {
        "preview_tabs": sorted(set(re.findall(r'data-tab="(tab-[a-z0-9_-]+)"', html_txt))),
        "creative_workflows": sorted(set(re.findall(r'data-wf="([^"]+)"', html_txt))),
        "agent_subtabs": sorted(set(re.findall(r'id="(agents-pane-[a-z0-9_-]+)"', html_txt))),
        "server_subtabs": sorted(set(re.findall(r'id="(server-subtab-(?!btn)[a-z0-9_-]+)"', html_txt))),
        "settings_tabs": sorted(set(re.findall(r'id="(settings-tab-[a-z0-9_-]+)"', html_txt))),
        "top_modals": sorted(top_modals),
        "launcher_categories": sorted(set(re.findall(r"\{\s*id:'([a-z0-9_]+)',\s*icon:", hpp_txt))),
        "creative_packs": sorted(set(re.findall(r"\{key:'(creative_[a-z0-9_]+)'", hpp_txt))),
        "agent_tools": tools,
    }


def audit_feature_coverage(dev_repo: Path) -> dict[str, list[str]]:
    live = extract_live_surfaces(dev_repo)
    undocumented: dict[str, list[str]] = {}
    for category, live_items in live.items():
        known = set(DOCUMENTED_SURFACES.get(category, []))
        missing = [x for x in live_items if x not in known]
        if missing:
            undocumented[category] = missing
    return undocumented


def write_or_clear_undocumented_report(undocumented: dict[str, list[str]], dev_sha: str):
    if not undocumented:
        if UNDOCUMENTED_REPORT.exists():
            UNDOCUMENTED_REPORT.unlink()
        return

    lines = [
        "# Undocumented New Features Detected in `MinnieTheMoEcher-DEV`",
        "",
        f"Detected at `develop` commit `{dev_sha[:10]}`. Add plain-language user documentation in",
        "`scripts/manual_content_p1.py` or `scripts/manual_content_p2.py`, add a screenshot scene in",
        "`scripts/capture_webui.py` (if visual), and register the IDs in `DOCUMENTED_SURFACES` inside",
        "`scripts/sync_from_develop.py`:",
        "",
    ]
    for cat, items in undocumented.items():
        lines.append(f"## `{cat}`")
        for it in items:
            lines.append(f"- `{it}`")
        lines.append("")
    UNDOCUMENTED_REPORT.write_text("\n".join(lines), encoding="utf-8")


def load_state() -> dict:
    if STATE_FILE.is_file():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_state(state: dict):
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def auto_commit_local(dev_sha: str, undocumented: dict[str, list[str]]):
    # Stage only User Manual artifacts & sync state — never stage unrelated edits in MinnieMoe
    stage_Targets = ["public/manual", "public/sitemap.xml", "scripts/.manual_sync_state.json"]
    if UNDOCUMENTED_REPORT.exists():
        stage_Targets.append("scripts/UNDOCUMENTED_FEATURES.md")
    subprocess.run(["git", "-C", str(MINNIEMOE_ROOT), "add", "--", *stage_Targets], check=False)

    # Check if anything staged actually changed
    diff_chk = subprocess.run(["git", "-C", str(MINNIEMOE_ROOT), "diff", "--cached", "--quiet"])
    if diff_chk.returncode == 0:
        print("[Manual Sync] No file diffs in public/manual — MinnieMoe is already up to date.")
        return False

    short_sha = dev_sha[:8] if dev_sha else "HEAD"
    note = f" ({sum(len(v) for v in undocumented.values())} new surface(s) flagged)" if undocumented else ""
    msg = f"docs(manual): sync User Manual with MinnieTheMoEcher-DEV develop@{short_sha}{note}"
    res = subprocess.run(
        ["git", "-C", str(MINNIEMOE_ROOT), "commit", "-m", msg],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode == 0:
        print(f"[Manual Sync] ✓ Committed locally in MinnieMoe: {msg}")
        print(f"[Manual Sync]   (Not pushed live yet — run 'git -C \"{MINNIEMOE_ROOT}\" push' when ready to publish to minniemoe.ai)")
        return True
    print(f"[Manual Sync] Warning: git commit returned {res.returncode}: {res.stderr.strip()}", file=sys.stderr)
    return False


def main():
    ap = argparse.ArgumentParser(description="Smart User Manual sync & feature coverage auditor for MinnieTheMoEcher-DEV -> MinnieMoe.")
    ap.add_argument("--dev-repo", type=Path, default=DEFAULT_DEV_REPO, help="Path to MinnieTheMoEcher-DEV repo")
    ap.add_argument("--to-sha", default="", help="Target develop commit SHA being pushed")
    ap.add_argument("--audit-only", action="store_true", help="Only run new-feature surface coverage audit without rendering")
    ap.add_argument("--seed-state", action="store_true", help="Record current source hashes into .manual_sync_state.json without re-rendering existing assets")
    ap.add_argument("--force", action="store_true", help="Force full screenshot re-render even if UI hashes match")
    ap.add_argument("--commit", action="store_true", help="Auto-commit updated manual locally in MinnieMoe (does NOT push)")
    ap.add_argument("--strict", action="store_true", help="Exit with code 2 if brand-new undocumented UI features are found")
    args = ap.parse_args()

    dev_repo = args.dev_repo.resolve()
    if not (dev_repo / "web" / "index.html").is_file():
        sys.exit(f"[Manual Sync] Error: MinnieTheMoEcher-DEV WebUI not found at {dev_repo / 'web' / 'index.html'}")

    dev_sha = args.to_sha or git_out(dev_repo, "rev-parse", "HEAD") or "unknown"
    strict_mode = args.strict or os.environ.get("MINNIE_MANUAL_STRICT") == "1"

    # 1. Audit for brand-new undocumented UI tabs, workflows, modals, packs, or agent tools
    undocumented = audit_feature_coverage(dev_repo)
    write_or_clear_undocumented_report(undocumented, dev_sha)

    if undocumented:
        total_new = sum(len(v) for v in undocumented.values())
        print(f"\n[Manual Sync] ⚠️  NEW UNDOCUMENTED FEATURE SURFACE(S) DETECTED ({total_new}):")
        for cat, items in undocumented.items():
            print(f"   • {cat}: {', '.join(items)}")
        print(f"   -> Details written to: {UNDOCUMENTED_REPORT}")
        print("   -> Tip: Ask Antigravity ('update the MinnieMoe user manual for the new feature') or update scripts/manual_content_p*.py.\n")
    else:
        print("[Manual Sync] ✓ Feature surface audit passed: 100% of UI tabs, workflows, modals & tools are documented.")

    if args.audit_only:
        if strict_mode and undocumented:
            sys.exit(2)
        return

    curr_fp = compute_source_fingerprints(dev_repo)
    if args.seed_state:
        save_state(
            {
                "last_synced_develop_sha": dev_sha,
                **curr_fp,
                "undocumented_surfaces": undocumented,
            }
        )
        print(f"[Manual Sync] ✓ Seeded baseline state in {STATE_FILE.name} for develop@{dev_sha[:8]}.")
        return

    # 2. Smart Content-Hash Incremental Rebuild
    prev = load_state()

    launcher_changed = args.force or (prev.get("launcher_hash") != curr_fp["launcher_hash"])
    webui_changed = args.force or (prev.get("webui_hash") != curr_fp["webui_hash"])
    gen_changed = args.force or (prev.get("generator_hash") != curr_fp["generator_hash"])

    # Verify all expected .webp assets exist on disk
    all_scenes = capture_webui.build_scenes()
    missing_scenes = [
        s["id"]
        for s in all_scenes
        if not (capture_webui.DEFAULT_OUT_DIR / f"{s['id']}.light.webp").is_file()
        or not (capture_webui.DEFAULT_OUT_DIR / f"{s['id']}.dark.webp").is_file()
    ]

    t0 = time.time()
    if not launcher_changed and not webui_changed and not gen_changed and not missing_scenes:
        print(f"[Manual Sync] ✓ Zero WebUI / Launcher / prose changes since last sync ({dev_sha[:8]}) — skipped in {time.time() - t0:.2f}s.")
    else:
        scenes_to_render: set[str] | None = None
        should_capture = False

        if webui_changed or (gen_changed and prev.get("generator_hash") is None):
            should_capture = True
            scenes_to_render = None  # Full render
        elif launcher_changed or missing_scenes:
            should_capture = True
            scenes_to_render = set(missing_scenes)
            if launcher_changed:
                scenes_to_render.update(s["id"] for s in all_scenes if s["page"] == "launcher")

        if should_capture:
            scope_lbl = "all 33 scenes" if scenes_to_render is None else f"{len(scenes_to_render)} changed scene(s)"
            print(f"[Manual Sync] Rendering {scope_lbl} in Light & Dark themes from {dev_repo.name}...")
            capture_webui.render_all_scenes(dev_repo, capture_webui.DEFAULT_OUT_DIR, scenes_to_render)

        print("[Manual Sync] Compiling 12-chapter HTML manual & search-index.json...")
        build_manual_site.compile_manual_site()
        print(f"[Manual Sync] ✓ Manual rebuild finished in {time.time() - t0:.1f}s.")

    save_state(
        {
            "last_synced_develop_sha": dev_sha,
            **curr_fp,
            "undocumented_surfaces": undocumented,
        }
    )

    if args.commit:
        auto_commit_local(dev_sha, undocumented)

    if strict_mode and undocumented:
        sys.exit(2)


if __name__ == "__main__":
    main()
