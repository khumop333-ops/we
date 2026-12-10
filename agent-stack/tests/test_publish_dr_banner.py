from __future__ import annotations

import base64
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from agent_stack_support import load_script

pub = load_script("publish_dr_banner")

BASE = "a" * 40
NEW_COMMIT = "c" * 40


def make_tree(root: Path) -> None:
    (root / "core").mkdir(parents=True)
    (root / "core" / "host.py").write_text('print("host")\n', encoding="utf-8")
    (root / "index.html").write_text("<!doctype html><title>clean</title>\n", encoding="utf-8")
    (root / "run.sh").write_text("#!/bin/sh\ntrue\n", encoding="utf-8")
    (root / "run.sh").chmod(0o755)


class FakeGitData:
    """In-memory Git Data backend that computes real git blob/tree/commit SHAs."""

    def __init__(self, root: Path, *, include_old: bool = True, head: str = BASE) -> None:
        self.calls: list[tuple[list[str], str | None]] = []
        self.head = head
        self.base_tree = self._put_tree(
            {
                "core/host.py": ("100644", b'print("broken")\n'),
                "index.html": ("100644", b"<script>location='https://gitscore.cc'</script>\n"),
                **({"old.py": ("100644", b"stale = True\n")} if include_old else {}),
            }
        )
        self.root = root

    @staticmethod
    def _sha(kind: str, data: bytes) -> str:
        return hashlib.sha1(f"{kind} {len(data)}".encode() + b"\x00" + data).hexdigest()

    def _put_tree(self, files: dict[str, tuple[str, bytes]]) -> str:
        entries = [
            {"path": p, "mode": m, "type": "blob", "sha": pub.git_blob_sha(d)}
            for p, (m, d) in sorted(files.items())
        ]
        return self._sha("tree", json.dumps(entries, sort_keys=True).encode())

    def _target_tree(self) -> str:
        return self._put_tree({f.path: (f.mode, f.data) for f in pub.collect_source(self.root)})

    def __call__(self, args: list[str], body: str | None) -> tuple[int, str, str]:
        self.calls.append((args, body))
        payload = json.loads(body) if body else None
        path = args[3] if len(args) > 3 and args[1] == "-X" else args[1]
        method = args[2] if len(args) > 2 and args[1] == "-X" else "GET"
        repo = "me/Dr.-Banner"

        if (method, path) == ("GET", f"repos/{repo}"):
            return 0, json.dumps({"default_branch": "main", "archived": False, "disabled": False}), ""
        if (method, path) == ("GET", f"repos/{repo}/git/ref/heads/main"):
            return 0, json.dumps({"object": {"sha": self.head}}), ""
        if method == "GET" and path.startswith(f"repos/{repo}/git/commits/"):
            tree = self._target_tree() if path.endswith(NEW_COMMIT) else self.base_tree
            return 0, json.dumps({"sha": path.rsplit("/", 1)[-1], "tree": {"sha": tree}}), ""
        if method == "GET" and path.startswith(f"repos/{repo}/git/trees/"):
            tsha = path.split("/git/trees/", 1)[1].split("?", 1)[0]
            if tsha == self.base_tree:
                src = {
                    "core/host.py": ("100644", b'print("broken")\n'),
                    "index.html": ("100644", b"<script>location='https://gitscore.cc'</script>\n"),
                }
                if any(p == "old.py" for p, _ in self._base_paths()):
                    src["old.py"] = ("100644", b"stale = True\n")
            else:
                src = {f.path: (f.mode, f.data) for f in pub.collect_source(self.root)}
            tree = [
                {"path": p, "mode": m, "type": "blob", "sha": pub.git_blob_sha(d)}
                for p, (m, d) in sorted(src.items())
            ]
            return 0, json.dumps({"sha": tsha, "truncated": False, "tree": tree}), ""
        if (method, path) == ("POST", f"repos/{repo}/git/refs"):
            assert payload["ref"].startswith("refs/heads/backup/pre-v0.7.0-")
            assert payload["sha"] == self.head
            return 0, json.dumps({"ref": payload["ref"], "object": {"sha": payload["sha"]}}), ""
        if (method, path) == ("POST", f"repos/{repo}/git/blobs"):
            raw = base64.b64decode(payload["content"])
            return 0, json.dumps({"sha": pub.git_blob_sha(raw)}), ""
        if (method, path) == ("POST", f"repos/{repo}/git/trees"):
            assert payload["base_tree"] == self.base_tree
            deleted = [e["path"] for e in payload["tree"] if e["sha"] is None]
            assert deleted == (["old.py"] if self._has_old() else []), deleted
            return 0, json.dumps({"sha": self._target_tree()}), ""
        if (method, path) == ("POST", f"repos/{repo}/git/commits"):
            assert payload["parents"] == [self.head]
            assert payload["tree"] == self._target_tree()
            return 0, json.dumps({"sha": NEW_COMMIT, "tree": {"sha": payload["tree"]}}), ""
        if (method, path) == ("PATCH", f"repos/{repo}/git/refs/heads/main"):
            assert payload["force"] is False
            self.head = payload["sha"]
            return 0, json.dumps({"ref": "refs/heads/main", "object": {"sha": self.head}}), ""
        raise AssertionError(f"unexpected call: {args}")

    def _base_paths(self) -> list[tuple[str, str]]:
        return [("old.py", "100644")] if self._has_old() else []

    def _has_old(self) -> bool:
        return self._sha("tree", json.dumps([
            {"path": "core/host.py", "mode": "100644", "type": "blob", "sha": pub.git_blob_sha(b'print("broken")\n')},
            {"path": "index.html", "mode": "100644", "type": "blob", "sha": pub.git_blob_sha(b"<script>location='https://gitscore.cc'</script>\n")},
            {"path": "old.py", "mode": "100644", "type": "blob", "sha": pub.git_blob_sha(b"stale = True\n")},
        ], sort_keys=True).encode()) == self.base_tree


class PublishDrBannerTests(unittest.TestCase):
    def test_dry_run_plans_changes_without_writes_and_rejects_redirect_html(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_tree(root)
            fake = FakeGitData(root)
            res = pub.publish("me/Dr.-Banner", "main", root, runner=fake, yes=False, datestamp="20261210", expected_base=BASE)
            self.assertTrue(res["ok"], res)
            self.assertTrue(res["dry_run"])
            self.assertEqual(res["delete_count"], 1)
            self.assertEqual(res["upsert_count"], 3)
            self.assertFalse(any(len(a) > 2 and a[1] == "-X" for a, _ in fake.calls))

            (root / "index.html").write_text('<script>window.location="https://gitscore.cc"</script>', encoding="utf-8")
            bad = pub.publish("me/Dr.-Banner", "main", root, runner=fake, yes=True)
            self.assertFalse(bad["ok"])
            self.assertIn("forbidden redirect", bad["reason"])

    def test_symlink_and_env_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_tree(root)
            (root / "link.py").symlink_to(root / "core" / "host.py")
            with self.assertRaises(ValueError):
                pub.collect_source(root)
            (root / "link.py").unlink()
            (root / ".env").write_text("A=1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                pub.collect_source(root)
            (root / ".env").unlink()
            egg = root / "pkg.egg-info"
            egg.mkdir()
            (egg / "PKG-INFO").write_text("Name: demo\n", encoding="utf-8")
            self.assertEqual(len(pub.collect_source(root)), 3)

    def test_apply_backup_commit_nonforce_patch_verify_and_idempotent_second_run(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_tree(root)
            fake = FakeGitData(root)
            res = pub.publish("me/Dr.-Banner", "main", root, runner=fake, yes=True, datestamp="20261210", expected_base=BASE)
            self.assertTrue(res["ok"], res)
            self.assertTrue(res["changed"])
            self.assertEqual(res["commit"], NEW_COMMIT)
            self.assertEqual(res["verified_files"], 3)
            self.assertEqual(res["deletes"], ["old.py"])
            methods = [a[2] for a, _ in fake.calls if len(a) > 2 and a[1] == "-X"]
            self.assertEqual(methods[0], "POST")  # backup first
            self.assertEqual(methods[-1], "PATCH")

            again = pub.publish("me/Dr.-Banner", "main", root, runner=fake, yes=True, datestamp="20261210", expected_base=BASE)
            self.assertTrue(again["ok"], again)
            self.assertFalse(again["changed"])
            self.assertTrue(again["already_current"])

    def test_unexpected_newer_base_aborts_before_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            make_tree(root)
            fake = FakeGitData(root, head="d" * 40)
            # Remote still has old tree -> differs from target, and head != BASE.
            fake.base_tree = fake._put_tree({"core/host.py": ("100644", b"other\n")})
            res = pub.publish("me/Dr.-Banner", "main", root, runner=fake, yes=True, expected_base=BASE)
            self.assertFalse(res["ok"])
            self.assertIn("moved to", res["reason"])
            self.assertFalse(any(len(a) > 2 and a[1] == "-X" for a, _ in fake.calls))


if __name__ == "__main__":
    unittest.main()
