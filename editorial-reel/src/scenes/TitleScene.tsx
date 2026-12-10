import React from 'react';
import {anim, Watermark} from '../ui';
import {COLORS, EASE, FONTS, SHADOW} from '../theme';

const INDEX_ROWS: [string, string][] = [
  ['01', 'Method'],
  ['02', 'Checklist'],
  ['03', 'Proportion'],
  ['04', 'Order'],
  ['05', 'Measure'],
  ['06', 'Signal'],
];

/**
 * Scene 01 — title card. Establishes the editorial voice:
 * tracked kicker, terracotta accent, serif headline with line reveals.
 */
export const TitleScene: React.FC<{t: number}> = ({t}) => {
  const topIn = anim(t, [0, 14], [0, 1], EASE.OUT);
  const ruleIn = anim(t, [8, 32], [0, 1], EASE.MECH);
  const accentIn = anim(t, [14, 36], [0, 1], EASE.MECH);
  const line1 = anim(t, [18, 46], [0, 1], EASE.MECH);
  const line2 = anim(t, [28, 56], [0, 1], EASE.MECH);
  const subIn = anim(t, [48, 70], [0, 1], EASE.OUT);
  const listRule = anim(t, [48, 72], [0, 1], EASE.MECH);

  return (
    <>
      <Watermark t={t} numeral="01" top={980} />

      {/* top matter */}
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
          Field Notes — Issue 04
        </span>
        <span
          style={{
            fontFamily: FONTS.mono,
            fontSize: 23,
            letterSpacing: '0.12em',
            color: COLORS.inkFaint,
          }}
        >
          01 / 06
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

      {/* accent + headline */}
      <div
        style={{
          position: 'absolute',
          top: 480,
          left: 84,
          width: 118,
          height: 9,
          background: COLORS.terracotta,
          transformOrigin: 'left center',
          transform: `scaleX(${accentIn})`,
        }}
      />
      <div style={{position: 'absolute', top: 524, left: 84, width: 940}}>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - line1) * 110}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 700,
              fontSize: 128,
              lineHeight: 1.05,
              letterSpacing: '-0.018em',
              color: COLORS.ink,
            }}
          >
            The Editorial
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - line2) * 110}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 700,
              fontSize: 128,
              lineHeight: 1.05,
              letterSpacing: '-0.018em',
              color: COLORS.ink,
            }}
          >
            Method<span style={{color: COLORS.terracotta}}>.</span>
          </div>
        </div>
      </div>

      {/* deck */}
      <div
        style={{
          position: 'absolute',
          top: 862,
          left: 84,
          width: 700,
          fontFamily: FONTS.sans,
          fontWeight: 400,
          fontSize: 33,
          lineHeight: 1.55,
          color: COLORS.inkSoft,
          opacity: subIn,
          transform: `translateY(${(1 - subIn) * 16}px)`,
        }}
      >
        Six scenes on craft, order, and measurement — rendered frame by frame in code.
      </div>

      {/* index */}
      <div
        style={{
          position: 'absolute',
          top: 1140,
          left: 84,
          width: 560,
          height: 1.5,
          background: COLORS.rule,
          transformOrigin: 'left center',
          transform: `scaleX(${listRule})`,
        }}
      />
      <div style={{position: 'absolute', top: 1172, left: 84, width: 560}}>
        {INDEX_ROWS.map(([num, label], j) => {
          const rowIn = anim(t, [56 + j * 5, 56 + j * 5 + 16], [0, 1], EASE.OUT);
          return (
            <div
              key={num}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 26,
                height: 58,
                borderBottom:
                  j < INDEX_ROWS.length - 1 ? '1px solid rgba(36,34,31,0.09)' : 'none',
                opacity: rowIn,
                transform: `translateX(${(1 - rowIn) * -14}px)`,
              }}
            >
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 22,
                  letterSpacing: '0.1em',
                  color: COLORS.inkFaint,
                  width: 40,
                }}
              >
                {num}
              </span>
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 500,
                  fontSize: 27,
                  color: COLORS.ink,
                }}
              >
                {label}
              </span>
            </div>
          );
        })}
      </div>

      {/* format note */}
      <div
        style={{
          position: 'absolute',
          top: 1560,
          right: 84,
          fontFamily: FONTS.mono,
          fontSize: 22,
          letterSpacing: '0.14em',
          color: COLORS.inkFaint,
          opacity: anim(t, [90, 110], [0, 1], EASE.OUT),
        }}
      >
        1080 × 1920 · 30 FPS
      </div>

      {/* small tactile chip bottom-left for balance */}
      <div
        style={{
          position: 'absolute',
          top: 1548,
          left: 84,
          display: 'flex',
          alignItems: 'center',
          gap: 14,
          padding: '14px 22px',
          background: COLORS.card,
          border: '1px solid rgba(36,34,31,0.08)',
          borderRadius: 14,
          boxShadow: SHADOW.soft,
          opacity: anim(t, [84, 104], [0, 1], EASE.OUT),
        }}
      >
        <span
          style={{
            width: 12,
            height: 12,
            borderRadius: 3,
            background: COLORS.terracotta,
            display: 'inline-block',
          }}
        />
        <span
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 600,
            fontSize: 23,
            letterSpacing: '0.12em',
            textTransform: 'uppercase',
            color: COLORS.inkSoft,
          }}
        >
          Now rendering
        </span>
      </div>
    </>
  );
};
