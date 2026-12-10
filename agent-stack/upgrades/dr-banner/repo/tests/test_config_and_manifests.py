from __future__ import annotations

from pathlib import Path

import pytest

from contracts.errors import PluginLoadError
from utils.config_loader import load_config, load_presets
from utils.manifest_io import read_manifest
from utils.timer import Stopwatch

REPO = Path(__file__).resolve().parents[1]


def test_load_config_returns_typed_host_config_not_none() -> None:
    cfg = load_config(REPO / "config" / "plugins.toml")
    assert cfg.assets_root == "assets"
    assert cfg.render_root == "renders"
    assert cfg.deterministic_default_seed == 6767
    assert cfg.strict_plugins is True
    assert cfg.enabled_plugins == [
        "ad_creative_copygen",
        "ad_creative_styler",
        "ad_creative_brandkit",
        "ad_creative_exporter",
    ]
    assert cfg.plugin_caps["ad_creative_brandkit"] == ["fs:read"]
    assert cfg.plugin_caps["ad_creative_copygen"] == []


@pytest.mark.parametrize(
    "bad", ["../outside", "/abs/path", "a/../../b", "C:\\temp", "C:/temp", "\\\\server\\share"]
)
def test_load_config_rejects_escaping_roots(tmp_path: Path, bad: str) -> None:
    f = tmp_path / "plugins.toml"
    f.write_text(f"[host]\nassets_root = '{bad}'\n", encoding="utf-8")
    with pytest.raises(PluginLoadError):
        load_config(f)


def test_load_config_rejects_bad_toml_and_bad_caps_type(tmp_path: Path) -> None:
    f = tmp_path / "plugins.toml"
    f.write_text("[host\n", encoding="utf-8")
    with pytest.raises(PluginLoadError):
        load_config(f)
    f.write_text('[capabilities]\n"x" = "fs:read"\n', encoding="utf-8")
    with pytest.raises(PluginLoadError):
        load_config(f)


def test_load_presets_normalizes_hex_and_keeps_style_extras() -> None:
    presets = load_presets(REPO / "config" / "presets.toml")
    assert set(presets) == {"flat_minimal", "bold_retail", "soft_gradient"}
    assert presets["soft_gradient"].extras["style"] == "soft_gradient"
    assert all(c.startswith("#") and len(c) == 7 for c in presets["flat_minimal"].palette)
    assert load_presets(REPO / "config" / "missing.toml") == {}


def test_read_manifest_accepts_06_and_07_rejects_unknown_major(tmp_path: Path) -> None:
    p = tmp_path / "manifest.toml"
    for ver in ("0.6", "0.7.0"):
        p.write_text(f'[plugin]\nname = "x"\nversion = "1.0.0"\napi_version = "{ver}"\n', encoding="utf-8")
        assert read_manifest(p).name == "x"
    p.write_text('[plugin]\nname = "x"\nversion = "1.0.0"\napi_version = "9.9"\n', encoding="utf-8")
    with pytest.raises(PluginLoadError, match="api_version"):
        read_manifest(p)
    with pytest.raises(PluginLoadError, match="missing"):
        read_manifest(tmp_path / "nope.toml")


def test_stopwatch_returns_nonnegative_int_ms() -> None:
    with Stopwatch() as sw:
        sum(range(1000))
    assert isinstance(sw.elapsed_ms, int)
    assert sw.elapsed_ms >= 0
