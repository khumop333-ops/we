import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Caption, Rule} from '../ui';

/**
 * Plate v — a printed list. No icons, no cards, no shadows: just rules and
 * type, the way the deck's customer-audience table is set. This plate is the
 * quiet heart of the cut and the reason it reads as brand rather than promo.
 */
const ROWS = [
  {left: 'ROMA Food', right: 'Street food, meals'},
  {left: 'ROMA Shopping', right: 'Groceries, staples'},
  {left: 'ROMA Errands', right: 'Everyday essentials'},
];

export const ListPlate: React.FC<{t: number; duration: number}> = ({t, duration}) => {
  const head = anim(t, [0, 30], [0, 1], EASE.SOFT);
  const headRule = anim(t, [18, 56], [0, 1], EASE.DRIFT);
  const drift = anim(t, [0, duration], [0, 1], EASE.LINEAR);

  return (
    <>
      <div style={{position: 'absolute', top: 190, left: 132, right: 132}}>
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - head) * 104}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 600,
              fontSize: 96,
              lineHeight: 1.1,
              letterSpacing: '-0.02em',
              color: COLORS.ink,
            }}
          >
            Three ways
          </div>
        </div>
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [16, 54], [0, 1], EASE.SOFT)) * 104}%)`,
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontWeight: 400,
              fontSize: 96,
              lineHeight: 1.1,
              letterSpacing: '-0.02em',
              color: COLORS.forest,
            }}
          >
            we can help.
          </div>
        </div>

        <Rule progress={headRule} style={{marginTop: 56}} />

        {ROWS.map((row, i) => {
          const at = 40 + i * 16;
          const rowIn = anim(t, [at, at + 30], [0, 1], EASE.SOFT);
          const ruleIn = anim(t, [at + 6, at + 40], [0, 1], EASE.DRIFT);
          return (
            <div key={row.left} style={{opacity: rowIn}}>
              <div
                style={{
                  display: 'flex',
                  alignItems: 'baseline',
                  justifyContent: 'space-between',
                  paddingTop: 34,
                  paddingBottom: 26,
                  transform: `translateY(${(1 - rowIn) * 16}px)`,
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontWeight: 700,
                    fontSize: 40,
                    letterSpacing: '-0.01em',
                    color: COLORS.ink,
                  }}
                >
                  {row.left}
                </span>
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontWeight: 400,
                    fontSize: 26,
                    color: COLORS.inkSoft,
                    textAlign: 'right',
                  }}
                >
                  {row.right}
                </span>
              </div>
              <Rule progress={ruleIn} />
            </div>
          );
        })}
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 176,
          left: 132,
          right: 132,
          opacity: anim(t, [96, 130], [0, 1], EASE.SOFT),
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontSize: 30,
          color: COLORS.inkFaint,
        }}
      >
        Ordered online. Confirmed on WhatsApp.
      </div>

      <div style={{position: 'absolute', bottom: 96, left: 132}}>
        <Caption>v. &nbsp;Services</Caption>
      </div>
    </>
  );
};
