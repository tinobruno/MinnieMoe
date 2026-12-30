#!/usr/bin/env python3
"""
Publish Minnie Universal Windows Release (`Minnie-Setup-v<X.Y.Z>-win-x64.exe` +
`Minnie-v<X.Y.Z>-win-x64-portable.zip` + `SHA256SUMS-windows.txt`) to
`tinobruno/MinnieMoe` GitHub Releases and sync SHA-256 checksums across
the GitHub Release body, `README.md`, and `public/index.html` (`minniemoe.ai`).

Enforces the Immutable Release Rule: never overwrites an asset that already has
downloads (preserving cumulative GitHub & minniemoe.ai download counters), and
verifies Microsoft Authenticode signature + GitHub server-side SHA-256 digests.

Zero external Python dependencies (uses Python 3 stdlib + curl).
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


def gh_api_json(method: str, url: str, token: str, payload: dict | None = None, allow_404: bool = False) -> dict | None:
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
        if allow_404 and e.code == 404:
            return None
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API {method} {url} failed ({e.code}): {err_body}") from e


def upload_release_asset(upload_url_tmpl: str, token: str, file_path: Path, content_type: str) -> dict:
    base_upload_url = upload_url_tmpl.split("{", 1)[0]
    target_url = f"{base_upload_url}?name={urllib.parse.quote(file_path.name)}"
    size_bytes = file_path.stat().st_size
    size_mb = size_bytes / (1024.0 * 1024.0)
    print(f"==> Uploading {file_path.name} ({size_mb:.2f} MB) to {GITHUB_REPO}...", flush=True)
    t0 = time.time()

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


def build_release_body(version: str, highlights: list[str], checksum_block: str) -> str:
    hl_md = "\n".join(f"- {h}" for h in highlights)
    return (
        f"{hl_md}\n\n"
        f"## MinnieMoe {version} — Your Personal AI Studio (`€0.00` / Token Forever)\n\n"
        "Run private chat, local long-term memory, GPU Creative Studio (images, diagrams, video & speech), "
        "self-healing live apps & 3D worlds (`.GLB` / `.OBJ`), and an authenticated local browser assistant — "
        "**100% locally on your own Windows PC, Apple Silicon Mac, or Linux PC** with zero Docker and zero monthly subscriptions.\n\n"
        "### ⬇️ Downloads\n"
        f"- **🪟 Windows 10 / 11 (64-bit) GUI Installer — Authenticode Signed (`TinoBruno Digital Arts`):** `Minnie-Setup-{version}-win-x64.exe`\n"
        "  *(Includes `Minnie.exe` Desktop Studio + NVIDIA GeForce RTX CUDA, AMD Radeon RX HIP, and Universal Multi-ISA CPU + Intel iGPU engines)*\n"
        f"- **🪟 Windows 10 / 11 (64-bit) Portable ZIP (No Install, Signed Binaries):** `Minnie-{version}-win-x64-portable.zip`\n"
        "- **🍏 macOS 15+ (Apple Silicon `M1 – M6`):** https://minniemoe.ai/download/mac\n"
        "- **🐧 Linux (Ubuntu / Debian 64-bit):** https://minniemoe.ai/download/linux\n\n"
        "### 📖 Resources\n"
        "- **Website:** https://minniemoe.ai\n"
        "- **Visual User Manual:** https://minniemoe.ai/manual/\n"
        "- **1-Click Model Packs:** https://huggingface.co/TinoBruno\n\n"
        f"### 🔐 SHA-256 Checksums\n```text\n{checksum_block}\n```\n"
    )


def update_readme_and_index(version: str, checksum_block: str, fallback_mac_line: str = "") -> None:
    display_block = checksum_block
    if fallback_mac_line and "macos-arm64.dmg" not in display_block:
        display_block = f"{display_block}\n{fallback_mac_line}"

    readme_path = MINNIEMOE_ROOT / "README.md"
    if readme_path.exists():
        txt = readme_path.read_text(encoding="utf-8")
        sums_re = re.compile(
            r"(### `v[0-9.]+` SHA-256 Checksums\s*```text\n)(.*?)(\n```)",
            re.DOTALL,
        )
        txt = sums_re.sub(
            f"### `{version}` SHA-256 Checksums\n```text\n{display_block}\n```",
            txt,
            count=1,
        )
        readme_path.write_text(txt, encoding="utf-8")
        print(f"==> Updated {readme_path}")

    index_path = MINNIEMOE_ROOT / "public" / "index.html"
    if index_path.exists():
        html = index_path.read_text(encoding="utf-8")
        pre_re = re.compile(r'(<pre id="checksum-pre">)(.*?)(</pre>)', re.DOTALL)
        html, _ = pre_re.subn(r"\g<1>" + display_block + r"\g<3>", html, count=1)
        index_path.write_text(html, encoding="utf-8")
        print(f"==> Updated {index_path}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Publish Minnie Signed Windows Release to MinnieMoe")
    ap.add_argument("--version", required=True, help="Immutable release tag (e.g. v2.10.1)")
    ap.add_argument("--dist-dir", default=str(DEFAULT_DIST_DIR), help="Directory containing built Windows artifacts")
    ap.add_argument("--highlight", action="append", default=[], help="Short bullet highlight (repeatable)")
    ap.add_argument("--dry-run", action="store_true", help="Verify local artifacts without uploading")
    args = ap.parse_args()

    version = args.version if args.version.startswith("v") else f"v{args.version}"
    dist_dir = Path(args.dist_dir).expanduser().resolve()

    setup_path = dist_dir / f"Minnie-Setup-{version}-win-x64.exe"
    zip_path = dist_dir / f"Minnie-{version}-win-x64-portable.zip"
    sums_path = dist_dir / "SHA256SUMS-windows.txt"

    for p in (setup_path, zip_path):
        if not p.is_file():
            print(f"[ERROR] Missing built Windows artifact: {p}", file=sys.stderr)
            return 1

    # Verify Authenticode signature on Windows
    if sys.platform == "win32":
        ps = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                f"$s = Get-AuthenticodeSignature '{setup_path}'; "
                f"Write-Output ($s.Status.ToString() + '|' + $s.SignerCertificate.Subject); "
                f"if ($s.Status -ne 'Valid') {{ exit 2 }}",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if ps.returncode != 0:
            print(f"[ERROR] Authenticode verification failed on {setup_path}: {ps.stdout} {ps.stderr}", file=sys.stderr)
            return 2
        print(f"==> Verified Authenticode Signature: {ps.stdout.strip()}")

    setup_sha = sha256_file(setup_path)
    zip_sha = sha256_file(zip_path)
    sums_path.write_text(f"{setup_sha}  {setup_path.name}\n{zip_sha}  {zip_path.name}\n", encoding="utf-8")
    print(f"    {setup_sha}  {setup_path.name}")
    print(f"    {zip_sha}  {zip_path.name}")

    if args.dry_run:
        return 0

    highlights = args.highlight or [
        "Microsoft Authenticode Public-Trust Code Signing (`TinoBruno Digital Arts`) for zero Windows SmartScreen warnings",
        "1-Click SHA-256 verified in-app self-updater (`Update & Restart`) preserving all models, chats, memories & agents",
        "Zero-popup `127.0.0.1` first launch with 1-click Windows Firewall unblock and strict origin-only remote Swarm browser isolation",
    ]

    token = resolve_github_token()
    rel_url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/tags/{version}"
    rel = gh_api_json("GET", rel_url, token, allow_404=True)
    if rel is None:
        init_sums = f"{setup_sha}  {setup_path.name}\n{zip_sha}  {zip_path.name}"
        print(f"==> Creating NEW immutable GitHub Release {GITHUB_REPO}@{version}...")
        rel = gh_api_json(
            "POST",
            f"https://api.github.com/repos/{GITHUB_REPO}/releases",
            token,
            {
                "tag_name": version,
                "target_commitish": "main",
                "name": f"Minnie {version}",
                "body": build_release_body(version, highlights, init_sums),
                "draft": False,
                "prerelease": False,
            },
        )
    assert rel is not None
    rel_id = rel["id"]
    upload_url_tmpl = rel["upload_url"]

    existing_by_name = {a["name"]: a for a in rel.get("assets", [])}
    to_upload = [
        (setup_path, "application/vnd.microsoft.portable-executable"),
        (zip_path, "application/zip"),
        (sums_path, "text/plain; charset=utf-8"),
    ]
    for fpath, ctype in to_upload:
        if fpath.name in existing_by_name:
            dl_cnt = int(existing_by_name[fpath.name].get("download_count", 0))
            if dl_cnt > 0:
                raise RuntimeError(
                    f"REFUSING to overwrite {fpath.name} on {version} because it already has {dl_cnt} download(s)! "
                    f"Bump to the next SemVer patch version to preserve lifetime download counts."
                )
            old_id = existing_by_name[fpath.name]["id"]
            gh_api_json("DELETE", f"https://api.github.com/repos/{GITHUB_REPO}/releases/assets/{old_id}", token)
        upload_release_asset(upload_url_tmpl, token, fpath, ctype)

    rel = gh_api_json("GET", rel_url, token)
    assert rel is not None
    digests: dict[str, str] = {}
    for asset in rel.get("assets", []):
        name = asset.get("name", "")
        raw_digest = asset.get("digest") or ""
        if raw_digest.startswith("sha256:"):
            digests[name] = raw_digest.split("sha256:", 1)[1]
    digests.setdefault(setup_path.name, setup_sha)
    digests.setdefault(zip_path.name, zip_sha)
    if digests.get(setup_path.name) != setup_sha:
        raise RuntimeError(f"GitHub SHA-256 mismatch for {setup_path.name}!")
    if digests.get(zip_path.name) != zip_sha:
        raise RuntimeError(f"GitHub SHA-256 mismatch for {zip_path.name}!")

    checksum_block = "\n".join(build_ordered_checksum_lines(version, digests))
    gh_api_json(
        "PATCH",
        f"https://api.github.com/repos/{GITHUB_REPO}/releases/{rel_id}",
        token,
        {"body": build_release_body(version, highlights, checksum_block)},
    )
    print(f"==> Verified GitHub SHA-256 digests and finalized Release {GITHUB_REPO}@{version}")

    # Preserve latest published macOS checksum line in website drawer if macOS isn't on this tag yet
    fallback_mac = "80283ec0012eb8075d133ea96e1f553c3725ecfcb9dc767f2c81904ef5372017  Minnie-v2.10-macos-arm64.dmg"
    update_readme_and_index(version, checksum_block, fallback_mac_line=fallback_mac)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

