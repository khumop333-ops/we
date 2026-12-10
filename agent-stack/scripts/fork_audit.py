#!/usr/bin/env python3
"""Audit a GitHub account's forks against upstream and plan/apply safe syncs.

Default mode is READ-ONLY: collects fork + parent metadata, ahead/behind compare
status, latest release tag, and curated stack rules, then writes JSON + Markdown
reports and prints the safe fast-forward plan.

Applying a sync is opt-in and conservative:
  * requires --apply --yes AND one or more explicit --repo owner/name flags
  * only touches forks whose live compare is status=="behind" AND ahead_by==0
  * re-verifies merge_base == current fork branch SHA immediately before update
  * creates refs/heads/backup/pre-sync-YYYYMMDD-<sha8> before updating
  * updates the branch ref with force=false (pure fast-forward only)

Exit codes:
  0 success (or dry-run)
  1 one or more requested syncs failed / were unsafe
  2 usage or gh error
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

Runner = Callable[[list[str]], tuple[int, str, str]]
DEFAULT_RULES = Path(__file__).resolve().parents[1] / "stack-rules.json"


@dataclass
class ForkRecord:
    name: str
    fork: str
    parent: str
    fork_branch: str
    parent_branch: str
    fork_sha: str | None
    parent_sha: str | None
    merge_base: str | None
    status: str
    ahead_by: int | None
    behind_by: int | None
    parent_stars: int | None
    parent_archived: bool | None
    parent_pushed_at: str | None
    fork_pushed_at: str | None
    license: str
    latest_release: str | None
    disk_usage_kb: int | None
    description: str
    layer: str
    action: str
    arena_fit: str
    replacement: str | None
    fast_forward_allowed: bool = True
    notes: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class SyncDecision:
    eligible: bool
    reason: str


def gh_runner(args: list[str], timeout: int = 45) -> tuple[int, str, str]:
    proc = subprocess.run(["gh", *args], text=True, capture_output=True, timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


def load_rules(path: Path | None = None) -> dict[str, dict[str, Any]]:
    p = path or DEFAULT_RULES
    if not p.exists():
        return {}
    raw = json.loads(p.read_text(encoding="utf-8"))
    return raw.get("rules", raw)


_NO_AUTO_FF = frozenset({"pin-release", "consolidate", "reference-only", "replace-mirror", "repair-patch"})


def fast_forward_allowed(rule: dict[str, Any]) -> bool:
    """Pre-release-pin, reference, consolidation, mirror & repair repos never auto-FF by default."""
    if "allow_fast_forward" in rule:
        return bool(rule["allow_fast_forward"])
    return rule.get("action", "keep-synced") not in _NO_AUTO_FF


def decide_sync(record: ForkRecord) -> SyncDecision:
    if record.errors:
        return SyncDecision(False, f"metadata/compare error: {'; '.join(record.errors)}")
    if record.status == "diverged" or (record.ahead_by or 0) > 0:
        return SyncDecision(False, f"has {record.ahead_by} local commit(s) or diverged history — merge/PR manually")
    if record.action == "replace-mirror":
        return SyncDecision(False, f"stale mirror — track {record.replacement} instead of blind fast-forward")
    if record.status == "identical" or record.behind_by == 0:
        return SyncDecision(False, "already in sync with upstream default branch")
    if not record.fast_forward_allowed:
        return SyncDecision(
            False,
            f"curated policy {record.action!r} excludes automatic fast-forward (set allow_fast_forward=true to override)",
        )
    if record.status == "behind" and record.ahead_by == 0 and (record.behind_by or 0) > 0:
        return SyncDecision(True, f"clean fast-forward {record.fork_branch}: +{record.behind_by} upstream commits, 0 local")
    return SyncDecision(False, f"compare status {record.status!r} is not a verified clean fast-forward")


def classify_action(rule: dict[str, Any], status: str, ahead_by: int | None, behind_by: int | None, has_error: bool) -> str:
    curated = rule.get("action", "keep-synced")
    if has_error:
        return "manual-review"
    if curated in _NO_AUTO_FF:
        return curated
    if status == "diverged" or (ahead_by or 0) > 0:
        return "preserve-local-changes"
    if status == "behind" and ahead_by == 0 and (behind_by or 0) > 0:
        return "fast-forward"
    return "in-sync"


def _looks_prerelease_branch(branch: str, latest_release: str | None) -> bool:
    m = re.match(r"^(?:release|rel)/v?(\d+\.\d+\.\d+)$", branch)
    if not m:
        return False
    if not latest_release:
        return True
    rel = latest_release.lstrip("vV")
    return m.group(1) != rel


def _get_json(runner: Runner, args: list[str]) -> tuple[Any | None, str | None]:
    rc, out, err = runner(args)
    if rc != 0:
        return None, (err.strip() or out.strip() or f"gh {' '.join(args)} exited {rc}")
    try:
        return json.loads(out), None
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON from gh {' '.join(args)}: {exc}"


def audit_one(
    fork_info: dict[str, Any],
    rules: dict[str, dict[str, Any]],
    runner: Runner,
    fetch_release: bool = True,
) -> ForkRecord:
    name = fork_info["name"]
    fork = fork_info["nameWithOwner"]
    owner = fork.split("/", 1)[0]
    parent_info = fork_info.get("parent") or {}
    parent = f"{parent_info.get('owner', {}).get('login', '?')}/{parent_info.get('name', '?')}"
    fbranch = (fork_info.get("defaultBranchRef") or {}).get("name") or "main"
    rule = rules.get(name, {})
    notes: list[str] = []
    errors: list[str] = []
    if rule.get("note"):
        notes.append(rule["note"])

    pmeta, perr = _get_json(runner, ["api", f"repos/{parent}"])
    if perr or not isinstance(pmeta, dict):
        errors.append(f"parent lookup failed: {perr}")
        pmeta = {}
    pbranch = pmeta.get("default_branch") or fbranch
    fork_sha = None
    parent_sha = None

    cmp: dict[str, Any] = {}
    if not errors:
        cmp_raw, cerr = _get_json(runner, ["api", f"repos/{parent}/compare/{pbranch}...{owner}:{fbranch}"])
        if cerr or not isinstance(cmp_raw, dict):
            errors.append(f"compare {pbranch}...{owner}:{fbranch} failed: {cerr}")
        else:
            cmp = cmp_raw

    if cmp:
        base = cmp.get("base_commit") or {}
        merge = cmp.get("merge_base_commit") or {}
        parent_sha = base.get("sha")
        merge_sha = merge.get("sha")
        ahead = cmp.get("ahead_by")
        behind = cmp.get("behind_by")
        status = cmp.get("status") or "unknown"
        if status == "identical" and ahead == 0 and behind == 0:
            fork_sha = merge_sha or parent_sha
        elif status == "behind" and ahead == 0:
            fork_sha = merge_sha
        else:
            fork_sha = None
    else:
        status = "unknown"
        ahead = None
        behind = None
        merge_sha = None

    latest_release = None
    if fetch_release and not errors:
        rel, _ = _get_json(runner, ["api", f"repos/{parent}/releases/latest"])
        if isinstance(rel, dict) and rel.get("tag_name"):
            latest_release = rel["tag_name"]

    if pmeta.get("archived"):
        notes.insert(0, "Upstream repository is ARCHIVED — plan migration or pin before relying on it.")
    if fbranch not in {"main", "master"}:
        notes.append(f"Non-standard default branch `{fbranch}` (upstream default: `{pbranch}`).")
    if _looks_prerelease_branch(fbranch, latest_release):
        notes.append(f"Default branch `{fbranch}` differs from latest published release `{latest_release}`; pin production deploys to `{latest_release}` unless testing pre-release.")
    if (fork_info.get("diskUsage") or 0) > 500_000:
        notes.append(f"Large checkout (~{(fork_info.get('diskUsage') or 0) / 1_048_576:.2f} GB on GitHub): clone with --depth 1 / --filter=blob:none or sparse-checkout; check LFS/artifacts before mirroring to CI.")
    if pbranch != fbranch and not errors:
        notes.append(f"Compare covers upstream `{pbranch}` → fork `{fbranch}` only; other upstream branches/tags are not compared.")

    lic = ((pmeta.get("license") or {}).get("spdx_id")) or "-"
    if lic == "NOASSERTION":
        lic = "Mixed (see repo LICENSE)"
    if lic == "-":
        notes.append("No SPDX license detected on upstream: all-rights-reserved by default — do not copy/redistribute code or text without permission.")

    action = classify_action(rule, status, ahead, behind, bool(errors))
    return ForkRecord(
        name=name,
        fork=fork,
        parent=parent,
        fork_branch=fbranch,
        parent_branch=pbranch,
        fork_sha=fork_sha,
        parent_sha=parent_sha,
        merge_base=merge_sha,
        status=status,
        ahead_by=ahead,
        behind_by=behind,
        parent_stars=pmeta.get("stargazers_count"),
        parent_archived=pmeta.get("archived"),
        parent_pushed_at=pmeta.get("pushed_at"),
        fork_pushed_at=fork_info.get("pushedAt"),
        license=lic,
        latest_release=latest_release,
        disk_usage_kb=fork_info.get("diskUsage"),
        description=(fork_info.get("description") or "").replace("\n", " ").strip(),
        layer=rule.get("layer", "uncategorized"),
        action=action,
        arena_fit=rule.get("arena_fit", "inspect-on-demand"),
        replacement=rule.get("replacement"),
        fast_forward_allowed=fast_forward_allowed(rule),
        notes=notes,
        errors=errors,
    )


def audit_account(
    owner: str,
    limit: int = 500,
    rules: dict[str, dict[str, Any]] | None = None,
    runner: Runner = gh_runner,
    workers: int = 6,
    fetch_release: bool = True,
) -> list[ForkRecord]:
    forks_raw, err = _get_json(
        runner,
        [
            "repo", "list", owner, "--fork", "--limit", str(limit),
            "--json", "name,nameWithOwner,parent,defaultBranchRef,description,pushedAt,isArchived,isPrivate,diskUsage",
        ],
    )
    if err or not isinstance(forks_raw, list):
        raise RuntimeError(f"failed to list forks for {owner}: {err}")
    rule_map = rules if rules is not None else load_rules()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        records = list(pool.map(lambda fi: audit_one(fi, rule_map, runner, fetch_release), forks_raw))
    return sorted(records, key=lambda r: r.name.lower())


def render_markdown(owner: str, generated_at: str, records: list[ForkRecord]) -> str:
    counts: dict[str, int] = {}
    for r in records:
        counts[r.action] = counts.get(r.action, 0) + 1
    candidates = [r for r in records if decide_sync(r).eligible]
    ahead = [r for r in records if (r.ahead_by or 0) > 0]

    lines = [
        f"# Fork sync & health report — `{owner}`",
        "",
        f"Generated (UTC): `{generated_at}` · Forks audited: **{len(records)}** · "
        f"Clean fast-forward candidates: **{len(candidates)}** · Forks with local commits: **{len(ahead)}**",
        "",
        "## Action counts",
        "",
        "| Action | Count | Meaning |",
        "|---|---:|---|",
    ]
    meanings = {
        "in-sync": "Matches upstream default branch; no sync needed",
        "fast-forward": "0 commits ahead, behind upstream; eligible for backup + non-force fast-forward",
        "pin-release": "In sync with default branch, but deploys should pin a published release tag",
        "consolidate": "Code/SDK moved into another tracked repo; keep for templates/examples only",
        "reference-only": "Educational code, unlicensed text, or discovery catalog — do not treat as production dependency",
        "replace-mirror": "Stale/unpacked mirror; switch to canonical upstream",
        "repair-patch": "Upstream/fork does not run as shipped; tested repair patch provided",
        "preserve-local-changes": "Has local commits or diverged history — never auto-fast-forward",
        "manual-review": "API/compare incomplete; inspect manually",
    }
    for action in sorted(counts):
        lines.append(f"| `{action}` | {counts[action]} | {meanings.get(action, '')} |")

    lines.extend([
        "",
        "## All forks",
        "",
        "| Fork | Upstream (stars) | Branch | License | Compare | Ahead / Behind | Latest release | Action |",
        "|---|---|---|---|---|---:|---|---|",
    ])
    for r in records:
        stars = f"{r.parent_stars:,}" if r.parent_stars is not None else "?"
        rel = r.latest_release or "—"
        cmp = "archived" if r.parent_archived else r.status
        ab = f"{r.ahead_by if r.ahead_by is not None else '?'} / {r.behind_by if r.behind_by is not None else '?'}"
        lines.append(
            f"| [{r.name}](https://github.com/{r.fork}) | [{r.parent}](https://github.com/{r.parent}) ({stars})"
            f"{' 🔒' if r.parent_archived else ''} | `{r.fork_branch}` | {r.license} | {cmp} | {ab} | `{rel}` | `{r.action}` |"
        )

    lines.extend(["", "## Safe fast-forward plan (dry-run unless explicitly applied)", ""])
    if not candidates:
        lines.append("_No untouched behind forks detected._")
    else:
        for r in candidates:
            d = decide_sync(r)
            backup = backup_ref_name(r, generated_at[:10].replace("-", ""))
            lines.extend([
                f"### `{r.fork}`",
                "",
                f"- {d.reason}",
                f"- Current fork SHA (merge base): `{r.fork_sha or 're-check live'}` → upstream `{r.parent}` `{r.parent_branch}` SHA: `{r.parent_sha or 're-check live'}`",
                f"- Planned backup ref on fork: `{backup}`",
                f"- Update: `PATCH /repos/{r.fork}/git/refs/heads/{r.fork_branch}` with `force=false`",
                f"- Apply command: `python3 agent-stack/scripts/fork_audit.py {owner} --apply --yes --repo {r.fork}`",
                "",
            ])

    lines.extend(["## Per-repo notes", ""])
    for r in records:
        lines.append(f"### `{r.name}` — `{r.layer}` · `{r.action}`")
        lines.append("")
        for err in r.errors:
            lines.append(f"- **ERROR:** {err}")
        for n in r.notes:
            lines.append(f"- {n}")
        if r.replacement:
            lines.append(f"- Canonical target: `{r.replacement}`")
        lines.append("")
    return "\n".join(lines)


def backup_ref_name(record: ForkRecord, datestamp: str, sha: str | None = None) -> str:
    short = (sha or record.fork_sha or "unknown")[:8]
    safe_branch = re.sub(r"[^A-Za-z0-9_.-]+", "-", record.fork_branch)
    return f"backup/pre-sync-{datestamp}-{safe_branch}-{short}"


def apply_fast_forward(
    record: ForkRecord,
    runner: Runner = gh_runner,
    datestamp: str | None = None,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Re-verify live state, create backup ref, and non-force fast-forward one fork."""
    decision = decide_sync(record)
    if not decision.eligible:
        return {"fork": record.fork, "ok": False, "changed": False, "reason": decision.reason}

    today = datestamp or dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d")
    owner = record.fork.split("/", 1)[0]
    fref_raw, ferr = _get_json(runner, ["api", f"repos/{record.fork}/git/ref/heads/{record.fork_branch}"])
    pref_raw, perr = _get_json(runner, ["api", f"repos/{record.parent}/git/ref/heads/{record.parent_branch}"])
    cmp_raw, cerr = _get_json(runner, ["api", f"repos/{record.parent}/compare/{record.parent_branch}...{owner}:{record.fork_branch}"])
    if ferr or perr or cerr or not all(isinstance(x, dict) for x in (fref_raw, pref_raw, cmp_raw)):
        return {"fork": record.fork, "ok": False, "changed": False, "reason": f"live re-check failed: {ferr or perr or cerr}"}

    live_fork_sha = (fref_raw.get("object") or {}).get("sha")
    live_parent_sha = (pref_raw.get("object") or {}).get("sha")
    merge_base = (cmp_raw.get("merge_base_commit") or {}).get("sha")
    if not live_fork_sha or not live_parent_sha:
        return {"fork": record.fork, "ok": False, "changed": False, "reason": "missing live branch SHA"}
    if live_fork_sha == live_parent_sha:
        return {"fork": record.fork, "ok": True, "changed": False, "reason": "already at upstream head"}
    if cmp_raw.get("status") != "behind" or cmp_raw.get("ahead_by") != 0 or merge_base != live_fork_sha:
        return {
            "fork": record.fork, "ok": False, "changed": False,
            "reason": f"live state is not a pure fast-forward (status={cmp_raw.get('status')}, ahead={cmp_raw.get('ahead_by')}, merge_base={merge_base}, fork={live_fork_sha})",
        }

    backup = backup_ref_name(record, today, live_fork_sha)
    if dry_run:
        return {
            "fork": record.fork, "ok": True, "changed": False, "dry_run": True,
            "from": live_fork_sha, "to": live_parent_sha, "backup_ref": f"refs/heads/{backup}",
            "reason": f"would create {backup} then fast-forward {record.fork_branch} (force=false)",
        }

    rc, out, err = runner([
        "api", "-X", "POST", f"repos/{record.fork}/git/refs",
        "-f", f"ref=refs/heads/{backup}", "-f", f"sha={live_fork_sha}",
    ])
    if rc != 0 and "Reference already exists" not in (err + out):
        return {"fork": record.fork, "ok": False, "changed": False, "reason": f"backup ref creation failed: {err.strip() or out.strip()}"}

    rc, out, err = runner([
        "api", "-X", "PATCH", f"repos/{record.fork}/git/refs/heads/{record.fork_branch}",
        "-f", f"sha={live_parent_sha}", "-F", "force=false",
    ])
    if rc != 0:
        return {"fork": record.fork, "ok": False, "changed": False, "backup_ref": f"refs/heads/{backup}", "reason": f"fast-forward rejected (nothing force-pushed): {err.strip() or out.strip()}"}

    verify_raw, verr = _get_json(runner, ["api", f"repos/{record.fork}/git/ref/heads/{record.fork_branch}"])
    new_sha = ((verify_raw or {}).get("object") or {}).get("sha") if isinstance(verify_raw, dict) else None
    if verr or new_sha != live_parent_sha:
        return {"fork": record.fork, "ok": False, "changed": True, "backup_ref": f"refs/heads/{backup}", "reason": f"post-update verify mismatch ({new_sha} vs {live_parent_sha}); backup at {backup}"}
    return {
        "fork": record.fork, "ok": True, "changed": True,
        "from": live_fork_sha, "to": new_sha, "backup_ref": f"refs/heads/{backup}",
        "reason": f"fast-forwarded {record.fork_branch}; prior head saved at {backup}",
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Audit GitHub forks against upstream; optionally apply verified non-force fast-forwards.")
    p.add_argument("owner", nargs="?", default="khumop333-ops", help="GitHub user or org login")
    p.add_argument("--limit", type=int, default=500)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--rules", type=Path, default=DEFAULT_RULES)
    p.add_argument("--no-release-lookup", action="store_true", help="skip latest-release API calls (saves 1 call/repo)")
    p.add_argument("--json-out", type=Path, help="write full audit JSON")
    p.add_argument("--md-out", type=Path, help="write Markdown report")
    p.add_argument("--apply", action="store_true", help="apply fast-forwards for explicit --repo targets (still dry-run without --yes)")
    p.add_argument("--yes", action="store_true", help="confirm live mutation when used with --apply and --repo")
    p.add_argument("--repo", action="append", default=[], metavar="OWNER/NAME", help="explicit fork allowed for --apply (repeatable)")
    args = p.parse_args(argv)

    if args.yes and not args.apply:
        p.error("--yes requires --apply")
    if args.apply and not args.repo:
        p.error("--apply requires at least one explicit --repo OWNER/NAME (no bulk unattended sync)")

    generated_at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    try:
        records = audit_account(
            owner=args.owner,
            limit=args.limit,
            rules=load_rules(args.rules),
            workers=args.workers,
            fetch_release=not args.no_release_lookup,
        )
    except (RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"fork_audit: {exc}", file=sys.stderr)
        return 2

    datestamp = generated_at[:10].replace("-", "")
    report = {
        "schema_version": "1.0",
        "owner": args.owner,
        "generated_at": generated_at,
        "mode": "apply" if (args.apply and args.yes) else "read-only",
        "forks": [asdict(r) for r in records],
    }
    md = render_markdown(args.owner, generated_at, records)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.md_out:
        args.md_out.parent.mkdir(parents=True, exist_ok=True)
        args.md_out.write_text(md + ("\n" if not md.endswith("\n") else ""), encoding="utf-8")

    candidates = [r for r in records if decide_sync(r).eligible]
    print(f"Audited {len(records)} forks for {args.owner}; {len(candidates)} clean fast-forward candidate(s).")
    for r in records:
        ab = f"+{r.ahead_by}/-{r.behind_by}" if r.ahead_by is not None and r.behind_by is not None else r.status
        print(f"  {r.action:22} {r.name:42} {r.fork_branch:22} {ab:>12}  lic={r.license}")

    if args.apply:
        allowed = set(args.repo)
        known = {r.fork for r in records}
        unknown = allowed - known
        if unknown:
            print(f"fork_audit: not forks of {args.owner}: {sorted(unknown)}", file=sys.stderr)
            return 2
        results = []
        for r in records:
            if r.fork in allowed:
                res = apply_fast_forward(r, datestamp=datestamp, dry_run=not args.yes)
                results.append(res)
                print(f"[{'OK' if res['ok'] else 'SKIP/FAIL'}] {r.fork}: {res['reason']}")
        if args.json_out:
            report["apply_results"] = results
            args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        if any(not x["ok"] for x in results):
            return 1
    elif candidates:
        print("\nDry-run plan (no refs changed):")
        for r in candidates:
            res = apply_fast_forward(r, datestamp=datestamp, dry_run=True)
            print(f"  {r.fork}: {res['reason']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
