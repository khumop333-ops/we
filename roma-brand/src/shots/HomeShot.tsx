import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Photo} from '../ui';
import {BEAT} from '../timeline';

/**
 * Bar 5 — "to your door." The emotional turn: we leave the street and land
 * at a threshold. Shot wide and quiet so the promise sits on its own.
 */
export const HomeShot: React.FC<{t: number; frame: number}> = ({t}) => {
  const push = anim(t, [0, 72], [1.0, 1.14], EASE.LINEAR);
  const lineA = anim(t, [0, 8], [0, 1], EASE.SNAP);
  const lineB = anim(t, [BEAT * 0.6, BEAT * 0.6 + 8], [0, 1], EASE.SNAP);
  const rule = anim(t, [BEAT * 1.2, BEAT * 2.0], [0, 1], EASE.GLIDE);
  const foot = anim(t, [BEAT * 2.2, BEAT * 3.0], [0, 1], EASE.OUT);

  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.deep, overflow: 'hidden'}}>
      <Photo src="magwinya.jpg" grade={0.72} scale={push} blur={2} />

      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          alignItems: 'center',
          padding: '0 60px',
        }}
      >
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - lineA) * 108}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 104,
              lineHeight: 1.04,
              letterSpacing: '-0.035em',
              color: COLORS.white,
              textAlign: 'center',
            }}
          >
            Brought
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - lineB) * 108}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 104,
              lineHeight: 1.04,
              letterSpacing: '-0.035em',
              color: COLORS.sage,
              textAlign: 'center',
            }}
          >
            home.
          </div>
        </div>

        <div
          style={{
            marginTop: 46,
            width: 260,
            height: 3,
            background: COLORS.sage,
            transformOrigin: 'center',
            transform: `scaleX(${rule})`,
          }}
        />

        <div
          style={{
            marginTop: 42,
            fontFamily: FONTS.serif,
            fontStyle: 'italic',
            fontWeight: 600,
            fontSize: 52,
            color: COLORS.whiteSoft,
            textAlign: 'center',
            opacity: foot,
            transform: `translateY(${(1 - foot) * 20}px)`,
          }}
        >
          Wherever, whenever.
        </div>
      </div>
    </div>
  );
};
