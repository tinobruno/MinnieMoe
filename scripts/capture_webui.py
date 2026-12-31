#!/usr/bin/env python3
"""
Repeatable Zero-Dependency Internal WebUI & Launcher Screenshot Renderer for MinnieMoe.

How it works:
  1. Reads the real Minnie Desktop Launcher (`installer/shared/launcher_hub.hpp`) and
     Studio WebUI (`web/index.html`, `web/style.css`, `web/script.js`, `web/vendor/*`)
     directly from the `MinnieTheMoEcher-DEV` repository (`../MinnieTheMoEcher`).
  2. Boots an embedded multi-threaded localhost HTTP server providing deterministic,
     schema-authentic mock `/api/*` and `/v1/*` endpoints.
  3. Drives local Google Chrome / Microsoft Edge headless via raw Chrome DevTools
     Protocol (CDP WebSocket over stdlib `socket` — zero `pip install` dependencies!)
     at 1440x900 @ 2x Retina DPR (2880x1800).
  4. Renders every function-by-function scene in BOTH Light Mode (`<id>.light.webp`)
     and Dark Mode (`<id>.dark.webp`) into `public/manual/assets/`.

Usage:
  python scripts/capture_webui.py
  python scripts/capture_webui.py --only 01_hub_categories 04_live_preview_autofix
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import http.server
import json
import mimetypes
import os
import re
import shutil
import socket
import socketserver
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
MINNIEMOE_ROOT = SCRIPT_DIR.parent
DEFAULT_DEV_REPO = MINNIEMOE_ROOT.parent / "MinnieTheMoEcher"
DEFAULT_OUT_DIR = MINNIEMOE_ROOT / "public" / "manual" / "assets"

sys.path.insert(0, str(SCRIPT_DIR))
import mock_moecher_data as M  # noqa: E402


# ==============================================================================
# 1. Extract Authentic First-Launch Hub HTML from `launcher_hub.hpp`
# ==============================================================================
def extract_launcher_hub_html(dev_repo: Path, state_dict: dict) -> str:
    hpp_path = dev_repo / "installer" / "shared" / "launcher_hub.hpp"
    txt = hpp_path.read_text(encoding="utf-8")
    chunks = re.findall(
        r'static const char\*\s+kLauncherHub\w+\s*=\s*R"MOEHUB\((.*?)\)MOEHUB"',
        txt,
        re.S,
    )
    if len(chunks) < 11:
        raise RuntimeError(f"Expected 11 MOEHUB chunks in {hpp_path}, found {len(chunks)}")
    state_json = json.dumps(state_dict, ensure_ascii=False)
    return "".join(chunks[:11]) + state_json + ");\npost('hubReady',{});\n</script></body></html>"


# ==============================================================================
# 2. Sample Browser Canvas Mockup HTML (Rendered by Chrome to JPEG for Browser Tab)
# ==============================================================================
BROWSER_MOCKUP_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', 'Segoe UI', sans-serif; }
  body { background: #f4f6fa; color: #1a1f2c; padding: 22px 28px; }
  .top { display: flex; justify-content: space-between; align-items: center; background: #fff; border: 1px solid #dfe4ee; border-radius: 10px; padding: 12px 18px; margin-bottom: 18px; }
  .brand { font-weight: 700; font-size: 16px; color: #0f172a; display: flex; align-items: center; gap: 10px; }
  .dot { width: 10px; height: 10px; border-radius: 50%; background: #10b981; }
  .user-pill { background: #ecfdf5; color: #047857; border: 1px solid #a7f3d0; border-radius: 999px; padding: 5px 12px; font-size: 12px; font-weight: 600; }
  .grid { display: grid; grid-template-columns: 1.35fr 0.95fr; gap: 18px; }
  .card { background: #fff; border: 1px solid #dfe4ee; border-radius: 12px; padding: 18px; }
  .card h3 { font-size: 14px; color: #334155; margin-bottom: 12px; text-transform: uppercase; letter-spacing: 0.04em; }
  .kpi-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 16px; }
  .kpi { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px; }
  .kpi .v { font-size: 21px; font-weight: 700; color: #0f172a; }
  .kpi .l { font-size: 11.5px; color: #64748b; margin-top: 3px; }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  th { text-align: left; color: #64748b; padding: 8px 6px; border-bottom: 1px solid #e2e8f0; }
  td { padding: 9px 6px; border-bottom: 1px solid #f1f5f9; color: #1e293b; }
  .tag { background: #eff6ff; color: #1d4ed8; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; }
  .draft { background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 12px; font-size: 12.5px; line-height: 1.5; color: #78350f; margin-top: 10px; }
</style>
</head>
<body>
  <div class="top">
    <div class="brand"><span class="dot"></span> Fluvius &amp; Sibelga — My Smart Energy Portal (Brussels)</div>
    <div class="user-pill">✓ Signed in locally (OS-Encrypted Profile) • alex@studio.eu</div>
  </div>
  <div class="grid">
    <div class="card">
      <h3>2026 Smart Meter Consumption &amp; Solar Injection</h3>
      <div class="kpi-row">
        <div class="kpi"><div class="v">4,820 kWh</div><div class="l">Annual Grid Draw</div></div>
        <div class="kpi"><div class="v">6,190 kWh</div><div class="l">Rooftop PV Yield</div></div>
        <div class="kpi"><div class="v">€0.31 / kWh</div><div class="l">Peak Tariff</div></div>
      </div>
      <table>
        <thead><tr><th>Month</th><th>Daytime Import</th><th>Night Import</th><th>Solar Export</th><th>Status</th></tr></thead>
        <tbody>
          <tr><td>October 2026</td><td>182 kWh</td><td>164 kWh</td><td>412 kWh</td><td><span class="tag">Verified</span></td></tr>
          <tr><td>November 2026</td><td>246 kWh</td><td>218 kWh</td><td>215 kWh</td><td><span class="tag">Verified</span></td></tr>
          <tr><td>December 2026</td><td>298 kWh</td><td>264 kWh</td><td>148 kWh</td><td><span class="tag">Current Billing</span></td></tr>
        </tbody>
      </table>
    </div>
    <div class="card">
      <h3>Installer Quote Inbox (Logged-In Webmail)</h3>
      <p style="font-size:13px;color:#334155;line-height:1.55;"><strong>Quote #2026-84 — SunPower Brussels</strong><br>6.4 kWp Dual-Glass Panels + 10 kWh LFP Hybrid Battery<br>Total Turnkey Price: <strong>€8,940 incl. 6% VAT</strong></p>
      <div class="draft">
        <strong>🛡️ Minnie Safety Notice:</strong><br>
        Read-only data extraction complete. Draft reply staged in Minnie's <b>Outbound Human Approval Queue</b> — nothing is sent until you click Approve.
      </div>
    </div>
  </div>
</body>
</html>
"""


# ==============================================================================
# 3. Embedded Mock Moecher HTTP Server
# ==============================================================================
class MockState:
    browser_jpeg_b64: str = ""


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_handler(dev_repo: Path, mock_state: MockState):
    web_dir = (dev_repo / "web").resolve()

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def _send_json(self, obj, status=200):
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, html_str: str):
            raw = html_str.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0") or "0")
            if length > 0:
                _ = self.rfile.read(length)
            parsed = urllib.parse.urlparse(self.path)
            p = parsed.path
            if p == "/api/memory/search":
                return self._send_json(M.MEMORY_SEARCH_RESULTS)
            if p == "/api/swarm/pipeline/propose":
                return self._send_json(M.PIPELINE_PROPOSAL)
            return self._send_json({"ok": True})

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            p = parsed.path
            qs = urllib.parse.parse_qs(parsed.query)

            # Synthetic internal pages
            if p == "/__launcher_hub.html":
                theme = (qs.get("theme", ["light"])[0] or "light").lower()
                multi = qs.get("multigpu", ["0"])[0] == "1"
                html = extract_launcher_hub_html(dev_repo, M.build_launcher_state(theme, multi))
                return self._send_html(html)
            if p == "/__browser_mockup.html":
                return self._send_html(BROWSER_MOCKUP_HTML)

            # Mock REST API Endpoints
            routes = {
                "/v1/models": M.MODELS_PAYLOAD,
                "/v1/info": {
                    "ok": True,
                    "version": "2.10.0",
                    "model": "qwen4-35b-a3b-16g-fast",
                    "agentic_mode": True,
                    "enable_tools": True,
                    "allow_file_write": True,
                    "allow_host_exec": False,
                    "workspace": "C:\\Users\\Alex\\Minnie\\workspace",
                },
                "/v1/workspace": {"ok": True, "workspace": "C:\\Users\\Alex\\Minnie\\workspace", "authorized_paths": ["C:\\Users\\Alex\\Documents\\SolarQuotes"]},
                "/api/system/resources": M.SYSTEM_RESOURCES,
                "/api/system/config": {"ok": True, "cpu_experts": False, "zdb_enabled": False},
                "/api/system/prompt": {"ok": True, "system_prompt": "You are Minnie, a helpful, private local AI studio running on bare metal."},
                "/api/sessions": M.SESSIONS_LIST,
                "/api/server/status": M.SERVER_STATUS_TIMESLICING,
                "/api/kv/status": M.KV_STATUS,
                "/v1/experts/profile": M.EXPERT_PROFILE,
                "/v1/studio/models": M.CREATIVE_MODELS,
                "/v1/studio/progress": {"ok": True, "active": False, "progress": 1.0},
                "/api/playlists": M.PLAYLISTS_PAYLOAD,
                "/api/platform/status": M.PLATFORM_STATUS,
                "/api/agents": M.AGENTS_LIST,
                "/api/agent-apps": M.AGENT_APPS,
                "/api/agent-runs": M.AGENT_RUNS,
                "/api/schedules": M.SCHEDULES_LIST,
                "/api/agent-hub/catalog": M.HUB_CATALOG,
                "/api/oauth/providers": M.OAUTH_PROVIDERS,
                "/api/oauth/queue": M.OAUTH_QUEUE,
                "/api/memory": M.MEMORY_PAYLOAD,
                "/api/memory/search": M.MEMORY_SEARCH_RESULTS,
                "/api/gateway/config": M.GATEWAY_CONFIG,
                "/api/swarm/status": M.SWARM_STATUS_STANDALONE,
                "/api/swarm/status_pipeline": M.SWARM_STATUS_ACTIVE_PIPELINE,
                "/api/swarm/pipeline/models": M.PIPELINE_MODELS,
                "/v1/lan/pair/pending": M.LAN_COMPANION_IDLE,
                "/v1/lan/pair/pending_demo": M.LAN_COMPANION_PENDING,
                "/v1/mcp/servers": M.MCP_SERVERS,
                "/v1/mcp/registry/search": M.MCP_REGISTRY_RESULTS,
                "/api/settings/llm_providers": M.MODELS_PAYLOAD["llm_providers"],
                "/api/settings/search_provider": {
                    "ok": True,
                    "search_provider": "searxng",
                    "searxng_url": "https://searx.be",
                    "tavily_key_set": True,
                    "brave_key_set": False,
                    "fast_media_search": True,
                },
                "/api/settings/gemini_cli/status": {"ok": True, "logged_in": True, "email": "alex@studio.eu"},
                "/api/update/status": {
                    "ok": True,
                    "enabled": True,
                    "checked": True,
                    "update_available": False,
                    "current_version": "2.10",
                    "latest_version": "2.10",
                },
                "/api/proxy/status": {"ok": True, "enabled": False},
                "/api/browser/status": {
                    "ok": True,
                    "running": True,
                    "url": "https://mijn.fluvius.be/energy-portal/2026",
                    "title": "Fluvius & Sibelga — Smart Energy Portal",
                    "takeover": True,
                    "width": 1120,
                    "height": 680,
                },
                "/api/browser/frame": {
                    "ok": True,
                    "running": True,
                    "url": "https://mijn.fluvius.be/energy-portal/2026",
                    "title": "Fluvius & Sibelga — Smart Energy Portal",
                    "takeover": True,
                    "width": 1120,
                    "height": 680,
                    "jpeg_base64": mock_state.browser_jpeg_b64,
                },
                "/api/recorder/status": {
                    "ok": True,
                    "recording": False,
                    "source": "minnie_window",
                    "latest_file_name": "minnie_rec_20261231_demo.mp4",
                    "media_url": "/v1/studio/media?path=minnie_rec_20261231_demo.mp4",
                    "duration_sec": 28.4,
                    "width": 1920,
                    "height": 1080,
                    "fps": 15,
                },
            }
            if p in routes:
                return self._send_json(routes[p])
            if p.startswith("/api/") or p.startswith("/v1/"):
                return self._send_json({"ok": True})

            # Serve static files from MinnieTheMoEcher/web
            rel = "index.html" if p in ("/", "") else p.lstrip("/")
            target = (web_dir / rel).resolve()
            if not str(target).startswith(str(web_dir)) or not target.is_file():
                self.send_error(404, f"Not found: {p}")
                return

            ctype, _ = mimetypes.guess_type(str(target))
            if target.suffix == ".js":
                ctype = "application/javascript; charset=utf-8"
            elif target.suffix == ".css":
                ctype = "text/css; charset=utf-8"
            elif target.suffix == ".svg":
                ctype = "image/svg+xml"
            elif target.suffix == ".woff2":
                ctype = "font/woff2"
            data = target.read_bytes()
            if rel == "index.html":
                # Inject moecher-csrf meta tag just like C++ web_ui.cpp so getApiBase()
                # always binds to window.location.origin instead of falling back to :8001
                html_txt = data.decode("utf-8")
                html_txt = html_txt.replace(
                    "<head>",
                    '<head>\n    <meta name="moecher-csrf" content="manual-mock">',
                    1,
                )
                data = html_txt.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", ctype or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

    return Handler


# ==============================================================================
# 4. Minimal Zero-Dependency RFC-6455 WebSocket Client for Chrome CDP
# ==============================================================================
class SimpleCDPClient:
    def __init__(self, ws_url: str):
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query

        self.sock = socket.create_connection((host, port), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("CDP WebSocket handshake EOF")
            buf += chunk
        header, self._leftover = buf.split(b"\r\n\r\n", 1)
        if b"101" not in header.splitlines()[0]:
            raise RuntimeError(f"CDP handshake failed: {header.decode('latin1', 'replace')}")
        self._msg_id = 0

    def _recv_exact(self, n: int) -> bytes:
        out = bytearray()
        if self._leftover:
            take = min(n, len(self._leftover))
            out += self._leftover[:take]
            self._leftover = self._leftover[take:]
        while len(out) < n:
            chunk = self.sock.recv(max(4096, n - len(out)))
            if not chunk:
                raise RuntimeError("CDP socket closed")
            if len(out) + len(chunk) > n:
                need = n - len(out)
                out += chunk[:need]
                self._leftover += chunk[need:]
            else:
                out += chunk
        return bytes(out)

    def _read_frame(self) -> str:
        while True:
            b1, b2 = self._recv_exact(2)
            opcode = b1 & 0x0F
            masked = (b2 & 0x80) != 0
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask_key = self._recv_exact(4) if masked else b""
            payload = self._recv_exact(length)
            if masked:
                payload = bytes(b ^ mask_key[i % 4] for i, b in enumerate(payload))
            if opcode == 0x8:
                raise RuntimeError("CDP WebSocket closed by browser")
            if opcode == 0x9:  # Ping -> Pong
                self._send_frame(payload, opcode=0xA)
                continue
            if opcode in (0x1, 0x2):
                return payload.decode("utf-8")

    def _send_frame(self, payload: bytes, opcode: int = 0x1):
        mask_key = os.urandom(4)
        header = bytearray([0x80 | opcode])
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header += struct.pack("!H", n)
        else:
            header.append(0x80 | 127)
            header += struct.pack("!Q", n)
        header += mask_key
        masked = bytes(b ^ mask_key[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(header + masked)

    def call(self, method: str, params: dict | None = None) -> dict:
        self._msg_id += 1
        mid = self._msg_id
        msg = json.dumps({"id": mid, "method": method, "params": params or {}}).encode("utf-8")
        self._send_frame(msg)
        while True:
            raw = self._read_frame()
            data = json.loads(raw)
            if data.get("id") == mid:
                if "error" in data:
                    raise RuntimeError(f"CDP {method} error: {data['error']}")
                return data.get("result", {})

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def find_browser_binary() -> str:
    candidates = [
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ]
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    raise RuntimeError("No local Chrome or Edge executable found for headless WebUI rendering.")


def pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ==============================================================================
# 5. Reusable Client-Side JS Helpers Injected into WebUI Pages
# ==============================================================================
JS_COMMON_HELPERS = r"""
window.__manualHelpers = {
  hideToasts() {
    document.querySelectorAll('.toast, .toast-container, #server-restart-notice').forEach(el => {
      el.style.display = 'none';
    });
  },

  populateSampleChat({ withVision = true, agentic = false } = {}) {
    const mode = agentic ? 'agentic' : 'chat';
    if (typeof setOperationalMode === 'function') {
      setOperationalMode(mode, true);
    }
    document.documentElement.setAttribute('data-operational-mode', mode);
    const btnChat = document.getElementById('mode-btn-chat');
    const btnAg = document.getElementById('mode-btn-agentic');
    if (btnChat && btnAg) {
      btnChat.classList.toggle('active', !agentic);
      btnAg.classList.toggle('active', agentic);
    }
    if (typeof LanCompanionUI !== 'undefined' && LanCompanionUI.isOpen) {
      LanCompanionUI.closeModal();
    }

    const mc = document.getElementById('messages-container');
    const ws = document.getElementById('welcome-screen');
    if (ws) ws.style.display = 'none';
    if (!mc) return;

    // Generate a crisp inline SVG diagram as an uploaded user attachment
    const roofSvg = `<svg xmlns="http://www.w3.org/2000/svg" width="440" height="220" viewBox="0 0 440 220">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#dbeafe"/><stop offset="100%" stop-color="#eff6ff"/></linearGradient>
      </defs>
      <rect width="440" height="220" rx="12" fill="url(#sky)"/>
      <circle cx="378" cy="44" r="22" fill="#f59e0b"/>
      <polygon points="50,125 220,46 390,125" fill="#334155"/>
      <rect x="78" y="125" width="284" height="75" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>
      <g transform="translate(124,72) skewX(-24)">
        <rect x="0" y="0" width="145" height="42" rx="3" fill="#1d4ed8" stroke="#93c5fd" stroke-width="1.5"/>
        <line x1="36" y1="0" x2="36" y2="42" stroke="#93c5fd" stroke-width="1"/>
        <line x1="72" y1="0" x2="72" y2="42" stroke="#93c5fd" stroke-width="1"/>
        <line x1="108" y1="0" x2="108" y2="42" stroke="#93c5fd" stroke-width="1"/>
        <line x1="0" y1="21" x2="145" y2="21" stroke="#93c5fd" stroke-width="1"/>
      </g>
      <rect x="292" y="142" width="48" height="46" rx="5" fill="#10b981"/>
      <text x="316" y="164" font-family="sans-serif" font-size="10" font-weight="700" fill="#fff" text-anchor="middle">10 kWh</text>
      <text x="316" y="177" font-family="sans-serif" font-size="9" fill="#ecfdf5" text-anchor="middle">LFP</text>
      <rect x="16" y="14" width="192" height="26" rx="6" fill="#0f172a" opacity="0.82"/>
      <text x="26" y="31" font-family="monospace" font-size="11" fill="#fff">quote_2026_84_roof_plan.png</text>
    </svg>`;
    const dataUrl = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(roofSvg)));

    mc.innerHTML = '';
    const imgObj = withVision ? { dataUrl, filename: 'quote_2026_84_roof_plan.png', filesize: '184 KB' } : null;
    if (typeof appendMessage === 'function') {
      appendMessage('user', 'Check this solar + 10 kWh LFP battery quote (€8,940 incl. 6% VAT) for our South-West roof in Brussels. Does the payback beat 6 years at €0.31/kWh?', imgObj, false);
      const aDiv = createMessageContainer('assistant');
      mc.appendChild(aDiv);
      const md = `### Rooftop Solar + 10 kWh LFP Battery ROI Breakdown

From your roof plan (**16× 400 Wp panels = 6.4 kWp**, ~215° SW tilt in Brussels) and Quote **#2026-84 (€8,940)**:

| Metric | Without Battery | With **10 kWh LFP Battery** | Impact |
| :--- | :---: | :---: | :--- |
| **Annual PV Yield** | \`6,190 kWh\` | \`6,190 kWh\` | Verified for Brussels irradiation |
| **Self-Consumption** | \`34%\` (\`2,105 kWh\`) | **\`72%\` (\`4,457 kWh\`)** | **+2,352 kWh** kept on-site |
| **Grid Import Saved** | \`€652 / yr\` | **\`€1,381 / yr\`** | At \`€0.31/kWh\` bi-directional tariff |
| **Grid Injection Credit** | \`€204 / yr\` | \`€86 / yr\` | At \`€0.05/kWh\` export rate |
| **Net Annual Benefit** | \`€856 / yr\` | **\`€1,467 / yr\`** | **Payback: \`6.09 yrs\`** (\`5.4 yrs\` w/ EV) |

**Verdict:** Yes — adding a daytime EV or heat-pump timer pushes self-consumption to **79%**, cutting full payback to **5.4 years** with 100% local privacy.`;
      const contentEl = aDiv.querySelector('.message-content') || aDiv;
      if (typeof renderMarkdownContent === 'function') {
        renderMarkdownContent(md, contentEl);
      } else {
        contentEl.innerHTML = md;
      }
      const footer = document.createElement('div');
      footer.style.cssText = 'margin-top:10px;padding-top:8px;border-top:1px solid var(--border-subtle,rgba(128,128,128,0.16));font-family:var(--font-mono,monospace);font-size:11px;color:var(--text-muted,#888);display:flex;gap:14px;flex-wrap:wrap;';
      footer.innerHTML = '<span>⚡ <b>80.1 tok/s</b> decode</span><span>•</span><span>TTFT <b>92 ms</b></span><span>•</span><span>Vision ViT: <b>38 ms</b></span><span>•</span><span>100% Local GPU (€0.00)</span>';
      contentEl.appendChild(footer);
    }
  },

  makeProceduralArtworkPngB64(kind = 'cyberpunk') {
    const c = document.createElement('canvas');
    c.width = 768; c.height = 540;
    const g = c.getContext('2d');
    if (kind === 'cyberpunk') {
      const sky = g.createLinearGradient(0, 0, 0, 540);
      sky.addColorStop(0, '#0b132b');
      sky.addColorStop(0.52, '#1d3557');
      sky.addColorStop(1, '#0f172a');
      g.fillStyle = sky; g.fillRect(0, 0, 768, 540);
      // Warm sunset glow over Brussels Grand-Place inspired glass conservatory
      const glow = g.createRadialGradient(384, 250, 20, 384, 250, 290);
      glow.addColorStop(0, 'rgba(251, 191, 36, 0.92)');
      glow.addColorStop(0.45, 'rgba(249, 115, 22, 0.38)');
      glow.addColorStop(1, 'rgba(29, 53, 87, 0)');
      g.fillStyle = glow; g.fillRect(0, 0, 768, 540);
      // Architectural arches & botanical conservatory silhouettes
      g.strokeStyle = 'rgba(226, 232, 240, 0.72)';
      g.lineWidth = 2.5;
      for (let i = 0; i < 7; i++) {
        const x = 114 + i * 90;
        g.beginPath();
        g.arc(x, 340, 45, Math.PI, 0);
        g.lineTo(x + 45, 455);
        g.moveTo(x - 45, 340);
        g.lineTo(x - 45, 455);
        g.stroke();
      }
      // Reflective cobblestone water foreground
      const water = g.createLinearGradient(0, 445, 0, 540);
      water.addColorStop(0, 'rgba(15, 23, 42, 0.85)');
      water.addColorStop(1, '#090d16');
      g.fillStyle = water; g.fillRect(0, 445, 768, 95);
      for (let y = 456; y < 532; y += 9) {
        g.fillStyle = `rgba(251, 191, 36, ${0.32 - (y - 456) * 0.003})`;
        g.fillRect(300 + Math.sin(y) * 18, y, 168 - (y - 456), 3);
      }
    } else {
      const bg = g.createLinearGradient(0, 0, 768, 540);
      bg.addColorStop(0, '#064e3b'); bg.addColorStop(1, '#0f172a');
      g.fillStyle = bg; g.fillRect(0, 0, 768, 540);
      for (let i = 0; i < 28; i++) {
        g.fillStyle = `rgba(52, 211, 153, ${0.12 + (i % 5) * 0.06})`;
        g.beginPath();
        g.arc((i * 97) % 740 + 20, (i * 67) % 480 + 30, 14 + (i % 4) * 12, 0, Math.PI * 2);
        g.fill();
      }
    }
    return c.toDataURL('image/png').split(',')[1];
  }
};
"""

SAMPLE_APP_HTML = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; font-family: 'Inter', system-ui, sans-serif; margin: 0; padding: 0; }
  body { background: #f8fafc; color: #0f172a; padding: 20px; }
  .hdr { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
  .hdr h2 { font-size: 17px; font-weight: 700; }
  .badge { background: #dcfce7; color: #15803d; padding: 4px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 600; }
  .cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 18px; }
  .card { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 14px; box-shadow: 0 2px 6px rgba(15,23,42,0.03); }
  .lbl { font-size: 11.5px; color: #64748b; }
  .val { font-size: 22px; font-weight: 700; color: #0f172a; margin-top: 4px; }
  .val.blue { color: #2563eb; }
  .val.green { color: #16a34a; }
  .panel { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 16px; }
  .row { display: flex; justify-content: space-between; font-size: 12.5px; margin-bottom: 6px; color: #334155; }
  input[type=range] { width: 100%; accent-color: #2563eb; margin-bottom: 12px; }
  .bars { display: flex; align-items: flex-end; gap: 10px; height: 150px; padding-top: 18px; border-top: 1px solid #f1f5f9; margin-top: 8px; }
  .bar-col { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 6px; height: 100%; justify-content: flex-end; }
  .bar { width: 100%; border-radius: 6px 6px 0 0; background: linear-gradient(180deg, #3b82f6, #1d4ed8); }
  .bar.sav { background: linear-gradient(180deg, #22c55e, #15803d); }
  .bl { font-size: 10.5px; color: #64748b; font-weight: 600; }
</style>
</head>
<body>
  <div class="hdr">
    <h2>☀️ Home Solar + 10 kWh LFP ROI Simulator</h2>
    <span class="badge">Live Interactive Sandbox</span>
  </div>
  <div class="cards">
    <div class="card"><div class="lbl">Self-Consumption</div><div class="val blue">76%</div></div>
    <div class="card"><div class="lbl">Annual Savings</div><div class="val green">€1,584 / yr</div></div>
    <div class="card"><div class="lbl">Full Payback</div><div class="val">5.4 Years</div></div>
  </div>
  <div class="panel">
    <div class="row"><span>Solar Array Size</span><strong>6.4 kWp (16 Panels)</strong></div>
    <input type="range" min="3" max="12" value="6">
    <div class="row"><span>Home LFP Battery Capacity</span><strong>10.0 kWh</strong></div>
    <input type="range" min="0" max="20" value="10">
    <div class="bars">
      <div class="bar-col"><div class="bar" style="height:34%"></div><span class="bl">Jan</span></div>
      <div class="bar-col"><div class="bar" style="height:52%"></div><span class="bl">Mar</span></div>
      <div class="bar-col"><div class="bar sav" style="height:86%"></div><span class="bl">May</span></div>
      <div class="bar-col"><div class="bar sav" style="height:96%"></div><span class="bl">Jul</span></div>
      <div class="bar-col"><div class="bar sav" style="height:74%"></div><span class="bl">Sep</span></div>
      <div class="bar-col"><div class="bar" style="height:40%"></div><span class="bl">Nov</span></div>
    </div>
  </div>
</body>
</html>"""


THREE_ROVER_CODE = r"""
const scene = new THREE.Scene();
const rover = new THREE.Group();
rover.name = "Solar_Rover_Assembly";

const chassisMat = new THREE.MeshStandardMaterial({ color: 0x3b82f6, metalness: 0.62, roughness: 0.28 });
const chassis = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.55, 1.45), chassisMat);
chassis.position.y = 0.72;
chassis.name = "Rover_Chassis_Body";
rover.add(chassis);

const deckMat = new THREE.MeshStandardMaterial({ color: 0x1e3a8a, metalness: 0.85, roughness: 0.18, emissive: 0x0b1d4d });
const solarDeck = new THREE.Mesh(new THREE.BoxGeometry(2.05, 0.08, 1.35), deckMat);
solarDeck.position.set(0, 1.05, 0);
solarDeck.name = "Photovoltaic_Top_Deck";
rover.add(solarDeck);

const mastMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, metalness: 0.75, roughness: 0.22 });
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 0.85, 24), mastMat);
mast.position.set(0.72, 1.45, 0);
mast.name = "LiDAR_Sensor_Mast";
rover.add(mast);

const headMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, metalness: 0.5, roughness: 0.25 });
const sensorHead = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.24, 0.44), headMat);
sensorHead.position.set(0.76, 1.9, 0);
sensorHead.name = "Stereo_Vision_Head";
rover.add(sensorHead);

const wheelMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.35, roughness: 0.68 });
const positions = [[-0.82, 0.36, 0.82], [0, 0.36, 0.82], [0.82, 0.36, 0.82], [-0.82, 0.36, -0.82], [0, 0.36, -0.82], [0.82, 0.36, -0.82]];
positions.forEach((p, idx) => {
  const w = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.24, 28), wheelMat);
  w.rotation.x = Math.PI / 2;
  w.position.set(p[0], p[1], p[2]);
  w.name = "Drive_Wheel_" + (idx + 1);
  rover.add(w);
});

scene.add(rover);
"""


# ==============================================================================
# 6. Complete Scene Manifest (Chapters 01 through 12)
# ==============================================================================
def build_scenes() -> list[dict]:
    app_html_json = json.dumps(SAMPLE_APP_HTML)
    rover_code_json = json.dumps(THREE_ROVER_CODE)

    return [
        # ---------------- CHAPTER 01: GETTING STARTED & 1-CLICK HUB ----------------
        {
            "id": "01_hub_categories",
            "page": "launcher",
            "query": "",
            "js": """
                selectCategory('all', false);
            """,
        },
        {
            "id": "01_hub_creative_preset",
            "page": "launcher",
            "query": "",
            "js": """
                selectCategory('creative', false);
            """,
        },
        {
            "id": "01_hub_advanced",
            "page": "launcher",
            "query": "",
            "js": """
                const adv = document.getElementById('advBody');
                if (adv && !adv.classList.contains('open')) toggleAdvanced();
                window.scrollTo(0, 390);
            """,
        },
        {
            "id": "01_hub_gpu_topology",
            "page": "launcher",
            "query": "&multigpu=1",
            "js": """
                const m = document.getElementById('gpuPickMenu');
                if (m) m.classList.add('open');
            """,
        },

        # ---------------- CHAPTER 02: PRIVATE CHAT, VISION & MODEL SWITCHER ----------------
        {
            "id": "02_chat_overview",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: true, agentic: false });
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "02_model_switcher",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: true, agentic: false });
                if (typeof fetchSwarmStatus === 'function') await fetchSwarmStatus();
                const dd = document.getElementById('model-dropdown');
                if (dd) dd.classList.remove('hidden');
                const swSec = document.getElementById('swarm-dropdown-section');
                if (swSec) swSec.classList.remove('hidden');
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 03: 0 MB EXTRA-VRAM MULTITASKING ----------------
        {
            "id": "03_side_question",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: true, agentic: true });
                if (typeof toggleSideQuestionDrawer === 'function') toggleSideQuestionDrawer(true);
                const sqBox = document.getElementById('side-question-messages');
                if (sqBox) {
                    sqBox.innerHTML = `
                      <div style="display:flex;flex-direction:column;gap:8px;padding:4px 2px;font-size:12.5px;">
                        <div style="align-self:flex-end;background:var(--accent-primary,#2563eb);color:#fff;padding:7px 11px;border-radius:10px 10px 2px 10px;max-width:84%;">
                          Quick check while you code: in Brussels 2026, is VAT 6% on home batteries if the house is over 10 years old?
                        </div>
                        <div style="align-self:flex-start;background:var(--bg-elevated,rgba(128,128,128,0.1));border:1px solid var(--border-subtle,rgba(128,128,128,0.2));padding:8px 12px;border-radius:10px 10px 10px 2px;max-width:90%;line-height:1.5;">
                          <b>Yes — 6% reduced Belgian VAT</b> applies to solar panels and co-installed hybrid LFP storage on private dwellings older than 10 years (vs. 21% on newer builds).
                          <div style="margin-top:5px;font-family:var(--font-mono,monospace);font-size:10.5px;opacity:0.75;">⚡ Answered concurrently via Host-RAM KV Time-Slicing • 0 MiB extra GPU VRAM</div>
                        </div>
                      </div>`;
                }
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 04: SELF-HEALING LIVE APPS, CODE IDE & CONSOLE ----------------
        {
            "id": "04_live_preview_autofix",
            "page": "webui",
            "js": f"""
                __manualHelpers.populateSampleChat({{ withVision: false, agentic: true }});
                openPreviewPanel();
                switchPreviewTab('tab-preview');
                const html = {app_html_json};
                if (typeof loadHtmlIntoPreview === 'function') {{
                    loadHtmlIntoPreview(html, true);
                }} else {{
                    renderPreviewIframe(html);
                }}
                addConsoleLog('error', "Uncaught TypeError: Cannot read properties of null (reading 'inverterEfficiency') at recalculatePayback (index.html:42:18)", '16:42:09', {{ lineno: 42, colno: 18 }});
                const qb = document.getElementById('preview-error-quickbar');
                if (qb) qb.classList.remove('hidden');
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "04_code_editor_ide",
            "page": "webui",
            "js": f"""
                __manualHelpers.populateSampleChat({{ withVision: false, agentic: true }});
                openPreviewPanel();
                const html = {app_html_json};
                if (typeof loadHtmlIntoPreview === 'function') loadHtmlIntoPreview(html, true);
                switchPreviewTab('tab-code');
                if (typeof openEditorSearchBar === 'function') openEditorSearchBar(true);
                const fi = document.getElementById('editor-find-input');
                const ri = document.getElementById('editor-replace-input');
                if (fi) {{ fi.value = 'Payback'; fi.dispatchEvent(new Event('input')); }}
                if (ri) ri.value = 'Net Payback';
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "04_console_analyzer",
            "page": "webui",
            "js": f"""
                __manualHelpers.populateSampleChat({{ withVision: false, agentic: true }});
                openPreviewPanel();
                if (typeof clearConsoleLogs === 'function') clearConsoleLogs();
                addConsoleLog('info', '[Sandbox] Mounted Solar ROI Simulator (6.4 kWp + 10 kWh LFP)', '16:42:07');
                addConsoleLog('warn', '[Chart] Winter irradiation fallback profile applied for December', '16:42:08', {{ lineno: 28, colno: 9 }});
                addConsoleLog('error', "Uncaught TypeError: Cannot read properties of null (reading 'inverterEfficiency') at recalculatePayback (index.html:42:18)", '16:42:09', {{ lineno: 42, colno: 18, stack: "TypeError: Cannot read properties of null (reading 'inverterEfficiency')\\n    at recalculatePayback (index.html:42:18)\\n    at HTMLInputElement.oninput (index.html:64:7)" }});
                switchPreviewTab('tab-console');
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 05: INTERACTIVE 3D STUDIO ----------------
        {
            "id": "05_3d_studio_inspector",
            "page": "webui",
            "wait_ms": 900,
            "js": f"""
                __manualHelpers.populateSampleChat({{ withVision: false, agentic: true }});
                openPreviewPanel();
                switchPreviewTab('tab-3d');
                if (typeof ThreeStudio !== 'undefined') {{
                    ThreeStudio.init();
                    ThreeStudio.loadModelCode({rover_code_json});
                    if (ThreeStudio.camera) {{
                        ThreeStudio.camera.position.set(3.4, 2.35, 3.6);
                        ThreeStudio.camera.lookAt(0, 0.85, 0);
                    }}
                    if (ThreeStudio.modelGroup && ThreeStudio.modelGroup.children[0]) {{
                        const root = ThreeStudio.modelGroup.children[0];
                        const target = root.children && root.children[0] ? root.children[0] : root;
                        if (typeof ThreeStudio.selectObject === 'function') ThreeStudio.selectObject(target);
                    }}
                    if (ThreeStudio.renderer && ThreeStudio.scene && ThreeStudio.camera) {{
                        ThreeStudio.renderer.render(ThreeStudio.scene, ThreeStudio.camera);
                    }}
                }}
                const drw = document.getElementById('three-inspector-drawer');
                if (drw) drw.classList.remove('collapsed', 'hidden');
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 06: NATIVE GPU CREATIVE STUDIO ----------------
        {
            "id": "06_creative_image",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: false });
                openCreativeStudio('text_to_image');
                const art1 = __manualHelpers.makeProceduralArtworkPngB64('cyberpunk');
                const art2 = __manualHelpers.makeProceduralArtworkPngB64('forest');
                const promptEl = document.getElementById('cs-prompt');
                if (promptEl) promptEl.value = 'Golden-hour Art Nouveau glass conservatory in Brussels Botanical Garden, warm volumetric sunbeams, wet cobblestone reflections, 8k architectural photography';
                CreativeStudio.gallery = [];
                CreativeStudio.loadMediaResult({
                    media_type: 'image/png',
                    workflow: 'text_to_image',
                    model: 'flux-schnell',
                    prompt: 'Bioluminescent emerald forest canopy',
                    width: 1024, height: 1024, steps: 4, elapsed_sec: 2.6,
                    data_b64: art2
                }, true);
                CreativeStudio.loadMediaResult({
                    media_type: 'image/png',
                    workflow: 'text_to_image',
                    model: 'flux-schnell',
                    prompt: 'Golden-hour Art Nouveau glass conservatory in Brussels',
                    width: 1024, height: 1024, steps: 4, elapsed_sec: 2.8,
                    data_b64: art1
                }, true);
                const metaEl = document.getElementById('cs-output-meta');
                if (metaEl) metaEl.textContent = 'FLUX.1-schnell 12B • 1024×1024 • 4 steps • 2.84 s • LLM VRAM Auto-Swapped (0 OOM)';
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "06_creative_packs_video",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: false });
                openCreativeStudio('text_or_image_to_video');
                await CreativeStudio.refreshCatalogStatus(false);
                const drw = document.getElementById('cs-packs-drawer');
                if (drw) drw.style.display = 'block';
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "06_creative_storyboard_voice",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: false });
                openCreativeStudio('audiovisual_storyboard');
                const drw = document.getElementById('cs-packs-drawer');
                if (drw) drw.style.display = 'none';
                const pEl = document.getElementById('cs-prompt');
                if (pEl) pEl.value = '3-shot mini-documentary explaining how home solar panels store daytime sunlight in an LFP battery and power the house silently at night, warm narrator voiceover + ambient piano score';
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 07: YOUTUBE PLAYLISTS & TRANSPORT DOCK ----------------
        {
            "id": "07_playlists_studio",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: false });
                openPlaylistsPanel('favourites');
                if (typeof MinniePlaylists !== 'undefined') {
                    await MinniePlaylists.refreshFromServer();
                    const dock = document.getElementById('sidebar-now-playing');
                    if (dock) dock.classList.remove('hidden');
                    const tTitle = document.getElementById('snp-track-title');
                    const tSub = document.getElementById('snp-track-sub');
                    const pChip = document.getElementById('snp-playlist-label');
                    if (tTitle) tTitle.textContent = 'synthwave radio — chill synth / retro beats';
                    if (tSub) tSub.textContent = 'Lofi Girl Synthwave • Favourites (2 / 3)';
                    if (pChip) pChip.textContent = 'Favourites';
                }
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 08: AUTHENTICATED BROWSER ASSISTANT ----------------
        {
            "id": "08_browser_takeover",
            "page": "webui",
            "wait_ms": 650,
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openPreviewPanel();
                switchPreviewTab('tab-browser');
                const emptyOv = document.getElementById('agb-empty-overlay');
                if (emptyOv) emptyOv.style.display = 'none';
                const urlInp = document.getElementById('agb-url-input');
                if (urlInp) urlInp.value = 'https://mijn.fluvius.be/energy-portal/2026';
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "08_inline_chat_approval_and_recorder",
            "page": "webui",
            "wait_ms": 550,
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: false });
                closePreviewPanel();
                const msgs = document.getElementById('messages-container');
                if (msgs) {
                    msgs.innerHTML = '';
                    const uDiv = document.createElement('div');
                    uDiv.className = 'message user';
                    uDiv.innerHTML = '<div class="msg-content"><div class="main-content-text">Record a quick demo video of our work and prepare a LinkedIn announcement post for MinnieMoe!</div></div>';
                    msgs.appendChild(uDiv);

                    const aDiv = document.createElement('div');
                    aDiv.className = 'message assistant';
                    aDiv.innerHTML = '<div class="msg-content"><div class="main-content-text"><p>I saved our session video and staged your LinkedIn post right below — review, edit inline, or share in one click:</p></div></div>';
                    msgs.appendChild(aDiv);

                    if (typeof MinnieInlineUX !== 'undefined') {
                        MinnieInlineUX.mountApprovalCard(aDiv, {
                            id: 'act_demo_linkedin_01',
                            provider: 'browser_session',
                            action_type: 'browser_submit',
                            target_url: 'https://www.linkedin.com/feed/',
                            title: 'Feed | LinkedIn',
                            content: '🚀 MinnieMoe is now available free for Windows, Apple Silicon Mac & Linux!\\n\\n100% local MoE chat, Creative Studio, 3D Workbench & authenticated browser automation in one pure C++17 binary — €0.00/month at minniemoe.ai.',
                            browser_meta: { button_label: 'Post' }
                        }, { suppressAutoResume: true });

                        const vCard = MinnieInlineUX.mountRecordedVideoCard(aDiv, {
                            file_name: 'minnie_rec_20261231_demo.mp4',
                            duration_sec: 28.4,
                            width: 1920,
                            height: 1080,
                            size_bytes: 6480000
                        });
                        if (vCard) {
                            const vidEl = vCard.querySelector('video');
                            if (vidEl) {
                                const cv = document.createElement('canvas');
                                cv.width = 960; cv.height = 360;
                                const ctx = cv.getContext('2d');
                                const g = ctx.createLinearGradient(0, 0, 960, 360);
                                g.addColorStop(0, '#111827'); g.addColorStop(1, '#1e293b');
                                ctx.fillStyle = g; ctx.fillRect(0, 0, 960, 360);
                                ctx.fillStyle = 'rgba(59,130,246,0.18)';
                                ctx.fillRect(36, 34, 410, 292);
                                ctx.fillStyle = 'rgba(16,185,129,0.16)';
                                ctx.fillRect(468, 34, 456, 292);
                                ctx.fillStyle = '#e5e7eb'; ctx.font = '600 18px Inter, sans-serif';
                                ctx.fillText('Minnie Session Walkthrough · 1080p MP4 (00:28)', 56, 76);
                                ctx.fillStyle = '#94a3b8'; ctx.font = '14px Inter, sans-serif';
                                ctx.fillText('Chat Mode  →  Live 3D & App Studio  →  1-Click LinkedIn Post', 56, 108);
                                ctx.fillStyle = '#34d399'; ctx.font = '600 15px monospace';
                                ctx.fillText('● REC  1920×1080 H.264  •  100% Local GPU', 492, 76);
                                vidEl.removeAttribute('src');
                                vidEl.poster = cv.toDataURL('image/jpeg', 0.9);
                                vidEl.style.height = '210px';
                                vidEl.style.objectFit = 'cover';
                            }
                        }
                    }
                    msgs.scrollTop = msgs.scrollHeight;
                }
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 09: AGENT STUDIO (ALL 7 SUB-SYSTEMS) ----------------
        {
            "id": "09_agents_gallery",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openAgentStudioPanel('agents-pane-gallery');
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "09_agent_designer_modal",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openAgentStudioPanel('agents-pane-gallery');
                if (typeof AgentPlatform !== 'undefined' && typeof AgentPlatform.openAgentDesigner === 'function') {
                    AgentPlatform.openAgentDesigner('agt_code_verifier');
                }
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "09_agents_dag_graph",
            "page": "webui",
            "wait_ms": 500,
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openAgentStudioPanel('agents-pane-graph');
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "09_agents_scheduler",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openAgentStudioPanel('agents-pane-scheduler');
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "09_agents_hub",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openAgentStudioPanel('agents-pane-hub');
                if (typeof AgentPlatform !== 'undefined' && typeof AgentPlatform.fetchHubCatalog === 'function') {
                    await AgentPlatform.fetchHubCatalog(false);
                }
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "09_agents_approval_queue",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openAgentStudioPanel('agents-pane-oauth');
                setTimeout(() => {
                    const firstSummary = document.querySelector('#oauth-queue-list .ag-queue-summary');
                    if (firstSummary) firstSummary.click();
                }, 80);
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "09_agents_memory",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openAgentStudioPanel('agents-pane-memory');
                const sInp = document.getElementById('ag-mem-search-input');
                if (sInp) {
                    sInp.value = 'LFP battery payback';
                    const sBtn = document.querySelector('[onclick*="searchEpisodicMemory"]');
                    if (sBtn) sBtn.click();
                }
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "09_agents_mobile_gateway",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openAgentStudioPanel('agents-pane-gateway');
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 10: LAN SWARM, PIPELINE & ANDROID COMPANION ----------------
        {
            "id": "10_swarm_overview",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openPreviewPanel();
                switchPreviewTab('tab-swarm');
                const r = await fetch('/api/swarm/status_pipeline');
                const d = await r.json();
                if (typeof renderSwarmStatusUI === 'function') renderSwarmStatusUI(d);
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "10_swarm_pipeline_modal",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openPreviewPanel();
                switchPreviewTab('tab-swarm');
                const r = await fetch('/api/swarm/status');
                const d = await r.json();
                if (typeof renderSwarmStatusUI === 'function') renderSwarmStatusUI(d);
                if (typeof openSwarmPipelineComposerModal === 'function') await openSwarmPipelineComposerModal();
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "10_android_companion",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: false });
                if (typeof LanCompanionUI !== 'undefined') {
                    if (LanCompanionUI.pollTimer) { clearInterval(LanCompanionUI.pollTimer); LanCompanionUI.pollTimer = null; }
                    const demoRes = await fetch('/v1/lan/pair/pending_demo');
                    const demoData = await demoRes.json();
                    LanCompanionUI.statusData = demoData;
                    const modal = document.getElementById('lan-companion-modal');
                    if (modal) modal.classList.remove('hidden');
                    LanCompanionUI.isOpen = true;
                    LanCompanionUI.renderModal(demoData);
                }
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 11: SERVER QUEUES, KV CACHE & MOE EXPERTS ----------------
        {
            "id": "11_server_queues",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openServerPanel('server-subtab-status');
                if (typeof fetchServerStatus === 'function') await fetchServerStatus();
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "11_server_kv_cache",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openServerPanel('server-subtab-kv');
                if (typeof fetchKvCacheStatus === 'function') await fetchKvCacheStatus();
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "11_server_moe_experts",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openServerPanel('server-subtab-experts');
                const btnExp = document.getElementById('server-subtab-btn-experts');
                if (btnExp) btnExp.style.display = '';
                if (typeof renderExpertProfileUI === 'function') {
                    const res = await fetch('/v1/experts/profile');
                    const data = await res.json();
                    renderExpertProfileUI(data);
                }
                __manualHelpers.hideToasts();
            """,
        },

        # ---------------- CHAPTER 12: SETTINGS, SEARCH, HYBRID CLOUD & MCP ----------------
        {
            "id": "12_settings_general",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: false });
                openSettingsPanel('settings-tab-general');
                if (typeof toggleHybridCloudCard === 'function') toggleHybridCloudCard(true);
                const zdbPanel = document.getElementById('zdb-options-panel');
                if (zdbPanel) zdbPanel.style.display = 'block';
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "12_settings_agentic_mcp",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openSettingsPanel('settings-tab-agentic');
                if (typeof fetchMCPServers === 'function') await fetchMCPServers();
                const pane = document.getElementById('settings-panel');
                if (pane) pane.scrollTop = 520;
                const tabPane = document.getElementById('tab-settings');
                if (tabPane) tabPane.scrollTop = 520;
                __manualHelpers.hideToasts();
            """,
        },
        {
            "id": "12_mcp_registry_modal",
            "page": "webui",
            "js": """
                __manualHelpers.populateSampleChat({ withVision: false, agentic: true });
                openSettingsPanel('settings-tab-agentic');
                if (typeof openSearchMCPServerModal === 'function') {
                    openSearchMCPServerModal('sqlite');
                }
                __manualHelpers.hideToasts();
            """,
        },
    ]


# ==============================================================================
# 7. Main Capture Orchestrator
# ==============================================================================
def render_all_scenes(dev_repo: Path, out_dir: Path, only_ids: set[str] | None = None):
    out_dir.mkdir(parents=True, exist_ok=True)
    mock_state = MockState()

    http_port = pick_free_port()
    server = ThreadingHTTPServer(("127.0.0.1", http_port), make_handler(dev_repo, mock_state))
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()
    base_url = f"http://127.0.0.1:{http_port}"

    browser_bin = find_browser_binary()
    cdp_port = pick_free_port()
    profile_dir = tempfile.mkdtemp(prefix="minnie_manual_cdp_")

    cmd = [
        browser_bin,
        "--headless=new",
        f"--remote-debugging-port={cdp_port}",
        f"--user-data-dir={profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-background-networking",
        "--disable-sync",
        "--disable-extensions",
        "--mute-audio",
        "--enable-webgl",
        "--ignore-gpu-blocklist",
        "--window-size=1440,900",
        "about:blank",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        # Wait for CDP /json/list endpoint
        ws_url = None
        for _ in range(60):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json/list", timeout=1.0) as r:
                    targets = json.loads(r.read().decode("utf-8"))
                    for t in targets:
                        if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                            ws_url = t["webSocketDebuggerUrl"]
                            break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.15)
        if not ws_url:
            raise RuntimeError("Timed out waiting for headless Chrome CDP target.")

        cdp = SimpleCDPClient(ws_url)
        cdp.call("Page.enable")
        cdp.call("Runtime.enable")

        # Step A: Pre-render the realistic logged-in Browser Canvas frame to JPEG
        cdp.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": 1120, "height": 680, "deviceScaleFactor": 1.5, "mobile": False},
        )
        cdp.call("Page.navigate", {"url": f"{base_url}/__browser_mockup.html"})
        time.sleep(0.45)
        shot = cdp.call("Page.captureScreenshot", {"format": "jpeg", "quality": 88})
        mock_state.browser_jpeg_b64 = shot["data"]

        # Step B: Set 1440x900 @ 2x Retina DPR for all Manual Screenshots
        cdp.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": 1440, "height": 900, "deviceScaleFactor": 2, "mobile": False},
        )

        scenes = build_scenes()
        if only_ids:
            scenes = [s for s in scenes if s["id"] in only_ids]

        total = len(scenes) * 2
        done = 0
        for scene in scenes:
            sid = scene["id"]
            for theme in ("light", "dark"):
                done += 1
                cdp.call(
                    "Emulation.setEmulatedMedia",
                    {"features": [{"name": "prefers-color-scheme", "value": theme}]},
                )
                if scene["page"] == "launcher":
                    extra_q = scene.get("query", "")
                    url = f"{base_url}/__launcher_hub.html?theme={theme}{extra_q}"
                else:
                    url = f"{base_url}/index.html?theme={theme}"

                cdp.call("Page.navigate", {"url": url})
                # Wait until document.readyState === 'complete' and fonts ready
                for _ in range(50):
                    res = cdp.call(
                        "Runtime.evaluate",
                        {
                            "expression": "document.readyState === 'complete' && (!document.fonts || document.fonts.status === 'loaded')",
                            "returnByValue": True,
                        },
                    )
                    if res.get("result", {}).get("value") is True:
                        break
                    time.sleep(0.08)

                time.sleep(0.32)

                # Inject common helpers + execute scene setup script
                setup_expr = (
                    "(async () => {\n"
                    + JS_COMMON_HELPERS
                    + "\n"
                    + f"document.documentElement.setAttribute('data-theme', '{theme}');\n"
                    + f"try {{ localStorage.setItem('moecher_ui_theme', '{theme}'); }} catch(_) {{}}\n"
                    + scene["js"]
                    + "\nawait new Promise(r => setTimeout(r, "
                    + str(scene.get("wait_ms", 320))
                    + "));\n"
                    + "return 'ok';\n})()"
                )
                eval_res = cdp.call(
                    "Runtime.evaluate",
                    {"expression": setup_expr, "awaitPromise": True, "returnByValue": True},
                )
                if "exceptionDetails" in eval_res:
                    print(f"  [WARN] JS exception in {sid} ({theme}): {eval_res['exceptionDetails']}", file=sys.stderr)

                img_res = cdp.call(
                    "Page.captureScreenshot",
                    {"format": "webp", "quality": 88, "captureBeyondViewport": False},
                )
                raw_webp = base64.b64decode(img_res["data"])
                out_file = out_dir / f"{sid}.{theme}.webp"
                out_file.write_bytes(raw_webp)
                print(f"[{done:02d}/{total:02d}] Rendered {out_file.name} ({len(raw_webp) // 1024} KB)")

        cdp.close()
    finally:
        server.shutdown()
        proc.terminate()
        try:
            proc.wait(timeout=4)
        except Exception:
            proc.kill()
        shutil.rmtree(profile_dir, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Render Minnie WebUI & Launcher screenshots in Light & Dark themes.")
    ap.add_argument("--dev-repo", type=Path, default=DEFAULT_DEV_REPO, help="Path to MinnieTheMoEcher-DEV repo")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output folder for .webp screenshots")
    ap.add_argument("--only", nargs="*", help="Optional subset of scene IDs to render")
    args = ap.parse_args()

    if not (args.dev_repo / "web" / "index.html").is_file():
        sys.exit(f"Error: Could not find Minnie WebUI at {args.dev_repo / 'web' / 'index.html'}")

    only_set = set(args.only) if args.only else None
    t0 = time.time()
    render_all_scenes(args.dev_repo, args.out_dir, only_set)
    print(f"Done in {time.time() - t0:.1f}s -> {args.out_dir}")


if __name__ == "__main__":
    main()
