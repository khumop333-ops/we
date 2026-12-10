"""CreativeBrief — normalized single-offer or CSV/JSON batch input."""

from __future__ import annotations

import csv
import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from contracts.errors import RenderError

_SIZE_RE = re.compile(r"^\s*(\d{1,4})\s*[xX×]\s*(\d{1,4})\s*$")


def parse_size_list(raw: str | Iterable[str]) -> tuple[tuple[int, int], ...]:
    parts: list[str] = []
    if isinstance(raw, str):
        parts = [p for p in raw.split(",") if p.strip()]
    else:
        for item in raw:
            parts.extend(p for p in str(item).split(",") if p.strip())
    slots: list[tuple[int, int]] = []
    for part in parts:
        m = _SIZE_RE.match(part)
        if not m:
            raise RenderError(f"invalid canvas size {part!r}; expected WIDTHxHEIGHT e.g. 300x250")
        w, h = int(m.group(1)), int(m.group(2))
        if not (1 <= w <= 8192 and 1 <= h <= 8192):
            raise RenderError(f"canvas size out of range (1..8192): {part!r}")
        if (w, h) not in slots:
            slots.append((w, h))
    return tuple(slots)


def slot_slug(w: int, h: int) -> str:
    return f"{w}x{h}"


def slugify(value: str, fallback: str = "offer") -> str:
    s = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return s[:48] or fallback


@dataclass(frozen=True)
class CreativeBrief:
    preset_name: str = "flat_minimal"
    copy_provider: str = "default"
    copy_args: dict[str, Any] = field(default_factory=dict)
    brand_kit_id: str | None = None
    canvas_slots: tuple[tuple[int, int], ...] = ()
    max_variants: int | None = None
    dpi: int = 72
    offer_id: str = "offer"
    headline: str = ""
    subhead: str = ""
    cta: str = ""
    legal: str = ""
    offer: str = ""
    audience: str = ""
    tone: str = "direct"
    locale: str = "en-ZA"
    currency: str = "ZAR"
    hero_asset: str | None = None
    alt_headline: str = ""
    alt_cta: str = ""
    ab_test: bool = False
    placement_bundle: str = "quick"
    export_formats: tuple[str, ...] = ("png",)

    def copy_payload(self) -> dict[str, Any]:
        base: dict[str, Any] = {
            "preset": self.preset_name,
            "offer_id": self.offer_id,
            "headline": self.headline,
            "subhead": self.subhead,
            "cta": self.cta,
            "legal": self.legal,
            "offer": self.offer,
            "audience": self.audience,
            "tone": self.tone,
            "locale": self.locale,
            "currency": self.currency,
        }
        base.update(self.copy_args)
        return base

    def variants(self, *, force_ab: bool = False) -> list[tuple[str, dict[str, Any]]]:
        primary = self.copy_payload()
        out: list[tuple[str, dict[str, Any]]] = [("A", primary)]
        if not (self.ab_test or force_ab):
            return out
        has_alt = bool(self.alt_headline or self.alt_cta or self.offer)
        if not has_alt:
            return out
        alt = dict(primary)
        if self.alt_headline:
            alt["headline"] = self.alt_headline
        elif self.offer and not self.headline:
            alt["headline"] = self.offer
        elif self.offer:
            # B angle leads with the supplied offer line; A leads with the supplied hook.
            alt["headline"] = self.offer
            alt["subhead"] = self.headline or self.subhead
        if self.alt_cta:
            alt["cta"] = self.alt_cta
        if alt != primary:
            out.append(("B", alt))
        return out

    def with_slots(self, slots: tuple[tuple[int, int], ...]) -> CreativeBrief:
        return replace(self, canvas_slots=slots) if slots else self

    @classmethod
    def from_preset(cls, preset_name: str) -> CreativeBrief:
        return cls(
            preset_name=preset_name,
            offer_id=f"preset-{slugify(preset_name)}",
            copy_provider="default",
            headline="",
            offer=f"{preset_name.replace('_', ' ').title()} preset preview",
            subhead="Replace with a brief JSON or offers CSV",
            cta="Learn more",
            legal="Demo render — not a live offer",
            copy_args={"preset": preset_name},
        )

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any], *, index: int = 0) -> CreativeBrief:
        def s(*keys: str, default: str = "") -> str:
            for k in keys:
                v = raw.get(k)
                if v is not None and str(v).strip() != "":
                    return str(v).strip()
            return default

        sizes_raw = raw.get("sizes") or raw.get("canvas_slots") or ()
        slots = parse_size_list(sizes_raw) if sizes_raw else ()
        offer_id = s("offer_id", "id", "sku", default=f"offer-{index + 1:03d}")
        headline = s("headline", "hook")
        offer = s("offer", "value_prop", "promotion")
        if not (headline or offer):
            raise RenderError(f"brief row {index + 1} ({offer_id}) needs at least `headline` or `offer`")

        formats_raw = s("formats", "format", default="png")
        formats = tuple(f.strip().lower() for f in formats_raw.split(",") if f.strip())
        max_v_raw = raw.get("max_variants")
        ab_raw = str(raw.get("ab_test", "")).strip().lower() in {"1", "true", "yes", "y"}
        extra_args = raw.get("copy_args") if isinstance(raw.get("copy_args"), dict) else {}

        return cls(
            preset_name=s("preset", "preset_name", default="flat_minimal"),
            copy_provider=s("copy_provider", default="default"),
            copy_args=dict(extra_args),  # type: ignore[arg-type]
            brand_kit_id=s("brand_kit", "brand_kit_id") or None,
            canvas_slots=slots,
            max_variants=int(max_v_raw) if max_v_raw not in (None, "") else None,
            dpi=int(raw.get("dpi") or 72),
            offer_id=offer_id,
            headline=headline,
            subhead=s("subhead", "support", "body"),
            cta=s("cta", default="Learn more"),
            legal=s("legal", "disclaimer", "terms"),
            offer=offer,
            audience=s("audience"),
            tone=s("tone", default="direct"),
            locale=s("locale", default="en-ZA"),
            currency=s("currency", default="ZAR"),
            hero_asset=s("hero_asset", "hero", "image") or None,
            alt_headline=s("alt_headline", "headline_b"),
            alt_cta=s("alt_cta", "cta_b"),
            ab_test=ab_raw,
            placement_bundle=s("bundle", "placement_bundle", default="quick"),
            export_formats=formats or ("png",),
        )

    @classmethod
    def load_json(cls, path: Path) -> list[CreativeBrief]:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RenderError(f"cannot read brief JSON {path}: {exc}") from exc
        if isinstance(raw, dict) and isinstance(raw.get("offers"), list):
            rows = raw["offers"]
            defaults = {k: v for k, v in raw.items() if k != "offers"}
            return [cls.from_mapping({**defaults, **row}, index=i) for i, row in enumerate(rows)]
        if isinstance(raw, list):
            return [cls.from_mapping(row, index=i) for i, row in enumerate(raw)]
        if isinstance(raw, dict):
            return [cls.from_mapping(raw)]
        raise RenderError(f"brief JSON {path} must be an object, list of objects, or {{'offers': [...]}}")

    @classmethod
    def load_csv(cls, path: Path) -> list[CreativeBrief]:
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as fh:
                reader = csv.DictReader(fh)
                if not reader.fieldnames:
                    raise RenderError(f"offers CSV {path} has no header row")
                rows = [
                    {k: v for k, v in row.items() if k is not None}
                    for row in reader
                    if any((v or "").strip() for v in row.values())
                ]
        except OSError as exc:
            raise RenderError(f"cannot read offers CSV {path}: {exc}") from exc
        if not rows:
            raise RenderError(f"offers CSV {path} contains no data rows")
        return [cls.from_mapping(row, index=i) for i, row in enumerate(rows)]
