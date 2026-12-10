import React from 'react';
import {interpolate} from 'remotion';
import {anim, SceneHeader, Watermark} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const INDEX = ['Browse', 'Search', 'Order', 'Pay', 'Hours', 'Roma'];

const CHIPS = [
  {label: 'OPEN 08–18 DAILY', dot: COLORS.gold},
  {label: 'EFT · CASH', dot: COLORS.green},
  {label: 'NO APP TO INSTALL', dot: COLORS.primary},
];

/**
 * Scene 01 — brand title: Roma, Pretoria Central, with the film index.
 */
export const TitleScene: React.FC<{t: number}> = ({t}) => {
  const kickerIn = anim(t, [4, 22], [0, 1], EASE.OUT);
  const ruleIn = anim(t, [10, 34], [0, 1], EASE.MECH);
  const line1 = anim(t, [16, 48], [0, 1], EASE.MECH);
  const line2 = anim(t, [30, 62], [0, 1], EASE.MECH);
  const deckIn = anim(t, [54, 76], [0, 1], EASE.OUT);
  const hairIn = anim(t, [60, 84], [0, 1], EASE.MECH);

  return (
    <>
      <Watermark t={t} numeral="01" top={980} />
      <SceneHeader
        t={t}
        left="Roma · Pretoria Central"
        right="01 / 06"
        title={null}
      />

      {/* headline */}
      <div style={{position: 'absolute', top: 380, left: 84, right: 84}}>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - line1) * 110}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 700,
              fontSize: 128,
              lineHeight: 1.08,
              letterSpacing: '-0.01em',
              color: COLORS.ink,
            }}
          >
            Roma<span style={{color: COLORS.primary}}>.</span>
          </div>
        </div>
        <div style={{overflow: 'hidden', marginTop: 8}}>
          <div
            style={{
              transform: `translateY(${(1 - line2) * 110}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 700,
              fontSize: 128,
              lineHeight: 1.08,
              letterSpacing: '-0.01em',
              color: COLORS.primary,
            }}
          >
            Delivered.
          </div>
        </div>
        {/* accent rule */}
        <div
          style={{
            marginTop: 44,
            width: 132,
            height: 9,
            background: COLORS.green,
            transformOrigin: 'left center',
            transform: `scaleX(${ruleIn})`,
          }}
        />
        {/* deck */}
        <div
          style={{
            marginTop: 40,
            maxWidth: 860,
            fontFamily: FONTS.sans,
            fontWeight: 400,
            fontSize: 33,
            lineHeight: 1.5,
            color: COLORS.inkSoft,
            opacity: deckIn,
            transform: `translateY(${(1 - deckIn) * 16}px)`,
          }}
        >
          Local favourites from Pretoria Central kitchens — ordered online, no app to
          install.
        </div>
      </div>

      {/* index */}
      <div style={{position: 'absolute', top: 950, left: 84, width: 700}}>
        <div
          style={{
            height: 1.5,
            background: COLORS.rule,
            transformOrigin: 'left center',
            transform: `scaleX(${hairIn})`,
          }}
        />
        {INDEX.map((label, i) => {
          const rowIn = anim(t, [66 + i * 7, 66 + i * 7 + 20], [0, 1], EASE.RISE);
          return (
            <div
              key={label}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 28,
                height: 64,
                borderBottom: '1px solid rgba(20,56,38,0.10)',
                opacity: rowIn,
                transform: `translateX(${(1 - rowIn) * -30}px)`,
              }}
            >
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontWeight: 400,
                  fontSize: 24,
                  color: COLORS.inkFaint,
                  width: 44,
                }}
              >
                {String(i + 1).padStart(2, '0')}
              </span>
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 500,
                  fontSize: 32,
                  color: COLORS.ink,
                }}
              >
                {label}
              </span>
              <span
                style={{
                  marginLeft: 'auto',
                  width: 8,
                  height: 8,
                  borderRadius: 2,
                  background: i === 5 ? COLORS.primary : COLORS.ruleFaint,
                }}
              />
            </div>
          );
        })}
      </div>

      {/* chips + specs */}
      <div style={{position: 'absolute', top: 1400, left: 84, display: 'flex', gap: 16}}>
        {CHIPS.map((c, i) => {
          const chipIn = anim(t, [110 + i * 8, 110 + i * 8 + 20], [0, 1], EASE.RISE);
          return (
            <span
              key={c.label}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 12,
                fontFamily: FONTS.sans,
                fontWeight: 600,
                fontSize: 23,
                letterSpacing: '0.06em',
                color: COLORS.ink,
                background: COLORS.card,
                border: '1.5px solid rgba(20,56,38,0.12)',
                borderRadius: 999,
                padding: '15px 26px',
                boxShadow: '0 8px 20px rgba(20,56,38,0.07)',
                opacity: chipIn,
                transform: `translateY(${(1 - chipIn) * 16}px)`,
              }}
            >
              <span
                style={{width: 10, height: 10, borderRadius: 3, background: c.dot}}
              />
              {c.label}
            </span>
          );
        })}
      </div>
    </>
  );
};
