import React from 'react';
import {interpolate} from 'remotion';
import {SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS, rnd} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const COLS = 8;
const ROWS = 6;
const CELL = 104;
const R = 19;
const OX = (1080 - COLS * CELL) / 2; // 128
const OY = 640;

const isTerra = (i: number) => i % 3 === 0; // 16 terracotta / 32 charcoal

/** Start: jittered grid. End: two tidy grouped blocks. */
const startOf = (i: number) => ({
  x: OX + (i % COLS) * CELL + (rnd(i * 2 + 1) - 0.5) * 38,
  y: OY + Math.floor(i / COLS) * CELL + (rnd(i * 2 + 2) - 0.5) * 38,
});

const endOf = (i: number) => {
  if (isTerra(i)) {
    const m = Math.floor(i / 3); // 0..15 among terracotta dots
    return {x: OX + 4 * CELL + (m % 4) * CELL, y: 1120 + Math.floor(m / 4) * CELL};
  }
  const k = i - Math.floor((i + 2) / 3); // index among charcoal dots (0..31)
  return {x: OX + (k % COLS) * CELL, y: 660 + Math.floor(k / COLS) * CELL};
};

/**
 * Scene 04 — dot sort: a jittered field hops into two grouped blocks
 * with staggered arcs; counters tick up to the final tally.
 */
export const DotsScene: React.FC<{t: number}> = ({t}) => {
  const countP = interpolate(t, [40, 72], [0, 1], {...clamp, easing: EASE.MECH});
  const charcoalCount = Math.round(32 * countP);
  const terraCount = Math.round(16 * countP);

  return (
    <>
      <Watermark t={t} numeral="04" top={1350} />
      <SceneHeader
        t={t}
        left="04 · Order"
        right="48 Items"
        title={
          <>
            Details, <span style={{color: COLORS.terracotta}}>sorted.</span>
          </>
        }
      />

      {/* group labels */}
      <div
        style={{
          position: 'absolute',
          top: 566,
          left: OX,
          display: 'flex',
          alignItems: 'baseline',
          gap: 16,
          opacity: interpolate(t, [44, 62], [0, 1], {...clamp, easing: EASE.OUT}),
        }}
      >
        <span
          style={{
            width: 20,
            height: 20,
            borderRadius: 6,
            background: COLORS.ink,
            alignSelf: 'center',
            display: 'inline-block',
          }}
        />
        <span
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 600,
            fontSize: 24,
            letterSpacing: '0.16em',
            color: COLORS.inkFaint,
          }}
        >
          CHARCOAL
        </span>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontWeight: 500,
            fontSize: 40,
            color: COLORS.ink,
          }}
        >
          {charcoalCount}
        </span>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 1148,
          left: OX,
          display: 'flex',
          alignItems: 'baseline',
          gap: 16,
          opacity: interpolate(t, [52, 70], [0, 1], {...clamp, easing: EASE.OUT}),
        }}
      >
        <span
          style={{
            width: 20,
            height: 20,
            borderRadius: 6,
            background: COLORS.terracotta,
            alignSelf: 'center',
            display: 'inline-block',
          }}
        />
        <span
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 600,
            fontSize: 24,
            letterSpacing: '0.16em',
            color: COLORS.inkFaint,
          }}
        >
          TERRACOTTA
        </span>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontWeight: 500,
            fontSize: 40,
            color: COLORS.terracotta,
          }}
        >
          {terraCount}
        </span>
      </div>

      {/* editorial aside */}
      <div
        style={{
          position: 'absolute',
          top: 1330,
          left: OX,
          width: 360,
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontWeight: 400,
          fontSize: 33,
          lineHeight: 1.4,
          color: COLORS.inkSoft,
          opacity: interpolate(t, [76, 96], [0, 1], {...clamp, easing: EASE.OUT}),
          transform: `translateY(${(1 - interpolate(t, [76, 96], [0, 1], clamp)) * 14}px)`,
        }}
      >
        Grouped, not guessed.
      </div>

      {/* the dots */}
      <svg
        width={1080}
        height={1920}
        viewBox="0 0 1080 1920"
        style={{position: 'absolute', inset: 0}}
      >
        {Array.from({length: COLS * ROWS}, (_, i) => {
          const s = startOf(i);
          const e = endOf(i);
          const delay = 16 + (i % COLS) * 2 + Math.floor(i / COLS) * 3;
          const p = interpolate(t, [delay, delay + 20], [0, 1], {
            ...clamp,
            easing: EASE.MECH,
          });
          const appear = interpolate(t, [2 + (i % 12) * 1.4, 13 + (i % 12) * 1.4], [0, 1], {
            ...clamp,
            easing: EASE.RISE,
          });
          const x = s.x + (e.x - s.x) * p;
          const y = s.y + (e.y - s.y) * p - Math.sin(Math.PI * p) * 46;
          return (
            <circle
              key={i}
              cx={x}
              cy={y}
              r={R * appear}
              fill={isTerra(i) ? COLORS.terracotta : COLORS.ink}
              opacity={appear}
            />
          );
        })}
      </svg>

      <StatStrip
        t={t}
        top={1596}
        items={['48 ELEMENTS', '1 PASS', '0 COLLISIONS']}
        delay={70}
      />
    </>
  );
};
