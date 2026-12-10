import {Easing} from 'remotion';

/**
 * Roma brand palette (from pta-eats/src/index.css): warm cream paper,
 * deep green ink/structural, burnt-orange primary, honey-gold accent.
 */
export const COLORS = {
  paper: '#F8F5F1',
  paperDeep: '#EFE9E0',
  card: '#FCFAF7',
  ink: '#143826', // foreground — deep green-black
  inkSoft: '#5A6E64',
  inkFaint: '#85988F',
  primary: '#BE5028', // brand primary — burnt orange (accents, highlights)
  primaryDeep: '#9E4222',
  green: '#2D5340', // deep green — structural (WhatsApp, confirmations)
  gold: '#D1A347', // accent — warmth, chips, highlights
  rule: 'rgba(20, 56, 38, 0.14)',
  ruleFaint: 'rgba(20, 56, 38, 0.08)',
} as const;

export const FONTS = {
  serif: "'Playfair Display', Georgia, 'Times New Roman', serif",
  sans: "'DM Sans', 'Helvetica Neue', Arial, sans-serif",
  mono: "'IBM Plex Mono', 'SFMono-Regular', Menlo, monospace",
} as const;

/**
 * Crisp, mechanical easing — sharp acceleration, hard deceleration, no bounce.
 * MECH drives the camera; SNAP drives UI state changes; RISE handles entrances.
 */
export const EASE = {
  MECH: Easing.bezier(0.85, 0, 0.15, 1),
  SNAP: Easing.bezier(0.6, 0, 0.15, 1),
  RISE: Easing.bezier(0.2, 0.75, 0.2, 1),
  OUT: Easing.bezier(0.16, 1, 0.3, 1),
  LINEAR: Easing.linear,
} as const;

export const SHADOW = {
  card: '0 26px 60px rgba(20, 56, 38, 0.13), 0 4px 12px rgba(20, 56, 38, 0.07)',
  soft: '0 14px 34px rgba(20, 56, 38, 0.10), 0 2px 6px rgba(20, 56, 38, 0.06)',
  lift: '0 34px 70px rgba(20, 56, 38, 0.18), 0 6px 16px rgba(20, 56, 38, 0.10)',
  knob: '0 6px 16px rgba(20, 56, 38, 0.28)',
} as const;

/** Deterministic pseudo-random in [0, 1) — stable across renders. */
export const rnd = (seed: number): number => {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
