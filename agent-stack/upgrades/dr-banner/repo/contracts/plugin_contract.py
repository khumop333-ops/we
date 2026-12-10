"""Stable plugin-facing protocols. Host API 0.7 (accepts manifests declaring 0.6 or 0.7)."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pydantic import BaseModel, Field


class PluginManifest(BaseModel):
    """Declared metadata for a plugin. Read from `manifest.toml` at load."""

    name: str = Field(min_length=1, max_length=64)
    version: str
    api_version: str = "0.7"
    capabilities: list[str] = Field(default_factory=list)
    hooks: list[str] = Field(default_factory=list)
    description: str = ""


@runtime_checkable
class PluginContext(Protocol):
    """The only handle a plugin gets to host state (capability-intersected)."""

    @property
    def assets_root(self) -> str: ...

    @property
    def render_root(self) -> str: ...

    def read_asset(self, rel_path: str) -> bytes: ...

    def write_render(self, rel_path: str, payload: bytes) -> None: ...

    def fetch(self, url: str, *, timeout_s: float = 10.0) -> bytes: ...


@runtime_checkable
class RegistryProtocol(Protocol):
    def add_copy_provider(self, name: str, fn: object) -> None: ...

    def add_style_preset(self, name: str, preset: object) -> None: ...

    def add_brand_kit_loader(self, name: str, fn: object) -> None: ...

    def add_exporter(self, name: str, fn: object) -> None: ...


@runtime_checkable
class PluginProtocol(Protocol):
    def register(self, registry: RegistryProtocol) -> None: ...
