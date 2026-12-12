import {Easing} from 'remotion';

/**
 * Fourth cut. The first three films were all *cut-driven* — plates, shots and
 * dissolves. This one is a single continuous camera move across one tabletop,
 * so it is the first horizontal film in the set (16:9), and the first that
 * leans on the warm end of the brand palette: burnt orange and honey gold on
 * dark wood, rather than forest green on paper.
 */
export const COLORS = {
  cream: '#F6ECDA',
  creamSoft: 'rgba(246,236,218,0.74)',
  creamFaint: 'rgba(246,236,218,0.46)',
  ember: '#C05A2C', // brand burnt-orange, used as the single accent
  honey: '#D9A94C',
  forest: '#1B4D3E',
  wood: '#16100A',
  shadow: 'rgba(12,8,4,0.72)',
} as const;

export const FONTS = {
  serif: "'Playfair Display', Georgia, serif",
  sans: "'Montserrat', 'Helvetica Neue', Arial, sans-serif",
} as const;

/**
 * The camera does not ease like an ad. It accelerates into a move, travels
 * fast enough to feel like a hand pushing a slider, and settles with a long
 * soft landing. That landing is what makes the stills feel photographed.
 */
export const EASE = {
  PUSH: Easing.bezier(0.65, 0, 0.35, 1), // symmetric: the pan itself
  LAND: Easing.bezier(0.16, 1, 0.3, 1),  // settle, no bounce
  LIFT: Easing.bezier(0.33, 1, 0.68, 1), // type rising into place
  LINEAR: Easing.linear,
} as const;

/** 16:9 master. The plates are 1408x768, so this only upscales 1.41x. */
export const WIDTH = 1920;
export const HEIGHT = 1080;
export const FPS = 30;

export const PLATE_H = 768;
export const SCALE = HEIGHT / PLATE_H; // 1.40625 — exact, no fractional blur
