"""BrandKit — locked palette, type preferences, safe area, and logo asset."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator

from utils.color import normalize_hex


class BrandKit(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    label: str = ""
    # Order: [primary, surface, accent, ink(optional)]
    palette: list[str] = Field(min_length=3, max_length=8)
    headline_font: str = "Sans-Bold"
    body_font: str = "Sans-Regular"
    logo_asset: str | None = None
    safe_area_ratio: float = Field(default=0.06, ge=0.02, le=0.15)
    min_contrast: float = Field(default=4.5, ge=3.0, le=21.0)

    @field_validator("palette")
    @classmethod
    def _valid_palette(cls, colors: list[str]) -> list[str]:
        return [normalize_hex(c) for c in colors]

    @classmethod
    def from_mapping(cls, kit_id: str, raw: dict[str, Any]) -> BrandKit:
        payload = dict(raw)
        payload.setdefault("id", kit_id)
        return cls.model_validate(payload)
