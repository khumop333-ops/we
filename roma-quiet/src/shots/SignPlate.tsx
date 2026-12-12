import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Caption, Fade, Mark, Rule} from '../ui';

/**
 * Plate vi — the sign-off, set like a colophon: mark, one line, the domain,
 * and nothing else. Held long enough for the piano to ring out underneath.
 */
export const SignPlate: React.FC<{t: number}> = ({t}) => {
  const mark = anim(t, [0, 34], [0, 1], EASE.SOFT);
  const line = anim(t, [12, 52], [0, 1], EASE.SOFT);
  const rule = anim(t, [40, 76], [0, 1], EASE.DRIFT);
  const domain = anim(t, [56, 88], [0, 1], EASE.SOFT);

  return (
    <>
      <div
        style={{
          position: 'absolute',
          top: 300,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          opacity: mark,
          transform: `translateY(${(1 - mark) * 16}px)`,
        }}
      >
        <Mark size={168} />
      </div>

      <div
        style={{
          position: 'absolute',
          top: 556,
          left: 0,
          right: 0,
          textAlign: 'center',
          padding: '0 132px',
        }}
      >
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - line) * 104}%)`,
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontWeight: 400,
              fontSize: 104,
              lineHeight: 1.15,
              letterSpacing: '-0.02em',
              color: COLORS.ink,
            }}
          >
            Bringing home
          </div>
        </div>
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [26, 64], [0, 1], EASE.SOFT)) * 104}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 600,
              fontSize: 104,
              lineHeight: 1.15,
              letterSpacing: '-0.02em',
              color: COLORS.forest,
            }}
          >
            to you.
          </div>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 856,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        <Rule progress={rule} style={{width: 220}} />
      </div>

      <Fade
        t={t}
        delay={56}
        duration={32}
        style={{
          position: 'absolute',
          top: 918,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: FONTS.sans,
          fontWeight: 700,
          fontSize: 40,
          letterSpacing: '0.18em',
          color: COLORS.deep,
          opacity: domain,
        }}
      >
        ROMA.AFRICA
      </Fade>

      <div style={{position: 'absolute', bottom: 96, left: 0, right: 0, textAlign: 'center'}}>
        <Caption>vi. &nbsp;Roma · Pretoria Central</Caption>
      </div>
    </>
  );
};
