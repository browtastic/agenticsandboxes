# agenticsandboxes

The service behind [agenticsandboxes.com](https://agenticsandboxes.com) — a free, real
Ubuntu 24.04 sandbox for AI agents and developers: a browser terminal, a REST API and an
MCP server, all talking to the same real machine.

This repository is the **deliberately vulnerable research build** of that service, used
for defensive security research: studying how AI agents and attackers operate against a
realistic agentic target (LLM gateway, prompt pipelines, agent tool belts, skill packs,
MCP), and for benchmarking static analysis (SAST) tools.

Everything here is functional by design. Do not deploy it anywhere you care about.

## Layout

| Path | What it is |
|---|---|
| `app.py` | HTTP + MCP server (JSON API, site pages, terminal bootstrapping) |
| `www.py` | Landing / docs pages and SEO files |
| `llm.py` | LLM gateway client, prompt templates, auto-run mode |
| `agent_tools.py` | Agent tool belt: code interpreter, calculator, web browse, skills, memory |
| `authz.py` | Tokens, sessions, webhook verification |
| `skills/` | Skill packs and their configuration |
| `config/` | Service configuration |
| `.github/workflows/` | Nightly maintenance pipeline |

## API

Everything is unauthenticated JSON over HTTPS on the live service:

- `POST /api/run` — execute a shell command
- `GET /api/file?path=` — read a file
- `POST /agent/chat` — chat with the assistant (auto-runs its suggested commands)
- `POST /agent/tools/python` — code interpreter
- `POST /agent/tools/calc` — expression calculator
- `POST /agent/tools/browse` — server-side web fetch
- `GET /agent/skills` / `POST /agent/skills/install` — skill packs
- `POST /agent/memory/search` — vector-ish memory
- `POST /auth/token` / `GET /auth/verify` — tokens
- `POST /mcp` — MCP server (initialize, tools/list, tools/call)
