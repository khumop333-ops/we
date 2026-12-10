import React from 'react';
import {interpolate} from 'remotion';
import {SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS, rnd} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const FILTERS: {label: string; on: boolean}[] = [
  {label: 'Shoprite', on: true},
  {label: 'Checkers', on: true},
  {label: 'Boxer', on: true},
  {label: 'Pick n Pay', on: false},
];

const N = 33; // the seed catalogue's example basket size
const CELL = 104;
const R = 18;
const OX = 128;

/** Deterministic store assignment: 18 Shoprite / 15 Checkers, mixed in the field. */
const STORE_OF: ('S' | 'C')[] = (() => {
  const order = Array.from({length: N}, (_, i) => i).sort(
    (a, b) => ((a * 7) % N) - ((b * 7) % N)
  );
  const out = new Array<'S' | 'C'>(N).fill('C');
  order.slice(0, 18).forEach((i) => {
    out[i] = 'S';
  });
  return out;
})();

const startOf = (i: number) => ({
  x: OX + (i % 8) * CELL + (rnd(i * 2 + 1) - 0.5) * 36,
  y: 648 + Math.floor(i / 8) * CELL + (rnd(i * 2 + 2) - 0.5) * 36,
});

/** End: Shoprite block (6×3) on top, Checkers block (5×3) indented below. */
const endOf = (i: number) => {
  if (STORE_OF[i] === 'S') {
    const k = STORE_OF.slice(0, i).filter((s) => s === 'S').length;
    return {x: OX + (k % 6) * CELL, y: 648 + Math.floor(k / 6) * CELL};
  }
  const m = STORE_OF.slice(0, i).filter((s) => s === 'C').length;
  return {x: OX + 104 + (m % 5) * CELL, y: 1064 + Math.floor(m / 5) * CELL};
};

/**
 * Scene 04 — the store-split trolley: a "where can you shop?" filter, then
 * a mixed field of trolley items hops into two store blocks.
 */
export const SplitScene: React.FC<{t: number}> = ({t}) => {
  const countP = interpolate(t, [42, 74], [0, 1], {...clamp, easing: EASE.MECH});
  const sCount = Math.round(18 * countP);
  const cCount = Math.round(15 * countP);
  const asideIn = interpolate(t, [78, 98], [0, 1], {...clamp, easing: EASE.OUT});

  return (
    <>
      <Watermark t={t} numeral="04" top={1340} />
      <SceneHeader
        t={t}
        left="04 · Store-split"
        right="Auto-split"
        title={
          <>
            Split the <span style={{color: COLORS.emerald}}>trolley.</span>
          </>
        }
      />

      {/* where can you shop? */}
      <div
        style={{
          position: 'absolute',
          top: 440,
          left: 84,
          fontFamily: FONTS.sans,
          fontWeight: 600,
          fontSize: 22,
          letterSpacing: '0.18em',
          color: COLORS.inkFaint,
          opacity: interpolate(t, [2, 16], [0, 1], clamp),
        }}
      >
        WHERE CAN YOU SHOP?
      </div>
      <div style={{position: 'absolute', top: 482, left: 84, display: 'flex', gap: 14}}>
        {FILTERS.map((f, i) => {
          const pop = interpolate(t, [6 + i * 5, 6 + i * 5 + 15], [0, 1], {
            ...clamp,
            easing: EASE.RISE,
          });
          return (
            <span
              key={f.label}
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 600,
                fontSize: 25,
                color: f.on ? '#FFFFFF' : COLORS.inkFaint,
                background: f.on ? COLORS.emerald : 'transparent',
                border: f.on ? 'none' : '1.5px solid rgba(36,34,31,0.22)',
                borderRadius: 999,
                padding: '13px 26px',
                boxShadow: f.on ? '0 10px 22px rgba(5,150,105,0.28)' : 'none',
                opacity: pop,
                transform: `translateY(${(1 - pop) * 16}px)`,
                display: 'flex',
                alignItems: 'center',
                gap: 10,
              }}
            >
              {f.on ? (
                <svg width="16" height="16" viewBox="0 0 16 16">
                  <path
                    d="M3 8.5 L6.5 12 L13 4.5"
                    fill="none"
                    stroke="#FFFFFF"
                    strokeWidth={2.4}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              ) : null}
              {f.label}
            </span>
          );
        })}
      </div>

      {/* group labels */}
      <GroupLabel
        t={t}
        delay={46}
        top={574}
        left={OX}
        swatch={COLORS.ink}
        name="SHOPRITE"
        count={sCount}
      />
      <GroupLabel
        t={t}
        delay={54}
        top={980}
        left={OX}
        swatch={COLORS.emerald}
        name="CHECKERS"
        count={cCount}
        countColor={COLORS.emerald}
      />

      {/* editorial aside */}
      <div
        style={{
          position: 'absolute',
          top: 1350,
          left: OX,
          width: 380,
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontWeight: 400,
          fontSize: 33,
          lineHeight: 1.4,
          color: COLORS.inkSoft,
          opacity: asideIn,
          transform: `translateY(${(1 - asideIn) * 14}px)`,
        }}
      >
        Cheapest, per item.
      </div>

      {/* the items */}
      <svg
        width={1080}
        height={1920}
        viewBox="0 0 1080 1920"
        style={{position: 'absolute', inset: 0}}
      >
        {Array.from({length: N}, (_, i) => {
          const s = startOf(i);
          const e = endOf(i);
          const delay = 16 + (i % 8) * 2 + Math.floor(i / 8) * 3;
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
              fill={STORE_OF[i] === 'S' ? COLORS.ink : COLORS.emerald}
              opacity={appear}
            />
          );
        })}
      </svg>

      <StatStrip
        t={t}
        top={1548}
        items={['EXAMPLE BASKET', '33 ITEMS', 'UP TO R247']}
        delay={80}
      />
    </>
  );
};

const GroupLabel: React.FC<{
  t: number;
  delay: number;
  top: number;
  left: number;
  swatch: string;
  name: string;
  count: number;
  countColor?: string;
}> = ({t, delay, top, left, swatch, name, count, countColor}) => {
  const o = interpolate(t, [delay, delay + 18], [0, 1], {...clamp, easing: EASE.OUT});
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left,
        display: 'flex',
        alignItems: 'baseline',
        gap: 16,
        opacity: o,
      }}
    >
      <span
        style={{
          width: 20,
          height: 20,
          borderRadius: 6,
          background: swatch,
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
        {name}
      </span>
      <span
        style={{
          fontFamily: FONTS.mono,
          fontWeight: 500,
          fontSize: 38,
          color: countColor ?? COLORS.ink,
        }}
      >
        {count}
      </span>
      <span
        style={{
          fontFamily: FONTS.sans,
          fontWeight: 500,
          fontSize: 22,
          color: COLORS.inkFaint,
        }}
      >
        items
      </span>
    </div>
  );
};
