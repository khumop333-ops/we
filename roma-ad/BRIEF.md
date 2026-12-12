# ROMA — "Bringing Home to You" · :34 social ad

**Deliverable:** 1080×1920 (9:16) H.264 + AAC, 30 fps, 34.0 s
**Cutdown:** `roma-ad-short.mp4` — 20 s, four beats, no music bed
**Product:** [roma.africa](https://roma.africa) — ROMA Delivery, Pretoria Central
**Voice:** brand voice per the identity deck (p.08): practical, accessible,
community-oriented, culturally grounded — not hype.

---

## 1 · Strategy

ROMA's differentiator is not speed or selection; it is **proximity**. The kitchens
and shops a customer already walks past are the ones that deliver, they are
ordered over WhatsApp, and nothing needs installing. The ad therefore sells
*recognition* first (street food, kota, magwinya, pap and wors) and *friction
removal* second (no app, WhatsApp order, EFT or cash, flat R20).

Three constraints shaped every decision:

1. **Mobile-first legibility.** 9:16, one idea per frame, no more than six words
   per headline, all body copy inside a 72 px safe area and clear of the bottom
   180 px (platform UI).
2. **Brand discipline over novelty.** Only the four deck colours, only Montserrat
   and Playfair Display, geometric pattern used at low opacity with an edge fade.
   No third-party brand marks (no WhatsApp logo — a generic chat bubble instead).
3. **No unverifiable claims.** No delivery-time promise, no ratings, no customer
   counts, no discounts. Every number on screen is read out of `pta-eats`.

## 2 · Structure

| Beat | Time | Voice | Visual | Job |
|---|---|---|---|---|
| Hook | 0.0–5.8 | "Hungry? Roma nna. Roma brings home to you." | Mark, brand line, chevron field | Own the brand line, create appetite |
| Deliver | 5.8–11.2 | "Street food, meals, groceries, everyday essentials." | Hero food photograph → three service cards | Show the range in one glance |
| Browse | 11.2–16.4 | "Browse the kitchens, search any dish. No app to install." | Search bar types "Pap and wors", chips, kitchen tiles | Prove the low-friction flow |
| Order | 16.4–21.5 | "Send your order on WhatsApp, then pay by EFT or cash." | Cart → chat thread, EFT / cash tiles | Remove payment doubt |
| Practicals | 21.5–26.5 | "Twenty rand delivery. No minimum. Open eight to six, daily." | R20 card, 08:00→18:00 sweep, pre-order note | Answer "what will it cost me" |
| End card | 26.5–34.0 | "Roma. Local favourites, delivered." | Mark, QR → roma.africa, hours, brand line | Convert: scannable, memorable |

Held 7.5 s on the end card because the QR needs dwell time to be scanned from a
second screen.

## 3 · Craft decisions

- **Cut rhythm is narration-led.** Scene boundaries are derived from the measured
  spoken syllables of each clip, not from a fixed storyboard timing. Reveals are
  expressed as `b(n) = n − voiceStart`, so a re-record re-times itself
  (`scripts/measure-audio.py`) and the words never drift off the picture.
- **Wipes, not cuts.** A sage blade sweeps the frame and is fully covering on the
  cut frame, so no transition exposes a two-scene composite.
- **Photography is graded, not decorated.** Brand green multiplied over the food
  shots keeps the palette locked and stops stock photography from fighting the
  cards.
- **The QR is machine-readable first.** EC level M, 496 px black-on-white, quiet
  zone preserved, one 340 ms scan sweep as a visual cue — then it stops.
- **Music is generated.** `scripts/make-music.py` synthesises the bed (92 BPM,
  Am7–Fmaj7–Cmaj7–G6, marimba figure) from sine maths: licence-free, deterministic,
  and it can be re-tuned without clearing rights.

## 4 · Copy

**On screen:** Hungry? · Roma nna. · Bringing home to you. · WE DELIVER / Directly
from this store. · ROMA Food · ROMA Shopping · ROMA Errands · Find your favourite. ·
NO APP TO INSTALL · Send it on WhatsApp. · Real people, on the other end. ·
Flat R20 delivery. · R15 in the Magwinya Zone · No minimum order · 08:00–18:00
DAILY · Local favourites, delivered. · SCAN TO EXPLORE ROMA · roma.africa ·
Pretoria Central · 08:00–18:00 daily · BRINGING HOME TO YOU

**Narration:** 6 clips, ~28 s of speech, ~6 s of designed silence.

## 5 · Known limits

- **QR scan rate is untested on physical devices.** It decodes in software, but
  the exported end card must be scan-tested on a phone at normal viewing distance
  before paid spend.
- **One locale only.** The read is English with South African usage
  ("nna", "favourite", "rand"); no isiZulu/Sesotho/Sepedi version exists yet.
- **Claims have a shelf life.** The R20 fee, the R15 Magwinya Zone fee and the
  08:00–18:00 window are product state, not permanent brand facts. Re-verify
  against `pta-eats/src/lib/business.ts` before re-running the ad.
- **No live product footage.** The UI beats are designed mocks, not screen
  recordings of the storefront; a screen-capture pass would raise authenticity.
- **Music is a placeholder bed.** Fine for organic and small paid tests; a
  licensed or bespoke track would suit a bigger media buy.
