"""Plugin host entrypoint: boots config, loads extensions, runs CLI and QA gate."""

from __future__ import annotations

import argparse
import dataclasses
import logging
import sys
from pathlib import Path

from contracts.errors import AdBannerError, PluginLoadError
from core.context import HostContext
from core.loader import LoadedPlugin, PluginLoader
from core.registry import HookRegistry
from models.brief import CreativeBrief, parse_size_list
from services.render_pipeline import BatchReport, RenderPipeline
from services.variant_planner import bundle_names, bundle_slots
from utils.config_loader import HostConfig, load_config, load_presets
from utils.logging_setup import configure_logging

log = logging.getLogger("ad_banner.host")


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="ad-banner-gen",
        description="Deterministic brand-locked banner batch generator with contrast/overflow/weight QA.",
    )
    p.add_argument(
        "--workspace",
        type=Path,
        default=None,
        help="workspace containing config/, assets/, extensions/ (default: checkout or cwd)",
    )
    p.add_argument(
        "--config", default=None, help="path to plugins.toml (default: <workspace>/config/plugins.toml)"
    )
    p.add_argument("--list-plugins", action="store_true")
    p.add_argument("--list-presets", action="store_true")
    p.add_argument("--list-bundles", action="store_true")
    p.add_argument("--list-brand-kits", action="store_true")

    inputs = p.add_argument_group("inputs")
    inputs.add_argument(
        "--render", metavar="PRESET", default=None, help="render a demo preview of one style preset"
    )
    inputs.add_argument(
        "--brief",
        action="append",
        default=[],
        metavar="FILE.json",
        help="brief JSON file (object, list, or {'offers': [...]}); repeatable",
    )
    inputs.add_argument(
        "--offers", action="append", default=[], metavar="FILE.csv", help="CSV of offer briefs; repeatable"
    )
    inputs.add_argument("--offer-id", default=None)
    inputs.add_argument("--headline", default="")
    inputs.add_argument("--subhead", default="")
    inputs.add_argument(
        "--offer", default="", help="offer/value line (used as headline when --headline omitted)"
    )
    inputs.add_argument("--audience", default="")
    inputs.add_argument("--cta", default="Learn more")
    inputs.add_argument("--legal", default="", help="terms / 18+ / disclaimer line supplied by you")
    inputs.add_argument("--alt-headline", default="")
    inputs.add_argument("--alt-cta", default="")
    inputs.add_argument(
        "--hero",
        default=None,
        help="hero image path relative to assets/, e.g. heroes/bike.png (cover-cropped)",
    )

    render = p.add_argument_group("render & QA")
    render.add_argument("--preset", default=None, help="override style preset for all briefs")
    render.add_argument(
        "--brand-kit", default=None, help="override brand kit id (assets/brand_kits/<id>.toml or builtin)"
    )
    render.add_argument("--bundle", default=None, help=f"placement bundle: {', '.join(bundle_names())}")
    render.add_argument(
        "--sizes", default=None, help="comma-separated custom sizes, e.g. 300x250,728x90 (overrides bundle)"
    )
    render.add_argument(
        "--format", default=None, help="png, jpeg, webp or comma list (default: brief format or png)"
    )
    render.add_argument(
        "--out", type=Path, default=None, help="output directory (default: <workspace>/renders/<run>)"
    )
    render.add_argument(
        "--seed",
        type=int,
        default=None,
        help="deterministic seed (default: [host].deterministic_default_seed)",
    )
    render.add_argument(
        "--ab", action="store_true", help="emit B variant when brief has alt_headline/alt_cta/offer angle"
    )
    render.add_argument(
        "--strict-qa",
        action="store_true",
        help="exit 1 if any variant fails contrast, overflow, safe-area, blank-canvas, or weight QA",
    )
    render.add_argument(
        "--no-strict-plugins", action="store_true", help="log plugin load failures instead of failing fast"
    )
    render.add_argument("--trace", action="store_true")
    return p.parse_args(argv)


def resolve_workspace(explicit: Path | None) -> Path:
    if explicit is not None:
        return explicit.expanduser().resolve()
    cwd = Path.cwd()
    if (cwd / "config" / "plugins.toml").is_file():
        return cwd
    return Path(__file__).resolve().parent.parent


def boot_host(
    workspace: Path, config_path: Path | None, *, strict_override: bool | None = None
) -> tuple[HostConfig, HostContext, HookRegistry, list[LoadedPlugin]]:
    cfg_file = config_path or (workspace / "config" / "plugins.toml")
    if config_path is not None and not config_path.is_file() and not config_path.is_absolute():
        alt = workspace / config_path
        if alt.is_file():
            cfg_file = alt
    cfg = load_config(cfg_file)
    if strict_override is not None:
        cfg = dataclasses.replace(cfg, strict_plugins=strict_override)
    ctx = HostContext.from_config(workspace, cfg)
    registry = HookRegistry()

    # Host owns config/: built-in TOML presets register before third-party extensions.
    for name, preset in load_presets(workspace / cfg.presets_path).items():
        registry.add_style_preset(name, preset, owner="host:presets.toml")

    loader = PluginLoader(ctx=ctx, registry=registry, config=cfg)
    loaded = loader.load_all()
    log.info("loaded %d plugins: %s", len(loaded), ", ".join(p.name for p in loaded) or "(none)")
    if loader.failures and cfg.strict_plugins:
        detail = "; ".join(f"{f.short_name}: {f.error}" for f in loader.failures)
        raise PluginLoadError(f"enabled plugin(s) failed to load: {detail}")
    return cfg, ctx, registry, loaded


def _collect_briefs(args: argparse.Namespace) -> tuple[list[CreativeBrief], str]:
    briefs: list[CreativeBrief] = []
    for raw in args.brief:
        briefs.extend(CreativeBrief.load_json(Path(raw)))
    for raw in args.offers:
        briefs.extend(CreativeBrief.load_csv(Path(raw)))
    if args.headline.strip() or args.offer.strip():
        briefs.append(
            CreativeBrief.from_mapping(
                {
                    "offer_id": args.offer_id or "cli-offer",
                    "headline": args.headline,
                    "subhead": args.subhead,
                    "offer": args.offer,
                    "audience": args.audience,
                    "cta": args.cta,
                    "legal": args.legal,
                    "alt_headline": args.alt_headline,
                    "alt_cta": args.alt_cta,
                    "hero_asset": args.hero or "",
                    "preset": args.preset or "flat_minimal",
                    "brand_kit": args.brand_kit or "",
                    "bundle": args.bundle or "quick",
                    "ab_test": args.ab,
                }
            )
        )
    if briefs:
        return briefs, "batch"
    if args.render:
        return [CreativeBrief.from_preset(args.render)], f"preset-{args.render}"
    raise AdBannerError(
        "nothing to do: pass --offers offers.csv, --brief brief.json, "
        "--headline/--offer, --render PRESET, or a --list-* flag"
    )


def _print_report(report: BatchReport) -> None:
    for r in report.results:
        status = "PASS" if r.qa.get("passed") else "FAIL"
        print(
            f"{r.output_path}\t{r.width}x{r.height}\tv{r.variant}\t{r.bytes_written}B\t{r.duration_ms}ms\tQA={status}"
        )
    for err in report.errors:
        print(f"ERROR\t{err['offer_id']}\t{err['error']}", file=sys.stderr)
    failed = len(report.qa_failed)
    print(
        f"\nRendered {len(report.results)} file(s): "
        f"{len(report.results) - failed} QA pass, {failed} QA fail, "
        f"{report.warning_count} warning(s), {len(report.errors)} brief error(s).",
        file=sys.stderr,
    )
    print(f"Manifest:  {report.manifest_path}", file=sys.stderr)
    print(f"QA report: {report.qa_report_path}", file=sys.stderr)
    for r in report.qa_failed[:10]:
        print(
            f"  QA FAIL {r.offer_id} {r.slot} v{r.variant}: {'; '.join(r.qa.get('failures', []))}",
            file=sys.stderr,
        )


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    configure_logging(trace=args.trace)
    try:
        workspace = resolve_workspace(args.workspace)
        cfg_path = Path(args.config) if args.config else None
        strict_plugins = False if args.no_strict_plugins else None
        cfg, ctx, registry, loaded = boot_host(workspace, cfg_path, strict_override=strict_plugins)

        if args.list_plugins:
            for p in loaded:
                print(
                    f"{p.name}\t{p.version}\t"
                    f"caps={','.join(p.capabilities) or 'none'}\thooks={','.join(p.hooks)}"
                )
        if args.list_presets:
            for name in registry.names()["preset"]:
                sp = registry.style_preset(name)
                print(f"{name}\tpalette={','.join(sp.palette[:3])}\theadline={sp.headline_font}")
        if args.list_bundles:
            for bname in bundle_names():
                dims = ",".join(f"{s.width}x{s.height}" for s in bundle_slots(bname))
                print(f"{bname}\t{dims}")
        if args.list_brand_kits:
            from extensions.ad_creative_brandkit.plugin import BUILTIN_KITS

            for kid in sorted(BUILTIN_KITS):
                print(f"{kid}\tbuiltin")
            kit_dir = Path(ctx.assets_root) / "brand_kits"
            if kit_dir.is_dir():
                for f in sorted(kit_dir.glob("*.toml")):
                    print(f"{f.stem}\tassets/brand_kits/{f.name}")

        if args.list_plugins or args.list_presets or args.list_bundles or args.list_brand_kits:
            has_render_input = bool(
                args.render or args.brief or args.offers or args.headline.strip() or args.offer.strip()
            )
            if not has_render_input:
                return 0

        briefs, run_name = _collect_briefs(args)
        slots = parse_size_list(args.sizes) if args.sizes else ()
        formats = tuple(f.strip() for f in args.format.split(",") if f.strip()) if args.format else ()
        out_root = (
            args.out if args.out is not None else (workspace / cfg.render_root / run_name)
        ).expanduser()
        if not out_root.is_absolute():
            out_root = (Path.cwd() / out_root).resolve()
        seed = args.seed if args.seed is not None else cfg.deterministic_default_seed

        pipeline = RenderPipeline(registry=registry, ctx=ctx, seed=seed)
        report = pipeline.run_batch(
            briefs,
            out_root=out_root,
            preset_override=args.preset if not (args.headline.strip() or args.offer.strip()) else None,
            brand_override=args.brand_kit if not (args.headline.strip() or args.offer.strip()) else None,
            bundle_override=args.bundle,
            slots_override=slots,
            formats_override=formats,
            force_ab=args.ab,
        )
        _print_report(report)
        if report.errors or not report.results:
            return 1
        if args.strict_qa and report.qa_failed:
            return 1
        return 0
    except (AdBannerError, OSError, ValueError) as exc:
        if args.trace:
            log.exception("host failed")
        else:
            log.error("%s", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
