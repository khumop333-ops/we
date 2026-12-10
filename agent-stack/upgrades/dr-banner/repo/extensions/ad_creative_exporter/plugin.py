"""Pillow byte exporters with fixed encoder settings (no timestamps or text chunks)."""

from __future__ import annotations

import io
from typing import Any

from PIL import Image


def export_png(image: Image.Image, fmt: str) -> bytes:
    buf = io.BytesIO()
    image.convert("RGB").save(buf, format="PNG", optimize=False, compress_level=6)
    return buf.getvalue()


def export_jpeg(image: Image.Image, fmt: str) -> bytes:
    buf = io.BytesIO()
    image.convert("RGB").save(
        buf, format="JPEG", quality=88, optimize=True, progressive=False, subsampling=2, dpi=(72, 72)
    )
    return buf.getvalue()


def export_webp(image: Image.Image, fmt: str) -> bytes:
    buf = io.BytesIO()
    image.convert("RGB").save(buf, format="WEBP", quality=84, method=4, lossless=False, exact=False)
    return buf.getvalue()


def register(registry: Any) -> None:
    registry.add_exporter("png", export_png)
    registry.add_exporter("jpeg", export_jpeg)
    registry.add_exporter("webp", export_webp)
