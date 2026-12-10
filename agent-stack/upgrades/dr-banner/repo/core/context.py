"""HostContext — capability-checked handle handed to plugins, plus host I/O."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

import httpx

from contracts.errors import PluginSandboxError
from contracts.plugin_contract import PluginManifest
from utils.config_loader import HostConfig

log = logging.getLogger("ad_banner.context")

_HOST_CAPS = frozenset({"fs:read", "fs:write"})
_MAX_FETCH_BYTES = 5 * 1024 * 1024
_WIN_DRIVE = re.compile(r"^[A-Za-z]:")


@dataclass(frozen=True)
class HostContext:
    repo_root: str
    assets_root: str
    render_root: str
    export_root: str
    granted_caps: frozenset[str]
    plugin_name: str = "host"
    render_rel: str = "renders"
    export_rel: str = "exports"

    @classmethod
    def from_config(cls, repo_root: Path, cfg: HostConfig) -> HostContext:
        root = repo_root.resolve()
        return cls(
            repo_root=str(root),
            assets_root=str((root / cfg.assets_root).resolve()),
            render_root=str((root / cfg.render_root).resolve()),
            export_root=str((root / cfg.export_root).resolve()),
            granted_caps=_HOST_CAPS,
            plugin_name="host",
            render_rel=cfg.render_root,
            export_rel=cfg.export_root,
        )

    def for_plugin(self, short_name: str, manifest: PluginManifest, cfg: HostConfig) -> HostContext:
        """Effective caps = manifest-declared ∩ config-granted (default deny)."""
        declared = set(manifest.capabilities)
        granted_by_config = set(cfg.plugin_caps.get(short_name, []))
        effective = declared & granted_by_config
        denied = declared - effective
        if denied:
            log.warning(
                "plugin %s requested %s not granted in [capabilities]; running without them",
                manifest.name,
                sorted(denied),
            )
        return replace(self, granted_caps=frozenset(effective), plugin_name=manifest.name)

    @staticmethod
    def _check_rel(rel_path: str) -> PurePosixPath:
        if not rel_path or "\x00" in rel_path:
            raise PluginSandboxError("empty or NUL-containing path")
        normalized = rel_path.replace("\\", "/")
        p = PurePosixPath(normalized)
        if (
            _WIN_DRIVE.match(rel_path)
            or normalized.startswith("//")
            or p.is_absolute()
            or ".." in p.parts
            or Path(rel_path).drive
        ):
            raise PluginSandboxError(f"path escapes sandbox: {rel_path!r}")
        return p

    def _resolve_within(self, root: str, rel_path: str) -> Path:
        p = self._check_rel(rel_path)
        candidate = (Path(root) / p.as_posix()).resolve()
        root_resolved = Path(root).resolve()
        if root_resolved not in candidate.parents and candidate != root_resolved:
            raise PluginSandboxError(f"path escapes sandbox: {rel_path}")
        return candidate

    def read_asset(self, rel_path: str) -> bytes:
        if "fs:read" not in self.granted_caps:
            raise PluginSandboxError(f"{self.plugin_name}: fs:read not granted")
        target = self._resolve_within(self.assets_root, rel_path)
        if target.is_dir():
            raise PluginSandboxError(f"asset path is a directory: {rel_path}")
        return target.read_bytes()

    def _writable_target(self, rel_path: str) -> Path:
        p = self._check_rel(rel_path)
        for root, rel_root in ((self.render_root, self.render_rel), (self.export_root, self.export_rel)):
            root_first = PurePosixPath(rel_root).parts[0]
            if p.parts and p.parts[0] == root_first:
                candidate = self._resolve_within(self.repo_root, p.as_posix())
                resolved_root = Path(root).resolve()
                if candidate == resolved_root or resolved_root in candidate.parents:
                    return candidate
        raise PluginSandboxError(
            f"{self.plugin_name}: writes only allowed under "
            f"{self.render_rel}/ or {self.export_rel}/ (got {rel_path!r})"
        )

    def write_render(self, rel_path: str, payload: bytes) -> None:
        if "fs:write" not in self.granted_caps:
            raise PluginSandboxError(f"{self.plugin_name}: fs:write not granted")
        target = self._writable_target(rel_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)

    def write_host_output(self, abs_path: Path, payload: bytes) -> str:
        """Host-owned write beneath an explicit output directory (not a plugin cap)."""
        root = Path(self.repo_root).resolve()
        target = abs_path.resolve()
        if target != root and root not in target.parents:
            # Explicit --out outside repo is allowed only when caller passed an absolute --out;
            # host.py validates and resolves that directory before calling here.
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
            return str(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        return target.relative_to(root).as_posix()

    def fetch(self, url: str, *, timeout_s: float = 10.0) -> bytes:
        if "net:http" not in self.granted_caps:
            raise PluginSandboxError(f"{self.plugin_name}: net:http not granted")
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise PluginSandboxError(f"{self.plugin_name}: only http(s) URLs are allowed, got {url!r}")
        try:
            with httpx.stream("GET", url, timeout=timeout_s, follow_redirects=False) as resp:
                if resp.is_redirect or resp.is_error:
                    raise PluginSandboxError(
                        f"{self.plugin_name}: HTTP {resp.status_code} for {parsed.hostname}"
                    )
                declared = resp.headers.get("content-length")
                if declared and declared.isdigit() and int(declared) > _MAX_FETCH_BYTES:
                    raise PluginSandboxError(f"{self.plugin_name}: response exceeds {_MAX_FETCH_BYTES} bytes")
                chunks: list[bytes] = []
                total = 0
                for chunk in resp.iter_bytes(chunk_size=65536):
                    total += len(chunk)
                    if total > _MAX_FETCH_BYTES:
                        raise PluginSandboxError(
                            f"{self.plugin_name}: response exceeds {_MAX_FETCH_BYTES} bytes"
                        )
                    chunks.append(chunk)
        except httpx.HTTPError as exc:
            raise PluginSandboxError(f"{self.plugin_name}: HTTP request failed: {exc}") from exc
        return b"".join(chunks)
