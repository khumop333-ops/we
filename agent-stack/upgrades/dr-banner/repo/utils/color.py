"""Hex color parsing, WCAG 2.1 contrast math, and deterministic contrast repair."""

from __future__ import annotations

import re
from dataclasses import dataclass

_HEX_RE = re.compile(r"^#?(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def normalize_hex(value: str) -> str:
    raw = value.strip()
    if not _HEX_RE.match(raw):
        raise ValueError(f"expected #RGB or #RRGGBB color, got {value!r}")
    raw = raw.lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    return f"#{raw.upper()}"


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    h = normalize_hex(value)[1:]
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    r, g, b = (max(0, min(255, round(c))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def relative_luminance(value: str) -> float:
    channels = []
    for c in hex_to_rgb(value):
        s = c / 255.0
        channels.append(s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = relative_luminance(fg), relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


@dataclass(frozen=True)
class ContrastChoice:
    color: str
    background: str
    ratio: float
    min_ratio: float
    original_color: str
    adjusted: bool
    passed: bool


def ensure_contrast(
    fg: str,
    bg: str,
    *,
    preferred: tuple[str, ...] = (),
    min_ratio: float = 4.5,
) -> ContrastChoice:
    """Keep `fg` if it meets `min_ratio`; else try brand candidates, then black/white.

    On any solid sRGB background, max(contrast(#000000, bg), contrast(#FFFFFF, bg))
    is >= ~4.56, so a >=4.5:1 repair always exists without inventing new hues
    beyond neutral black/white.
    """
    orig = normalize_hex(fg)
    back = normalize_hex(bg)
    ratio = contrast_ratio(orig, back)
    if ratio >= min_ratio:
        return ContrastChoice(orig, back, round(ratio, 2), min_ratio, orig, False, True)

    l_bg = relative_luminance(back)
    neutrals = ("#111827", "#FFFFFF") if l_bg > 0.20 else ("#FFFFFF", "#111827")
    tried: set[str] = set()
    for cand in (*preferred, *neutrals, "#000000", "#FFFFFF"):
        try:
            c = normalize_hex(cand)
        except ValueError:
            continue
        if c in tried or c == orig:
            continue
        tried.add(c)
        r = contrast_ratio(c, back)
        if r >= min_ratio:
            return ContrastChoice(c, back, round(r, 2), min_ratio, orig, True, True)

    black_r = contrast_ratio("#000000", back)
    white_r = contrast_ratio("#FFFFFF", back)
    best, best_r = ("#000000", black_r) if black_r >= white_r else ("#FFFFFF", white_r)
    return ContrastChoice(best, back, round(best_r, 2), min_ratio, orig, True, best_r >= min_ratio)


def mix_hex(a: str, b: str, t: float) -> str:
    """Linear sRGB blend; t in [0, 1] (used for deterministic tints/gradients)."""
    t = max(0.0, min(1.0, t))
    ar, ag, ab = hex_to_rgb(a)
    br, bg_, bb = hex_to_rgb(b)
    return rgb_to_hex(
        (
            round(ar + (br - ar) * t),
            round(ag + (bg_ - ag) * t),
            round(ab + (bb - ab) * t),
        )
    )
