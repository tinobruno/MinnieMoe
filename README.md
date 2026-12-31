<h1 align="center">MinnieMoe</h1>

<p align="center">
  <b>Your Personal AI Studio, Engineered on Bare Metal (AI4ALL) — €0.00 / Token Forever.</b><br>
  <a href="https://minniemoe.ai"><b>minniemoe.ai</b></a> ·
  <a href="https://minniemoe.ai/manual/"><b>Visual User Manual</b></a> ·
  <a href="https://github.com/tinobruno/MinnieMoe/releases/latest"><b>Download Windows, Mac &amp; Linux</b></a> ·
  <a href="https://huggingface.co/TinoBruno"><b>1-Click Model Packs</b></a>
</p>

<p align="center">
  <a href="https://github.com/tinobruno/MinnieMoe/releases/latest">
    <img src="https://img.shields.io/github/v/release/tinobruno/MinnieMoe?label=Latest%20Release&color=121317" alt="Latest Release">
  </a>
  <a href="https://github.com/tinobruno/MinnieMoe/releases">
    <img src="https://img.shields.io/github/downloads/tinobruno/MinnieMoe/total?label=Total%20Downloads&color=2563eb" alt="Total Downloads">
  </a>
  <a href="https://minniemoe.ai">
    <img src="https://img.shields.io/badge/Tokens-%E2%82%AC0.00%20Forever-16a34a" alt="€0.00/Token Forever">
  </a>
</p>

---

## ⬇️ Official Desktop Downloads (`v2.11.1`)

Stop renting intelligence by the month. **MinnieMoe** (`Minnie` Desktop Studio, powered by the bare-metal C++17 **`Moecher` / `MinnieTheMoEcher`** runtime) runs private chat, long-term local memory, self-healing live apps & 3D scenes, an authenticated browser assistant, and native GPU image, video & speech synthesis — **100% locally on the Windows PC, Apple Silicon Mac, or Linux PC you already own**, with `0` Python, `0` Node.js, and `0` Docker dependencies.

| Platform | Official Download | Supported Hardware |
| :--- | :--- | :--- |
| **🪟 Windows 10 / 11 (64-bit)** | [**`Minnie-Setup-v2.11.1-win-x64.exe`**](https://github.com/tinobruno/MinnieMoe/releases/download/v2.11.1/Minnie-Setup-v2.11.1-win-x64.exe) *(Authenticode-Signed GUI Installer)*<br>[`Minnie-v2.11.1-win-x64-portable.zip`](https://github.com/tinobruno/MinnieMoe/releases/download/v2.11.1/Minnie-v2.11.1-win-x64-portable.zip) *(Portable ZIP)* | **NVIDIA GeForce RTX** (`CUDA`), **AMD Radeon RX** (`RDNA 3/4 HIP`), & **Universal Multi-ISA CPU** (`AVX-512` / `AVX-VNNI` / `AVX2` + Intel iGPU) |
| **🍏 macOS 15+ (Apple Silicon)** | [**`Minnie-v2.10.1-macos-arm64.dmg`**](https://github.com/tinobruno/MinnieMoe/releases/download/v2.10.1/Minnie-v2.10.1-macos-arm64.dmg) | **Apple Silicon `M1 – M6`** (`Native Metal`) |
| **🐧 Linux (Ubuntu / Debian &amp; Portable x64)** | [**`Minnie-v2.10.1-linux-amd64.deb`**](https://github.com/tinobruno/MinnieMoe/releases/download/v2.10.1/Minnie-v2.10.1-linux-amd64.deb) *(Ubuntu/Debian `.deb`)*<br>[`Minnie-v2.10.1-linux-x64-portable.tar.gz`](https://github.com/tinobruno/MinnieMoe/releases/download/v2.10.1/Minnie-v2.10.1-linux-x64-portable.tar.gz) *(Portable `.tar.gz`)* | **NVIDIA GeForce RTX** (`CUDA` + bundled `cuBLAS`), **AMD Radeon RX** (`ROCm/HIP`), & **Universal Multi-ISA CPU** (`AVX-512` / `AVX-VNNI` / `AVX2` + Intel iGPU) |

### Official Release SHA-256 Checksums
```text
7cd4a08cf9e5691133e290360bd078cbb753b087c0d5963053c68f30c5bea808  Minnie-Setup-v2.11.1-win-x64.exe
d92854aa153ec208f728f995c43aa53fb5dc6d265d561649f052f240326263dc  Minnie-v2.11.1-win-x64-portable.zip
dae9b589a215e20598ed409b66eb1c5446762dd76aaae7b0a0f70dc2c38309d0  Minnie-v2.10.1-macos-arm64.dmg
424f5c971798d1f6bba3ffce834905515b28550232655faeb92f1c6324109db6  Minnie-v2.10.1-linux-amd64.deb
93d9c24eb6eddfcef43c8d0065c36d5538f9dd4ca94b4e33392c0856da9505db  Minnie-v2.10.1-linux-x64-portable.tar.gz
```

---

## ✨ What You Can Do Out of the Box

- **💬 Unlimited Private Chat & Local Memory** — Analyze private documents, PDFs, invoices, and images offline with zero monthly subscriptions or quota lockouts.
- **🎨 Native GPU Creative Studio** — Generate `1024×1024` artwork, labeled scientific diagrams, AI Director video clips, natural voiceovers, and audio effects directly on an 8–16 GB PC or Mac.
- **✨ Self-Healing Apps & Interactive 3D Workbench** — Build live HTML5/JS/WebGL2 apps that auto-detect and repair runtime errors in 1 click, plus sculpt PBR 3D assets with direct `.GLB` / `.OBJ` export.
- **🌐 Inline Browser Sign-In & 1-Click Chat Approvals** — Sign into everyday web apps right inside an embedded chat browser card (DPAPI-encrypted locally) and edit or approve outbound posts in 1 click directly in Chat Mode.
- **🎬 Built-In `● Rec` MP4 Session Video Recorder & Instant Share** — Record your workflows in hardware H.264 `.mp4`, export compact `2× / 3× / 4×` Fast Demo clips in 1 click, and share directly to Telegram, WhatsApp, LinkedIn, X, Reddit, or YouTube.
- **⚡ `0 MB` Extra-VRAM Multitasking** — Ask parallel Side Questions while background assistants work on a single GPU.

---

## 📖 Repeatable Visual User Manual (`public/manual/`)

The illustrated 12-chapter **Minnie User Manual** (`minniemoe.ai/manual/`) renders every screen, tab, drawer, and modal directly from the live `MinnieTheMoEcher-DEV` Launcher Hub (`installer/shared/launcher_hub.hpp`) and Studio WebUI (`web/`) in **both Light Mode and Dark Mode** (`2×` Retina `.webp`), with zero external Python package dependencies.

Whenever features or UI screens change in `MinnieTheMoEcher-DEV`, regenerate all 66 Light/Dark screenshots, HTML chapters, and the `Ctrl+K` search index in one command:

```powershell
python scripts/generate_manual.py
# Or rebuild HTML & search index only (skipping headless Chrome capture):
python scripts/generate_manual.py --skip-capture
# Or re-render specific scene(s) only:
python scripts/generate_manual.py --only 04_live_preview_autofix 10_swarm_overview
```

### Automatic Sync on `develop` Push (`MinnieTheMoEcher-DEV` → `MinnieMoe`)
- **Smart Incremental Sync & Feature Coverage Audit**: `python scripts/sync_from_develop.py --strict --commit` hashes `launcher_hub.hpp` and `web/*`, detects any brand-new undocumented tabs/workflows/modals/tools, selectively re-renders Light & Dark screenshots, and commits locally in `MinnieMoe` (without pushing live until you run `git push`).
- **Local Git `pre-push` Hook Installer**: `python scripts/install_develop_hook.py` installs `.git/hooks/pre-push` into `../MinnieTheMoEcher`.

---

## ⭐ Support Independent `AI4ALL` & Feedback

If **MinnieMoe** saves you from another monthly token subscription:
- **Like & Follow our [Official MinnieMoe Facebook Page](https://www.facebook.com/profile.php?id=61597832055921)** and **drop a ⭐ Star on this repository** to help more people discover free local AI!
- **Bug Reports, Hardware Speeds & Ideas**: Open an issue in [**GitHub Issues**](https://github.com/tinobruno/MinnieMoe/issues).

---

## 🛡️ License & Notices

Copyright © 2026 **Tino Bruno** ([minniemoe.ai](https://minniemoe.ai) · [tinobruno.eu](https://tinobruno.eu)).
- Official prebuilt **MinnieMoe** desktop releases are governed by the [**Official Binary End-User License Agreement (`EULA.txt`)**](EULA.txt) (including statutory Text and Data Mining reservation under EU Directive 2019/790 Art. 4(3) & EU AI Act Art. 53(1)(c)).
- Permissive third-party component attributions are listed in [**`THIRD_PARTY_NOTICES.md`**](THIRD_PARTY_NOTICES.md).
- Powered by the [**MinnieTheMoEcher**](https://github.com/tinobruno/MinnieTheMoEcher) bare-metal runtime architecture ([AI-GPL v1.0](https://ai-gpl.org/licenses/1.0)).

