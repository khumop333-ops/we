import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, FONTS} from './theme';

/** Fade + rise, keyed to absolute frames. */
export const Reveal: React.FC<{
  at: number;
  dur?: number;
  rise?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({at, dur = 22, rise = 26, children, style}) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [at, at + dur], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE.LIFT,
  });
  return (
    <div
      style={{
        opacity: t,
        transform: `translateY(${(1 - t) * rise}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** Fade out, for anything that has to clear before the next beat of type. */
export const Clear: React.FC<{
  from: number;
  to: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({from, to, children, style}) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [from, to], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE.PUSH,
  });
  return (
    <div style={{opacity: t, ...style}}>{children}</div>
  );
};

/**
 * The large line. Written like a caption under a photograph, not like an
 * end-card: serif, generous, sitting on the shadowed lower third.
 */
export const Line: React.FC<{
  children: React.ReactNode;
  size?: number;
  style?: React.CSSProperties;
}> = ({children, size = 104, style}) => (
  <div
    style={{
      fontFamily: FONTS.serif,
      fontSize: size,
      lineHeight: 1.12,
      letterSpacing: '-0.018em',
      color: COLORS.cream,
      textShadow: '0 2px 26px rgba(10,6,2,0.55), 0 1px 3px rgba(10,6,2,0.35)',
      ...style,
    }}
  >
    {children}
  </div>
);

/** Small caps label, tracked wide, in the sans — the deck's caption voice. */
export const Label: React.FC<{
  children: React.ReactNode;
  color?: string;
  style?: React.CSSProperties;
}> = ({children, color = COLORS.cream, style}) => (
  <div
    style={{
      fontFamily: FONTS.sans,
      fontSize: 22,
      fontWeight: 700,
      letterSpacing: '0.32em',
      textTransform: 'uppercase',
      color,
      textShadow: '0 1px 14px rgba(10,6,2,0.85)',
      ...style,
    }}
  >
    {children}
  </div>
);

/**
 * Cross-dissolve between two sections. The camera hand-off is hidden inside it,
 * so the geometry of the joined strip never has to line up frame-perfectly.
 */
export const Dissolve: React.FC<{
  at: number;
  dur?: number;
  children: React.ReactNode;
}> = ({at, dur = 20, children}) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [at - dur, at], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE.PUSH,
  });
  return <div style={{opacity: t, position: 'absolute', inset: 0}}>{children}</div>;
};

/** A short rule that draws itself in, used to hold the left margin. */
export const Rule: React.FC<{
  at: number;
  width?: number;
  color?: string;
  style?: React.CSSProperties;
}> = ({at, width = 64, color = COLORS.ember, style}) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [at, at + 26], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: EASE.LIFT,
  });
  return (
    <div
      style={{
        width: width * t,
        height: 3,
        background: color,
        boxShadow: '0 1px 10px rgba(10,6,2,0.5)',
        ...style,
      }}
    />
  );
};

/**
 * Scrim. The photography is warm and mid-toned, so type needs a gradient to
 * sit on — but a heavy one would look like a template. This is a soft
 * bottom-left wash plus a vignette, both elliptical.
 */
export const Scrim: React.FC<{strength?: number}> = ({strength = 1}) => (
  <>
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background:
          'radial-gradient(120% 85% at 50% 45%, rgba(0,0,0,0) 42%, rgba(10,6,2,0.46) 100%)',
        opacity: strength,
      }}
    />
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background:
          'linear-gradient(to top, rgba(10,6,2,0.80) 0%, rgba(10,6,2,0.42) 26%, rgba(10,6,2,0) 58%)',
        opacity: strength,
      }}
    />
    {/*
      A shadow pillow, confined to the lower-left where every line of type sits.
      Cream type on a white pap bowl has almost no contrast, and dimming the
      whole frame to fix it would flatten the photography — so the extra weight
      goes only under the words.
    */}
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background:
          'radial-gradient(78% 62% at 14% 96%, rgba(10,6,2,0.66) 0%, rgba(10,6,2,0.34) 46%, rgba(10,6,2,0) 78%)',
        opacity: strength,
      }}
    />
  </>
);
