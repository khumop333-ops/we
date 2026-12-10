"""Maps a RenderRequest onto composer, exporter, sandboxed output, and QA."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from contracts.render_contract import RenderRequest, RenderResult
from core.context import HostContext
from core.registry import HookRegistry
from models.brand_kit import BrandKit
from services.canvas_composer import CanvasComposer
from services.qa import build_qa
from services.variant_planner import PlacementSlot
from utils.timer import Stopwatch

log = logging.getLogger("ad_banner.handler.render")


class RenderHandler:
    def __init__(self, registry: HookRegistry, composer: CanvasComposer, ctx: HostContext) -> None:
        self._registry = registry
        self._composer = composer
        self._ctx = ctx

    def handle(
        self,
        request: RenderRequest,
        request_id: str,
        *,
        output_file: Path,
        brand_kit: BrandKit | None = None,
        slot: PlacementSlot | None = None,
    ) -> RenderResult:
        fmt = request.export_format.value
        exporter = self._registry.exporter(fmt)

        with Stopwatch() as sw:
            art = self._composer.compose(request, brand_kit=brand_kit, slot=slot)
            payload = exporter(art.image, fmt)
            rel_out = self._ctx.write_host_output(output_file, payload)

        qa = build_qa(
            image=art.image,
            background=art.background,
            contrasts=art.contrasts,
            text_blocks=art.text_blocks,
            supplied_blocks=art.supplied_blocks,
            boxes=art.boxes,
            safe_rect=art.safe_rect,
            safe_area=art.safe_area,
            brand_palette=art.brand_palette,
            brand_locked=art.brand_locked,
            neutrals_used=art.neutrals_used,
            bytes_written=len(payload),
            weight_cap_bytes=request.weight_cap_bytes,
        )
        return RenderResult(
            request_id=request_id,
            output_path=rel_out,
            width=art.image.width,
            height=art.image.height,
            bytes_written=len(payload),
            duration_ms=sw.elapsed_ms,
            sha256=hashlib.sha256(payload).hexdigest(),
            format=fmt,
            slot=request.slot,
            offer_id=request.offer_id,
            variant=request.variant,
            copy_block=request.copy_block.model_copy(),
            qa=qa,
        )
