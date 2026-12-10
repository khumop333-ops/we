#!/usr/bin/env python3
"""Commit-bound PR verification receipt + diff hygiene scanner.

Runs declared verification commands (each screened by cmd_guard first), inspects
added diff lines for secrets / conflict markers / unexpanded placeholders, and
writes Markdown + JSON evidence that can be pasted into a PR body.

Exit codes:
  0 PASS (or INCOMPLETE unless --strict)
  1 FAIL (a check failed/was blocked, or a blocking hygiene finding was raised)
  2 INCOMPLETE when --strict is set and required evidence is missing
  3 git/usage error
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Sequence


def _load_guard() -> object:
    spec = importlib.util.spec_from_file_location("agent_stack_cmd_guard", Path(__file__).with_name("cmd_guard.py"))
    if spec is None or spec.loader is None:
        raise RuntimeError("cmd_guard.py not found next to pr_receipt.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


_GUARD = _load_guard()


@dataclass(frozen=True)
class HygieneFinding:
    rule_id: str
    severity: str  # "fail" | "warn" | "info"
    path: str
    line: int | None
    detail: str


@dataclass
class CheckResult:
    name: str
    command: str
    status: str  # "pass" | "fail" | "blocked" | "needs-approval"
    exit_code: int | None
    duration_ms: int
    guard_verdict: str
    output_tail: str


@dataclass
class Receipt:
    schema_version: str
    generated_at: str
    repo: str
    branch: str
    head_sha: str
    base_ref: str | None
    merge_base: str | None
    worktree_clean: bool
    diff_mode: str
    verdict: str
    receipt_sha256: str
    files_changed: int
    insertions: int | None
    deletions: int | None
    name_status: list[dict[str, str]]
    checks: list[CheckResult]
    hygiene: list[HygieneFinding]
    boundaries: list[str] = field(default_factory=list)


_SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("github-token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("openai-or-anthropic-key", re.compile(r"\bsk-(?:ant-|proj-|svcacct-)?[A-Za-z0-9_-]{20,}\b")),
    ("aws-access-key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("gcp-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{12,}\b")),
    ("supabase-service-token", re.compile(r"\bsbp_[a-f0-9]{30,}\b|SERVICE_ROLE_KEY\s*=\s*['\"]?eyJ[A-Za-z0-9_-]+\.")),
    ("private-key-block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY(?: BLOCK)?-----")),
    ("firecrawl-key", re.compile(r"\bfc-[A-Za-z0-9]{24,}\b")),
]
_PLACEHOLDER = re.compile(r"\[[A-Z][A-Z0-9_]*(?:[ ,/][A-Z0-9_]+)*\]")
_PLACEHOLDER_OK_VALUES = re.compile(r"^(\s*|#.*|.*(<.*>|\[.*\]|your[_-]|changeme|change[_-]me|example|placeholder|xxx|\$\{).*)$", re.I)
_CONFLICT = re.compile(r"^(<{7}(?:\s|$)|>{7}(?:\s|$)|={7}$)")
_DEBUGGER = re.compile(r"\b(debugger\s*;|binding\.pry|byebug\b|breakpoint\(\)|pdb\.set_trace\(\)|console\.log\()")
_TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec|specs|e2e|fixtures|examples?|docs?)(/|\.)|\.(test|spec)\.|\.md$", re.I)
_CODE_PATH = re.compile(r"\.(html?|css|jsx?|tsx?|vue|svelte|astro|py|rb)$", re.I)

_REDACTIONS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{12,}\b"), r"\1_***REDACTED***"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{12,}\b"), "github_pat_***REDACTED***"),
    (re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{12,}\b"), "sk-***REDACTED***"),
    (re.compile(r"(Authorization:\s*Bearer\s+)[^\s\"']+", re.I), r"\1***REDACTED***"),
    (re.compile(r"\b(sbp_|fc-)[A-Za-z0-9]{12,}\b"), r"\1***REDACTED***"),
]


def redact(text: str) -> str:
    out = text
    for pat, repl in _REDACTIONS:
        out = pat.sub(repl, out)
    return out


def _looks_like_dummy_secret(line: str) -> bool:
    low = line.lower()
    markers = ("your_", "your-", "<", "placeholder", "example", "dummy", "redacted", "***", "xxxx", "0000", "${", "process.env", "os.environ")
    return any(m in low for m in markers)


def parse_added_lines(diff_text: str) -> list[tuple[str, int | None, str]]:
    """Yield (path, new_line_number, added_content) from unified diff text."""
    current = "/dev/null"
    new_line: int | None = None
    in_hunk = False
    out: list[tuple[str, int | None, str]] = []
    for raw in diff_text.splitlines():
        if raw.startswith("+++ "):
            target = raw[4:].strip()
            if target.startswith('"') and target.endswith('"'):
                target = target[1:-1]
            current = target[2:] if target.startswith("b/") else target
            in_hunk = False
            continue
        if raw.startswith("@@"):
            m = re.search(r"\+(\d+)(?:,(\d+))?", raw)
            new_line = int(m.group(1)) if m else None
            in_hunk = True
            continue
        if not in_hunk:
            continue
        if raw.startswith("+") and not raw.startswith("+++"):
            out.append((current, new_line, raw[1:]))
            if new_line is not None:
                new_line += 1
        elif raw.startswith(" ") or raw.startswith("\\"):
            if raw.startswith(" ") and new_line is not None:
                new_line += 1
    return out


def scan_diff(diff_text: str) -> list[HygieneFinding]:
    findings: list[HygieneFinding] = []
    for path, lineno, content in parse_added_lines(diff_text):
        if path == "/dev/null":
            continue
        is_doc_or_test = bool(_TEST_PATH.search(path))
        if _CONFLICT.match(content) and not (content.startswith("=======") and path.endswith(".md")):
            findings.append(HygieneFinding("conflict-marker", "fail", path, lineno, "merge conflict marker added"))
        if not is_doc_or_test:
            for rule_id, pat in _SECRET_PATTERNS:
                if pat.search(content) and not _looks_like_dummy_secret(content):
                    findings.append(HygieneFinding(f"secret:{rule_id}", "fail", path, lineno, "possible hard-coded credential in added line"))
        if re.search(r"(^|/)\.env(\.(local|production|development))?$", path) and "=" in content and not content.lstrip().startswith("#"):
            key, _, val = content.partition("=")
            if key.strip() and not _PLACEHOLDER_OK_VALUES.match(val):
                findings.append(HygieneFinding("env-value-committed", "fail", path, lineno, f"non-placeholder value assigned to {key.strip()} in {path}"))
        if _CODE_PATH.search(path) and not is_doc_or_test:
            for ph in _PLACEHOLDER.findall(content):
                # Ignore common array/type/index syntax like [0], [A-Z] by requiring >=2 chars inside.
                if len(ph) >= 4:
                    findings.append(HygieneFinding("unexpanded-placeholder", "warn", path, lineno, f"template placeholder {ph} ships in page/code"))
        if not is_doc_or_test and _DEBUGGER.search(content):
            findings.append(HygieneFinding("debug-leftover", "info", path, lineno, "debug statement in non-test code"))
    return findings


def _run_git(repo: Path, args: Sequence[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        timeout=60,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed ({proc.returncode}): {proc.stderr.strip()}")
    return proc


def detect_base(repo: Path, requested: str | None) -> str | None:
    if requested:
        return requested
    for cand in ("origin/main", "origin/master", "upstream/main", "upstream/master", "main", "master"):
        if _run_git(repo, ["rev-parse", "--verify", "--quiet", f"{cand}^{{commit}}"], check=False).returncode == 0:
            head = _run_git(repo, ["rev-parse", "HEAD"]).stdout.strip()
            base_sha = _run_git(repo, ["rev-parse", f"{cand}^{{commit}}"]).stdout.strip()
            merge_base = _run_git(repo, ["merge-base", cand, "HEAD"], check=False)
            if base_sha != head and merge_base.returncode == 0:
                return cand
    return None


_UNTRACKED_FILE_CAP = 1 * 1024 * 1024
_UNTRACKED_TOTAL_CAP = 8 * 1024 * 1024


def _untracked_worktree_entries(repo: Path) -> tuple[str, list[dict[str, str]], int, list[HygieneFinding]]:
    """Synthesize an added-line diff for untracked (non-ignored) files in --worktree mode.

    `git diff <base>` misses files that have never been staged; silently ignoring them would
    both undercount files_changed and skip secret/marker scans on brand-new files.
    """
    proc = _run_git(repo, ["ls-files", "--others", "--exclude-standard", "-z"])
    rels = sorted(p for p in proc.stdout.split("\x00") if p)
    chunks: list[str] = []
    name_status: list[dict[str, str]] = []
    findings: list[HygieneFinding] = []
    added_lines = 0
    scanned_bytes = 0
    for rel in rels:
        target = (repo / rel).resolve()
        if repo.resolve() not in target.parents:
            findings.append(HygieneFinding("untracked-outside-repo", "warn", rel, None, "untracked path resolves outside repo; not scanned"))
            continue
        if not target.is_file():
            continue
        name_status.append({"status": "A (untracked)", "path": rel})
        try:
            size = target.stat().st_size
            if size > _UNTRACKED_FILE_CAP or scanned_bytes + size > _UNTRACKED_TOTAL_CAP:
                findings.append(
                    HygieneFinding(
                        "untracked-file-not-scanned",
                        "info",
                        rel,
                        None,
                        f"{size}B exceeds text scan cap; counted in file list, scan staged/committed diff instead",
                    )
                )
                continue
            raw = target.read_bytes()
        except OSError as exc:
            findings.append(HygieneFinding("untracked-read-error", "warn", rel, None, f"could not read untracked file: {exc}"))
            continue
        if b"\x00" in raw[:8192]:
            continue  # binary asset: counted above, no text-line rules apply
        scanned_bytes += len(raw)
        text = raw.decode("utf-8", errors="replace")
        lines = text.splitlines()
        added_lines += len(lines)
        header = f"diff --git a/{rel} b/{rel}\n--- /dev/null\n+++ b/{rel}\n"
        if lines:
            header += f"@@ -0,0 +1,{len(lines)} @@\n" + "".join(f"+{ln}\n" for ln in lines)
        chunks.append(header)
    return "".join(chunks), name_status, added_lines, findings


def run_check(name: str, command: str, repo: Path, allow_ask: bool, timeout_s: int, tail_chars: int) -> CheckResult:
    assessment = _GUARD.evaluate(command)
    if assessment.verdict == "BLOCK":
        reasons = "; ".join(f"{f.rule_id}: {f.reason}" for f in assessment.findings if f.verdict == "BLOCK")
        return CheckResult(name, command, "blocked", None, 0, "BLOCK", reasons)
    if assessment.verdict == "ASK" and not allow_ask:
        reasons = "; ".join(f"{f.rule_id}: {f.reason}" for f in assessment.findings if f.verdict == "ASK")
        return CheckResult(name, command, "needs-approval", None, 0, "ASK", f"Skipped (pass --allow-ask after human approval): {reasons}")

    start = time.monotonic()
    try:
        proc = subprocess.run(
            ["bash", "-o", "pipefail", "-c", command],
            cwd=str(repo),
            text=True,
            capture_output=True,
            timeout=timeout_s,
        )
        elapsed = int((time.monotonic() - start) * 1000)
        combined = (proc.stdout or "") + (("\n[stderr]\n" + proc.stderr) if proc.stderr else "")
        tail = redact(combined.strip())[-tail_chars:]
        return CheckResult(
            name=name,
            command=command,
            status="pass" if proc.returncode == 0 else "fail",
            exit_code=proc.returncode,
            duration_ms=elapsed,
            guard_verdict=assessment.verdict,
            output_tail=tail,
        )
    except subprocess.TimeoutExpired as exc:
        elapsed = int((time.monotonic() - start) * 1000)
        partial = ""
        if exc.stdout:
            partial += exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else exc.stdout
        if exc.stderr:
            partial += exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else exc.stderr
        return CheckResult(name, command, "fail", 124, elapsed, assessment.verdict, redact(f"TIMEOUT after {timeout_s}s\n{partial}")[-tail_chars:])


def build_receipt(
    repo: Path,
    base: str | None = None,
    worktree: bool = False,
    checks: Sequence[tuple[str, str]] = (),
    allow_ask: bool = False,
    require_clean: bool = False,
    timeout_s: int = 300,
    tail_chars: int = 1600,
    notes: Sequence[str] = (),
) -> Receipt:
    repo = repo.resolve()
    head = _run_git(repo, ["rev-parse", "HEAD"]).stdout.strip()
    branch = _run_git(repo, ["branch", "--show-current"]).stdout.strip() or "(detached HEAD)"
    dirty = bool(_run_git(repo, ["status", "--porcelain"]).stdout.strip())
    base_ref = detect_base(repo, base)

    if worktree or base_ref is None:
        diff_args = ["HEAD"] if _run_git(repo, ["rev-parse", "--verify", "--quiet", "HEAD"], check=False).returncode == 0 else []
        diff_mode = f"working-tree vs {diff_args[0] if diff_args else 'empty tree'}"
        merge_base = head if diff_args else None
        effective_base = base_ref
        if base_ref is not None:
            diff_args = [base_ref]
            diff_mode = f"working-tree vs {base_ref}"
            merge_base = _run_git(repo, ["merge-base", base_ref, "HEAD"], check=False).stdout.strip() or None
    else:
        diff_args = [f"{base_ref}...HEAD"]
        diff_mode = f"{base_ref}...HEAD"
        merge_base = _run_git(repo, ["merge-base", base_ref, "HEAD"]).stdout.strip()
        effective_base = base_ref

    diff_text = _run_git(repo, ["diff", "--no-color", "--unified=0", *diff_args]).stdout
    shortstat = _run_git(repo, ["diff", "--shortstat", *diff_args]).stdout.strip()
    ins_m = re.search(r"(\d+) insertion", shortstat)
    del_m = re.search(r"(\d+) deletion", shortstat)
    ns_lines = _run_git(repo, ["diff", "--name-status", *diff_args]).stdout.splitlines()
    name_status: list[dict[str, str]] = []
    for line in ns_lines:
        parts = line.split("\t")
        if len(parts) >= 2:
            name_status.append({"status": parts[0], "path": parts[-1]})

    tracked_ins = int(ins_m.group(1)) if ins_m else (0 if shortstat or not name_status else None)
    untracked_findings: list[HygieneFinding] = []
    if worktree or base_ref is None:
        unt_diff, unt_ns, unt_ins, untracked_findings = _untracked_worktree_entries(repo)
        if unt_ns:
            diff_text += unt_diff
            known = {item["path"] for item in name_status}
            name_status.extend(item for item in unt_ns if item["path"] not in known)
            if tracked_ins is not None:
                tracked_ins += unt_ins
            diff_mode += " + untracked"

    hygiene = [*scan_diff(diff_text), *untracked_findings]
    check_results = [
        run_check(name, cmd, repo, allow_ask=allow_ask, timeout_s=timeout_s, tail_chars=tail_chars)
        for name, cmd in checks
    ]

    boundaries = list(notes)
    names = " ".join(n.lower() for n, _ in checks)
    if not any(k in names for k in ("browser", "qa", "playwright", "visual", "e2e")):
        boundaries.append("No real-browser / multi-viewport UI check was declared in this run.")
    boundaries.append("Single-agent evidence run: no independent second-model review was executed unless listed above.")
    if not any(k in names for k in ("rls", "security", "authz")):
        boundaries.append("No database RLS / authorization probe was declared.")
    if any(h.rule_id == "unexpanded-placeholder" for h in hygiene):
        boundaries.append("Template placeholders remain by design or pending buyer/client facts; confirm before production use.")
    if effective_base is None:
        boundaries.append("No diverged base ref detected; diff covers working tree against HEAD (commit/stage changes for a commit-only diff).")
    if dirty and not worktree:
        boundaries.append("Working tree has uncommitted changes NOT covered by a committed base...HEAD diff; rerun with --worktree or commit first.")

    failed_checks = [c for c in check_results if c.status in {"fail", "blocked"}]
    pending_checks = [c for c in check_results if c.status == "needs-approval"]
    blocking_hygiene = [h for h in hygiene if h.severity == "fail"]
    clean_violation = require_clean and dirty

    if failed_checks or blocking_hygiene or clean_violation:
        verdict = "FAIL"
    elif not check_results or pending_checks or len(name_status) == 0:
        verdict = "INCOMPLETE"
    else:
        verdict = "PASS"
    if len(name_status) == 0:
        boundaries.append("No changed files detected in the selected diff scope; receipt is INCOMPLETE.")
    if any(item["status"].startswith("A (untracked)") for item in name_status):
        boundaries.append(
            "Includes untracked (never-staged) files in worktree scope: stage/commit before merge so the PR diff matches."
        )
    if any(h.rule_id in {"untracked-file-not-scanned", "untracked-read-error", "untracked-outside-repo"} for h in untracked_findings):
        boundaries.append("One or more untracked files were counted but not line-scanned (size cap or read/path issue); inspect before staging.")

    if clean_violation:
        hygiene.append(HygieneFinding("dirty-worktree", "fail", "(worktree)", None, "--require-clean set but working tree has uncommitted changes"))

    generated_at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    digest_payload = json.dumps(
        {
            "head": head,
            "base": effective_base,
            "merge_base": merge_base,
            "verdict": verdict,
            "checks": [(c.name, c.command, c.status, c.exit_code) for c in check_results],
            "hygiene": [asdict(h) for h in hygiene],
        },
        sort_keys=True,
    ).encode("utf-8")

    return Receipt(
        schema_version="1.0",
        generated_at=generated_at,
        repo=str(repo),
        branch=branch,
        head_sha=head,
        base_ref=effective_base,
        merge_base=merge_base,
        worktree_clean=not dirty,
        diff_mode=diff_mode,
        verdict=verdict,
        receipt_sha256=hashlib.sha256(digest_payload).hexdigest(),
        files_changed=len(name_status),
        insertions=tracked_ins if tracked_ins is not None else (0 if name_status else None),
        deletions=int(del_m.group(1)) if del_m else (0 if not shortstat or not name_status else 0),
        name_status=name_status,
        checks=check_results,
        hygiene=hygiene,
        boundaries=boundaries,
    )


def render_markdown(r: Receipt) -> str:
    badge = {"PASS": "PASS", "FAIL": "FAIL", "INCOMPLETE": "INCOMPLETE"}[r.verdict]
    lines = [
        "## PR verification receipt",
        "",
        f"**Verdict:** `{badge}` · **Commit:** `{r.head_sha[:12]}` · **Branch:** `{r.branch}`",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Generated (UTC) | `{r.generated_at}` |",
        f"| Diff scope | `{r.diff_mode}` |",
        f"| Merge base | `{r.merge_base[:12] if r.merge_base else 'n/a'}` |",
        f"| Worktree clean | `{'yes' if r.worktree_clean else 'no'}` |",
        f"| Files changed | `{r.files_changed}` (+{r.insertions if r.insertions is not None else '?'} / -{r.deletions if r.deletions is not None else '?'}) |",
        f"| Receipt SHA-256 | `{r.receipt_sha256}` |",
        "",
        "### Checks run",
        "",
    ]
    if not r.checks:
        lines.append("_No verification commands were declared — receipt is INCOMPLETE._")
    else:
        lines.extend(["| Check | Guard | Result | Exit | Time |", "|---|---|---|---:|---:|"])
        for c in r.checks:
            lines.append(
                f"| `{_md(c.name)}` | {c.guard_verdict} | **{c.status.upper()}** | {c.exit_code if c.exit_code is not None else '—'} | {c.duration_ms} ms |"
            )
        for c in r.checks:
            if c.output_tail:
                lines.extend([
                    "",
                    f"<details><summary>Output tail — {_md(c.name)}</summary>",
                    "",
                    "```text",
                    c.output_tail.replace("```", "` ` `"),
                    "```",
                    "</details>",
                ])

    lines.extend(["", "### Diff hygiene", ""])
    if not r.hygiene:
        lines.append("No conflict markers, likely secrets, committed `.env` values, or page placeholders detected in added lines.")
    else:
        lines.extend(["| Severity | Rule | Location | Detail |", "|---|---|---|---|"])
        for h in r.hygiene:
            loc = f"{h.path}:{h.line}" if h.line is not None else h.path
            lines.append(f"| {h.severity.upper()} | `{h.rule_id}` | `{_md(loc)}` | {_md(h.detail)} |")

    if r.name_status:
        lines.extend(["", "### Changed paths", "", "| Status | Path |", "|---|---|"])
        for item in r.name_status[:200]:
            lines.append(f"| `{item['status']}` | `{_md(item['path'])}` |")
        if len(r.name_status) > 200:
            lines.append(f"| … | {len(r.name_status) - 200} more paths |")

    lines.extend(["", "### Verification boundaries (what this receipt does not prove)", ""])
    for b in r.boundaries:
        lines.append(f"- {b}")
    lines.extend([
        "",
        "<sub>Generated by `agent-stack/scripts/pr_receipt.py`; bound to the commit SHA and command list above. Re-run after any new commit.</sub>",
        "",
    ])
    return "\n".join(lines)


def _md(text: str) -> str:
    return text.replace("|", "\\|").replace("`", "'")


def _parse_check(raw: str) -> tuple[str, str]:
    if "=" in raw:
        name, cmd = raw.split("=", 1)
        if name.strip() and cmd.strip():
            return name.strip(), cmd.strip()
    return raw.strip()[:48], raw.strip()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Generate a commit-bound PR verification receipt.")
    p.add_argument("--repo", default=".", help="git repository path (default: cwd)")
    p.add_argument("--base", help="base ref (auto-detects origin/main, origin/master, main, master when diverged)")
    p.add_argument("--worktree", action="store_true", help="include uncommitted changes against base/HEAD")
    p.add_argument("--check", action="append", default=[], metavar="NAME=COMMAND", help="verification command to run (repeatable)")
    p.add_argument("--allow-ask", action="store_true", help="run checks rated ASK by cmd_guard after human approval (BLOCK never runs)")
    p.add_argument("--require-clean", action="store_true", help="fail if working tree has uncommitted changes")
    p.add_argument("--strict", action="store_true", help="exit 2 when receipt is INCOMPLETE (no checks, or ASK check skipped)")
    p.add_argument("--timeout", type=int, default=300, help="per-check timeout in seconds (default: 300)")
    p.add_argument("--note", action="append", default=[], help="extra verification boundary / caveat to record (repeatable)")
    p.add_argument("--md-out", help="write Markdown receipt to this path")
    p.add_argument("--json-out", help="write JSON receipt to this path")
    args = p.parse_args(argv)

    try:
        checks = [_parse_check(c) for c in args.check]
        receipt = build_receipt(
            repo=Path(args.repo),
            base=args.base,
            worktree=args.worktree,
            checks=checks,
            allow_ask=args.allow_ask,
            require_clean=args.require_clean,
            timeout_s=args.timeout,
            notes=args.note,
        )
    except (RuntimeError, subprocess.TimeoutExpired, ValueError) as exc:
        print(f"pr_receipt: {exc}", file=sys.stderr)
        return 3

    md = render_markdown(receipt)
    js = json.dumps(asdict(receipt), indent=2) + "\n"
    if args.md_out:
        Path(args.md_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.md_out).write_text(md, encoding="utf-8")
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json_out).write_text(js, encoding="utf-8")
    if not args.md_out or not args.json_out:
        print(md, end="" if md.endswith("\n") else "\n")

    if receipt.verdict == "FAIL":
        return 1
    if receipt.verdict == "INCOMPLETE" and args.strict:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
