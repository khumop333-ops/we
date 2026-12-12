# roma-brand — ROMA kinetic brand film

A **22.8-second, music-led 9:16 brand film** for [ROMA](https://roma.africa).
This is the counterpart to `../roma-ad/`: that cut is a narrated explainer that
answers *"what does it cost and how does it work"*. This one answers nothing —
it exists to make people feel something about the name. No price, no delivery
fee, no hours, no UI.

Render: `deliverables/roma-brand-9x16-23s.mp4`

---

## The difference in one table

| | `roma-ad` (explainer) | `roma-brand` (this) |
|---|---|---|
| Job | convert — explain cost, flow, hours | awareness — make the name land |
| Structure | narration-led; scenes sized to the voice | music-led; cuts locked to a 100 BPM grid |
| Look | cream paper, cards, soft shadows | full-bleed photography, hard cuts, type over image |
| Type | Playfair headline + DM Sans body | Montserrat 900, Playfair italic accents |
| Voice | continuous VO through six scenes | two lines only — the hook and the sign-off |
| Claims on screen | R20 fee, hours, minimum, payment | none: mark, line, domain |
| Music | generated bed under narration | generated score *is* the edit |

Same brand system, opposite temperature.

## Beat-locked structure

Score: 100 BPM, 4/4 → **beat = 0.6 s = 18 frames**, **bar = 2.4 s = 72 frames**,
9 bars + 1.2 s ring-out = 684 frames.

| Bar | Time | Shot | Content |
|---|---|---|---|
| 1 | 0.0–2.4 | Open | mark lands on the downbeat, *ROMA · Bringing home to you.* |
| 2 | 2.4–4.8 | Street | braai + vertical "PRETORIA CENTRAL"; *YOUR STREET. YOUR SHOPS. YOUR FOOD.* |
| 3 | 4.8–7.2 | Food | kota → magwinya → produce, one cut per beat; VO: "Your street. Your shops. Your food." |
| 4 | 7.2–9.6 | Shops | three neighbourhood nodes connect; *The shops you know.* |
| 5 | 9.6–12.0 | Home | *Brought home. / Wherever, whenever.* |
| 6 | 12.0–14.4 | Hungry | beat frame pulses; *Hungry? Roma nna.* |
| 7 | 14.4–16.8 | Rapid | three one-beat cuts: FOOD / GROCERIES / ESSENTIALS |
| 8 | 16.8–19.2 | Services | ROMA Food · Shopping · Errands + deck line |
| 9 | 19.2–22.8 | Brand | mark, *Bringing home to you.*, `roma.africa`, ring-out |

Every shot boundary is asserted to sit on the beat grid at build time
(`src/timeline.ts`) — a mistyped cut fails the render rather than drifting off
the music.

## Copy — all from the deck, nothing invented

On screen: *Bringing home to you. · Pretoria Central · YOUR STREET. YOUR SHOPS.
YOUR FOOD. · KOTA · MAGWINYA · MARKET FRESH · The shops you know. · Local
kitchens. Local shops. One delivery. · Brought home. · Wherever, whenever. ·
Hungry? · Roma nna. · FOOD · GROCERIES · ESSENTIALS · One philosophy. Practical
services. · ROMA Food · ROMA Shopping · ROMA Errands · It starts with a few. It
grows when we all play our part. · roma.africa*

Sources: `p.08` messaging page (Hungry? ROMA nna. / Bringing home to you. / It
starts with a few…), `p.07` philosophy line, `p.09` service names, and the
brand posters ("Convenience. Wherever, whenever!", "Discover local businesses").

**Deliberately absent:** delivery fee, minimum order, opening hours, payment
methods, dish prices, delivery-time promises. That is the brief for this cut.

## Score

`scripts/make-score.py` synthesises it: Am–F–C–G, four-on-the-floor kick,
off-beat chord stabs, a pentatonic pluck hook in the 500 Hz–2 kHz band (phone
speakers can't reproduce the sub), 16th shaker, riser into bar 9, then a tonic
ring-out through the end card. Sine maths only — licence-free and deterministic.

Two things measured rather than assumed: the groove has **no silent holes**
(16th-note RMS never drops below −31 dBFS), and the arrangement is not
bass-heavy (39% below 200 Hz, 11% in 600 Hz–2 kHz for the hook).

## Imagery

Four photographs generated for this film (`public/img/`), plus the site's own
photography from `pta-eats`. All prompts specify **objects only**: the deck's
graphic language forbids stereotypical imagery, so no people appear.

> The generated stills are AI images of South African food. They are not
> photographs of specific vendors, and nothing in the film implies that.

## Verification

```bash
python3 scripts/qa.py out/roma-brand.mp4
```

| Check | Result |
|---|---|
| H.264 / AAC, 1080×1920, 30 fps | PASS |
| duration matches the 9-bar grid (22.80 s) | PASS |
| audio not silent / not clipping | −17.1 / −2.2 dBFS |
| **music aligned to picture** (cross-correlation vs source score) | **+0 ms** |
| **score rings through the end card** | −30.8 dBFS |
| shot boundaries on the beat grid | asserted at build time |

## Known limits

- **No message beyond the name.** By design, but it means this film can't
  convert on its own — pair it with the explainer or a landing page.
- **"Wherever, whenever"** is brand copy from the poster, not a service promise;
  ROMA does not currently deliver at all hours (see `roma-ad` for real hours).
  If legal is strict, cut the line — it is one anim value.
- **Neighbourhood names** (Sunnyside, Arcadia, Pretoria Central) illustrate
  *proximity*, not a published delivery-zone list.
- **Generated stills** may not match a specific kitchen's actual food.
- **Music is synthesised**, not composed. Good for organic; a licensed track
  would suit a larger buy.
