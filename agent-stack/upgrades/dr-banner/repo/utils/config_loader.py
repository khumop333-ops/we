"""Loads `config/plugins.toml` and `config/presets.toml` into typed models."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from contracts.errors import PluginLoadError
from contracts.render_contract import StylePreset

_WIN_DRIVE = re.compile(r"^[A-Za-z]:")


def _validate_rel_dir(value: str, field_name: str) -> str:
    normalized = value.replace("\\", "/")
    p = PurePosixPath(normalized)
    if (
        not value
        or "\x00" in value
        or _WIN_DRIVE.match(value)
        or normalized.startswith("//")
        or p.is_absolute()
        or ".." in p.parts
        or Path(value).drive
    ):
        raise PluginLoadError(f"[host].{field_name} must be a relative path inside the workspace: {value!r}")
    return p.as_posix().rstrip("/")


@dataclass(frozen=True)
class HostConfig:
    assets_root: str = "assets"
    render_root: str = "renders"
    export_root: str = "exports"
    max_workers: int = 4
    deterministic_default_seed: int = 6767
    strict_plugins: bool = True
    presets_path: str = "config/presets.toml"
    enabled_plugins: list[str] = field(default_factory=list)
    disabled_plugins: list[str] = field(default_factory=list)
    plugin_caps: dict[str, list[str]] = field(default_factory=dict)


def load_config(path: Path) -> HostConfig:
    if not path.is_file():
        raise PluginLoadError(f"host config not found: {path}")
    try:
        raw: dict[str, Any] = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise PluginLoadError(f"invalid TOML in {path}: {exc}") from exc

    host = raw.get("host", {})
    if not isinstance(host, dict):
        raise PluginLoadError("[host] must be a TOML table")

    enabled = _str_list(raw.get("enabled", {}).get("plugins", []), "[enabled].plugins")
    disabled = _str_list(raw.get("disabled", {}).get("plugins", []), "[disabled].plugins")
    caps_raw = raw.get("capabilities", {})
    if not isinstance(caps_raw, dict):
        raise PluginLoadError("[capabilities] must be a TOML table of plugin = [caps]")
    caps = {str(k): _str_list(v, f"[capabilities].{k}") for k, v in caps_raw.items()}

    max_workers = int(host.get("max_workers", 4))
    if max_workers < 1:
        raise PluginLoadError("[host].max_workers must be >= 1")

    return HostConfig(
        assets_root=_validate_rel_dir(str(host.get("assets_root", "assets")), "assets_root"),
        render_root=_validate_rel_dir(str(host.get("render_root", "renders")), "render_root"),
        export_root=_validate_rel_dir(str(host.get("export_root", "exports")), "export_root"),
        max_workers=max_workers,
        deterministic_default_seed=int(host.get("deterministic_default_seed", 6767)),
        strict_plugins=bool(host.get("strict_plugins", True)),
        presets_path=_validate_rel_dir(str(host.get("presets_path", "config/presets.toml")), "presets_path"),
        enabled_plugins=enabled,
        disabled_plugins=disabled,
        plugin_caps=caps,
    )


def load_presets(path: Path) -> dict[str, StylePreset]:
    """Read `[presets.<name>]` tables; missing file yields an empty mapping."""
    if not path.is_file():
        return {}
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise PluginLoadError(f"invalid TOML in {path}: {exc}") from exc
    table = raw.get("presets", {})
    if not isinstance(table, dict):
        raise PluginLoadError("[presets] must be a TOML table")
    out: dict[str, StylePreset] = {}
    for name, spec in table.items():
        if not isinstance(spec, dict):
            raise PluginLoadError(f"[presets.{name}] must be a table")
        known = {"label", "palette", "headline_font", "body_font", "corner_radius"}
        extras = {k: v for k, v in spec.items() if k not in known}
        if spec.get("label"):
            extras["label"] = str(spec["label"])
        try:
            out[name] = StylePreset(
                name=name,
                palette=_str_list(spec.get("palette", []), f"[presets.{name}].palette"),
                headline_font=str(spec.get("headline_font", "Sans-Bold")),
                body_font=str(spec.get("body_font", "Sans-Regular")),
                corner_radius=int(spec.get("corner_radius", 0)),
                extras=extras,
            )
        except (TypeError, ValueError) as exc:
            raise PluginLoadError(f"invalid preset {name!r} in {path}: {exc}") from exc
    return out


def _str_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        raise PluginLoadError(f"{label} must be an array of strings")
    return list(value)
