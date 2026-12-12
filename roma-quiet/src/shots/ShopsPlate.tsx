import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Caption, Fade, Plate, Rule} from '../ui';

/**
 * Plate iii — the mirror of plate ii: copy on the left, frame on the right.
 * Alternating sides is what makes a six-plate sequence read as a spread
 * rather than a slideshow.
 */
export const ShopsPlate: React.FC<{t: number; duration: number}> = ({t, duration}) => {
  const drift = anim(t, [0, duration], [1.10, 1.0], EASE.LINEAR);
  const frame = anim(t, [0, 26], [0, 1], EASE.DRIFT);
  const line = anim(t, [14, 56], [0, 1], EASE.SOFT);
  const body = anim(t, [40, 78], [0, 1], EASE.SOFT);
  const rule = anim(t, [30, 70], [0, 1], EASE.DRIFT);

  return (
    <>
      <div style={{position: 'absolute', top: 150, left: 132, width: 560}}>
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - line) * 104}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 600,
              fontSize: 88,
              lineHeight: 1.12,
              letterSpacing: '-0.02em',
              color: COLORS.ink,
            }}
          >
            The shops
          </div>
        </div>
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [24, 66], [0, 1], EASE.SOFT)) * 104}%)`,
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontWeight: 400,
              fontSize: 88,
              lineHeight: 1.12,
              letterSpacing: '-0.02em',
              color: COLORS.forest,
            }}
          >
            you know.
          </div>
        </div>

        <Rule progress={rule} style={{marginTop: 40, width: 360}} />

        <Fade
          t={t}
          delay={52}
          style={{
            marginTop: 34,
            fontFamily: FONTS.sans,
            fontWeight: 400,
            fontSize: 28,
            lineHeight: 1.6,
            color: COLORS.inkSoft,
            opacity: body,
          }}
        >
          Groceries, household bits, the thing you forgot. Picked up locally, brought over.
        </Fade>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 236,
          right: 132,
          width: 452,
          height: 700,
          overflow: 'hidden',
          clipPath: `inset(${(1 - frame) * 100}% 0 0 0)`,
        }}
      >
        <Plate src="sq-produce.jpg" scale={drift} style={{position: 'absolute', inset: 0}} />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: COLORS.deep,
            opacity: 0.14,
            mixBlendMode: 'multiply',
          }}
        />
      </div>

      <div style={{position: 'absolute', bottom: 96, left: 132}}>
        <Caption>iii. &nbsp;Shops</Caption>
      </div>
    </>
  );
};
