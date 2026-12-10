"""Brief/CSV batch pipeline: brief -> variants -> copy -> canvas -> export -> QA manifest."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import logging
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from contracts.errors import AdBannerError, RenderError
from contracts.render_contract import CanvasSpec, ExportFormat, RenderRequest, RenderResult
from core import __version__
from core.context import HostContext
from core.registry import HookRegistry
from handlers.copy_handler import CopyHandler
from handlers.render_handler import RenderHandler
from models.brand_kit import BrandKit
from models.brief import CreativeBrief, slugify
from services.canvas_composer import CanvasComposer
from services.variant_planner import PlacementSlot, VariantPlanner
from utils.text_fit import FontResolver

log = logging.getLogger("ad_banner.pipeline")

_EXT = {"png": "png", "jpeg": "jpg", "webp": "webp"}


@dataclass
class BatchReport:
    out_root: Path
    seed: int
    results: list[RenderResult] = field(default_factory=list)
    errors: list[dict[str, str]] = field(default_factory=list)
    manifest_path: Path | None = None
    qa_report_path: Path | None = None

    @property
    def qa_failed(self) -> list[RenderResult]:
        return [r for r in self.results if not r.qa.get("passed", False)]

    @property
    def warning_count(self) -> int:
        return sum(len(r.qa.get("warnings", [])) for r in self.results)


class RenderPipeline:
    def __init__(self, registry: HookRegistry, ctx: HostContext, seed: int) -> None:
        self._registry = registry
        self._ctx = ctx
        self._seed = seed
        self._fonts = FontResolver(read_asset=ctx.read_asset)
        self._composer = CanvasComposer(registry=registry, ctx=ctx, seed=seed, font_resolver=self._fonts)
        self._render = RenderHandler(registry=registry, composer=self._composer, ctx=ctx)
        self._copy = CopyHandler(registry=registry)
        self._planner = VariantPlanner(seed=seed)

    def render_preset(self, preset_name: str, *, out_root: Path | None = None) -> list[RenderResult]:
        return self.render_brief(CreativeBrief.from_preset(preset_name), out_root=out_root)

    def _resolve_brand(self, kit_id: str | None) -> BrandKit | None:
        return self._registry.brand_kit(kit_id) if kit_id else None

    def render_brief(
        self,
        brief: CreativeBrief,
        *,
        out_root: Path | None = None,
        preset_override: str | None = None,
        brand_override: str | None = None,
        bundle_override: str | None = None,
        slots_override: tuple[tuple[int, int], ...] = (),
        formats_override: Sequence[str] = (),
        force_ab: bool = False,
    ) -> list[RenderResult]:
        preset_name = preset_override or brief.preset_name
        preset = self._registry.style_preset(preset_name)
        kit_id = brand_override or brief.brand_kit_id
        kit = self._resolve_brand(kit_id)
        if slots_override:
            brief = brief.with_slots(slots_override)
        slots: list[PlacementSlot] = self._planner.plan_slots(brief, bundle_override=bundle_override)
        formats = [f.lower() for f in (formats_override or brief.export_formats)]
        parsed_formats = []
        for f in formats:
            try:
                parsed_formats.append(ExportFormat(f))
            except ValueError as exc:
                raise RenderError(f"unsupported export format {f!r}; choose png, jpeg, webp") from exc

        root = out_root or (Path(self._ctx.render_root) / "latest")
        results: list[RenderResult] = []
        for variant_label, payload in brief.variants(force_ab=force_ab):
            copy_block = self._copy.generate(brief.copy_provider, payload)
            for slot in slots:
                for export_fmt in parsed_formats:
                    fmt = export_fmt.value
                    req_id = self._request_id(
                        brief, variant_label, preset_name, kit_id, slot, fmt, copy_block.model_dump()
                    )
                    canvas = CanvasSpec(
                        width=slot.width,
                        height=slot.height,
                        dpi=brief.dpi,
                        background=(
                            kit.palette[1]
                            if kit
                            else (preset.palette[1] if len(preset.palette) > 1 else "#FFFFFF")
                        ),
                    )
                    request = RenderRequest(
                        canvas=canvas,
                        copy_block=copy_block,
                        preset=preset,
                        brand_kit_id=kit_id,
                        seed=self._seed,
                        export_format=export_fmt,
                        hero_asset=brief.hero_asset,
                        slot=slot.name,
                        offer_id=brief.offer_id,
                        variant=variant_label,
                        weight_cap_bytes=slot.weight_cap_bytes,
                    )
                    filename = f"{slot.name}_{slot.width}x{slot.height}_v{variant_label}_{req_id}.{_EXT[fmt]}"
                    out_file = root / slugify(brief.offer_id) / filename
                    results.append(
                        self._render.handle(request, req_id, output_file=out_file, brand_kit=kit, slot=slot)
                    )
        return results

    def _request_id(
        self,
        brief: CreativeBrief,
        variant: str,
        preset: str,
        kit_id: str | None,
        slot: PlacementSlot,
        fmt: str,
        copy_map: dict[str, str],
    ) -> str:
        canonical = json.dumps(
            {
                "host": __version__,
                "seed": self._seed,
                "offer_id": brief.offer_id,
                "variant": variant,
                "preset": preset,
                "brand_kit": kit_id,
                "hero": brief.hero_asset,
                "slot": [slot.name, slot.width, slot.height],
                "format": fmt,
                "copy": copy_map,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]

    def run_batch(
        self,
        briefs: Sequence[CreativeBrief],
        *,
        out_root: Path,
        preset_override: str | None = None,
        brand_override: str | None = None,
        bundle_override: str | None = None,
        slots_override: tuple[tuple[int, int], ...] = (),
        formats_override: Sequence[str] = (),
        force_ab: bool = False,
    ) -> BatchReport:
        report = BatchReport(out_root=out_root, seed=self._seed)
        seen_ids: set[str] = set()
        for brief in briefs:
            if brief.offer_id in seen_ids:
                report.errors.append({"offer_id": brief.offer_id, "error": "duplicate offer_id in batch"})
                continue
            seen_ids.add(brief.offer_id)
            try:
                report.results.extend(
                    self.render_brief(
                        brief,
                        out_root=out_root,
                        preset_override=preset_override,
                        brand_override=brand_override,
                        bundle_override=bundle_override,
                        slots_override=slots_override,
                        formats_override=formats_override,
                        force_ab=force_ab,
                    )
                )
            except (AdBannerError, OSError, ValueError) as exc:
                log.error("offer %s failed: %s", brief.offer_id, exc)
                report.errors.append({"offer_id": brief.offer_id, "error": str(exc)})
        self.write_manifest(report)
        return report

    def write_manifest(self, report: BatchReport) -> Path:
        root = report.out_root.resolve()
        repo_root = Path(self._ctx.repo_root).resolve()
        items: list[dict[str, Any]] = []
        for r in report.results:
            out_p = Path(r.output_path)
            abs_file = out_p.resolve() if out_p.is_absolute() else (repo_root / out_p).resolve()
            rel_file = abs_file.relative_to(root).as_posix() if root in abs_file.parents else abs_file.name
            items.append(
                {
                    "request_id": r.request_id,
                    "offer_id": r.offer_id,
                    "variant": r.variant,
                    "slot": r.slot,
                    "width": r.width,
                    "height": r.height,
                    "format": r.format,
                    "path": r.output_path,
                    "file": rel_file,
                    "bytes": r.bytes_written,
                    "sha256": r.sha256,
                    "duration_ms": r.duration_ms,
                    "seed": report.seed,
                    "copy": r.copy_block.model_dump() if r.copy_block else None,
                    "qa": r.qa,
                }
            )
        repro_items = [{k: v for k, v in it.items() if k not in {"duration_ms", "path"}} for it in items]
        core_sha = hashlib.sha256(
            json.dumps(
                {
                    "host_version": __version__,
                    "seed": report.seed,
                    "items": repro_items,
                    "errors": report.errors,
                },
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
        manifest = {
            "schema_version": "1.0",
            "generated_at": dt.datetime.now(dt.UTC).replace(microsecond=0).isoformat(),
            "host_version": __version__,
            "seed": report.seed,
            "items": items,
            "errors": report.errors,
            "reproducibility": {
                "core_sha256": core_sha,
                "note": (
                    "Image bytes are deterministic for a fixed seed + brief + "
                    "Pillow version + resolved fonts. "
                    "Pin Pillow and bundle brand TTFs under assets/fonts/ for cross-machine byte identity; "
                    "core_sha256 excludes wall-clock time and duration_ms is informational only."
                ),
            },
            "summary": {
                "rendered": len(report.results),
                "qa_passed": len(report.results) - len(report.qa_failed),
                "qa_failed": len(report.qa_failed),
                "brief_errors": len(report.errors),
                "warnings": report.warning_count,
            },
        }
        root.mkdir(parents=True, exist_ok=True)
        manifest_path = root / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        qa_md_path = root / "QA_REPORT.md"
        qa_md_path.write_text(render_qa_markdown(manifest), encoding="utf-8")
        report.manifest_path = manifest_path
        report.qa_report_path = qa_md_path
        return manifest_path


def render_qa_markdown(manifest: dict[str, Any]) -> str:
    s = manifest["summary"]
    lines = [
        "# Creative QA report",
        "",
        f"Host: `v{manifest['host_version']}` · Seed: `{manifest['seed']}` · "
        f"Rendered: **{s['rendered']}** · QA pass: **{s['qa_passed']}** · QA fail: **{s['qa_failed']}** · "
        f"Brief errors: **{s['brief_errors']}** · Warnings: **{s['warnings']}**",
        "",
        "| Offer | Var | Slot | Size | Format | Bytes | QA | Min contrast | Findings |",
        "|---|---|---|---|---|---:|---|---:|---|",
    ]
    for item in manifest["items"]:
        qa = item["qa"]
        ratios = [c["ratio"] for c in qa.get("contrast", [])]
        min_c = f"{min(ratios):.2f}:1" if ratios else "—"
        notes = [*qa.get("failures", []), *qa.get("warnings", [])]
        note_text = "; ".join(notes).replace("|", "\\|") if notes else "—"
        lines.append(
            f"| {item['offer_id']} | {item['variant']} | {item['slot']} | {item['width']}×{item['height']} | "
            f"{item['format']} | {item['bytes']:,} | "
            f"{'PASS' if qa['passed'] else 'FAIL'} | {min_c} | {note_text} |"
        )
    if manifest["errors"]:
        lines.extend(["", "## Brief errors", ""])
        for err in manifest["errors"]:
            lines.append(f"- `{err['offer_id']}`: {err['error']}")
    lines.extend(
        [
            "",
            "## What QA checks",
            "",
            "- WCAG 2.1 contrast per text element against its solid fill "
            "(4.5:1 body/legal, >=3.0:1 large display/CTA, brand `min_contrast` respected).",
            "- Text fit inside each allocated box (auto-wrap + shrink to min size; "
            "any residual overflow/truncation fails QA).",
            "- No supplied copy block silently dropped; no overlapping text boxes; "
            "all copy inside safe area (including Story top/bottom UI clear zones).",
            "- Non-blank canvas check, brand palette lock report (neutral legibility overrides "
            "disclosed), and placement file-weight cap (Google Display <= 150 KiB).",
            "- Font fallback disclosure: requested vs resolved font "
            "(`asset`, `system`, or `pillow-builtin`).",
            "",
        ]
    )
    return "\n".join(lines)
