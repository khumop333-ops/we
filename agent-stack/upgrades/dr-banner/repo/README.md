# AI Ad Banner Creative Generator

Deterministic, local **banner & paid-social batch generator** with a capability-scoped
plugin host, brand kits, A/B offer angles, and automated creative QA
(WCAG contrast, text-fit/overflow, safe-area & Story UI clear zones, dropped-copy,
blank-canvas, and placement file-weight caps).

**Version:** `0.7.0` · **License:** MIT · **Python:** 3.11+ · **Runs on:** Linux, macOS, Windows

> **What this repository actually is:** a Python/Pillow CLI and plugin host.
> There is **no** Windows `.exe`, GPU/diffusion model, desktop GUI, or built-in LLM in this repo.
> Earlier docs and `index.html` described a `v2.4.1` Windows installer and redirected to an
> external download domain; none of that existed in the codebase, and the redirect page has
> been removed. Rendering here is deterministic vector/raster composition in Pillow; copy
> providers use only the facts you supply (or an external model behind a plugin you write).

---

## What it does

- **One brief (or CSV/JSON batch) → every placement size**, laid out by aspect ratio
  (landscape, wide banner, square, portrait, skyscraper, tall, Story) rather than scaled blindly.
- **Brand kits** lock primary/surface/accent/ink palettes, safe-area ratio, minimum contrast,
  font preferences, and an optional transparent PNG logo. Neutral legibility overrides
  (e.g. white text on a dark brand bar) are disclosed in QA.
- **A/B variants** from your supplied `alt_headline` / `alt_cta` / `offer` angle — never
  invented prices, discounts, or claims, and never mid-sentence character truncation that
  could drop words like *"not"* or *"up to"*.
- **Hero images** from `assets/heroes/...` are aspect-preserving **cover-cropped**, never stretched.
- **Per-file QA + batch manifest**: every run writes `manifest.json` (SHA-256 per image,
  contrast ratios, text-fit metrics, safe-area checks, warnings/failures, and a timing-free
  `reproducibility.core_sha256`) plus a human-readable `QA_REPORT.md`.
- **Plugin host** with first-registration-wins hooks for copy providers, style presets,
  brand-kit loaders, and byte exporters. Effective capabilities are
  `manifest.capabilities ∩ config/plugins.toml [capabilities]` (default deny).

## Requirements & install

- Python **3.11+** (stdlib `tomllib`); no GPU, API key, or network access needed for built-ins.
- Runtime deps: `Pillow>=10.3`, `pydantic>=2.7`, `httpx>=0.27` (only used if a plugin calls `ctx.fetch`).
- Fonts: `Sans-Bold` / `Sans-Regular` resolve to installed DejaVu/Liberation system fonts or
  Pillow's scalable built-in font. For exact cross-machine brand typography, place licensed
  `.ttf`/`.otf` files under `assets/fonts/<Requested-Name>.ttf` (see **Fonts & determinism**).

```bash
python -m venv .venv
# Linux / macOS:
. .venv/bin/activate
# Windows (PowerShell): .venv\Scripts\Activate.ps1

pip install -e ".[dev]"
```

Running `python -m core.host ...` directly from a checkout works too, as long as the
runtime dependencies are installed in the active environment.

## Quickstart

```bash
# Inspect what the host loaded (tables on stdout; logs on stderr)
python -m core.host --list-plugins
python -m core.host --list-presets
python -m core.host --list-bundles
python -m core.host --list-brand-kits

# Batch render the fictional demo CSV (2 offers x 4 quick sizes x A/B = 16 PNGs)
python -m core.host \
  --offers examples/offers.example.csv \
  --bundle quick --format png \
  --out renders/quick --strict-qa

# JSON brief in small WebP for Google Display (<= 150 KiB per image)
python -m core.host \
  --brief examples/brief.example.json \
  --bundle google-display --format webp \
  --out renders/gdn --strict-qa

# Single inline offer with a custom size list and seed
python -m core.host \
  --offer-id spring-check \
  --headline "Ready for the morning commute?" \
  --subhead "Book a commuter bike check at our workshop." \
  --cta "Book a check" \
  --legal "In-store only; Ts & Cs apply." \
  --brand-kit example-client --preset flat_minimal \
  --sizes 300x250,728x90,1080x1080 \
  --seed 6767 --out renders/spring-check --strict-qa

# Preview one style preset without writing a brief
python -m core.host --render soft_gradient --out renders/preset-preview
```

All example brands, offers, and locations under `examples/`, `assets/brand_kits/`, and
`BUILTIN_KITS` are **fictional demo data**.

### Output layout

```text
<out>/
  manifest.json
  QA_REPORT.md
  <offer-slug>/
    <slot>_<W>x<H>_v<A|B>_<12-hex-request-id>.<png|jpg|webp>
```

### Exit codes

| Code | Meaning |
|---:|---|
| `0` | Rendered with no brief errors (and with `--strict-qa`, zero QA failures), or a `--list-*` command succeeded |
| `1` | One or more offers failed validation/IO (details in `manifest.json` `errors`), nothing rendered, or `--strict-qa` saw a QA failure |
| `2` | Usage/config error: missing/invalid `plugins.toml`, strict plugin load failure, empty/invalid CSV, or no input/list flag supplied |

## Placement bundles

| Bundle | Sizes | Notes |
|---|---|---|
| `quick` | `300x250`, `728x90`, `1080x1080`, `1200x628` | Fast 4-size smoke set |
| `google-display` | `300x250`, `336x280`, `728x90`, `970x250`, `160x600`, `300x600` | Enforces **150 KiB** per-file cap in QA (verify current Google Ads specs before trafficking) |
| `meta` | `1080x1080`, `1080x1350`, `1200x628`, `1080x1920` | `story-vertical` keeps copy out of top **14%** and bottom **20%** UI zones |
| `linkedin` | `1200x627`, `1080x1080` | Single-image + square |
| `x` | `1200x628`, `1600x900`, `1080x1080` | 1.91:1 website card, 16:9 single image, square |
| `all` | 12 unique sizes across the above | Shared dimensions are merged once; strictest cap / largest UI clear zone wins |

`--sizes 300x250,1200x628` (or `"sizes"` in a brief) overrides the bundle with custom
`custom-<W>x<H>` slots (1–8192 px per side). `--format` accepts `png`, `jpeg`, `webp`, or a
comma list such as `png,webp`.

## Brief schema (CSV & JSON)

`--brief` accepts a single object, a list of objects, or `{"<defaults>": ..., "offers": [...]}`.
`--offers` reads CSV rows with a header row. Both flags are repeatable and can be combined.
Duplicate `offer_id` values in one batch are reported as errors rather than overwriting output.

| Key (aliases) | Required | Default | Purpose |
|---|---|---|---|
| `offer_id` (`id`, `sku`) | no | `offer-001`… | Unique batch ID; slugified for the output subfolder |
| `headline` (`hook`) | one of `headline` / `offer` | `""` | Primary hook; never hard-truncated by character count |
| `offer` (`value_prop`, `promotion`) | see above | `""` | Value/offer line; fallback headline, or B-angle lead when `ab_test` |
| `subhead` (`support`, `body`) | no | `""` | Supporting line |
| `cta` | no | `"Learn more"` | Button label (set `""` in JSON/`passthrough` if unwanted) |
| `legal` (`disclaimer`, `terms`) | no | `""` | Terms / age / regulatory line supplied by you |
| `alt_headline` (`headline_b`), `alt_cta` (`cta_b`) | no | `""` | B-variant copy when `ab_test` / `--ab` is on |
| `ab_test` | no | `false` | Emit B when an alternate headline/CTA or offer angle differs from A |
| `brand_kit` (`brand_kit_id`) | no | none | Kit ID from `assets/brand_kits/<id>.toml` or `northstar-demo` / `mzansi-demo` |
| `preset` (`preset_name`) | no | `flat_minimal` | `flat_minimal`, `bold_retail`, `soft_gradient`, `swiss_grid`, `warm_editorial` |
| `copy_provider` | no | `default` | `default`, `passthrough`, `offer_first`, or a plugin-registered provider |
| `bundle` (`placement_bundle`) | no | `quick` | Placement bundle above |
| `sizes` (`canvas_slots`) | no | none | `"300x250,728x90"` or JSON list; overrides `bundle` |
| `max_variants` | no | none | Cap the number of slots planned for this brief (>= 1) |
| `formats` (`format`) | no | `"png"` | `"png"`, `"jpeg"`, `"webp"`, or comma list |
| `hero` (`hero_asset`, `image`) | no | none | Image path **relative to `assets/`**, e.g. `heroes/bike.png` |
| `audience`, `tone`, `locale`, `currency`, `dpi`, `copy_args` | no | `direct`, `en-ZA`, `ZAR`, `72` | Passed to copy providers (built-ins stay factual) |

CLI flags `--preset`, `--brand-kit`, `--bundle`, `--sizes`, `--format`, `--seed`, and `--ab`
override per-row settings for the whole invocation.

## Brand kits

Copy `assets/brand_kits/example-client.toml` to `assets/brand_kits/<client>.toml`
(`northstar-demo` and `mzansi-demo` are reserved built-in demo IDs):

```toml
[brand]
id = "acme"
label = "Acme Cycles"
# Order: primary, surface, accent, ink (3–8 hex colors)
palette = ["#1F3A2E", "#FAF9F5", "#B45309", "#1A2421"]
headline_font = "AcmeDisplay-Bold"     # -> assets/fonts/AcmeDisplay-Bold.ttf if present
body_font = "AcmeText-Regular"
# logo_asset = "logos/acme-mark.png"   # optional; rendered best on compact brand rows
safe_area_ratio = 0.06                 # 0.02–0.15 (Story UI clear zones still take precedence)
min_contrast = 4.5                     # brand text floor (WCAG AA)
```

If an accent fails contrast against its fill (e.g. yellow CTA fill with white label), the
composer tries your ink/primary or darkens/lightens to reach AA and **discloses every adjustment**
under `qa.contrast[].adjusted` in `manifest.json` and `QA_REPORT.md`.

## What QA checks (and what it does not)

Each variant records:

1. **WCAG 2.1 relative-luminance contrast** per element against its solid fill
   (`4.5:1` body/subhead/legal/brand floor, `>= 3.0:1` large display/CTA).
2. **Text fit** inside its allocated box after wrap + shrink to minimum size. Residual
   overflow, ellipsis truncation, or non-empty copy given a zero/sub-line box **fails QA**.
3. **Dropped-copy & layout bounds**: any supplied block with no rendered box, text-box
   overlaps (> 2 px²), or copy crossing canvas/safe-area bounds **fails QA**.
4. **Blank-canvas** heuristic (32×32 sample: >= 3 sampled colors and >= 5% non-background).
5. **File weight** against the placement cap (Google Display slots: `150 * 1024` bytes).
6. **Disclosures (warnings)**: auto contrast repairs, brand-lock neutral overrides, and
   non-`Sans-*` font fallbacks showing requested vs resolved font and source.

**Limits:** QA checks rendered geometry and solid-fill color math, not ad-network policy
approval, legal compliance, claim substantiation, or legibility over a busy user-supplied hero
photo (hero panels use solid/scrim geometry; always eyeball finals before spend).

## Fonts & determinism

- Fixed `seed` + brief + host version + Pillow version + resolved font bytes produce identical
  image bytes (exporters write no timestamps or text chunks). Tests verify byte-for-byte repeat
  runs and that `reproducibility.core_sha256` is independent of wall clock, `duration_ms`, and
  output directory.
- `core_sha256` still records resolved font names/sources and image SHA-256s. Across machines,
  system font differences change metrics, so **pin Pillow and commit brand TTF/OTF files under
  `assets/fonts/`** (with fonts you have redistribution rights for) when you need cross-OS byte identity.

## Architecture & plugins

```text
contracts/    RenderRequest/Result, CopyBlock, StylePreset, plugin Protocols, typed errors
models/       CreativeBrief (CSV/JSON/inline) and BrandKit validation
core/         HostContext (capability intersection + path checks), HookRegistry,
              PluginLoader (loads <workspace>/extensions/<name>/plugin.py by path), CLI host
handlers/     CopyHandler (provider dispatch) and RenderHandler (compose -> export -> QA)
services/     VariantPlanner (bundles), CanvasComposer (aspect-driven layout), QA, RenderPipeline
extensions/   ad_creative_copygen, ad_creative_styler, ad_creative_brandkit, ad_creative_exporter
utils/        TOML config/preset/manifest readers, WCAG color math, font resolver & text fit
```

The host loads `config/presets.toml` first, then `[enabled].plugins` in order.
**First registration wins**: a duplicate hook name raises `PluginLoadError` naming both owners.
With `strict_plugins = true` (default), any enabled plugin that fails to load aborts startup;
`--no-strict-plugins` logs the failure and continues without that plugin.

A minimal plugin (`extensions/ad_creative_example/manifest.toml` + `plugin.py`):

```toml
[plugin]
name = "ad_creative_example"     # must match the directory name
version = "0.1.0"
api_version = "0.7"              # 0.6 and 0.7 manifests accepted
capabilities = []                # request only what you need; also grant in config/plugins.toml
hooks = ["copy:short_za"]
```

```python
from typing import Any, Mapping


def short_za(brief: dict[str, Any]) -> Mapping[str, str]:
    return {
        "headline": str(brief.get("headline") or brief.get("offer") or "").strip(),
        "subhead": str(brief.get("subhead") or "").strip(),
        "cta": str(brief.get("cta") or "Learn more").strip(),
        "legal": str(brief.get("legal") or "").strip(),
    }


def register(registry: Any, ctx: Any = None) -> None:
    registry.add_copy_provider("short_za", short_za)
```

Enable it in `config/plugins.toml` under `[enabled].plugins` and add
`"ad_creative_example" = []` under `[capabilities]`.

**Security boundary:** `HostContext` enforces declared/granted capabilities on host-mediated
helpers (`read_asset` confined to `assets/`; `write_render` confined to `renders/` and `exports/`;
`fetch` requires `net:http` and `http(s)` URLs). Plugins are **in-process Python**, not an OS
sandbox — review any third-party plugin before enabling it. See [SECURITY.md](SECURITY.md).

## Development & verification

```bash
pytest -q
ruff check .
ruff format --check .
mypy core contracts handlers services models utils extensions
```

CI runs the same four commands on Python 3.11 and 3.12. Contributions: see
[CONTRIBUTING.md](CONTRIBUTING.md). License: [MIT](LICENSE).
