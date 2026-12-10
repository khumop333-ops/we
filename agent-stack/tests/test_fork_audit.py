from __future__ import annotations

import json
import unittest
from typing import Any

from agent_stack_support import load_script

fork_audit = load_script("fork_audit")


def make_record(**overrides: Any) -> Any:
    base = dict(
        name="demo",
        fork="me/demo",
        parent="up/demo",
        fork_branch="main",
        parent_branch="main",
        fork_sha="a" * 40,
        parent_sha="b" * 40,
        merge_base="a" * 40,
        status="behind",
        ahead_by=0,
        behind_by=17,
        parent_stars=100,
        parent_archived=False,
        parent_pushed_at="2026-12-09T00:00:00Z",
        fork_pushed_at="2026-12-08T00:00:00Z",
        license="MIT",
        latest_release=None,
        disk_usage_kb=100,
        description="",
        layer="test",
        action="fast-forward",
        arena_fit="test",
        replacement=None,
        notes=[],
        errors=[],
    )
    base.update(overrides)
    return fork_audit.ForkRecord(**base)


class FakeGh:
    """Scripted gh runner for apply_fast_forward tests."""

    def __init__(self, *, status: str = "behind", ahead: int = 0, merge_base: str = "a" * 40, fork_sha: str = "a" * 40, parent_sha: str = "b" * 40, fail_patch: bool = False, fail_backup: bool = False) -> None:
        self.calls: list[list[str]] = []
        self.status = status
        self.ahead = ahead
        self.merge_base = merge_base
        self.fork_sha = fork_sha
        self.parent_sha = parent_sha
        self.fail_patch = fail_patch
        self.fail_backup = fail_backup

    def __call__(self, args: list[str]) -> tuple[int, str, str]:
        self.calls.append(args)
        joined = " ".join(args)
        if joined == "api repos/me/demo/git/ref/heads/main":
            return 0, json.dumps({"object": {"sha": self.fork_sha}}), ""
        if joined == "api repos/up/demo/git/ref/heads/main":
            return 0, json.dumps({"object": {"sha": self.parent_sha}}), ""
        if joined == "api repos/up/demo/compare/main...me:main":
            return 0, json.dumps({
                "status": self.status,
                "ahead_by": self.ahead,
                "behind_by": 0 if self.status == "identical" else 5,
                "merge_base_commit": {"sha": self.merge_base},
                "base_commit": {"sha": self.parent_sha},
            }), ""
        if args[:3] == ["api", "-X", "POST"] and args[3] == "repos/me/demo/git/refs":
            if self.fail_backup:
                return 1, "", "gh: Resource not accessible by integration (HTTP 403)"
            return 0, json.dumps({"ref": args[5], "object": {"sha": self.fork_sha}}), ""
        if args[:3] == ["api", "-X", "PATCH"] and args[3] == "repos/me/demo/git/refs/heads/main":
            if self.fail_patch:
                return 422, "", '{"message":"Update is not a fast forward"}'
            assert "-F" in args and "force=false" in args, "must never force-update"
            self.fork_sha = self.parent_sha
            return 0, json.dumps({"ref": "refs/heads/main", "object": {"sha": self.parent_sha}}), ""
        raise AssertionError(f"unexpected gh call: {args}")


class ForkAuditTests(unittest.TestCase):
    def test_decide_sync_only_accepts_untouched_behind_forks(self) -> None:
        self.assertTrue(fork_audit.decide_sync(make_record()).eligible)
        self.assertFalse(fork_audit.decide_sync(make_record(ahead_by=1, action="preserve-local-changes")).eligible)
        self.assertFalse(fork_audit.decide_sync(make_record(status="diverged", ahead_by=2)).eligible)
        self.assertFalse(fork_audit.decide_sync(make_record(status="identical", behind_by=0, action="in-sync")).eligible)
        self.assertFalse(fork_audit.decide_sync(make_record(action="replace-mirror", replacement="official/repo")).eligible)
        self.assertFalse(fork_audit.decide_sync(make_record(errors=["boom"])).eligible)

    def test_classify_precedence(self) -> None:
        self.assertEqual(fork_audit.classify_action({"action": "replace-mirror"}, "behind", 0, 9, False), "replace-mirror")
        self.assertEqual(fork_audit.classify_action({"action": "repair-patch"}, "identical", 0, 0, False), "repair-patch")
        self.assertEqual(fork_audit.classify_action({"action": "keep-synced"}, "behind", 0, 17, False), "fast-forward")
        self.assertEqual(fork_audit.classify_action({"action": "keep-synced"}, "diverged", 1, 3, False), "preserve-local-changes")
        self.assertEqual(fork_audit.classify_action({"action": "pin-release"}, "identical", 0, 0, False), "pin-release")
        self.assertEqual(fork_audit.classify_action({"action": "pin-release"}, "behind", 0, 10, False), "pin-release")
        self.assertEqual(fork_audit.classify_action({"action": "reference-only"}, "behind", 0, 4, False), "reference-only")
        self.assertFalse(fork_audit.fast_forward_allowed({"action": "pin-release"}))
        self.assertFalse(fork_audit.fast_forward_allowed({"action": "reference-only"}))
        self.assertTrue(fork_audit.fast_forward_allowed({"action": "keep-synced"}))
        self.assertTrue(fork_audit.fast_forward_allowed({"action": "pin-release", "allow_fast_forward": True}))

    def test_pin_release_behind_branch_is_not_a_fast_forward_candidate(self) -> None:
        rec = make_record(action="pin-release", fast_forward_allowed=False)
        self.assertFalse(fork_audit.decide_sync(rec).eligible)
        self.assertIn("pin-release", fork_audit.decide_sync(rec).reason)
        self.assertTrue(fork_audit.decide_sync(make_record(action="fast-forward", fast_forward_allowed=True)).eligible)

    def test_backup_permission_failure_never_attempts_patch(self) -> None:
        fake = FakeGh(fail_backup=True)
        res = fork_audit.apply_fast_forward(make_record(), runner=fake, datestamp="20261210", dry_run=False)
        self.assertFalse(res["ok"])
        self.assertFalse(res["changed"])
        self.assertIn("403", res["reason"])
        methods = [c[2] for c in fake.calls if "-X" in c]
        self.assertEqual(methods, ["POST"])  # backup POST only; branch PATCH never attempted
        self.assertEqual(fork_audit.classify_action({"action": "keep-synced"}, "identical", 0, 0, False), "in-sync")
        self.assertEqual(fork_audit.classify_action({}, "unknown", None, None, True), "manual-review")

    def test_prerelease_branch_detection(self) -> None:
        self.assertTrue(fork_audit._looks_prerelease_branch("release/v3.8.56", "v3.8.55"))
        self.assertFalse(fork_audit._looks_prerelease_branch("release/v3.8.55", "v3.8.55"))
        self.assertFalse(fork_audit._looks_prerelease_branch("main", "v3.8.55"))
        self.assertFalse(fork_audit._looks_prerelease_branch("feat/harness-backend", "v0.16.0"))

    def test_dry_run_makes_no_mutating_calls(self) -> None:
        fake = FakeGh()
        res = fork_audit.apply_fast_forward(make_record(), runner=fake, datestamp="20261210", dry_run=True)
        self.assertTrue(res["ok"])
        self.assertTrue(res["dry_run"])
        self.assertFalse(any("-X" in c for c in fake.calls), "dry-run must not POST/PATCH")

    def test_apply_creates_backup_then_non_force_fast_forwards(self) -> None:
        fake = FakeGh()
        res = fork_audit.apply_fast_forward(make_record(), runner=fake, datestamp="20261210", dry_run=False)
        self.assertTrue(res["ok"], res)
        self.assertTrue(res["changed"])
        self.assertEqual(res["from"], "a" * 40)
        self.assertEqual(res["to"], "b" * 40)
        self.assertIn("backup/pre-sync-20261210-main-aaaaaaaa", res["backup_ref"])
        mutating = [c for c in fake.calls if "-X" in c]
        self.assertEqual([c[2] for c in mutating], ["POST", "PATCH"])
        self.assertIn("force=false", mutating[1])

    def test_apply_refuses_when_history_moved_since_audit(self) -> None:
        fake = FakeGh(ahead=1, status="diverged", merge_base="c" * 40)
        res = fork_audit.apply_fast_forward(make_record(), runner=fake, datestamp="20261210", dry_run=False)
        self.assertFalse(res["ok"])
        self.assertFalse(any("-X" in c for c in fake.calls))

    def test_rejected_patch_keeps_backup_and_reports_failure(self) -> None:
        fake = FakeGh(fail_patch=True)
        res = fork_audit.apply_fast_forward(make_record(), runner=fake, datestamp="20261210", dry_run=False)
        self.assertFalse(res["ok"])
        self.assertFalse(res["changed"])
        self.assertIn("backup_ref", res)

    def test_markdown_renders_plan_without_secrets(self) -> None:
        md = fork_audit.render_markdown("me", "2026-12-10T00:00:00+00:00", [make_record(), make_record(name="synced", fork="me/synced", status="identical", behind_by=0, action="in-sync")])
        self.assertIn("Clean fast-forward candidates: **1**", md)
        self.assertIn("force=false", md)
        self.assertIn("me/demo", md)


if __name__ == "__main__":
    unittest.main()
