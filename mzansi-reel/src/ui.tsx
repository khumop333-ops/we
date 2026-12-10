import React from 'react';
import {interpolate} from 'remotion';
import {COLORS, EASE, FONTS, SHADOW} from './theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Clamped interpolation with easing — every scene motion goes through this. */
export const anim = (
  t: number,
  from: [number, number],
  to: [number, number],
  easing = EASE.OUT
): number => interpolate(t, from, to, {...clamp, easing});

/** Editorial header: tracked kicker row, drawing hairline, serif reveal. */
export const SceneHeader: React.FC<{
  t: number;
  left: string;
  right: string;
  title: React.ReactNode;
  titleDelay?: number;
}> = ({t, left, right, title, titleDelay = 6}) => {
  const topIn = anim(t, [0, 14], [0, 1], EASE.OUT);
  const ruleIn = anim(t, [6, 28], [0, 1], EASE.MECH);
  const titleIn = anim(t, [titleDelay, titleDelay + 26], [0, 1], EASE.MECH);

  return (
    <>
      <div
        style={{
          position: 'absolute',
          top: 110,
          left: 84,
          right: 84,
          display: 'flex',
          justifyContent: 'space-between',
          opacity: topIn,
          transform: `translateY(${(1 - topIn) * 10}px)`,
        }}
      >
        <span
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 600,
            fontSize: 24,
            letterSpacing: '0.2em',
            textTransform: 'uppercase',
            color: COLORS.inkFaint,
          }}
        >
          {left}
        </span>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontWeight: 400,
            fontSize: 23,
            letterSpacing: '0.12em',
            color: COLORS.inkFaint,
          }}
        >
          {right}
        </span>
      </div>
      <div
        style={{
          position: 'absolute',
          top: 170,
          left: 84,
          width: 912,
          height: 1.5,
          background: COLORS.rule,
          transformOrigin: 'left center',
          transform: `scaleX(${ruleIn})`,
        }}
      />
      <div style={{position: 'absolute', top: 248, left: 84, right: 84, overflow: 'hidden'}}>
        <div
          style={{
            transform: `translateY(${(1 - titleIn) * 112}%)`,
            fontFamily: FONTS.serif,
            fontWeight: 700,
            fontSize: 88,
            lineHeight: 1.14,
            letterSpacing: '-0.012em',
            color: COLORS.ink,
          }}
        >
          {title}
        </div>
      </div>
    </>
  );
};

/** Tactile UI card with soft drop shadow; rises into place. */
export const Card: React.FC<{
  t: number;
  delay?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({t, delay = 0, children, style}) => {
  const enter = anim(t, [delay, delay + 24], [0, 1], EASE.RISE);
  return (
    <div
      style={{
        position: 'absolute',
        boxSizing: 'border-box',
        background: COLORS.card,
        border: '1px solid rgba(36,34,31,0.07)',
        borderRadius: 22,
        boxShadow: SHADOW.card,
        opacity: enter,
        transform: `translateY(${(1 - enter) * 56}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** Huge faint editorial numeral behind the layout. */
export const Watermark: React.FC<{t: number; numeral: string; top?: number}> = ({
  t,
  numeral,
  top = 1330,
}) => {
  const o = anim(t, [24, 64], [0, 1], EASE.LINEAR);
  return (
    <div
      style={{
        position: 'absolute',
        right: 30,
        top,
        fontFamily: FONTS.serif,
        fontStyle: 'italic',
        fontWeight: 400,
        fontSize: 330,
        lineHeight: 1,
        color: `rgba(36,34,31,${(0.06 * o).toFixed(4)})`,
        pointerEvents: 'none',
      }}
    >
      {numeral}
    </div>
  );
};

/** Hairline + mono stat row used at the foot of data scenes. */
export const StatStrip: React.FC<{
  t: number;
  top: number;
  items: string[];
  delay?: number;
}> = ({t, top, items, delay = 66}) => {
  const ruleIn = anim(t, [delay, delay + 20], [0, 1], EASE.MECH);
  const textIn = anim(t, [delay + 6, delay + 26], [0, 1], EASE.OUT);
  return (
    <>
      <div
        style={{
          position: 'absolute',
          top,
          left: 84,
          width: 912,
          height: 1.5,
          background: COLORS.rule,
          transformOrigin: 'left center',
          transform: `scaleX(${ruleIn})`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: top + 26,
          left: 84,
          width: 912,
          display: 'flex',
          justifyContent: 'space-between',
          opacity: textIn,
        }}
      >
        {items.map((it, i) => (
          <span
            key={i}
            style={{
              fontFamily: FONTS.mono,
              fontWeight: 400,
              fontSize: 22,
              letterSpacing: '0.14em',
              color: COLORS.inkFaint,
            }}
          >
            {it}
          </span>
        ))}
      </div>
    </>
  );
};
