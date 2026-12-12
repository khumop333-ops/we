import {FPS} from './theme';

/**
 * Timed to the score, not to a cut grid. The bed is 90 BPM, which at 30 fps is
 * exactly 20 frames per beat and 80 frames per bar — so every camera stop lands
 * on a bar line and nothing drifts.
 */
export const BEAT = 20; // frames
export const BAR = 80; // frames = 2.667 s
export const TOTAL_FRAMES = 864; // 28.8 s — the score runs 30 s and outlasts it

/** Four plates joined into one table: 5422px of continuous surface. */
export const STRIP_W = 5422;
export const STRIP_H = 768;
export const SCALE = 1080 / STRIP_H; // 1.40625
export const VO_W = 1920;

/** Half the viewport width, in source px, at a given zoom. */
export const halfView = (zoom: number): number => VO_W / (2 * SCALE * zoom);

export type Move = {
  id: string;
  from: number;
  to: number;
  /** camera centre in source px, at the start and end of the move */
  fromX: number;
  toX: number;
  fromZoom: number;
  toZoom: number;
  /**
   * Fraction of the section spent travelling; the remainder is a hold. A hold
   * is what lets type land on a stationary frame instead of sliding under it.
   */
  travel: number;
};

/**
 * Plate centres, measured off the strip rather than guessed:
 * braai spread ~700, kota ~2050, produce crate ~3400, hand + chops ~4650.
 */
/**
 * Dissolve instead of a hard hand-off between sections.
 *
 * The joined strip has three plank joints, and the viewport at 1920x1080 is
 * ~1365 source px wide while the gaps between joints are only ~1338 and ~1338
 * px in places — so wherever the camera rests, at least one join is somewhere
 * in frame. A hard slide makes that join read as a doubled edge. A 20-frame
 * dissolve across each journey turns it into time passing instead.
 */
export const DISSOLVE = 20;

export const MOVES: Move[] = [
  {id: 'cooked', from: 0, to: 180, fromX: 655, toX: 726, fromZoom: 1.06, toZoom: 1.09, travel: 0.34},
  {id: 'kitchens', from: 180, to: 372, fromX: 726, toX: 2050, fromZoom: 1.09, toZoom: 1.0, travel: 0.56},
  {id: 'shops', from: 372, to: 564, fromX: 2050, toX: 3400, fromZoom: 1.0, toZoom: 1.03, travel: 0.56},
  {id: 'table', from: 564, to: 756, fromX: 3400, toX: 4650, fromZoom: 1.03, toZoom: 1.06, travel: 0.56},
  {id: 'sign', from: 756, to: TOTAL_FRAMES, fromX: 4650, toX: 4700, fromZoom: 1.06, toZoom: 1.04, travel: 1},
];

export const TOTAL_SECONDS = TOTAL_FRAMES / FPS;

/** Frames -> 0..1 progress inside a move. */
export const localProgress = (frame: number, from: number, to: number): number =>
  Math.max(0, Math.min(1, (frame - from) / Math.max(1, to - from)));

/** Frame at which the camera has arrived and stopped inside a given move. */
export const settleFrame = (m: Move): number =>
  m.from + Math.round((m.to - m.from) * m.travel);
