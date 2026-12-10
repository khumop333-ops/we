# roma-reel — Roma marketing film

9:16 (1080×1920, 30 fps) narrated marketing explainer for
[Roma — local food delivery in Pretoria Central](https://roma.africa),
built in the same editorial Remotion system as `editorial-reel` and
`mzansi-reel`.

## Content

Six scenes, ~35 s total, voice-00 narration:

1. **Title** — brand + "Local favourites, delivered."
2. **Browse** — search bar, neighbourhood tiles, dish chips
3. **Order** — cart → WhatsApp send, EFT / cash on delivery
4. **Pay** — locked receipt total, R20 / R15 Magwinya / no minimum
5. **Hours** — 08:00–18:00 daily timeline + pre-order card
6. **Close** — roma.africa CTA

Brand system from `pta-eats/src/index.css`: warm cream paper, deep green
`#2d5340`, burnt-orange primary `#be5028`, honey gold `#d1a347`;
Playfair Display + DM Sans (vendored woff2) + IBM Plex Mono.

## Render

```bash
npm install
npx remotion render src/index.ts RomaReel out/roma-reel.mp4 \
  --browser-executable=/path/to/chromium --gl=swangle --concurrency=2
```

Narration WAVs live in `public/audio/` (voice-00); `src/durations.json`
holds their measured lengths and drives the timeline, captions and camera.
