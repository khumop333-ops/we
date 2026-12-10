"""Additional code-defined presets; config/presets.toml presets are loaded by the host."""

from __future__ import annotations

from typing import Any

from contracts.render_contract import StylePreset


def register(registry: Any) -> None:
    registry.add_style_preset(
        "swiss_grid",
        StylePreset(
            name="swiss_grid",
            palette=["#0F172A", "#FFFFFF", "#0D9488"],
            headline_font="Sans-Bold",
            body_font="Sans-Regular",
            corner_radius=6,
            extras={"label": "Swiss Grid", "style": "flat"},
        ),
    )
    registry.add_style_preset(
        "warm_editorial",
        StylePreset(
            name="warm_editorial",
            palette=["#1F3A2E", "#FAF9F5", "#C2410C", "#1A2421"],
            headline_font="Sans-Bold",
            body_font="Sans-Regular",
            corner_radius=6,
            extras={"label": "Warm Editorial", "style": "flat"},
        ),
    )
