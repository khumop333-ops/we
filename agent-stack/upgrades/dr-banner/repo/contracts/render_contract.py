"""Render pipeline data shapes. These cross the host/plugin boundary."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ExportFormat(StrEnum):
    PNG = "png"
    JPEG = "jpeg"
    WEBP = "webp"


class CanvasSpec(BaseModel):
    """Pixel canvas the creative is composed onto."""

    width: int = Field(gt=0, le=8192)
    height: int = Field(gt=0, le=8192)
    dpi: int = Field(default=72, ge=36, le=600)
    background: str = "#FFFFFF"


class CopyBlock(BaseModel):
    headline: str
    subhead: str = ""
    cta: str = ""
    legal: str = ""


class StylePreset(BaseModel):
    name: str
    palette: list[str] = Field(min_length=1)
    headline_font: str = "Sans-Bold"
    body_font: str = "Sans-Regular"
    corner_radius: int = Field(default=0, ge=0, le=64)
    extras: dict[str, Any] = Field(default_factory=dict)


class RenderRequest(BaseModel):
    """`copy_block` accepts both `copy_block=` and legacy `copy=` (alias `copy`)."""

    model_config = ConfigDict(populate_by_name=True)

    canvas: CanvasSpec
    copy_block: CopyBlock = Field(alias="copy")
    preset: StylePreset
    brand_kit_id: str | None = None
    seed: int = 6767
    export_format: ExportFormat = ExportFormat.PNG
    hero_asset: str | None = None
    slot: str = "custom"
    offer_id: str = "offer"
    variant: str = "A"
    weight_cap_bytes: int | None = None


class RenderResult(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    request_id: str
    output_path: str
    width: int
    height: int
    bytes_written: int
    duration_ms: int
    sha256: str = ""
    format: str = "png"
    slot: str = "custom"
    offer_id: str = "offer"
    variant: str = "A"
    copy_block: CopyBlock | None = Field(default=None, alias="copy")
    qa: dict[str, Any] = Field(default_factory=dict)
