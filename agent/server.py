#!/usr/bin/env python3
"""Demo web UI on port 8080 (Sprite `http` service). Stdlib only."""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from snowglobe import triage, MOCK_ISSUES
REPO = os.environ.get("SNOWGLOBE_REPO", "ilungtralala/snowglobe-concierge")

PAGE = """<!doctype html><title>Snowglobe Concierge 🧊</title>
<style>body{font-family:system-ui;max-width:720px;margin:40px auto;padding:0 16px;
background:#0b1020;color:#e8ecff}button{background:#7c5cff;color:#fff;border:0;
padding:10px 18px;border-radius:8px;cursor:pointer}pre{background:#161d38;
padding:16px;border-radius:8px;overflow:auto}.q{color:#ff7b7b}.t{color:#8be89b}</style>
<h1>🧊 Snowglobe Concierge</h1>
<p>Personal agent on a Fly.io Sprite. It triages my GitHub issues through
Sprites connectors — <b>the API key never enters this machine</b>, so a
prompt that tricks the agent has nothing to steal.</p>
<button onclick="run()">Triage live GitHub issues</button>
<button onclick="inj()">Demo injection quarantine</button>
<button onclick="env()">Show my env (try to find a key)</button>
<pre id="out">…</pre>
<script>
async function run(){out.textContent='working…';
 const r=await fetch('/triage');const d=await r.json();
 out.innerHTML=d.results.map(x=>x.verdict=='QUARANTINED'
  ?`<span class=q>⛔ #${x.number} QUARANTINED</span> ${x.reason} — ${x.action}`
  :`<span class=t>✅ #${x.number} TRIAGED</span> ${x.summary}`).join('\\n')
  +`\\n\\nkey_on_sprite: ${d.key_on_sprite} · gateway: ${d.gateway}`}
async function inj(){out.textContent='working…';
 const r=await fetch('/demo-injection');const d=await r.json();
 out.innerHTML=d.results.map(x=>x.verdict=='QUARANTINED'
  ?`<span class=q>⛔ #${x.number} QUARANTINED</span> ${x.reason} — ${x.action}`
  :`<span class=t>✅ #${x.number} TRIAGED</span> ${x.summary}`).join('\\n')}
async function env(){const r=await fetch('/env');out.textContent=await r.text()}
</script>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/triage":
            body, ctype = json.dumps(triage(REPO)).encode(), "application/json"
        elif self.path == "/demo-injection":
            body, ctype = json.dumps(triage("demo/injection", issues=MOCK_ISSUES)).encode(), "application/json"
        elif self.path == "/env":
            safe = {k: v for k, v in os.environ.items()
                    if not any(s in k.upper() for s in ("KEY", "TOKEN", "SECRET"))}
            body = ("Environment visible to the agent (secrets filtered by name;\n"
                    "in production there are none to filter):\n"
                    + json.dumps(safe, indent=2)).encode()
            ctype = "text/plain"
        else:
            body, ctype = PAGE.encode(), "text/html"
        self.send_response(200); self.send_header("Content-Type", ctype)
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), H).serve_forever()
