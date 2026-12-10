"""Font resolution (with honest fallback reporting) and box-bounded text fitting."""

from __future__ import annotations

import math
import os
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import ImageDraw, ImageFont

FontLike = ImageFont.FreeTypeFont | ImageFont.ImageFont


_BOLD_HINTS = ("bold", "semibold", "black", "heavy", "anton", "display", "medium")
_SYSTEM_FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/liberation2",
    "/usr/local/share/fonts",
    "/Library/Fonts",
    "/System/Library/Fonts/Supplemental",
    "C:\\Windows\\Fonts",
)


@dataclass(frozen=True)
class ResolvedFont:
    requested: str
    resolved: str
    source: str  # "asset" | "system" | "pillow-builtin"
    path: str | None
    asset_bytes: bytes | None = None


@dataclass
class FittedText:
    text: str
    lines: list[str]
    font_size: int
    line_step: int
    block_height: int
    max_line_width: int
    box_width: int
    box_height: int
    fits: bool
    truncated: bool
    resolved_font: ResolvedFont
    font: FontLike

    def as_qa(self) -> dict[str, object]:
        return {
            "fits": self.fits,
            "truncated": self.truncated,
            "font_size_px": self.font_size,
            "lines": len(self.lines),
            "block_height_px": self.block_height,
            "box_height_px": self.box_height,
            "max_line_width_px": self.max_line_width,
            "box_width_px": self.box_width,
            "requested_font": self.resolved_font.requested,
            "resolved_font": self.resolved_font.resolved,
            "font_source": self.resolved_font.source,
        }


class FontResolver:
    """Resolves requested family names to bundled asset fonts, system fonts, or Pillow's built-in."""

    def __init__(self, read_asset: Callable[[str], bytes] | None = None) -> None:
        self._read_asset = read_asset

    def resolve(self, requested: str) -> ResolvedFont:
        is_bold = any(h in requested.lower() for h in _BOLD_HINTS)
        if self._read_asset is not None:
            for ext in (".ttf", ".otf"):
                rel = f"fonts/{requested}{ext}"
                try:
                    payload = self._read_asset(rel)
                except (FileNotFoundError, OSError, ValueError):
                    continue
                except Exception as exc:
                    if exc.__class__.__name__ == "PluginSandboxError":
                        continue
                    raise
                return ResolvedFont(requested, requested, "asset", rel, payload)

        names = (
            ("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf")
            if is_bold
            else ("DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Arial.ttf", "arial.ttf")
        )
        for directory in _SYSTEM_FONT_DIRS:
            for fname in names:
                candidate = Path(directory) / fname
                if candidate.is_file():
                    return ResolvedFont(requested, candidate.stem, "system", str(candidate))
        return ResolvedFont(requested, "Pillow-Aileron-Regular", "pillow-builtin", None)

    def load(self, resolved: ResolvedFont, size: int) -> FontLike:
        return _load_cached(resolved.source, resolved.path, resolved.resolved, size, resolved.asset_bytes)


@lru_cache(maxsize=256)
def _load_cached(
    source: str, path: str | None, resolved: str, size: int, asset_bytes: bytes | None
) -> FontLike:
    import io

    if source == "asset" and asset_bytes is not None:
        return ImageFont.truetype(io.BytesIO(asset_bytes), size=size)
    if source == "system" and path and os.path.isfile(path):
        return ImageFont.truetype(path, size=size)
    return ImageFont.load_default(size=size)


def _text_width(draw: ImageDraw.ImageDraw, text: str, font: FontLike) -> float:
    if not text:
        return 0.0
    return float(draw.textlength(text, font=font))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: FontLike, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.splitlines() or [""]:
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if _text_width(draw, candidate, font) <= max_width:
                current = candidate
                continue
            if current:
                lines.append(current)
                current = ""
                if _text_width(draw, word, font) <= max_width:
                    current = word
                    continue
            # Hard-split an unbroken token wider than the box.
            chunk = ""
            for ch in word:
                if chunk and _text_width(draw, chunk + ch, font) > max_width:
                    lines.append(chunk)
                    chunk = ch
                else:
                    chunk += ch
            current = chunk
        if current:
            lines.append(current)
    return lines or [""]


def _ellipsize(draw: ImageDraw.ImageDraw, line: str, font: FontLike, max_width: int) -> str:
    ell = "…"
    if _text_width(draw, ell, font) > max_width:
        return ""
    trimmed = line.rstrip()
    while trimmed and _text_width(draw, trimmed + ell, font) > max_width:
        trimmed = trimmed[:-1].rstrip()
    return (trimmed + ell) if trimmed else ell


def fit_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    *,
    box_width: int,
    box_height: int,
    resolver: FontResolver,
    requested_font: str,
    max_size: int,
    min_size: int,
    line_height: float = 1.16,
    max_lines: int | None = None,
) -> FittedText:
    resolved = resolver.resolve(requested_font)
    bw = max(1, int(box_width))
    bh = max(0, int(box_height))
    max_s = max(1, int(max_size))
    min_s = max(1, min(int(min_size), max_s))

    if not text.strip():
        font = resolver.load(resolved, min_s)
        return FittedText(
            text, [], min_s, math.ceil(min_s * line_height), 0, 0, bw, bh, True, False, resolved, font
        )
    if bh < math.ceil(min_s * line_height):
        # Non-empty supplied copy in a zero/sub-line box did NOT fit — never report empty as OK.
        font = resolver.load(resolved, min_s)
        return FittedText(
            text, [], min_s, math.ceil(min_s * line_height), 0, 0, bw, bh, False, True, resolved, font
        )

    def measure(size: int) -> tuple[FontLike, list[str], int, int, int]:
        font = resolver.load(resolved, size)
        step = max(size + 1, math.ceil(size * line_height))
        wrapped = wrap_text(draw, text.strip(), font, bw)
        widest = max((math.ceil(_text_width(draw, ln, font)) for ln in wrapped), default=0)
        height = step * len(wrapped) if wrapped else 0
        return font, wrapped, step, height, widest

    for size in range(max_s, min_s - 1, -1):
        font, wrapped, step, height, widest = measure(size)
        within_lines = max_lines is None or len(wrapped) <= max_lines
        if height <= bh and widest <= bw and within_lines:
            return FittedText(text, wrapped, size, step, height, widest, bw, bh, True, False, resolved, font)

    # Even at min_size it does not fit: clip whole lines + ellipsis, flag fits=False.
    font, wrapped, step, _, _ = measure(min_s)
    capacity = max(0, bh // step)
    if max_lines is not None:
        capacity = min(capacity, max_lines)
    truncated = len(wrapped) > capacity or capacity == 0
    kept = wrapped[:capacity]
    if kept and truncated:
        kept[-1] = _ellipsize(draw, kept[-1], font, bw)
    widest = max((math.ceil(_text_width(draw, ln, font)) for ln in kept), default=0)
    return FittedText(
        text=text,
        lines=kept,
        font_size=min_s,
        line_step=step,
        block_height=step * len(kept),
        max_line_width=min(widest, bw),
        box_width=bw,
        box_height=bh,
        fits=False,
        truncated=truncated,
        resolved_font=resolved,
        font=font,
    )


def draw_fitted(
    draw: ImageDraw.ImageDraw,
    fitted: FittedText,
    *,
    x: int,
    y: int,
    fill: str,
) -> int:
    for idx, line in enumerate(fitted.lines):
        draw.text((x, y + idx * fitted.line_step), line, fill=fill, font=fitted.font)
    return y + fitted.block_height
