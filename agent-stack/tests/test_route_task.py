from __future__ import annotations

import base64
import json
import tempfile
import unittest
from pathlib import Path

from agent_stack_support import load_script

rt = load_script("route_task")
PACK = Path(__file__).resolve().parents[1]


class RouteTaskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cat = rt.load_catalog(PACK / "skill-triggers.json")

    def test_catalog_covers_all_24_forks_with_caps(self) -> None:
        rules = json.loads((PACK / "stack-rules.json").read_text(encoding="utf-8"))["rules"]
        expected = {f"khumop333-ops/{name}" for name in rules}
        covered = {e["fork"] for e in self.cat["entries"]}
        for e in self.cat["entries"]:
            covered.update(e.get("also_covers", []))
        self.assertEqual(covered, expected)
        self.assertEqual(len(self.cat["entries"]), 23)  # E2B absorbs desktop
        self.assertLessEqual(self.cat["limits"]["max_file_bytes"], 262144)
        self.assertLessEqual(self.cat["limits"]["max_total_bytes"], 1048576)

    def test_landing_launch_routes_marketing_subskills_design_banner_and_native(self) -> None:
        plan = rt.route_task(
            "Write landing page copy + JSON-LD schema and a launch checklist, deploy preview on Vercel, file Linear tasks, then generate 300x250 GDN banner ads",
            repo_root=PACK.parent, catalog=self.cat,
        )
        now = {i["id"]: i for i in plan["use_now"]}
        self.assertIn("marketingskills", now)
        self.assertIn("dr-banner", now)
        reads = now["marketingskills"]["read"]
        self.assertIn("skills/schema/SKILL.md", reads)
        self.assertIn("skills/cro/SKILL.md", reads)
        self.assertIn("skills/launch/SKILL.md", reads)
        self.assertTrue(all(r.startswith("local:") for r in now["dr-banner"]["read"]))
        self.assertIn("gitscore.cc", now["dr-banner"]["guardrail"])
        native = {n["id"] for n in plan["native_first"]}
        self.assertTrue({"vercel", "linear"} <= native)
        self.assertLessEqual(len(reads), self.cat["limits"]["max_files"])

    def test_word_boundaries_do_not_false_trigger(self) -> None:
        plan = rt.route_task(
            "Load cron config for a micro service in Seoul; refactor the loader",
            repo_root=Path(tempfile.gettempdir()), catalog=self.cat,
        )
        ids = {i["id"] for k in ("use_now", "plan_for_host", "reference") for i in plan[k]}
        self.assertNotIn("dr-banner", ids)      # 'load' != 'ad'
        self.assertNotIn("marketingskills", ids)  # 'micro' != 'cro', 'Seoul' != 'seo'

    def test_rails_signal_fires_for_code_task_not_copy_task(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "Gemfile").write_text('gem "rails"\n', encoding="utf-8")
            (root / "config").mkdir()
            (root / "config" / "routes.rb").write_text("Rails.application.routes.draw {}\n", encoding="utf-8")
            code = rt.route_task("Fix N+1 bug in checkout endpoint", repo_root=root, catalog=self.cat)
            ruby = {i["id"]: i for i in code["use_now"]}["rubypowers"]
            self.assertIn("Gemfile", ruby["repo_signals"])
            self.assertIn("skills/using-rubypowers/SKILL.md", ruby["read"])

            copy = rt.route_task("Write a cold email for founders", repo_root=root, catalog=self.cat)
            copy_ids = {i["id"] for i in copy["use_now"]}
            self.assertIn("marketingskills", copy_ids)
            self.assertNotIn("rubypowers", copy_ids)

    def test_redirects_pins_licenses_and_overlap_warnings(self) -> None:
        plan = rt.route_task(
            "Compare ui-ux-pro-max dashboard design with taste-skill art direction, put Caveman token compression behind OmniRoute, use @e2b/desktop for untrusted code, and apply Karpathy surgical edits",
            repo_root=Path(tempfile.gettempdir()), catalog=self.cat,
        )
        all_items = {i["id"]: i for k in ("use_now", "plan_for_host", "reference") for i in plan[k]}
        self.assertEqual(all_items["ui-ux-pro-max"]["source"], "nextlevelbuilder/ui-ux-pro-max-skill")
        self.assertEqual(all_items["ui-ux-pro-max"]["ref"], "v2.15.0")
        self.assertEqual(all_items["omniroute"]["ref"], "v3.8.55")
        self.assertIn("khumop333-ops/desktop", all_items["e2b"]["also_covers"])
        self.assertIn("NO LICENSE", all_items["karpathy-principles"]["guardrail"])
        joined = "\n".join(plan["warnings"])
        self.assertIn("Compression overlap", joined)
        self.assertIn("Design overlap", joined)

    def test_fetch_local_is_offline_and_remote_enforces_caps_types_and_paths(self) -> None:
        calls: list[list[str]] = []

        def fake_gh(args: list[str]) -> tuple[int, str, str]:
            calls.append(args)
            ep = args[1]
            if "big.md" in ep:
                return 0, json.dumps({"type": "file", "size": 999_999, "encoding": "base64", "content": "", "sha": "b" * 40}), ""
            if "sub" in ep:
                return 0, json.dumps({"type": "submodule", "sha": "c" * 40}), ""
            body = "# skill\nUse fixtures.\n".encode()
            return 0, json.dumps({
                "type": "file", "size": len(body), "encoding": "base64", "sha": "a" * 40,
                "content": base64.b64encode(body).decode(),
            }), ""

        with tempfile.TemporaryDirectory() as td:
            cache = Path(td) / "cache"
            local_sel = rt.Selection(
                id="dr-banner", mode="local", score=4, summary="", fork="me/Dr.-Banner",
                source="local", ref="v0.7.0-local",
                read=["local:upgrades/dr-banner/README.md"],
            )
            loc = rt.fetch_entry(local_sel, local_sel.read, pack_root=PACK, cache_dir=cache, runner=fake_gh)
            self.assertTrue(loc["ok"], loc)
            self.assertEqual(calls, [])  # local reads never hit network

            remote_entry = {
                "id": "demo", "source": "up/demo", "ref": "release/v3.8.55",
                "read": ["skills/a/SKILL.md", "big.md", "sub", "../evil.md", "run.exe"],
            }
            rem = rt.fetch_entry(
                remote_entry, remote_entry["read"] + ["../evil.md", "run.exe"],
                pack_root=PACK, cache_dir=cache, runner=fake_gh, max_file_bytes=4096, max_total_bytes=8192,
            )
            self.assertTrue(rem["ok"])
            self.assertEqual(len(rem["loaded"]), 1)
            saved = Path(rem["loaded"][0]["path"])
            self.assertEqual(saved.read_text(encoding="utf-8"), "# skill\nUse fixtures.\n")
            self.assertIn("release%2Fv3.8.55", calls[0][1])
            self.assertEqual((cache / ".gitignore").read_text(encoding="utf-8"), "*\n")
            self.assertEqual(len(calls), 2)  # big.md + submodule queried; traversal/.exe refused pre-network
            reasons = {s["requested"]: s["reason"] for s in rem["skipped"]}
            self.assertIn("big.md", reasons)
            self.assertIn("sub", reasons)
            self.assertIn("../evil.md", reasons)
            self.assertIn("run.exe", reasons)

    def test_markdown_output_names_stack_and_guardrails(self) -> None:
        plan = rt.route_task("Need SEO audit and ad angles for pricing page", repo_root=PACK.parent, catalog=self.cat)
        md = rt.format_markdown(plan)
        self.assertIn("Stack: now=[marketingskills]", md)
        self.assertIn("NEVER invent prices", md)
        self.assertIn("--fetch marketingskills", md)


if __name__ == "__main__":
    unittest.main()
