from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from agent_stack_support import load_script

pr_receipt = load_script("pr_receipt")


def _git(repo: Path, *args: str) -> str:
    env = dict(os.environ, GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="t@example.invalid")
    return subprocess.run(["git", "-C", str(repo), *args], check=True, text=True, capture_output=True, env=env).stdout.strip()


SAMPLE_DIFF = """diff --git a/visit.html b/visit.html
--- a/visit.html
+++ b/visit.html
@@ -1,2 +1,5 @@
 <p>Hello</p>
+<p>Find us at [FULL ADDRESS], [SUBURB, CITY]</p>
+<script>console.log("debug")</script>
+const key = "ghp_abcdefghijklmnopqrstuvwxyzABCDEFGH12";
+<<<<<<< HEAD
"""


class PrReceiptTests(unittest.TestCase):
    def test_redaction(self) -> None:
        text = 'Authorization: Bearer ghp_abcdefghijklmnopqrstuvwxyz123456 sk-ant-abcdefghijklmnopqrstuv'
        red = pr_receipt.redact(text)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz", red)
        self.assertNotIn("sk-ant-abcdefgh", red)
        self.assertIn("***REDACTED***", red)

    def test_scan_diff_flags_secret_placeholder_debug_and_conflict(self) -> None:
        findings = pr_receipt.scan_diff(SAMPLE_DIFF)
        by_rule = {f.rule_id: f for f in findings}
        self.assertEqual(by_rule["secret:github-token"].severity, "fail")
        self.assertEqual(by_rule["secret:github-token"].line, 4)
        self.assertEqual(by_rule["conflict-marker"].severity, "fail")
        self.assertIn("unexpanded-placeholder", by_rule)
        self.assertEqual(by_rule["unexpanded-placeholder"].severity, "warn")
        self.assertIn("debug-leftover", by_rule)

    def test_docs_and_dummy_values_do_not_raise_secret_failures(self) -> None:
        diff = """diff --git a/README.md b/README.md
--- a/README.md
+++ b/README.md
@@ -1 +1,3 @@
+# Guide
+Replace [FULL ADDRESS] and set API_KEY=your_key_here or sk-xxxxxxxxxxxxxxxxxxxxxxxxxx.
"""
        self.assertEqual(pr_receipt.scan_diff(diff), [])

    def test_receipt_lifecycle_in_temp_git_repo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _git(repo, "init", "-q", "-b", "main")
            (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
            _git(repo, "add", "app.py")
            _git(repo, "commit", "-q", "-m", "init")

            # No checks -> INCOMPLETE.
            r0 = pr_receipt.build_receipt(repo)
            self.assertEqual(r0.verdict, "INCOMPLETE")

            _git(repo, "checkout", "-q", "-b", "feat/demo")
            (repo / "app.py").write_text("x = 2\n", encoding="utf-8")
            (repo / "test_app.py").write_text("assert True\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-q", "-m", "change")

            r1 = pr_receipt.build_receipt(
                repo,
                base="main",
                checks=[("tests", "python3 -c 'assert True'"), ("guard-blocked", "rm -rf /")],
            )
            self.assertEqual(r1.verdict, "FAIL")
            statuses = {c.name: c.status for c in r1.checks}
            self.assertEqual(statuses["tests"], "pass")
            self.assertEqual(statuses["guard-blocked"], "blocked")
            self.assertEqual(r1.base_ref, "main")
            self.assertEqual(r1.files_changed, 2)
            md = pr_receipt.render_markdown(r1)
            self.assertIn(r1.head_sha[:12], md)
            self.assertIn("Verification boundaries", md)

            r2 = pr_receipt.build_receipt(repo, base="main", checks=[("tests", "true")], require_clean=True)
            self.assertEqual(r2.verdict, "PASS")
            self.assertTrue(any("browser" in b.lower() for b in r2.boundaries))

    def test_worktree_placeholders_warn_not_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _git(repo, "init", "-q", "-b", "main")
            (repo / "visit.html").write_text("<p>[FULL ADDRESS]</p>\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-q", "-m", "template")
            r = pr_receipt.build_receipt(repo, worktree=True, checks=[("lint", "true")])
            self.assertEqual(r.verdict, "INCOMPLETE")  # no diff vs HEAD once committed
            (repo / "visit.html").write_text("<p>[FULL ADDRESS] and [PHONE]</p>\n", encoding="utf-8")
            r_wt = pr_receipt.build_receipt(repo, worktree=True, checks=[("lint", "true")])
            self.assertEqual(r_wt.verdict, "PASS")
            self.assertTrue(any(h.rule_id == "unexpanded-placeholder" for h in r_wt.hygiene))


    def test_worktree_includes_untracked_text_and_flags_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _git(repo, "init", "-q", "-b", "main")
            (repo / "README.md").write_text("# base\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-q", "-m", "init")
            (repo / "src").mkdir()
            (repo / "src" / "new.py").write_text("VALUE = 1\n", encoding="utf-8")

            clean = pr_receipt.build_receipt(repo, worktree=True, checks=[("unit", "true")])
            self.assertEqual(clean.verdict, "PASS")
            self.assertEqual(clean.files_changed, 1)
            self.assertEqual(clean.insertions, 1)
            self.assertEqual(clean.name_status[0]["path"], "src/new.py")
            self.assertIn("+ untracked", clean.diff_mode)
            self.assertTrue(any("untracked" in b.lower() for b in clean.boundaries))

            (repo / "src" / "leak.py").write_text(
                'TOKEN = "ghp_abcdefghijklmnopqrstuvwxyzABCDEFGH12"\n', encoding="utf-8"
            )
            leaky = pr_receipt.build_receipt(repo, worktree=True, checks=[("unit", "true")])
            self.assertEqual(leaky.verdict, "FAIL")
            self.assertTrue(any(h.rule_id == "secret:github-token" and h.path == "src/leak.py" for h in leaky.hygiene))
            self.assertNotIn("ghp_abcdefghijkl", pr_receipt.render_markdown(leaky))

    def test_worktree_ignores_gitignored_env_and_counts_binary_without_scanning(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _git(repo, "init", "-q", "-b", "main")
            (repo / ".gitignore").write_text("*.local.env\n__pycache__/\n", encoding="utf-8")
            _git(repo, "add", ".gitignore")
            _git(repo, "commit", "-q", "-m", "init")
            (repo / "app.local.env").write_text("REAL=not-a-placeholder-secret\n", encoding="utf-8")
            (repo / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")

            r = pr_receipt.build_receipt(repo, worktree=True, checks=[("unit", "true")])
            self.assertEqual(r.verdict, "PASS")
            self.assertEqual([i["path"] for i in r.name_status], ["logo.png"])
            self.assertEqual(r.insertions, 0)

            big = repo / "big.py"
            old_cap = pr_receipt._UNTRACKED_FILE_CAP
            pr_receipt._UNTRACKED_FILE_CAP = 8
            try:
                big.write_text('KEY = "ghp_abcdefghijklmnopqrstuvwxyzABCDEFGH12"\n', encoding="utf-8")
                r_big = pr_receipt.build_receipt(repo, worktree=True, checks=[("unit", "true")])
            finally:
                pr_receipt._UNTRACKED_FILE_CAP = old_cap
            self.assertTrue(any(h.rule_id == "untracked-file-not-scanned" and h.path == "big.py" for h in r_big.hygiene))
            self.assertTrue(any("not line-scanned" in b for b in r_big.boundaries))


if __name__ == "__main__":
    unittest.main()
