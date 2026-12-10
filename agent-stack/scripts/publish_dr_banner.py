#!/usr/bin/env python3
"""Publish upgrades/dr-banner/repo to khumop333-ops/Dr.-Banner via the Git Data API.

Dry-run by default. With --yes:
  1. Re-reads default branch head + recursive tree.
  2. Refuses unexpected base commits unless already at target tree (or --allow-other-base).
  3. Creates backup/pre-v0.7.0-<date>-<sha8> first (verifies it if it already exists).
  4. Uploads changed blobs, builds one tree, creates one commit, PATCHes branch force=false.
  5. Re-reads the remote tree and verifies every file's git blob SHA + mode, zero leftovers,
     and that index.html has no script / external redirect.

Exit: 0 ok (or dry-run), 1 refused/failed verification, 2 usage/auth error.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

Runner = Callable[[list[str], str | None], tuple[int, str, str]]
DEFAULT_REPO = "khumop333-ops/Dr.-Banner"
DEFAULT_SRC = Path(__file__).resolve().parents[1] / "upgrades" / "dr-banner" / "repo"
EXPECTED_BASE = "7671e41da4f6b5d9ec26ecdbb30295f6250ac142"
COMMIT_MESSAGE = (
    "feat(host): repair v0.7.0 CLI + built-in plugins, add QA/tests/CI, remove .exe redirect\n\n"
    "- complete truncated config_loader and add manifest/logging/timer utilities\n"
    "- load workspace plugins by file path with manifest-intersect-config capabilities\n"
    "- add copygen/styler/brandkit/exporter built-ins, TOML presets, brand kits & examples\n"
    "- implement aspect-driven composer, 12-size bundles, WCAG/overflow/safe-area/weight QA\n"
    "- bind core_sha256 to inputs/outputs (no wall clock, duration_ms, or absolute out path)\n"
    "- stream-cap ctx.fetch at 5 MiB and block redirects/non-http schemes\n"
    "- replace fake v2.4.1 .exe Release Hub (auto-redirect to gitscore.cc) with static docs\n"
    "- add 52 pytest tests, Ruff + mypy config, honest docs, and GitHub Actions CI\n"
)
_SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv", "renders", "exports", "node_modules"}


@dataclass(frozen=True)
class SourceFile:
    path: str
    mode: str
    blob_sha: str
    data: bytes


@dataclass
class Plan:
    repo: str
    branch: str
    head_sha: str
    base_tree: str
    backup_ref: str
    upserts: list[SourceFile]
    deletes: list[str]
    unchanged: int
    total_source_files: int

    @property
    def has_changes(self) -> bool:
        return bool(self.upserts or self.deletes)


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\x00" + data).hexdigest()


def collect_source(src: Path) -> list[SourceFile]:
    src = src.resolve()
    if not (src / "core" / "host.py").is_file() or not (src / "index.html").is_file():
        raise ValueError(f"not a repaired Dr.-Banner tree: {src}")
    out: list[SourceFile] = []
    for p in sorted(src.rglob("*")):
        rel = p.relative_to(src)
        if any(part in _SKIP_DIRS or part.endswith(".egg-info") for part in rel.parts) or p.name.endswith(".pyc"):
            continue
        if p.is_symlink():
            raise ValueError(f"refusing symlink in publish source: {rel.as_posix()}")
        if p.is_dir():
            continue
        data = p.read_bytes()
        mode = "100755" if (p.stat().st_mode & 0o111) else "100644"
        out.append(SourceFile(rel.as_posix(), mode, git_blob_sha(data), data))
    if any(f.path.startswith(".env") for f in out):
        raise ValueError("refusing to publish .env files")
    return out


def assert_index_clean(html: str) -> None:
    low = html.lower()
    for bad in ("gitscore.cc", "window.location", "<script", "setinterval(", "redirect_url"):
        if bad in low:
            raise ValueError(f"index.html still contains forbidden redirect marker {bad!r}")


def gh_runner(args: list[str], input_text: str | None = None) -> tuple[int, str, str]:
    cmd = ["gh", *args]
    if input_text is not None and "--input" not in cmd:
        cmd.extend(["--input", "-"])
    proc = subprocess.run(cmd, input=input_text, text=True, capture_output=True, timeout=60)
    return proc.returncode, proc.stdout, proc.stderr


def _api(runner: Runner, args: list[str], payload: dict[str, Any] | None = None) -> tuple[Any | None, str | None]:
    body = json.dumps(payload) if payload is not None else None
    rc, out, err = runner(args, body)
    if rc != 0:
        return None, (err.strip() or out.strip() or f"gh {' '.join(args)} exited {rc}")
    if not out.strip():
        return {}, None
    try:
        return json.loads(out), None
    except json.JSONDecodeError as exc:
        return None, f"non-JSON response from gh {' '.join(args)}: {exc}"


def _get_remote_tree(runner: Runner, repo: str, tree_sha: str) -> tuple[dict[str, tuple[str, str]], str | None]:
    data, err = _api(runner, ["api", f"repos/{repo}/git/trees/{tree_sha}?recursive=1"])
    if err or not isinstance(data, dict):
        return {}, err or "invalid tree response"
    if data.get("truncated"):
        return {}, "remote tree is truncated; refusing partial comparison"
    entries: dict[str, tuple[str, str]] = {}
    for item in data.get("tree", []):
        if item.get("type") == "commit":
            return {}, f"submodule present at {item.get('path')}; manual review required"
        if item.get("type") == "blob":
            entries[item["path"]] = (item.get("mode", "100644"), item.get("sha", ""))
    return entries, None


def plan_publish(
    repo: str,
    branch: str,
    source: list[SourceFile],
    runner: Runner,
    *,
    datestamp: str,
    expected_base: str | None = EXPECTED_BASE,
    allow_other_base: bool = False,
) -> tuple[Plan | None, dict[str, Any] | None, str | None]:
    meta, merr = _api(runner, ["api", f"repos/{repo}"])
    if merr or not isinstance(meta, dict):
        return None, None, f"repo lookup failed: {merr}"
    if meta.get("archived") or meta.get("disabled"):
        return None, None, f"{repo} is archived or disabled"
    ref, rerr = _api(runner, ["api", f"repos/{repo}/git/ref/heads/{branch}"])
    head_sha = ((ref or {}).get("object") or {}).get("sha") if isinstance(ref, dict) else None
    if rerr or not head_sha:
        return None, None, f"branch lookup failed: {rerr or 'missing sha'}"
    commit, cerr = _api(runner, ["api", f"repos/{repo}/git/commits/{head_sha}"])
    base_tree = ((commit or {}).get("tree") or {}).get("sha") if isinstance(commit, dict) else None
    if cerr or not base_tree:
        return None, None, f"head commit lookup failed: {cerr or 'missing tree'}"

    remote, terr = _get_remote_tree(runner, repo, base_tree)
    if terr:
        return None, None, terr
    src_map = {f.path: f for f in source}
    upserts = [
        f for f in source
        if f.path not in remote or remote[f.path] != (f.mode, f.blob_sha)
    ]
    deletes = sorted(set(remote) - set(src_map))
    unchanged = len(source) - len(upserts)
    backup = f"backup/pre-v0.7.0-{datestamp}-{head_sha[:8]}"
    plan = Plan(repo, branch, head_sha, base_tree, f"refs/heads/{backup}", upserts, deletes, unchanged, len(source))

    if not plan.has_changes:
        return plan, {
            "ok": True, "changed": False, "already_current": True, "repo": repo, "branch": branch,
            "commit": head_sha, "verified_files": len(source),
            "reason": f"{branch} already matches local v0.7.0 tree ({len(source)} files)",
        }, None
    if expected_base and head_sha != expected_base and not allow_other_base:
        return None, None, (
            f"{branch} moved to {head_sha} (expected {expected_base}); rebase patch or pass --allow-other-base after review"
        )
    return plan, None, None


def publish(
    repo: str,
    branch: str,
    src: Path,
    runner: Runner = gh_runner,
    *,
    yes: bool = False,
    datestamp: str | None = None,
    expected_base: str | None = EXPECTED_BASE,
    allow_other_base: bool = False,
    message: str = COMMIT_MESSAGE,
) -> dict[str, Any]:
    try:
        source = collect_source(src)
        index_html = next(f for f in source if f.path == "index.html").data.decode("utf-8")
        assert_index_clean(index_html)
    except (ValueError, OSError, StopIteration, UnicodeDecodeError) as exc:
        return {"ok": False, "changed": False, "reason": f"source validation failed: {exc}"}

    stamp = datestamp or dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d")
    try:
        plan, early, perr = plan_publish(
            repo, branch, source, runner,
            datestamp=stamp, expected_base=expected_base, allow_other_base=allow_other_base,
        )
    except ValueError as exc:
        return {"ok": False, "changed": False, "reason": str(exc)}
    if perr or plan is None:
        return {"ok": False, "changed": False, "reason": perr or "planning failed"}
    if early is not None:
        return early

    summary: dict[str, Any] = {
        "repo": repo,
        "branch": branch,
        "from": plan.head_sha,
        "backup_ref": plan.backup_ref,
        "upsert_count": len(plan.upserts),
        "delete_count": len(plan.deletes),
        "deletes": plan.deletes,
        "unchanged": plan.unchanged,
        "total_source_files": plan.total_source_files,
        "upload_bytes": sum(len(f.data) for f in plan.upserts),
    }
    if not yes:
        return {
            "ok": True, "changed": False, "dry_run": True, **summary,
            "reason": f"would create {plan.backup_ref} then commit {len(plan.upserts)} upsert(s) + {len(plan.deletes)} delete(s) to {branch} (force=false)",
        }

    # 1) Backup ref first; if it exists, it MUST point at the exact pre-update head.
    bres, berr = _api(
        runner,
        ["api", "-X", "POST", f"repos/{repo}/git/refs"],
        {"ref": plan.backup_ref, "sha": plan.head_sha},
    )
    if berr:
        if "Reference already exists" in berr:
            existing, eerr = _api(runner, ["api", f"repos/{repo}/git/ref/{plan.backup_ref.removeprefix('refs/')}"])
            ex_sha = ((existing or {}).get("object") or {}).get("sha") if isinstance(existing, dict) else None
            if eerr or ex_sha != plan.head_sha:
                return {"ok": False, "changed": False, **summary, "reason": f"backup ref exists at {ex_sha}, expected {plan.head_sha}"}
        else:
            return {"ok": False, "changed": False, **summary, "reason": f"backup ref creation failed (branch untouched): {berr}"}
    elif not isinstance(bres, dict):
        return {"ok": False, "changed": False, **summary, "reason": "unexpected backup ref response"}

    # 2) Upload changed blobs.
    blob_shas: dict[str, str] = {}
    for f in plan.upserts:
        blob, blerr = _api(
            runner,
            ["api", "-X", "POST", f"repos/{repo}/git/blobs"],
            {"content": base64.b64encode(f.data).decode("ascii"), "encoding": "base64"},
        )
        sha = (blob or {}).get("sha") if isinstance(blob, dict) else None
        if blerr or not sha:
            return {
                "ok": False, "changed": False, **summary,
                "reason": f"blob upload failed for {f.path} (branch untouched; backup kept): {blerr or 'missing sha'}",
            }
        blob_shas[f.path] = sha

    # 3) One tree + one commit + non-force ref update.
    tree_entries: list[dict[str, Any]] = [
        {"path": f.path, "mode": f.mode, "type": "blob", "sha": blob_shas[f.path]} for f in plan.upserts
    ]
    tree_entries.extend(
        {"path": p, "mode": "100644", "type": "blob", "sha": None} for p in plan.deletes
    )
    new_tree, t_err = _api(
        runner,
        ["api", "-X", "POST", f"repos/{repo}/git/trees"],
        {"base_tree": plan.base_tree, "tree": tree_entries},
    )
    tree_sha = (new_tree or {}).get("sha") if isinstance(new_tree, dict) else None
    if t_err or not tree_sha:
        return {"ok": False, "changed": False, **summary, "reason": f"tree creation failed (branch untouched): {t_err}"}

    new_commit, c_err = _api(
        runner,
        ["api", "-X", "POST", f"repos/{repo}/git/commits"],
        {"message": message, "tree": tree_sha, "parents": [plan.head_sha]},
    )
    commit_sha = (new_commit or {}).get("sha") if isinstance(new_commit, dict) else None
    if c_err or not commit_sha:
        return {"ok": False, "changed": False, **summary, "reason": f"commit creation failed (branch untouched): {c_err}"}

    updated, u_err = _api(
        runner,
        ["api", "-X", "PATCH", f"repos/{repo}/git/refs/heads/{branch}"],
        {"sha": commit_sha, "force": False},
    )
    if u_err or not isinstance(updated, dict):
        return {
            "ok": False, "changed": False, **summary, "commit": commit_sha,
            "reason": f"branch update rejected (never force-pushed; commit {commit_sha} + backup preserved): {u_err}",
        }

    # 4) Verify remote head + full recursive tree against local git blob SHAs.
    ver_ref, v_err = _api(runner, ["api", f"repos/{repo}/git/ref/heads/{branch}"])
    live_sha = ((ver_ref or {}).get("object") or {}).get("sha") if isinstance(ver_ref, dict) else None
    if v_err or live_sha != commit_sha:
        return {"ok": False, "changed": True, **summary, "commit": commit_sha, "reason": f"post-update head mismatch: {live_sha} vs {commit_sha} ({v_err or ''})"}
    ver_commit, vc_err = _api(runner, ["api", f"repos/{repo}/git/commits/{live_sha}"])
    live_tree = ((ver_commit or {}).get("tree") or {}).get("sha") if isinstance(ver_commit, dict) else None
    if vc_err or not live_tree:
        return {"ok": False, "changed": True, **summary, "commit": commit_sha, "reason": f"post-update commit read failed: {vc_err}"}
    try:
        remote_after, vt_err = _get_remote_tree(runner, repo, live_tree)
    except ValueError as exc:
        return {"ok": False, "changed": True, **summary, "commit": commit_sha, "reason": str(exc)}
    if vt_err:
        return {"ok": False, "changed": True, **summary, "commit": commit_sha, "reason": f"post-update tree read failed: {vt_err}"}
    expected_after = {(f.path): (f.mode, f.blob_sha) for f in source}
    if remote_after != expected_after:
        missing = sorted(set(expected_after) - set(remote_after))[:5]
        extra = sorted(set(remote_after) - set(expected_after))[:5]
        wrong = sorted(p for p in set(expected_after) & set(remote_after) if expected_after[p] != remote_after[p])[:5]
        return {
            "ok": False, "changed": True, **summary, "commit": commit_sha,
            "reason": f"tree verification mismatch missing={missing} extra={extra} wrong={wrong}",
        }

    return {
        "ok": True, "changed": True, **summary, "commit": commit_sha, "tree": live_tree,
        "verified_files": len(expected_after),
        "commit_url": f"https://github.com/{repo}/commit/{commit_sha}",
        "compare_url": f"https://github.com/{repo}/compare/{plan.head_sha}...{commit_sha}",
        "reason": f"published v0.7.0 to {repo}@{branch}; verified {len(expected_after)} files; pre-upgrade head saved at {plan.backup_ref}",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--branch", default=None, help="target branch (default: repo default branch, normally main)")
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC)
    ap.add_argument("--yes", action="store_true", help="perform live Git Data writes (default: dry-run)")
    ap.add_argument("--allow-other-base", action="store_true", help=f"permit a base other than {EXPECTED_BASE[:12]} after review")
    ap.add_argument("--json-out", type=Path, help="write result JSON")
    args = ap.parse_args(argv)

    branch = args.branch
    if branch is None:
        meta, merr = _api(gh_runner, ["api", f"repos/{args.repo}"])
        if merr or not isinstance(meta, dict) or not meta.get("default_branch"):
            print(f"publish_dr_banner: cannot resolve default branch: {merr}", file=sys.stderr)
            return 2
        branch = str(meta["default_branch"])

    res = publish(
        args.repo, branch, args.src,
        yes=args.yes, allow_other_base=args.allow_other_base,
    )
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"[{'OK' if res['ok'] else 'FAIL'}] {res['reason']}")
    if res.get("commit_url"):
        print(f"  Commit:  {res['commit_url']}")
        print(f"  Compare: {res['compare_url']}")
    if res.get("backup_ref"):
        print(f"  Backup:  {res['backup_ref']}")
    if not res["ok"]:
        reason = str(res.get("reason", ""))
        return 2 if ("403" in reason or "Resource not accessible" in reason or "lookup failed" in reason) else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
