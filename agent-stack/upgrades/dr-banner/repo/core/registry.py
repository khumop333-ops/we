"""Hook registry. Plugins publish capabilities here; the pipeline consumes them."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from contracts.errors import PluginLoadError, RenderError
from contracts.render_contract import StylePreset
from models.brand_kit import BrandKit
from utils.color import normalize_hex

CopyProvider = Callable[[dict[str, Any]], Mapping[str, str]]
BrandKitLoader = Callable[[str], Mapping[str, Any]]
Exporter = Callable[[Any, str], bytes]


class HookRegistry:
    """Collects plugin hooks. First registration wins; duplicates are rejected."""

    def __init__(self) -> None:
        self._copy_providers: dict[str, CopyProvider] = {}
        self._style_presets: dict[str, StylePreset] = {}
        self._brand_kits: dict[str, BrandKitLoader] = {}
        self._exporters: dict[str, Exporter] = {}
        self._owners: dict[tuple[str, str], str] = {}

    def _claim(self, kind: str, name: str, owner: str) -> None:
        key = (kind, name)
        if key in self._owners:
            raise PluginLoadError(
                f"hook {kind}:{name} already registered by {self._owners[key]} (rejected for {owner})"
            )
        self._owners[key] = owner

    def add_copy_provider(self, name: str, fn: CopyProvider, *, owner: str = "?") -> None:
        self._claim("copy", name, owner)
        self._copy_providers[name] = fn

    def add_style_preset(self, name: str, preset: StylePreset, *, owner: str = "?") -> None:
        self._claim("preset", name, owner)
        try:
            normalized = [normalize_hex(c) for c in preset.palette]
        except ValueError as exc:
            raise PluginLoadError(f"preset {name!r} has invalid palette: {exc}") from exc
        self._style_presets[name] = preset.model_copy(update={"name": name, "palette": normalized})

    def add_brand_kit_loader(self, name: str, fn: BrandKitLoader, *, owner: str = "?") -> None:
        self._claim("brandkit", name, owner)
        self._brand_kits[name] = fn

    def add_exporter(self, name: str, fn: Exporter, *, owner: str = "?") -> None:
        self._claim("export", name, owner)
        self._exporters[name] = fn

    def copy_provider(self, name: str) -> CopyProvider:
        try:
            return self._copy_providers[name]
        except KeyError as exc:
            raise RenderError(
                f"unknown copy provider {name!r}; available: {sorted(self._copy_providers)}"
            ) from exc

    def style_preset(self, name: str) -> StylePreset:
        try:
            return self._style_presets[name]
        except KeyError as exc:
            raise RenderError(
                f"unknown style preset {name!r}; available: {sorted(self._style_presets)}"
            ) from exc

    def brand_kit(self, name: str) -> BrandKit:
        return self.brand_kit_by_id(name)

    def brand_kit_by_id(self, kit_id: str) -> BrandKit:
        ordered: list[str] = [n for n in ("toml", "default", "builtin") if n in self._brand_kits]
        ordered.extend(n for n in sorted(self._brand_kits) if n not in ordered)
        for loader_name in ordered:
            try:
                raw = self._brand_kits[loader_name](kit_id)
                return BrandKit.from_mapping(kit_id, dict(raw))
            except (KeyError, FileNotFoundError):
                continue
        raise RenderError(
            f"unknown brand kit {kit_id!r}; add assets/brand_kits/{kit_id}.toml or pick a builtin kit"
        )

    def exporter(self, fmt: str) -> Exporter:
        try:
            return self._exporters[fmt.lower()]
        except KeyError as exc:
            raise RenderError(
                f"no exporter registered for {fmt!r}; available: {sorted(self._exporters)}"
            ) from exc

    def names(self) -> dict[str, list[str]]:
        return {
            "copy": sorted(self._copy_providers),
            "preset": sorted(self._style_presets),
            "brandkit": sorted(self._brand_kits),
            "export": sorted(self._exporters),
        }
