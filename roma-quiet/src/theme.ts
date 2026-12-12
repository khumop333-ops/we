import {Easing} from 'remotion';

/**
 * Third cut, third temperature. The first two films live on deep-green fields;
 * this one inverts them: paper ground, green ink, print rules. Same deck tokens,
 * used the way the deck's own pages use them (p.05 light / on light).
 */
export const COLORS = {
  paper: '#FCFBF6',
  paperDeep: '#F1F0E5',
  forest: '#1B4D3E',
  deep: '#0F3A2D',
  sage: '#A4B494',
  ink: '#14271F',
  inkSoft: 'rgba(20,39,31,0.66)',
  inkFaint: 'rgba(20,39,31,0.42)',
  rule: 'rgba(20,39,31,0.18)',
  ruleFaint: 'rgba(20,39,31,0.10)',
  white: '#FFFFFF',
} as const;

export const FONTS = {
  serif: "'Playfair Display', Georgia, serif",
  sans: "'Montserrat', 'Helvetica Neue', Arial, sans-serif",
} as const;

/** Nothing here is snappy: this cut is deliberately unhurried. */
export const EASE = {
  DRIFT: Easing.bezier(0.37, 0, 0.63, 1),
  SOFT: Easing.bezier(0.33, 1, 0.68, 1),
  OUT: Easing.bezier(0.16, 1, 0.3, 1),
  LINEAR: Easing.linear,
} as const;

export const WIDTH = 1320;
export const HEIGHT = 1320;
export const FPS = 30;
