#!/usr/bin/env python3
"""
Publish Minnie Universal Linux Release (`.deb` + Portable `.tar.gz` + `SHA256SUMS-linux.txt`)
to `tinobruno/MinnieMoe` GitHub Releases and atomically sync SHA-256 checksums & download
links across the GitHub Release body, `README.md`, and `public/index.html` (`minniemoe.ai`).

Zero external Python dependencies (uses Python 3 stdlib only).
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
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
MINNIEMOE_ROOT = SCRIPT_DIR.parent
DEFAULT_DIST_DIR = MINNIEMOE_ROOT.parent / "MinnieTheMoEcher" / "dist"
GITHUB_REPO = "tinobruno/MinnieMoe"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(4 * 1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def resolve_github_token() -> str:
    for env_key in ("GITHUB_TOKEN", "GH_TOKEN"):
        val = os.environ.get(env_key, "").strip()
        if val:
            return val

    # Try GitHub CLI (`gh auth token`)
    try:
        res = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass

    # Try git credential helper (`git credential fill`)
    try:
        res = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True,
            text=True,
            timeout=10,
            cwd=str(MINNIEMOE_ROOT),
            check=False,
        )
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                if line.startswith("password=") and line[len("password="):].strip():
                    return line[len("password="):].strip()
    except Exception:
        pass

    raise RuntimeError(
        "No GitHub token found. Export GITHUB_TOKEN=<pat>, run `gh auth login`, "
        "or configure `git credential` for github.com."
    )


def gh_api_json(method: str, url: str, token: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "minniemoe-release-publisher")
    if data is not None:
        req.add_header("Content-Type", "application/json; charset=utf-8")

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API {method} {url} failed ({e.code}): {err_body}") from e


def upload_release_asset(upload_url_tmpl: str, token: str, file_path: Path, content_type: str) -> dict:
    base_upload_url = upload_url_tmpl.split("{", 1)[0]
    target_url = f"{base_upload_url}?name={urllib.parse.quote(file_path.name)}"
    size_bytes = file_path.stat().st_size
    size_mb = size_bytes / (1024.0 * 1024.0)
    print(f"==> Uploading {file_path.name} ({size_mb:.2f} MB) to {GITHUB_REPO}...", flush=True)
    t0 = time.time()

    # Use curl for large binary streaming when available (handles 400+ MB cleanly with HTTP/2 & retries),
    # falling back to urllib streaming file object.
    try:
        curl_res = subprocess.run(
            [
                "curl",
                "--fail-with-body",
                "-sS",
                "--retry",
                "3",
                "-X",
                "POST",
                "-H",
                f"Authorization: Bearer {token}",
                "-H",
                "Accept: application/vnd.github+json",
                "-H",
                "X-GitHub-Api-Version: 2022-11-28",
                "-H",
                f"Content-Type: {content_type}",
                "--data-binary",
                f"@{file_path}",
                target_url,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if curl_res.returncode == 0 and curl_res.stdout.strip():
            dt = time.time() - t0
            print(f"    Uploaded {file_path.name} in {dt:.1f}s.")
            return json.loads(curl_res.stdout)
    except FileNotFoundError:
        pass

    with file_path.open("rb") as f:
        req = urllib.request.Request(target_url, data=f, method="POST")
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        req.add_header("User-Agent", "minniemoe-release-publisher")
        req.add_header("Content-Type", content_type)
        req.add_header("Content-Length", str(size_bytes))
        with urllib.request.urlopen(req, timeout=1800) as resp:
            out = json.loads(resp.read().decode("utf-8"))
    dt = time.time() - t0
    print(f"    Uploaded {file_path.name} in {dt:.1f}s.")
    return out


def build_ordered_checksum_lines(version: str, digests: dict[str, str]) -> list[str]:
    preferred_order = [
        f"Minnie-Setup-{version}-win-x64.exe",
        f"Minnie-{version}-win-x64-portable.zip",
        f"Minnie-{version}-macos-arm64.dmg",
        f"Minnie-{version}-linux-amd64.deb",
        f"Minnie-{version}-linux-x64-portable.tar.gz",
    ]
    lines: list[str] = []
    seen: set[str] = set()
    for name in preferred_order:
        if name in digests:
            lines.append(f"{digests[name]}  {name}")
            seen.add(name)
    for name in sorted(digests.keys()):
        if name not in seen and not name.endswith(".txt"):
            lines.append(f"{digests[name]}  {name}")
    return lines


def build_release_body(version: str, checksum_block: str) -> str:
    return (
        f"## MinnieMoe {version} — Your Personal AI Studio (`€0.00` / Token Forever)\n\n"
        "Run private chat, local long-term memory, GPU Creative Studio (images, diagrams, video & speech), "
        "self-healing live apps & 3D worlds (`.GLB` / `.OBJ`), and an authenticated local browser assistant — "
        "**100% locally on your own Windows PC, Apple Silicon Mac, or Linux PC** with zero Docker and zero monthly subscriptions.\n\n"
        "### ⬇️ Downloads\n"
        f"- **🪟 Windows 10 / 11 (64-bit) GUI Installer (Recommended):** `Minnie-Setup-{version}-win-x64.exe`\n"
        "  *(Includes `Minnie.exe` Desktop Studio + NVIDIA GeForce RTX CUDA, AMD Radeon RX HIP, and Universal Multi-ISA CPU + Intel iGPU engines)*\n"
        f"- **🪟 Windows 10 / 11 (64-bit) Portable ZIP (No Install):** `Minnie-{version}-win-x64-portable.zip`\n"
        f"- **🍏 macOS 15+ (Apple Silicon `M1 – M6`) Drag-and-Drop DMG:** `Minnie-{version}-macos-arm64.dmg`\n"
        "  *(Includes `Minnie.app` Desktop Studio + native Metal 4 / MPP & Accelerate `moecher` Runtime)*\n"
        f"- **🐧 Linux (Ubuntu 22.04 / 24.04 & Debian 64-bit) Universal Installer:** `Minnie-{version}-linux-amd64.deb`\n"
        "  *(Universal All-in-One: native GTK3/WebKit2GTK `Minnie` Desktop Studio + NVIDIA CUDA, AMD ROCm/HIP, and Multi-ISA AVX-512/AVX2 CPU + Intel iGPU engines)*\n"
        f"- **🐧 Linux (64-bit Any Distro) Universal Portable Archive:** `Minnie-{version}-linux-x64-portable.tar.gz`\n\n"
        "> **🪟 Windows 11 First-Launch Tip:** If Windows SmartScreen shows *\"Windows protected your PC\"*, click **More info** → **Run anyway**.\n>\n"
        "> **🍏 macOS First-Launch Tip:** Drag `Minnie.app` to `Applications`. If macOS Gatekeeper prompts on first open, go to **System Settings → Privacy & Security → Open Anyway** (or run `xattr -cr /Applications/Minnie.app` once in Terminal).\n>\n"
        f"> **🐧 Linux First-Launch Tip:** On Ubuntu/Debian run `sudo apt install ./Minnie-{version}-linux-amd64.deb` and launch `minnie` (or extract `Minnie-{version}-linux-x64-portable.tar.gz` and run `./Minnie`).\n\n"
        "### 📖 Resources\n"
        "- **Website:** https://minniemoe.ai\n"
        "- **Visual User Manual:** https://minniemoe.ai/manual/\n"
        "- **1-Click Model Packs:** https://huggingface.co/TinoBruno\n\n"
        f"### 🔐 SHA-256 Checksums\n```text\n{checksum_block}\n```\n"
    )


def update_readme_and_index(version: str, checksum_block: str) -> None:
    readme_path = MINNIEMOE_ROOT / "README.md"
    if readme_path.exists():
        txt = readme_path.read_text(encoding="utf-8")
        txt = txt.replace(
            "<b>Download Windows &amp; Mac</b>",
            "<b>Download Windows, Mac &amp; Linux</b>",
        )
        txt = txt.replace(
            "**100% locally on the Windows PC or Apple Silicon Mac you already own**",
            "**100% locally on the Windows PC, Apple Silicon Mac, or Linux machine you already own**",
        )

        linux_row = (
            f"| **🐧 Linux x86_64 (Ubuntu / Debian / Portable)** | "
            f"[**`Minnie-{version}-linux-amd64.deb`**](https://github.com/{GITHUB_REPO}/releases/latest/download/Minnie-{version}-linux-amd64.deb) *(Universal `.deb`)*<br>"
            f"[`Minnie-{version}-linux-x64-portable.tar.gz`](https://github.com/{GITHUB_REPO}/releases/latest/download/Minnie-{version}-linux-x64-portable.tar.gz) *(Portable `.tar.gz`)* | "
            "**NVIDIA GeForce RTX** (`CUDA`), **AMD Radeon RX** (`ROCm / HIP`), & **Universal Multi-ISA CPU** (`AVX-512` / `AVX-VNNI` / `AVX2` + Intel iGPU) |"
        )
        if f"Minnie-{version}-linux-amd64.deb" not in txt:
            mac_row_re = re.compile(r"^(\| \*\*🍏 macOS[^\n]*\n)", re.MULTILINE)
            txt, n_sub = mac_row_re.subn(r"\1" + linux_row + "\n", txt, count=1)
            if n_sub == 0:
                print("[WARN] Could not locate macOS row in README.md download table.", file=sys.stderr)

        sums_re = re.compile(
            r"(### `" + re.escape(version) + r"` SHA-256 Checksums\s*```text\n)(.*?)(\n```)",
            re.DOTALL,
        )
        txt = sums_re.sub(r"\g<1>" + checksum_block + r"\g<3>", txt, count=1)
        readme_path.write_text(txt, encoding="utf-8")
        print(f"==> Updated {readme_path}")

    index_path = MINNIEMOE_ROOT / "public" / "index.html"
    if index_path.exists():
        html = index_path.read_text(encoding="utf-8")
        pre_re = re.compile(r'(<pre id="checksum-pre">)(.*?)(</pre>)', re.DOTALL)
        html, n_pre = pre_re.subn(r"\g<1>" + checksum_block + r"\g<3>", html, count=1)
        if n_pre == 0:
            print("[WARN] Could not locate <pre id=\"checksum-pre\"> in public/index.html.", file=sys.stderr)
        index_path.write_text(html, encoding="utf-8")
        print(f"==> Updated {index_path}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Publish Minnie Universal Linux Release to MinnieMoe & minniemoe.ai")
    ap.add_argument("--version", default="v2.10", help="Release tag (default: v2.10)")
    ap.add_argument("--dist-dir", default=str(DEFAULT_DIST_DIR), help="Directory containing built Linux artifacts")
    ap.add_argument("--dry-run", action="store_true", help="Verify local artifacts without uploading or pushing")
    ap.add_argument("--no-push", action="store_true", help="Upload GitHub Release assets & update files without git push")
    args = ap.parse_args()

    version = args.version if args.version.startswith("v") else f"v{args.version}"
    dist_dir = Path(args.dist_dir).expanduser().resolve()

    deb_path = dist_dir / f"Minnie-{version}-linux-amd64.deb"
    tar_path = dist_dir / f"Minnie-{version}-linux-x64-portable.tar.gz"
    sums_path = dist_dir / "SHA256SUMS-linux.txt"

    for p in (deb_path, tar_path):
        if not p.is_file():
            print(f"[ERROR] Missing built Linux artifact: {p}", file=sys.stderr)
            print("        Build it first in MinnieTheMoEcher via:", file=sys.stderr)
            print("          bash installer/build_linux_package.sh --auto-deps --install-local", file=sys.stderr)
            return 1

    print("==> Computing & verifying local SHA-256 checksums...")
    deb_sha = sha256_file(deb_path)
    tar_sha = sha256_file(tar_path)
    sums_content = f"{deb_sha}  {deb_path.name}\n{tar_sha}  {tar_path.name}\n"
    sums_path.write_text(sums_content, encoding="utf-8")
    print(f"    {deb_sha}  {deb_path.name}")
    print(f"    {tar_sha}  {tar_path.name}")

    if args.dry_run:
        print("==> [--dry-run] Local artifacts verified cleanly. Exiting without GitHub upload.")
        return 0

    token = resolve_github_token()
    rel_url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/tags/{version}"
    rel = gh_api_json("GET", rel_url, token)
    rel_id = rel["id"]
    upload_url_tmpl = rel["upload_url"]
    print(f"==> Found GitHub Release {GITHUB_REPO}@{version} (id={rel_id})")

    to_upload = [
        (deb_path, "application/vnd.debian.binary-package"),
        (tar_path, "application/gzip"),
        (sums_path, "text/plain; charset=utf-8"),
    ]
    existing_by_name = {a["name"]: a for a in rel.get("assets", [])}

    for fpath, ctype in to_upload:
        if fpath.name in existing_by_name:
            old_id = existing_by_name[fpath.name]["id"]
            print(f"==> Replacing existing asset {fpath.name} (id={old_id})...")
            gh_api_json("DELETE", f"https://api.github.com/repos/{GITHUB_REPO}/releases/assets/{old_id}", token)
        upload_release_asset(upload_url_tmpl, token, fpath, ctype)

    # Re-fetch release to verify GitHub's authoritative SHA-256 digests across all OSes
    rel = gh_api_json("GET", rel_url, token)
    digests: dict[str, str] = {}
    for asset in rel.get("assets", []):
        name = asset.get("name", "")
        raw_digest = asset.get("digest") or ""
        if raw_digest.startswith("sha256:"):
            digests[name] = raw_digest.split("sha256:", 1)[1]

    digests.setdefault(deb_path.name, deb_sha)
    digests.setdefault(tar_path.name, tar_sha)
    if digests.get(deb_path.name) != deb_sha:
        raise RuntimeError(f"GitHub SHA-256 mismatch for {deb_path.name}: {digests.get(deb_path.name)} != {deb_sha}")
    if digests.get(tar_path.name) != tar_sha:
        raise RuntimeError(f"GitHub SHA-256 mismatch for {tar_path.name}: {digests.get(tar_path.name)} != {tar_sha}")

    checksum_block = "\n".join(build_ordered_checksum_lines(version, digests))
    new_body = build_release_body(version, checksum_block)
    gh_api_json(
        "PATCH",
        f"https://api.github.com/repos/{GITHUB_REPO}/releases/{rel_id}",
        token,
        {"body": new_body},
    )
    print(f"==> Updated GitHub Release notes for {GITHUB_REPO}@{version}")

    update_readme_and_index(version, checksum_block)

    if not args.no_push:
        subprocess.run(["git", "add", "README.md", "public/index.html"], cwd=str(MINNIEMOE_ROOT), check=True)
        diff_rc = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(MINNIEMOE_ROOT), check=False).returncode
        if diff_rc != 0:
            subprocess.run(
                ["git", "commit", "-m", f"release(linux): publish Minnie {version} universal Linux .deb & portable archive"],
                cwd=str(MINNIEMOE_ROOT),
                check=True,
            )
            subprocess.run(["git", "push", "origin", "main"], cwd=str(MINNIEMOE_ROOT), check=True)
            print("==> Committed and pushed MinnieMoe (origin/main) -> minniemoe.ai!")
        else:
            print("==> README.md and public/index.html already up to date.")

    print("\n==============================================================================")
    print(f"  Minnie {version} Universal Linux Release Is LIVE!")
    print(f"    Release : https://github.com/{GITHUB_REPO}/releases/tag/{version}")
    print("    Direct  : https://minniemoe.ai/download/linux")
    print("==============================================================================")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
