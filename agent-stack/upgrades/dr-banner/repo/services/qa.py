"""Per-variant QA: contrast, overflow, box overlap/safe area, blank canvas, weight."""

from __future__ import annotations

from typing import Any

from PIL import Image

from utils.text_fit import FittedText

Rect = tuple[int, int, int, int]


def blank_canvas_check(image: Image.Image, background: str) -> dict[str, Any]:
    sample = image.convert("RGB").resize((32, 32))
    get_pixels = getattr(sample, "get_flattened_data", None) or sample.getdata
    pixels = list(get_pixels())
    bg = tuple(int(background.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    unique = len(set(pixels))
    non_bg = sum(1 for px in pixels if max(abs(px[c] - bg[c]) for c in range(3)) > 12) / max(1, len(pixels))
    passed = unique >= 3 and non_bg >= 0.05
    return {"passed": passed, "unique_sampled_colors": unique, "non_background_ratio": round(non_bg, 3)}


def _intersection_area(a: Rect, b: Rect) -> int:
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def layout_bounds_check(
    *,
    boxes: dict[str, Rect],
    text_blocks: dict[str, FittedText],
    safe_rect: Rect,
    canvas_size: tuple[int, int],
) -> dict[str, Any]:
    w, h = canvas_size
    sx0, sy0, sx1, sy1 = safe_rect
    violations: list[str] = []
    # Only copy/CTA boxes must stay inside the safe area; full-bleed visuals may extend past it.
    copy_names = [n for n in boxes if n not in {"visual", "brand"} or n in text_blocks]
    for name in copy_names:
        x0, y0, x1, y1 = boxes[name]
        if not (0 <= x0 <= x1 <= w and 0 <= y0 <= y1 <= h):
            violations.append(f"{name} box {(x0, y0, x1, y1)} outside canvas {w}x{h}")
        # Allow 1px rounding slack on computed splits.
        if name in text_blocks and (x0 < sx0 - 1 or y0 < sy0 - 1 or x1 > sx1 + 1 or y1 > sy1 + 1):
            violations.append(f"{name} box {(x0, y0, x1, y1)} crosses safe area {safe_rect}")

    # Text blocks (headline/subhead/legal/cta/brand) must not overlap each other by > 2 px².
    text_names = [n for n in boxes if n in text_blocks and text_blocks[n].lines]
    overlaps: list[str] = []
    for i, a in enumerate(text_names):
        for b in text_names[i + 1 :]:
            area = _intersection_area(boxes[a], boxes[b])
            if area > 2:
                overlaps.append(f"{a}∩{b}={area}px²")
    violations.extend(overlaps)
    return {"passed": not violations, "violations": violations, "checked_boxes": len(boxes)}


def build_qa(
    *,
    image: Image.Image,
    background: str,
    contrasts: list[dict[str, Any]],
    text_blocks: dict[str, FittedText],
    supplied_blocks: set[str],
    boxes: dict[str, Rect],
    safe_rect: Rect,
    safe_area: dict[str, int],
    brand_palette: list[str],
    brand_locked: bool,
    neutrals_used: list[str],
    bytes_written: int,
    weight_cap_bytes: int | None,
) -> dict[str, Any]:
    fit_map = {name: fit.as_qa() for name, fit in text_blocks.items()}
    missing_supplied = sorted(supplied_blocks - set(text_blocks))
    blank = blank_canvas_check(image, background)
    bounds = layout_bounds_check(
        boxes=boxes, text_blocks=text_blocks, safe_rect=safe_rect, canvas_size=image.size
    )
    weight_ok = True if weight_cap_bytes is None else bytes_written <= weight_cap_bytes

    warnings: list[str] = []
    failures: list[str] = []
    for c in contrasts:
        if not c["passed"]:
            failures.append(f"contrast:{c['element']} {c['ratio']}:1 < {c['min_ratio']}:1")
        elif c["adjusted"]:
            warnings.append(
                f"contrast:{c['element']} auto-adjusted "
                f"{c['original_color']} -> {c['color']} ({c['ratio']}:1)"
            )
    for name, info in fit_map.items():
        if not info["fits"]:
            failures.append(f"overflow:{name} does not fit its box at min font size {info['font_size_px']}px")
        if info["font_source"] != "asset" and not str(info["requested_font"]).startswith("Sans-"):
            warnings.append(
                f"font:{name} {info['requested_font']} -> {info['resolved_font']} ({info['font_source']})"
            )
    for name in missing_supplied:
        failures.append(f"dropped-copy:{name} had supplied text but no layout box on this canvas")
    if not blank["passed"]:
        failures.append("blank-canvas: insufficient visual content")
    for v in bounds["violations"]:
        failures.append(f"layout:{v}")
    if not weight_ok:
        failures.append(f"file-weight: {bytes_written}B exceeds cap {weight_cap_bytes}B")
    if brand_locked and neutrals_used:
        warnings.append(
            f"brand-lock: neutral legibility colors used outside brand palette: {sorted(set(neutrals_used))}"
        )

    return {
        "passed": not failures,
        "failures": failures,
        "warnings": warnings,
        "contrast": contrasts,
        "text_fit": fit_map,
        "dropped_supplied_blocks": missing_supplied,
        "layout_bounds": bounds,
        "blank_canvas": blank,
        "brand_compliance": {
            "locked": brand_locked,
            "passed": True,
            "palette": brand_palette,
            "neutral_overrides": sorted(set(neutrals_used)),
        },
        "file_weight": {
            "passed": weight_ok,
            "bytes": bytes_written,
            "cap_bytes": weight_cap_bytes,
        },
        "safe_area_px": safe_area,
    }
