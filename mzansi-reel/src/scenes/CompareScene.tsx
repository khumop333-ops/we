import React from 'react';
import {interpolate} from 'remotion';
import {SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS, SHADOW} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const CHAINS = ['Shoprite', 'Checkers', 'Pick n Pay', 'Boxer', 'Woolworths', 'SPAR'];

/** Seed-catalog example prices — Ricoffy 750g (see marketing data guard). */
const OPTIONS = [
  {store: 'Shoprite', price: 99.99},
  {store: 'Pick n Pay', price: 109.99},
  {store: 'Boxer', price: 96.99, winner: true},
];
const MAX = 115;

/**
 * Scene 03 — comparison: six chains as tactile chips, then a three-way
 * price face-off with a winning bar and the seed-catalog saving.
 */
export const CompareScene: React.FC<{t: number}> = ({t}) => {
  const saveIn = interpolate(t, [74, 94], [0, 1], {...clamp, easing: EASE.SNAP});

  return (
    <>
      <Watermark t={t} numeral="03" top={1450} />
      <SceneHeader
        t={t}
        left="03 · Compare"
        right="6 chains"
        title={
          <>
            Side by <span style={{color: COLORS.emerald}}>side.</span>
          </>
        }
      />

      {/* chain chips */}
      <div
        style={{
          position: 'absolute',
          top: 456,
          left: 84,
          width: 912,
          display: 'flex',
          flexWrap: 'wrap',
          gap: 16,
        }}
      >
        {CHAINS.map((c, i) => {
          const pop = interpolate(t, [6 + i * 5, 6 + i * 5 + 16], [0, 1], {
            ...clamp,
            easing: EASE.RISE,
          });
          return (
            <span
              key={c}
              style={{
                boxSizing: 'border-box',
                width: 293,
                height: 84,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 14,
                background: COLORS.card,
                border: '1px solid rgba(36,34,31,0.08)',
                borderRadius: 16,
                boxShadow: SHADOW.soft,
                fontFamily: FONTS.sans,
                fontWeight: 600,
                fontSize: 26,
                color: COLORS.ink,
                opacity: pop,
                transform: `translateY(${(1 - pop) * 22}px) scale(${0.94 + 0.06 * pop})`,
              }}
            >
              <span
                style={{
                  width: 12,
                  height: 12,
                  borderRadius: 4,
                  background: COLORS.emerald,
                  display: 'inline-block',
                }}
              />
              {c}
            </span>
          );
        })}
      </div>

      {/* price face-off */}
      <div
        style={{
          position: 'absolute',
          top: 700,
          left: 84,
          width: 912,
          display: 'flex',
          gap: 16,
        }}
      >
        {OPTIONS.map((o, i) => {
          const cardIn = interpolate(t, [38 + i * 9, 38 + i * 9 + 20], [0, 1], {
            ...clamp,
            easing: EASE.RISE,
          });
          const barIn = interpolate(t, [54 + i * 9, 54 + i * 9 + 26], [0, 1], {
            ...clamp,
            easing: EASE.MECH,
          });
          const w = (o.price / MAX) * 100;
          return (
            <div
              key={o.store}
              style={{
                boxSizing: 'border-box',
                flex: 1,
                background: COLORS.card,
                border: o.winner
                  ? `2px solid ${COLORS.emerald}`
                  : '1px solid rgba(36,34,31,0.08)',
                borderRadius: 20,
                boxShadow: o.winner ? SHADOW.lift : SHADOW.soft,
                padding: '30px 24px 26px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 18,
                opacity: cardIn,
                transform: `translateY(${(1 - cardIn) * 40}px)`,
                position: 'relative',
              }}
            >
              {o.winner ? (
                <span
                  style={{
                    position: 'absolute',
                    top: -16,
                    fontFamily: FONTS.mono,
                    fontWeight: 500,
                    fontSize: 18,
                    letterSpacing: '0.1em',
                    color: '#FFFFFF',
                    background: COLORS.emerald,
                    borderRadius: 999,
                    padding: '8px 18px',
                    boxShadow: '0 8px 18px rgba(5,150,105,0.35)',
                    opacity: saveIn,
                    transform: `scale(${0.7 + 0.3 * saveIn})`,
                  }}
                >
                  BEST PRICE
                </span>
              ) : null}
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 600,
                  fontSize: 24,
                  color: COLORS.inkSoft,
                  marginTop: o.winner ? 6 : 0,
                }}
              >
                {o.store}
              </span>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontWeight: 500,
                  fontSize: 42,
                  color: o.winner ? COLORS.emeraldDeep : COLORS.ink,
                }}
              >
                R{o.price.toFixed(2)}
              </span>
              <div
                style={{
                  width: '100%',
                  height: 12,
                  borderRadius: 7,
                  background: 'rgba(36,34,31,0.08)',
                  overflow: 'hidden',
                }}
              >
                <div
                  style={{
                    height: '100%',
                    width: `${w * barIn}%`,
                    borderRadius: 7,
                    background: o.winner ? COLORS.emerald : COLORS.inkFaint,
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {/* saving pill */}
      <div
        style={{
          position: 'absolute',
          top: 1122,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        <span
          style={{
            fontFamily: FONTS.mono,
            fontWeight: 500,
            fontSize: 30,
            letterSpacing: '0.06em',
            color: COLORS.emeraldDeep,
            background: 'rgba(5,150,105,0.12)',
            border: '1.5px solid rgba(5,150,105,0.4)',
            borderRadius: 999,
            padding: '16px 34px',
            opacity: saveIn,
            transform: `translateY(${(1 - saveIn) * 16}px)`,
          }}
        >
          SAVE R13.00 — SAME COFFEE
        </span>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 1216,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: FONTS.mono,
          fontSize: 20,
          letterSpacing: '0.08em',
          color: COLORS.inkFaint,
          opacity: interpolate(t, [86, 104], [0, 1], clamp),
        }}
      >
        Example prices · check this week in-app
      </div>

      <StatStrip
        t={t}
        top={1372}
        items={['6 CHAINS', 'LOYALTY AWARE', 'MULTI-BUY']}
        delay={100}
      />
    </>
  );
};
