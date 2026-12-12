import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Caption, Fade, Lift, Mark, Rule} from '../ui';

/**
 * Plate i — the mark, then the line. Deliberately the slowest open of the
 * three films: nothing arrives until ~0.7 s, and the serif settles rather
 * than lands.
 */
export const TitlePlate: React.FC<{t: number}> = ({t}) => {
  const mark = anim(t, [6, 40], [0, 1], EASE.SOFT);
  const rule = anim(t, [34, 72], [0, 1], EASE.DRIFT);
  const line = anim(t, [30, 78], [0, 1], EASE.SOFT);
  const sub = anim(t, [62, 88], [0, 1], EASE.SOFT);

  return (
    <>
      <div
        style={{
          position: 'absolute',
          top: 168,
          left: 132,
          opacity: mark,
          transform: `translateY(${(1 - mark) * 14}px)`,
        }}
      >
        <Mark size={132} />
      </div>

      <div style={{position: 'absolute', top: 420, left: 132, right: 132}}>
        <Lift
          t={t}
          delay={30}
          style={{
            fontFamily: FONTS.serif,
            fontWeight: 600,
            fontSize: 118,
            lineHeight: 1.1,
            letterSpacing: '-0.02em',
            color: COLORS.ink,
          }}
        >
          Bringing home
        </Lift>
        <div style={{overflow: 'hidden', padding: '0.16em 0 0.2em'}}>
          <div
            style={{
              transform: `translateY(${(1 - line) * 104}%)`,
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontWeight: 400,
              fontSize: 118,
              lineHeight: 1.1,
              letterSpacing: '-0.02em',
              color: COLORS.forest,
            }}
          >
            to you.
          </div>
        </div>

        <Rule progress={rule} style={{marginTop: 54, width: 420}} />

        <Fade
          t={t}
          delay={62}
          style={{
            marginTop: 30,
            fontFamily: FONTS.sans,
            fontWeight: 500,
            fontSize: 27,
            letterSpacing: '0.02em',
            color: COLORS.inkSoft,
            opacity: sub,
          }}
        >
          Local kitchens, shops and essentials. Pretoria Central.
        </Fade>
      </div>

      <div style={{position: 'absolute', bottom: 96, left: 132}}>
        <Caption>i. &nbsp;Roma</Caption>
      </div>
    </>
  );
};
