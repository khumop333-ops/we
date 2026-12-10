# Creative QA report

Host: `v0.7.0` · Seed: `6767` · Rendered: **12** · QA pass: **12** · QA fail: **0** · Brief errors: **0** · Warnings: **12**

| Offer | Var | Slot | Size | Format | Bytes | QA | Min contrast | Findings |
|---|---|---|---|---|---:|---|---:|---|
| acme-tuneup-json | A | medium-rectangle | 300×250 | webp | 8,564 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#424A47', '#FFFFFF'] |
| acme-tuneup-json | A | large-rectangle | 336×280 | webp | 10,244 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#424A47', '#FFFFFF'] |
| acme-tuneup-json | A | leaderboard | 728×90 | webp | 9,116 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#FFFFFF'] |
| acme-tuneup-json | A | billboard | 970×250 | webp | 10,894 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#FFFFFF'] |
| acme-tuneup-json | A | wide-skyscraper | 160×600 | webp | 10,344 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#424A47', '#FFFFFF'] |
| acme-tuneup-json | A | half-page | 300×600 | webp | 11,316 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#424A47', '#FFFFFF'] |
| acme-tuneup-json | B | medium-rectangle | 300×250 | webp | 8,772 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#424A47', '#FFFFFF'] |
| acme-tuneup-json | B | large-rectangle | 336×280 | webp | 10,542 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#424A47', '#FFFFFF'] |
| acme-tuneup-json | B | leaderboard | 728×90 | webp | 8,748 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#FFFFFF'] |
| acme-tuneup-json | B | billboard | 970×250 | webp | 11,886 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#FFFFFF'] |
| acme-tuneup-json | B | wide-skyscraper | 160×600 | webp | 10,746 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#424A47', '#FFFFFF'] |
| acme-tuneup-json | B | half-page | 300×600 | webp | 12,350 | PASS | 5.02:1 | brand-lock: neutral legibility colors used outside brand palette: ['#424A47', '#FFFFFF'] |

## What QA checks

- WCAG 2.1 contrast per text element against its solid fill (4.5:1 body/legal, >=3.0:1 large display/CTA, brand `min_contrast` respected).
- Text fit inside each allocated box (auto-wrap + shrink to min size; any residual overflow/truncation fails QA).
- No supplied copy block silently dropped; no overlapping text boxes; all copy inside safe area (including Story top/bottom UI clear zones).
- Non-blank canvas check, brand palette lock report (neutral legibility overrides disclosed), and placement file-weight cap (Google Display <= 150 KiB).
- Font fallback disclosure: requested vs resolved font (`asset`, `system`, or `pillow-builtin`).
