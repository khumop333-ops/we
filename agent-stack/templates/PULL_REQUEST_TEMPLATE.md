<!-- Copy to .github/PULL_REQUEST_TEMPLATE.md in target repos (or .github/pull_request_template.md). -->

## What & why

<!-- User-visible change, linked Linear/GitHub issue, and the problem solved. -->

## Scope & non-goals

- Base / branch:
- In scope:
- Explicitly out of scope / shortcuts approved by user:

## Verification (goal-bound)

| Check | Command | Result | Evidence |
|---|---|---|---|
| Unit / integration | `...` | PASS / FAIL / NOT RUN | |
| Typecheck / lint / format | `...` | PASS / FAIL / NOT RUN | |
| UI / responsive / creative QA | viewports or `QA_REPORT.md` | PASS / FAIL / NOT RUN | |
| Security / RLS / sandbox | project-specific test | PASS / FAIL / NOT RUN | |

- **Commit / worktree SHA:**
- **PR receipt:** attach `pr_receipt` Markdown/JSON (`PASS` / `FAIL` / `INCOMPLETE`) or state why N/A.
- **Unproven boundaries:** <!-- e.g. cross-OS fonts, live ad-network trafficking, real payment/email send, load test -->

## Hygiene, data & licensing

- [ ] No secrets, `.env` values, tokens, or client-confidential data in code, fixtures, logs, or manifests.
- [ ] No conflict markers or leftover debug statements; placeholders resolved or called out.
- [ ] Copy/prices/offers/claims come from approved source data; legal/age disclaimers preserved.
- [ ] New/changed assets & fonts are cleared for use/redistribution with required credits.
- [ ] License terms checked (AGPL network-service duties, code-only licenses, rebranding/trademarks, unlicensed references not copied verbatim).
- [ ] External content treated as untrusted data; no new third-party MCP/script added without review.

## Rollback & follow-ups

- Rollback / revert plan:
- Follow-up issues (Linear / GitHub):
