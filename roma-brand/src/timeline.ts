import {FPS} from './theme';

/**
 * Beat grid. The score (scripts/make-score.py) is 100 BPM, so the edit is
 * locked to it rather than to narration:
 *
 *   beat = 0.60 s = 18 frames @ 30 fps
 *   bar  = 2.40 s = 72 frames
 *
 * Change BPM here and in make-score.py together, or the picture drifts off
 * the music.
 */
export const BPM = 100;
export const BEAT = Math.round((60 / BPM) * FPS); // 18
export const BAR = BEAT * 4; // 72
export const BARS = 9;
export const TAIL = 36; // 1.2 s ring-out on the last chord
export const TOTAL_FRAMES = BARS * BAR + TAIL; // 684 = 22.8 s

export type Shot = {
  id: string;
  from: number;
  to: number;
  /** narration/voice clip that plays under this shot, if any */
  voice?: string;
};

/** One shot per bar. Cuts land exactly on the downbeat. */
export const SHOTS: Shot[] = [
  {id: 'open', from: BAR * 0, to: BAR * 1},
  {id: 'street', from: BAR * 1, to: BAR * 2},
  {id: 'food', from: BAR * 2, to: BAR * 3, voice: 'clip-1'},
  {id: 'shops', from: BAR * 3, to: BAR * 4},
  {id: 'home', from: BAR * 4, to: BAR * 5},
  {id: 'hungry', from: BAR * 5, to: BAR * 6},
  {id: 'rapid', from: BAR * 6, to: BAR * 7},
  {id: 'services', from: BAR * 7, to: BAR * 8},
  {id: 'brand', from: BAR * 8, to: TOTAL_FRAMES, voice: 'clip-2'},
];

/** The rapid cut is three one-beat frames inside bar 7. */
export const RAPID_CUTS = [
  {img: 'kota.jpg', word: 'FOOD', from: BAR * 6, to: BAR * 6 + BEAT},
  {img: 'produce.jpg', word: 'GROCERIES', from: BAR * 6 + BEAT, to: BAR * 6 + BEAT * 2},
  {img: 'magwinya.jpg', word: 'ESSENTIALS', from: BAR * 6 + BEAT * 2, to: BAR * 6 + BEAT * 4},
];

/**
 * Build-time guard: every shot boundary must land on a bar line, because the
 * whole film is cut to the score. A mistyped `from`/`to` fails the render here
 * instead of shipping a frame that drifts off the music.
 */
const boundaries = [...SHOTS.map((s) => s.from), SHOTS[SHOTS.length - 1].to];
boundaries.forEach((f, i) => {
  if (f % BEAT !== 0) {
    throw new Error(`Shot boundary ${i} (${f}) is not on the ${BEAT}-frame beat grid`);
  }
});
if (TOTAL_FRAMES !== BARS * BAR + TAIL) {
  throw new Error(`TOTAL_FRAMES ${TOTAL_FRAMES} does not match ${BARS} bars + tail`);
}
RAPID_CUTS.forEach((c) => {
  if (c.from % BEAT !== 0 || c.to % BEAT !== 0) {
    throw new Error(`Rapid cut "${c.word}" is off the beat grid`);
  }
});

/** Frame -> beat phase helpers used by every shot for pulse animation. */
export const beatsIn = (frame: number): number => frame / BEAT;
export const beatPhase = (frame: number): number => {
  const b = beatsIn(frame);
  return b - Math.floor(b);
};
