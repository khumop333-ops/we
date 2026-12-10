"""Reads and validates plugin `manifest.toml` files."""

from __future__ import annotations

import tomllib
from pathlib import Path

from contracts.errors import PluginLoadError
from contracts.plugin_contract import PluginManifest

SUPPORTED_API_MAJOR = "0.7"
_COMPATIBLE_MAJORS = {"0.6", "0.7"}


def read_manifest(path: Path) -> PluginManifest:
    if not path.is_file():
        raise PluginLoadError(f"plugin manifest missing: {path}")
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise PluginLoadError(f"invalid TOML in {path}: {exc}") from exc

    table = raw.get("plugin", raw)
    if not isinstance(table, dict):
        raise PluginLoadError(f"manifest {path} must contain a [plugin] table")
    try:
        manifest = PluginManifest(**table)
    except (TypeError, ValueError) as exc:
        raise PluginLoadError(f"invalid plugin manifest {path}: {exc}") from exc

    major = ".".join(manifest.api_version.split(".")[:2])
    if major not in _COMPATIBLE_MAJORS:
        raise PluginLoadError(
            f"plugin {manifest.name!r} targets api_version {manifest.api_version!r}; "
            f"host {SUPPORTED_API_MAJOR} accepts {sorted(_COMPATIBLE_MAJORS)}"
        )
    return manifest
