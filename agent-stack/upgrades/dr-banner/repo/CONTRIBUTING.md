# Contributing

Thanks for improving the generator. The host owns layout, QA, determinism, and asset/capability
plumbing; creative extensions (copy providers, extra style presets, brand-kit loaders, exporters)
live under `extensions/`.

## Dev setup

Requires **Python 3.11+** (CI tests 3.11 and 3.12).

```bash
python -m venv .venv
. .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Required checks before opening a PR

```bash
pytest -q
ruff check .
ruff format --check .
mypy core contracts handlers services models utils extensions
```

- Ruff line length is **110** (configured in `pyproject.toml`).
- mypy runs with `pydantic.mypy`, `check_untyped_defs`, `no_implicit_optional`,
  `warn_unused_ignores`, and `warn_redundant_casts`. New/changed functions must be annotated.
- Every behavior change needs a test in `tests/` (including failure paths, not just happy paths).
- Keep seeded renders deterministic: no wall-clock time, unseeded `random`, network calls, or
  environment-dependent metadata inside image bytes or `reproducibility.core_sha256`.

## Ground rules

- **Factual copy:** built-in copy providers must never invent prices, discounts, certifications,
  or claims, and must not hard-truncate characters in ways that flip meaning. Overflow belongs to
  box-aware fitting plus QA failure.
- **Honest docs:** README/SECURITY claims must match executable behavior. No fake installers,
  external download redirects, or unverified benchmark/GPU claims.
- **Fonts & logos:** only commit assets with redistribution rights; keep demo data clearly fictional.
- **Host vs extension:** add new copy styles/exporters as plugins rather than branching `core/host.py`.

## Adding a plugin

1. Create `extensions/ad_creative_<name>/manifest.toml`:
   - `[plugin].name` **must equal** the directory name (`^[a-z][a-z0-9_]*$`).
   - Set `api_version = "0.7"`, list narrow `capabilities`, and declare `hooks`.
2. Add `plugin.py` exposing either `register(registry)` or `register(registry, ctx)`.
   - Register hooks via `add_copy_provider`, `add_style_preset`, `add_brand_kit_loader`, `add_exporter`.
   - First registration wins; duplicate hook names fail with both owners named.
   - Use `ctx.read_asset` / `ctx.write_render` / `ctx.fetch` for host-guarded I/O.
3. Add the directory name to `[enabled].plugins` and `[capabilities]` in `config/plugins.toml`
   (effective caps = manifest ∩ config; default deny).
4. Verify with `python -m core.host --list-plugins` and add tests covering both granted and denied caps.
5. If you test with `--workspace <dir>`, copy/create `config/`, `assets/`, and `extensions/` there —
   the loader executes `<dir>/extensions/<name>/plugin.py` by path, not the host checkout's copy.

## Naming & style

- Domain terms: `canvas`, `variant`, `slot`, `preset`, `brand_kit`, `copy_block`, `export_format`.
- Comments explain non-obvious constraints (safe-area ratios, WCAG thresholds, determinism rules).
- Stdout is for CLI tables/paths; diagnostics go through `logging` on stderr.

## Reporting bugs

Open an issue with the host version, command/flags, seed, preset/brand kit, and the failing
`manifest.json` QA entry (redact client-confidential copy). Attach `--trace` output where useful.
For sandbox escapes or supply-chain issues, use private reporting per [SECURITY.md](SECURITY.md).
