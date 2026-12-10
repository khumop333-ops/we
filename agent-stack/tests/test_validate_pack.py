from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from agent_stack_support import load_script

validate_pack = load_script("validate_pack")


class ValidatePackTests(unittest.TestCase):
    def test_valid_pack_and_broken_relative_link_detection(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "pack"
            (pack / "docs").mkdir(parents=True)
            (pack / "mcp.json").write_text('{"mcpServers": {}}\n', encoding="utf-8")
            (pack / "cfg.toml").write_text('[host]\nname = "ok"\n', encoding="utf-8")
            (pack / "docs" / "guide.md").write_text(
                "See [config](../mcp.json) and [web](https://example.com/a_(b)).\n"
                "```bash\npip install -e \".[dev]\"\n```\n",
                encoding="utf-8",
            )
            files = validate_pack.iter_pack_files(pack)
            di, dc = validate_pack.check_data_files(files, pack)
            li, lc = validate_pack.check_markdown_links(files, pack)
            self.assertEqual((di, li), ([], []))
            self.assertEqual(dc, 2)
            self.assertEqual(lc, 1)

            (pack / "docs" / "guide.md").write_text("[missing](../nope.md) [ok](../cfg.toml)", encoding="utf-8")
            li, _ = validate_pack.check_markdown_links(validate_pack.iter_pack_files(pack), pack)
            self.assertEqual([i.kind for i in li], ["broken-link"])

            (pack / "bad.toml").write_text("[host\n", encoding="utf-8")
            di, _ = validate_pack.check_data_files(validate_pack.iter_pack_files(pack), pack)
            self.assertEqual(di[0].kind, "parse")

    def test_skips_cache_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td)
            (pack / "__pycache__").mkdir()
            (pack / "__pycache__" / "bad.json").write_text("{not json", encoding="utf-8")
            (pack / "ok.json").write_text("{}", encoding="utf-8")
            files = validate_pack.iter_pack_files(pack)
            self.assertEqual([p.name for p in files], ["ok.json"])

    def test_locked_paths_are_opt_in_and_validated(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)

            def git(*args: str) -> str:
                p = subprocess.run(
                    ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                    text=True, capture_output=True, check=True,
                )
                return p.stdout.strip()

            git("init", "-q")
            (repo / "keep.txt").write_text("v1\n", encoding="utf-8")
            git("add", "keep.txt")
            git("commit", "-q", "-m", "init")
            head = git("rev-parse", "HEAD")

            # No default locks: even a dirty tree passes when no --lock-file is supplied.
            (repo / "keep.txt").write_text("v2\n", encoding="utf-8")
            self.assertEqual(validate_pack.check_locked_files(repo, head), [])
            issues = validate_pack.check_locked_files(repo, head, ["keep.txt", "../escape"])
            self.assertEqual([i.kind for i in issues], ["locked-file-modified", "locked-file-invalid"])


if __name__ == "__main__":
    unittest.main()
