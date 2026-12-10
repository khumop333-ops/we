from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image, ImageDraw

import utils.text_fit as tf
from utils.color import contrast_ratio, ensure_contrast, mix_hex, normalize_hex


def test_wcag_reference_values() -> None:
    assert contrast_ratio("#FFFFFF", "#000000") == pytest.approx(21.0, abs=1e-9)
    assert contrast_ratio("#FFFFFF", "#FFFFFF") == pytest.approx(1.0, abs=1e-9)
    assert contrast_ratio("#777777", "#000000") == pytest.approx(4.689, abs=0.01)
    assert normalize_hex("#0f8") == "#00FF88"
    assert mix_hex("#000000", "#FFFFFF", 0.5) == "#808080"
    with pytest.raises(ValueError):
        normalize_hex("red")


def test_low_contrast_brand_accent_is_repaired_and_disclosed() -> None:
    choice = ensure_contrast("#FACC15", "#FAF9F5", min_ratio=4.5)
    assert choice.original_color == "#FACC15"
    assert choice.adjusted is True
    assert choice.passed is True
    assert choice.ratio >= 4.5


@pytest.mark.parametrize("bg", ["#777777", "#B45309", "#FACC15", "#1F3A2E", "#0284C7", "#312E81", "#FAF9F5"])
def test_contrast_repair_always_reaches_aa_on_solid_fill(bg: str) -> None:
    choice = ensure_contrast("#FACC15", bg, preferred=("#B45309",), min_ratio=4.5)
    assert choice.passed is True
    assert choice.ratio >= 4.5


def test_fit_text_wraps_and_shrinks_within_box() -> None:
    img = Image.new("RGB", (300, 250))
    draw = ImageDraw.Draw(img)
    resolver = tf.FontResolver()
    fitted = tf.fit_text(
        draw,
        "Free brake check with any full commuter service booked this June",
        box_width=180,
        box_height=90,
        resolver=resolver,
        requested_font="Sans-Bold",
        max_size=24,
        min_size=10,
    )
    assert fitted.fits is True
    assert fitted.truncated is False
    assert fitted.block_height <= 90
    assert fitted.max_line_width <= 180
    assert len(fitted.lines) >= 2


def test_fit_text_flags_impossible_box_instead_of_overflowing() -> None:
    draw = ImageDraw.Draw(Image.new("RGB", (100, 100)))
    fitted = tf.fit_text(
        draw,
        "A very long headline that cannot possibly fit into four vertical pixels",
        box_width=60,
        box_height=4,
        resolver=tf.FontResolver(),
        requested_font="Sans-Bold",
        max_size=20,
        min_size=9,
    )
    assert fitted.fits is False
    assert fitted.block_height <= 4


def test_zero_height_box_never_reports_nonempty_copy_as_fitting() -> None:
    draw = ImageDraw.Draw(Image.new("RGB", (100, 100)))
    for h in (0, 1, 3):
        fitted = tf.fit_text(
            draw,
            "Must not vanish",
            box_width=80,
            box_height=h,
            resolver=tf.FontResolver(),
            requested_font="Sans-Bold",
            max_size=16,
            min_size=10,
        )
        assert fitted.fits is False
        assert fitted.truncated is True
    empty = tf.fit_text(
        draw,
        "   ",
        box_width=80,
        box_height=0,
        resolver=tf.FontResolver(),
        requested_font="Sans-Regular",
        max_size=12,
        min_size=9,
    )
    assert empty.fits is True


def test_font_resolver_prefers_bundled_asset_then_builtin(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    system_ttf = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    if system_ttf.is_file():
        payload = system_ttf.read_bytes()
        resolver = tf.FontResolver(
            read_asset=lambda rel: (
                payload if rel == "fonts/Client-Bold.ttf" else (_ for _ in ()).throw(FileNotFoundError(rel))
            )
        )
        r = resolver.resolve("Client-Bold")
        assert r.source == "asset"
        assert resolver.load(r, 16) is not None

    monkeypatch.setattr(tf, "_SYSTEM_FONT_DIRS", (str(tmp_path / "empty"),))
    builtin = tf.FontResolver().resolve("Inter-Bold")
    assert builtin.source == "pillow-builtin"
    font = tf.FontResolver().load(builtin, 18)
    assert font.getbbox("Ag")[3] > 0
