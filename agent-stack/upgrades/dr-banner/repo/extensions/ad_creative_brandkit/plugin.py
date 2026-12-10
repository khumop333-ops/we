"""Brand kit loader: built-in demo kits first, then `assets/brand_kits/<id>.toml`."""

from __future__ import annotations

import re
import tomllib
from collections.abc import Mapping
from typing import Any

from contracts.errors import PluginSandboxError, RenderError
from core.context import HostContext

_KIT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")

# Fictional demo kits. Replace label/palette/fonts/logo_asset with your client's approved kit.
BUILTIN_KITS: dict[str, dict[str, Any]] = {
    "northstar-demo": {
        "id": "northstar-demo",
        "label": "Northstar (Demo)",
        "palette": ["#1E293B", "#F8FAFC", "#2563EB", "#0F172A"],
        "headline_font": "Sans-Bold",
        "body_font": "Sans-Regular",
        "safe_area_ratio": 0.06,
        "min_contrast": 4.5,
    },
    "mzansi-demo": {
        "id": "mzansi-demo",
        "label": "Mzansi Market (Demo)",
        "palette": ["#1F3A2E", "#FAF9F5", "#C2410C", "#1A2421"],
        "headline_font": "Sans-Bold",
        "body_font": "Sans-Regular",
        "safe_area_ratio": 0.06,
        "min_contrast": 4.5,
    },
}


def load_brand_kit(kit_id: str, ctx: HostContext) -> Mapping[str, Any]:
    if not _KIT_ID_RE.match(kit_id):
        raise RenderError(f"invalid brand kit id {kit_id!r}; use lowercase letters, digits, '-' or '_'")
    if kit_id in BUILTIN_KITS:
        return dict(BUILTIN_KITS[kit_id])
    rel = f"brand_kits/{kit_id}.toml"
    try:
        raw = ctx.read_asset(rel)
    except FileNotFoundError as exc:
        raise KeyError(kit_id) from exc
    except PluginSandboxError as exc:
        raise RenderError(f"brand kit {kit_id!r} blocked by sandbox: {exc}") from exc
    try:
        parsed = tomllib.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise RenderError(f"invalid TOML in assets/{rel}: {exc}") from exc
    table = parsed.get("brand", parsed)
    if not isinstance(table, dict):
        raise RenderError(f"assets/{rel} must contain a [brand] table")
    payload = dict(table)
    payload.setdefault("id", kit_id)
    return payload


def register(registry: Any, ctx: HostContext | None = None) -> None:
    if ctx is None:
        raise RenderError("ad_creative_brandkit requires plugin context (register(registry, ctx))")
    registry.add_brand_kit_loader("default", lambda kit_id: load_brand_kit(kit_id, ctx))
    # Alias names expected by HookRegistry's lookup order.
    registry.add_brand_kit_loader("toml", lambda kit_id: load_brand_kit(kit_id, ctx))
