from __future__ import annotations

import warnings
from pathlib import Path

import pytest

from contracts.errors import PluginLoadError, PluginSandboxError, RenderError
from contracts.plugin_contract import PluginManifest
from contracts.render_contract import CanvasSpec, CopyBlock, RenderRequest, StylePreset
from core.context import HostContext
from core.host import boot_host
from core.registry import HookRegistry
from handlers.copy_handler import CopyHandler
from services.asset_store import AssetStore
from utils.config_loader import HostConfig

REPO = Path(__file__).resolve().parents[1]


def make_ctx(tmp_path: Path, caps: dict[str, list[str]] | None = None) -> tuple[HostContext, HostConfig]:
    (tmp_path / "assets").mkdir(parents=True, exist_ok=True)
    (tmp_path / "assets" / "ok.txt").write_text("hello", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("outside-assets", encoding="utf-8")
    cfg = HostConfig(plugin_caps=caps or {})
    return HostContext.from_config(tmp_path, cfg), cfg


def test_plugin_caps_are_manifest_intersect_config_with_default_deny(tmp_path: Path) -> None:
    host, cfg = make_ctx(tmp_path, {"p": ["fs:read"]})
    m = PluginManifest(name="p", version="1", capabilities=["fs:read", "net:http"])
    scoped = host.for_plugin("p", m, cfg)
    assert scoped.granted_caps == frozenset({"fs:read"})
    unlisted = host.for_plugin("other", m, cfg)
    assert unlisted.granted_caps == frozenset()


def test_asset_reads_and_traversal_are_confined_to_assets(tmp_path: Path) -> None:
    host, cfg = make_ctx(tmp_path, {"p": ["fs:read"], "denied": []})
    m = PluginManifest(name="denied", version="1", capabilities=["fs:read", "net:http"])
    denied = host.for_plugin("denied", m, cfg)
    with pytest.raises(PluginSandboxError):
        denied.read_asset("ok.txt")
    with pytest.raises(PluginSandboxError):
        denied.fetch("https://example.com")

    reader = host.for_plugin("p", PluginManifest(name="p", version="1", capabilities=["fs:read"]), cfg)
    assert reader.read_asset("ok.txt") == b"hello"
    for bad in ("../secret.txt", "/etc/passwd", "a/../../secret.txt", "C:\\Windows\\win.ini"):
        with pytest.raises(PluginSandboxError):
            reader.read_asset(bad)


def test_plugin_writes_require_grant_and_stay_in_render_or_export_roots(tmp_path: Path) -> None:
    host, cfg = make_ctx(tmp_path)
    no_write = host.for_plugin("p", PluginManifest(name="p", version="1", capabilities=["fs:write"]), cfg)
    with pytest.raises(PluginSandboxError):
        no_write.write_render("renders/a.png", b"x")

    cfg_w = HostConfig(plugin_caps={"p": ["fs:write"]})
    writer = host.for_plugin("p", PluginManifest(name="p", version="1", capabilities=["fs:write"]), cfg_w)
    writer.write_render("renders/sub/a.png", b"png")
    writer.write_render("exports/m.json", b"{}")
    assert (tmp_path / "renders" / "sub" / "a.png").read_bytes() == b"png"
    for bad in ("config/evil.toml", "renders/../config/evil.toml", "assets/evil.png", "renders_abs/x"):
        with pytest.raises(PluginSandboxError):
            writer.write_render(bad, b"x")


def test_fetch_rejects_non_http_schemes_even_with_net_grant(tmp_path: Path) -> None:
    host, _ = make_ctx(tmp_path)
    cfg = HostConfig(plugin_caps={"p": ["net:http"]})
    net = host.for_plugin("p", PluginManifest(name="p", version="1", capabilities=["net:http"]), cfg)
    with pytest.raises(PluginSandboxError):
        net.fetch("file:///etc/passwd")


def test_fetch_streams_up_to_cap_and_blocks_redirects_and_oversize(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import contextlib

    import httpx

    from core import context as context_mod

    host, _ = make_ctx(tmp_path)
    cfg = HostConfig(plugin_caps={"p": ["net:http"]})
    net = host.for_plugin("p", PluginManifest(name="p", version="1", capabilities=["net:http"]), cfg)

    class _FakeResp:
        def __init__(self, status: int, headers: dict[str, str], chunks: list[bytes]) -> None:
            self.status_code = status
            self.is_redirect = 300 <= status < 400
            self.is_error = status >= 400
            self.headers = headers
            self._chunks = chunks

        def iter_bytes(self, chunk_size: int = 65536):
            yield from self._chunks

    def fake_stream(mode: str, monkey: pytest.MonkeyPatch, resp: _FakeResp) -> None:
        @contextlib.contextmanager
        def _stream(method: str, url: str, **kwargs: object):
            assert method == "GET"
            assert kwargs.get("follow_redirects") is False
            yield resp

        monkey.setattr(context_mod.httpx, "stream", _stream)

    fake_stream("ok", monkeypatch, _FakeResp(200, {}, [b"ab", b"cd"]))
    assert net.fetch("https://example.com/data") == b"abcd"

    fake_stream("redirect", monkeypatch, _FakeResp(302, {"location": "https://evil.invalid"}, []))
    with pytest.raises(PluginSandboxError, match="HTTP 302"):
        net.fetch("https://example.com/r")

    fake_stream(
        "declared",
        monkeypatch,
        _FakeResp(200, {"content-length": str(context_mod._MAX_FETCH_BYTES + 1)}, []),
    )
    with pytest.raises(PluginSandboxError, match="exceeds"):
        net.fetch("https://example.com/big")

    monkeypatch.setattr(context_mod, "_MAX_FETCH_BYTES", 10)
    fake_stream("chunked", monkeypatch, _FakeResp(200, {}, [b"123456", b"78901"]))
    with pytest.raises(PluginSandboxError, match="exceeds"):
        net.fetch("https://example.com/chunked")

    def _timeout(*args: object, **kwargs: object):
        raise httpx.ConnectTimeout("slow")

    monkeypatch.setattr(context_mod.httpx, "stream", _timeout)
    with pytest.raises(PluginSandboxError, match="HTTP request failed"):
        net.fetch("https://example.com/slow")


def test_registry_rejects_duplicate_hooks_with_owner_names_and_bad_hex() -> None:
    reg = HookRegistry()
    reg.add_copy_provider("default", lambda b: {"headline": "a"}, owner="one")
    with pytest.raises(PluginLoadError, match="one.*two"):
        reg.add_copy_provider("default", lambda b: {"headline": "b"}, owner="two")
    with pytest.raises(PluginLoadError):
        reg.add_style_preset("bad", StylePreset(name="bad", palette=["not-a-color"]), owner="one")
    with pytest.raises(RenderError, match="available"):
        reg.style_preset("missing")


def test_copy_handler_handles_mapping_legacy_str_and_rejects_bad_type() -> None:
    reg = HookRegistry()
    reg.add_copy_provider("map", lambda b: {"headline": "Hi", "cta": "Go"}, owner="t")
    reg.add_copy_provider("legacy", lambda b: "Legacy headline", owner="t")  # type: ignore[arg-type]
    reg.add_copy_provider("broken", lambda b: 42, owner="t")  # type: ignore[arg-type]
    ch = CopyHandler(reg)
    assert ch.generate("map", {}).cta == "Go"
    assert ch.generate("legacy", {}).headline == "Legacy headline"
    with pytest.raises(RenderError):
        ch.generate("broken", {})


def test_boot_host_loads_all_builtins_and_enforces_strict_plugins(tmp_path: Path) -> None:
    _, _, reg, loaded = boot_host(REPO, None)
    assert [p.name for p in loaded] == [
        "ad_creative_copygen",
        "ad_creative_styler",
        "ad_creative_brandkit",
        "ad_creative_exporter",
    ]
    assert {"flat_minimal", "bold_retail", "soft_gradient", "swiss_grid", "warm_editorial"} <= set(
        reg.names()["preset"]
    )
    assert reg.brand_kit("example-client").palette[0] == "#1F3A2E"
    assert reg.brand_kit("northstar-demo").label == "Northstar (Demo)"
    with pytest.raises(RenderError, match="unknown brand kit"):
        reg.brand_kit("does-not-exist")

    # Missing enabled plugin fails fast by default; strict_override=False tolerates.
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir()
    import shutil

    shutil.copytree(
        REPO / "extensions",
        tmp_path / "extensions",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    text = (
        (REPO / "config" / "plugins.toml")
        .read_text(encoding="utf-8")
        .replace('"ad_creative_copygen",', '"ad_creative_copygen",\n    "missing_plugin",')
    )
    (cfg_dir / "plugins.toml").write_text(text, encoding="utf-8")
    (cfg_dir / "presets.toml").write_text("", encoding="utf-8")
    with pytest.raises(PluginLoadError, match="missing_plugin"):
        boot_host(tmp_path, None)
    _, _, _, loaded_soft = boot_host(tmp_path, None, strict_override=False)
    assert len(loaded_soft) == 4


def _write_plugin(ws: Path, name: str, body: str, caps: list[str]) -> None:
    pkg = ws / "extensions" / name
    pkg.mkdir(parents=True, exist_ok=True)
    cap_toml = ", ".join(f'"{c}"' for c in caps)
    (pkg / "manifest.toml").write_text(
        f'[plugin]\nname = "{name}"\nversion = "1.0.0"\napi_version = "0.7"\n'
        f"capabilities = [{cap_toml}]\nhooks = []\n",
        encoding="utf-8",
    )
    (pkg / "plugin.py").write_text(body, encoding="utf-8")


def test_workspace_plugins_load_from_that_workspace_not_sys_path(tmp_path: Path) -> None:
    ws = tmp_path / "alt-ws"
    (ws / "config").mkdir(parents=True)
    (ws / "assets").mkdir()
    (ws / "config" / "plugins.toml").write_text(
        '[host]\nassets_root = "assets"\nstrict_plugins = true\n'
        '[enabled]\nplugins = ["ad_creative_copygen", "custom_local"]\n'
        '[capabilities]\n"ad_creative_copygen" = []\n"custom_local" = []\n',
        encoding="utf-8",
    )
    # Same short name as a repo builtin, but different implementation on disk.
    _write_plugin(
        ws,
        "ad_creative_copygen",
        "def register(registry):\n"
        '    registry.add_copy_provider("default", lambda b: {"headline": "FROM_ALT_WORKSPACE"})\n',
        [],
    )
    _write_plugin(
        ws,
        "custom_local",
        "def register(registry, ctx):\n"
        "    assert ctx.granted_caps == frozenset()\n"
        '    registry.add_copy_provider("alt", lambda b: {"headline": "ALT", "cta": "Go"})\n',
        [],
    )
    _, _, reg, loaded = boot_host(ws, None)
    assert [p.name for p in loaded] == ["ad_creative_copygen", "custom_local"]
    assert all(str(ws.resolve()) in p.module or "ad_banner_ext_" in p.module for p in loaded)
    assert CopyHandler(reg).generate("default", {}).headline == "FROM_ALT_WORKSPACE"
    assert CopyHandler(reg).generate("alt", {}).cta == "Go"


def test_sandbox_escape_during_register_becomes_plugin_load_error(tmp_path: Path) -> None:
    ws = tmp_path / "esc-ws"
    (ws / "config").mkdir(parents=True)
    (ws / "assets").mkdir()
    (ws / "config" / "plugins.toml").write_text(
        '[host]\nassets_root = "assets"\nstrict_plugins = true\n'
        '[enabled]\nplugins = ["esc"]\n[capabilities]\n"esc" = []\n',
        encoding="utf-8",
    )
    _write_plugin(
        ws,
        "esc",
        'def register(registry, ctx):\n    ctx.read_asset("secret.txt")\n',
        ["fs:read"],
    )
    with pytest.raises(PluginLoadError, match="sandbox violation"):
        boot_host(ws, None)
    _, _, _, loaded = boot_host(ws, None, strict_override=False)
    assert loaded == []


def test_manifest_name_must_match_directory(tmp_path: Path) -> None:
    ws = tmp_path / "mismatch-ws"
    (ws / "config").mkdir(parents=True)
    (ws / "config" / "plugins.toml").write_text('[enabled]\nplugins = ["folder_name"]\n', encoding="utf-8")
    _write_plugin(ws, "folder_name", "def register(registry):\n    pass\n", [])
    p = ws / "extensions" / "folder_name" / "manifest.toml"
    p.write_text(
        p.read_text(encoding="utf-8").replace('name = "folder_name"', 'name = "other"'), encoding="utf-8"
    )
    with pytest.raises(PluginLoadError, match="must match package directory"):
        boot_host(ws, None)


def test_render_request_accepts_legacy_copy_alias_without_shadow_warning() -> None:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        req = RenderRequest(
            canvas=CanvasSpec(width=300, height=250),
            copy=CopyBlock(headline="Hello"),
            preset=StylePreset(name="p", palette=["#000000", "#FFFFFF", "#0000FF"]),
        )
    assert req.copy_block.headline == "Hello"
    assert [w for w in caught if "shadows" in str(w.message)] == []


def test_asset_store_blocks_escape_and_lists_kits(tmp_path: Path) -> None:
    (tmp_path / "brand_kits").mkdir()
    (tmp_path / "brand_kits" / "b.toml").write_text("", encoding="utf-8")
    (tmp_path / "brand_kits" / "a.toml").write_text("", encoding="utf-8")
    store = AssetStore(tmp_path)
    assert store.list_brand_kits() == ["a", "b"]
    with pytest.raises(ValueError):
        store.read("../outside.txt")
