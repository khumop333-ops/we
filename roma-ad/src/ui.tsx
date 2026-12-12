import React from 'react';
import {Img, staticFile, interpolate} from 'remotion';
import {COLORS, EASE, FONTS, SHADOW} from './theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Clamped, eased interpolation — the single motion primitive. */
export const anim = (
  t: number,
  from: [number, number],
  to: [number, number],
  easing: (n: number) => number = EASE.OUT
): number => interpolate(t, from, to, {...clamp, easing});

/** The ROMA mark, keyed off its black studio background (see scripts/make-mark.py). */
export const Mark: React.FC<{
  size?: number;
  style?: React.CSSProperties;
  shadow?: boolean;
}> = ({size = 160, style, shadow = true}) => (
  <Img
    src={staticFile('img/roma-mark.png')}
    style={{
      width: size,
      height: size,
      objectFit: 'contain',
      filter: shadow ? `drop-shadow(0 18px 34px rgba(15,58,45,0.35))` : undefined,
      ...style,
    }}
  />
);

/** Small uppercase tracked label in brand style. */
export const Kicker: React.FC<{
  children: React.ReactNode;
  color?: string;
  size?: number;
  style?: React.CSSProperties;
}> = ({children, color = COLORS.sage, size = 26, style}) => (
  <div
    style={{
      fontFamily: FONTS.sans,
      fontWeight: 700,
      fontSize: size,
      letterSpacing: '0.26em',
      textTransform: 'uppercase',
      color,
      ...style,
    }}
  >
    {children}
  </div>
);

/**
 * Full-bleed editorial scene frame: brand-green field + chevron lattice +
 * optional top kicker row. Scenes are self-contained so the transition
 * engine can animate whole frames.
 */
export const Frame: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({children, style}) => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      overflow: 'hidden',
      ...style,
    }}
  >
    {children}
  </div>
);

/** Headline with a word-level reveal, clipped per line. */
export const RevealLine: React.FC<{
  t: number;
  delay?: number;
  duration?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({t, delay = 0, duration = 20, children, style}) => {
  const p = anim(t, [delay, delay + duration], [0, 1], EASE.MECH);
  return (
    <div style={{overflow: 'hidden', paddingBottom: '0.06em'}}>
      <div
        style={{
          transform: `translateY(${(1 - p) * 108}%)`,
          ...style,
        }}
      >
        {children}
      </div>
    </div>
  );
};

/** Fade + rise for supporting copy. */
export const FadeUp: React.FC<{
  t: number;
  delay?: number;
  distance?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({t, delay = 0, distance = 26, style, children}) => {
  const p = anim(t, [delay, delay + 22], [0, 1], EASE.OUT);
  return (
    <div style={{opacity: p, transform: `translateY(${(1 - p) * distance}px)`, ...style}}>
      {children}
    </div>
  );
};

/** Word-level stagger used by captions and the closing strapline. */
export const Stagger: React.FC<{
  t: number;
  start: number;
  step: number;
  children: React.ReactNode[];
  style?: React.CSSProperties;
  itemStyle?: React.CSSProperties;
}> = ({t, start, step, children, style, itemStyle}) => (
  <div style={{display: 'flex', flexWrap: 'wrap', ...style}}>
    {children.map((child, i) => {
      const p = anim(t, [start + i * step, start + i * step + 14], [0, 1], EASE.OUT);
      return (
        <span
          key={i}
          style={{
            display: 'inline-block',
            opacity: p,
            transform: `translateY(${(1 - p) * 22}px)`,
            ...itemStyle,
          }}
        >
          {child}
        </span>
      );
    })}
  </div>
);

/** Feature chip (icon + label) on brand green. */
export const Chip: React.FC<{
  t: number;
  delay: number;
  icon: React.ReactNode;
  label: string;
  sub?: string;
}> = ({t, delay, icon, label, sub}) => {
  const p = anim(t, [delay, delay + 18], [0, 1], EASE.RISE);
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 18,
        padding: '20px 30px',
        borderRadius: 26,
        background: COLORS.deep,
        border: `1px solid ${COLORS.whiteFaint}`,
        boxShadow: SHADOW.soft,
        opacity: p,
        transform: `translateY(${(1 - p) * 30}px)`,
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          width: 58,
          height: 58,
          borderRadius: 18,
          background: COLORS.sageSoft,
          flexShrink: 0,
        }}
      >
        {icon}
      </div>
      <div>
        <div style={{fontFamily: FONTS.sans, fontWeight: 700, fontSize: 32, color: COLORS.white}}>
          {label}
        </div>
        {sub ? (
          <div style={{fontFamily: FONTS.sans, fontWeight: 500, fontSize: 22, color: COLORS.sage, marginTop: 3}}>
            {sub}
          </div>
        ) : null}
      </div>
    </div>
  );
};
