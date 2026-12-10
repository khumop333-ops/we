# `khumop333-ops` fork audit & Arena Agent Mode playbook

**Audited:** 2026-12-10 (live GitHub API, authenticated as `khumop333-ops`)  
**Scope:** all **24 public forks** (fetched with `--limit 1000`, not just the first page). Your 24 original non-fork repos are out of scope. Star counts, versions, and ahead/behind counts are point-in-time snapshots; re-run `scripts/fork_audit.py` for fresh numbers.  
**Layout:** all audit artifacts, guardrails, router, MCP configs, and upgrades live under `agent-stack/`; root `/AGENTS.md` routes new tasks through them.

> **Remote apply update (`2026-12-10 09:53 UTC`):** you approved **fast-forward both** (`marketingskills`, `starnet`) and **update my `Dr.-Banner` fork**. Both syncs ran their live re-check and stopped at **backup-ref creation** with GitHub **`403 Resource not accessible by integration`** (Arena's GitHub App token lacks **Contents: Read & write** on those repos) — **no refs changed** (live SHAs & `0` backup refs re-verified). A live dry-run of `publish_dr_banner.py` against `khumop333-ops/Dr.-Banner@7671e41d` passed (**57 upserts / 0 deletes / 3 unchanged**, backup `refs/heads/backup/pre-v0.7.0-20261210-7671e41d`). Meanwhile `context7` (**+0/−1**) and `OpenHands` (**+0/−3**) also moved behind, and `OmniRoute` (**+0/−10** on `release/v3.8.56`) is now policy-blocked from auto-FF so `v3.8.55` stays pinned. See **[`reports/remote-status.md`](reports/remote-status.md)** for reconnect vs local-terminal commands.

---

## 1. Headline findings

1. **Nothing in your forks has diverged locally:** all 24 forks are **0 commits ahead** of upstream.
   - **20 are identical** to upstream's default branch tip; **4 moved behind** by the 09:53 UTC re-check (`marketingskills`, `starnet`, plus `context7` **+0/−1** and `OpenHands` **+0/−3**); `OmniRoute` `release/v3.8.56` is **+0/−10** but excluded from auto-FF by `pin-release` policy.
   - **2 clean fast-forwards were approved** (attempted, blocked at backup-ref `403` — see banner above):
     - `marketingskills`: `main` **+0 / −17** (`b985a4d7` → `e3c5fbbd`, upstream `v2.14.53` fixes duplicate plugin-manifest `version` keys and expands outbound/copy/PR skills).
     - `starnet`: `feat/harness-backend` **+0 / −8,730** (`7ee93cea` at v0.12.4-era → `9e6b45c9`, latest release `v0.16.0`, 2026-12-09).
2. **Security catch — `Dr.-Banner` fake-installer redirect:** upstream/fork `index.html` presents a *"Release Hub — Windows Installer v2.4.1"* ("145 MB", "Digitally signed") whose script **auto-redirects after 8 seconds (and on "Download Now") to `https://gitscore.cc`**, an unrelated external domain. The repo has **0 releases** and no `.exe`; do **not** download or antivirus-allowlist anything from that page. Its Python code also cannot run (`utils/config_loader.py` truncated mid-statement at `caps = raw`; missing `manifest_io`, `logging_setup`, `timer`, `extensions/`, `tests/`). I repaired it into a working **v0.7.0** (redirect removed, **52 pytest + Ruff + mypy clean**, **48/48** all-bundle PNG and **12/12** GDN WebP strict-QA pass) in [`upgrades/dr-banner/`](upgrades/dr-banner/README.md) — ready to PR when you approve.
3. **Two forks should be replaced/consolidated rather than patched:**
   - `nextlevelbuilder-ui-ux-pro-max-skill-Public` is a fork of `ganavisk`'s March-2026 mirror (v2.0-era rules, source still zipped as `ui-ux-pro-max-skill-main.zip`). Use the canonical **`nextlevelbuilder/ui-ux-pro-max-skill`** (`v2.15.0`, ~161.9k★, active `uipro-cli`).
   - `desktop` (`e2b-dev/desktop`): SDKs moved into **`e2b-dev/E2B`** (`packages/desktop-js`, `packages/desktop-python`); `desktop` now keeps only the desktop template + examples. Track `E2B`.
4. **Pin `OmniRoute` deploys to release `v3.8.55`:** default branch `release/v3.8.56` is ahead of the latest published release. Treat its "~11.8B free tokens/month" marketing as double-counted shared/ended quotas (~**116M/month** deduplicated BYOK estimate); free tiers are shared, rate-limited, and change without notice.
5. **License & brand traps to respect:**
   - **No LICENSE:** `andrej-karpathy-skills` and `awesome-prompts` — apply ideas/patterns, don't copy text verbatim into commercial templates/products.
   - **AGPL-3.0:** `firecrawl` `apps/api` and `apps/local` (network service modifications trigger source-sharing duties; JS/Python SDKs are MIT; Alexandria/Agent/Interact/Monitor are Cloud-only).
   - **Code-only licenses:** `starnet` (MIT code; rebrand StarNet name/logo/sprites) and `vision` / `hyperframes-launches` (Apache-2.0 code/docs only; replace bundled media, fonts, HeyGen & third-party logos/trademarks).
   - **`caveman`:** Apache-2.0 (+ MIT components) since v3.0.0, but **Caveman Auto/Cloud commercial terms** and **Caveman name/logo trademarks** apply.
   - **`servers`:** official **educational** MCP reference only (7 servers); GitHub/Postgres/Puppeteer/Brave/Slack/Google Drive servers moved to `servers-archived` or first-party vendors.
6. **Avoid paying twice for the same job in Arena:**
   - **Gmail, Linear, Supabase, Vercel** are already connected natively in this Arena session — no third-party MCP wrapper needed here.
   - **Public web lookup/fetch** is built in (`web_search`, `fetch_page`, `image_search`). Firecrawl/Context7 add value for JS-heavy crawls, exact-version library docs in your own CLI/CI, and agents you deploy — not as extra MCP proxies inside this sandbox.
   - **Pick ONE token-compression layer:** `caveman` **or** OmniRoute's built-in compressors (Caveman/RTK/LLMLingua-2), not both in series.

---

## 2. What Arena Agent Mode can actually run here

| Environment fact (this sandbox) | Consequence for your forks |
|---|---|
| **Installed:** Python `3.11.2`, Node `v22.22.3` + `npm`/`npx`, `git`, authenticated `gh`; `venv` + PyPI/npm installs work | Pure-Python/Node skills, CLIs, linters, Pillow rendering, Next/Vite builds, and stdlib tools run immediately |
| **Not installed:** Docker, Chrome/Chromium, Bun (`gstack` needs `>=1.4.2`), pnpm, `uv`, Go, Rust, `ffmpeg` | Browser/screenshot gates, Tauri/desktop shells, Firecrawl Local (Rust), Caveman Go `Read less`, `video-use` renders, and Docker stacks need setup or an external host |
| **Bash outbound allowlist:** `github.com`, `codeload.github.com`, `api.github.com`, `registry.npmjs.org`, `pypi.org`, `files.pythonhosted.org` | `context7.com`, `mcp.firecrawl.dev`, `mcp.linear.app`, `mcp.supabase.com`, LLM APIs, ElevenLabs, and E2B Cloud are **not reachable from Arena bash**. Native `web_search`/`fetch_page` and connected apps work through Arena; key-backed CLIs/MCPs run on your machine, CI, or a deployed host |
| **Live preview:** `start_process` binds `0.0.0.0:<port>` → `https://{port}-{sandboxId}.e2b.app` | Great for previewing web apps/skills output; browser code must use relative URLs (never `localhost`) and dev servers must allow the preview host |
| **Native connectors ON:** `gmail`, `linear`, `supabase`, `vercel`; plus GitHub via `git`/`gh` | Arena can triage mail, file/update Linear issues, inspect/manage Supabase & Vercel projects, audit repos, open PRs — without exposing tokens to third-party MCP servers |
| **Big checkouts:** `OmniRoute` ~4.03 GB, `starnet` ~1.65–1.73 GB, `OpenHands` ~0.71 GB, `awesome-mcp-servers` ~0.65–0.68 GB; `vision` uses Git LFS | Use `--depth 1` / `--filter=blob:none` / sparse-checkout; never vendor full upstream histories into `we` |

**Readiness legend:**
- **NOW** — Arena can apply/run it in this session with no keys or extra binaries.
- **LOCAL-SETUP** — runs here once a missing binary is installed (Chrome, Bun, ffmpeg, `uv`, LFS) or with a shallow clone; no paid key needed.
- **KEYS / HOST** — needs API keys, OAuth, or a persistent service (VPS/Docker/Fly/local machine) and outbound network beyond Arena's bash allowlist.
- **REFERENCE** — read/adapt/search; not a production dependency to install blindly.

---

## 3. All 24 forks: immediate vs setup matrix

| # | Fork (upstream) | Layer | Ver / sync | Arena readiness | Best use in Arena Agent Mode | Upgrade action |
|---:|---|---|---|---|---|---|
| 1 | [`gstack`](https://github.com/khumop333-ops/gstack) (`garrytan`) | Engineering quality | `v1.110.1.0` code / `v1.109.3.0` tag · **in sync** | **NOW** (digest & workflows) · **LOCAL-SETUP** (Bun + Chrome for full `/qa`) | Review, root-cause fixes, ship checklists, reuse ladder; distilled into `agent-stack/AGENTS.md` | Keep synced; no fork divergence |
| 2 | [`andrej-karpathy-skills`](https://github.com/khumop333-ops/andrej-karpathy-skills) (`multica-ai`) | Coding behavior | no release · **in sync** | **NOW** (principles) / **REFERENCE** (no LICENSE) | Think-first, simplicity, surgical edits, goal-driven verification | Reference only; do not copy verbatim commercially |
| 3 | [`caveman`](https://github.com/khumop333-ops/caveman) (`JuliusBrussee`) | Token efficiency | `v5.1.0` · **in sync** | **NOW** (Say-less conciseness rules) · **KEYS/LOCAL** (Go `Read less` proxy, commercial Auto/Cloud) | Tighter prompts/replies and diff summaries; **don't stack** with OmniRoute compression | Keep synced; honor trademark & Cloud license |
| 4 | [`marketingskills`](https://github.com/khumop333-ops/marketingskills) (`coreyhaines31`) | Growth & marketing | `v2.14.53` upstream · **behind +0/−17** | **NOW** (53 MIT skills) | Positioning, landing CRO, SEO/AI-SEO/schema, ad angles, email, launch & Linear/Gmail follow-through | **Fast-forward** `main` (backup ref first) |
| 5 | [`taste-skill`](https://github.com/khumop333-ops/taste-skill) (`Leonxlnx`) | Frontend design | `v2.5` (`v2.5.1` tag) · **in sync** | **NOW** (briefs, palettes, type, copy-lint) · **LOCAL-SETUP** (Chrome responsive gates) | Business-type-matched UI direction, anti-generic rules, credited imagery, 390→1440px QA | Keep synced; run Chrome gates in local/CI |
| 6 | [`nextlevelbuilder-ui-ux-pro-max-skill-Public`](https://github.com/khumop333-ops/nextlevelbuilder-ui-ux-pro-max-skill-Public) (`ganavisk`) | Design system | Mar-2026 mirror · **in sync w/ mirror** | **NOW** (BM25 rules) — superseded | 67 styles / 161 product rules / 57 font pairs / 99 UX rules — better from official v2.15.0 | **Replace** with `nextlevelbuilder/ui-ux-pro-max-skill` |
| 7 | [`rubypowers`](https://github.com/khumop333-ops/rubypowers) (`lucianghinda`) | Ruby / Rails | `v8.0.0` · **in sync** | **NOW** when repo is Ruby/Rails (needs Ruby/Bundler to execute tests) | Spec-first plans, Minitest+fixtures TDD, Brakeman, Hotwire/SQLite worktrees, upgrades | Keep synced |
| 8 | [`Dr.-Banner`](https://github.com/khumop333-ops/Dr.-Banner) (`raingurutrowel`) | Creative automation | `0.6.3` broken → **v0.7.0 patched** · **in sync at base** | **NOW** via `upgrades/dr-banner/repo` (Pillow) | CSV/JSON → 12 ad/social sizes, brand kits, A/B, WCAG/overflow/150 KiB QA | **Repair patch ready**; also **remove `gitscore.cc` redirect** |
| 9 | [`video-use`](https://github.com/khumop333-ops/video-use) (`browser-use`) | Video editing | no tag · **in sync** | **KEYS + LOCAL-SETUP** (`ELEVENLABS_API_KEY` + `ffmpeg`) | Scribe diarized transcript (~12 KB) → EDL → ffmpeg cuts + self-eval (≤3 loops) | Keep synced; install ffmpeg & set key on runner |
| 10 | [`vision`](https://github.com/khumop333-ops/vision) (`heygen-com/hyperframes-launches`) | Motion compositions | no tag · **in sync** (LFS) | **LOCAL-SETUP** (LFS + HyperFrames CLI + browser/render) | 20 launch-video HTML/JS compositions + storyboards to remix | Keep synced; **replace all media/logos/fonts** |
| 11 | [`playwright-mcp`](https://github.com/khumop333-ops/playwright-mcp) (`microsoft`) | Browser QA | `v0.0.86` · **in sync** | **LOCAL-SETUP** (Node ≥20 + browser binary) | Deterministic a11y-tree QA; upstream recommends `playwright-cli` + SKILLs for coding agents | Keep synced; prefer CLI for high-throughput loops |
| 12 | [`browser-use`](https://github.com/khumop333-ops/browser-use) (`browser-use`) | Browser agents | `1.0.12` · **in sync** | **KEYS + LOCAL-SETUP** (LLM key + Chrome, or Cloud V4 $1 credit) | Hard dynamic flows, stealth CDP tasks, `--cli-mcp`, 6 skills; can route via OmniRoute | Keep synced; opt out anon telemetry |
| 13 | [`firecrawl`](https://github.com/khumop333-ops/firecrawl) (`firecrawl`) | Web data | `v2.11.0` · **in sync** | **KEYS** (Cloud free 1,000 credits/mo or `fc-` key) / **HOST** (Docker+Redis+PG or Rust `:3002`) | Site crawls, sitemaps, PDF/Office parsing, JS scraping for content/SEO agents | Keep synced; honor **AGPL-3.0** on `api`/`local` |
| 14 | [`firecrawl-mcp-server`](https://github.com/khumop333-ops/firecrawl-mcp-server) (`firecrawl`) | Web MCP | `v3.36.1` · **in sync** | **KEYS** (or keyless hosted 3-tool endpoint) · redundant w/ Arena web tools | Expose Firecrawl to Claude Code/Codex/Cursor/OpenHands/StarNet | Keep synced; skip inside Arena |
| 15 | [`context7`](https://github.com/khumop333-ops/context7) (`upstash`) | Library docs | `ctx7@0.13.3` (`master`) · **behind +0/−1** | **KEYS/LOCAL** (`npx ctx7 setup`, Node ≥22.13; blocked host in Arena bash) | Version-pinned docs (`/vercel/next.js`, Supabase, etc.) in local/deployed agents | Clean FF available (not yet approved); use `web_search`/`fetch_page` in Arena |
| 16 | [`servers`](https://github.com/khumop333-ops/servers) (`modelcontextprotocol`) | MCP reference | `v2.7.0` · **in sync** | **REFERENCE** / **NOW** for stdio demos (`memory`, `filesystem`, `time`, `git`) | Learn MCP patterns; scoped demo helpers | Reference only; use first-party servers in prod |
| 17 | [`awesome-mcp-servers`](https://github.com/khumop333-ops/awesome-mcp-servers) (`punkpeye`) | MCP catalog | no tag · **in sync** (~0.68 GB) | **REFERENCE** | Discover self-hostable MCPs by domain/language; vet before install | Reference only; shallow/sparse clone |
| 18 | [`awesome-remote-mcp-servers`](https://github.com/khumop333-ops/awesome-remote-mcp-servers) (`punkpeye`) | Remote MCP catalog | no tag · **in sync** | **REFERENCE** | Find official hosted endpoints (`mcp.linear.app/mcp`, `mcp.supabase.com/mcp`, `mcp.vercel.com`) | Reference only; native Arena connectors already cover your 4 apps |
| 19 | [`OmniRoute`](https://github.com/khumop333-ops/OmniRoute) (`cheaper-inference`) | LLM gateway | `release/v3.8.56` vs `v3.8.55` · **in sync w/ branch** | **HOST + KEYS** (Node `>=22.22.2 <23 \|\| >=24 <27`, SQLite `:20128`, BYOK) | `/v1` routing/failover, AES-256-GCM key vault, 15 compressors, MCP/A2A for your deployed agents | **Pin `v3.8.55`**; host on Docker/VPS/Fly, not serverless |
| 20 | [`OpenHands`](https://github.com/khumop333-ops/OpenHands) (`OpenHands`) | Agent control plane | `v1.51.0` Agent Canvas · **behind +0/−3** | **HOST + KEYS** (Node 24+, npm 11.12.1, `uv`, or Docker) | Multi-agent ACP hub + scheduled/webhook GitHub/Linear/Slack/Notion automations | Clean FF available (not yet approved); isolate via Docker/VM (host FS access otherwise) |
| 21 | [`starnet`](https://github.com/khumop333-ops/starnet) (`androoAGI`) | Local agent station | `v0.12.4`-era → `v0.16.0` · **behind +0/−8,730** | **LOCAL/HOST + BYOK** (Node sidecar 0 deps; Tauri Win/macOS; Docker Safe Cells for stdio MCP) | Pixel-art mission control: capability rooms, OUTBOX files, Night Shift, keychain/`op://` secrets | **Fast-forward** `feat/harness-backend`; **rebrand** name/art |
| 22 | [`E2B`](https://github.com/khumop333-ops/E2B) (`e2b-dev`) | Sandboxes | monorepo (`code-interpreter-python@2.11.14`) · **in sync** | **KEYS** (`E2B_API_KEY`) in apps you build | Isolated cloud code-interpreter & desktop sandboxes inside agents you ship | Keep synced as canonical monorepo |
| 23 | [`desktop`](https://github.com/khumop333-ops/desktop) (`e2b-dev`) | Desktop sandbox | template/examples only · **in sync** | **REFERENCE** (SDKs moved to `E2B`) | Desktop template + mouse/keyboard/window/VNC-style streaming examples | **Consolidate** into `E2B` (`packages/desktop-{js,python}`) |
| 24 | [`awesome-prompts`](https://github.com/khumop333-ops/awesome-prompts) (`browser-use`) | Browser prompts | stale 2025-03-26 · **in sync** | **REFERENCE** (no LICENSE) | ~40+ task-framing / checklist / structured-output patterns | Reference only; adapt ideas, don't copy verbatim |

Machine-readable SHAs, compares, release tags, sizes, and notes: [`reports/forks.json`](reports/forks.json) and [`reports/forks.md`](reports/forks.md).

---

## 4. Per-fork deep dive: uses, real capabilities, costs & Arena plays

### A. How Arena writes & ships code

#### 1. `gstack` ← `garrytan/gstack` · MIT · ~143.2k★ · in sync
- **Use / real capabilities:** opinionated engineering workflow suite: Core-10 plus opt-in design/release/ops/dev-tools packs; `/review`, `/qa`, `/gstack-ship`, `/office-hours`; ships `browse` and `make-pdf` binaries; includes a ~2 KB `agents-digest/gstack-AGENTS.md` for hosts without a full install (ethos: complete coverage with minimal code, search before building, user sovereignty, concrete problems over hypothetical generality; reuse ladder: repo helper → stdlib → native platform feature → existing dep; root-cause fixes in shared functions; direct builder voice).
- **Needs / cost:** free; full `./setup` & enforced hooks need Git + **Bun ≥1.4.2**; hard blocking hooks work on **Claude Code / Codex** and are advisory elsewhere; browser QA needs a browser; `supabase/verify-rls.sh` checks only gstack's own telemetry migrations `005–008`, **not** your app's tables; telemetry is opt-in.
- **In Arena:** **NOW** — adopt its review/ship/QA discipline and digest (folded into `agent-stack/AGENTS.md`), run real test/lint/type gates here, and pair with `pr_receipt.py`. For your own Supabase schemas, write project-specific RLS tests via the native Supabase connector/SQL rather than trusting gstack's script.

#### 2. `andrej-karpathy-skills` ← `multica-ai/andrej-karpathy-skills` · **no LICENSE** · ~239.8k★ · in sync
- **Use / real capabilities:** four behavioral sections: think before coding, favor simplicity, make surgical edits, verify against the actual goal.
- **Needs / cost:** none; text file, not an executable tool.
- **In Arena:** **NOW** as working principles (paraphrased, never pasted as a licensed asset). Watch-out: no LICENSE means all-rights-reserved by default — don't bundle its text into commercial templates.

#### 3. `caveman` ← `JuliusBrussee/caveman` · Apache-2.0 (+ MIT parts) · ~125.9k★ · `v5.1.0` · in sync
- **Use / real capabilities:** cuts token bloat: **Say less** (terse agent output), **Read less** (Go proxy filtering tool/file output), **Auto**, **Blocks**, waste fixes, compressed browsing. External benchmark summaries cited upstream (Adobe 1.4–2.4× cut; JetBrains quality p=0.82 with −8.5% tokens; Elastic −63.6%) are workload-specific, not guarantees.
- **Needs / cost:** Say-less rules are free text/plugins; `Read less` needs Go/binary; **Auto & Caveman Cloud are commercial**; "Caveman" name/logo are trademarked.
- **In Arena:** **NOW** — concise, concrete replies without dropping caveats. If you deploy OmniRoute's compressors, **disable one of the two** so outputs aren't double-compressed into ambiguity.

#### 4. `rubypowers` ← `lucianghinda/rubypowers` · MIT · ~443★ · `v8.0.0` · in sync
- **Use / real capabilities:** Rails-first fork of `obra/superpowers` (36 skills): spec brainstorm + bite-size plan sign-off, red/green **Minitest + fixtures** TDD (deliberately no RSpec/Capybara), subagent-driven execution, git/SQLite worktrees, review, **Brakeman**, Sandi Metz rules, 37signals/Fizzy patterns, Hotwire Turbo/Stimulus, Rails/Ruby upgrades, conventional Ruby commits.
- **Needs / cost:** free; executing tests/Brakeman needs Ruby + Bundler + Rails app deps (not needed to draft plans/patches).
- **In Arena:** activate only in Ruby/Rails repos; respect its plan sign-off gate before large rewrites.

---

### B. Design, copy, growth & creative production

#### 5. `marketingskills` ← `coreyhaines31/marketingskills` · MIT · ~65.5k★ · **fast-forward +17**
- **Use / real capabilities:** **53 skills** anchored on `product-marketing`: positioning/messaging, CRO & landing pages, copywriting/editing, SEO / AI-SEO / programmatic SEO / schema, paid ads & ad creative, analytics/attribution/A-B tests, cold email & prospecting, pricing/offers/paywalls, onboarding/churn/referrals, launches/PR/ASO/revops, plus optional scoped tool/MCP integrations. Upstream `2.14.53` fixes duplicate `version` keys in plugin manifests and expands outbound experiments.
- **Needs / cost:** free for skills; optional ad/analytics/CRM connectors need their own credentials.
- **In Arena:** **NOW** — write positioning, landing sections, metadata/JSON-LD, ad variants, and launch checklists; turn launch tasks into **Linear** issues, draft outreach in **Gmail** (with approval before sending), wire waitlist tables/RLS in **Supabase**, deploy previews on **Vercel**. Guardrail: marketing skills optimize persuasion — never let them invent customer counts, prices, or unsubstantiated claims (especially for regulated/age-gated products).

#### 6. `taste-skill` ← `Leonxlnx/taste-skill` · MIT · ~127.7k★ · `v2.5` (tag `v2.5.1`) · in sync
- **Use / real capabilities:** `design-taste-frontend` skill: classifies 6 business types (software/gaming/tech/product/service/place), deals palettes/type/11 hero layouts, real UI fragments & diagrams, vetted Wikimedia Commons/Unsplash photography with footer credits, caps WebGL to tech/software/gaming; includes copy-lint + headless-Chrome consistency/perf/screenshot gates at **1440 / 1024 / 820 / 768 / 390 px**.
- **Needs / cost:** no API keys; rules/lint run on Node 22+; screenshot/perf gates need local **Chrome/Chromium** (optional `ffmpeg`).
- **In Arena:** **NOW** for art direction, typography/spacing restraint, anti-template checks, and credited image choices; run Chrome gates in CI/local until Chromium is added to the runner.

#### 7. `nextlevelbuilder-ui-ux-pro-max-skill-Public` ← `ganavisk/...-Public` · MIT · ~216★ · replace mirror
- **Use / real capabilities:** March-2026 public mirror: BM25 `search.py` over **67 styles, 161 product rules/palettes, 57 font pairings, 25 charts, 99 UX rules, 13 stacks**; still carries `ui-ux-pro-max-skill-main.zip`.
- **Canonical:** **`nextlevelbuilder/ui-ux-pro-max-skill` `v2.15.0`** (~161.9k★, actively maintained, `uipro-cli`).
- **In Arena:** query design rules for dashboards, e-commerce, mobile, and accessibility; switch your fork/bookmark to the official repo rather than maintaining a stale mirror. Don't pile all three design skills onto one page — let `taste-skill` set direction and use `ui-ux-pro-max` as a lookup for domain rules/charts.

#### 8. `Dr.-Banner` ← `raingurutrowel/ai-ad-banner-creative-generator` · MIT · 0★ · **repair-patch ready**
- **Use / real capabilities (verified by execution):** upstream `main` does not run and its README/`index.html` advertise a nonexistent GPU `.exe` while redirecting to `gitscore.cc`. The repaired **v0.7.0** in `upgrades/dr-banner/repo` is a real Python 3.11+ / Pillow host with 4 built-in plugins (`copygen`, `styler`, `brandkit`, `exporter`), TOML presets & brand kits, CSV/JSON/inline briefs, A/B angles, cover-cropped hero assets, **12 unique sizes** across Google Display / Meta (incl. Story 14% top / 20% bottom UI clear zones) / LinkedIn / X, deterministic seeded output + `core_sha256`, `manifest.json` + `QA_REPORT.md`, WCAG contrast repair & disclosure, text-fit/overflow & dropped-copy failure, safe-area/overlap checks, blank-canvas check, and GDN **≤150 KiB** caps.
- **Needs / cost:** free, local, no keys/GPU; cross-OS byte identity requires pinned Pillow + redistributable brand TTF/OTFs in `assets/fonts/`.
- **In Arena:** **NOW** — from an approved offer sheet, generate full banner sets + QA evidence, then iterate copy with `marketingskills`. QA does **not** replace final visual review, legal/substantiation, or current ad-network trafficking specs. See `upgrades/dr-banner/UPGRADE_PR.md` for the exact fix list and PR body.

#### 9. `video-use` ← `browser-use/video-use` · MIT · ~32.2k★ · in sync
- **Use / real capabilities:** transcript-first editing skill + Python helpers (`transcribe`, `pack_transcripts`, `timeline_view`, `render`, `grade`; optional `manim-video`): ElevenLabs **Scribe** word timestamps + speaker diarization + audio events packed into ~12 KB text, on-demand filmstrip/waveform PNGs, then **ask → confirm → EDL → `ffmpeg` render → cut-boundary self-eval (≤3 loops)**.
- **Needs / cost:** Python ≥3.10, **`ffmpeg`**, **`ELEVENLABS_API_KEY`** (usage-billed; outbound network); optional `yt-dlp` (respect source rights).
- **In Arena:** draft EDLs, chapter lists, Shorts/Reels cutdown plans, and render scripts here; execute transcription + `ffmpeg` on your machine/CI/runner with the key. Keep the confirm-before-render gate.

#### 10. `vision` ← `heygen-com/hyperframes-launches` · Apache-2.0 **code/docs only** · ~767★ · in sync (Git LFS)
- **Use / real capabilities:** **20** standalone HyperFrames HTML/CSS/JS launch-video compositions (`STORYBOARD.md`, `meta.json`, `compositions/`, LFS assets), previewed/rendered via `hyperframes` CLI.
- **Needs / cost:** Git LFS + HyperFrames toolchain/browser; bundled media/fonts/logos and HeyGen/third-party trademarks are **excluded** from Apache-2.0.
- **In Arena:** adapt storyboards, timing curves, and composition structure for product launches; swap in your own licensed assets before any commercial render.

---

### C. Web data, docs & browser automation

#### 11. `context7` ← `upstash/context7` · MIT · ~66.2k★ · `ctx7@0.13.3` (`master`) · in sync
- **Use / real capabilities:** version-specific library docs: `npx ctx7 setup` (Node ≥22.13) installs CLI + skill (`ctx7 library <name> <query>`, `ctx7 docs <libraryId> <query>`), `@upstash/context7-mcp` / remote `https://mcp.context7.com/mcp` (`resolve-library-id`, `query-docs`), TS SDK & Vercel AI SDK tools.
- **Needs / cost:** free tier; optional `CONTEXT7_API_KEY` raises rate limits. `context7.com` is outside Arena bash's allowlist.
- **In Arena:** use native `web_search`/`fetch_page` against official docs here; configure `ctx7` in Claude Code/Codex/Cursor/OpenHands/deployed agents (see `mcp/`) where exact-version docs reduce hallucinated APIs.

#### 12. `firecrawl` ← `firecrawl/firecrawl` · **AGPL-3.0** (`apps/api`, `apps/local`), SDKs MIT · ~218.8k★ · `v2.11.0` · in sync
- **Use / real capabilities:** scrape/crawl/map/batch + PDF/Office parsing; **Cloud** adds search, Interact, Agent, Monitor, and Alexandria; **Firecrawl Local** is a Rust binary on `:3002` (needs Chrome for JS; falls back to Cloud unless `FIRECRAWL_CLOUD=off`); **full self-host** uses Docker Compose (Redis, Postgres, `playwright-service`, `nuq-postgres`).
- **Needs / cost:** Cloud has a limited keyless tier / ~1,000 free credits/month, then paid `fc-` key; self-host needs Docker + browser infra + ops. **AGPL** applies if you modify and offer `api`/`local` as a network service; calling Cloud via MIT SDKs does not copyleft your app.
- **In Arena:** write Firecrawl SDK ingestion scripts, sitemap diff jobs, and content-audit pipelines; run crawls from CI/your host with a key. Inside Arena, simple public-page reads stay on `web_search`/`fetch_page`.

#### 13. `firecrawl-mcp-server` ← `firecrawl/firecrawl-mcp-server` · MIT · ~8.0k★ · `v3.36.1` · in sync
- **Use / real capabilities:** official TS MCP wrapper (`npx -y firecrawl-mcp@latest`, or hosted `https://mcp.firecrawl.dev/v2/mcp` / `/v2/mcp-oauth` / `/v2/mcp-search`): up to **34 tools** (scrape, map, search + dev/gov/scientific indexes, crawl, parse, extract, agent, interact, monitor, research, Alexandria/jobs/shopping/enrich, usage/feedback). Hosted keyless endpoint exposes 3 tools; search-only exposes 12. Streamable HTTP mode enforces Host/Origin checks against DNS rebinding (`FIRECRAWL_MCP_ALLOWED_HOSTS`).
- **Needs / cost:** `FIRECRAWL_API_KEY` for full cloud profile, or `FIRECRAWL_API_URL` for self-host.
- **In Arena:** redundant with native web tools here; valuable in your desktop/self-hosted clients. Disable unused feedback tools (`FIRECRAWL_NO_SEARCH_FEEDBACK=1`, `FIRECRAWL_NO_ENDPOINT_FEEDBACK=1`) if your client has tool-slot limits.

#### 14. `playwright-mcp` ← `microsoft/playwright-mcp` · Apache-2.0 · ~40.9k★ · `v0.0.86` · in sync
- **Use / real capabilities:** accessibility-tree-driven browser MCP (`npx @playwright/mcp@latest`, Node ≥20) — deterministic without a vision model. Microsoft's own README steers **coding agents to `playwright-cli` + SKILLs** for lower schema/context overhead, and MCP for stateful exploratory/self-healing sessions.
- **Needs / cost:** free; needs browser binaries (`npx playwright install chromium` or channel Chrome) on the host running it.
- **In Arena:** generate Playwright specs and QA plans now; run headless browser gates where Chromium is installed (or pair with `taste-skill`'s viewport matrix).

#### 15. `browser-use` ← `browser-use/browser-use` · MIT · ~123.2k★ · `1.0.12` · in sync
- **Use / real capabilities:** raw-CDP stealth browser agent (`browser-harness` + `pydantic-ai`, Python `>=3.11,<4`), CLI/TUI, `--cli-mcp`, local Chrome or Cloud V4 ($1 signup credit), 6 skills (cloud, open-source, QA, remote-browser, x402, etc.).
- **Needs / cost:** an LLM API key (OpenAI-compatible `base_url` can target **OmniRoute**) + local Chrome & outbound web, or paid Cloud V4; anonymous telemetry opt-out available.
- **In Arena:** reserve for flows deterministic Playwright can't express (unusual multi-step auth/dynamic sites); write/task the scripts here and run them on a browser+key host. Never point it at sensitive accounts without explicit approval and scoped credentials.

---

### D. MCP references & discovery catalogs

#### 16. `servers` ← `modelcontextprotocol/servers` · MIT / Apache-2.0 (new contribs) · ~92.7k★ · `v2.7.0` · reference only
- **Real contents:** 7 reference servers — `everything`, `fetch`, `filesystem`, `git`, `memory`, `sequentialthinking`, `time` — stdio by default plus Streamable HTTP (`:3001/mcp`). GitHub, Postgres, Puppeteer, Brave, Slack, Google Drive moved to `servers-archived` or vendor-owned servers; production discovery: `registry.modelcontextprotocol.io` (docs MCP: `https://modelcontextprotocol.io/mcp`).
- **In Arena:** study protocols or use scoped `filesystem`/`memory` in your own clients; don't deploy reference servers unhardened to the public internet.

#### 17. `awesome-mcp-servers` ← `punkpeye/awesome-mcp-servers` · MIT · ~99.0k★ · reference only (~0.65–0.68 GB)
- ~1,400 links to installable/self-hosted MCP servers by domain, language, cloud/local scope & OS (synced with Glama). Useful as a discovery index; **every third-party entry is untrusted** until its code, install scripts, OAuth scopes, and network/file permissions are reviewed.

#### 18. `awesome-remote-mcp-servers` ← `punkpeye/awesome-remote-mcp-servers` · MIT · ~5.3k★ · reference only
- Hosted remote MCP endpoints (URL + OAuth/API key; listed only after answering MCP `initialize`). Confirms official **`https://mcp.linear.app/mcp`**, **`https://mcp.supabase.com/mcp`**, **`https://mcp.vercel.com`**. In Arena those three plus Gmail are already native connected apps; use the catalog to wire **other** clients (`mcp/`) or find official first-party endpoints rather than random community relays.

#### 19. `awesome-prompts` ← `browser-use/awesome-prompts` · **no LICENSE** · ~967★ · reference only (stale 2025-03-26)
- ~40+ browser-agent prompt templates (research, e-commerce, extraction, jobs, social, forms, QA, multi-step checklists, structured outputs). Borrow task-framing patterns (preconditions, stop conditions, structured result schema); don't copy verbatim into commercial packs.

---

### E. Gateways, agent control planes & sandboxes

#### 20. `OmniRoute` ← `cheaper-inference/OmniRoute` · MIT · ~93.3k★ · **pin `v3.8.55`**
- **Use / real capabilities:** Next.js 16 + SQLite gateway on `:20128`: OpenAI-compatible `/v1`, multi-provider routing/failover/combos, AES-256-GCM encrypted key storage, **15 compressors** (incl. Caveman, RTK, LLMLingua-2), MCP & A2A support.
- **Needs / cost:** Node `>=22.22.2 <23 || >=24 <27`; stateful SQLite/SSE → run on **Docker / VPS / Fly.io / K8s**, **not** Vercel/serverless ephemeral FS; BYOK provider accounts. Free-quota headline is overstated by shared/expired pools.
- **In Arena:** design routing/fallback policy, redact/log rules, Docker/Fly deploy manifests, and point `browser-use` or your deployed apps at its `/v1`. Pin `v3.8.55`, back up SQLite, set strong dashboard auth, and don't double-compress with standalone Caveman.

#### 21. `OpenHands` ← `OpenHands/OpenHands` · MIT · ~95.3k★ · `v1.51.0` (Agent Canvas) · in sync
- **Use / real capabilities:** self-hosted control center for OpenHands + Claude Code / Codex / Gemini / Pi / OpenCode over **ACP**, with **scheduled & webhook automations** (GitHub, Linear, Slack, Notion), Customize hub (`/mcp`) for STDIO/SSE/Streamable-HTTP servers, skills & secrets. Upstream verification notes known rough edges around credential-bearing server renames and case-sensitive/cross-transport duplicate names ([#19131](https://github.com/OpenHands/OpenHands/issues/19131)).
- **Needs / cost:** Node **24+**, npm `11.12.1` pin, `uv`/`uvx` (or Docker image); BYO LLM keys. Non-Docker local backends get host filesystem access — isolate with **Docker/VM/cloud backend**.
- **In Arena:** Arena already acts as your interactive agent; use OpenHands when you want an always-on multi-agent automation server (e.g. nightly issue triage or PR-maintenance workers) on a VM/Docker host, configured with the `mcp/` snippets.

#### 22. `starnet` ← `androoAGI/starnet` · MIT **code only** · ~2.0k★ · **fast-forward +8,730** (`v0.16.0`)
- **Use / real capabilities:** local-first **zero-runtime-dep Node sidecar** (`node sidecar/index.js`) + vanilla-JS pixel-art station + Tauri shell (public releases target Windows/macOS; Linux packages are internal artifacts). Rooms/hallways/objects map to capability grants; deliverables land in **OUTBOX**; Night Shift, chat channels, connector vault (OS keychain; supports `op://vault/item/field` 1Password refs), BYO OpenRouter key or provider OAuth, Ollama on `127.0.0.1:11434`. **Arbitrary STDIO MCP servers run bound to a named agent's persistent Docker "Safe Cell"** with exact argv (no shell); remote HTTP connectors take URL + optional bearer/headers.
- **Needs / cost:** Node for sidecar; Rust/Tauri for desktop packaging; Docker for Safe Cells; BYOK model spend. **Rebrand** StarNet name/logo/sprites for any distributed derivative.
- **In Arena:** fast-forward first, then use it as a local/desktop command center if you enjoy the station UX; otherwise Arena + your editor already covers the same loop without maintaining a 1.7 GB fork.

#### 23. `E2B` ← `e2b-dev/E2B` · Apache-2.0 · ~15.2k★ · in sync
- **Use / real capabilities:** monorepo for JS/Python **Sandbox** & **Code Interpreter** SDKs, **Desktop SDKs** (`packages/desktop-js`, `packages/desktop-python`), sandbox templates, and skills.
- **Needs / cost:** `E2B_API_KEY` (metered cloud) or self-hosted E2B infra (Firecracker/K8s — real ops).
- **In Arena:** embed E2B inside agents/apps you build (e.g. a Supabase + Vercel app that runs untrusted user code or spreadsheets in per-job E2B sandboxes). Keep the key server-side only; Arena can scaffold the integration and SDK calls, then you test against your E2B account.

#### 24. `desktop` ← `e2b-dev/desktop` · Apache-2.0 · ~1.6k★ · consolidate → `E2B`
- **Real contents:** upstream states `@e2b/desktop` / `e2b-desktop` SDK source moved into `e2b-dev/E2B`; this repo retains the **desktop template + examples** (mouse/keyboard/window control, screenshots, authenticated VNC-style streaming).
- **In Arena:** reference template/examples only; import desktop SDKs from `E2B`. If you want a tidy fork list, archive/unfork `desktop` once you confirm you don't need its examples separately.

---

## 5. Overlap & consolidation map (one tool per job)

| Job | Default in Arena | Upgrade / external choice | Skip / avoid |
|---|---|---|---|
| SaaS comms & PM | **Native Gmail + Linear** | Official `mcp.linear.app/mcp` in other clients | Random third-party Gmail/Linear relays |
| DB & hosting | **Native Supabase + Vercel** connectors | Official `mcp.supabase.com/mcp`, `mcp.vercel.com`; OmniRoute on VPS/Fly | Running stateful OmniRoute/OpenHands on serverless |
| Public web read | `web_search` / `fetch_page` | **Firecrawl** for full-site crawls, JS pages, PDF/Office batches | Installing Firecrawl MCP inside Arena just to fetch one URL |
| Versioned lib docs | Official docs via `web_search` / `fetch_page` | **Context7 (`ctx7`)** in local/deployed agents | Paying MCP context bloat for libraries already pinned in lockfiles |
| Deterministic browser QA | Playwright test code + `taste-skill` viewports | **`playwright-cli` + SKILLs** or **`playwright-mcp`**; `gstack` `/qa` | Vision/LLM agents for assertions a locator test covers |
| Messy dynamic browser tasks | Scoped task spec + structured output | **`browser-use`** (local Chrome + key, or Cloud V4; optionally via OmniRoute) | Anonymous telemetry left on; broad account credentials |
| Token compression | Concise prompting (`AGENTS.md`) | **Caveman `Say less`** **XOR** **OmniRoute compressors** | Stacking Caveman + OmniRoute + multiple compressors |
| Design direction | **`taste-skill`** | **Official `ui-ux-pro-max-skill` v2.15.0** for domain/chart rules | `ganavisk` `-Public` mirror; stacking 3 design systems on one page |
| Ad/social image sets | **Patched `Dr.-Banner` v0.7.0** + `marketingskills` copy | Brand TTFs + real client kit; `vision` for motion storyboards | Any `.exe` from `gitscore.cc`; unlicensed HeyGen media |
| Code sandboxes for your apps | Arena's own workspace during dev | **`E2B`** SDKs (`E2B_API_KEY`) in shipped apps | `desktop` as a separate SDK source |
| Always-on multi-agent hub | Arena interactive session | **OpenHands** (Docker/VM) **or** **StarNet** (rebranded, Safe Cells) | Running agent harnesses with unrestricted host FS on shared machines |
| Discovery & behavior text | `AGENTS.md` synthesis + vetted official servers | `registry.modelcontextprotocol.io` | Verbatim commercial reuse of unlicensed Karpathy / awesome-prompts text |

---

## 6. Concrete Arena workflows combining your forks + connected apps

1. **Evidence-backed launch kit (NOW + approval gates):**
   `marketingskills` (positioning, page sections, 3 ad angles, launch checklist) → `taste-skill` (business-type palette/type/hero rules) → build in repo → **Vercel** preview + live `start_process` preview → patched **`Dr.-Banner`** quick/GDN sets with `QA_REPORT.md` → **Linear** launch epic/tasks → **Gmail** partner/beta drafts held for your review.
2. **Programmatic SEO / content refresh (NOW in Arena; KEYS for crawl scale):**
   **Supabase** for page inventory/briefs → `marketingskills` SEO/schema rules → small-site fetch via `web_search`/`fetch_page`, or a **Firecrawl** SDK job on CI/your host for full crawls → PR with JSON-LD, internal links, and `pr_receipt.py` evidence → deploy via **Vercel**.
3. **Database-backed app with untrusted code execution (scaffold NOW; KEYS to run cloud):**
   Next.js on **Vercel** + **Supabase** (RLS tests written for *your* tables, not gstack's) + server-only **E2B** Sandbox route for user code + optional **OmniRoute `v3.8.55`** on Fly/VPS as `/v1` router → `browser-use`/Playwright smoke tests on a Chrome runner.
4. **Repurpose a talking-head video (plan NOW; render on key+ffmpeg runner):**
   `video-use` Scribe transcript → diarized ~12 KB pack → candidate hooks scored with `marketingskills` → confirm EDL → `ffmpeg` renders + ≤3-loop cut self-eval → thumbnails/end-cards from `Dr.-Banner` or remixed `vision` composition with replaced assets.
5. **Rails feature with real gates (NOW in Ruby repos):**
   `rubypowers` spec & plan sign-off → Minitest+fixtures red/green → Brakeman + review → `gstack` ship checklist → `pr_receipt.py` attached to the PR → **Linear** issue updated.

---

## 7. Upgrade work delivered & next actions

### Already delivered locally in `agent-stack/` (no remote repos mutated)
- **`scripts/fork_audit.py` + `stack-rules.json` + `reports/forks.{json,md}`:** live 24-fork audit; safe FF planner that re-checks live SHA/compare/`ahead_by == 0`, creates `backup/pre-sync-YYYYMMDD-<branch>-<sha8>` first, uses non-force `PATCH` (`force=false`), and verifies post-update SHA.
- **`scripts/cmd_guard.py`:** stdlib shell gate (`ALLOW`=0 / `ASK`=10 / `BLOCK`=20) for destructive git/gh/SQL/cloud/k8s/Docker/secret/pipe-to-shell/fork-bomb patterns.
- **`scripts/pr_receipt.py`:** commit-bound PR verification receipt + added-line hygiene scan (conflict markers, secrets, committed env values fail; unexpanded placeholders warn; debug leftovers info) + screened `--check NAME=CMD` execution + explicit unproven boundaries.
- **`scripts/publish_dr_banner.py`:** stdlib Git Data publisher for `khumop333-ops/Dr.-Banner` (dry-run default; base-SHA guard; backup ref first; single tree/commit; non-force update; recursive tree + git-blob-SHA verification; `index.html` redirect check; idempotent).
- **`scripts/validate_pack.py`:** stdlib JSON/TOML parser + relative Markdown link checker (+ optional generic `--lock-file` / `--base` diff guard when a project opts into locked paths).
- **`skill-triggers.json` + `scripts/route_task.py` + `templates/AGENTS.router.md`:** deterministic task→fork router (word-bounded triggers + `Gemfile`/Playwright repo signals + sub-skill `read` lists + native-first & overlap resolution) with capped, self-ignored `.cache/agent-stack/` `--fetch`, plus a drop-in root `AGENTS.md` block so fresh Arena sessions route before planning.
- **`fork_audit.py` policy gate:** `pin-release`, `reference-only`, `consolidate`, `replace-mirror`, `repair-patch` no longer become blanket FF candidates when behind (`allow_fast_forward: true` overrides); backup failure never proceeds to `PATCH` (tested with 403).
- **36/36 stdlib unit tests** in `agent-stack/tests/`; live apply status & unblock commands in **[`reports/remote-status.md`](reports/remote-status.md)**.
- **`upgrades/dr-banner/`:** full repaired v0.7.0 tree, `git apply --check`-verified patch against `7671e41d`, sample renders/manifests/QA reports, and ready-to-post PR write-up (52/52 tests, Ruff + format + mypy clean).
- **`AGENTS.md`, `templates/PULL_REQUEST_TEMPLATE.md`, `mcp/`:** portable behavior playbook, PR template, and key-safe client configs for Claude Code, Codex, Cursor, OpenHands Agent Canvas, and StarNet.

### Recommended order (remote actions wait for your approval)

| Priority | Action | Why / how |
|---|---|---|
| **P0** | Fast-forward `marketingskills` & `starnet` (**approved**; blocked by integration `403`) | `python3 agent-stack/scripts/fork_audit.py khumop333-ops --rules agent-stack/stack-rules.json --apply --yes --repo khumop333-ops/marketingskills --repo khumop333-ops/starnet` once `contents:write` is granted or in your own `gh` session (see [`reports/remote-status.md`](reports/remote-status.md)) |
| **P0** | Publish `Dr.-Banner` v0.7.0 to your fork `main` (**approved**; live dry-run passed, write blocked by `403`) | `python3 agent-stack/scripts/publish_dr_banner.py --repo khumop333-ops/Dr.-Banner --yes` fixes non-running code **and removes the `gitscore.cc` auto-redirect** (`index.html` replaced; no Pages site active). Upstream PR body: [`upgrades/dr-banner/UPGRADE_PR.md`](upgrades/dr-banner/UPGRADE_PR.md) |
| **P1** | Replace `nextlevelbuilder-...-Public` with a fork/star of `nextlevelbuilder/ui-ux-pro-max-skill` | Official v2.15.0 + `uipro-cli` beats stale zipped mirror |
| **P1** | Consolidate `desktop` → `E2B`; keep `awesome-*`, `servers`, `andrej-karpathy-skills`, `awesome-prompts` as reference or star upstream & unfork | Cleaner fork list; avoids implying you maintain copies of catalogs |
| **P2** | Only if needed: deploy **OmniRoute `v3.8.55`** (Fly/VPS/Docker), **OpenHands** (Docker/VM), or local **StarNet** + Chrome/`ffmpeg` toolchain | Adds always-on routing/automation/video/browser execution beyond interactive Arena sessions |

**Deliberately not done:** no pushes, force-updates, PR merges, repo deletions, deployments, or emails/messages sent; `gitscore.cc` was never visited; unlicensed text was not copied.
