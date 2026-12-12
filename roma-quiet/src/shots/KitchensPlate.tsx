import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Caption, Fade, Plate} from '../ui';

/**
 * Plate ii — a photograph inside a printed frame, with the line set beside it.
 * The scale drift is slow enough to be felt rather than seen; that is the
 * whole difference between this cut and the brand film's punch-ins.
 */
export const KitchensPlate: React.FC<{t: number; duration: number}> = ({t, duration}) => {
  const drift = anim(t, [0, duration], [1.02, 1.12], EASE.LINEAR);
  const frame = anim(t, [0, 26], [0, 1], EASE.DRIFT);
  const line = anim(t, [14, 56], [0, 1], EASE.SOFT);
  const body = anim(t, [40, 78], [0, 1], EASE.SOFT);

  return (
    <>
      <div
        style={{
          position: 'absolute',
          top: 128,
          left: 132,
          width: 1056,
          height: 596,
          overflow: 'hidden',
          clipPath: `inset(${(1 - frame) * 100}% 0 0 0)`,
        }}
      >
        <Plate src="sq-kota.jpg" scale={drift} style={{position: 'absolute', inset: 0}} />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: COLORS.deep,
            opacity: 0.16,
            mixBlendMode: 'multiply',
          }}
        />
      </div>

      <div style={{position: 'absolute', top: 780, left: 132, right: 132}}>
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - line) * 104}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 600,
              fontSize: 92,
              lineHeight: 1.12,
              letterSpacing: '-0.02em',
              color: COLORS.ink,
            }}
          >
            The kitchens
          </div>
        </div>
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [24, 66], [0, 1], EASE.SOFT)) * 104}%)`,
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontWeight: 400,
              fontSize: 92,
              lineHeight: 1.12,
              letterSpacing: '-0.02em',
              color: COLORS.forest,
            }}
          >
            on your street.
          </div>
        </div>

        <Fade
          t={t}
          delay={52}
          style={{
            marginTop: 34,
            maxWidth: 860,
            fontFamily: FONTS.sans,
            fontWeight: 400,
            fontSize: 28,
            lineHeight: 1.55,
            color: COLORS.inkSoft,
            opacity: body,
          }}
        >
          The food you already know — kota, magwinya, a proper plate of pap and wors — from
          the kitchens a few blocks away.
        </Fade>
      </div>

      <div style={{position: 'absolute', bottom: 96, left: 132}}>
        <Caption>ii. &nbsp;Kitchens</Caption>
      </div>
    </>
  );
};
