# roma-quiet — ROMA quiet spot (1:1)

A **25-second, square, near-silent brand spot** for [ROMA](https://roma.africa).

The third cut in the set, and the one that goes the other way. `roma-ad` explains,
`roma-brand` performs. This one **waits**. No narrator, no beat drops, no hard cuts,
no numbers — six printed plates dissolving into each other over a felted piano,
with a single spoken line arriving at 21 seconds.

Render: `deliverables/roma-quiet-1x1-25s.mp4`

---

## The three cuts, side by side

| | `roma-ad` | `roma-brand` | `roma-quiet` (this) |
|---|---|---|---|
| Format | 9:16 | 9:16 | **1:1 square** |
| Length | 34 s (+20 s cut) | 22.8 s | **25.2 s** |
| Structure | narration-led, six scenes | cut to a 100 BPM grid | **ignores the beat — dissolves** |
| Ground | green field | deep-green photos | **paper** |
| Type | DM Sans / Playfair | Montserrat 900 | **Playfair, large and quiet** |
| Motion | cards, transitions, wipes | hard cuts, punch-ins | **8-frame-ish drifts, 0.8 s dissolves** |
| Sound | music bed + continuous VO | synth score, 2 lines | **felted piano + 1 line at 21 s** |
| Claims | R20, hours, minimum, EFT | none | **none** |

If the brand film is a poster slamming onto a wall, this is a card left on a table.

## Structure — six plates

| Plate | Time | Content |
|---|---|---|
| i. Roma | 0.0–4.2 | mark, *Bringing home to you.*, drawn rule, one line of set copy |
| ii. Kitchens | 4.2–8.4 | framed photo, *The kitchens on your street.* |
| iii. Shops | 8.4–12.6 | mirrored layout, *The shops you know.* |
| iv. Delivery | 12.6–16.8 | full-bleed, reversed type: *Someone knocks. It's your food.* |
| v. Services | 16.8–21.0 | a printed list — rules and type, no cards, no icons |
| vi. Roma | 21.0–25.2 | colophon: mark, line, `ROMA.AFRICA`; the only spoken words land here |

Plates alternate left/right so the sequence reads as a printed spread rather
than a slideshow, and plate iv is the single full-bleed moment — used once, so
it still lands.

## Sound

`scripts/make-piano.py` synthesises the bed: **76 BPM in 3/4**, Dm9–Bbmaj7–Fmaj9–Am7,
a felted upright with two-stage decay and detuned strings, a wooden block tick on
beat one, faint room tone and a cheap four-tap reverb. No kick, no shaker, no synth
stabs — nothing electronic, which is what separates it from the brand film.

The **only spoken line** ("Roma. Bringing home to you.") is placed at frame 676,
under the sign-off, after fourteen seconds of nothing but piano and type. That
silence is the creative decision; `scripts/qa.py` asserts the vocal really does
land in the final third rather than drifting early.

## Copy

From the deck: *Bringing home to you.* / ROMA Food · Shopping · Errands and their
service lines / *Pretoria Central*.

Written for this cut: *The kitchens on your street. · The shops you know. ·
Someone knocks. It's your food. · Three ways we can help. · Ordered online.
Confirmed on WhatsApp.*

**Nothing commercial appears:** no delivery fee, no minimum, no hours, no dish
prices. Deliberate — this is a brand piece.

## Verification

```bash
python3 scripts/qa.py out/roma-quiet.mp4
```

```
PASS  1320x1320 (1:1) · 30 fps · H.264 / AAC
PASS  duration matches timeline — 25.22s vs 25.20s expected
PASS  audio not silent — RMS -27.3 dBFS
PASS  mix stays restrained — RMS -27.3 dBFS (quiet by design)
PASS  spoken line present — first vocal at 21.3s
PASS  vocal lands in the final third — 21.3s of 25.2s
PASS  no level spikes — peak -3.9 dBFS
PASS  piano rings through the sign-off — last-second RMS -21.9 dBFS
```

The loudness checks are inverted on purpose: a quiet spot fails if it is *too*
loud, and passes only if the voice arrives where it was written to.

## Known limits

- **A square ad on a vertical feed loses screen height.** 1:1 works on Facebook,
  LinkedIn, X and display; it is not the best shape for Reels or TikTok — use
  `roma-brand` or `roma-ad` there.
- **The mix is −27 dBFS RMS**, well below platform targets. That is a creative
  choice, but any platform that normalises hard will pull it up and flatten the
  dynamics. If you need a loudness-normalised version (e.g. −16 LUFS), say so —
  it is one flag.
- **Photography is limited.** The four stills are shared with `roma-brand`; two
  plates reuse them at different crops. A real shoot would lift this cut a lot.
- **No CTA beyond the domain.** Square placements often need a button; if the
  media plan wants one, it needs designing rather than bolting on.
