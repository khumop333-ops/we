"""Placement bundles and per-brief canvas planning."""

from __future__ import annotations

from dataclasses import dataclass

from contracts.errors import RenderError
from contracts.render_contract import CanvasSpec
from models.brief import CreativeBrief

GOOGLE_DISPLAY_CAP_BYTES = 150 * 1024  # Google Ads image asset guideline: <= 150 KB


@dataclass(frozen=True)
class PlacementSlot:
    name: str
    width: int
    height: int
    networks: tuple[str, ...] = ()
    weight_cap_bytes: int | None = None
    top_safe_ratio: float = 0.0
    bottom_safe_ratio: float = 0.0


_BUNDLES: dict[str, tuple[PlacementSlot, ...]] = {
    "quick": (
        PlacementSlot("medium-rectangle", 300, 250, ("google-display",), GOOGLE_DISPLAY_CAP_BYTES),
        PlacementSlot("leaderboard", 728, 90, ("google-display",), GOOGLE_DISPLAY_CAP_BYTES),
        PlacementSlot("feed-square", 1080, 1080, ("meta", "linkedin", "x")),
        PlacementSlot("link-landscape", 1200, 628, ("meta", "x")),
    ),
    "google-display": (
        PlacementSlot("medium-rectangle", 300, 250, ("google-display",), GOOGLE_DISPLAY_CAP_BYTES),
        PlacementSlot("large-rectangle", 336, 280, ("google-display",), GOOGLE_DISPLAY_CAP_BYTES),
        PlacementSlot("leaderboard", 728, 90, ("google-display",), GOOGLE_DISPLAY_CAP_BYTES),
        PlacementSlot("billboard", 970, 250, ("google-display",), GOOGLE_DISPLAY_CAP_BYTES),
        PlacementSlot("wide-skyscraper", 160, 600, ("google-display",), GOOGLE_DISPLAY_CAP_BYTES),
        PlacementSlot("half-page", 300, 600, ("google-display",), GOOGLE_DISPLAY_CAP_BYTES),
    ),
    "meta": (
        PlacementSlot("feed-square", 1080, 1080, ("meta",)),
        PlacementSlot("feed-portrait", 1080, 1350, ("meta",)),
        PlacementSlot("link-landscape", 1200, 628, ("meta",)),
        PlacementSlot("story-vertical", 1080, 1920, ("meta",), None, 0.14, 0.20),
    ),
    "linkedin": (
        PlacementSlot("single-image", 1200, 627, ("linkedin",)),
        PlacementSlot("feed-square", 1080, 1080, ("linkedin",)),
    ),
    "x": (
        PlacementSlot("website-card", 1200, 628, ("x",)),
        PlacementSlot("single-image-16x9", 1600, 900, ("x",)),
        PlacementSlot("feed-square", 1080, 1080, ("x",)),
    ),
}


def _merge_all_slots() -> tuple[PlacementSlot, ...]:
    by_size: dict[tuple[int, int], PlacementSlot] = {}
    for bundle in ("google-display", "meta", "linkedin", "x"):
        for slot in _BUNDLES[bundle]:
            key = (slot.width, slot.height)
            if key not in by_size:
                by_size[key] = slot
            else:
                prev = by_size[key]
                by_size[key] = PlacementSlot(
                    name=prev.name,
                    width=prev.width,
                    height=prev.height,
                    networks=tuple(dict.fromkeys((*prev.networks, *slot.networks))),
                    weight_cap_bytes=min(
                        [c for c in (prev.weight_cap_bytes, slot.weight_cap_bytes) if c is not None],
                        default=None,
                    ),
                    top_safe_ratio=max(prev.top_safe_ratio, slot.top_safe_ratio),
                    bottom_safe_ratio=max(prev.bottom_safe_ratio, slot.bottom_safe_ratio),
                )
    return tuple(by_size.values())


_BUNDLES["all"] = _merge_all_slots()


def bundle_names() -> list[str]:
    return sorted(_BUNDLES)


def bundle_slots(name: str) -> tuple[PlacementSlot, ...]:
    try:
        return _BUNDLES[name]
    except KeyError as exc:
        raise RenderError(f"unknown placement bundle {name!r}; available: {bundle_names()}") from exc


class VariantPlanner:
    """Seeded planner kept for API compatibility; layout itself is aspect-driven."""

    def __init__(self, seed: int) -> None:
        self._seed = seed

    def plan_slots(self, brief: CreativeBrief, *, bundle_override: str | None = None) -> list[PlacementSlot]:
        if brief.canvas_slots:
            slots = [
                PlacementSlot(name=f"custom-{w}x{h}", width=w, height=h, networks=("custom",))
                for w, h in brief.canvas_slots
            ]
        else:
            slots = list(bundle_slots(bundle_override or brief.placement_bundle))
        if brief.max_variants is not None:
            if brief.max_variants < 1:
                raise RenderError("max_variants must be >= 1")
            slots = slots[: brief.max_variants]
        return slots

    def plan(self, brief: CreativeBrief) -> list[CanvasSpec]:
        return [CanvasSpec(width=s.width, height=s.height, dpi=brief.dpi) for s in self.plan_slots(brief)]
