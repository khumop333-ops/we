import {FPS} from './theme';

/**
 * Slow timeline. This is the one cut in the set that is *not* cut on a grid:
 * the piano is 76 BPM in 3/4 but the picture deliberately ignores the beat and
 * moves on its own breath. Six plates, each held ~3.4 s, joined by dissolves.
 */
export const DISSOLVE = 24; // 0.8s cross-fade — long by ad standards, on purpose
export const TOTAL_FRAMES = 756; // 25.2s, matched to the piano bed (10 bars + ring-out)

export type Plate = {
  id: string;
  from: number;
  to: number;
  /** caption micro-label, set like a printed fig. number */
  label: string;
};

export const PLATES: Plate[] = [
  {id: 'title', from: 0, to: 126, label: 'i.'},
  {id: 'kitchens', from: 126, to: 252, label: 'ii.'},
  {id: 'shops', from: 252, to: 378, label: 'iii.'},
  {id: 'door', from: 378, to: 504, label: 'iv.'},
  {id: 'list', from: 504, to: 630, label: 'v.'},
  {id: 'sign', from: 630, to: TOTAL_FRAMES, label: 'vi.'},
];

export const TOTAL_SECONDS = TOTAL_FRAMES / FPS;

/** Frames -> 0..1 progress inside a plate. */
export const localProgress = (frame: number, from: number, to: number): number =>
  Math.max(0, Math.min(1, (frame - from) / Math.max(1, to - from)));
