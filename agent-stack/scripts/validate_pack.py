#!/usr/bin/env python3
"""Stdlib validator for agent-stack: JSON/TOML syntax, relative Markdown links, opt-in locked paths.

No files are locked by default. To guard specific repo paths against a git base ref, pass BOTH
--base <ref> and one or more --lock-file <repo-relative-path>.

Exit 0 = all checks passed; 1 = validation failure; 2 = usage/subprocess error.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

_MD_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_SKIP_PREFIXES = ("http://", "https://", "mailto:", "tel:", "#", "data:")


@dataclass(frozen=True)
class Issue:
    kind: str
    path: str
    detail: str


def iter_pack_files(pack: Path) -> list[Path]:
    skip_dirs = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv", "node_modules"}
    return sorted(
        p for p in pack.rglob("*")
        if p.is_file()
        and not any(part in skip_dirs or part.endswith(".egg-info") for part in p.relative_to(pack).parts)
    )


def check_data_files(files: list[Path], root: Path) -> tuple[list[Issue], int]:
    issues: list[Issue] = []
    count = 0
    for path in files:
        ext = path.suffix.lower()
        if ext not in {".json", ".toml"}:
            continue
        rel = path.relative_to(root).as_posix()
        count += 1
        try:
            raw = path.read_bytes()
            if ext == ".json":
                json.loads(raw.decode("utf-8"))
            else:
                tomllib.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            issues.append(Issue("parse", rel, str(exc)))
    return issues, count


def check_markdown_links(files: list[Path], root: Path) -> tuple[list[Issue], int]:
    issues: list[Issue] = []
    count = 0
    for path in files:
        if path.suffix.lower() != ".md":
            continue
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        # Strip fenced code blocks so CLI snippets like `[dev]` / example links aren't parsed as files.
        prose = re.sub(r"```.*?```", "", text, flags=re.S)
        for target in _MD_LINK.findall(prose):
            if target.startswith(_SKIP_PREFIXES):
                continue
            target = unquote(target.split("#", 1)[0])
            if not target:
                continue
            count += 1
            resolved = (path.parent / target).resolve()
            if root.resolve() not in resolved.parents and resolved != root.resolve():
                issues.append(Issue("link-escape", rel, target))
            elif not resolved.exists():
                issues.append(Issue("broken-link", rel, target))
    return issues, count


def check_locked_files(
    we_root: Path, base: str | None, locked_files: tuple[str, ...] | list[str] = ()
) -> list[Issue]:
    if not base or not locked_files:
        return []
    issues: list[Issue] = []
    for rel in locked_files:
        p = PurePosixPath(rel)
        if p.is_absolute() or not p.parts or any(part in ("..", "") for part in p.parts) or "\\" in rel:
            issues.append(Issue("locked-file-invalid", rel, "must be a safe repo-relative path"))
            continue
        proc = subprocess.run(
            ["git", "-C", str(we_root), "diff", "--quiet", base, "--", p.as_posix()],
            capture_output=True,
        )
        if proc.returncode == 1:
            issues.append(Issue("locked-file-modified", p.as_posix(), f"tracked diff vs {base}"))
        elif proc.returncode not in (0, 1):
            issues.append(Issue("locked-file-check-error", p.as_posix(), proc.stderr.decode(errors="replace").strip()))
    return issues


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pack", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--we-root", type=Path, default=Path(__file__).resolve().parents[2])
    ap.add_argument("--base", default=None, help="git base SHA/ref (used only together with --lock-file)")
    ap.add_argument(
        "--lock-file", action="append", default=[], metavar="REL",
        help="repo-relative path that must not differ from --base (repeatable; default: none)",
    )
    args = ap.parse_args(argv)
    pack = args.pack.resolve()
    files = iter_pack_files(pack)
    data_issues, data_count = check_data_files(files, pack)
    link_issues, link_count = check_markdown_links(files, pack)
    lock_issues = check_locked_files(args.we_root.resolve(), args.base, args.lock_file)
    issues = [*data_issues, *link_issues, *lock_issues]
    for issue in issues:
        print(f"{issue.kind}: {issue.path}: {issue.detail}", file=sys.stderr)
    lock_label = f"on ({len(args.lock_file)} path(s))" if (args.base and args.lock_file) else "off"
    print(
        f"agent-stack pack: {len(files)} files, {data_count} JSON/TOML parsed, "
        f"{link_count} relative links checked, locked-files check={lock_label} -> "
        f"{'FAIL' if issues else 'PASS'}"
    )
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
