# `agent-stack/` — fork audit, guardrails & upgrade pack

Everything for **"audit all my GitHub forks, explain uses/capabilities/Arena Agent Mode fit,
and upgrade them to their best potential"** lives here in `khumop333-ops/we`. Root
**`/AGENTS.md`** loads router-first instructions at the start of every session in this repo;
[`templates/AGENTS.router.md`](templates/AGENTS.router.md) activates other repos.

**No remote repo/branch has been mutated.** You approved syncing `marketingskills` + `starnet` and updating `khumop333-ops/Dr.-Banner`; Arena's GitHub App token returned **`403 Resource not accessible by integration`** at backup-ref creation (before any write). See **[`reports/remote-status.md`](reports/remote-status.md)** to reconnect GitHub with **Contents: Read & write** or run the two tested commands from your own terminal.

## Start here

| Read / use | What it gives you |
|---|---|
| **[`FORKS_AUDIT.md`](FORKS_AUDIT.md)** | All **24 forks**: real capabilities, requirements/costs, license/trademark/security traps, Arena **NOW vs setup** matrix, one-tool-per-job consolidation, connected-app workflows (`gmail`/`linear`/`supabase`/`vercel`), prioritized upgrade plan |
| **[`reports/forks.md`](reports/forks.md)** · [`reports/forks.json`](reports/forks.json) | Live 2026-12-10 GitHub audit: SHAs, branches, stars, licenses, releases, ahead/behind, sizes, and per-repo dry-run FF plan |
| **[`reports/remote-status.md`](reports/remote-status.md)** · [`remote-status.json`](reports/remote-status.json) | Approved remote actions: 403 integration-permission block (0 refs changed), live SHAs, Dr.-Banner live dry-run plan (`dr-banner-publish-plan.json`), reconnect vs local commands |
| **[`reports/pr-receipt.md`](reports/pr-receipt.md)** · [`reports/pr-receipt.json`](reports/pr-receipt.json) | Worktree-bound verification receipt (`PASS`: 36 stdlib tests, pack validator, Ruff bug rules, router smoke, plus 52 Dr.-Banner tests + Ruff + format + mypy) with explicit unproven boundaries |
| **[`upgrades/dr-banner/README.md`](upgrades/dr-banner/README.md)** | Repaired **Dr.-Banner v0.7.0**: runnable source, `git apply --check`-verified patch vs `7671e41d`, sample renders + manifests/QA reports, [`UPGRADE_PR.md`](upgrades/dr-banner/UPGRADE_PR.md) — **removes `index.html` → `gitscore.cc` auto-redirect** |
| **[`AGENTS.md`](AGENTS.md)** | Portable agent playbook (§0 task router + gstack ethos/reuse ladder + think-first/surgical/goal-verified + concise voice + safety/licensing + Lil Smoke lock) |
| **[`skill-triggers.json`](skill-triggers.json)** · **[`scripts/route_task.py`](scripts/route_task.py)** | Deterministic task→fork router over all 24 forks (23 entries; `E2B` absorbs `desktop`): word-bounded triggers, repo signals (`Gemfile`, `playwright.config.*`), exact sub-skill `SKILL.md` selection, native-Arena-first & overlap rules, capped self-ignored `--fetch` into `.cache/agent-stack/` |
| **[`templates/AGENTS.router.md`](templates/AGENTS.router.md)** | Drop-in root `AGENTS.md` block so every Arena session routes the task before planning (two-file `gh api` bootstrap for other repos + offline fallback trigger table) |
| **[`stack-rules.json`](stack-rules.json)** | Curated per-fork `layer`, `action`, `arena_fit`, `replacement`, `note` for all 24 forks |
| **[`mcp/README.md`](mcp/README.md)** | Verified secret-free MCP configs for Claude Code, Codex, Cursor, OpenHands Agent Canvas & StarNet; when native Arena connectors are better |
| **[`templates/PULL_REQUEST_TEMPLATE.md`](templates/PULL_REQUEST_TEMPLATE.md)** | PR template with goal-bound checks, receipt SHA, unproven boundaries, secrets/copy/asset/license checklist |

## Guardrail & audit scripts (Python 3.11+ stdlib only)

```bash
# 0) Route ANY task to the right fork/skill before acting (offline; add --fetch <id> to read small skill files)
python3 agent-stack/scripts/route_task.py \
  "Write landing page copy + JSON-LD for pricing, de-genericize the hero, and render 300x250 GDN banners" \
  --repo-root .

# 1) Run the stdlib test suite and validate JSON/TOML & relative Markdown links
python3 -m unittest discover -s agent-stack/tests -v
python3 agent-stack/scripts/validate_pack.py

# 2) Classify a shell command before running it: ALLOW=0, ASK=10, BLOCK=20
python3 agent-stack/scripts/cmd_guard.py --json "git push --force-with-lease origin feat/x"
python3 agent-stack/scripts/cmd_guard.py --json "git push origin +main"

# 3) Re-run the live 24-fork audit (read-only / dry-run by default)
python3 agent-stack/scripts/fork_audit.py khumop333-ops \
  --rules agent-stack/stack-rules.json \
  --json-out agent-stack/reports/forks.json \
  --md-out agent-stack/reports/forks.md

# 4) Generate a commit/worktree-bound PR receipt with screened checks
python3 agent-stack/scripts/pr_receipt.py --repo . --worktree \
  --check "agent-stack-tests=python3 -m unittest discover -s agent-stack/tests" \
  --note "Browser, Docker, external paid APIs, and cross-OS font byte identity not exercised here" \
  --md-out /tmp/pr-receipt.md --json-out /tmp/pr-receipt.json
```

## Make every Arena session pick the right fork automatically

Arena does **not** scan your 24 GitHub forks on its own: each session sees native tools/connected
apps plus the checked-out repo's files (root `AGENTS.md` / `CLAUDE.md`), and fetches anything else
only when told. Three pieces make discovery reliable without stuffing 24 deep-dives into context:

1. **Publish `agent-stack/` once** (commit + merge to `main`, or a small dedicated stack repo) —
   right now it is untracked on branch `arena/da50cbf6-we`, so fresh sessions on `main` cannot see it yet.
2. **Put the short router block in each repo's root `AGENTS.md`** from
   [`templates/AGENTS.router.md`](templates/AGENTS.router.md) (`we` already has root
   `/AGENTS.md`). A root file loads at session start; nested `agent-stack/AGENTS.md`
   alone is only read once the agent enters that directory.
3. **Route → read 1–4 files → state `Stack:` → verify:**
   ```bash
   python3 agent-stack/scripts/route_task.py "<user goal + key constraints>" --repo-root .
   # Materialize ONLY the matched small files (self-ignored .cache/agent-stack/, <=256 KiB/file, <=1 MiB total):
   python3 agent-stack/scripts/route_task.py "<user goal>" --repo-root . --fetch marketingskills --fetch taste-skill
   ```
   In other repos, the template bootstraps just `route_task.py` + `skill-triggers.json` via
   `gh api` from `${STACK_REPO:-khumop333-ops/we}` at `${STACK_REF:-main}` (pin a commit SHA once merged),
   and falls back to its inline trigger table offline. `Dr.-Banner` stays local-only to the repaired
   v0.7.0 tree; `ui-ux-pro-max` routes to canonical `v2.15.0`; `desktop` routes to `E2B`; `OmniRoute`
   is pinned to `v3.8.55`; native Gmail/Linear/Supabase/Vercel/web tools win inside Arena.

## Approved remote actions (currently blocked by integration `contents:write` scope)

Requires either reconnecting GitHub in Arena with **Contents: Read & write** on the target forks,
or running in your own terminal with `gh auth login` (details: [`reports/remote-status.md`](reports/remote-status.md)):

```bash
# 1) Approved clean fast-forwards (live re-check -> backup ref -> non-force PATCH -> SHA verify)
python3 agent-stack/scripts/fork_audit.py khumop333-ops \
  --rules agent-stack/stack-rules.json \
  --apply --yes \
  --repo khumop333-ops/marketingskills \
  --repo khumop333-ops/starnet

# Optional newly-moved upstreams (not in original approval):
#   --repo khumop333-ops/context7 --repo khumop333-ops/OpenHands
# OmniRoute stays excluded by pin-release policy (deploy v3.8.55).

# 2) Approved Dr.-Banner fork update (dry-run first; then single commit + backup + full tree verify)
python3 agent-stack/scripts/publish_dr_banner.py --repo khumop333-ops/Dr.-Banner
python3 agent-stack/scripts/publish_dr_banner.py --repo khumop333-ops/Dr.-Banner --yes \
  --json-out agent-stack/reports/dr-banner-publish-result.json
```

For an upstream PR instead of (or after) updating your fork, use
[`upgrades/dr-banner/UPGRADE_PR.md`](upgrades/dr-banner/UPGRADE_PR.md) with `dr-banner-v0.7.0.patch`.

**Curate your fork list (optional):** switch `nextlevelbuilder-ui-ux-pro-max-skill-Public` to official
`nextlevelbuilder/ui-ux-pro-max-skill` (`v2.15.0`); track `E2B` instead of `desktop`; pin any
`OmniRoute` deployment to `v3.8.55` on a stateful host.
