# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 0.7.x   | yes       |
| <= 0.6  | no (upgrade: 0.6 checkouts shipped an incomplete `utils/config_loader.py`) |

There are no compiled binaries or GitHub Releases published from this repository. **Do not
download or allow-list `.exe` installers claiming to be this project.**

## Reporting a vulnerability

Use GitHub's **private vulnerability reporting** (Security → Advisories → *Report a vulnerability*)
on the repository you obtained this code from. Include the host version (`python -m core.host --list-plugins`),
OS/Python version, `[capabilities]` block, and a minimal reproduction. For non-sensitive bugs,
open a normal issue with `--trace` logs (redact client copy and paths first).

## What changed in 0.7.0 (supply-chain note)

Prior checkouts contained a root `index.html` titled *"Release Hub - Windows Installer v2.4.1"*
that claimed a 145 MB digitally signed Windows build and **auto-redirected after 8 seconds (and on
button click) to `https://gitscore.cc`**, an external domain unrelated to the Python code here.
`index.html` is now a static project page with no redirects, countdowns, or external requests.
If you previously served the old page on GitHub Pages or clicked through, treat anything
downloaded from that redirect as untrusted.

## Threat model & honest boundary

The main trust boundary is **plugin loading**. Plugins are Python modules executed **in-process**:

- **What the host enforces:**
  - Plugins load only from `<workspace>/extensions/<short_name>/plugin.py` (`short_name` must match
    `^[a-z][a-z0-9_]*$` and `manifest.name`), loaded by resolved file path so `--workspace` cannot
    silently reuse a same-named module from `sys.path`.
  - Effective capabilities = `manifest.capabilities ∩ config/plugins.toml [capabilities]`
    (**default deny**; dropped requests are logged as warnings).
  - `ctx.read_asset(rel)` requires `fs:read` and resolves strictly inside `assets_root`
    (rejects `..`, absolute paths, NUL bytes, Windows drive/UNC paths, and symlink escapes).
  - `ctx.write_render(rel, bytes)` requires `fs:write` and resolves strictly inside
    `render_root` or `export_root` (default `renders/`, `exports/`); `config/` and `assets/` are not writable.
  - `ctx.fetch(url)` requires `net:http`, allows only `http`/`https`, and caps responses at 5 MiB.
    There is **no interactive first-run prompt**: grant `net:http` explicitly in `[capabilities]`.
  - Capability/path violations raise `PluginSandboxError`. During `register()`, this becomes a
    `PluginLoadError` (aborts startup under `strict_plugins = true`; plugin skipped with
    `--no-strict-plugins`).
- **What the host does NOT enforce:** `HostContext` guards host-mediated I/O helpers; it is **not**
  an OS/seccomp/VM sandbox. A malicious plugin can still `import os` or call `open()` directly in
  Python. **Only enable third-party plugins you have read and trust**, or run untrusted workloads
  inside a container/VM with least-privilege filesystem and network access.

## Host & input handling

- Built-in copy/style/export plugins require no network and no API keys.
- User-supplied brief text, CSV cells, and hero images are **data**: Pillow decodes images (keep
  Pillow updated for decoder CVEs), copy is drawn as text (never executed), and `manifest.json` /
  `QA_REPORT.md` escape Markdown table pipes. Treat briefs from external sources as untrusted input.
- Keep client brand kits, unreleased offers, and any `config/*.secret.toml` / `.env` out of Git
  (see `.gitignore`).
- Never put credentials into brief fields, `copy_args`, or plugin URLs.

## Hardening checklist for plugin authors

- Declare the minimum `capabilities` in `manifest.toml`; request `net:http` / `fs:write` only when essential.
- Perform file/network I/O through `ctx` (`read_asset`, `write_render`, `fetch`), never raw path concatenation.
- Never shell out from a plugin, never log secrets or full remote responses, and keep seeded output deterministic.
- Do not fetch or execute code at import or registration time.
