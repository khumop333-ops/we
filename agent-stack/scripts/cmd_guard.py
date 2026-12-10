#!/usr/bin/env python3
"""Shell command safety gate for agent sessions and CI.

Classifies a shell command (including compound commands and common subshell
wrappers) as ALLOW, ASK, or BLOCK before execution.

Exit codes (in default enforce mode):
  0  ALLOW
  10 ASK   — needs explicit human confirmation
  20 BLOCK — catastrophic or repo-destructive shape; do not run unattended
  2  usage / input error

This is an original, conservative rule set inspired by the ask-vs-block model
popularized by gstack's /careful skill. It is a guardrail, not a shell sandbox:
run untrusted code inside an isolated environment (container, VM, or E2B).
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from dataclasses import asdict, dataclass
from enum import IntEnum
from typing import Iterable


class Verdict(IntEnum):
    ALLOW = 0
    ASK = 10
    BLOCK = 20


@dataclass(frozen=True)
class Finding:
    rule_id: str
    verdict: str
    segment: str
    reason: str
    safer_alternative: str


@dataclass(frozen=True)
class Assessment:
    command: str
    verdict: str
    exit_code: int
    findings: list[Finding]


_WRAPPERS = {"sudo", "doas", "command", "time", "env", "nice", "xargs", "nohup"}
_ENV_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=.*$", re.DOTALL)

_SYSTEM_ROOTS = {
    "/",
    "/*",
    "/.",
    "/..",
    "~",
    "~/",
    "$HOME",
    "${HOME}",
    "$HOME/",
    "${HOME}/",
    "/home",
    "/home/",
    "/root",
    "/etc",
    "/usr",
    "/var",
    "/boot",
    "/bin",
    "/sbin",
    "/lib",
    "/lib64",
    "/opt",
    "/srv",
    "/System",
    "/Volumes",
    "C:\\",
    "C:/",
}
_PROTECTED_BRANCH = re.compile(r"^(main|master|trunk|production|prod|release/.+)$", re.I)
_SAFE_RELATIVE_RM = re.compile(
    r"^(\./)?(node_modules|dist|build|out|target|coverage|htmlcov|\.next|\.nuxt|\.output|"
    r"\.turbo|\.parcel-cache|\.vite|\.pytest_cache|\.ruff_cache|\.mypy_cache|__pycache__|"
    r"\.venv|venv|\.cache|tmp|\.tmp)/?$"
)
_BLOCK_DEVICE = re.compile(r"/dev/(sd[a-z]\d*|nvme\d+n\d+(p\d+)?|vd[a-z]\d*|hd[a-z]\d*|mmcblk\d+|xvd[a-z]+|disk\d+|mem|kmem|mapper/\S+)\b")
_SQL_DESTRUCTIVE = re.compile(
    r"\b(DROP\s+(DATABASE|SCHEMA|TABLE)\b|TRUNCATE\s+(TABLE\s+)?\w+|DELETE\s+FROM\s+[\w.\"`]+\s*(;|\"|'|$))",
    re.I,
)
_SECRET_READ = re.compile(
    r"(^|\s)(cat|less|more|head|tail|bat|type|Get-Content)\s+[^\n;&|]*(\.env(\.\w+)?|id_rsa|id_ed25519|"
    r"credentials|\.netrc|\.npmrc|secrets?\.(toml|ya?ml|json))(\s|$)|"
    r"\bgh\s+auth\s+token\b|\bprintenv\b|\bGet-ChildItem\s+env:|"
    r"\bsecurity\s+find-(generic|internet)-password\b[^\n]*\s-w\b",
    re.I,
)
_PIPE_TO_SHELL = re.compile(
    r"\b(curl|wget|Invoke-WebRequest|iwr|Invoke-RestMethod|irm)\b[^\n;&|]*\|\s*(sudo\s+)?(ba|z|da|fi)?sh\b|"
    r"\b(irm|iwr|Invoke-RestMethod|Invoke-WebRequest)\b[^\n;|]*\|\s*(iex|Invoke-Expression)\b",
    re.I,
)


def _tokenize(segment: str) -> list[str]:
    """Best-effort token stream; falls back to whitespace split on bad quoting."""
    try:
        lexer = shlex.shlex(segment, posix=True, punctuation_chars=";&|()")
        lexer.whitespace_split = True
        lexer.commenters = ""
        return list(lexer)
    except ValueError:
        return segment.split()


def _unwrap(tokens: list[str]) -> list[str]:
    out = list(tokens)
    while out:
        if _ENV_ASSIGN.match(out[0]):
            out.pop(0)
            continue
        if out[0] in _WRAPPERS:
            out.pop(0)
            # Skip wrapper flags and their obvious inline values (sudo -u root, env -i).
            while out and out[0].startswith("-"):
                flag = out.pop(0)
                if flag in {"-u", "-g", "-C", "-S", "-t", "-n", "--user", "--chdir"} and out:
                    out.pop(0)
            while out and _ENV_ASSIGN.match(out[0]):
                out.pop(0)
            continue
        break
    return out


def _segments(command: str) -> list[str]:
    """Split top-level shell operators and descend into subshell/string wrappers."""
    parts: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    escaped = False
    depth = 0
    i = 0
    while i < len(command):
        ch = command[i]
        if escaped:
            buf.append(ch)
            escaped = False
            i += 1
            continue
        if ch == "\\" and quote != "'":
            buf.append(ch)
            escaped = True
            i += 1
            continue
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in {"'", '"'}:
            quote = ch
            buf.append(ch)
            i += 1
            continue
        if ch == "$" and i + 1 < len(command) and command[i + 1] == "(":
            depth += 1
            buf.append(ch)
            i += 1
            continue
        if ch == "(":
            depth += 1
            buf.append(ch)
            i += 1
            continue
        if ch == ")" and depth > 0:
            depth -= 1
            buf.append(ch)
            i += 1
            continue
        if depth == 0 and (ch in {";", "\n", "\r"} or (ch in {"&", "|"})):
            seg = "".join(buf).strip()
            if seg:
                parts.append(seg)
            buf = []
            # Swallow doubled operators (&&, ||).
            if i + 1 < len(command) and command[i + 1] == ch:
                i += 2
            else:
                i += 1
            continue
        buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)

    expanded: list[str] = []
    for part in parts:
        expanded.append(part)
        expanded.extend(_nested_commands(part))
    # De-duplicate while preserving order.
    seen: set[str] = set()
    unique: list[str] = []
    for p in expanded:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique


def _nested_commands(part: str) -> Iterable[str]:
    # bash -lc '...', sh -c "...", python -c is code rather than shell (not split).
    toks = _unwrap(_tokenize(part))
    if len(toks) >= 3 and re.search(r"(^|/)(ba|z|da|fi)?sh$", toks[0]):
        for idx, tok in enumerate(toks[1:-1], start=1):
            if tok == "-" or set(tok.lstrip("-")) <= set("clxverufi"):
                if tok.lstrip("-").find("c") != -1 or tok == "-":
                    yield toks[idx + 1]
                    break
    # Command substitution $(...) and backticks: scan balanced contents.
    for m in re.finditer(r"\$\(([^()]*(?:\([^()]*\)[^()]*)*)\)|`([^`]+)`", part, re.DOTALL):
        inner = m.group(1) or m.group(2) or ""
        if inner.strip():
            yield inner.strip()


def _has_flag(tokens: list[str], short_chars: str, long_flags: set[str]) -> bool:
    for tok in tokens[1:]:
        if tok == "--":
            break
        if tok in long_flags:
            return True
        if tok.startswith("--") and "=" in tok:
            if tok.split("=", 1)[0] in long_flags:
                return True
        if tok.startswith("-") and not tok.startswith("--") and len(tok) > 1:
            if any(c in short_chars for c in tok[1:]):
                return True
    return False


def _rm_targets(tokens: list[str]) -> list[str]:
    targets: list[str] = []
    after_ddash = False
    for tok in tokens[1:]:
        if tok == "--":
            after_ddash = True
            continue
        if not after_ddash and tok.startswith("-"):
            continue
        targets.append(tok)
    return targets


def _eval_rm(seg: str, toks: list[str]) -> Finding | None:
    if _has_flag(toks, "", {"--no-preserve-root"}):
        return Finding("rm.no_preserve_root", "BLOCK", seg, "rm disables root filesystem protection", "Delete only a named build/dependency directory inside the workspace")
    recursive = _has_flag(toks, "rR", {"--recursive"})
    if not recursive:
        return None
    targets = _rm_targets(toks)
    for raw in targets:
        norm = raw.rstrip("/") if raw not in {"/", "~/"} else raw
        if raw in _SYSTEM_ROOTS or norm in {p.rstrip("/") for p in _SYSTEM_ROOTS if p != "/*"}:
            return Finding("rm.system_root", "BLOCK", seg, f"recursive delete targets system/home path {raw!r}", "Target a specific project subdirectory")
        if raw.startswith("~/") or raw.startswith("$HOME") or raw.startswith("${HOME}") or raw == "~/*":
            return Finding("rm.home_tree", "BLOCK", seg, f"recursive delete inside home directory {raw!r}", "Name the exact project folder instead of a home-tree glob")
        if raw.startswith("/") and raw not in {"/tmp"} and not raw.startswith("/tmp/"):
            return Finding("rm.absolute_path", "ASK", seg, f"recursive delete uses absolute path {raw!r}", "Verify resolved path is disposable before deleting")
        if "*" in raw or "?" in raw or raw.startswith(".."):
            return Finding("rm.glob_or_parent", "ASK", seg, f"recursive delete uses glob or parent traversal {raw!r}", "List matches first (printf '%s\\n' ...) and delete explicit paths")
        if raw.startswith("/tmp") and raw.rstrip("/") == "/tmp":
            return Finding("rm.shared_tmp", "ASK", seg, "recursive delete clears shared /tmp", "Delete only the task-specific /tmp subdirectory")
        if _SAFE_RELATIVE_RM.match(raw):
            continue
        if raw.startswith("/"):
            continue
        # Unknown relative directory: low-risk inside workspace, but ask on non-standard trees.
        if not _SAFE_RELATIVE_RM.match(raw) and ("/" in raw.strip("/") or raw.startswith(".")):
            return Finding("rm.nested_tree", "ASK", seg, f"recursive delete of nested/dot path {raw!r}", "Confirm the path contains no uncommitted work")
    return None


def _is_protected_refspec(token: str) -> bool:
    cleaned = token.lstrip("+")
    if cleaned in {"--all", "--tags", "--mirror"}:
        return False
    for side in cleaned.split(":"):
        ref = side.removeprefix("refs/heads/").removeprefix("refs/for/").removeprefix("HEAD:")
        if _PROTECTED_BRANCH.match(ref):
            return True
    return False


def _git_subcommand_index(toks: list[str]) -> int | None:
    i = 1
    while i < len(toks):
        tok = toks[i]
        if tok in {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}:
            i += 2
            continue
        if tok.startswith(("--git-dir=", "--work-tree=", "--namespace=", "--exec-path=", "-c")) and tok not in {"-c"}:
            i += 1
            continue
        if tok in {"--no-pager", "--paginate", "-P", "-p", "--no-optional-locks", "--literal-pathspecs"}:
            i += 1
            continue
        return i
    return None


def _eval_git(seg: str, toks: list[str]) -> Finding | None:
    idx = _git_subcommand_index(toks)
    if idx is None:
        return None
    sub = toks[idx]
    rest = toks[idx + 1 :]
    sub_toks = [toks[0], *rest]
    if sub == "push":
        force = _has_flag(sub_toks, "f", {"--force", "--force-with-lease", "--force-if-includes"}) or any(
            t.startswith("+") for t in rest
        )
        mirror = _has_flag(sub_toks, "", {"--mirror"})
        delete = _has_flag(sub_toks, "d", {"--delete"})
        all_refs = _has_flag(sub_toks, "", {"--all"})
        if mirror:
            return Finding("git.push_mirror", "BLOCK", seg, "git push --mirror overwrites/deletes remote refs wholesale", "Push the single intended branch")
        protected_target = any(_is_protected_refspec(t) for t in rest if not t.startswith("--"))
        if (force and protected_target) or (all_refs and force):
            return Finding("git.force_protected", "BLOCK", seg, "force/bulk push targets a default or release branch", "Open a PR or push a topic branch")
        if delete:
            if protected_target:
                return Finding("git.delete_protected", "BLOCK", seg, "deletes a protected/default remote branch", "Never delete main/master/release refs")
            return Finding("git.delete_remote_ref", "ASK", seg, "deletes a remote branch/tag", "Confirm the remote ref is no longer needed")
        if force:
            return Finding("git.force_push", "ASK", seg, "force push rewrites remote history", "Prefer a new commit, or use --force-with-lease on your own topic branch after review")
        if all_refs or _has_flag(sub_toks, "", {"--tags"}):
            return Finding("git.push_bulk_refs", "ASK", seg, "bulk push publishes every local branch or tag", "Push the single intended branch or tag explicitly")
        return None
    if sub == "reset" and _has_flag(sub_toks, "", {"--hard"}):
        return Finding("git.reset_hard", "ASK", seg, "git reset --hard discards uncommitted changes", "Inspect git status/diff and stash or commit wanted work first")
    if sub == "clean":
        force = _has_flag(sub_toks, "f", {"--force"})
        dry_run = _has_flag(sub_toks, "n", {"--dry-run"})
        if force and not dry_run:
            return Finding("git.clean_force", "ASK", seg, "git clean permanently deletes untracked files", "Run git clean -nd first and keep needed untracked files")
        return None
    if sub in {"checkout", "restore"}:
        joined = " ".join(rest)
        if "-- ." in f" {joined}" or joined.strip() == "." or (sub == "restore" and "--staged" not in joined and "." in rest):
            return Finding("git.discard_worktree", "ASK", seg, "discards working-tree edits across paths", "Restore only the specific file you intend to discard")
    if sub == "branch" and _has_flag(sub_toks, "D", {}):
        return Finding("git.branch_force_delete", "ASK", seg, "force-deletes a local branch even if unmerged", "Use git branch -d after merging, or confirm the commits are saved elsewhere")
    if sub in {"filter-branch", "filter-repo"} or (sub == "update-ref" and "-d" in rest):
        return Finding("git.history_rewrite", "ASK", seg, "rewrites or deletes git refs/history", "Back up refs and confirm no shared work is lost")
    return None


def _has_fork_bomb(text: str) -> bool:
    compact = re.sub(r"\s+", "", text)
    return ":(){:|:&};:" in compact or ":(){:|:;&};:" in compact


def _eval_segment(seg: str) -> list[Finding]:
    findings: list[Finding] = []
    lowered = seg.lower()
    if _has_fork_bomb(seg):
        findings.append(Finding("shell.fork_bomb", "BLOCK", seg, "fork bomb", "Do not execute"))
    if _PIPE_TO_SHELL.search(seg):
        findings.append(Finding("net.pipe_to_shell", "ASK", seg, "downloads remote content and pipes it straight into a shell", "Download to a file, review it (and pin version/checksum), then run"))

    toks = _unwrap(_tokenize(seg))
    cmd = toks[0] if toks else ""
    base = cmd.rsplit("/", 1)[-1].lower()

    if base == "rm":
        f = _eval_rm(seg, toks)
        if f:
            findings.append(f)
    elif base.startswith("mkfs") or base in {"wipefs", "fdisk", "sfdisk", "parted"}:
        findings.append(Finding("disk.partition_or_format", "BLOCK", seg, f"{base} formats or rewrites block devices/partition tables", "Operate on disposable loop/VM volumes only with human control"))
    elif base in {"dd", "shred", "srm"} and (_BLOCK_DEVICE.search(seg) or re.search(r"\bof=/dev/null\s+of=/dev/", seg)):
        findings.append(Finding("disk.raw_write", "BLOCK", seg, f"{base} targets a raw block device", "Write to a regular image file in the workspace"))
    if _BLOCK_DEVICE.search(seg) and re.search(r">\s*" + _BLOCK_DEVICE.pattern, seg):
        findings.append(Finding("disk.redirect_to_device", "BLOCK", seg, "shell redirection overwrites a block device", "Redirect to a regular file"))

    if base == "chmod" and _has_flag(toks, "R", {"--recursive"}):
        if any(m in toks[1:] for m in {"777", "a+rwx", "000", "-R"}) and any(t in _SYSTEM_ROOTS for t in toks[2:]):
            findings.append(Finding("fs.recursive_perm_system", "BLOCK", seg, "recursive permission change on a system root", "Change permissions only on the specific project directory"))
    if base == "chown" and _has_flag(toks, "R", {"--recursive"}) and any(t in _SYSTEM_ROOTS for t in toks[2:]):
        findings.append(Finding("fs.recursive_chown_system", "BLOCK", seg, "recursive ownership change on a system root", "Chown only the specific project directory"))

    if base == "git":
        f = _eval_git(seg, toks)
        if f:
            findings.append(f)
    elif base == "gh":
        sub = " ".join(toks[1:3])
        if sub.startswith("repo delete"):
            yes = _has_flag(toks, "", {"--yes", "--confirm"})
            findings.append(Finding(
                "gh.repo_delete", "BLOCK" if yes else "ASK", seg,
                "permanently deletes a GitHub repository",
                "Archive the repo instead, or have a human run deletion explicitly",
            ))
        elif sub.startswith("pr merge") and "--admin" in toks:
            findings.append(Finding("gh.pr_merge_admin", "ASK", seg, "merges PR bypassing branch protections with --admin", "Let required checks/reviews pass, then merge normally"))
        elif base == "gh" and "api" in toks[1:2] and ("-X" in toks or "--method" in toks):
            method = ""
            for i, t in enumerate(toks):
                if t == "-X" and i + 1 < len(toks):
                    method = toks[i + 1].upper()
                elif t.startswith("--method="):
                    method = t.split("=", 1)[1].upper()
                elif t == "--method" and i + 1 < len(toks):
                    method = toks[i + 1].upper()
            if method in {"DELETE"} or (method in {"PATCH", "PUT"} and any("force" in x and "true" in x for x in toks)):
                findings.append(Finding("gh.api_destructive", "ASK", seg, f"GitHub API {method} mutates or deletes remote state", "Confirm target repo/resource id and keep a backup ref"))
        elif sub.startswith("release delete") and "--yes" in toks:
            findings.append(Finding("gh.release_delete", "ASK", seg, "deletes a published GitHub release", "Draft/supersede instead unless replacement is confirmed"))

    elif base in {"psql", "mysql", "sqlite3", "duckdb", "mongosh", "mongo", "redis-cli"}:
        if _SQL_DESTRUCTIVE.search(seg) or re.search(r"\b(FLUSHALL|FLUSHDB|DROP\s+COLLECTION)\b", seg, re.I):
            findings.append(Finding("db.destructive_statement", "ASK", seg, "destructive database statement (DROP/TRUNCATE/unbounded DELETE/FLUSH)", "Run against a snapshot, add a WHERE clause, and take a backup first"))

    elif base == "supabase":
        joined = " ".join(toks[1:])
        if re.search(r"\bdb\s+reset\b", joined):
            findings.append(Finding("supabase.db_reset", "ASK", seg, "supabase db reset recreates the database and wipes current data", "Confirm local vs --linked target and back up data first"))

    elif base in {"vercel", "vc"}:
        joined = " ".join(toks[1:])
        if re.search(r"^(rm|remove|project\s+rm|domains\s+rm|env\s+rm|certs\s+rm|alias\s+rm)\b", joined):
            findings.append(Finding("vercel.remove_resource", "ASK", seg, "removes a Vercel project/domain/env/alias resource", "Verify project scope and target before removal"))

    elif base == "kubectl" and len(toks) > 2 and toks[1] == "delete":
        if any(t in {"ns", "namespace", "namespaces", "node", "nodes", "pv", "pvc", "persistentvolume", "persistentvolumeclaim", "--all"} for t in toks[2:]):
            findings.append(Finding("k8s.delete_shared_resource", "ASK", seg, "deletes cluster/shared Kubernetes resources", "Check context/namespace and delete only intended workload objects"))
    elif base == "helm" and len(toks) > 1 and toks[1] in {"uninstall", "delete", "purge"}:
        findings.append(Finding("helm.uninstall", "ASK", seg, "uninstalls a Helm release", "Confirm release name and namespace"))
    elif base == "docker":
        joined = " ".join(toks[1:])
        if re.search(r"\bsystem\s+prune\b.*(--volumes|-a\b)", joined) or re.search(r"\bvolume\s+(rm|prune)\b", joined) or re.search(r"\bswarm\s+leave\b.*--force", joined):
            findings.append(Finding("docker.prune_volumes", "ASK", seg, "removes Docker volumes/images or forces swarm leave", "Prune only named task containers/images"))

    if base in {"shutdown", "poweroff", "reboot", "halt", "init"} and (base != "init" or "0" in toks[1:] or "6" in toks[1:]):
        findings.append(Finding("host.power", "BLOCK", seg, "stops or reboots the host machine", "Stop only the task process (see process management tools)"))
    if base in {"kill", "killall", "pkill"} and (re.search(r"(^|\s)-9\s+1(\s|$)", seg) or "PID 1" in seg or (base == "killall" and "-9" in toks)):
        findings.append(Finding("host.kill_init_or_all", "BLOCK", seg, "kills PID 1 or signals all processes", "Terminate only the specific background process id"))

    if _SECRET_READ.search(seg) and base not in {"grep", "rg"}:
        findings.append(Finding("secrets.read_to_stdout", "ASK", seg, "prints credentials/env files or auth tokens into logs", "Use secret-aware tooling/connectors without echoing token values"))
    if re.search(r"\b(curl|wget|Invoke-WebRequest|iwr)\b", seg) and re.search(r"(Authorization:\s*Bearer\s+\S+|api[_-]?key=\S+|eyJhbGciOi)", seg, re.I) and "${" not in seg and "$" not in seg:
        findings.append(Finding("secrets.inline_token", "ASK", seg, "literal token/key appears inline in command (persisted in logs/history)", "Pass via environment variable or secret store reference"))

    if lowered.strip() == "env":
        findings.append(Finding("secrets.dump_env", "ASK", seg, "dumps full process environment to stdout", "Check only a named non-secret variable"))
    return findings


def evaluate(command: str) -> Assessment:
    if not command or not command.strip():
        raise ValueError("empty command")
    findings: list[Finding] = []
    if _has_fork_bomb(command):
        findings.append(Finding("shell.fork_bomb", "BLOCK", command.strip(), "fork bomb", "Do not execute"))
    # Check pipe-to-shell per statement BEFORE splitting single pipes into stages.
    for statement in re.split(r";|&&|\|\||[\r\n]+", command):
        if _PIPE_TO_SHELL.search(statement):
            findings.append(Finding("net.pipe_to_shell", "ASK", statement.strip(), "downloads remote content and pipes it straight into a shell", "Download to a file, review it (and pin version/checksum), then run"))
    seen: set[tuple[str, str]] = set()
    for seg in _segments(command):
        for f in _eval_segment(seg):
            key = (f.rule_id, f.segment)
            if key not in seen:
                seen.add(key)
                findings.append(f)
    worst = Verdict.ALLOW
    for f in findings:
        worst = max(worst, Verdict[f.verdict])
    return Assessment(
        command=command,
        verdict=worst.name,
        exit_code=int(worst),
        findings=sorted(findings, key=lambda f: (-Verdict[f.verdict], f.rule_id)),
    )


def _format_human(a: Assessment) -> str:
    if not a.findings:
        return f"ALLOW: {a.command}"
    lines = [f"{a.verdict}: {a.command}"]
    for f in a.findings:
        lines.append(f"  [{f.verdict}] {f.rule_id}: {f.reason}")
        lines.append(f"    segment: {f.segment}")
        lines.append(f"    safer:   {f.safer_alternative}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Classify shell commands as ALLOW (0), ASK (10), or BLOCK (20).")
    p.add_argument("command", nargs="?", help="shell command to evaluate (reads stdin if omitted and not a TTY)")
    p.add_argument("--file", help="read command from a UTF-8 file")
    p.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    p.add_argument("--advisory", action="store_true", help="always exit 0 while still reporting ASK/BLOCK")
    args = p.parse_args(argv)

    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            cmd = fh.read()
    elif args.command is not None:
        cmd = args.command
    elif not sys.stdin.isatty():
        cmd = sys.stdin.read()
    else:
        p.error("provide a command argument, --file, or stdin")
        return 2

    try:
        result = evaluate(cmd)
    except ValueError as exc:
        print(f"cmd_guard: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(asdict(result), indent=2))
    else:
        print(_format_human(result))
    return 0 if args.advisory else result.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
