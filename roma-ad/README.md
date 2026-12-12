# roma-ad — ROMA 9:16 video ad (roma.africa)

Two vertical cuts (1080×1920, 30 fps) of a video ad for
**[ROMA](https://roma.africa)** — local food, groceries and essentials delivered in
Pretoria Central. Built in Remotion from the **ROMA Brand Identity System** deck and
the live product repo `khumop333-ops/pta-eats`, so every colour, word and number
on screen is traceable to a source.

| File | Cut | Use |
|---|---|---|
| `deliverables/roma-ad-9x16-34s.mp4` | 34 s, six scenes, music bed | hero ad — Reels, TikTok, Shorts, YouTube |
| `deliverables/roma-ad-9x16-20s.mp4` | 20 s, four scenes, no bed | paid social cutdown — feeds, Stories, WhatsApp Status |

---

## Script

| # | Scene | Narration | On screen |
|---|-------|-----------|-----------|
| 1 | Hook | "Hungry? Roma nna. Roma brings home to you." | ROMA mark, brand line, chevron field |
| 2 | What we deliver | "Street food, meals, groceries, everyday essentials." | Hero food photo, ROMA Food / Shopping / Errands |
| 3 | Browse | "Browse the kitchens, search any dish. No app to install." | Live search bar, dish chips, kitchen tiles |
| 4 | Order | "Send your order on WhatsApp, then pay by EFT or cash." | Cart → WhatsApp chat, EFT / cash tiles |
| 5 | The practicals | "Twenty rand delivery. No minimum. Open eight to six, daily." | R20 fee card, days sweep, pre-order note |
| 6 | End card | "Roma. Local favourites, delivered." | QR → roma.africa, mark, hours |

Hook and taglines are lifted from the deck's messaging page ("Hungry? ROMA nna.",
"Bringing home to you."), not invented.

## Brand system (deck p.05)

| Token | Value | Use |
|---|---|---|
| Dark Forest Green | `#1B4D3E` | primary field, cards |
| Sage / Soft Gold | `#A4B494` | accent, pattern, emphasis |
| White | `#FFFFFF` | type, cards |
| Deep Green | `#0F3A2D` | deepest field, QR modules |
| Primary type | **Montserrat** (400–900) | all display + body |
| Accent type | **Playfair Display** (600 / italic) | brand lines |

Graphic language follows the deck's rules: geometric chevron lattice used
selectively with an edge fade, the zig-zag packaging strip as a section divider,
and no paint-stroke or spray effects.

## Verified facts on screen

Every claim is sourced from `pta-eats` — nothing is invented:

| Claim | Source |
|---|---|
| R20 delivery / R15 Magwinya Zone | `src/lib/business.ts` (`DELIVERY_FEE`, `MAGWINYA_ZONE_DELIVERY_FEE`) |
| No minimum order | `src/lib/business.ts` header comment (Oct 2026 decision) |
| 08:00–18:00 daily, pre-order when closed | `OPENING_HOURS_LABEL`, `PREORDER_MESSAGE` |
| Order on WhatsApp, pay EFT or cash | `README.md`, `WhatsAppCheckout`, `CartSheet` |
| "No app to install" | `HeroSection.tsx` deck copy |
| Server-priced total, one kitchen per order | `README.md` security model |
| Logo mark | `public/roma-logo.jpg` (keyed to alpha by `scripts/make-mark.py`) |
| Photography | `public/hero-food.jpg`, `restaurant-1..3.jpg` |

No prices of dishes, customer counts, ratings, testimonials or delivery times are
shown — none are verifiable from the repo.

## How it is built

```
public/
  audio/clip-1..6.wav     narration (one clip per scene)
  audio/music.wav         generated music bed (scripts/make-music.py)
  fonts/*.woff2           Montserrat + Playfair Display (vendored, OFL)
  img/roma-mark.png       logo, keyed to transparency
  img/*.jpg               product photography from pta-eats
src/
  audio.json              measured clip durations + silence (scripts/measure-audio.py)
  timeline.ts             scene schedule derived from the audio, not wall-clock
  theme.ts                deck palette, type, easing, shadows
  pattern.tsx             chevron lattice, zig-zag strip, glows, spotlight
  chrome.tsx              photo treatment, grain, progress rail, scene wrapper
  transitions.tsx         skewed brand wipe, always covers the frame on the cut
  ui.tsx                  Mark, Kicker, RevealLine, FadeUp, Stagger, Chip
  qr-data.ts              QR SVG for https://roma.africa (generated with `qrcode`)
  scenes/*.tsx            the six scenes
```

### Frame-exact narration sync

`generate_speech` clips carry ~0.26 s of leading and ~0.35 s of trailing silence.
The timeline anchors on the **first spoken syllable**, not the file start:

```
voiceStart = audioStart + lead
voiceEnd   = voiceStart + (dur - lead - tail)
```

Scene reveals are then expressed as `b(n) = n - voiceStart`, so a re-record only
needs `python3 scripts/measure-audio.py` — no retiming by hand.

### QR code

`src/qr-data.ts` is generated, not hand-drawn:

```bash
node -e "…qrcode.toString('https://roma.africa', {type:'svg', errorCorrectionLevel:'M'})"
```

It encodes `https://roma.africa` at EC level M. **Always scan-test the end card of
the exported MP4 before publishing** — camera distance, screen brightness and
compression all affect scan rate.

## Render

```bash
npm install
python3 scripts/measure-audio.py     # only if narration changed
python3 scripts/make-music.py        # only if you want a different bed

# Sandbox has no system Chrome. scripts/render.sh extracts the Chromium that
# ships inside @sparticuz/chromium (plus its NSS libs) and renders both cuts:
bash scripts/render.sh
```

In this sandbox a 1080×1920 frame costs ~0.65 s with `--concurrency=2`, so the
34 s master takes about 11 minutes. Two performance notes that matter if you
extend the piece:

- **Never animate `feTurbulence`.** A per-frame SVG grain filter cost ~2.3 s per
  frame and crashed the browser around frame 290. The grain is a tiled noise
  JPEG (`public/img/grain.jpg`) instead — visually identical, ~4× faster.
- **Grade photos with `mix-blend-mode: multiply`**, not per-pixel filters.

## Publishing notes

- **Aspect/format:** 1080×1920 H.264 MP4, 30 fps. Fits Reels, TikTok, Shorts,
  WhatsApp Status and Facebook feed.
- **Whisper-safe margins:** all body copy sits inside a 72 px side safe area and
  clear of the bottom 180 px.
- **Audio:** narration peaks ≈ −10 dBFS, bed sits ≥ 12 dB under it.
- **Currency of claims:** re-check delivery fee / hours against `pta-eats` before
  any paid spend — the ad states a specific R20 fee and 08:00–18:00 window.

## QA

```bash
python3 scripts/qa.py deliverables/roma-ad-9x16-34s.mp4
python3 scripts/qa.py deliverables/roma-ad-9x16-20s.mp4 \
  --ids 1,3,4,6 --pre-roll 14 --gap 5 --outro 45
node scripts/check-qr.mjs deliverables/roma-ad-9x16-34s.mp4 31.5
```

`check-qr.mjs` pulls the end-card frame out of the exported MP4 and runs a real
QR decoder over it at 580/300/200 px, asserting the payload is
`https://roma.africa` — so a broken code can't ship unnoticed.

Gates: H.264/AAC, 1080×1920, 30 fps, duration matches the timeline, audio not
silent (`> -40 dBFS` RMS), not clipping (`< -0.5 dBFS` peak), no gap longer than
1.5 s *between voiced audio* (the designed end-card hold is measured separately
and capped at 3 s). Exits non-zero on failure, so it can sit in CI before a file
is handed to media buying.

## What the repo checks vs what a human must check

| Automated (`scripts/qa.py`) | Needs a person |
|---|---|
| container, codec, resolution, fps | does the QR scan from a real phone screen |
| duration vs narration timeline | does the voice sound right for the brand |
| audio present, level, no dead air | typo/claim review against `pta-eats` |
| build succeeds, TypeScript clean | how it reads at arm's length in-feed |

Nothing in this repo can tell you whether the ad is *good* — only that it is
technically correct and on-brand.
