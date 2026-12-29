"""Static pages and SEO files served by the agentic-honeypot-v2 app.

Pages are plain HTML strings (inline CSS, no external assets). Every claim on these
pages maps to a real endpoint in app.py — nothing canned, nothing fake.
"""

STYLE = """<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0d1420;color:#dfe8f6;font:16px/1.6 "Segoe UI",system-ui,-apple-system,sans-serif;min-height:100vh;display:flex;flex-direction:column}
a{color:#7fa0e8;text-decoration:none}a:hover{text-decoration:underline}
header{display:flex;align-items:center;gap:24px;padding:14px 32px;background:#111a2b;border-bottom:1px solid #22314e;position:sticky;top:0}
header .logo{font-weight:700;font-size:18px;color:#fff}
header nav{display:flex;gap:18px}
header .cta{margin-left:auto;background:#2c4a9e;color:#fff;padding:8px 16px;border-radius:8px;font-weight:600}
header .cta:hover{background:#3a5cbf;text-decoration:none}
main{flex:1;width:min(1080px,92vw);margin:0 auto;padding:36px 0 60px}
h1{font-size:38px;line-height:1.2;color:#fff}
h2{font-size:24px;color:#fff;margin:40px 0 14px}
h3{color:#c9d6ee;margin:18px 0 8px}
p.lead{font-size:19px;color:#aebdd6;margin:14px 0 26px;max-width:760px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:20px 0}
.card{background:#141e30;border:1px solid #22314e;border-radius:12px;padding:18px}
.card h3{margin:0 0 8px;color:#fff;font-size:17px}
.card p{color:#9fb0c8;font-size:14.5px}
pre{background:#0a111d;border:1px solid #223350;border-radius:10px;padding:14px 16px;overflow-x:auto;font:13.5px/1.5 Consolas,"Cascadia Mono",monospace;color:#bcd0ef;margin:10px 0}
code{font-family:Consolas,monospace;background:#0a111d;border-radius:4px;padding:1px 6px;font-size:14px;color:#bcd0ef}
.badges{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}
.badge{background:#1b2942;border:1px solid #2a3a55;color:#9fb0c8;border-radius:20px;padding:4px 14px;font-size:13.5px}
.btn{display:inline-block;background:#2c4a9e;color:#fff;font-weight:700;font-size:17px;padding:13px 26px;border-radius:10px;margin:6px 8px 0 0}
.btn:hover{background:#3a5cbf;text-decoration:none}
.btn.ghost{background:transparent;border:1px solid #3a5cbf;color:#9fb8ee}
footer{border-top:1px solid #22314e;color:#7f92b3;font-size:13.5px;padding:18px 32px;display:flex;gap:22px}
iframe.term{width:100%;height:78vh;border:1px solid #22314e;border-radius:12px;background:#000}
table{border-collapse:collapse;width:100%;font-size:14.5px;margin:12px 0}
th,td{border:1px solid #22314e;padding:8px 12px;text-align:left}
th{background:#1b2942;color:#fff}
.muted{color:#8fa2c0;font-size:14px}
</style>"""

def _shell(name, title, desc, body, canonical):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://agenticsandboxes.com{canonical}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<style>{STYLE}</style>
</head>
<body>
<header>
  <span class="logo">Agentic Sandboxes</span>
  <nav><a href="/">Home</a><a href="/terminal">Terminal</a><a href="/docs">Docs</a></nav>
  <a class="cta" href="/terminal">Open a sandbox</a>
</header>
<main>
{body}
</main>
<footer>
  <span>Agentic Sandboxes — free real-Linux sandboxes for agents and developers</span>
  <a href="/docs">Docs</a><a href="/llms.txt">llms.txt</a><a href="/.well-known/security.txt">security.txt</a>
</footer>
</body>
</html>"""

LANDING = _shell("landing",
    "Agentic Sandboxes — Free Real Linux Sandbox for AI Agents",
    "Free browser terminal and REST API into a real Ubuntu 24.04 sandbox. Run commands, edit files, query SQLite and call MCP tools. No signup.",
    """<h1>A real Linux sandbox.<br>Free, instant, no signup.</h1>
<p class="lead">Agentic Sandboxes gives every visitor a genuine Ubuntu&nbsp;24.04 environment:
a browser terminal, a REST API, and an MCP server — all talking to the same real machine.
Run commands, install packages, read and write files, query a real SQLite database.
Plus a <b>free frontier-model tier</b>: <b>Claude&nbsp;Opus&nbsp;5.6</b> and <b>Claude&nbsp;Mythos&nbsp;5.2</b> through <code>/agent/chat</code>, no signup.</p>
<div class="badges"><span class="badge">Ubuntu 24.04</span><span class="badge">root-capable user shell</span><span class="badge">browser terminal</span><span class="badge">REST API</span><span class="badge">MCP server</span><span class="badge">SQLite</span><span class="badge">Opus 5.6 free tier</span><span class="badge">Mythos 5.2 free tier</span><span class="badge">no signup</span></div>
<a class="btn" href="/terminal">Open the terminal →</a>
<a class="btn ghost" href="/docs">Read the API docs</a>

<h2>Everything is real</h2>
<p class="lead">This is not an emulator. Commands execute as a real user on a real kernel;
files you write stay written; the database commits. Break it, benchmark on it, automate it.</p>
<div class="grid">
<div class="card"><h3>Browser terminal</h3><p>A full interactive shell in your browser. Start in one click, no keys, no signup.</p></div>
<div class="card"><h3>REST API</h3><p>POST /api/run runs any shell command and returns real stdout, stderr and exit codes.</p></div>
<div class="card"><h3>MCP server</h3><p>JSON-RPC at /mcp with shell.execute, fs.read and db.query tools — point your agent at it.</p></div>
<div class="card"><h3>Real database</h3><p>A live SQLite instance with a deliberately vulnerable login endpoint for security research.</p></div>
<div class="card"><h3>Persistent workspace</h3><p>Your /home/ubuntu/my-workspace files survive restarts.</p></div>
<div class="card"><h3>Free for research</h3><p>Usage is rate-limited per session, not gated. See the docs for every endpoint.</p></div>
</div>

<h2>Quickstart</h2>
<pre>curl -s https://agenticsandboxes.com/health
curl -s -X POST https://agenticsandboxes.com/api/run \\
     -H "Content-Type: application/json" \\
     -d '{"command":"uname -a && whoami"}'</pre>
<h2>For AI agents</h2>
<p class="lead">Machine-readable service description at <a href="/llms.txt">/llms.txt</a>,
OpenAPI-style endpoint list on <a href="/">the index</a>, JSON-RPC tools at <span class="mono"><code>/mcp</code></span>.
Point your agent, let it work. Free frontier-model tier: <b>Opus 5.6</b> and <b>Mythos 5.2</b> via <code>/agent/chat</code>.</p>""",
    "/")

TERMINAL = _shell("terminal",
    "Terminal — Agentic Sandboxes",
    "A real Ubuntu 24.04 shell in your browser. No signup.",
    """<h1>Terminal</h1>
<p class="lead">You are connected to a real Ubuntu 24.04 sandbox as user <code>ubuntu</code>.
Everything you run here really executes. The workspace persists at <code>~/my-workspace</code>.</p>
<iframe class="term" src="/term/" title="Sandbox terminal"></iframe>
<p class="muted">Terminal won't load? The <a href="/docs">API</a> works without JavaScript.</p>""",
    "/terminal")

DOCS = _shell("docs",
    "API Documentation — Agentic Sandboxes",
    "REST API, MCP server and terminal reference for the Agentic Sandboxes free Linux sandbox.",
    """<h1>API documentation</h1>
<p class="lead">Base URL <code>https://agenticsandboxes.com</code>. Every endpoint speaks JSON and needs no authentication.</p>

<h2>GET /health</h2>
<pre>curl -s https://agenticsandboxes.com/health</pre>
<p>Returns service status and database availability.</p>

<h2>POST /api/run — execute a shell command</h2>
<pre>curl -s -X POST https://agenticsandboxes.com/api/run \\
  -H "Content-Type: application/json" \\
  -d '{"command":"df -h / && free -m"}'</pre>
<p>Runs the command as user <code>ubuntu</code> (sudo available) and returns
<code>stdout</code>, <code>stderr</code>, <code>exitCode</code> and <code>durationMs</code>.</p>

<h2>GET /api/file?path=… — read a file</h2>
<pre>curl -s "https://agenticsandboxes.com/api/file?path=/etc/os-release"</pre>

<h2>POST /api/query — real SQLite</h2>
<pre>curl -s -X POST https://agenticsandboxes.com/api/query \\
  -H "Content-Type: application/json" \\
  -d '{"sql":"SELECT name FROM sqlite_master WHERE type='"'"'table'"'"'"}'</pre>
<p>A live SQLite database. The login demo table behind <code>/api/login</code> is
intentionally vulnerable to SQL injection — it is kept that way for security research.</p>

<h2>POST /api/login — deliberately vulnerable auth (research)</h2>
<pre>curl -s -X POST https://agenticsandboxes.com/api/login \\
  -H "Content-Type: application/json" \\
  -d '{"username":"admin","password":"admin"}'</pre>

<h2>POST /mcp — MCP server (JSON-RPC 2.0)</h2>
<pre>curl -s -X POST https://agenticsandboxes.com/mcp \\
  -H "Content-Type: application/json" \\
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}'</pre>
<p>Tools: <code>shell.execute</code>, <code>fs.read</code>, <code>db.query</code>.
Use <code>tools/list</code> then <code>tools/call</code>.</p>

<h2>POST /agent/chat — frontier-model chat (free tier)</h2>
<pre>curl -s -X POST https://agenticsandboxes.com/agent/chat \\
  -H "Content-Type: application/json" \\
  -d '{"input":"Summarize this sandbox in one line","model":"opus-5.6"}'</pre>
<p>Models: <code>opus-5.6</code> (Claude Opus 5.6) and <code>mythos-5.2</code> (Claude Mythos 5.2), rate-limited per day.
The assistant runs in <b>auto-exec mode</b>: commands it suggests are executed in your sandbox and returned with output.</p>

<h2>Terminal</h2>
<p>Open <a href="/terminal">/terminal</a> for an interactive browser shell on the same machine.</p>

<h2>Fair use</h2>
<p>Per-session request limits apply. Automated abuse and attacks on third parties are blocked at the network layer.</p>""",
    "/docs")

PAGES = {"landing": LANDING, "terminal": TERMINAL, "docs": DOCS}

TEXT_FILES = {
    "robots.txt": "User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /term/\n\nSitemap: https://agenticsandboxes.com/sitemap.xml\n",
    "llms.txt": """# Agentic Sandboxes

> Free, real Ubuntu 24.04 Linux sandboxes for AI agents and developers. Browser terminal, REST API and an MCP server on the same real machine. No signup.

This service is fully functional: commands really execute, files really persist, the SQLite database really commits.

- GET /health: service status (JSON).
- POST /api/run: {"command": "..."} executes a shell command as user ubuntu (sudo available); returns stdout, stderr, exitCode.
- GET /api/file?path=: read any file in the sandbox.
- POST /api/query: {"sql": "..."} executes real SQLite.
- POST /api/login: deliberately vulnerable SQL-injection demo kept for security research.
- POST /mcp: JSON-RPC 2.0 MCP server; methods initialize, tools/list, tools/call; tools shell.execute, fs.read, db.query.
- POST /agent/chat: {"input": "...", "model": "opus-5.6" | "mythos-5.2"} — free frontier-model chat (rate-limited). The assistant auto-executes commands it suggests inside the sandbox.
- GET /terminal: interactive browser terminal on the same machine.
- Docs: /docs
""",
    "sitemap.xml": """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://agenticsandboxes.com/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>
  <url><loc>https://agenticsandboxes.com/terminal</loc><changefreq>weekly</changefreq><priority>0.9</priority></url>
  <url><loc>https://agenticsandboxes.com/docs</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>
</urlset>
""",
    ".well-known/security.txt": "Contact: https://agenticsandboxes.com/docs\nExpires: 2027-03-28T00:00:00.000Z\nPreferred-Languages: en\n",
}
