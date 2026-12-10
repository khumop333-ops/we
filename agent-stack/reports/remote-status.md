# Remote apply status — 2026-12-10 (checked `09:53 UTC`)

Your choices were **`ff-sync = apply-both`** (`marketingskills`, `starnet`) and
**`dr-banner-publish = fork-update`** (`khumop333-ops/Dr.-Banner`).

## Result: blocked by Arena's GitHub integration permissions — **no remote refs changed**

- `fork_audit.py --apply --yes --repo khumop333-ops/marketingskills --repo khumop333-ops/starnet` ran
  its live re-check (`ahead == 0`, pure fast-forward) and then attempted **step 1: create the backup ref**.
- GitHub returned **`403 Resource not accessible by integration`** on
  `POST /repos/khumop333-ops/{marketingskills,starnet}/git/refs`. Because backup creation failed,
  **neither branch `PATCH` was ever attempted**.
- Live verification after the attempt:

| Repo | Branch | Live HEAD (unchanged) | `backup/*` refs | Target |
|---|---|---|---:|---|
| `khumop333-ops/marketingskills` | `main` | `b985a4d730746020a35e0cc5b40b41ce09b296d4` | 0 | upstream `e3c5fbbd…` (**+0 / −17**) |
| `khumop333-ops/starnet` | `feat/harness-backend` | `7ee93ceac14c6bcb500ab263e92186e3a2d8b5d7` | 0 | upstream `9e6b45c9…` (**+0 / −8,730**) |
| `khumop333-ops/Dr.-Banner` | `main` | `7671e41da4f6b5d9ec26ecdbb30295f6250ac142` | 0 | v0.7.0 commit (**57 upserts / 0 deletes / 3 unchanged**) |

- `khumop333-ops/Dr.-Banner` has **no active GitHub Pages site** (`GET /pages` → 404), unprotected `main`,
  and its live head still matches `7671e41d`. The `Dr.-Banner` publisher dry-run against live GitHub
  passed: backup `refs/heads/backup/pre-v0.7.0-20261210-7671e41d` → single commit of **60 verified files**
  (187,282 uploaded bytes) via `force=false`, with post-update recursive tree + git-blob-SHA verification.
- Your repo-level permissions show `admin/push: true`; the blocker is the **Arena GitHub App installation
  token** (`GET` shows `X-Accepted-Github-Permissions: contents=read`; writes need **Contents: Read & write**
  on these repositories).

## New upstream movement & policy fix

- Since the first audit (~40 min earlier): **`context7` `master` +0/−1** and **`OpenHands` `main` +0/−3**
  also became clean fast-forwards (not included in `apply-both`).
- **`OmniRoute` `release/v3.8.56` +0/−10** is now correctly **excluded** from auto-fast-forward by a new
  `fast_forward_allowed` policy gate (`pin-release`, `reference-only`, `consolidate`, `replace-mirror`,
  `repair-patch` never auto-FF unless `allow_fast_forward: true`). Pin OmniRoute deploys to **`v3.8.55`**.
- Added regression test: when backup creation returns 403, `fork_audit.py` makes **zero** `PATCH` calls.

## How to finish (either path runs the same tested scripts)

### Path A — fix GitHub access in Arena, then say "retry"
**Reconnect GitHub in Arena** / update the GitHub App installation so it has **Contents: Read & write**
on `khumop333-ops/marketingskills`, `khumop333-ops/starnet`, and `khumop333-ops/Dr.-Banner`
(optionally `context7` and `OpenHands` too). Then I can re-run both commands and paste the new SHAs,
backup refs, and compare links.

### Path B — run from your own terminal (your `gh` user session has write access)
From a checkout/copy of this `we` workspace containing `agent-stack/`:

```bash
# 1) Approved fast-forwards (backup ref first, non-force, post-update SHA check)
python3 agent-stack/scripts/fork_audit.py khumop333-ops \
  --rules agent-stack/stack-rules.json \
  --apply --yes \
  --repo khumop333-ops/marketingskills \
  --repo khumop333-ops/starnet

# Optional: also add the two upstreams that moved today (not in your original approval):
#   --repo khumop333-ops/context7 --repo khumop333-ops/OpenHands

# 2) Approved Dr.-Banner fork update (dry-run first if you want; then --yes)
python3 agent-stack/scripts/publish_dr_banner.py --repo khumop333-ops/Dr.-Banner
python3 agent-stack/scripts/publish_dr_banner.py --repo khumop333-ops/Dr.-Banner --yes \
  --json-out agent-stack/reports/dr-banner-publish-result.json
```

Both scripts are stdlib-only, idempotent where already applied, refuse unexpected base commits, never
force-push, and keep pre-change backup branches. Full details: [`remote-status.json`](remote-status.json)
and [`dr-banner-publish-plan.json`](dr-banner-publish-plan.json).
