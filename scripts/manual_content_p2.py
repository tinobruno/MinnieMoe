#!/usr/bin/env python3
"""
Chapters 07 – 12 of the Official Minnie User Manual (minniemoe.ai/manual/).
Structured data compiled by build_manual_site.py into static HTML pages and search-index.json.
"""

from __future__ import annotations

CHAPTERS_PART_2 = [
    # ==========================================================================
    # CHAPTER 07
    # ==========================================================================
    {
        "num": "07",
        "slug": "07-playlists-and-media",
        "part": "Part II — Live Apps, 3D & Creative Media",
        "title": "Local YouTube Playlists & Persistent Sidebar Player",
        "short_title": "Playlists & Media Dock",
        "eyebrow": "CHAPTER 07 • BACKGROUND FOCUS MEDIA",
        "lead": (
            "Curate distraction-free local playlists, ask Minnie in natural language to play music or "
            "ambient focus tracks while you work, and control playback from the persistent sidebar transport dock "
            "without ever leaving your workspace."
        ),
        "pills": [
            "Local JSON Playlists",
            "Natural-Language Chat DJ",
            "Persistent Sidebar Dock",
            "Mini Video Stage / PiP",
            "1-Click Favourites",
        ],
        "thumb": "07_playlists_studio",
        "sections": [
            {
                "id": "playlists-studio-and-dock",
                "title": "1. Managing Playlists & the Persistent Now-Playing Transport Dock",
                "keywords": "playlists youtube music favourites shuffle transport dock mini video pip natural language play",
                "html": """
<p>Whether you want lo-fi coding beats, classical piano, or technical conference talks playing softly in the corner while Minnie builds code or researches documents, click <strong><code>Playlists</code></strong> in the left sidebar — or simply tell Minnie in Chat: <em>"Play my Deep Focus Coding playlist"</em> or <em>"Put on some warm Italian jazz and add it to Favourites."</em></p>
""",
                "figure": {
                    "scene": "07_playlists_studio",
                    "path": "Minnie Studio → Playlists Studio & Persistent Sidebar Transport Dock",
                    "caption": "Organize custom local playlists on the right while controlling Play/Pause, Next/Previous, Shuffle, Mini Video Stage, and Favourites from the persistent left-sidebar dock.",
                    "callouts": [
                        ("1", "Persistent Sidebar Now-Playing Dock", "Stays visible across Chat, Code, 3D Studio, and Agent tabs so you can pause, skip, shuffle, or heart tracks anytime."),
                        ("2", "Mini Video Stage & Pop-Out PiP", "Toggle an inline mini video player right inside the sidebar or pop the stream out into a floating window."),
                        ("3", "Favourites & Custom Playlists", "Create unlimited local playlists stored cleanly in playlists.json on your computer — zero account sign-in needed."),
                        ("4", "Fuzzy Voice & Chat Control", "Minnie matches natural requests ('play my focus list', 'play favourites') directly to your saved collections."),
                    ],
                },
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 08
    # ==========================================================================
    {
        "num": "08",
        "slug": "08-browser-assistant",
        "part": "Part III — Browser, Autonomous Agents & Memory",
        "title": "Authenticated 🌐 Browser Assistant & Live Canvas Takeover",
        "short_title": "Logged-In Browser Assistant",
        "eyebrow": "CHAPTER 08 • ZERO-OAUTH WEB AUTOMATION",
        "lead": (
            "Cloud AI agents hit a wall the moment a task lives behind your real-world login, SSO, or 2FA. "
            "Minnie's built-in C++ Browser tab lets you sign into your everyday websites once inside an "
            "OS-encrypted local profile — while keeping every outbound action strictly gated by your approval."
        ),
        "pills": [
            "Zero OAuth / API Keys Needed",
            "✋ Take Control Live Canvas",
            "OS-Encrypted Cookie Profile",
            "CAPTCHA & SSO Friendly",
            "Mandatory Human Approval",
        ],
        "thumb": "08_browser_takeover",
        "sections": [
            {
                "id": "live-browser-takeover",
                "title": "1. Signing In Once With ✋ Take Control (Zero API Keys)",
                "keywords": "browser tab authenticated login take control sso 2fa teams whatsapp linkedin gmail cookie encrypted approval",
                "html": """
<p>Setting up developer OAuth apps or paying for enterprise API tiers just to summarize your own webmail, utility portal, or team dashboard is history. Open the <strong><code>🌐 Browser</code></strong> tab in Minnie's Studio panel:</p>
""",
                "figure": {
                    "scene": "08_browser_takeover",
                    "path": "Minnie Studio → Workspace Panel → 🌐 Browser Live Interactive Canvas",
                    "caption": "Minnie drives a dedicated local Chrome/Edge profile natively in C++, streaming the live page to an interactive canvas where you can click '✋ Take Control' anytime to complete logins or 2FA.",
                    "callouts": [
                        ("1", "Browser Navigation & URL Bar", "Navigate to any web app (Gmail, Microsoft Teams, utility portals, LinkedIn, Reddit, Jira, internal intranets)."),
                        ("2", "✋ Take Control Interactive Mode", "Click to forward your mouse clicks, scrolling, and keyboard typing directly into the live canvas to sign in or pass 2FA."),
                        ("3", "OS-Encrypted Local Session", "Your session cookies stay encrypted on your own PC via OS DPAPI / Keychain — credentials are never typed into prompts."),
                        ("4", "Read-Safe Extraction + Approval Gate", "Minnie can read tables, bills, and threads autonomously, while any outbound message or post is held in your Human Approval Queue."),
                    ],
                },
                "after_html": """
<ol class="steps-list">
  <li>
    <span class="step-num">1</span>
    <div class="step-body"><strong>Open <code>🌐 Browser</code> &amp; Navigate:</strong> Enter the website address and click <strong>Go</strong> (or ask Minnie in Agentic mode to open the site).</div>
  </li>
  <li>
    <span class="step-num">2</span>
    <div class="step-body"><strong>Click <code>✋ Take Control</code> to Sign In:</strong> Complete your normal login, passkey, or 2FA prompt directly on the canvas. Because it runs on your own residential IP and real browser engine, standard logins work smoothly.</div>
  </li>
  <li>
    <span class="step-num">3</span>
    <div class="step-body"><strong>Hand Back to Minnie:</strong> Toggle <strong>Take Control</strong> off and ask Minnie to summarize unread threads, extract monthly invoices into a spreadsheet, or draft replies into your Approval Queue.</div>
  </li>
</ol>

<div class="manual-callout safety">
  <div class="manual-callout-title">🛡️ Human-in-the-Loop Verification &amp; CAPTCHA Respect</div>
  Minnie never attempts to bypass anti-bot challenges or submit external posts behind your back. If a website requests human verification, Minnie pauses politely and notifies you (on screen and optionally on your phone) so you can review and complete it yourself in <strong>Take Control</strong> mode.
</div>
""",
            },
            {
                "id": "inline-chat-approvals-and-video-recorder",
                "title": "2. Seamless Inline Chat Sign-In, 1-Click Approvals & Session Video Recorder (● Rec)",
                "keywords": "inline chat approval embedded browser login chat mode record_video screen recorder mp4 fast forward 2x 3x 4x demo speed save share telegram whatsapp linkedin x twitter reddit youtube",
                "html": """
<p>You never have to switch out of <strong><code>Chat</code></strong> mode or hunt through side-panel tabs when Minnie interacts with websites, prepares a public post, or records a walkthrough video of your work:</p>
<ul>
  <li><strong>Embedded Browser Sign-In Right Inside Chat:</strong> Whenever a website needs a one-time login, QR scan, or SSO verification in Chat Mode, Minnie embeds a live interactive browser canvas directly inside the message bubble (with a 1-click <strong><code>Native Window</code></strong> option for Google/Microsoft/Apple SSO popups and passkeys). Click <strong><code>Done — Continue</code></strong> and Minnie resumes automatically.</li>
  <li><strong>1-Click Inline Approval Cards &amp; Direct Media Attachment:</strong> Composer openers (like <em>"Start a post"</em> or <em>"What's on your mind?"</em>) open freely and Minnie can attach generated Creative Studio posters or recorded MP4 clips directly into Facebook, LinkedIn, X, and Reddit composers (<code>upload_file</code>, with zero blocking OS file dialogs), while final public submit clicks render an <strong>Inline Approval Card</strong> right inside your chat stream — edit wording inline and click <strong><code>Approve &amp; Publish</code></strong> for instant confirmation without extra turn round-trips.</li>
  <li><strong><code>● Rec</code> Session Video Recorder, <code>2× / 3× / 4×</code> Fast Demo Export &amp; Instant Share (<code>record_video</code>):</strong> Click <strong><code>● Rec</code></strong> in the top header (or ask Minnie in plain language to <em>"start recording what we're doing"</em>) to capture the <strong>Minnie Studio Window</strong>, the <strong>Live Agent Browser</strong>, or your <strong>Full Screen</strong> directly to an H.264 <code>.mp4</code> file. When stopped, an inline video player card lets you export a punchy <strong><code>2×</code> / <code>3×</code> / <code>4×</code> Fast Demo</strong> clip in one click, <strong>Save As</strong>, <strong>Show File</strong>, send the MP4 straight to <strong>Telegram</strong> or <strong>WhatsApp</strong>, or stage a video post on <strong>LinkedIn</strong>, <strong>X / Twitter</strong>, <strong>Reddit</strong>, <strong>YouTube</strong>, or <strong>Facebook</strong>.</li>
</ul>
""",
                "figure": {
                    "scene": "08_inline_chat_approval_and_recorder",
                    "path": "Minnie Studio → Chat Mode → Inline Approval Card & ● Rec Session Video Share Card",
                    "caption": "Approve or edit outbound posts directly inside Chat Mode, record MP4 walkthrough videos from the topbar ● Rec button, export compact 2×/3×/4× fast-forward clips, and share them to Telegram, WhatsApp, LinkedIn, X, or Reddit in one click.",
                    "callouts": [
                        ("1", "Topbar ● Rec MP4 Recorder", "Click to record Minnie Studio, the Live Agent Browser, or Full Screen with a live timer pill — or invoke via natural language (record_video)."),
                        ("2", "Inline Chat Approval Card", "Review staged posts right inside the conversation, tweak text inline, and click Approve & Publish for instant confirmation."),
                        ("3", "Saved Session Video & 1×/2×/3×/4× Demo Speed", "Preview your recorded .mp4 inline, export a compact 2×/3×/4× fast-forward H.264 demo clip in one click, or reveal the file in Explorer / Finder."),
                        ("4", "1-Click Messaging & Social Video Share", "Send the active MP4 directly to Telegram or WhatsApp, or attach it into LinkedIn, X, Reddit, YouTube, or Facebook composers gated by your approval."),
                    ],
                },
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 09
    # ==========================================================================
    {
        "num": "09",
        "slug": "09-agent-studio",
        "part": "Part III — Browser, Autonomous Agents & Memory",
        "title": "Agent Studio: Visual Workflows, Memory, Approval Queue & Phone Gateway",
        "short_title": "Agent Studio, Memory & WhatsApp",
        "eyebrow": "CHAPTER 09 • AUTONOMOUS PERSONAL ASSISTANTS",
        "lead": (
            "Turn any solved chat into a reusable 1-click assistant, wire visual multi-agent pipelines, "
            "schedule recurring morning briefings, review every outbound draft in one safety queue, search "
            "two-tier local memory, and control Minnie from WhatsApp or Telegram."
        ),
        "pills": [
            "1-Click Chat → Agent",
            "Visual DAG Graph Builder",
            "Cron & Interval Scheduler",
            "Community Hub & PII Scrubber",
            "Outbound Approval Queue",
            "Two-Tier Local Memory",
            "WhatsApp & Telegram Gateway",
        ],
        "thumb": "09_agents_dag_graph",
        "sections": [
            {
                "id": "my-agents-and-distillation",
                "title": "1. My Agents Gallery & 1-Click ✨ Chat → Agent Distillation",
                "keywords": "agent studio my agents gallery worker self-loop orchestrator chat to agent distill skill.md import export",
                "html": """
<p>Switch the top-right pill to <strong><code>Agentic</code></strong> and click <strong><code>Agent Studio</code></strong> in the left sidebar. You don't need to know prompt engineering or Python frameworks to build reliable agents:</p>
""",
                "figure": {
                    "scene": "09_agents_gallery",
                    "path": "Minnie Studio → Agent Studio → My Agents Gallery",
                    "caption": "Manage reusable Worker, Self-Looping Critic, and Orchestrator agents — or click '✨ Chat → Agent' to distill any successful conversation into a clean, repeatable agent.",
                    "callouts": [
                        ("1", "7 Agent Studio Sub-Tabs", "Move between My Agents, Multi-Agent Graph, Scheduler, Public Hub, Outbound Approval, Memory, and Mobile Gateway."),
                        ("2", "✨ Chat → Agent Distillation", "Analyzes a multi-turn conversation, strips out dead ends and typos, and extracts a clean reusable Master Prompt + tool list!"),
                        ("3", "SKILL.md Import & Export", "Import or export portable markdown skill definitions compatible across modern agent ecosystems."),
                        ("4", "Role Badges (Worker / Self-Loop / Orchestrator)", "Run any agent immediately in headless background mode or stream its live work inside Chat."),
                    ],
                },
            },
            {
                "id": "agent-designer-contracts",
                "title": "2. Defining Agent Contracts, Self-Refining Loops & Allowed Tools",
                "keywords": "define agent node designer input output contract self-iterating loop master prompt allowed tools",
                "html": """
<p>Click <strong>New Agent</strong> (or edit any existing agent) to open the <strong>Agent Designer</strong> modal, where you can configure typed input/output ports, automatic self-checking loops, and least-privilege tool access:</p>
""",
                "figure": {
                    "scene": "09_agent_designer_modal",
                    "path": "Minnie Studio → Agent Studio → Define Agent Node Designer",
                    "caption": "Configure an agent's Input/Output port contracts, Self-Iterating Quality Loop (e.g. up to 3× retries until 0 errors), outbound approval gating, and exact allowed tools.",
                    "callouts": [
                        ("1", "Input & Output Port Contracts", "Define named inputs (e.g. app_spec) and outputs (e.g. verified_html) so agents snap together cleanly in visual graphs."),
                        ("2", "Self-Iterating Feedback Loop", "Lets an agent critique and refine its own work automatically until its stop condition passes."),
                        ("3", "Least-Privilege Tool Checkboxes", "Grant only the specific tools an agent needs (e.g. web_search + read_file without write_file)."),
                    ],
                },
            },
            {
                "id": "visual-multi-agent-graph",
                "title": "3. Visual Multi-Agent DAG Graph & Global State Blackboard",
                "keywords": "visual multi-agent app graph dag nodes wires orchestrator blackboard execution trace",
                "html": """
<p>For bigger workflows, open the <strong><code>App Graph</code></strong> sub-tab to chain specialized agents together visually — for example, a <strong>Web &amp; Paper Scout</strong> feeding a <strong>3× Self-Healing Chart Builder</strong> feeding an <strong>Editorial Briefing Orchestrator</strong>:</p>
""",
                "figure": {
                    "scene": "09_agents_dag_graph",
                    "path": "Minnie Studio → Agent Studio → Visual Multi-Agent App Graph",
                    "caption": "Drag nodes onto the canvas, wire outputs to inputs with conditional edges (always / on_pass / on_fail), and watch live node-by-node execution traces and the shared Global State Blackboard.",
                    "callouts": [
                        ("1", "Interactive Node & Wire Canvas", "Connect START entry nodes, self-looping workers, and orchestrators by dragging between IN and OUT ports."),
                        ("2", "Selected Node Inspector & Global Blackboard", "Inspect each node's template variables ({{input}}, {{state.findings}}) and live shared blackboard keys."),
                        ("3", "Live Multi-Agent Execution Trace", "Follow every node transition, tool call, and timing milestone in real time."),
                    ],
                },
            },
            {
                "id": "scheduler-and-community-hub",
                "title": "4. Cron Scheduler & Public Community Hub (With PII Scrubber)",
                "keywords": "scheduler cron recurring interval una tantum morning briefing public community hub pii secret scrubber",
                "html": """
<p>Because local tokens cost <strong>€0.00 forever</strong>, you can run helpful background assistants 24/7 without worrying about runaway API bills:</p>
<ul>
  <li><strong><code>Scheduler</code> Sub-Tab:</strong> Trigger any prompt, Agent, or Multi-Agent App once at a specific date/time, on a simple interval (every 4 hours), or on a standard 5-field Cron expression (e.g. <code>30 8 * * 1-5</code> for 08:30 every weekday morning).</li>
  <li><strong><code>Public Hub</code> Sub-Tab:</strong> Discover and 1-click import community Agents &amp; Multi-Agent Apps — or share your own creations safely through Minnie's built-in <strong>PII &amp; Secret Scrubber</strong>, which automatically strips API keys, local file paths, emails, and personal identifiers before export.</li>
</ul>
""",
                "figure": {
                    "scene": "09_agents_scheduler",
                    "path": "Minnie Studio → Agent Studio → Cron & Interval Task Scheduler",
                    "caption": "Schedule recurring offline document organizers, morning briefings, and research pipelines with 1-click Run Now, Pause, and session history links.",
                    "callouts": [
                        ("1", "Cron, Interval & One-Shot Schedules", "Run agents automatically in the background whenever Minnie is open in your system tray."),
                        ("2", "Run History & 1-Click Session Jump", "Inspect duration, completion status, and open any past scheduled run as a full chat session."),
                    ],
                },
                "after_html": """
""",
            },
            {
                "id": "public-hub-gallery",
                "title": "5. Browsing & Importing From the Public Agent Hub",
                "keywords": "public hub community catalog import verified agents apps",
                "html": """
<p>Open the <strong><code>Public Hub</code></strong> sub-tab to browse ready-made agents for contract review, 3D parametric design, codebase mapping, and everyday family planning:</p>
""",
                "figure": {
                    "scene": "09_agents_hub",
                    "path": "Minnie Studio → Agent Studio → Public Agent Repository & Community Hub",
                    "caption": "Import community-shared Agents and Multi-Agent DAGs into your local studio in one click — every imported prompt and tool list is 100% transparent and editable.",
                    "callouts": [
                        ("1", "Synced Community Registry", "Search and filter verified single-node Agents and multi-node DAG Applications."),
                        ("2", "Transparent Local Import", "Imported agents live as plain JSON/SKILL.md files in your local agents/ folder with no hidden remote execution."),
                    ],
                },
            },
            {
                "id": "outbound-human-approval-queue",
                "title": "6. Outbound Human Approval & Batch Commit Queue",
                "keywords": "outbound approval queue human in the loop linkedin gmail slack edit preview batch approve reject",
                "html": """
<p>Autonomous agents should save you time without ever risking an embarrassing email or unintended social post. Whenever an agent drafts an external message, email, issue comment, or post, it lands in the <strong><code>Approval Queue</code></strong>:</p>
""",
                "figure": {
                    "scene": "09_agents_approval_queue",
                    "path": "Minnie Studio → Agent Studio → Outbound Human Approval Queue",
                    "caption": "Review, edit inline in Split/Preview/Edit view, and explicitly Approve or Reject every outbound action singly or in batch.",
                    "callouts": [
                        ("1", "Connected Accounts Strip", "Shows which external connectors or authenticated browser targets are configured."),
                        ("2", "Inline Draft Preview & Editor", "Read the exact recipient, subject, word count, and body — and tweak wording right inside the queue card before sending."),
                        ("3", "Explicit Approve / Reject Controls", "Nothing leaves your computer until you click Commit / Approve."),
                    ],
                },
            },
            {
                "id": "two-tier-local-memory",
                "title": "7. Two-Tier Local Memory (Episodic Search + Distilled Facts)",
                "keywords": "two-tier memory episodic bm25 search saved chats semantic global memory facts pin distill",
                "html": """
<p>Minnie remembers your ongoing projects across weeks and months while keeping every byte 100% on your own drive through a <strong>Two-Tier Local Memory</strong> architecture:</p>
""",
                "figure": {
                    "scene": "09_agents_memory",
                    "path": "Minnie Studio → Agent Studio → Two-Tier Local Memory",
                    "caption": "Tier 1 searches every past conversation instantaneously with BM25 ranking; Tier 2 distills durable personal and project facts that you can inspect, edit, pin, or delete anytime.",
                    "callouts": [
                        ("1", "Tier 1 — Episodic Saved-Chat Search", "Instant full-text BM25 recall across all saved sessions with highlighted context snippets and 1-click session jump."),
                        ("2", "1-Click & Idle Auto-Distillation", "Automatically extracts durable facts from new chats during GPU idle moments."),
                        ("3", "Tier 2 — Transparent Global Memory Facts", "Organized into User & Hardware, Active Projects, Preferences, and Lessons — uncheck, edit, pin, or delete any fact in plain text."),
                    ],
                },
            },
            {
                "id": "mobile-messaging-gateway",
                "title": "8. Two-Way Phone Control (WhatsApp Web & Telegram Gateway)",
                "keywords": "mobile gateway whatsapp web message yourself qr code telegram bot notifications remote /run",
                "html": """
<p>Step away from your desk while staying connected to your personal home AI. Open the <strong><code>Mobile Gateway</code></strong> sub-tab to pair <strong>WhatsApp Web</strong> (zero API keys — uses your own encrypted <em>"Message yourself"</em> chat!) or a private <strong>Telegram Bot</strong>:</p>
""",
                "figure": {
                    "scene": "09_agents_mobile_gateway",
                    "path": "Minnie Studio → Agent Studio → Mobile Notifications & Two-Way Messaging Gateway",
                    "caption": "Receive push alerts when long jobs finish or need approval, and message your home Minnie from your phone via WhatsApp or Telegram.",
                    "callouts": [
                        ("1", "Zero-API-Key WhatsApp Pairing", "Pair your own WhatsApp 'Message yourself' thread via local QR code inside Minnie's encrypted browser profile."),
                        ("2", "DPAPI-Encrypted Telegram Bot", "Optional Telegram Bot token encrypted with OS credentials and locked strictly to your personal numeric Chat ID."),
                        ("3", "Event Notification Checkboxes", "Get notified on your phone when a scheduled agent completes, queues an approval draft, or needs browser login help."),
                    ],
                },
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 10
    # ==========================================================================
    {
        "num": "10",
        "slug": "10-swarm-and-mobile",
        "part": "Part IV — Multi-Device Swarm, Telemetry & Power Tools",
        "title": "LAN Swarm, Multi-PC Pipeline Parallelism & Phone Companion",
        "short_title": "LAN Swarm, Pipeline & Phone App",
        "eyebrow": "CHAPTER 10 • MULTI-DEVICE HOME AI CLUSTER",
        "lead": (
            "Own a desktop PC and a laptop or Mac on the same Wi-Fi — or want to use your desktop's GPU "
            "privately from an Android phone on the couch? Minnie discovers LAN peers automatically, routes "
            "prompts across machines, and can even pool multiple PCs' VRAM together to run giant 95B–552B models."
        ),
        "pills": [
            "Zero-Config UDP LAN Discovery",
            "1-Click Remote Prompt Routing",
            "Multi-PC Distributed Pipeline",
            "Cross-Vendor (CUDA + Radeon + Metal)",
            "Minnie for Android QR Companion",
        ],
        "thumb": "10_swarm_overview",
        "sections": [
            {
                "id": "lan-swarm-and-routing",
                "title": "1. Zero-Config LAN Swarm Discovery & Remote Agent Routing",
                "keywords": "lan swarm discovery peers route chat remote agents cross vendor cuda amd radeon apple metal",
                "html": """
<p>Open the <strong><code>Swarm</code></strong> tab on any computer running Minnie on your home or office network. Nodes discover each other automatically over local UDP broadcast — even across completely different hardware architectures (e.g. a Windows NVIDIA RTX desktop, an AMD Radeon workstation, and an Apple Silicon MacBook):</p>
""",
                "figure": {
                    "scene": "10_swarm_overview",
                    "path": "Minnie Studio → Swarm → LAN Mesh & Active Distributed Pipeline",
                    "caption": "View every Minnie computer on your local network with live tok/s telemetry, free VRAM, 1-click prompt routing, remote agent triggers, and pooled Multi-PC Pipeline status.",
                    "callouts": [
                        ("1", "This Node Identity & Config", "Customize your node's friendly name and choose whether LAN peers may route prompts, trigger agents, or send pipeline invitations."),
                        ("2", "Active Distributed Pipeline Topology", "Shows live Master + Worker rank layer splits (e.g. Layers 0–31 on RTX 5060 Ti + Layers 32–63 on Radeon RX 9070 XT = 32 GB pooled VRAM)."),
                        ("3", "Discovered LAN Peers", "Click 'Route Chat Here' on any peer to chat directly on its GPU from your current screen, or launch any of its published Remote Agents."),
                    ],
                },
                "after_html": """
<div class="manual-callout tip">
  <div class="manual-callout-title">💡 On-Demand Activation &amp; 1-Click Windows Firewall Unblock</div>
  To keep first launch completely free of OS network popups, Minnie stays strictly on <code>127.0.0.1</code> until the first time you open <strong>Swarm</strong> or <strong>Android App</strong>, then activates Wi-Fi discovery live in-process without reloading your GPU model. On Windows, if a past <em>Cancel</em> click or Wi-Fi profile mismatch ever blocks discovery, Minnie automatically detects the rule via Win32 COM and displays a <strong>1-click <code>🔓 Allow in Windows Firewall</code> button</strong> at the top of the panel.
</div>
""",
            },
            {
                "id": "distributed-pipeline-composer",
                "title": "2. Pooling VRAM Across Multiple PCs (Distributed Pipeline Parallelism)",
                "keywords": "distributed pipeline parallelism composer pool vram split layers master worker consent 0-vram standby",
                "html": """
<p>Want to run a flagship 95B, 125B, or 552B model that doesn't fit on a single 16 GB graphics card? Click <strong>Form Distributed Pipeline</strong> in the Swarm tab to link 2 or more PCs into a single cooperative inference ring:</p>
""",
                "figure": {
                    "scene": "10_swarm_pipeline_modal",
                    "path": "Minnie Studio → Swarm → Form Distributed Pipeline Composer",
                    "caption": "Select a large model on the Master PC and assign proportional layer slices across consenting LAN Worker nodes according to each machine's available VRAM.",
                    "callouts": [
                        ("1", "Master Model Selector", "Pick any installed model manifest — Worker PCs don't even need a pre-copied copy on disk; shards stream automatically on formation!"),
                        ("2", "Proportional VRAM Layer Split", "Automatically balances transformer layers across Master and Worker GPUs (and supports 0-VRAM Pipeline Standby workers)."),
                        ("3", "Explicit Worker Consent", "Every invited Worker PC displays a clear consent dialog before joining a pipeline session."),
                    ],
                },
            },
            {
                "id": "android-phone-companion",
                "title": "3. Minnie for Android — QR Code Installer & LAN Phone Pairing",
                "keywords": "android app minnie.apk qr code scan lan companion phone tablet pairing 6-digit code revoke",
                "html": """
<p>Click <strong><code>Android App</code></strong> in the left sidebar to open the <strong>LAN GPU Companion</strong> modal. Your phone or tablet on the same Wi-Fi can install <code>Minnie.apk</code> directly from your PC (zero Play Store or cloud account required) and pair securely via a 6-digit verification code:</p>
""",
                "figure": {
                    "scene": "10_android_companion",
                    "path": "Minnie Studio → Android App — QR Installer & Phone Pairing Approval",
                    "caption": "Scan the local QR code with your phone camera to install Minnie.apk over Wi-Fi, then click Allow (or Once) on your PC to authorize your phone's 6-digit pairing code.",
                    "callouts": [
                        ("1", "Live Pending Pairing Approval", "Displays the requesting phone's name and 6-digit verification code with Allow, Once, and Deny buttons."),
                        ("2", "Offline Local QR & Direct APK Serve", "Serves Minnie.apk directly from your desktop over local Wi-Fi — zero external servers."),
                        ("3", "Paired Devices Vault", "Revoke access for any previously paired phone or tablet in one click."),
                    ],
                },
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 11
    # ==========================================================================
    {
        "num": "11",
        "slug": "11-server-and-experts",
        "part": "Part IV — Multi-Device Swarm, Telemetry & Power Tools",
        "title": "Server Monitor, KV Cache & MoE Expert Specialization",
        "short_title": "Server, KV Cache & MoE Experts",
        "eyebrow": "CHAPTER 11 • BARE-METAL ENGINE TELEMETRY",
        "lead": (
            "Peek straight inside the bare-metal C++17 Moecher engine: monitor live time-sliced GPU streams, "
            "inspect pinned system KV cache reuse, view byte-exact GPU VRAM breakdowns, and reshuffle Mixture-of-Experts "
            "weights across VRAM, RAM, and NVMe SSD to match your personal workload."
        ),
        "pills": [
            "Live Time-Slice Queue Monitor",
            "Per-Slot Stop Controls",
            "Pinned System KV Cache",
            "Exact GPU VRAM Breakdown",
            "3-Tier MoE Expert Reshuffling",
        ],
        "thumb": "11_server_moe_experts",
        "sections": [
            {
                "id": "server-queues-and-slots",
                "title": "1. Live Server Status, Time-Slice Slots & PCIe Topology",
                "keywords": "server status queues time slicing active slots stop request pcie topology parallel mode",
                "html": """
<p>Click <strong><code>Server</code></strong> in the left sidebar to inspect real-time engine activity. Whenever you run Main Chat alongside a Side Question or background Agent, you can watch every active slot, token rate, and Host-RAM swap byte live:</p>
""",
                "figure": {
                    "scene": "11_server_queues",
                    "path": "Minnie Studio → Server → Status & Time-Slice Queues",
                    "caption": "Real-time monitor showing TIME-SLICING (2x) state, 80.1 tok/s throughput, PCIe Gen5×16 link status, active GPU/Host-RAM slots, and individual slot Stop buttons.",
                    "callouts": [
                        ("1", "Live Engine State & Throughput", "Displays IDLE, PREFILLING, DECODING, or TIME-SLICING (2x) along with aggregate tok/s and Host-RAM swap size."),
                        ("2", "GPU & PCIe Hardware Card", "Confirms negotiated PCIe generation/lanes, driver model (WDDM/TCC), and Multi-GPU TP/PP mode."),
                        ("3", "Active & Queued Request Slots", "Inspect progress for Main Chat, Side Question, and scheduled Agents — and stop any individual stream cleanly."),
                    ],
                },
            },
            {
                "id": "kv-cache-and-context",
                "title": "2. KV Cache Reuse & Pinned System Prefix",
                "keywords": "kv cache context window pinned system prefix reused conversation delta reset kv",
                "html": """
<p>Switch to the <strong><code>KV Cache &amp; Context</code></strong> sub-tab to see why multi-turn replies in Minnie start in under 100 milliseconds: Minnie pins your system prompt and tool schemas permanently in a snapshot and reuses your conversation prefix across turns instead of re-evaluating the whole chat:</p>
""",
                "figure": {
                    "scene": "11_server_kv_cache",
                    "path": "Minnie Studio → Server → KV Cache & Context Telemetry",
                    "caption": "Stacked visual breakdown of Pinned System Prefix, Reused Conversation Prefix, and New Turn Delta across your 65,536-token context window.",
                    "callouts": [
                        ("1", "Architecture & Cache Hit Badge", "Displays hybrid cache topology (e.g. GDN + QSA BF16, Mamba-2 + GQA, or 1M MLA) and prefix reuse percentage."),
                        ("2", "3-Segment Token Bar", "Separates Pinned System Tokens, Reused Prefix Tokens, and New Turn Tokens."),
                        ("3", "1-Click KV Cache Reset", "Flush cached KV and recurrent SSM states cleanly without restarting the model."),
                    ],
                },
            },
            {
                "id": "moe-expert-specialization",
                "title": "3. GPU VRAM Breakdown & 3-Tier MoE Expert Specialization",
                "keywords": "expert specialization moe vram footprint breakdown tier 1a static lru pinned ram ssd frequency reshuffle",
                "html": """
<p>When running a Mixture-of-Experts model (such as <strong>Qwen4-35B-A3B</strong>, <strong>Mistral 5 Nano / NemoChonk 95B</strong>, <strong>Qwen 3.8 Flash-Next 125B</strong>, or <strong>DeepSeek V4.1 552B</strong>), open <strong><code>Expert Specialization</code></strong> to see exactly where every megabyte of VRAM goes — and optimize expert placement for your favorite tasks:</p>
""",
                "figure": {
                    "scene": "11_server_moe_experts",
                    "path": "Minnie Studio → Server → MoE VRAM Footprint & Expert Specialization",
                    "caption": "Byte-exact GPU VRAM bar (Routed MoE + Resident Weights + Prefill Arena + Context KV + OS) plus live expert hit tracking and 1-click 3-Tier Frequency Reshuffling.",
                    "callouts": [
                        ("1", "Complete GPU VRAM Footprint Bar", "Accounts for every byte on your GPU: Routed MoE, Resident Attention/LM-Head, Prefill Workspace, Context KV, and OS."),
                        ("2", "3-Tier Residency (VRAM / RAM / SSD)", "Shows how experts are distributed across Tier-1A Static VRAM, Tier-1B LRU VRAM, Tier-2 Pinned RAM, and Tier-3 NVMe SSD."),
                        ("3", "1-Click 3-Tier Expert Reshuffling", "Promotes the specific experts your coding, language, or math workload activates most often directly into fast static GPU VRAM!"),
                        ("4", "Live Top-Activated Experts Histogram", "Filter and export per-layer expert hit rates categorized by specialization."),
                    ],
                },
            },
        ],
    },

    # ==========================================================================
    # CHAPTER 12
    # ==========================================================================
    {
        "num": "12",
        "slug": "12-settings-and-mcp",
        "part": "Part IV — Multi-Device Swarm, Telemetry & Power Tools",
        "title": "Settings, Web Search Providers, ZDB, MTP & MCP Tool Servers",
        "short_title": "Settings, Search & MCP Tools",
        "eyebrow": "CHAPTER 12 • CONFIGURATION & EXTENSIBILITY",
        "lead": (
            "Customize Minnie's theme, sampling parameters, Multi-Token Prediction (MTP) speculative speedup, "
            "sub-100ms Zero Decode Bypass (ZDB) decisions, privacy-first Web Search engines, Hybrid Cloud keys, "
            "and 1-click Model Context Protocol (MCP) tool servers."
        ),
        "pills": [
            "System / Light / Dark Theme",
            "NextN MTP Speculative Decoding",
            "Zero Decode Bypass (ZDB)",
            "SearXNG / Tavily / Brave / Google",
            "1-Click MCP Registry",
        ],
        "thumb": "12_settings_general",
        "sections": [
            {
                "id": "general-and-inference-settings",
                "title": "1. General Appearance, Hybrid Cloud, Speculative MTP & ZDB",
                "keywords": "settings general theme light dark temperature top-p thinking speculative decoding mtp zero decode bypass zdb gemini cli oauth",
                "html": """
<p>Open <strong><code>Settings → General &amp; Inference</code></strong> to tailor Minnie's visual appearance, reasoning depth, and bare-metal acceleration features:</p>
""",
                "figure": {
                    "scene": "12_settings_general",
                    "path": "Minnie Studio → Settings → General & Inference",
                    "caption": "Configure Light/Dark/System theme, zero-telemetry Release Update notifications, optional Hybrid Cloud APIs, sampling sliders, Speculative Decoding (MTP), and Zero Decode Bypass (ZDB).",
                    "callouts": [
                        ("1", "Theme, Progress Widget & Zero-Telemetry Update Check", "Switch System/Light/Dark mode and toggle anonymous minniemoe.ai release notifications (with 1-click SHA-256 verified Windows self-update that preserves all models & chats)."),
                        ("2", "Hybrid Cloud APIs & OAuth", "Optionally connect Gemini (API key or sandboxed CLI OAuth), Claude, or OpenAI-compatible endpoints."),
                        ("3", "Inference, Thinking & MTP Speculative Decoding", "Toggle Chain-of-Thought <think> reasoning and Multi-Token Prediction (drafting 2–3 tokens per forward pass for up to 1.8× faster decode)."),
                        ("4", "Zero Decode Bypass (ZDB)", "Enables sub-100ms System-1 classification and yes/no/choice decisions using 0 generated tokens (also exposed at POST /v1/decide)."),
                    ],
                },
            },
            {
                "id": "agentic-guardrails-and-web-search",
                "title": "2. Agentic Tool Guardrails, Universal Web Search & Connected MCP Servers",
                "keywords": "settings agentic tools guardrails timeouts searxng tavily brave serper google web search mcp servers",
                "html": """
<p>Switch to <strong><code>Settings → Agentic &amp; Tools</code></strong> to enable or disable individual built-in tools, pick your preferred web search backend, and manage connected <strong>Model Context Protocol (`MCP`)</strong> servers:</p>
""",
                "figure": {
                    "scene": "12_settings_agentic_mcp",
                    "path": "Minnie Studio → Settings → Agentic, Web Search & MCP Servers",
                    "caption": "Choose zero-key web search (SearXNG or Direct Google fallback) or API providers (Tavily, Brave, Serper), and connect local or HTTP MCP tool servers.",
                    "callouts": [
                        ("1", "Universal Web Search Dispatcher", "Works out of the box with zero API keys via SearXNG / Direct Google fallback, or plugs into Tavily, Brave Search, Serper, and Google CSE."),
                        ("2", "Granular Tool & Timeout Controls", "Enable/disable individual web, creative, filesystem, and preview tools and set command execution timeouts."),
                        ("3", "Connected MCP Servers Card", "View active stdio and Streamable-HTTP MCP servers (e.g. SQLite, Git, Home Assistant) and their exposed tool counts."),
                    ],
                },
            },
            {
                "id": "mcp-server-registry",
                "title": "3. Adding New Tools in 1 Click With the Live MCP Registry",
                "keywords": "configure mcp server modal search registry json manifest stdio streamable http sqlite git home assistant",
                "html": """
<p>Minnie is a native C++ <strong>MCP Client &amp; Host</strong>. Click <strong><code>+ Search Registry</code></strong> or <strong><code>+ Add MCP Server</code></strong> to connect hundreds of standard ecosystem tools (databases, smart-home hubs, Git, local notes vaults) without writing glue scripts:</p>
""",
                "figure": {
                    "scene": "12_mcp_registry_modal",
                    "path": "Minnie Studio → Configure MCP Server → Live Registry Search",
                    "caption": "Search the official Model Context Protocol registry directly inside Minnie, or paste any Claude/Cursor-compatible mcpServers JSON block.",
                    "callouts": [
                        ("1", "3 Setup Modes", "Search Registry in 1 click, fill a simple Form View preset, or paste a raw JSON mcpServers manifest."),
                        ("2", "Isolated Runtime Provisioning", "Following Minnie's zero-bloat rule, any local MCP runtime helpers stay isolated inside .moecher_runtime/ without polluting your OS PATH."),
                        ("3", "Drop-In OpenAI API at :8001/v1", "External apps like Cursor, Continue, or your own scripts can also connect to Minnie at http://127.0.0.1:8001/v1!"),
                    ],
                },
            },
        ],
    },
]

