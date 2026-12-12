import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim} from '../ui';
import {ChevronPattern} from '../pattern';
import {ForkKnife, Cart, Bag} from '../icons';
import {BEAT} from '../timeline';

/**
 * Bar 8 — the three services from the deck (ROMA Food / Shopping / Errands).
 * Stated, not sold: this bar slows the film down and hands over to the end card.
 * No prices, no hours, no promises about speed — brand only.
 */
const SERVICES = [
  {icon: <ForkKnife size={62} color={COLORS.sage} strokeWidth={1.6} />, title: 'ROMA Food'},
  {icon: <Cart size={62} color={COLORS.sage} strokeWidth={1.6} />, title: 'ROMA Shopping'},
  {icon: <Bag size={62} color={COLORS.sage} strokeWidth={1.6} />, title: 'ROMA Errands'},
];

export const ServicesShot: React.FC<{t: number; frame: number}> = ({t}) => {
  const head = anim(t, [0, 8], [0, 1], EASE.SNAP);
  const foot = anim(t, [BEAT * 2.2, BEAT * 2.2 + 12], [0, 1], EASE.OUT);

  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.forest, overflow: 'hidden'}}>
      <ChevronPattern opacity={0.11} size={180} fade="center" />

      <div style={{position: 'absolute', top: 330, left: 72, right: 72}}>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - head) * 108}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 92,
              lineHeight: 1.06,
              letterSpacing: '-0.035em',
              color: COLORS.white,
            }}
          >
            One philosophy.
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [BEAT * 0.4, BEAT * 0.4 + 8], [0, 1], EASE.SNAP)) * 108}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 92,
              lineHeight: 1.06,
              letterSpacing: '-0.035em',
              color: COLORS.sage,
            }}
          >
            Practical services.
          </div>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          top: 720,
          left: 72,
          right: 72,
          display: 'flex',
          gap: 20,
        }}
      >
        {SERVICES.map((s, i) => {
          const at = BEAT * (0.9 + i * 0.5);
          const p = anim(t, [at, at + 12], [0, 1], EASE.PUNCH);
          return (
            <div
              key={s.title}
              style={{
                flex: 1,
                padding: '46px 22px 40px',
                borderRadius: 32,
                background: 'rgba(15,58,45,0.72)',
                border: `1.5px solid ${COLORS.whiteFaint}`,
                textAlign: 'center',
                opacity: p,
                transform: `translateY(${(1 - p) * 40}px) scale(${0.92 + p * 0.08})`,
              }}
            >
              <div style={{display: 'flex', justifyContent: 'center', marginBottom: 28, transform: 'scale(1.45)'}}>
                {s.icon}
              </div>
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 800,
                  fontSize: 26,
                  lineHeight: 1.25,
                  letterSpacing: '-0.01em',
                  color: COLORS.white,
                }}
              >
                {s.title}
              </div>
            </div>
          );
        })}
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 400,
          left: 72,
          right: 72,
          textAlign: 'center',
          opacity: foot,
          transform: `translateY(${(1 - foot) * 20}px)`,
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontWeight: 600,
          fontSize: 50,
          lineHeight: 1.35,
          color: COLORS.whiteSoft,
        }}
      >
        It starts with a few.
        <br />
        It grows when
        <br />
        we all play our part.
      </div>
    </div>
  );
};
