"""Read-through asset store for brand kits, fonts, and reference images."""

from __future__ import annotations

import logging
from pathlib import Path, PurePosixPath

log = logging.getLogger("ad_banner.assets")


class AssetStore:
    def __init__(self, assets_root: Path) -> None:
        self._root = assets_root.resolve()

    def read(self, rel_path: str) -> bytes:
        normalized = rel_path.replace("\\", "/")
        rel = PurePosixPath(normalized)
        if not rel_path or "\x00" in rel_path or rel.is_absolute() or ".." in rel.parts:
            raise ValueError(f"asset path escapes root: {rel_path}")
        target = (self._root / rel.as_posix()).resolve()
        if target != self._root and self._root not in target.parents:
            raise ValueError(f"asset path escapes root: {rel_path}")
        log.debug("asset read: %s", rel_path)
        return target.read_bytes()

    def list_brand_kits(self) -> list[str]:
        kit_dir = self._root / "brand_kits"
        if not kit_dir.exists():
            return []
        return sorted(p.stem for p in kit_dir.glob("*.toml"))
