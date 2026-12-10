# Dr.-Banner v0.7.0 upgrade bundle

Repaired, tested upgrade of `khumop333-ops/Dr.-Banner` (upstream `raingurutrowel/ai-ad-banner-creative-generator`),
based on `7671e41da4f6b5d9ec26ecdbb30295f6250ac142`.

**Publish status (2026-12-10 09:53 UTC):** you approved **update my fork**. A live dry-run against
`khumop333-ops/Dr.-Banner@main` (`7671e41d`) passed: **57 upserts / 0 deletes / 3 unchanged** (60 files),
backup `refs/heads/backup/pre-v0.7.0-20261210-7671e41d`. Live write is blocked only by Arena's GitHub App
token lacking `contents:write` on that repo; run once write access is granted (or in your own `gh` session):

```bash
python3 agent-stack/scripts/publish_dr_banner.py --repo khumop333-ops/Dr.-Banner        # dry-run
python3 agent-stack/scripts/publish_dr_banner.py --repo khumop333-ops/Dr.-Banner --yes  # backup + commit + verify
```

See `../../reports/remote-status.md` (when kept inside `agent-stack/upgrades/dr-banner/`) or
`agent-stack/reports/remote-status.md` from the `we` root.

| Path | What it is |
|---|---|
| `repo/` | Complete runnable v0.7.0 working tree (no `.git`, caches, or generated `renders/`) |
| `dr-banner-v0.7.0.patch` | Full patch vs `7671e41d`; verified with `git apply --check` on a pristine archive |
| `UPGRADE_PR.md` | Findings (incl. the `index.html` → `gitscore.cc` auto-redirect), PR title/body, apply steps |
| `samples/all-{manifest.json,QA_REPORT.md}` | `--bundle all` PNG run: **48/48 QA PASS** (2 fictional offers × 12 unique sizes × A/B) |
| `samples/gdn-{manifest.json,QA_REPORT.md}` | `google-display` WebP run: **12/12 QA PASS**, 8.5–12.4 KB vs 150 KiB cap |
| `samples/*.png`, `samples/*.webp` | Representative renders (`300x250`, `728x90`, `160x600`, `1200x628`, `1080x1080`, `1080x1920`, `1600x900`) |

Checks run in Python 3.11 (Pillow 13.0.0, Pydantic 2.14.4):
`pytest -q` → **52 passed** · `ruff check .` & `ruff format --check .` → clean ·
`mypy core contracts handlers services models utils extensions` → clean (37 files).

Quick try (writes only to `/tmp`):

```bash
python3 -m venv /tmp/dr-banner-venv
/tmp/dr-banner-venv/bin/pip install -e "agent-stack/upgrades/dr-banner/repo[dev]"
/tmp/dr-banner-venv/bin/python -m core.host \
  --workspace agent-stack/upgrades/dr-banner/repo \
  --offers agent-stack/upgrades/dr-banner/repo/examples/offers.example.csv \
  --bundle quick --format png --out /tmp/dr-quick --strict-qa
```

All sample brands/offers are fictional. See `repo/SECURITY.md` before enabling third-party plugins
and before ever downloading any `.exe` claiming to come from this project.
