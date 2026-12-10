import React from 'react';
import {interpolate} from 'remotion';
import {SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS, SHADOW} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const SEGS = [
  {v: 42, color: COLORS.terracotta, name: 'Primary'},
  {v: 26, color: COLORS.ink, name: 'Secondary'},
  {v: 19, color: COLORS.inkSoft, name: 'Tertiary'},
  {v: 13, color: COLORS.inkFaint, name: 'Long tail'},
];

const CX = 540;
const CY = 958;
const R = 268;
const GAP = 1.0; // degrees of paper between wedges

const polar = (r: number, deg: number): [number, number] => {
  const a = ((deg - 90) * Math.PI) / 180;
  return [CX + r * Math.cos(a), CY + r * Math.sin(a)];
};

const wedge = (a0: number, a1: number, r: number): string => {
  const [x0, y0] = polar(r, a0);
  const [x1, y1] = polar(r, a1);
  const large = a1 - a0 > 180 ? 1 : 0;
  return `M ${CX} ${CY} L ${x0} ${y0} A ${r} ${r} 0 ${large} 1 ${x1} ${y1} Z`;
};

/**
 * Scene 03 — the pie splits: wedges separate along their bisectors with
 * mechanical stagger, percentages count up, leader lines extend.
 */
export const PieScene: React.FC<{t: number}> = ({t}) => {
  const groupIn = interpolate(t, [6, 26], [0, 1], {...clamp, easing: EASE.RISE});
  const groupScale = interpolate(t, [6, 34], [0.9, 1], {...clamp, easing: EASE.MECH});

  // cumulative angles
  let acc = 0;
  const angles = SEGS.map((s) => {
    const a0 = acc;
    acc += (s.v / 100) * 360;
    return {a0, a1: acc, mid: (a0 + acc) / 2};
  });

  return (
    <>
      <Watermark t={t} numeral="03" top={1360} />
      <SceneHeader
        t={t}
        left="03 · Proportion"
        right="Q4 Split"
        title={
          <>
            Split the <span style={{color: COLORS.terracotta}}>story.</span>
          </>
        }
      />

      <svg
        width={1080}
        height={1920}
        viewBox="0 0 1080 1920"
        style={{position: 'absolute', inset: 0}}
      >
        <g
          opacity={groupIn}
          transform={`translate(${CX} ${CY}) scale(${groupScale}) translate(${-CX} ${-CY})`}
        >
          {SEGS.map((s, i) => {
            const {a0, a1, mid} = angles[i];
            const e = interpolate(t, [26 + i * 10, 26 + i * 10 + 20], [0, 1], {
              ...clamp,
              easing: EASE.MECH,
            });
            const off = e * (30 + (i === 0 ? 26 : 0));
            const [dx, dy] = [
              Math.cos(((mid - 90) * Math.PI) / 180) * off,
              Math.sin(((mid - 90) * Math.PI) / 180) * off,
            ];
            const pct = interpolate(t, [30 + i * 10, 60 + i * 10], [0, 1], {
              ...clamp,
              easing: EASE.MECH,
            });
            const shown = Math.round(s.v * pct);

            // leader line + label anchors
            const [lx0, ly0] = polar(R + 12 + off, mid);
            const [lx1, ly1] = polar(R + 54 + off, mid);
            const [tx, ty] = polar(R + 70 + off, mid);
            const cosA = Math.cos(((mid - 90) * Math.PI) / 180);
            const anchor = cosA > 0.2 ? 'start' : cosA < -0.2 ? 'end' : 'middle';

            return (
              <g key={s.name}>
                <path
                  d={wedge(a0 + GAP, a1 - GAP, R)}
                  fill={s.color}
                  transform={`translate(${dx} ${dy})`}
                  style={
                    i === 0
                      ? {
                          filter: `drop-shadow(0 ${16 * e}px ${24 * e}px rgba(36,34,31,${(
                            0.3 * e
                          ).toFixed(3)}))`,
                        }
                      : undefined
                  }
                />
                <g opacity={e}>
                  <line
                    x1={lx0}
                    y1={ly0}
                    x2={lx1}
                    y2={ly1}
                    stroke="rgba(36,34,31,0.35)"
                    strokeWidth={1.5}
                  />
                  <text
                    x={tx}
                    y={ty}
                    textAnchor={anchor}
                    fontFamily="'IBM Plex Mono', monospace"
                    fontWeight={500}
                    fontSize={i === 0 ? 40 : 34}
                    fill={i === 0 ? COLORS.terracotta : COLORS.ink}
                  >
                    {shown}%
                  </text>
                  <text
                    x={tx}
                    y={ty + 30}
                    textAnchor={anchor}
                    fontFamily="'Inter', sans-serif"
                    fontWeight={500}
                    fontSize={22}
                    fill={COLORS.inkSoft}
                  >
                    {s.name}
                  </text>
                </g>
              </g>
            );
          })}
        </g>
      </svg>

      <StatStrip t={t} top={1466} items={['4 SEGMENTS', 'TOTAL 100%', 'Q4 · 2026']} delay={66} />

      {/* tactile legend chips */}
      <div
        style={{
          position: 'absolute',
          top: 1566,
          left: 84,
          right: 84,
          display: 'flex',
          justifyContent: 'space-between',
          opacity: interpolate(t, [74, 94], [0, 1], {...clamp, easing: EASE.OUT}),
        }}
      >
        {SEGS.map((s, i) => (
          <div key={s.name} style={{display: 'flex', alignItems: 'center', gap: 12}}>
            <span
              style={{
                width: 18,
                height: 18,
                borderRadius: 5,
                background: s.color,
                boxShadow: i === 0 ? SHADOW.soft : 'none',
                display: 'inline-block',
              }}
            />
            <span
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 500,
                fontSize: 23,
                color: COLORS.inkSoft,
              }}
            >
              {s.name}
            </span>
          </div>
        ))}
      </div>
    </>
  );
};
