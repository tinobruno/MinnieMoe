#!/usr/bin/env python3
"""
Chapters 01 – 06 of the Official Minnie User Manual (minniemoe.ai/manual/).
Structured data compiled by build_manual_site.py into static HTML pages and search-index.json.
"""

from __future__ import annotations

CHAPTERS_PART_1 = [
    # ==========================================================================
    # CHAPTER 01
    # ==========================================================================
    {
        "num": "01",
        "slug": "01-getting-started",
        "part": "Part I — Getting Started & Everyday Chat",
        "title": "Installation, First Launch & 1-Click Model Hub",
        "short_title": "First Launch & Model Hub",
        "eyebrow": "CHAPTER 01 • ZERO-DEPENDENCY SETUP",
        "lead": (
            "Minnie ships as a single self-contained native application for Windows and Apple Silicon Mac — "
            "no Python, no Node.js, no Docker, and zero monthly subscriptions. On first launch, Minnie automatically "
            "detects your graphics card and memory, then recommends the best 1-click AI model pack for your exact computer."
        ),
        "pills": [
            "Windows 10/11 & macOS 15+",
            "Auto Hardware Detection",
            "6 Use-Case Presets",
            "Multi-GPU PCIe Topology",
            "Workspace Sandbox",
        ],
        "thumb": "01_hub_categories",
        "sections": [
            {
                "id": "install-and-launch",
                "title": "1. Installing & Launching Minnie in 60 Seconds",
                "keywords": "install windows mac dmg setup smartscreen portable first launch",
                "html": """
<p>Getting Minnie running on your personal computer requires zero command-line knowledge, zero Administrator rights, and zero developer tools:</p>
<ol class="steps-list">
  <li>
    <span class="step-num">1</span>
    <div class="step-body"><strong>Download for Your Computer:</strong> On <strong>Windows 10/11 (64-bit)</strong>, run <code>Minnie-Setup-v2.10-win-x64.exe</code> (or unzip the portable archive and double-click <code>Minnie.exe</code>). On <strong>Apple Silicon Mac (M1–M6)</strong>, open <code>Minnie-v2.10-macos-arm64.dmg</code> and drag <code>Minnie.app</code> to <strong>Applications</strong>.</div>
  </li>
  <li>
    <span class="step-num">2</span>
    <div class="step-body"><strong>First-Launch OS Prompt:</strong> If Windows SmartScreen shows <em>"Windows protected your PC"</em>, click <strong>More info → Run anyway</strong>. On macOS, if prompted on first launch, open <strong>System Settings → Privacy &amp; Security → Open Anyway</strong>.</div>
  </li>
  <li>
    <span class="step-num">3</span>
    <div class="step-body"><strong>Automatic Hardware Probe:</strong> Before showing a single menu, Minnie probes your GPU (NVIDIA CUDA, AMD Radeon HIP, Apple Metal, or CPU AVX-512/AVX2 + Intel iGPU), available VRAM, Unified/System RAM, and PCIe link speed.</div>
  </li>
</ol>
""",
            },
            {
                "id": "windows-security-prompts",
                "title": "2. Zero-Popup First Launch & the On-Demand Windows Firewall Prompt",
                "keywords": "windows security firewall allow public private networks moecher.exe cancel allow lan swarm unblock 1-click",
                "html": """
<p>On a fresh installation, Minnie starts strictly on <code>127.0.0.1</code> (your local computer only) — so <strong>single-PC users see zero Windows Firewall popups on first launch</strong>. Windows Defender Firewall only displays its one-time prompt when you explicitly open the <strong><code>Swarm</code></strong> tab or <strong><code>Android App</code></strong> companion to connect devices on your home Wi-Fi:</p>

<div class="firewall-guide-grid" style="display:grid;grid-template-columns:minmax(220px,310px) minmax(0,1fr);gap:1.5rem;align-items:center;background:var(--bg-subtle);border:1px solid var(--border-hairline);border-radius:var(--radius-lg);padding:1.35rem;margin:1.25rem 0 1.5rem;">
  <div style="border-radius:12px;overflow:hidden;border:1px solid var(--border-strong);box-shadow:0 10px 28px rgba(18,19,23,0.12);max-width:310px;margin:0 auto;">
    <img src="/manual/assets/01_win_firewall_prompt.png" alt="Windows Security Firewall prompt for moecher.exe" loading="lazy" style="width:100%;height:auto;display:block;" />
  </div>
  <div>
    <div style="font-family:var(--font-mono);font-size:0.73rem;text-transform:uppercase;letter-spacing:0.05em;color:var(--accent-blue);margin-bottom:0.4rem;">SHOWN ONLY WHEN YOU OPEN SWARM OR ANDROID APP</div>
    <h3 style="margin:0 0 0.6rem;font-size:1.15rem;">Why does Windows ask this when enabling Swarm or Phone Pairing?</h3>
    <p style="margin-bottom:0.85rem;font-size:0.93rem;">
      <strong><code>moecher.exe</code></strong> is Minnie's built-in C++ GPU/CPU engine. It <strong>never</strong> opens your PC to the internet or connects to cloud servers. When you open <strong>Swarm</strong> or <strong>Android App</strong>, Minnie activates local home Wi-Fi discovery (<code>UDP 48001</code>) live in-process without reloading your model.
    </p>
    <div style="display:flex;flex-direction:column;gap:0.6rem;font-size:0.9rem;color:var(--text-secondary);">
      <div style="background:#ffffff;border:1px solid var(--border-hairline);border-radius:10px;padding:0.7rem 0.9rem;">
        <strong style="color:var(--accent-green);">✓ Recommended (So Home Wi-Fi Always Works):</strong> Keep the pre-selected box checked, <strong>also check <code>Private networks</code></strong> (so both boxes are ticked), and click <strong>Allow</strong>. Windows 11 labels most home Wi-Fi routers "Public" by default, so checking both guarantees seamless home discovery while Minnie's C++ engine blocks non-LAN internet IPs.
      </div>
      <div style="background:#ffffff;border:1px solid var(--border-hairline);border-radius:10px;padding:0.7rem 0.9rem;">
        <strong style="color:var(--text-primary);">✓ Clicked Cancel by Mistake? 1-Click Unblock Built In:</strong> Single-PC features still work 100% normally if you click <strong>Cancel</strong> — and if you ever want Swarm or Phone pairing later, Minnie automatically detects the Windows Firewall block rule and shows a <strong>1-click <code>🔓 Allow in Windows Firewall</code> button</strong> right inside the <code>Swarm</code> and <code>Android App</code> panels!
      </div>
    </div>
  </div>
</div>
""",
            },
            {
                "id": "use-case-categories",
                "title": "3. Choosing What You Want to Do (1-Click Presets)",
                "keywords": "good for everything creative tasks coding business education science categories recommended model download",
                "html": """
<p>You never have to guess quantization formats or parameter counts. Pick one of the <strong>six plain-language goal cards</strong> at the top of the Minnie Hub, and Minnie automatically matches your goal to the fastest model that fits cleanly on your hardware:</p>
""",
                "figure": {
                    "scene": "01_hub_categories",
                    "path": "Minnie Desktop Launcher → First-Launch Hub & Use-Case Selector",
                    "caption": "Minnie's first-launch Hub automatically detects your GPU and RAM, maps six everyday use cases to optimal model packs, and downloads weights directly from Hugging Face in one click.",
                    "callouts": [
                        ("1", "Hardware & PCIe Pill", "Shows your detected GPU, VRAM, System RAM, and live PCIe slot bandwidth in the top bar."),
                        ("2", "System / Light / Dark Theme", "Follows your OS daylight/night theme automatically or switches both Launcher and Chat UI in one click."),
                        ("3", "6 Goal-Oriented Presets", "Choose Good for Everything, Creative Tasks, Coding & Software, Business & Office, Education, or Science."),
                        ("4", "Best-Match Recommendation Strip", "Explains in plain English why this model fits your memory tier and whether Multimodal Vision is included."),
                        ("5", "1-Click Download & Start", "Resumable download straight to your local disk — Chat opens automatically as soon as weights finish loading."),
                        ("6", "Auto-Start on Launch", "Check 'Start automatically on launch' once set up to jump straight into Chat next time you open Minnie."),
                    ],
                },
                "after_html": """
<div class="manual-callout tip">
  <div class="manual-callout-title">💡 Everyday Tip — Creative Tasks Preset</div>
  Selecting <strong>🎨 Creative Tasks</strong> reveals an optional checkbox (<em>Include Image, Video &amp; Voice Packs</em>) so Minnie can pre-download the native GPU image, cinema video, and speech synthesis packs alongside your main chat model in one unattended setup.
</div>
""",
            },
            {
                "id": "creative-preset-bundle",
                "title": "4. Pre-Bundling Image, Video & Voice Packs",
                "keywords": "creative tasks bundle flux wan video f5 tts audio packs predownload",
                "html": """
<p>When you click the <strong>🎨 Creative Tasks</strong> card, Minnie selects a Vision-capable director model that coordinates seamlessly with native GPU diffusion and audio pipelines — and lets you bundle the multimedia packs right away (or let Creative Studio auto-download them on demand later):</p>
""",
                "figure": {
                    "scene": "01_hub_creative_preset",
                    "path": "Minnie Desktop Launcher → Creative Tasks Preset",
                    "caption": "Selecting 'Creative Tasks' pairs a Multimodal Vision LLM with native GPU image, video, and neural audio weight packs.",
                    "callouts": [
                        ("1", "Creative Tasks Active", "Configures Minnie as a multimodal creative director with instant GPU memory handoff."),
                        ("2", "Creative Packs Status Tag", "Shows how many Image, Video, and Audio packs are already present in models/creative."),
                        ("3", "Zero-OOM Memory Handoff", "Even on an 8–16 GB GPU, Minnie automatically swaps LLM and Diffusion weights in milliseconds so neither runs out of VRAM."),
                    ],
                },
            },
            {
                "id": "multi-gpu-topology",
                "title": "5. Multi-GPU Selection & PCIe Topology Inspector",
                "keywords": "multi gpu 2 gpus pcie gen4 gen5 nvlink tensor parallelism pipeline parallelism picker",
                "html": """
<p>If your desktop or workstation has <strong>two graphics cards</strong> (or if you want to verify that your single GPU is seated in a full-speed <code>×16</code> slot rather than a throttled riser), click the <strong>PCIe / GPUs ▾</strong> button in the top bar:</p>
""",
                "figure": {
                    "scene": "01_hub_gpu_topology",
                    "path": "Minnie Desktop Launcher → GPU & PCIe Topology Picker",
                    "caption": "Minnie inspects electrical PCIe lanes, bus IDs, board TDP, and peer-to-peer bandwidth to pick Tensor Parallelism (TP) or Pipeline Parallelism (PP) automatically.",
                    "callouts": [
                        ("1", "1 GPU vs. 2 GPUs Toggle", "Pool VRAM across two cards (e.g. 16 GB + 12 GB = 28 GB) to run 70B–95B+ models locally."),
                        ("2", "Electrical Slot Warnings", "Alerts you immediately if a ×16 graphics card is plugged into a slower ×8 or ×4 motherboard slot."),
                        ("3", "TP: Auto / TP: On / PP Only", "Auto uses Tensor Parallelism over fast NVLink/PCIe P2P and falls back to Pipeline Parallelism on narrow links."),
                        ("4", "Single-Card 'Only' Button", "Click 'Only' next to any GPU to dedicate inference to one card while keeping your display GPU free."),
                    ],
                },
            },
            {
                "id": "advanced-mode-permissions",
                "title": "6. Advanced Mode: Security Sandbox & Specific Model Catalog",
                "keywords": "advanced mode permissions safe mode workspace sandbox allow file write host exec hugging face catalog pipeline standby",
                "html": """
<p>Click <strong>Advanced Mode — Specific Models, Optional Downloads &amp; Agentic Permissions</strong> at the bottom of the Launcher to take granular control over runtime safety and browse every individual Hugging Face model pack:</p>
""",
                "figure": {
                    "scene": "01_hub_advanced",
                    "path": "Minnie Desktop Launcher → Advanced Mode (Security Sandbox & Installed Models)",
                    "caption": "Out of the box, Minnie runs in strict read-safe mode bound to 127.0.0.1. Power users can enable confined Workspace File Write, browse specific quantizations, or enter 0-VRAM Pipeline Standby.",
                    "callouts": [
                        ("1", "5-Level Permission Rows", "Independently toggle Read/Web Tools, Multi-Step Agentic Mode, Workspace File Write, Host OS Shell, and Headless Browser."),
                        ("2", "Workspace Sandbox Folder", "Confines file creation and edits strictly to one chosen folder; outside paths require explicit popup approval."),
                        ("3", "Reset to Safe Mode", "One click restores read-only chat defaults; high-risk Host OS Shell execution also auto-resets when you quit Minnie."),
                        ("4", "⚡ Pipeline Standby (0 VRAM)", "Boots Minnie as a zero-VRAM LAN worker ready to lend its GPU to another PC's Distributed Pipeline."),
                        ("5", "Installed & Hugging Face Catalogs", "Launch, reveal on disk, or download specific Qwen4, Mistral 5 Nano (NemoChonk), Nemotron, DeepSeek, FLUX, Wan, LTX, and F5-TTS packs."),
                    ],
                },
                "after_html": """
<div class="manual-callout safety">
  <div class="manual-callout-title">🛡️ Privacy &amp; Safety by Default</div>
  By default, Minnie binds exclusively to <code>127.0.0.1</code> (your local computer only) with host shell execution turned <strong>OFF</strong>. Even when Workspace File Write is enabled, Minnie cannot touch files outside your chosen Workspace folder unless you explicitly approve a popup dialog.
</div>
""",
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 02
    # ==========================================================================
    {
        "num": "02",
        "slug": "02-chat-and-vision",
        "part": "Part I — Getting Started & Everyday Chat",
        "title": "Private Chat, Multimodal Vision & Model Switcher",
        "short_title": "Private Chat & Vision",
        "eyebrow": "CHAPTER 02 • DAILY PRIVATE WORKSPACE",
        "lead": (
            "Ask questions, analyze private photos, receipts, diagrams, and contracts, dictate by voice, "
            "and organize all your conversations locally on your own disk — with instant tok/s telemetry "
            "and zero cloud data retention."
        ),
        "pills": [
            "100% Offline Chat",
            "Multimodal Vision & OCR",
            "Chat vs. Agentic Switch",
            "Voice Dictation & Read-Aloud",
            "Saved Sessions",
            "Hybrid Model Switcher",
        ],
        "thumb": "02_chat_overview",
        "sections": [
            {
                "id": "workspace-layout",
                "title": "1. Tour of the Main Chat & Multimodal Vision Studio",
                "keywords": "chat overview sidebar saved sessions vision attach image pdf voice dictation tok/s mode switch",
                "html": """
<p>Once your model loads, Minnie opens the main Studio workspace. Everything is arranged around a clean three-part layout: your <strong>Left Navigation &amp; Saved Sessions Sidebar</strong>, the <strong>Center Conversation Area</strong>, and an optional <strong>Right Studio Workbench</strong> that slides open whenever you preview apps, sculpt 3D models, generate media, or run agents.</p>
""",
                "figure": {
                    "scene": "02_chat_overview",
                    "path": "Minnie Studio → Main Chat & Multimodal Vision Analysis",
                    "caption": "Analyzing an attached roof diagram and installer quote 100% locally with instant table formatting and live token-per-second telemetry.",
                    "callouts": [
                        ("1", "Left Studio Navigation", "One-click shortcuts to New Chat, Clear Chat, Creative Studio, Playlists, Agent Studio, Server, Swarm, Mobile App, and Settings."),
                        ("2", "Saved Sessions Vault", "Every conversation is saved locally on your drive so you can resume, pin, search, or distill past chats anytime."),
                        ("3", "Active Model & Hardware Pill", "Displays your loaded local GPU model (e.g. LOCAL Qwen4-35B-A3B Vision • NextN MTP) and opens the provider switcher."),
                        ("4", "Chat vs. Agentic Mode Switch", "Chat Mode answers directly in conversation; Agentic Mode unlocks multi-step workspace tools, live app building, and Agent Studio."),
                        ("5", "Multimodal Image & Document Input", "Drag-and-drop or click the image icon to analyze screenshots, invoices, charts, handwritten notes, and diagrams offline."),
                        ("6", "Voice, Side Question & Telemetry", "Dictate prompts by microphone, open a parallel Side Question, and inspect exact tok/s decode speed and TTFT latency on every reply."),
                    ],
                },
                "after_html": """
<ol class="steps-list">
  <li>
    <span class="step-num">1</span>
    <div class="step-body"><strong>Analyze Any Photo or Screenshot:</strong> Paste an image directly from your clipboard (<code>Ctrl+V</code> / <code>⌘V</code>), drag a file onto the chat window, or click the <strong>Attach Image</strong> button in the prompt bar.</div>
  </li>
  <li>
    <span class="step-num">2</span>
    <div class="step-body"><strong>Choose Chat vs. Agentic Mode:</strong> Keep <strong>Chat</strong> selected in the top-right pill for fast Q&amp;A, writing, translation, and photo analysis. Flip to <strong>Agentic</strong> whenever you want Minnie to search the web, create/edit workspace files, verify live HTML/3D apps, or run multi-agent workflows.</div>
  </li>
  <li>
    <span class="step-num">3</span>
    <div class="step-body"><strong>Hands-Free Voice &amp; Read-Aloud:</strong> Click the <strong>Microphone</strong> button in the input bar to speak naturally, or click the <strong>Speaker (Read Aloud)</strong> icon under any assistant reply to have Minnie read responses back to you.</div>
  </li>
</ol>
""",
            },
            {
                "id": "model-and-provider-switcher",
                "title": "2. Switching Between Local GPU, LAN Peers & Hybrid Cloud APIs",
                "keywords": "model selector dropdown local gpu vram ram ssd lan swarm peers hybrid cloud gemini claude openai",
                "html": """
<p>Click the <strong>Model Pill</strong> in the top-left header at any time to inspect live memory headroom or route your next message to another engine — while keeping all your local files, 3D Studio, and local tools intact:</p>
""",
                "figure": {
                    "scene": "02_model_switcher",
                    "path": "Minnie Studio → Topbar Model & Compute Provider Switcher",
                    "caption": "The Model Dropdown shows live GPU VRAM, System RAM, and SSD headroom alongside discovered home-network LAN Swarm peers and optional Hybrid Cloud wrappers.",
                    "callouts": [
                        ("1", "Local GPU Engine Card", "Displays architecture, context length (65,536 ctx), Vision status, NextN MTP badge, and live free VRAM / RAM / SSD."),
                        ("2", "LAN Swarm Peers (Local Network)", "If another PC or Mac on your Wi-Fi is running Minnie, click it here to run prompts on its GPU with zero setup."),
                        ("3", "Optional Hybrid Cloud Wrappers", "Connect your own Google Gemini (API Key or Ultra OAuth), Claude, or OpenAI account while still executing all file, 3D, and preview tools locally."),
                    ],
                },
                "after_html": """
<div class="manual-callout power">
  <div class="manual-callout-title">⚙️ Under the Hood — Hybrid Local + Cloud Execution</div>
  Even if you temporarily switch the reasoning provider to Gemini, Claude, or another PC on your LAN, Minnie executes every tool call (<code>read_file</code>, <code>edit_file</code>, Live Preview sandbox, 3D Studio, and Creative Studio GPU diffusion) <strong>locally on your machine</strong> so your workspace files never need to be uploaded to a third-party coding sandbox.
</div>
""",
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 03
    # ==========================================================================
    {
        "num": "03",
        "slug": "03-parallel-multitasking",
        "part": "Part I — Getting Started & Everyday Chat",
        "title": "0 MB Extra-VRAM Multitasking (Parallel Side Questions)",
        "short_title": "0 MB Multitasking & Side Questions",
        "eyebrow": "CHAPTER 03 • SINGLE-GPU CONCURRENCY",
        "lead": (
            "Never stare at a spinner waiting for a long coding task or background assistant to finish. "
            "Minnie's bare-metal time-slice scheduler lets you ask instant parallel Side Questions and run "
            "background agents simultaneously on a single GPU — with 0 MB of extra GPU VRAM."
        ),
        "pills": [
            "Parallel Side Question Drawer",
            "0 MiB Extra GPU VRAM",
            "Host-RAM KV Time-Slicing",
            "Independent Stop Controls",
            "Zero HTTP 429 Errors",
        ],
        "thumb": "03_side_question",
        "sections": [
            {
                "id": "using-side-questions",
                "title": "1. Asking a Parallel Side Question Mid-Generation",
                "keywords": "side question drawer parallel multitasking concurrent single gpu 0 mb extra vram stop",
                "html": """
<p>Traditional local AI runners lock your GPU while generating a long answer — or force you to allocate double or triple the VRAM to hold multiple KV cache slots. In Minnie, you can open a <strong>Side Question</strong> at any moment, even while Main Chat or two background Agents are actively working:</p>
""",
                "figure": {
                    "scene": "03_side_question",
                    "path": "Minnie Studio → Parallel Side Question Drawer Above Prompt Bar",
                    "caption": "Ask a quick tax, syntax, or fact-check question inside the floating Side Question drawer without interrupting or polluting your active Main Chat context.",
                    "callouts": [
                        ("1", "Main Chat Continues Uninterrupted", "Your main conversation keeps its full history, system prompt, and active agentic loop intact."),
                        ("2", "Isolated Side Question Thread", "Answers quick tangential questions without cluttering your primary chat's memory or context window."),
                        ("3", "0 MiB Extra-VRAM Time-Slicing", "Shares the exact same GPU KV cache footprint by interleaving 48-token bursts via pinned System RAM."),
                        ("4", "Independent Stop & Close Controls", "Stop or clear a Side Question anytime without cancelling your foreground task."),
                    ],
                },
                "after_html": """
<ol class="steps-list">
  <li>
    <span class="step-num">1</span>
    <div class="step-body"><strong>Open the Drawer:</strong> Click the <strong>Side Question</strong> icon inside the bottom chat input bar whenever a quick question pops into your head.</div>
  </li>
  <li>
    <span class="step-num">2</span>
    <div class="step-body"><strong>Type &amp; Send Immediately:</strong> Press <code>Enter</code>. Minnie interleaves GPU slices between your Main Chat and Side Question automatically, streaming both answers smoothly.</div>
  </li>
  <li>
    <span class="step-num">3</span>
    <div class="step-body"><strong>Keep Your Main Thread Clean:</strong> Close the drawer when done — your main project conversation never gets derailed by off-topic detours.</div>
  </li>
</ol>

<div class="manual-callout power">
  <div class="manual-callout-title">⚙️ Under the Hood — How 0-MiB GPU Time-Slicing Works</div>
  Instead of partitioning scarce GPU VRAM into multiple smaller KV caches, Moecher's <code>TimeSliceScheduler</code> gives 100% of the GPU KV arena to the active stream for a 48-token quantum, then DMA-streams inactive KV/SSM state deltas asynchronously to pinned Host RAM over PCIe Gen4/Gen5 in milliseconds. Result: <strong>Main Chat + Side Question + 2 background Agents</strong> share one 8–16 GB GPU with zero OOM crashes and zero <code>HTTP 429</code> busy errors.
</div>
""",
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 04
    # ==========================================================================
    {
        "num": "04",
        "slug": "04-live-apps-and-autofix",
        "part": "Part II — Live Apps, 3D & Creative Media",
        "title": "Self-Healing Live Apps, <> Code IDE & Console (1-Click 🔧 Fix)",
        "short_title": "Live Apps, Code IDE & 1-Click Fix",
        "eyebrow": "CHAPTER 04 • CLOSED-LOOP APP STUDIO",
        "lead": (
            "Describe a calculator, financial simulator, interactive chart, or 2D/WebGL2 game in plain language. "
            "Minnie runs it immediately inside a live sandbox, intercepts any runtime JavaScript or shader errors, "
            "and surgically patches bugs in one click."
        ),
        "pills": [
            "Live HTML5 / WebGL2 Sandbox",
            "1-Click 🔧 Fix",
            "Responsive Viewport Tester",
            "Built-In <> Code IDE",
            "Runtime Console Analyzer",
        ],
        "thumb": "04_live_preview_autofix",
        "sections": [
            {
                "id": "live-preview-and-autofix",
                "title": "1. Live App Preview & Self-Healing 1-Click 🔧 Fix",
                "keywords": "live preview html5 webgl2 app sandbox responsive viewport mobile tablet desktop 1 error fix button self healing",
                "html": """
<p>Most AI chatbots dump raw code into chat and leave you to copy-paste it into files and debug blank screens yourself. Whenever Minnie generates an HTML, SVG, Canvas, or WebGL2 application, the <strong>Preview</strong> workbench opens automatically on the right and executes the live app immediately:</p>
""",
                "figure": {
                    "scene": "04_live_preview_autofix",
                    "path": "Minnie Studio → Workspace Panel → Live Preview & 1-Click Fix Bar",
                    "caption": "Interactive apps run live beside your conversation. If any runtime bug occurs when you click a button or drag a slider, Minnie surfaces an instant red error pill with a 1-click '🔧 Fix' button.",
                    "callouts": [
                        ("1", "Workspace Studio Tab Strip", "Switch effortlessly between Preview, <> Code, 3D Studio, Creative Studio, Playlists, Agents, Browser, Console, Server, Swarm, and Settings."),
                        ("2", "Self-Healing Error & 🔧 Fix Bar", "Appears automatically the instant an uncaught JS exception, broken DOM lookup, or WebGL shader error happens."),
                        ("3", "Responsive Viewport Controls", "Test your app at Desktop, Tablet, or Mobile phone dimensions, toggle light/dark canvas background, open local files, or pop out to full screen."),
                        ("4", "Isolated Live Sandbox", "Interact with sliders, charts, animations, and games in real time right inside Minnie."),
                    ],
                },
                "after_html": """
<div class="manual-callout tip">
  <div class="manual-callout-title">💡 Closed-Loop Verification in Agentic Mode</div>
  When <strong>Agentic</strong> mode is active, Minnie doesn't even wait for you to click <strong>🔧 Fix</strong> — after writing or editing an HTML/WebGL file, Minnie automatically boots the live preview headless, checks DOM dimensions, GLSL shader logs, and console exceptions, and self-repairs bugs before presenting the finished app!
</div>
""",
            },
            {
                "id": "builtin-code-ide",
                "title": "2. Built-In <> Code IDE Editor (Find & Replace, Format & Run)",
                "keywords": "code editor ide find replace regex format open file save run jump to error line",
                "html": """
<p>Want to tweak a label, color, formula, or local file yourself? Click the <strong><code>&lt;&gt; Code</code></strong> tab to edit the source directly inside Minnie's built-in IDE without switching to an external editor:</p>
""",
                "figure": {
                    "scene": "04_code_editor_ide",
                    "path": "Minnie Studio → Workspace Panel → <> Code IDE & Find/Replace",
                    "caption": "Syntax-highlighted editor with line numbers, instant Find & Replace (Ctrl+F / Ctrl+H), regex matching, 1-click Format, Open Local File, and live Run.",
                    "callouts": [
                        ("1", "Editor Toolbar", "Open any local .html/.js/.css file, Format indentation, trigger Find & Replace, Copy/Download, or click Run to hot-reload Preview."),
                        ("2", "Ctrl+F / Ctrl+H Find & Replace", "Supports case-sensitive and Regular Expression search with instant match counter and Replace / Replace All."),
                        ("3", "1-Click Error-Line Jump", "Clicking '1 Error' in Preview or Console jumps straight to the exact offending line and column in the editor."),
                    ],
                },
            },
            {
                "id": "runtime-console-analyzer",
                "title": "3. Live Runtime Console Analyzer",
                "keywords": "console analyzer stack trace uncaught typeerror webgl shader warning log fix error",
                "html": """
<p>Click the <strong><code>Console</code></strong> tab to inspect every <code>console.log</code>, warning, uncaught JavaScript stack trace, and WebGL2 shader compiler diagnostic emitted by your live app:</p>
""",
                "figure": {
                    "scene": "04_console_analyzer",
                    "path": "Minnie Studio → Workspace Panel → Console Runtime Analyzer",
                    "caption": "Every runtime exception includes its exact line number, call stack, filter pills, and a direct '🔧 Fix' trigger that sends the surgical stack context to Minnie.",
                    "callouts": [
                        ("1", "Severity Filter Badges", "Filter live output by All, Errors, Warnings, or Info logs with live counters."),
                        ("2", "Captured Stack Trace & Line Link", "Shows exact file:line:column coordinates so you or Minnie pinpoint the root cause immediately."),
                        ("3", "Surgical Patch vs. Full Rewrite", "Clicking Fix instructs Minnie to patch only the broken function rather than regenerating hundreds of lines from scratch."),
                    ],
                },
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 05
    # ==========================================================================
    {
        "num": "05",
        "slug": "05-3d-studio",
        "part": "Part II — Live Apps, 3D & Creative Media",
        "title": "Interactive 3D Studio Workbench & .GLB / .OBJ Export",
        "short_title": "Interactive 3D Studio",
        "eyebrow": "CHAPTER 05 • THREE.JS PBR WORKBENCH",
        "lead": (
            "Ask Minnie to model a piece of furniture, product prototype, architectural massing, or game prop — "
            "then orbit, transform parts, tune PBR materials, map photo textures, and export standard .GLB or .OBJ "
            "files for Blender, Unity, Unreal, or 3D printing."
        ),
        "pills": [
            "100% Offline Three.js Bundle",
            "Scene Outliner Tree",
            "Translate / Rotate / Scale Gizmos",
            "PBR Material & UV Inspector",
            "Direct .GLB & .OBJ Export",
        ],
        "thumb": "05_3d_studio_inspector",
        "sections": [
            {
                "id": "sculpting-and-inspecting-3d",
                "title": "1. Navigating the 3D Viewport, Outliner & PBR Material Inspector",
                "keywords": "3d studio threejs viewport orbit gizmo translate rotate scale wireframe vertex pbr roughness metalness emissive uv texture glb obj export",
                "html": """
<p>Whenever Minnie generates Three.js 3D code — or whenever you open the <strong><code>3D Studio</code></strong> tab directly — Minnie mounts the model inside an interactive hardware-accelerated WebGL2 studio bundled 100% offline inside the binary:</p>
""",
                "figure": {
                    "scene": "05_3d_studio_inspector",
                    "path": "Minnie Studio → Workspace Panel → 3D Studio & Docked PBR Inspector",
                    "caption": "Inspecting a multi-part 3D Solar Rover assembly with live XYZ transform gizmos, hierarchical Scene Outliner, PBR material sliders, UV tiling controls, and 1-click .GLB / .OBJ export.",
                    "callouts": [
                        ("1", "3D Transform & Gizmo Sub-Toolbar", "Switch between Select, Move (Translate), Rotate, and Scale gizmos, toggle Wireframe / Grid / Vertex handles, or reset camera."),
                        ("2", "Direct .GLB & .OBJ Asset Export", "Export the entire assembly or selected mesh as a standard binary .GLB (with PBR materials) or .OBJ file in one click."),
                        ("3", "Scene Outliner Hierarchy", "Click any named sub-mesh (e.g. Rover_Chassis_Body, Photovoltaic_Top_Deck, Drive_Wheel_1) to isolate and edit it."),
                        ("4", "PBR Material Sliders", "Adjust Diffuse Color, Emissive glow, Roughness, Metalness, and Opacity live at 60 FPS."),
                        ("5", "Photo Texture Cropper & UV Mapping", "Load any local photo, crop a surface region, and tune UV repeat, offset, and rotation directly on the mesh."),
                    ],
                },
                "after_html": """
<ol class="steps-list">
  <li>
    <span class="step-num">1</span>
    <div class="step-body"><strong>Generate by Prompt:</strong> Ask Minnie in Chat: <em>"Create a 3D brushed-aluminum desk lamp with an articulated arm and warm emissive LED diffuser."</em></div>
  </li>
  <li>
    <span class="step-num">2</span>
    <div class="step-body"><strong>Orbit, Zoom &amp; Select Parts:</strong> Left-drag to orbit, scroll to zoom, right-drag to pan, and click any part on the canvas (or in the <strong>Scene Outliner</strong>) to attach the XYZ transform gizmo.</div>
  </li>
  <li>
    <span class="step-num">3</span>
    <div class="step-body"><strong>Refine Materials &amp; Export:</strong> Dial in Metalness/Roughness or apply a cropped photo texture in the right Inspector drawer, then click <strong><code>⬇ GLB</code></strong> or <strong><code>⬇ OBJ</code></strong> to save a production-ready 3D asset.</div>
  </li>
</ol>
""",
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 06
    # ==========================================================================
    {
        "num": "06",
        "slug": "06-creative-studio",
        "part": "Part II — Live Apps, 3D & Creative Media",
        "title": "Native GPU Creative Studio (Image, Edit, Video, Voice, SFX & Storyboard)",
        "short_title": "Creative Studio (Image, Video & Voice)",
        "eyebrow": "CHAPTER 06 • MULTIMODAL GPU SYNTHESIS",
        "lead": (
            "Generate crisp 1024×1024 studio images, edit & inpaint photos, render cinema video clips, "
            "clone voices with natural speech synthesis, compose full-length music tracks & sound effects, "
            "and direct multi-shot audiovisual storyboards — natively in C++ with zero ComfyUI or PyTorch bloat."
        ),
        "pills": [
            "FLUX.1 & Z-Image-Turbo",
            "Kontext Edit & Fill Inpaint",
            "Wan 2.1 & LTX-2.3 Video",
            "F5-TTS Voice Cloning",
            "Stable Audio SFX & ACE-Step Music",
            "AI Director Storyboards",
        ],
        "thumb": "06_creative_image",
        "sections": [
            {
                "id": "text-to-image-and-edit",
                "title": "1. Generating Artwork, Photos & Labeled Illustrations",
                "keywords": "creative studio text to image flux schnell dev z-image-turbo inpaint kontext edit resolution seed gallery",
                "html": """
<p>Click <strong><code>Creative Studio</code></strong> in the left sidebar (or simply ask Minnie directly in Chat: <em>"Paint an Art Nouveau glass conservatory at sunset"</em>). Minnie's C++ diffusion engine runs directly on your NVIDIA, AMD Radeon, or Apple Silicon GPU:</p>
""",
                "figure": {
                    "scene": "06_creative_image",
                    "path": "Minnie Studio → Creative Studio → Image (T2I) Workbench",
                    "caption": "7 native multimedia workflows inside one unified workbench, featuring live output stage, 1-click Send-to-Edit and Animate-to-Video chaining, and a persistent session gallery.",
                    "callouts": [
                        ("1", "7-Workflow Selector Bar", "Switch between Image (T2I), Edit / Inpaint, Video (T2V/I2V), Speech (TTS), SFX (Audio), Music (Song), and AI Director Storyboard."),
                        ("2", "Model, Resolution & Sampler Controls", "Pick Z-Image-Turbo 6B (8GB+ fast) or FLUX.1-schnell / dev 12B, set aspect ratio up to 1024×1024+, steps, CFG guidance, and seed."),
                        ("3", "High-Resolution Output Stage", "Inspect generated artwork immediately, zoom to full resolution, or download lossless PNGs."),
                        ("4", "1-Click Cross-Modal Chaining", "Click 'Send to Edit' to inpaint details with FLUX-Kontext/Fill, or 'Animate to Video' to turn the still frame into a 24fps video clip!"),
                        ("5", "Session Gallery Strip", "Every image, video, speech clip, and song created during your session stays clickable in the bottom filmstrip."),
                    ],
                },
                "after_html": """
<div class="manual-callout power">
  <div class="manual-callout-title">⚙️ Automatic LLM ↔ Diffusion VRAM Swap on 8–16 GB GPUs</div>
  Normally, keeping a 35B LLM loaded on a 16 GB GPU leaves too little VRAM for a 12B FLUX or 14B Wan Video model. Minnie solves this automatically: when you click <strong>Generate</strong> (or when Minnie invokes an image/video tool mid-chat), the engine parks LLM weights cleanly in System RAM, gives 100% of GPU VRAM to the diffusion/video pass, and restores the LLM with your exact conversation KV cache intact seconds later — zero OOM crashes.
</div>
""",
            },
            {
                "id": "cinema-video-and-weight-packs",
                "title": "2. Cinema Video (T2V / I2V) & 1-Click Multimedia Weight Packs",
                "keywords": "video generation t2v i2v wan 2.1 1.3b 14b ltx 2.3 22b weight packs manager auto download",
                "html": """
<p>Switch to <strong><code>Video (T2V/I2V)</code></strong> to synthesize smooth 24fps motion from a text prompt or animate any reference photo. Click <strong>Manage Weight Packs ▾</strong> at the top of Creative Studio anytime to see which multimedia packs are installed on disk:</p>
""",
                "figure": {
                    "scene": "06_creative_packs_video",
                    "path": "Minnie Studio → Creative Studio → Video (T2V/I2V) & Weight Packs Drawer",
                    "caption": "The collapsible Multimedia Weight Packs Manager downloads shared text encoders and VAEs only once into models/creative — or auto-downloads missing weights the first time you click Generate.",
                    "callouts": [
                        ("1", "Multimedia Weight Packs Drawer", "Shows exact disk sizes and Ready/Download status across Fast Image, FLUX, Edit/Inpaint, 16GB Video, Cinema Pro Video, and Neural Audio."),
                        ("2", "Auto-Download on Generate", "You don't even have to pre-download manually — clicking Generate automatically fetches only the required pack with resumable progress."),
                        ("3", "Conditioning Keyframe Upload", "Drop any generated image or personal photo to guide native 36-channel Image-to-Video animation."),
                    ],
                },
            },
            {
                "id": "speech-music-sfx-storyboard",
                "title": "3. Voice Cloning (TTS), Foley SFX, Full Songs & AI Director Storyboards",
                "keywords": "speech tts f5 voice cloning reference audio sfx stable audio music ace-step storyboard multi-shot mp4",
                "html": """
<p>Creative Studio isn't limited to visuals — its native C++ audio and director pipelines turn Minnie into a complete desktop production suite:</p>
<ul>
  <li><strong>Speech (<code>F5-TTS</code>):</strong> Synthesize natural narration or upload a short 5–10 second <code>.wav</code>/<code>.mp3</code> voice clip for zero-shot local voice cloning.</li>
  <li><strong>SFX (<code>Stable Audio Open</code>):</strong> Generate crisp stereo Foley and ambient sound effects (rain on glass, sci-fi thruster, footsteps, café ambience).</li>
  <li><strong>Music (<code>ACE-Step 3.5B</code>):</strong> Compose complete multi-minute instrumental or vocal music tracks from genre and lyric prompts.</li>
  <li><strong>Storyboard (<code>AI Director</code>):</strong> Describe a concept in one paragraph — Minnie plans a multi-shot script, generates consistent keyframes, animates each video shot, synthesizes synchronized voiceover + background music, and muxes a finished <code>.MP4</code> film!</li>
</ul>
""",
                "figure": {
                    "scene": "06_creative_storyboard_voice",
                    "path": "Minnie Studio → Creative Studio → AI Director Multi-Shot Storyboard",
                    "caption": "The Storyboard workflow chains Minnie's LLM director, keyframe image diffusion, video motion synthesis, F5-TTS voiceover, and native C++ MP4 muxer into one automated pipeline.",
                    "callouts": [
                        ("1", "Storyboard Tab", "Orchestrates multi-shot video, voiceover narration, and musical score from a single high-level creative brief."),
                        ("2", "Editable Shot Plan", "Preview and tweak individual shot descriptions before rendering full motion and audio."),
                        ("3", "Zero External FFmpeg Required", "Minnie includes an embedded C++ media muxer that packages synchronized video and audio straight to disk."),
                    ],
                },
            },
        ],
    },
]

