import {Easing} from 'remotion';

/**
 * Editorial paper base (cream + charcoal ink) with MzansiCart brand
 * accents: emerald primary, deal rose for urgency — per .agents/brand.md.
 */
export const COLORS = {
  paper: '#F4EDE1',
  paperDeep: '#EBE1D0',
  card: '#FBF7EF',
  ink: '#24221F',
  inkSoft: '#55514A',
  inkFaint: '#8B857A',
  emerald: '#059669', // brand primary — cheapest / selected / positive
  emeraldDeep: '#15803D',
  rose: '#E11D48', // deal urgency — countdowns, ends-soon
  rule: 'rgba(36, 34, 31, 0.14)',
  ruleFaint: 'rgba(36, 34, 31, 0.08)',
} as const;

export const FONTS = {
  serif: "'Fraunces', Georgia, 'Times New Roman', serif",
  sans: "'Geist', 'Inter', 'Helvetica Neue', Arial, sans-serif",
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
  card: '0 26px 60px rgba(36, 34, 31, 0.13), 0 4px 12px rgba(36, 34, 31, 0.07)',
  soft: '0 14px 34px rgba(36, 34, 31, 0.10), 0 2px 6px rgba(36, 34, 31, 0.06)',
  lift: '0 34px 70px rgba(36, 34, 31, 0.18), 0 6px 16px rgba(36, 34, 31, 0.10)',
  knob: '0 6px 16px rgba(36, 34, 31, 0.28)',
} as const;

/** Deterministic pseudo-random in [0, 1) — stable across renders. */
export const rnd = (seed: number): number => {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
