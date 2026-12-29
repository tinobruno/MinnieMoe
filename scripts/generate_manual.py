#!/usr/bin/env python3
"""
Master 1-Command Repeatable User Manual Builder for MinnieMoe (minniemoe.ai).

Whenever features or WebUI screens change in `MinnieTheMoEcher-DEV` (`../MinnieTheMoEcher`),
re-run this single script to:
  1. Boot the real Minnie Launcher Hub (`launcher_hub.hpp`) & WebUI (`web/`) against
     deterministic mock endpoints and render all 66 Light & Dark 2x Retina screenshots
     via headless Chrome CDP (`scripts/capture_webui.py`).
  2. Compile the 12-chapter User Manual HTML pages and full-text search index into
     `public/manual/` (`scripts/build_manual_site.py`).

Usage:
  python scripts/generate_manual.py
  python scripts/generate_manual.py --skip-capture
  python scripts/generate_manual.py --only 04_live_preview_autofix 10_swarm_overview
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import build_manual_site  # noqa: E402
import capture_webui  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Build the MinnieMoe illustrated User Manual end-to-end.")
    ap.add_argument(
        "--dev-repo",
        type=Path,
        default=capture_webui.DEFAULT_DEV_REPO,
        help="Path to MinnieTheMoEcher-DEV repository (default: ../MinnieTheMoEcher)",
    )
    ap.add_argument(
        "--skip-capture",
        action="store_true",
        help="Skip headless Chrome screenshot rendering and only rebuild HTML + search-index.json",
    )
    ap.add_argument(
        "--only",
        nargs="*",
        help="Re-render only specific screenshot scene IDs before rebuilding HTML",
    )
    args = ap.parse_args()

    t0 = time.time()
    if not args.skip_capture:
        if not (args.dev_repo / "web" / "index.html").is_file():
            sys.exit(f"Error: MinnieTheMoEcher-DEV WebUI not found at {args.dev_repo / 'web' / 'index.html'}")
        only_set = set(args.only) if args.only else None
        print("=== Step 1/2: Rendering Internal WebUI & Launcher Screenshots (Light + Dark) ===")
        capture_webui.render_all_scenes(args.dev_repo, capture_webui.DEFAULT_OUT_DIR, only_set)

    print("=== Step 2/2: Compiling 12-Chapter User Manual HTML & Search Index ===")
    build_manual_site.compile_manual_site()
    print(f"=== User Manual Complete in {time.time() - t0:.1f}s -> public/manual/ ===")


if __name__ == "__main__":
    main()

