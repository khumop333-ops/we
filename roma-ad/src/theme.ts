import {Easing} from 'remotion';

/**
 * ROMA brand identity system — palette taken verbatim from the brand deck
 * (p.05 "A recognisable system for everyday movement").
 */
export const COLORS = {
  forest: '#1B4D3E', // Dark Forest Green — primary surface
  sage: '#A4B494', // Sage / Soft Gold — secondary surface, pattern
  white: '#FFFFFF',
  deep: '#0F3A2D', // Deep Green — deepest field, footer/cards
  light: '#FCFBF6', // the deck's off-white page field
  lightDeep: '#F1F0E5',

  // Derived tints (alpha of the three brand colours only — never new hues).
  sageSoft: 'rgba(164,180,148,0.22)',
  sageLine: 'rgba(164,180,148,0.55)',
  whiteFaint: 'rgba(255,255,255,0.14)',
  whiteLine: 'rgba(255,255,255,0.22)',
  whiteSoft: 'rgba(255,255,255,0.72)',
  forestLine: 'rgba(27,77,62,0.16)',
  forestFaint: 'rgba(27,77,62,0.08)',
} as const;

/** Primary typeface Montserrat; accent Playfair Display (deck p.05). */
export const FONTS = {
  sans: "'Montserrat', 'Helvetica Neue', Arial, sans-serif",
  serif: "'Playfair Display', Georgia, serif",
} as const;

export const EASE = {
  MECH: Easing.bezier(0.85, 0, 0.15, 1),
  SNAP: Easing.bezier(0.6, 0, 0.15, 1),
  RISE: Easing.bezier(0.2, 0.75, 0.2, 1),
  OUT: Easing.bezier(0.16, 1, 0.3, 1),
  LINEAR: Easing.linear,
} as const;

export const SHADOW = {
  card: '0 30px 70px rgba(15,58,45,0.30), 0 6px 16px rgba(15,58,45,0.16)',
  soft: '0 18px 44px rgba(15,58,45,0.26), 0 3px 10px rgba(15,58,45,0.12)',
  lift: '0 44px 96px rgba(15,58,45,0.42)',
  mark: '0 22px 54px rgba(15,58,45,0.38)',
} as const;

export const WIDTH = 1080;
export const HEIGHT = 1920;
export const FPS = 30;
