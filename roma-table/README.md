# roma-table — a 16:9 tabletop film for Roma

Fourth film for [Roma](https://roma.africa), and the first horizontal one in the
set. 1920×1080, 30 fps, 28.8 s, built in Remotion.

Where the first three films were **cut-driven** — plates, shots, dissolves — this
one is a **single continuous camera move** across one tabletop. Nothing cuts. The
camera starts on a cooked plate, travels right across a kota on paper, past a
crate of vegetables, and arrives at a hand lifting a chop off a braai spread.
Then it dims and signs off.

## Where it sits in the set

| | `roma-ad` | `roma-brand` | `roma-quiet` | **`roma-table`** |
|---|---|---|---|---|
| Format | 9:16, 34 s | 9:16, 22.8 s | 1:1, 25.2 s | **16:9, 28.8 s** |
| Structure | six scenes, cut | nine shots, cut | six plates, dissolved | **one move, dissolved** |
| Engine | narration | 100 BPM score | ignores the beat | **90 BPM, acoustic** |
| Ground | deep forest | deep forest | paper | **warm wood** |
| Sound | voice-led | music-led | felted piano | **marimba + nylon guitar** |
| Voice | continuous | two lines | one line | **two lines** |
| Claim load | full detail | none | none | **none** |

The palette here leans on the **warm** end of the brand system — burnt orange
`#C05A2C` and honey gold `#D9A94C` on dark wood — rather than the forest green
the other three use. Same deck tokens, different half of the deck.

## Camera

Three photographic plates were generated on the same dark teak with the same
low left-raking light, then joined into **one 5422×768 strip** so the camera has
something continuous to travel along. The joins are feathered and softened with
a dark line so they read as plank joints rather than seams.

The move is defined as five sections with explicit start and end positions.
Each one accelerates out of a hold, travels, and lands hard — then *holds*, so
type can settle on a stationary frame instead of sliding under the words:

| section | frames | travel | lands at | content centre |
|---|---|---|---|---|
| i. cooked | 0–180 | 34% | 61 | braai spread |
| ii. kitchens | 180–372 | 56% | 288 | kota on paper |
| iii. shops | 372–564 | 56% | 480 | produce crate |
| iv. table | 564–756 | 56% | 672 | hand + chops |
| v. sign-off | 756–864 | 100% | — | same, 4% push |

A small hand-held drift (3 px, 0.2°) runs underneath the whole move on a period
that deliberately does not match the bar. Without it a slider move reads as a
render rather than a camera.

**Each hand-off is a 20-frame dissolve, not a hard slide.** The viewport at
1920×1080 covers ~1365 source px, and the gaps between plank joints are about
the same — so wherever the camera rests, at least one join is inside the frame.
A hard slide turns that join into a visible doubled edge (the crate appears
twice mid-shot); a short dissolve reads as time passing instead.

## Score

`scripts/make-score.py` synthesises the bed: marimba arpeggio and nylon-string
guitar at **90 BPM**, which is exactly 20 frames per beat and 80 per bar, so
every camera landing is on a bar line.

Harmony is D6/9 → Bm7 → Gmaj7 → D, with a shaker on the off-beats — a pulse, but
no drum kit. A one-pole low-pass at 5.2 kHz and a convolution reverb keep it
from sounding like an advert; the first pass came out at a 6.6 kHz centroid,
which was bright enough to read as a jingle, and had to be tamed.

## Sound mix

| element | placement | speaks at | text lands at |
|---|---|---|---|
| score | whole film, −24.6 dBFS RMS on the mixed master | — | — |
| "Everything on this table started somewhere else." | frame 69 | 2.31 s | 2.4 s |
| "All that's left is to sit down." | frame 636 | 20.65 s | 21.2 s |

Getting the second line right took a retime. The type lands at 21.2 s (the
camera settles at 22.4 s, so the words are already in place when it stops), but
the voice was originally placed at 19.2 s — two seconds early, so it spoke
before there was anything on screen to attach to. Both lines are now scheduled
so the narration arrives *with* the words.

Two lines only. The score carries everything else, which is what keeps this cut
from sounding like the narrated first film.

## QA

`python3 scripts/qa.py out/roma-table.mp4`

- 1920×1080, 30 fps, duration within 1 s of 28.8 s
- H.264 + AAC
- audio present, RMS −21.8 dBFS, peak below −0.5 dBFS
- both voice lines located by **normalised cross-correlation** against their own
  wav, and required within 250 ms of their scheduled frames. Loudness thresholds
  do not work on this film: the marimba and guitar sit within a couple of dB of
  the voice, so an energy detector fires on the score instead of the narration —
  that was the first version of this check, and it passed a film whose narration
  was two seconds out of sync.
- luma sampled at seven points through the film — the picture never goes black,
  which is what would happen if a camera position ran off the strip
- score still ringing through the sign-off

## Known limits

- **Sixteen-by-nine is the one format the set did not have, and it costs
  reach.** Instagram and TikTok run vertical, so this needs either a paid feed
  placement or a reversioned vertical edit. It cannot simply be cropped: the
  strip gives a 9:16 viewport only 432 source px of width, which cuts the food
  in half. A vertical version would need a new plate set shot taller, not a crop
  of this one.
- **The plates are generated, not photographed.** They are consistent with each
  other and brand-safe — no third-party packaging appears in frame, and the one
  image that had a branded bottle in it was regenerated — but they are not real
  Roma kitchens. Swap in real photography before spending money behind it.
- The one hand in frame is a stock-plausible image, not a Roma customer.
- **The table is a composite of four photographs, not one table.** The joins are
  feathered and disguised as plank joints, and the hand-offs are dissolves, but
  a close look at the wood grain will still find them. A single wide tabletop
  photograph would remove the problem entirely and is the right upgrade.
- No price, fee, minimum, hours or numeric claim appears anywhere in this film,
  matching ads #2 and #3.
- No CTA device, deliberately: the end card is the mark, the word, the rule and
  the domain. There is no button, because there is nothing to tap in a feed.

## Render

```bash
npm install
bash scripts/render.sh
```

`render.sh` expects `/tmp/chromium` and `/tmp/al2023/lib`; both are rebuilt from
`@sparticuz/chromium` when the sandbox is fresh, since they do not persist.

Composition id: **`RomaTable`**.
