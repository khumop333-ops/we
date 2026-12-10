from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from PIL import Image

from contracts.errors import RenderError
from contracts.render_contract import CanvasSpec, CopyBlock, ExportFormat, RenderRequest
from core.context import HostContext
from core.host import boot_host, main
from core.registry import HookRegistry
from extensions.ad_creative_copygen.plugin import default_copy
from handlers.render_handler import RenderHandler
from models.brief import CreativeBrief, parse_size_list
from services.canvas_composer import CanvasComposer
from services.variant_planner import PlacementSlot, bundle_names, bundle_slots

REPO = Path(__file__).resolve().parents[1]


def _load_manifest(out: Path) -> dict:
    return json.loads((out / "manifest.json").read_text(encoding="utf-8"))


def test_cli_csv_quick_batch_strict_qa_and_manifest_hashes(tmp_path: Path) -> None:
    out = tmp_path / "run1"
    rc = main(
        [
            "--workspace",
            str(REPO),
            "--offers",
            str(REPO / "examples" / "offers.example.csv"),
            "--bundle",
            "quick",
            "--format",
            "png",
            "--out",
            str(out),
            "--strict-qa",
        ]
    )
    assert rc == 0
    m = _load_manifest(out)
    assert m["summary"] == {
        "rendered": 16,
        "qa_passed": 16,
        "qa_failed": 0,
        "brief_errors": 0,
        "warnings": m["summary"]["warnings"],
    }
    assert (out / "QA_REPORT.md").is_file()
    for item in m["items"]:
        f = out / item["file"]
        assert f.is_file(), f
        assert hashlib.sha256(f.read_bytes()).hexdigest() == item["sha256"]
        with Image.open(f) as im:
            assert im.size == (item["width"], item["height"])
        assert item["qa"]["passed"] is True
        assert item["qa"]["dropped_supplied_blocks"] == []
        assert item["qa"]["layout_bounds"]["passed"] is True


def test_byte_determinism_and_core_hash_across_runs_and_seed_change(tmp_path: Path) -> None:
    out1, out2, out3 = tmp_path / "a", tmp_path / "b", tmp_path / "c"
    base = [
        "--workspace",
        str(REPO),
        "--brief",
        str(REPO / "examples" / "brief.example.json"),
        "--bundle",
        "quick",
        "--format",
        "png",
    ]
    assert main([*base, "--out", str(out1), "--seed", "4242", "--strict-qa"]) == 0
    assert main([*base, "--out", str(out2), "--seed", "4242", "--strict-qa"]) == 0
    assert main([*base, "--out", str(out3), "--seed", "9999", "--strict-qa"]) == 0

    m1, m2, m3 = _load_manifest(out1), _load_manifest(out2), _load_manifest(out3)
    assert m1["reproducibility"]["core_sha256"] == m2["reproducibility"]["core_sha256"]
    assert m1["reproducibility"]["core_sha256"] != m3["reproducibility"]["core_sha256"]
    hashes1 = {it["file"]: it["sha256"] for it in m1["items"]}
    hashes2 = {it["file"]: it["sha256"] for it in m2["items"]}
    assert hashes1 == hashes2
    by_key1 = {(it["slot"], it["variant"]): it for it in m1["items"]}
    by_key3 = {(it["slot"], it["variant"]): it for it in m3["items"]}
    assert set(by_key1) == set(by_key3)
    assert any(by_key1[k]["sha256"] != by_key3[k]["sha256"] for k in by_key1)


def test_all_bundle_unique_sizes_story_ui_clear_zone_and_gdn_weight_caps(tmp_path: Path) -> None:
    out = tmp_path / "all"
    assert (
        main(
            [
                "--workspace",
                str(REPO),
                "--brief",
                str(REPO / "examples" / "brief.example.json"),
                "--bundle",
                "all",
                "--format",
                "webp",
                "--out",
                str(out),
                "--strict-qa",
            ]
        )
        == 0
    )
    m = _load_manifest(out)
    sizes = {(it["width"], it["height"]) for it in m["items"]}
    assert len(sizes) == len(bundle_slots("all")) == 12
    assert (1600, 900) in sizes
    assert len(m["items"]) == 2 * len(sizes)  # unique sizes x A/B
    for it in m["items"]:
        cap = it["qa"]["file_weight"]["cap_bytes"]
        if it["slot"] in {
            "medium-rectangle",
            "leaderboard",
            "billboard",
            "wide-skyscraper",
            "half-page",
            "large-rectangle",
        }:
            assert cap == 150 * 1024
            assert it["bytes"] <= cap
        if it["slot"] == "story-vertical":
            sa = it["qa"]["safe_area_px"]
            assert sa["top_ui_clear"] == round(1920 * 0.14)
            assert sa["bottom_ui_clear"] == round(1920 * 0.20)
            assert sa["top"] >= sa["top_ui_clear"]
            assert it["height"] - sa["bottom"] >= sa["bottom_ui_clear"]


@pytest.mark.parametrize(
    "preset", ["flat_minimal", "bold_retail", "soft_gradient", "swiss_grid", "warm_editorial"]
)
def test_every_preset_passes_strict_qa_on_quick_bundle(tmp_path: Path, preset: str) -> None:
    assert (
        main(
            [
                "--workspace",
                str(REPO),
                "--brief",
                str(REPO / "examples" / "brief.example.json"),
                "--preset",
                preset,
                "--bundle",
                "quick",
                "--out",
                str(tmp_path / preset),
                "--strict-qa",
            ]
        )
        == 0
    )


def test_impossible_tiny_canvas_fails_strict_qa_but_reports_without_traceback(tmp_path: Path) -> None:
    out = tmp_path / "tiny"
    args = [
        "--workspace",
        str(REPO),
        "--offer-id",
        "tiny",
        "--headline",
        "Too much copy for forty pixels",
        "--subhead",
        "Also too long",
        "--cta",
        "Click here now",
        "--sizes",
        "48x40",
        "--out",
        str(out),
    ]
    assert main([*args, "--strict-qa"]) == 1
    m = _load_manifest(out)
    assert m["summary"]["qa_failed"] == 1
    assert m["items"][0]["qa"]["passed"] is False
    # Non-strict still writes the proof + manifest for inspection.
    assert main([*args, "--out", str(tmp_path / "tiny2")]) == 0


def test_weight_cap_violation_fails_qa(tmp_path: Path) -> None:
    _, ctx, reg, _ = boot_host(REPO, None)
    composer = CanvasComposer(reg, ctx, seed=1)
    handler = RenderHandler(reg, composer, ctx)
    req = RenderRequest(
        canvas=CanvasSpec(width=300, height=250),
        copy_block=CopyBlock(headline="Weight cap test", cta="Go"),
        preset=reg.style_preset("flat_minimal"),
        export_format=ExportFormat.PNG,
        weight_cap_bytes=32,
    )
    res = handler.handle(req, "cap000000001", output_file=tmp_path / "renders" / "cap.png")
    assert res.qa["file_weight"]["passed"] is False
    assert res.qa["passed"] is False
    assert any("file-weight" in f for f in res.qa["failures"])


def test_hero_asset_cover_crop_keeps_aspect_and_missing_hero_is_brief_error(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    shutil.copytree(REPO / "config", ws / "config")
    shutil.copytree(REPO / "assets", ws / "assets")
    shutil.copytree(
        REPO / "extensions",
        ws / "extensions",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    # Wide 400x100 two-tone image: cover-crop into a square panel must keep both halves undistorted.
    hero = Image.new("RGB", (400, 100), (220, 30, 30))
    for x in range(200, 400):
        for y in range(100):
            hero.putpixel((x, y), (30, 60, 220))
    (ws / "assets" / "heroes").mkdir(exist_ok=True)
    hero.save(ws / "assets" / "heroes" / "two-tone.png")

    out = tmp_path / "hero-out"
    rc = main(
        [
            "--workspace",
            str(ws),
            "--offer-id",
            "hero",
            "--headline",
            "Commuter ready",
            "--subhead",
            "Cover-cropped, never stretched",
            "--cta",
            "Book",
            "--hero",
            "heroes/two-tone.png",
            "--sizes",
            "300x250,1200x628",
            "--out",
            str(out),
            "--strict-qa",
        ]
    )
    assert rc == 0
    m = _load_manifest(out)
    for it in m["items"]:
        im = Image.open(out / it["file"]).convert("RGB")
        colors = im.getcolors(maxcolors=1_000_000) or []
        has_red = any(r > 180 and g < 80 and b < 80 for _, (r, g, b) in colors)
        has_blue = any(b > 180 and r < 80 for _, (r, g, b) in colors)
        assert has_red and has_blue

    rc_missing = main(
        [
            "--workspace",
            str(ws),
            "--offer-id",
            "bad-hero",
            "--headline",
            "Missing image",
            "--hero",
            "heroes/nope.png",
            "--sizes",
            "300x250",
            "--out",
            str(tmp_path / "bad-out"),
        ]
    )
    assert rc_missing == 1
    bad_m = _load_manifest(tmp_path / "bad-out")
    assert bad_m["summary"]["brief_errors"] == 1
    assert "nope.png" in bad_m["errors"][0]["error"]


def test_exporters_emit_expected_magic_bytes() -> None:
    from extensions.ad_creative_exporter.plugin import export_jpeg, export_png, export_webp

    img = Image.new("RGB", (32, 32), "#1F3A2E")
    assert export_png(img, "png").startswith(b"\x89PNG\r\n\x1a\n")
    assert export_jpeg(img, "jpeg").startswith(b"\xff\xd8")
    webp = export_webp(img, "webp")
    assert webp[:4] == b"RIFF" and webp[8:12] == b"WEBP"


def test_copygen_never_invents_prices_or_discounts() -> None:
    out = default_copy({"headline": "Now open in Hatfield", "cta": "Directions", "currency": "ZAR"})
    joined = " ".join(out.values())
    assert "R" not in out["headline"]
    assert "%" not in joined
    assert out["legal"] == ""


def test_input_validation_and_list_flags(tmp_path: Path) -> None:
    assert parse_size_list("300x250, 728X90,300x250") == ((300, 250), (728, 90))
    with pytest.raises(RenderError):
        parse_size_list("banana")
    assert set(bundle_names()) == {"all", "google-display", "linkedin", "meta", "quick", "x"}
    assert len(bundle_slots("google-display")) == 6

    assert main(["--workspace", str(REPO), "--list-plugins"]) == 0
    assert main(["--workspace", str(REPO)]) == 2  # nothing to do
    assert (
        main(["--workspace", str(REPO), "--headline", "Hi", "--preset", "nope", "--out", str(tmp_path / "x")])
        == 1
    )

    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("offer_id,headline\n", encoding="utf-8")
    assert main(["--workspace", str(REPO), "--offers", str(empty_csv), "--out", str(tmp_path / "y")]) == 2

    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("offer_id,subhead\nr1,only subhead\n", encoding="utf-8")
    assert main(["--workspace", str(REPO), "--offers", str(bad_csv), "--out", str(tmp_path / "z")]) == 2

    dup_json = tmp_path / "dup.json"
    dup_json.write_text(
        json.dumps(
            {"offers": [{"offer_id": "same", "headline": "One"}, {"offer_id": "same", "headline": "Two"}]}
        ),
        encoding="utf-8",
    )
    assert (
        main(
            [
                "--workspace",
                str(REPO),
                "--brief",
                str(dup_json),
                "--sizes",
                "300x250",
                "--out",
                str(tmp_path / "d"),
            ]
        )
        == 1
    )
    m = _load_manifest(tmp_path / "d")
    assert m["summary"]["rendered"] == 1
    assert "duplicate offer_id" in m["errors"][0]["error"]


def test_backcompat_preset_render_and_variant_planner(tmp_path: Path) -> None:
    from core.host import boot_host
    from services.render_pipeline import RenderPipeline
    from services.variant_planner import VariantPlanner

    _, ctx, reg, _ = boot_host(REPO, None)
    pipe = RenderPipeline(reg, ctx, seed=7)
    res = pipe.render_preset("flat_minimal", out_root=tmp_path / "preset")
    assert len(res) == 4
    assert all(r.qa["passed"] for r in res)
    assert all("Demo render" in (r.copy_block.legal if r.copy_block else "") for r in res)

    brief = CreativeBrief.from_mapping({"offer_id": "x", "headline": "Hi", "max_variants": 2})
    canvases = VariantPlanner(seed=1).plan(brief)
    assert [(c.width, c.height) for c in canvases] == [(300, 250), (728, 90)]
    _ = PlacementSlot("s", 10, 10)  # frozen value object sanity
    _ = HookRegistry().names()
    _ = HostContext.from_config(REPO, boot_host(REPO, None)[0])
