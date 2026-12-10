"""Resolves copy blocks via registered copy providers."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from contracts.errors import RenderError
from contracts.render_contract import CopyBlock
from core.registry import HookRegistry


class CopyHandler:
    def __init__(self, registry: HookRegistry) -> None:
        self._registry = registry

    def generate(self, provider: str, brief: dict[str, Any]) -> CopyBlock:
        fn = self._registry.copy_provider(provider)
        raw = fn(brief)
        if isinstance(raw, str):
            raw = {"headline": raw}
        if not isinstance(raw, Mapping):
            raise RenderError(
                f"copy provider {provider!r} must return a mapping of copy fields, got {type(raw).__name__}"
            )

        def clean(key: str) -> str:
            val = raw.get(key, "")
            return "" if val is None else str(val).strip()

        block = CopyBlock(
            headline=clean("headline"),
            subhead=clean("subhead"),
            cta=clean("cta"),
            legal=clean("legal"),
        )
        if not block.headline:
            raise RenderError(
                f"copy provider {provider!r} produced an empty headline for {brief.get('offer_id', 'offer')}"
            )
        return block
