"""Discovers, capability-scopes, and loads extension modules under `extensions/`."""

from __future__ import annotations

import hashlib
import importlib.util
import inspect
import logging
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from contracts.errors import PluginLoadError, PluginSandboxError
from core.context import HostContext
from core.registry import HookRegistry
from utils.config_loader import HostConfig
from utils.manifest_io import read_manifest

log = logging.getLogger("ad_banner.loader")
_SHORT_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")


@dataclass(frozen=True)
class LoadedPlugin:
    name: str
    version: str
    module: str
    hooks: list[str]
    capabilities: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class PluginFailure:
    short_name: str
    error: str


class PluginLoader:
    """Loads plugins in the order declared in `[enabled].plugins`."""

    def __init__(self, ctx: HostContext, registry: HookRegistry, config: HostConfig) -> None:
        self._ctx = ctx
        self._registry = registry
        self._config = config
        self.failures: list[PluginFailure] = []

    def load_all(self) -> list[LoadedPlugin]:
        self.failures = []
        loaded: list[LoadedPlugin] = []
        for short_name in self._config.enabled_plugins:
            if short_name in self._config.disabled_plugins:
                log.warning("plugin %s is in both enabled and disabled lists; skipping", short_name)
                continue
            try:
                loaded.append(self._load_one(short_name))
            except PluginLoadError as exc:
                self.failures.append(PluginFailure(short_name, str(exc)))
                log.error("plugin %s failed to load: %s", short_name, exc)
                if self._config.strict_plugins:
                    break
        return loaded

    def _load_one(self, short_name: str) -> LoadedPlugin:
        if not _SHORT_NAME_RE.match(short_name):
            raise PluginLoadError(f"invalid plugin package name: {short_name!r}")
        repo_root = Path(self._ctx.repo_root).resolve()
        ext_root = (repo_root / "extensions").resolve()
        pkg_path = (ext_root / short_name).resolve()
        if pkg_path.parent != ext_root:
            raise PluginLoadError(f"plugin path escapes extensions/: {short_name!r}")
        manifest = read_manifest(pkg_path / "manifest.toml")
        if manifest.name != short_name:
            raise PluginLoadError(
                f"manifest name {manifest.name!r} must match package directory {short_name!r}"
            )
        plugin_file = pkg_path / "plugin.py"
        if not plugin_file.is_file():
            raise PluginLoadError(f"plugin entry missing: {plugin_file}")

        # Load by file path so --workspace always executes THAT workspace's plugin.py,
        # never a same-named package earlier on sys.path or cached in sys.modules.
        ws_tag = hashlib.sha256(str(repo_root).encode("utf-8")).hexdigest()[:10]
        module_name = f"ad_banner_ext_{ws_tag}_{short_name}"
        spec = importlib.util.spec_from_file_location(module_name, plugin_file)
        if spec is None or spec.loader is None:
            raise PluginLoadError(f"cannot create import spec for {plugin_file}")
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
        except Exception as exc:
            raise PluginLoadError(f"import failed for {plugin_file}: {exc}") from exc
        sys.modules[module_name] = module

        register = getattr(module, "register", None)
        if not callable(register):
            raise PluginLoadError(f"{plugin_file} has no callable register()")

        plugin_ctx = self._ctx.for_plugin(short_name, manifest, self._config)
        bound_registry = _OwningRegistry(self._registry, owner=manifest.name)
        try:
            params = list(inspect.signature(register).parameters.values())
            wants_ctx = len(params) >= 2 or any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in params)
            if wants_ctx:
                register(bound_registry, plugin_ctx)
            else:
                register(bound_registry)
        except PluginLoadError:
            raise
        except PluginSandboxError as exc:
            raise PluginLoadError(f"sandbox violation in {manifest.name}: {exc}") from exc
        except Exception as exc:
            raise PluginLoadError(f"register() raised for {manifest.name}: {exc}") from exc

        return LoadedPlugin(
            name=manifest.name,
            version=manifest.version,
            module=module_name,
            hooks=list(manifest.hooks),
            capabilities=sorted(plugin_ctx.granted_caps),
        )


class _OwningRegistry:
    """Wraps HookRegistry so plugin registrations are attributed to their owner."""

    def __init__(self, inner: HookRegistry, owner: str) -> None:
        self._inner = inner
        self._owner = owner

    def add_copy_provider(self, name: str, fn: object) -> None:
        self._inner.add_copy_provider(name, fn, owner=self._owner)  # type: ignore[arg-type]

    def add_style_preset(self, name: str, preset: object) -> None:
        self._inner.add_style_preset(name, preset, owner=self._owner)  # type: ignore[arg-type]

    def add_brand_kit_loader(self, name: str, fn: object) -> None:
        self._inner.add_brand_kit_loader(name, fn, owner=self._owner)  # type: ignore[arg-type]

    def add_exporter(self, name: str, fn: object) -> None:
        self._inner.add_exporter(name, fn, owner=self._owner)  # type: ignore[arg-type]
