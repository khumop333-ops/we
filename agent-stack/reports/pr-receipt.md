## PR verification receipt

**Verdict:** `PASS` · **Commit:** `1a6d9d1aea70` · **Branch:** `arena/da50cbf6-we`

| Field | Value |
|---|---|
| Generated (UTC) | `2026-12-10T10:27:36+00:00` |
| Diff scope | `working-tree vs 1a6d9d1aea7022ee76a4806537c09d62da62566d + untracked` |
| Merge base | `1a6d9d1aea70` |
| Worktree clean | `no` |
| Files changed | `111` (+29685 / -124) |
| Receipt SHA-256 | `d3d9373d9bafa442bc1177a16ecc68e09502255c6f345ab284e2741dbb6a5736` |

### Checks run

| Check | Guard | Result | Exit | Time |
|---|---|---|---:|---:|
| `agent-stack-tests` | ALLOW | **PASS** | 0 | 549 ms |
| `pack-validate` | ALLOW | **PASS** | 0 | 62 ms |
| `agent-stack-ruff-bugs` | ALLOW | **PASS** | 0 | 8 ms |
| `route-task-smoke` | ALLOW | **PASS** | 0 | 173 ms |
| `dr-banner-pytest` | ALLOW | **PASS** | 0 | 4149 ms |
| `dr-banner-ruff` | ALLOW | **PASS** | 0 | 17 ms |
| `dr-banner-mypy` | ALLOW | **PASS** | 0 | 178 ms |

<details><summary>Output tail — agent-stack-tests</summary>

```text
[stderr]
....................................
----------------------------------------------------------------------
Ran 36 tests in 0.461s

OK
```
</details>

<details><summary>Output tail — pack-validate</summary>

```text
agent-stack pack: 109 files, 21 JSON/TOML parsed, 34 relative links checked, locked-files check=off -> PASS
```
</details>

<details><summary>Output tail — agent-stack-ruff-bugs</summary>

```text
All checks passed!
```
</details>

<details><summary>Output tail — route-task-smoke</summary>

```text
 redirect to https://gitscore.cc). Use ONLY repaired agent-stack/upgrades/dr-banner/repo; visual/legal/network-spec review still required.",
      "license": "MIT"
    },
    {
      "id": "marketingskills",
      "mode": "rules",
      "score": 8,
      "summary": "53 MIT growth skills: positioning, CRO, copy, SEO/AI-SEO/schema, ads, lifecycle, pricing, launches.",
      "fork": "khumop333-ops/marketingskills",
      "also_covers": [],
      "source": "coreyhaines31/marketingskills",
      "ref": "e3c5fbbd53ff1d45fd9e868025a78f23064383e3",
      "matched": [
        "landing page copy",
        "json-ld"
      ],
      "repo_signals": [],
      "read": [
        "skills/product-marketing/SKILL.md",
        "skills/cro/SKILL.md",
        "skills/copywriting/SKILL.md",
        "skills/schema/SKILL.md"
      ],
      "needs": [
        "Fork is -17 behind upstream v2.14.53 (FF blocked by integration 403); reading upstream SHA above is read-only",
        "Optional ad/CRM/analytics tools need own credentials"
      ],
      "guardrail": "NEVER invent prices, discounts, customer counts, testimonials, or regulated-product claims; drafts/messages wait for user approval.",
      "license": "MIT"
    }
  ],
  "plan_for_host": [],
  "reference": [],
  "native_first": [
    {
      "id": "linear",
      "use": "Arena native linear connector (list/get IDs first)",
      "avoid": "Extra Linear MCP proxy inside Arena",
      "matched": [
        "linear"
      ]
    }
  ],
  "warnings": [],
  "stack_line": "Stack: now=[dr-banner, marketingskills] host-plan=[-] ref=[-] native=[linear]"
}
```
</details>

<details><summary>Output tail — dr-banner-pytest</summary>

```text
....................................................                     [100%]
52 passed in 3.88s
```
</details>

<details><summary>Output tail — dr-banner-ruff</summary>

```text
All checks passed!
45 files already formatted
```
</details>

<details><summary>Output tail — dr-banner-mypy</summary>

```text
Success: no issues found in 37 source files
```
</details>

### Diff hygiene

| Severity | Rule | Location | Detail |
|---|---|---|---|
| INFO | `debug-leftover` | `agent-stack/scripts/pr_receipt.py:99` | debug statement in non-test code |

### Changed paths

| Status | Path |
|---|---|
| `D` | `BUILD_PLAN.md` |
| `A (untracked)` | `AGENTS.md` |
| `A (untracked)` | `agent-stack/.gitignore` |
| `A (untracked)` | `agent-stack/AGENTS.md` |
| `A (untracked)` | `agent-stack/FORKS_AUDIT.md` |
| `A (untracked)` | `agent-stack/README.md` |
| `A (untracked)` | `agent-stack/mcp/README.md` |
| `A (untracked)` | `agent-stack/mcp/claude-code.mcp.json` |
| `A (untracked)` | `agent-stack/mcp/codex.mcp.toml` |
| `A (untracked)` | `agent-stack/mcp/cursor.mcp.json` |
| `A (untracked)` | `agent-stack/mcp/openhands.mcp.json` |
| `A (untracked)` | `agent-stack/mcp/starnet.connectors.md` |
| `A (untracked)` | `agent-stack/reports/dr-banner-publish-plan.json` |
| `A (untracked)` | `agent-stack/reports/forks.json` |
| `A (untracked)` | `agent-stack/reports/forks.md` |
| `A (untracked)` | `agent-stack/reports/pr-receipt.json` |
| `A (untracked)` | `agent-stack/reports/pr-receipt.md` |
| `A (untracked)` | `agent-stack/reports/remote-status.json` |
| `A (untracked)` | `agent-stack/reports/remote-status.md` |
| `A (untracked)` | `agent-stack/scripts/cmd_guard.py` |
| `A (untracked)` | `agent-stack/scripts/fork_audit.py` |
| `A (untracked)` | `agent-stack/scripts/pr_receipt.py` |
| `A (untracked)` | `agent-stack/scripts/publish_dr_banner.py` |
| `A (untracked)` | `agent-stack/scripts/route_task.py` |
| `A (untracked)` | `agent-stack/scripts/validate_pack.py` |
| `A (untracked)` | `agent-stack/skill-triggers.json` |
| `A (untracked)` | `agent-stack/stack-rules.json` |
| `A (untracked)` | `agent-stack/templates/AGENTS.router.md` |
| `A (untracked)` | `agent-stack/templates/PULL_REQUEST_TEMPLATE.md` |
| `A (untracked)` | `agent-stack/tests/agent_stack_support.py` |
| `A (untracked)` | `agent-stack/tests/test_cmd_guard.py` |
| `A (untracked)` | `agent-stack/tests/test_fork_audit.py` |
| `A (untracked)` | `agent-stack/tests/test_pr_receipt.py` |
| `A (untracked)` | `agent-stack/tests/test_publish_dr_banner.py` |
| `A (untracked)` | `agent-stack/tests/test_route_task.py` |
| `A (untracked)` | `agent-stack/tests/test_validate_pack.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/README.md` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/UPGRADE_PR.md` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/dr-banner-v0.7.0.patch` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/.github/workflows/ci.yml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/.gitignore` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/CONTRIBUTING.md` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/LICENSE` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/README.md` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/SECURITY.md` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/assets/banner.png` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/assets/brand_kits/example-client.toml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/config/plugins.toml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/config/presets.toml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/contracts/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/contracts/errors.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/contracts/plugin_contract.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/contracts/render_contract.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/core/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/core/context.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/core/host.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/core/loader.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/core/registry.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/examples/brief.example.json` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/examples/offers.example.csv` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_brandkit/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_brandkit/manifest.toml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_brandkit/plugin.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_copygen/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_copygen/manifest.toml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_copygen/plugin.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_exporter/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_exporter/manifest.toml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_exporter/plugin.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_styler/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_styler/manifest.toml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/extensions/ad_creative_styler/plugin.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/handlers/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/handlers/copy_handler.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/handlers/render_handler.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/index.html` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/models/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/models/brand_kit.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/models/brief.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/pyproject.toml` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/services/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/services/asset_store.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/services/canvas_composer.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/services/qa.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/services/render_pipeline.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/services/variant_planner.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/tests/conftest.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/tests/test_color_and_textfit.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/tests/test_config_and_manifests.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/tests/test_pipeline_and_qa.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/tests/test_sandbox_and_loader.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/utils/__init__.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/utils/color.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/utils/config_loader.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/utils/logging_setup.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/utils/manifest_io.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/utils/text_fit.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/repo/utils/timer.py` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/all-QA_REPORT.md` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/all-manifest.json` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/feed-square_1080x1080_vA_f2ad20f93f9d.png` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/gdn-QA_REPORT.md` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/gdn-manifest.json` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/leaderboard_728x90_vA_46c38af7f998.png` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/link-landscape_1200x628_vA_cf2ff39fb458.png` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/medium-rectangle_300x250_vA_0ea3f374ee8a.webp` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/medium-rectangle_300x250_vA_682f1fd1b092.png` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/single-image-16x9_1600x900_vA_91fc0ff4e856.png` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/story-vertical_1080x1920_vA_99399f35b7a2.png` |
| `A (untracked)` | `agent-stack/upgrades/dr-banner/samples/wide-skyscraper_160x600_vA_c03a0073c814.png` |

### Verification boundaries (what this receipt does not prove)

- Dev tools ran from /tmp/dr-banner-venv (Python 3.11, Pillow 13.0.0, Pydantic 2.14.4, pytest 9.2.0, ruff 0.17.6, mypy 2.4.1).
- Per user decision (2026-12-10): removed old site build-plan file locally (recoverable via git show 1a6d9d1:BUILD_PLAN.md), stripped its locks from agent-stack/, made validate_pack locking opt-in (--base + --lock-file), and added root /AGENTS.md; root README.md kept as '# we'.
- route_task.py live end-to-end --fetch verified against GitHub Contents API (marketingskills 8 SKILL.md files 110,281 B + taste-skill 30,970 B + local Dr.-Banner docs 16,376 B, 0 clones).
- Approved remote sync (marketingskills, starnet) & Dr.-Banner fork update attempted/planned: writes blocked at backup POST /git/refs by 403 Resource not accessible by integration; live SHAs verified unchanged; see agent-stack/reports/remote-status.md.
- Dr.-Banner publish_dr_banner tested against in-memory Git Data fake + live read-only dry-run (57 upserts / 0 deletes / 3 unchanged); live Git Data write path not executed due to integration contents:write scope.
- No real-browser/multi-viewport check, Docker/Safe Cell run, paid external API call, or cross-OS font byte-identity run was executed.
- No real-browser / multi-viewport UI check was declared in this run.
- Single-agent evidence run: no independent second-model review was executed unless listed above.
- No database RLS / authorization probe was declared.
- Includes untracked (never-staged) files in worktree scope: stage/commit before merge so the PR diff matches.

<sub>Generated by `agent-stack/scripts/pr_receipt.py`; bound to the commit SHA and command list above. Re-run after any new commit.</sub>
