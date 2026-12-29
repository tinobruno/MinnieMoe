#!/usr/bin/env python3
"""
Installs (or updates) the Git `pre-push` hook inside `MinnieTheMoEcher-DEV` (`../MinnieTheMoEcher`)
so that every `git push` of the `develop` branch automatically runs `scripts/sync_from_develop.py --commit`
in `MinnieMoe`, keeping the User Manual screenshots, HTML, and feature audit in sync locally.

Usage:
  python scripts/install_develop_hook.py
"""

from __future__ import annotations

import argparse
import os
import stat
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
MINNIEMOE_ROOT = SCRIPT_DIR.parent
DEFAULT_DEV_REPO = MINNIEMOE_ROOT.parent / "MinnieTheMoEcher"

HOOK_MARKER = "# >>> MINNIEMOE-USER-MANUAL-AUTO-SYNC >>>"
HOOK_END = "# <<< MINNIEMOE-USER-MANUAL-AUTO-SYNC <<<"

HOOK_BLOCK_TEMPLATE = """{marker}
# Automatically syncs the MinnieMoe User Manual (screenshots + HTML + feature audit)
# locally into ../MinnieMoe whenever `develop` is pushed in MinnieTheMoEcher-DEV.
# Bypass once if needed with: MINNIE_SKIP_MANUAL_SYNC=1 git push
if [ "${{MINNIE_SKIP_MANUAL_SYNC:-0}}" != "1" ]; then
  while read local_ref local_sha remote_ref remote_sha; do
    case "$local_ref:$remote_ref" in
      refs/heads/develop:*|*:refs/heads/develop)
        REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)"
        SYNC_SCRIPT="$REPO_ROOT/../MinnieMoe/scripts/sync_from_develop.py"
        if [ -f "$SYNC_SCRIPT" ]; then
          PY_BIN=""
          if command -v python >/dev/null 2>&1; then PY_BIN="python"
          elif command -v python3 >/dev/null 2>&1; then PY_BIN="python3"
          fi
          if [ -n "$PY_BIN" ]; then
            echo "[pre-push] Syncing MinnieMoe User Manual from develop ($local_sha)..."
            "$PY_BIN" "$SYNC_SCRIPT" --dev-repo "$REPO_ROOT" --to-sha "$local_sha" --commit
            rc=$?
            if [ $rc -ne 0 ]; then
              echo "[pre-push] MinnieMoe User Manual sync exited with status $rc."
              exit $rc
            fi
          fi
        fi
        break
        ;;
    esac
  done
fi
{end}
"""


def install_hook(dev_repo: Path):
    git_dir = dev_repo / ".git"
    if not git_dir.is_dir():
        sys.exit(f"Error: {git_dir} not found.")

    hooks_dir = git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "pre-push"

    block = HOOK_BLOCK_TEMPLATE.format(marker=HOOK_MARKER, end=HOOK_END)

    if hook_path.is_file():
        existing = hook_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        if HOOK_MARKER in existing and HOOK_END in existing:
            s = existing.index(HOOK_MARKER)
            e = existing.index(HOOK_END) + len(HOOK_END)
            updated = existing[:s] + block.strip() + existing[e:]
        else:
            updated = existing.rstrip() + "\n\n" + block
    else:
        updated = "#!/bin/sh\n\n" + block

    # Always write LF line endings for POSIX /bin/sh compatibility on Git for Windows, macOS, and Linux
    hook_path.write_bytes(updated.replace("\r\n", "\n").encode("utf-8"))
    try:
        st = os.stat(hook_path)
        os.chmod(hook_path, st.st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    except Exception:
        pass
    print(f"Installed pre-push hook -> {hook_path}")


def main():
    ap = argparse.ArgumentParser(description="Install MinnieMoe User Manual pre-push hook into MinnieTheMoEcher-DEV.")
    ap.add_argument("--dev-repo", type=Path, default=DEFAULT_DEV_REPO)
    args = ap.parse_args()
    install_hook(args.dev_repo.resolve())


if __name__ == "__main__":
    main()
