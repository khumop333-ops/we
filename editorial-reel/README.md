# The Editorial Reel — 2D motion graphics in Remotion

A 9:16 vertical motion-graphics film in a clean editorial style: warm textured
cream paper, deep charcoal ink, muted terracotta accents, tactile UI cards,
data visualizations, and a camera that pans/zooms across a tall paper layout
with crisp, mechanical easing.

## Why Remotion (React) for this?

| Tool | Fit for this brief |
| --- | --- |
| **Remotion (chosen)** | Frame-exact React/CSS rendering: real DOM box-shadows for tactile cards, webfonts (Fraunces / Inter / IBM Plex Mono), programmatic camera keyframes with custom bézier easing, captions derived from measured audio durations, deterministic MP4 export. Version-controllable, data-driven, infinitely re-renderable. |
| After Effects + scripts | Great for hand-keyframed work, but timeline is opaque to code: no programmatic audio analysis, hard to iterate on data viz, binary project files. |
| Lottie | Export-only format from AE/Illustrator — no runtime logic for camera math or audio-synced captions. |
| Manim | Mathematical/programmatic scenes, but a Python math aesthetic — hard to get tactile paper UI, soft CSS shadows, editorial typography. |

## Pipeline

```
narration WAVs ──► measure durations ──► src/durations.json
                                          │
                                          ▼
                              timeline.ts (frame-exact schedule)
                              ├─ scene start/end windows
                              ├─ camera keyframes (MECH bézier)
                              └─ caption word timings
                                          │
                                          ▼
   scenes (React) + paper texture + fonts ──► Remotion render ──► out/reel.mp4
```

- **Audio sync**: six narration clips were synthesized, then their WAV headers
  were parsed to get exact durations (`scripts`-style one-liner →
  `src/durations.json`). Every caption word, camera move, and scene window is
  derived from those numbers — captions can't drift.
- **Camera**: `src/timeline.ts` builds keyframes (position + scale per scene).
  Holds use a slow linear push (drift); travels use `Easing.bezier(0.85, 0, 0.15, 1)`
  — sharp acceleration, hard stop, no bounce: the "mechanical" feel.
- **Paper**: generated fiber-scan texture (multiply) + `feTurbulence` grain +
  vignette, screen-fixed so print content glides over a stable sheet.
- **Scenes**: `src/scenes/*` — title, checklist, exploded pie, dot sort,
  slider + timer ring, closing card. Each receives a local time `t` and
  clamps its own animations.

## Run it

```bash
npm install
npx remotion studio                                  # live preview
npx remotion render src/index.ts EditorialReel out/reel.mp4 \
  --browser-executable=/path/to/chromium --gl=swangle
```

In this sandbox there is no system Chrome, so the render uses the Chromium
binary shipped inside `@sparticuz/chromium` (extracted to `/tmp/chromium`,
with its bundled NSS libs on `LD_LIBRARY_PATH`) via a `--no-sandbox` wrapper.

## Layout

```
editorial-reel/
├── public/
│   ├── audio/clip-1..6.wav      # narration
│   ├── fonts/*.woff2            # Fraunces, Inter, IBM Plex Mono
│   └── paper.jpg                # generated paper texture
└── src/
    ├── timeline.ts              # schedule + camera keyframes
    ├── camera.tsx               # pan/zoom wrapper
    ├── captions.tsx             # word-timed subtitle pill
    ├── paper.tsx                # texture / grain / vignette
    ├── ui.tsx                   # header, card, watermark, stat strip
    └── scenes/                  # the six scenes
```
