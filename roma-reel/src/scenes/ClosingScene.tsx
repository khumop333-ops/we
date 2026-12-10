import React from 'react';
import {interpolate} from 'remotion';
import {anim} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/**
 * Scene 06 — closing CTA: the domain, the hours, the brand sign-off.
 * Stays frozen while the camera pulls back to reveal the layout.
 */
export const ClosingScene: React.FC<{t: number}> = ({t}) => {
  const kickerIn = anim(t, [4, 22], [0, 1], EASE.OUT);
  const ruleIn = anim(t, [10, 32], [0, 1], EASE.MECH);
  const line1 = anim(t, [16, 46], [0, 1], EASE.MECH);
  const line2 = anim(t, [28, 58], [0, 1], EASE.MECH);
  const subIn = anim(t, [50, 70], [0, 1], EASE.OUT);
  const hairIn = anim(t, [58, 78], [0, 1], EASE.MECH);
  const footIn = anim(t, [64, 84], [0, 1], EASE.OUT);

  return (
    <>
      <div
        style={{
          position: 'absolute',
          top: 540,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: FONTS.sans,
          fontWeight: 700,
          fontSize: 24,
          letterSpacing: '0.24em',
          textTransform: 'uppercase',
          color: COLORS.inkFaint,
          opacity: kickerIn,
          transform: `translateY(${(1 - kickerIn) * 10}px)`,
        }}
      >
        06 · Roma
      </div>

      <div
        style={{
          position: 'absolute',
          top: 632,
          left: '50%',
          marginLeft: -59,
          width: 118,
          height: 9,
          background: COLORS.primary,
          transformOrigin: 'center',
          transform: `scaleX(${ruleIn})`,
        }}
      />

      <div style={{position: 'absolute', top: 704, left: 0, right: 0, textAlign: 'center'}}>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - line1) * 110}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 700,
              fontSize: 96,
              lineHeight: 1.14,
              letterSpacing: '-0.015em',
              color: COLORS.ink,
            }}
          >
            Find us at
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - line2) * 110}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 700,
              fontSize: 104,
              lineHeight: 1.14,
              letterSpacing: '-0.015em',
              color: COLORS.primary,
            }}
          >
            roma.africa<span style={{color: COLORS.green}}>.</span>
          </div>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 1032,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: FONTS.sans,
          fontWeight: 400,
          fontSize: 30,
          color: COLORS.inkSoft,
          opacity: subIn,
          transform: `translateY(${(1 - subIn) * 14}px)`,
        }}
      >
        Pretoria Central · Open 08:00–18:00 daily
      </div>

      <div
        style={{
          position: 'absolute',
          top: 1156,
          left: '50%',
          marginLeft: -230,
          width: 460,
          height: 1.5,
          background: COLORS.rule,
          transformOrigin: 'center',
          transform: `scaleX(${hairIn})`,
        }}
      />

      <div
        style={{
          position: 'absolute',
          top: 1198,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: FONTS.mono,
          fontSize: 22,
          letterSpacing: '0.2em',
          color: COLORS.inkFaint,
          opacity: footIn,
        }}
      >
        ROMA · LOCAL FOOD DELIVERY · PRETORIA CENTRAL
      </div>

      {/* brand-colour squares */}
      <div
        style={{
          position: 'absolute',
          top: 1330,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          gap: 18,
        }}
      >
        {[0, 1, 2].map((i) => {
          const d = interpolate(t, [86 + i * 6, 100 + i * 6], [0, 1], {
            ...clamp,
            easing: EASE.RISE,
          });
          const color = i === 0 ? COLORS.green : i === 1 ? COLORS.primary : COLORS.gold;
          return (
            <span
              key={i}
              style={{
                width: 14,
                height: 14,
                borderRadius: 4,
                background: color,
                opacity: d,
                transform: `scale(${d})`,
                display: 'inline-block',
              }}
            />
          );
        })}
      </div>
    </>
  );
};
