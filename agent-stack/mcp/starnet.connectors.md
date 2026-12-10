# StarNet connector entries (v0.16.0 UI fields)

Verified against `androoAGI/starnet` `feat/harness-backend` (`frontend/app/windows/connectors.js`).
Fast-forward your fork first (`+0 / −8,730` behind). Secrets stay in the sidecar vault / OS
keychain (never the frontend); STDIO servers are bound to **one named agent's persistent Docker
Safe Cell** (exact argv, no shell). Rebrand StarNet name/logo/sprites if you redistribute a fork.

## Remote HTTP connectors (`https://...`, Streamable HTTP / OAuth-capable)

| Connector ID (`a-z 0-9 _ -`) | URL | Bearer token | Extra headers (one per line) | Notes |
|---|---|---|---|---|
| `linear` | `https://mcp.linear.app/mcp` | blank (OAuth flow) | — | Official Linear remote MCP |
| `supabase` | `https://mcp.supabase.com/mcp` | blank (OAuth flow) | — | Scope to the intended project; prefer read-only where available |
| `vercel` | `https://mcp.vercel.com` | blank (OAuth flow) | — | Official Vercel remote MCP |
| `context7` | `https://mcp.context7.com/mcp` | blank (or `CONTEXT7_API_KEY` value via vault) | — | Key only raises rate limits |
| `firecrawl_keyless` | `https://mcp.firecrawl.dev/v2/mcp` | blank | — | 3 tools: scrape, search, parse |
| `firecrawl_search` | `https://mcp.firecrawl.dev/v2/mcp-search` | `fc-...` (enter in password field) | — | 12 search/research tools; omit `firecrawl_keyless` if enabling this |
| `mcp_docs` | `https://modelcontextprotocol.io/mcp` | blank | — | MCP protocol docs |

Optional timeout field is in **ms** (default `30000`, range `1000`–`600000`).

## STDIO connectors (Docker Safe Cell)

Fields: `id` · `command` (no spaces) · `arguments` (one per line) · `container cwd` · `environment`
(`KEY=value`, one per line; leave env blank while editing to keep saved values).

| ID | Command | Arguments (one per line) | Environment (`KEY=value`) | Requirement |
|---|---|---|---|---|
| `playwright` | `npx` | `-y`<br>`@playwright/mcp@latest`<br>`--headless`<br>`--isolated` | — | Safe Cell image needs Node ≥20 + Chromium deps |
| `firecrawl` | `npx` | `-y`<br>`firecrawl-mcp@latest` | `FIRECRAWL_API_KEY=<from vault>`<br>`FIRECRAWL_NO_SEARCH_FEEDBACK=1`<br>`FIRECRAWL_NO_ENDPOINT_FEEDBACK=1` | Optional `FIRECRAWL_API_URL=http://...` for self-host |
| `memory` (reference only) | `npx` | `-y`<br>`@modelcontextprotocol/server-memory` | — | Educational reference server from `modelcontextprotocol/servers` |
| `filesystem` (reference only) | `npx` | `-y`<br>`@modelcontextprotocol/server-filesystem`<br>`/workspace` | — | Confine to `/workspace` only; never `/` |

For generic API keys under StarNet's **Platform keys** section, `op://vault/item/field`
(1Password CLI references) are supported by the sidecar vault.
