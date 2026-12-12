import React from 'react';
import {Img, interpolate, staticFile} from 'remotion';
import {COLORS, EASE, FONTS} from './theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const anim = (
  t: number,
  from: [number, number],
  to: [number, number],
  easing = EASE.OUT
): number => interpolate(t, from, to, {...clamp, easing});

/**
 * Full-bleed photograph, graded into the brand: deep-green multiply plus a
 * directional gradient. No other hues are introduced.
 */
export const Photo: React.FC<{
  src: string;
  /** 0 = barely graded, 1 = heavy brand wash */
  grade?: number;
  scale?: number;
  rotate?: number;
  blur?: number;
  style?: React.CSSProperties;
}> = ({src, grade = 0.5, scale = 1, rotate = 0, blur = 0, style}) => (
  <div style={{position: 'absolute', inset: 0, overflow: 'hidden', ...style}}>
    <Img
      src={staticFile(`img/${src}`)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: `scale(${scale}) rotate(${rotate}deg)`,
        filter: blur ? `blur(${blur}px)` : undefined,
      }}
    />
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: COLORS.deep,
        opacity: grade,
        mixBlendMode: 'multiply',
      }}
    />
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: `linear-gradient(180deg, rgba(15,58,45,0.72) 0%, rgba(15,58,45,0.10) 34%, rgba(15,58,45,0.55) 72%, rgba(15,58,45,0.96) 100%)`,
      }}
    />
  </div>
);

/** Tiled noise, screen-fixed. Cheaper and more predictable than a live filter. */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.12}) => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      backgroundImage: `url(${staticFile('img/grain.jpg')})`,
      backgroundRepeat: 'repeat',
      backgroundSize: '420px 420px',
      mixBlendMode: 'overlay',
      opacity,
      zIndex: 40,
      pointerEvents: 'none',
    }}
  />
);

/** Slanted band that travels across the frame — the film's signature device. */
export const SpeedBand: React.FC<{
  progress: number;
  color?: string;
  opacity?: number;
  height?: number;
  reverse?: boolean;
}> = ({progress, color = COLORS.sage, opacity = 1, height = 120, reverse = false}) => {
  const x = interpolate(progress, [0, 1], reverse ? [1200, -700] : [-700, 1200], clamp);
  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        bottom: 0,
        left: x,
        width: 520,
        background: color,
        opacity,
        transform: 'skewX(-14deg)',
        zIndex: 30,
      }}
    />
  );
};

/** Headline that punches in from below on the beat, no easing wobble. */
export const SlamText: React.FC<{
  t: number;
  delay?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
  duration?: number;
}> = ({t, delay = 0, duration = 7, children, style}) => {
  const p = anim(t, [delay, delay + duration], [0, 1], EASE.SNAP);
  return (
    <div style={{overflow: 'hidden', paddingBottom: '0.04em'}}>
      <div style={{transform: `translateY(${(1 - p) * 106}%)`, ...style}}>{children}</div>
    </div>
  );
};

/** Big centred word stack used on the rapid-cut bar. */
export const WordHit: React.FC<{
  t: number;
  children: React.ReactNode;
  size?: number;
  color?: string;
  align?: 'left' | 'center';
}> = ({t, children, size = 180, color = COLORS.white, align = 'center'}) => {
  // A one-beat shot is 18 frames: the word has to be readable by frame 3, so it
  // enters fast from 0.55 opacity instead of fading up from nothing.
  const p = anim(t, [0, 3], [0.55, 1], EASE.SNAP);
  const s = 1.12 - 0.12 * p;
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        display: 'flex',
        alignItems: 'center',
        justifyContent: align === 'center' ? 'center' : 'flex-start',
        paddingLeft: align === 'center' ? 0 : 72,
      }}
    >
      <div
        style={{
          fontFamily: FONTS.sans,
          fontWeight: 900,
          fontSize: size,
          lineHeight: 0.94,
          letterSpacing: '-0.04em',
          color,
          textAlign: align,
          transform: `scale(${s})`,
          opacity: p,
          textShadow: '0 12px 46px rgba(6,32,24,0.55)',
        }}
      >
        {children}
      </div>
    </div>
  );
};

/** The ROMA mark, keyed to alpha. */
export const Mark: React.FC<{size?: number; style?: React.CSSProperties}> = ({size = 200, style}) => (
  <Img
    src={staticFile('img/roma-mark.png')}
    style={{
      width: size,
      height: size,
      objectFit: 'contain',
      filter: 'drop-shadow(0 20px 40px rgba(6,32,24,0.45))',
      ...style,
    }}
  />
);

/** Brand rule + tracked kicker, small and confident. */
export const Kicker: React.FC<{children: React.ReactNode; color?: string; size?: number; style?: React.CSSProperties}> = ({
  children,
  color = COLORS.sage,
  size = 26,
  style,
}) => (
  <div
    style={{
      fontFamily: FONTS.sans,
      fontWeight: 700,
      fontSize: size,
      letterSpacing: '0.3em',
      textTransform: 'uppercase',
      color,
      ...style,
    }}
  >
    {children}
  </div>
);
