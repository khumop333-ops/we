"""Aspect-aware Pillow composer with safe areas, brand lock, and contrast guard."""

from __future__ import annotations

import io
import logging
import math
import random
from dataclasses import dataclass, field
from typing import Any

from PIL import Image, ImageDraw, ImageOps

from contracts.errors import PluginSandboxError, RenderError
from contracts.render_contract import RenderRequest, StylePreset
from core.context import HostContext
from core.registry import HookRegistry
from models.brand_kit import BrandKit
from services.variant_planner import PlacementSlot
from utils.color import contrast_ratio, ensure_contrast, mix_hex, relative_luminance
from utils.text_fit import FittedText, FontResolver, draw_fitted, fit_text

log = logging.getLogger("ad_banner.composer")

Rect = tuple[int, int, int, int]


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


@dataclass
class ComposeArtifacts:
    image: Image.Image
    background: str
    contrasts: list[dict[str, Any]] = field(default_factory=list)
    text_blocks: dict[str, FittedText] = field(default_factory=dict)
    boxes: dict[str, Rect] = field(default_factory=dict)
    supplied_blocks: set[str] = field(default_factory=set)
    safe_rect: Rect = (0, 0, 0, 0)
    safe_area: dict[str, int] = field(default_factory=dict)
    brand_palette: list[str] = field(default_factory=list)
    brand_locked: bool = False
    neutrals_used: list[str] = field(default_factory=list)


class _Painter:
    """Tracks contrast choices, fitted copy, and bounding boxes for one canvas."""

    def __init__(
        self,
        image: Image.Image,
        request: RenderRequest,
        kit: BrandKit | None,
        resolver: FontResolver,
        rng: random.Random,
    ) -> None:
        self.image = image
        self.draw = ImageDraw.Draw(image)
        self.request = request
        self.preset: StylePreset = request.preset
        self.kit = kit
        self.resolver = resolver
        self.rng = rng
        pal = list(kit.palette) if kit else [c for c in request.preset.palette]
        while len(pal) < 3:
            pal.append(("#F8FAFC", "#38BDF8")[len(pal) - 1] if len(pal) == 1 else "#38BDF8")
        self.primary = pal[0]
        self.surface = pal[1]
        self.accent = pal[2]
        self.ink = pal[3] if len(pal) > 3 else "#0F172A"
        self.preferred_inks = tuple(pal[3:]) if len(pal) > 3 else ()
        self.min_ratio = kit.min_contrast if kit else 4.5
        self.art = ComposeArtifacts(
            image=image,
            background=self.surface,
            brand_palette=pal,
            brand_locked=kit is not None,
        )
        for name, val in (
            ("headline", request.copy_block.headline),
            ("subhead", request.copy_block.subhead),
            ("cta", request.copy_block.cta),
            ("legal", request.copy_block.legal),
        ):
            if val.strip():
                self.art.supplied_blocks.add(name)

    @property
    def headline_font(self) -> str:
        return self.kit.headline_font if self.kit else self.preset.headline_font

    @property
    def body_font(self) -> str:
        return self.kit.body_font if self.kit else self.preset.body_font

    def text_color(self, element: str, fg: str, bg: str, *, large: bool = False) -> str:
        minimum = max(3.0, self.min_ratio - 1.5) if large else self.min_ratio
        choice = ensure_contrast(fg, bg, preferred=self.preferred_inks, min_ratio=minimum)
        if self.art.brand_locked and choice.color not in self.art.brand_palette:
            self.art.neutrals_used.append(choice.color)
        self.art.contrasts.append(
            {
                "element": element,
                "color": choice.color,
                "background": choice.background,
                "original_color": choice.original_color,
                "ratio": choice.ratio,
                "min_ratio": choice.min_ratio,
                "adjusted": choice.adjusted,
                "passed": choice.passed,
            }
        )
        return choice.color

    def put_text(
        self,
        name: str,
        text: str,
        rect: Rect,
        *,
        bg: str,
        preferred_fg: str,
        font_name: str,
        max_size: int,
        min_size: int,
        max_lines: int | None = None,
        line_height: float = 1.16,
        large: bool = False,
        x: int | None = None,
        y: int | None = None,
    ) -> FittedText:
        x0, y0, x1, y1 = rect
        bw = max(1, x1 - x0)
        bh = max(0, y1 - y0)
        fitted = fit_text(
            self.draw,
            text,
            box_width=bw,
            box_height=bh,
            resolver=self.resolver,
            requested_font=font_name,
            max_size=max_size,
            min_size=min_size,
            max_lines=max_lines,
            line_height=line_height,
        )
        fg = self.text_color(name, preferred_fg, bg, large=large)
        draw_fitted(self.draw, fitted, x=x0 if x is None else x, y=y0 if y is None else y, fill=fg)
        self.art.text_blocks[name] = fitted
        self.art.boxes[name] = rect
        return fitted


class CanvasComposer:
    def __init__(
        self,
        registry: HookRegistry,
        ctx: HostContext,
        seed: int,
        font_resolver: FontResolver | None = None,
    ) -> None:
        self.registry = registry
        self.ctx = ctx
        self.seed = seed
        self.fonts = font_resolver or FontResolver(read_asset=ctx.read_asset)

    def compose(
        self,
        request: RenderRequest,
        *,
        brand_kit: BrandKit | None = None,
        slot: PlacementSlot | None = None,
    ) -> ComposeArtifacts:
        w, h = request.canvas.width, request.canvas.height
        kit = brand_kit
        if kit is None and request.brand_kit_id:
            kit = self.registry.brand_kit(request.brand_kit_id)

        rng = random.Random(f"{request.seed}:{request.offer_id}:{request.variant}:{request.slot}:{w}x{h}")
        img = Image.new("RGB", (w, h), request.canvas.background)
        p = _Painter(img, request, kit, self.fonts, rng)
        ratio = w / max(1, h)
        base_pad_ratio = kit.safe_area_ratio if kit else 0.06
        pad = _clamp(round(min(w, h) * base_pad_ratio), 6, 44)

        top_ui = round(h * slot.top_safe_ratio) if slot else 0
        bottom_ui = round(h * slot.bottom_safe_ratio) if slot else 0

        if slot and (slot.top_safe_ratio or slot.bottom_safe_ratio) and h > w:
            self._compose_story(p, pad, top_ui, bottom_ui)
        elif ratio >= 2.8:
            self._compose_wide(p, pad)
        elif ratio <= 0.55:
            self._compose_tall(p, pad)
        elif ratio >= 1.45:
            self._compose_landscape(p, pad)
        else:
            self._compose_standard(p, pad)

        p.art.safe_area = {
            "left": p.art.safe_rect[0],
            "top": p.art.safe_rect[1],
            "right": w - p.art.safe_rect[2],
            "bottom": h - p.art.safe_rect[3],
            "top_ui_clear": top_ui,
            "bottom_ui_clear": bottom_ui,
        }
        return p.art

    # ---- shared primitives -------------------------------------------------

    def _read_image(self, rel_path: str) -> Image.Image:
        try:
            raw = self.ctx.read_asset(rel_path)
        except (OSError, PluginSandboxError) as exc:
            raise RenderError(f"cannot read asset {rel_path!r}: {exc}") from exc
        try:
            img = Image.open(io.BytesIO(raw))
            img.load()
            return img
        except OSError as exc:
            raise RenderError(f"unsupported or corrupt image asset {rel_path!r}: {exc}") from exc

    def _visual_panel(self, p: _Painter, rect: Rect, *, radius: int = 0) -> None:
        x0, y0, x1, y1 = rect
        vw, vh = max(1, x1 - x0), max(1, y1 - y0)
        if p.request.hero_asset:
            src = self._read_image(p.request.hero_asset)
            panel = ImageOps.fit(
                src.convert("RGB"), (vw, vh), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5)
            )
        else:
            panel = self._procedural_art(p, vw, vh)
        if radius > 0 and min(vw, vh) > 4:
            mask = Image.new("L", (vw, vh), 0)
            ImageDraw.Draw(mask).rounded_rectangle(
                [0, 0, vw - 1, vh - 1], radius=min(radius, min(vw, vh) // 3), fill=255
            )
            p.image.paste(panel, (x0, y0), mask)
        else:
            p.image.paste(panel, (x0, y0))

    def _procedural_art(self, p: _Painter, w: int, h: int) -> Image.Image:
        style = str(p.preset.extras.get("style", p.preset.name))
        img = Image.new("RGB", (w, h), p.primary)
        d = ImageDraw.Draw(img)
        if style == "soft_gradient":
            end = mix_hex(p.primary, p.accent, 0.45)
            for x in range(w):
                d.line([(x, 0), (x, h)], fill=mix_hex(p.primary, end, x / max(1, w - 1)))
        dark_bg = relative_luminance(p.primary) < 0.4
        tint_a = mix_hex(p.primary, "#FFFFFF", 0.10 if dark_bg else 0.18)
        tint_b = mix_hex(p.primary, "#FFFFFF", 0.26) if dark_bg else mix_hex(p.primary, p.accent, 0.45)
        r = max(6, round(min(w, h) * p.rng.uniform(0.42, 0.62)))
        cx = round(w * p.rng.uniform(0.68, 0.86))
        cy = round(h * p.rng.uniform(0.30, 0.70))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tint_a)
        r2 = max(4, round(r * 0.62))
        cx2 = round(w * p.rng.uniform(0.45, 0.66))
        cy2 = round(h * p.rng.uniform(0.55, 0.85))
        d.ellipse(
            [cx2 - r2, cy2 - r2, cx2 + r2, cy2 + r2], outline=tint_b, width=max(1, round(min(w, h) * 0.04))
        )
        bar_w = max(3, round(w * 0.06))
        d.rounded_rectangle(
            [
                round(w * 0.10),
                round(h * 0.72),
                round(w * 0.10) + bar_w * 3,
                round(h * 0.72) + max(2, round(h * 0.05)),
            ],
            radius=2,
            fill=p.accent,
        )
        if style == "bold_retail":
            d.polygon(
                [(0, h), (round(w * 0.35), h), (round(w * 0.20), round(h * 0.82)), (0, round(h * 0.82))],
                fill=p.accent,
            )
        return img

    def _brand_row(self, p: _Painter, rect: Rect, *, bg: str, on_dark: bool = False) -> None:
        x0, y0, x1, y1 = rect
        h = max(1, y1 - y0)
        if p.kit and p.kit.logo_asset:
            logo = self._read_image(p.kit.logo_asset).convert("RGBA")
            logo.thumbnail((max(1, (x1 - x0) // 3), h), Image.Resampling.LANCZOS)
            p.image.paste(logo, (x0, y0 + max(0, (h - logo.height) // 2)), logo)
            p.art.boxes["brand"] = (x0, y0, x0 + logo.width, y1)
            return
        dot = max(4, min(h, round(h * 0.55)))
        cy = y0 + h // 2
        self.draw_accent_dot(p, x0, cy, dot)
        if p.kit and p.kit.label and (x1 - x0) > dot + 12:
            fg = "#FFFFFF" if on_dark else p.ink
            p.put_text(
                "brand",
                p.kit.label,
                (x0 + dot + max(4, dot // 2), y0, x1, y1),
                bg=bg,
                preferred_fg=fg,
                font_name=p.body_font,
                max_size=_clamp(round(h * 0.85), 8, 15),
                min_size=8,
                max_lines=1,
            )
        else:
            p.art.boxes["brand"] = rect

    @staticmethod
    def draw_accent_dot(p: _Painter, x: int, cy: int, dot: int) -> None:
        p.draw.rounded_rectangle(
            [x, cy - dot // 2, x + dot, cy + (dot + 1) // 2], radius=max(1, dot // 3), fill=p.accent
        )

    def _cta_button(self, p: _Painter, rect: Rect, *, panel_bg: str, full_width: bool = False) -> None:
        text = p.request.copy_block.cta.strip()
        if not text:
            return
        x0, y0, x1, y1 = rect
        rw, rh = max(1, x1 - x0), max(0, y1 - y0)
        max_font = _clamp(round(rh * 0.44), 9, 18)
        min_font = 8
        # Measure single-line width at max font to size the pill tightly.
        probe = fit_text(
            p.draw,
            text,
            box_width=rw,
            box_height=rh,
            resolver=p.resolver,
            requested_font=p.headline_font,
            max_size=max_font,
            min_size=min_font,
            max_lines=1,
        )
        pad_x = _clamp(round(rh * 0.42), 8, 22)
        pad_y = max(3, round(rh * 0.16))
        text_w = max(
            (math.ceil(p.draw.textlength(ln, font=probe.font)) for ln in probe.lines),
            default=0,
        )
        btn_w = rw if full_width else min(rw, max(text_w + 2 * pad_x, min(rw, round(rh * 2.4))))
        btn_h = rh
        bx1 = x0 + btn_w
        fill = p.accent
        border: str | None = None
        if contrast_ratio(fill, panel_bg) < 1.25:
            border = p.text_color("cta-border", p.ink, panel_bg)
        r = min(
            p.preset.corner_radius if p.preset.corner_radius > 0 else max(4, btn_h // 2),
            btn_h // 2,
            max(1, btn_w // 4),
        )
        if border:
            p.draw.rounded_rectangle([x0, y0, bx1 - 1, y1 - 1], radius=r, fill=fill, outline=border, width=1)
        else:
            p.draw.rounded_rectangle([x0, y0, bx1 - 1, y1 - 1], radius=r, fill=fill)
        p.put_text(
            "cta",
            text,
            (x0 + pad_x, y0 + pad_y, bx1 - pad_x, y1 - pad_y),
            bg=fill,
            preferred_fg="#FFFFFF",
            font_name=p.headline_font,
            max_size=max_font,
            min_size=min_font,
            max_lines=2 if full_width and rh >= 48 else 1,
            large=True,
        )
        p.art.boxes["cta_button"] = (x0, y0, bx1, y1)

    def _copy_column(
        self,
        p: _Painter,
        rect: Rect,
        *,
        bg: str,
        on_dark: bool,
        head_max: int,
        head_min: int,
        sub_max: int,
        sub_min: int,
        legal_max: int,
        cta_full: bool = False,
        brand: bool = True,
    ) -> None:
        x0, y0, x1, y1 = rect
        rw, rh = x1 - x0, y1 - y0
        fg = "#FFFFFF" if on_dark else p.ink
        sub_fg = mix_hex(fg, bg, 0.18) if not on_dark else "#FFFFFF"
        gap = _clamp(round(rh * 0.03), 3, 12)
        copy = p.request.copy_block

        brand_h = _clamp(round(rh * 0.09), 10, 26) if brand else 0
        legal_h = _clamp(round(rh * 0.12), 11, 34) if copy.legal.strip() else 0
        cta_h = _clamp(round(rh * 0.15), 24, 52) if copy.cta.strip() else 0

        y = y0
        if brand_h:
            self._brand_row(p, (x0, y, x1, min(y1, y + brand_h)), bg=bg, on_dark=on_dark)
            y += brand_h + gap

        bottom = y1
        if legal_h:
            ly0 = max(y, bottom - legal_h)
            p.put_text(
                "legal",
                copy.legal,
                (x0, ly0, x1, bottom),
                bg=bg,
                preferred_fg=sub_fg,
                font_name=p.body_font,
                max_size=legal_max,
                min_size=max(7, legal_max - 3),
                max_lines=2,
            )
            bottom = ly0 - gap
        if cta_h:
            cy0 = max(y, bottom - cta_h)
            self._cta_button(p, (x0, cy0, x1, bottom), panel_bg=bg, full_width=cta_full)
            bottom = cy0 - gap

        mid_h = max(0, bottom - y)
        has_sub = bool(copy.subhead.strip())
        max_lines_head = 4 if rw < 200 else (3 if rw < 360 else 3)
        max_lines_sub = 4 if rw < 200 else (3 if rw < 420 else 2)

        # Measure subhead first so it sits directly beneath the rendered headline,
        # instead of leaving dead air inside a fixed 58/42 split on large canvases.
        sub_fit: FittedText | None = None
        if has_sub:
            sub_budget = max(0, round(mid_h * 0.42))
            sub_fit = fit_text(
                p.draw,
                copy.subhead,
                box_width=rw,
                box_height=sub_budget,
                resolver=p.resolver,
                requested_font=p.body_font,
                max_size=sub_max,
                min_size=sub_min,
                max_lines=max_lines_sub,
            )
            if not sub_fit.fits:
                # Give an over-long subhead the full remaining budget test below;
                # reserve at least its min-size single line here and let QA judge fit.
                sub_fit = fit_text(
                    p.draw,
                    copy.subhead,
                    box_width=rw,
                    box_height=max(0, mid_h - max(14, head_min * 2)),
                    resolver=p.resolver,
                    requested_font=p.body_font,
                    max_size=sub_max,
                    min_size=sub_min,
                    max_lines=max_lines_sub,
                )

        reserved_sub = (sub_fit.block_height + gap) if (sub_fit and sub_fit.lines) else 0
        head_h = max(0, mid_h - reserved_sub)
        head_fit = p.put_text(
            "headline",
            copy.headline,
            (x0, y, x1, y + head_h),
            bg=bg,
            preferred_fg=fg,
            font_name=p.headline_font,
            max_size=head_max,
            min_size=head_min,
            max_lines=max_lines_head,
            line_height=1.12,
            large=True,
        )
        # Tighten recorded box to rendered height while retaining fit verdict against allocation.
        p.art.boxes["headline"] = (x0, y, x1, y + head_fit.block_height)

        if sub_fit is not None:
            sy0 = y + head_fit.block_height + (gap if head_fit.lines else 0)
            sub_fg_final = p.text_color("subhead", sub_fg, bg)
            draw_fitted(p.draw, sub_fit, x=x0, y=sy0, fill=sub_fg_final)
            p.art.text_blocks["subhead"] = sub_fit
            p.art.boxes["subhead"] = (x0, sy0, x1, sy0 + sub_fit.block_height)

    # ---- aspect layouts ----------------------------------------------------

    def _compose_wide(self, p: _Painter, pad: int) -> None:
        w, h = p.image.size
        p.draw.rectangle([0, 0, w, h], fill=p.primary)
        p.art.background = p.primary
        pad_x = _clamp(round(w * 0.03), 8, 30)
        pad_y = _clamp(round(h * 0.13), 6, 22)
        p.art.safe_rect = (pad_x, pad_y, w - pad_x, h - pad_y)

        copy = p.request.copy_block
        has_cta = bool(copy.cta.strip())
        cta_w = _clamp(round(w * 0.22), 76, 210) if has_cta else 0
        cta_h = _clamp(round(h * 0.46), 24, 46)
        gap = _clamp(round(w * 0.02), 8, 20)
        left_x1 = w - pad_x - (cta_w + gap if has_cta else 0)

        if has_cta:
            cx0 = w - pad_x - cta_w
            cy0 = (h - cta_h) // 2
            self._cta_button(p, (cx0, cy0, w - pad_x, cy0 + cta_h), panel_bg=p.primary, full_width=True)

        # Subtle geometric motif between copy and CTA on wide canvases.
        motif = self._procedural_art(p, max(1, w // 4), h)
        mask = Image.new("L", motif.size, 0)
        md = ImageDraw.Draw(mask)
        for x in range(motif.width):
            md.line([(x, 0), (x, h)], fill=round(90 * (x / max(1, motif.width - 1))))
        p.image.paste(motif, (w - motif.width, 0), mask)

        top = pad_y
        bottom = h - pad_y
        if copy.legal.strip():
            lh = _clamp(round(h * 0.18), 9, 16)
            p.put_text(
                "legal",
                copy.legal,
                (pad_x, bottom - lh, left_x1, bottom),
                bg=p.primary,
                preferred_fg="#FFFFFF",
                font_name=p.body_font,
                max_size=_clamp(round(h * 0.13), 8, 11),
                min_size=7,
                max_lines=1,
            )
            bottom -= lh + 3

        avail = max(0, bottom - top)
        if copy.subhead.strip() and h >= 84:
            hh = max(12, round(avail * 0.62))
            sh = max(0, avail - hh - 3)
        else:
            hh, sh = avail, 0
        p.put_text(
            "headline",
            copy.headline,
            (pad_x, top, left_x1, top + hh),
            bg=p.primary,
            preferred_fg="#FFFFFF",
            font_name=p.headline_font,
            max_size=_clamp(round(h * 0.32), 11, 30),
            min_size=10,
            max_lines=2 if h >= 140 else 1,
            line_height=1.10,
            large=True,
        )
        if copy.subhead.strip():
            sy0 = top + hh + (3 if sh > 0 else 0)
            p.put_text(
                "subhead",
                copy.subhead,
                (pad_x, sy0, left_x1, max(sy0, bottom)),
                bg=p.primary,
                preferred_fg="#FFFFFF",
                font_name=p.body_font,
                max_size=_clamp(round(h * 0.17), 9, 15),
                min_size=8,
                max_lines=1 if h < 160 else 2,
            )

    def _compose_tall(self, p: _Painter, pad: int) -> None:
        w, h = p.image.size
        p.draw.rectangle([0, 0, w, h], fill=p.surface)
        header_h = _clamp(round(h * 0.055), 20, 36)
        p.draw.rectangle([0, 0, w, header_h], fill=p.primary)
        p.art.safe_rect = (pad, 3, w - pad, h - pad)
        if p.kit:
            self._brand_row(p, (pad, 3, w - pad, header_h - 3), bg=p.primary, on_dark=True)
        else:
            self.draw_accent_dot(p, pad, header_h // 2, max(5, header_h // 4))

        vis_y0 = header_h + max(6, pad // 2)
        vis_h = round(h * (0.30 if p.request.hero_asset else 0.23))
        self._visual_panel(p, (pad, vis_y0, w - pad, vis_y0 + vis_h), radius=p.preset.corner_radius)
        p.art.boxes["visual"] = (pad, vis_y0, w - pad, vis_y0 + vis_h)

        col_y0 = vis_y0 + vis_h + max(8, pad // 2)
        self._copy_column(
            p,
            (pad, col_y0, w - pad, h - pad),
            bg=p.surface,
            on_dark=False,
            head_max=_clamp(round(w * 0.15), 13, 24),
            head_min=10,
            sub_max=_clamp(round(w * 0.088), 9, 14),
            sub_min=8,
            legal_max=_clamp(round(w * 0.065), 7, 10),
            cta_full=True,
            brand=False,
        )

    def _compose_landscape(self, p: _Painter, pad: int) -> None:
        w, h = p.image.size
        p.draw.rectangle([0, 0, w, h], fill=p.surface)
        split = round(w * (0.57 if p.request.hero_asset else 0.60))
        p.art.safe_rect = (pad, pad, w - pad, h - pad)
        self._visual_panel(p, (split, 0, w, h))
        p.art.boxes["visual"] = (split, 0, w, h)
        self._copy_column(
            p,
            (pad, pad, split - pad, h - pad),
            bg=p.surface,
            on_dark=False,
            head_max=_clamp(round(h * 0.095), 15, 52),
            head_min=12,
            sub_max=_clamp(round(h * 0.040), 10, 24),
            sub_min=9,
            legal_max=_clamp(round(h * 0.026), 8, 14),
        )

    def _compose_standard(self, p: _Painter, pad: int) -> None:
        w, h = p.image.size
        p.draw.rectangle([0, 0, w, h], fill=p.surface)
        large_social = min(w, h) >= 600
        vis_h = round(
            h
            * (
                (0.38 if p.request.hero_asset else 0.28)
                if large_social
                else (0.33 if p.request.hero_asset else 0.22)
            )
        )
        p.art.safe_rect = (pad, pad, w - pad, h - pad)
        self._visual_panel(p, (0, 0, w, vis_h))
        p.art.boxes["visual"] = (0, 0, w, vis_h)
        col_y0 = vis_h + max(6, pad // 2)
        self._copy_column(
            p,
            (pad, col_y0, w - pad, h - pad),
            bg=p.surface,
            on_dark=False,
            head_max=_clamp(round(min(w, h) * (0.068 if large_social else 0.095)), 13, 64),
            head_min=11,
            sub_max=_clamp(round(min(w, h) * (0.030 if large_social else 0.050)), 9, 28),
            sub_min=8,
            legal_max=_clamp(round(min(w, h) * 0.032), 7, 15),
        )

    def _compose_story(self, p: _Painter, pad: int, top_ui: int, bottom_ui: int) -> None:
        w, h = p.image.size
        p.draw.rectangle([0, 0, w, h], fill=p.primary)
        p.art.background = p.primary
        card = (pad, top_ui + pad, w - pad, h - bottom_ui - pad)
        cx0, cy0, cx1, cy1 = card
        p.art.safe_rect = card
        p.draw.rounded_rectangle(card, radius=min(28, p.preset.corner_radius + 12), fill=p.surface)
        inner_pad = pad * 2
        vis_h = round((cy1 - cy0) * 0.34)
        self._visual_panel(
            p, (cx0 + inner_pad, cy0 + inner_pad, cx1 - inner_pad, cy0 + inner_pad + vis_h), radius=18
        )
        p.art.boxes["visual"] = (cx0 + inner_pad, cy0 + inner_pad, cx1 - inner_pad, cy0 + inner_pad + vis_h)
        self._copy_column(
            p,
            (cx0 + inner_pad, cy0 + inner_pad * 2 + vis_h, cx1 - inner_pad, cy1 - inner_pad),
            bg=p.surface,
            on_dark=False,
            head_max=54,
            head_min=24,
            sub_max=28,
            sub_min=16,
            legal_max=18,
        )
