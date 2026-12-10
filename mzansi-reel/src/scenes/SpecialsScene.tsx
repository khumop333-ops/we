import React from 'react';
import {interpolate} from 'remotion';
import {Card, SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

type Deal = {
  store: string;
  item: string;
  price: string;
  tag: string;
  urgent?: boolean;
};

/** Example specials drawn from the seed catalogue (see marketing data guard). */
const DEALS: Deal[] = [
  {store: 'BOXER', item: 'Nescafé Ricoffy 750g', price: 'R96.99', tag: 'ENDS SUN', urgent: true},
  {store: 'SHOPRITE', item: 'Ace Super Maize 10kg', price: 'R104.99', tag: 'XTRA SAVINGS'},
  {store: 'PICK N PAY', item: 'Country Fresh 1.8L ×2', price: 'R125.98', tag: 'SMART SHOPPER'},
  {store: 'SPAR', item: 'Country Fresh 1.8L ×2', price: 'R120.00', tag: 'SPAR REWARDS'},
];

/**
 * Scene 02 — the specials board: this week's deals gathered on one screen,
 * with loyalty tags, urgency, and the multi-buy chips.
 */
export const SpecialsScene: React.FC<{t: number}> = ({t}) => {
  const badgePulse = 0.55 + 0.45 * (0.5 + 0.5 * Math.sin(t / 5));

  return (
    <>
      <Watermark t={t} numeral="02" top={1430} />
      <SceneHeader
        t={t}
        left="02 · Specials"
        right="This week"
        title={
          <>
            One <span style={{color: COLORS.emerald}}>screen.</span>
          </>
        }
      />

      <Card t={t} delay={2} style={{left: 84, top: 452, width: 912, padding: 44}}>
        {/* card header */}
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 600,
              fontSize: 30,
              color: COLORS.ink,
              letterSpacing: '-0.01em',
            }}
          >
            Top specials
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontWeight: 500,
              fontSize: 22,
              color: COLORS.emerald,
              background: 'rgba(5,150,105,0.12)',
              padding: '9px 20px',
              borderRadius: 999,
              letterSpacing: '0.1em',
              display: 'flex',
              alignItems: 'center',
              gap: 10,
            }}
          >
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: 5,
                background: COLORS.emerald,
                opacity: badgePulse,
                display: 'inline-block',
              }}
            />
            THIS WEEK
          </span>
        </div>
        <div style={{height: 1, background: 'rgba(36,34,31,0.10)', margin: '30px 0 6px'}} />

        {/* deal rows */}
        {DEALS.map((d, i) => {
          const rowIn = interpolate(t, [8 + i * 8, 8 + i * 8 + 20], [0, 1], {
            ...clamp,
            easing: EASE.RISE,
          });
          const tagIn = interpolate(t, [26 + i * 8, 26 + i * 8 + 16], [0, 1], {
            ...clamp,
            easing: EASE.SNAP,
          });
          return (
            <div
              key={d.store + d.item}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                height: 112,
                borderBottom:
                  i < DEALS.length - 1 ? '1px solid rgba(36,34,31,0.09)' : 'none',
                opacity: rowIn,
                transform: `translateX(${(1 - rowIn) * -40}px)`,
              }}
            >
              <div>
                <div
                  style={{
                    fontFamily: FONTS.sans,
                    fontWeight: 600,
                    fontSize: 21,
                    letterSpacing: '0.16em',
                    color: COLORS.inkFaint,
                    marginBottom: 8,
                  }}
                >
                  {d.store}
                </div>
                <div
                  style={{
                    fontFamily: FONTS.sans,
                    fontWeight: 500,
                    fontSize: 30,
                    color: COLORS.ink,
                  }}
                >
                  {d.item}
                </div>
              </div>
              <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 10}}>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontWeight: 500,
                    fontSize: 34,
                    color: COLORS.emeraldDeep,
                  }}
                >
                  {d.price}
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontWeight: 500,
                    fontSize: 18,
                    letterSpacing: '0.1em',
                    color: d.urgent ? COLORS.rose : COLORS.emerald,
                    border: `1.5px solid ${d.urgent ? COLORS.rose : COLORS.emerald}`,
                    borderRadius: 8,
                    padding: '5px 12px',
                    opacity: tagIn,
                    transform: `scale(${0.8 + 0.2 * tagIn})`,
                  }}
                >
                  {d.tag}
                </span>
              </div>
            </div>
          );
        })}

        {/* data guard note */}
        <div
          style={{
            marginTop: 24,
            fontFamily: FONTS.mono,
            fontSize: 20,
            letterSpacing: '0.06em',
            color: COLORS.inkFaint,
            opacity: animNote(t),
          }}
        >
          Example prices · check this week in-app
        </div>
      </Card>

      {/* multi-buy chips */}
      <div style={{position: 'absolute', top: 1188, left: 84, display: 'flex', gap: 16}}>
        {['2 FOR R62', '4 FOR R60', 'MULTI-BUY'].map((c, i) => {
          const chipIn = interpolate(t, [74 + i * 7, 74 + i * 7 + 16], [0, 1], {
            ...clamp,
            easing: EASE.RISE,
          });
          return (
            <span
              key={c}
              style={{
                fontFamily: FONTS.mono,
                fontWeight: 500,
                fontSize: 24,
                letterSpacing: '0.08em',
                color: i < 2 ? COLORS.rose : COLORS.inkSoft,
                background: COLORS.card,
                border: `1.5px solid ${i < 2 ? 'rgba(225,29,72,0.45)' : 'rgba(36,34,31,0.14)'}`,
                borderRadius: 12,
                padding: '14px 22px',
                boxShadow: '0 8px 20px rgba(36,34,31,0.08)',
                opacity: chipIn,
                transform: `translateY(${(1 - chipIn) * 18}px)`,
              }}
            >
              {c}
            </span>
          );
        })}
      </div>

      <StatStrip
        t={t}
        top={1372}
        items={['43 PRODUCTS', '8 CHAINS', '90 DAYS']}
        delay={96}
      />
    </>
  );
};

const animNote = (t: number) =>
  interpolate(t, [64, 84], [0, 1], {...clamp, easing: EASE.OUT});
