"""Local copy providers built only from facts supplied in the brief.

Deliberately does not hard-truncate headlines by character count: cutting words
can flip meaning (e.g. dropping "not" or "up to"). Overflow is handled by
box-aware wrap/shrink in the composer and surfaced by QA if it still cannot fit.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def _s(raw: Mapping[str, Any], key: str, default: str = "") -> str:
    val = raw.get(key)
    return default if val is None else str(val).strip()


def default_copy(brief: dict[str, Any]) -> Mapping[str, str]:
    headline = _s(brief, "headline") or _s(brief, "offer")
    subhead = _s(brief, "subhead")
    if not subhead and _s(brief, "offer") and not _s(brief, "headline") and _s(brief, "audience"):
        subhead = f"For {_s(brief, 'audience')}"
    return {
        "headline": headline,
        "subhead": subhead,
        "cta": _s(brief, "cta", "Learn more") or "Learn more",
        "legal": _s(brief, "legal"),
    }


def passthrough_copy(brief: dict[str, Any]) -> Mapping[str, str]:
    return {
        "headline": _s(brief, "headline") or _s(brief, "offer"),
        "subhead": _s(brief, "subhead"),
        "cta": _s(brief, "cta"),
        "legal": _s(brief, "legal"),
    }


def offer_first_copy(brief: dict[str, Any]) -> Mapping[str, str]:
    offer = _s(brief, "offer")
    hook = _s(brief, "headline")
    return {
        "headline": offer or hook,
        "subhead": hook if (offer and hook) else _s(brief, "subhead"),
        "cta": _s(brief, "alt_cta") or _s(brief, "cta", "Learn more") or "Learn more",
        "legal": _s(brief, "legal"),
    }


def register(registry: Any) -> None:
    registry.add_copy_provider("default", default_copy)
    registry.add_copy_provider("passthrough", passthrough_copy)
    registry.add_copy_provider("offer_first", offer_first_copy)
