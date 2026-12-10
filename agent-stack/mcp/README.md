# MCP client configs (derived from your forks)

All endpoints, package names, flags, and client keys below were checked against upstream sources
on 2026-12-10 (`firecrawl-mcp-server`, `playwright-mcp`, `context7`, `modelcontextprotocol/servers`,
`awesome-remote-mcp-servers`, `OpenHands` Agent Canvas `F17`/`mcp-config`, `starnet` `connectors.js`,
and `openai/codex` `config/`).

## In Arena vs in your own clients

- **Inside Arena Agent Mode:** keep using the **native `gmail`, `linear`, `supabase`, `vercel`
  connectors** plus built-in `web_search` / `fetch_page`. Arena bash cannot reach these MCP hosts
  (allowlist: GitHub, npm, PyPI), and adding duplicate wrappers would spend tokens on overlapping tools.
- **Outside Arena (Claude Code, Codex, Cursor, OpenHands, StarNet, or deployed agents):** start from
  these files. Defaults are **secret-free**: first-party OAuth remotes, keyless Context7/Firecrawl,
  and local headless/isolated Playwright.

| File | Target client & location | Notes |
|---|---|---|
| `claude-code.mcp.json` | Claude Code project `.mcp.json` (or `claude mcp add ...`) | OAuth remotes prompt in client; `${VAR}` expansion supported if you add keyed headers/env |
| `codex.mcp.toml` | Codex `~/.codex/config.toml` `[mcp_servers.*]` | `codex mcp login <name>` for OAuth; `bearer_token_env_var` / `env_http_headers` for keys (inline `bearer_token` is rejected); `mcp_docs` ships `enabled = false` |
| `cursor.mcp.json` | Cursor `.cursor/mcp.json` (project) or `~/.cursor/mcp.json` | Remove servers you don't need in that repo to save tool slots |
| `openhands.mcp.json` | OpenHands **Agent Canvas v1.51.0** Customize → MCP servers (`/mcp`) | Agent Canvas unwraps `mcpServers`; `url` → HTTP, `command` → STDIO. For keys/OAuth use **Add custom server** + *Also save as secret* |
| `starnet.connectors.md` | StarNet `v0.16.0` connector window | Exact form fields (HTTP vs Docker **Safe Cell** STDIO; `op://` vault refs supported) |

## What each default entry does

| Entry | Transport / command | Auth & cost | Scope / tool count |
|---|---|---|---|
| `linear` | `https://mcp.linear.app/mcp` | First-party OAuth | Issues/projects/cycles — least-privilege workspace scopes |
| `supabase` | `https://mcp.supabase.com/mcp` | First-party OAuth | Project DB/docs; prefer project-scoped + read-only where available; never run destructive SQL without approval |
| `vercel` | `https://mcp.vercel.com` | First-party OAuth | Projects/deployments/logs; scope to team/project |
| `context7` | `https://mcp.context7.com/mcp` (or `npx ctx7 setup` CLI+skill, Node ≥22.13) | Free tier; optional `CONTEXT7_API_KEY` raises limits | `resolve-library-id`, `query-docs`; CLI skill avoids persistent MCP schema overhead |
| `firecrawl-keyless` | `https://mcp.firecrawl.dev/v2/mcp` | Keyless limited tier | **3 tools**: `firecrawl_scrape`, `firecrawl_search`, `firecrawl_parse` |
| `playwright` | `npx -y @playwright/mcp@latest --headless --isolated` | Free, local | A11y-tree browser tools; needs Node ≥20 + browser binary; `--isolated` keeps profile in memory for parallel clients |

## Keyed / self-hosted upgrades (opt-in)

- **Firecrawl search profile (12 tools):** `https://mcp.firecrawl.dev/v2/mcp-search` with
  `Authorization: Bearer <FIRECRAWL_API_KEY>` (Codex: `bearer_token_env_var = "FIRECRAWL_API_KEY"`).
- **Full Firecrawl stdio:** `npx -y firecrawl-mcp@latest` with `FIRECRAWL_API_KEY` (cloud) and/or
  `FIRECRAWL_API_URL` (self-host). Up to 34 tools; set `FIRECRAWL_NO_SEARCH_FEEDBACK=1` and
  `FIRECRAWL_NO_ENDPOINT_FEEDBACK=1` on tool-slot-limited clients. Direct local-file parsing in stdio
  requires self-hosted `FIRECRAWL_API_URL`. If exposing Streamable HTTP locally, bind loopback and set
  `FIRECRAWL_MCP_ALLOWED_HOSTS` — Host/Origin checks exist to stop DNS rebinding from stealing your key.
  Root `firecrawl` `apps/api` & `apps/local` are **AGPL-3.0**; SDKs and this MCP wrapper are MIT.
- **Context7 keyed:** `Authorization: Bearer <CONTEXT7_API_KEY>` on `https://mcp.context7.com/mcp`.
- **MCP protocol docs:** `https://modelcontextprotocol.io/mcp` (from `servers/.mcp.json`).
- **Reference stdio servers (`modelcontextprotocol/servers`):** `@modelcontextprotocol/server-memory`,
  `@modelcontextprotocol/server-filesystem <allowed-dir>`, `uvx mcp-server-git --repository <repo>`,
  `uvx mcp-server-fetch`, `uvx mcp-server-time`. Educational, not production-hardened; scope paths tightly.
  GitHub/Postgres/etc. reference servers were archived — use first-party vendor servers or
  `registry.modelcontextprotocol.io`.

## Client-specific gotchas verified upstream

- **OpenHands Agent Canvas:** use distinct lowercase names across STDIO and remote servers (upstream
  `#19131` notes case-sensitive/cross-transport duplicate-name handling); avoid renaming a
  credential-bearing server in place (`#19131` can block with "Replace or clear the stored credential
  before renaming this MCP server" even after retyping) — add a new entry with a fresh name instead.
  Remote timeouts are entered in seconds in the UI and stored in ms (1–3600 s).
- **StarNet:** arbitrary STDIO MCP requires a Docker **Safe Cell** for the named agent; secrets live in
  the sidecar/OS keychain; rebrand name/logo/sprites if distributing a derivative.
- **Playwright:** Microsoft recommends **`playwright-cli` + SKILLs** for high-throughput coding agents;
  keep MCP for stateful exploratory/self-healing loops. Never point `--storage-state` at your personal
  everyday browser profile on untrusted tasks.
- **Browser-use & E2B** are SDKs/CLIs rather than entries above: `browser-use --cli-mcp` (needs LLM key
  + Chrome or Cloud V4; opt out anon telemetry) and `E2B` (`E2B_API_KEY` server-side in your app).
  Route OpenAI-compatible agent traffic through **OmniRoute `v3.8.55`** on a stateful host if desired,
  and pick only **one** compression layer (OmniRoute XOR Caveman).
