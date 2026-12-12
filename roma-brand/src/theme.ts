import {Easing} from 'remotion';

/** ROMA brand identity system — deck p.05 palette, verbatim. */
export const COLORS = {
  forest: '#1B4D3E',
  sage: '#A4B494',
  white: '#FFFFFF',
  deep: '#0F3A2D',
  light: '#FCFBF6',
  sageLine: 'rgba(164,180,148,0.55)',
  whiteFaint: 'rgba(255,255,255,0.14)',
  whiteLine: 'rgba(255,255,255,0.28)',
  whiteSoft: 'rgba(255,255,255,0.78)',
  forestFaint: 'rgba(27,77,62,0.10)',
} as const;

export const FONTS = {
  sans: "'Montserrat', 'Helvetica Neue', Arial, sans-serif",
  serif: "'Playfair Display', Georgia, serif",
} as const;

/**
 * This film is beat-driven, so the motion curves are harder than the explainer:
 * SNAP for cuts, PUNCH for scale hits, GLIDE for travelling bands.
 */
export const EASE = {
  SNAP: Easing.bezier(0.9, 0, 0.12, 1),
  PUNCH: Easing.bezier(0.16, 1.02, 0.2, 1),
  GLIDE: Easing.bezier(0.42, 0, 0.18, 1),
  OUT: Easing.bezier(0.16, 1, 0.3, 1),
  LINEAR: Easing.linear,
} as const;

export const WIDTH = 1080;
export const HEIGHT = 1920;
export const FPS = 30;
