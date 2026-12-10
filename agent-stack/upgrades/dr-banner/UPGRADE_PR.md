# Dr.-Banner v0.7.0 upgrade — PR write-up & apply guide

- **Upstream:** `raingurutrowel/Dr.-Banner` (0 stars, 0 releases; fork: `khumop333-ops/Dr.-Banner`, in sync at base)
- **Base commit:** `7671e41da4f6b5d9ec26ecdbb30295f6250ac142`
- **License:** MIT (preserved)
- **Status (2026-12-10 09:53 UTC):** built & verified; you chose **update my fork** (no upstream PR yet). Live dry-run against `khumop333-ops/Dr.-Banner@7671e41d` passed (**57 upserts / 0 deletes / 3 unchanged**); live write is blocked by Arena GitHub App `403 Resource not accessible by integration` (needs Contents: Read & write). One-command publish: `python3 agent-stack/scripts/publish_dr_banner.py --repo khumop333-ops/Dr.-Banner --yes` (creates `refs/heads/backup/pre-v0.7.0-20261210-7671e41d` first, non-force update, verifies all 60 remote blobs). Upstream PR body below remains ready if you later choose **upstream PR**.

## Suggested PR title

`fix(host): make v0.7.0 CLI + built-in plugins runnable, add QA/tests, remove fake .exe redirect`

## Suggested PR body

```markdown
## Summary

The `main` branch currently cannot run end-to-end (`utils/config_loader.py` stops mid-statement at
`caps = raw`; `utils/manifest_io.py`, `utils/logging_setup.py`, `utils/timer.py`, `extensions/`, and
`tests/` are absent, so `python -m core.host` fails with `SyntaxError` / `ModuleNotFoundError`).
Meanwhile `README.md` and `index.html` advertise a `v2.4.1` GPU/diffusion Windows `.exe` that does not
exist in this codebase — and `index.html` ("Release Hub", "145 MB", "Digitally signed")
**auto-redirects after 8 seconds and on click to `https://gitscore.cc`**.

This PR makes the actual Python/Pillow plugin host work end-to-end as **v0.7.0**, removes the
external redirect page, and adds automated QA + tests + CI.

## Security note

- Replaces `index.html` with a static project page: **no scripts, countdown, external requests, or
  redirect to `gitscore.cc`**. Anyone who previously downloaded an `.exe` via that page should treat
  it as untrusted; this repo publishes no binaries.
- Documents honestly in `SECURITY.md` that `HostContext` guards host-mediated I/O helpers; plugins
  are still in-process Python (not an OS sandbox). Removes unimplemented claims (interactive
  `net:http` prompt, mid-session auto-disable) and replaces the placeholder security email with
  GitHub private vulnerability reporting.

## What changed

- **Host & config:** complete `config_loader.py` + add `manifest_io.py`, `logging_setup.py`,
  `timer.py`; load `config/presets.toml` before extensions; reject absolute/`..`/NUL/Windows
  drive/UNC paths; bump host/plugin API to `0.7` (accepts `0.6` manifests).
- **Loader:** load `<workspace>/extensions/<name>/plugin.py` by resolved file path (a `--workspace`
  can no longer silently reuse a same-named module from `sys.path`/`sys.modules`), require
  `manifest.name == directory`, intersect `manifest.capabilities ∩ config [capabilities]`
  (default deny), and surface `PluginSandboxError` during `register()` as `PluginLoadError`.
- **Built-in plugins:** `ad_creative_copygen` (`default`, `passthrough`, `offer_first` — no invented
  prices/discounts, no meaning-flipping character truncation), `ad_creative_styler` (`swiss_grid`,
  `warm_editorial`), `ad_creative_brandkit` (fictional `northstar-demo`/`mzansi-demo` +
  `assets/brand_kits/<id>.toml`, `fs:read`), `ad_creative_exporter` (deterministic PNG/JPEG/WebP).
- **Composer & planner:** aspect-driven layouts (landscape, banner, square, portrait, skyscraper,
  tall, Story), optional brand logo on compact brand rows, aspect-preserving cover-cropped hero
  assets, measured subhead grouping under wrapped headlines, larger social type scale, clean dark-bg
  ring tints, borderless rounded-rect corner fix, tall-header safe-area fix, deduplicated `all`
  bundle (12 unique sizes incl. X `1600x900`), strictest weight cap & Story UI clear zone merging
  (top 14% / bottom 20%).
- **Contracts:** rename shadowing field to `copy_block` with backward-compatible alias `"copy"`
  (`populate_by_name=True`); `ExportFormat(StrEnum)`.
- **QA & reproducibility:** WCAG 2.1 contrast per element against solid fill with disclosed
  auto-repair; box-aware wrap/shrink; zero/sub-line boxes with non-empty copy now fail (`fits=False`)
  instead of silently vanishing as `PASS`; dropped-copy, text-overlap, safe-area, blank-canvas,
  brand-lock neutral disclosures, font-fallback disclosures, and placement weight caps
  (Google Display <= 150 KiB). `manifest.json` `reproducibility.core_sha256` excludes wall clock,
  `duration_ms`, and absolute output `path`. Pillow 14 `getdata` deprecation addressed.
- **Network helper:** `ctx.fetch` requires `net:http`, allows `http(s)` only, blocks redirects, and
  enforces the 5 MiB cap while streaming (both `Content-Length` pre-check and chunked ceiling),
  converting `httpx.HTTPError` to `PluginSandboxError`.
- **Docs & CI:** honest `README.md` (real CLI, brief schema, bundles, exit codes, QA limits,
  determinism conditions), updated `CONTRIBUTING.md` (Python 3.11+, Ruff 110, mypy + `pydantic.mypy`),
  fictional `examples/` CSV + JSON, example brand kit, and `.github/workflows/ci.yml` (3.11 & 3.12).

## Verification

- `pytest -q`: **52 passed** (config/manifests, WCAG reference math, text fit incl. zero-height
  regression, font resolution, sandbox traversal/drive/UNC/write roots, streamed `fetch` caps &
  redirect/timeout handling without real network, duplicate hooks, per-workspace plugin loading,
  strict vs non-strict plugin failure, CSV/JSON/inline briefs, duplicate IDs, byte determinism &
  `core_sha256`, all 5 presets, all bundles, Story UI clear zones, GDN weight caps, hero cover-crop,
  tiny-canvas strict-QA failure, exporter magic bytes, CLI exit codes).
- `ruff check .` & `ruff format --check .`: clean (45 files).
- `mypy core contracts handlers services models utils extensions`: clean (37 source files).
- `--offers examples/offers.example.csv --bundle all --format png --strict-qa`: **48/48 QA PASS**
  (2 fictional offers × 12 sizes × A/B).
- `--brief examples/brief.example.json --bundle google-display --format webp --strict-qa`:
  **12/12 QA PASS** (8,564–12,350 B each vs 153,600 B cap). CSV GDN run: **24/24 QA PASS**.
- Visually inspected `300x250`, `728x90`, `160x600`, `1200x628`, `1080x1080`, `1080x1920`, `1600x900`.
  Warnings on demo runs are disclosed brand-lock neutral legibility overrides (`#FFFFFF` on dark
  brand bar, muted body neutral), not silent failures.

## Boundaries / not claimed

- No `.exe`, GUI, GPU/diffusion renderer, or built-in LLM is added; layout is deterministic Pillow
  composition. Cross-OS byte identity requires pinned Pillow + redistributable brand TTF/OTFs under
  `assets/fonts/`. QA checks solid-fill contrast & geometry, not ad-network approval, legal
  compliance, or legibility over arbitrary busy user photos. Ad-slot specs (e.g. GDN 150 KiB) should
  still be re-checked against current network docs at trafficking time.
```

## How to apply / publish (only after approval)

Option A — inspect/run directly from this workspace (no GitHub mutation):

```bash
cd agent-stack/upgrades/dr-banner/repo
python3 -m venv /tmp/dr-banner-venv
/tmp/dr-banner-venv/bin/pip install -e ".[dev]"
/tmp/dr-banner-venv/bin/python -m core.host --offers examples/offers.example.csv --bundle quick --out /tmp/dr-quick --strict-qa
```

Option B — apply the patch onto a fresh clone of `khumop333-ops/Dr.-Banner` (base `7671e41d`):

```bash
# Run where you want the working clone; review before pushing.
git clone https://github.com/khumop333-ops/Dr.-Banner.git
cd Dr.-Banner
git rev-parse HEAD   # expect 7671e41da4f6b5d9ec26ecdbb30295f6250ac142
git apply --check /path/to/agent-stack/upgrades/dr-banner/dr-banner-v0.7.0.patch
git apply /path/to/agent-stack/upgrades/dr-banner/dr-banner-v0.7.0.patch
```

Then create a feature branch in that separate clone, commit, push to `khumop333-ops/Dr.-Banner`,
and open the PR to `raingurutrowel/Dr.-Banner` with the body above. (Not done from this Arena
session because this session is pinned to `we` branch `arena/da50cbf6-we`, and remote pushes/PRs
on other repos need your explicit go-ahead.)
