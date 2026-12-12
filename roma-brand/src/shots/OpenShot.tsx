import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Kicker, Mark} from '../ui';
import {ChevronPattern, Glow} from '../pattern';
import {BEAT} from '../timeline';

/**
 * Bar 1 — the mark lands on the downbeat and the brand line assembles.
 * Nothing else moves: the first bar is the title card, and the score's intro
 * is deliberately sparse so this reads as a signature, not a slide.
 */
export const OpenShot: React.FC<{t: number; frame: number}> = ({t}) => {
  const markIn = anim(t, [0, 9], [0, 1], EASE.PUNCH);
  const markScale = anim(t, [0, 12], [1.24, 1], EASE.PUNCH);
  const rule = anim(t, [BEAT, BEAT + 10], [0, 1], EASE.SNAP);
  const line1 = anim(t, [BEAT, BEAT + 9], [0, 1], EASE.SNAP);
  const line2 = anim(t, [BEAT * 2, BEAT * 2 + 9], [0, 1], EASE.SNAP);
  const sub = anim(t, [BEAT * 2.5, BEAT * 2.5 + 12], [0, 1], EASE.OUT);

  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.deep, overflow: 'hidden'}}>
      <ChevronPattern opacity={0.16} size={200} fade="center" />
      <Glow top={200} left={110} size={900} opacity={0.26} />

      <div
        style={{
          position: 'absolute',
          top: 330,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          opacity: markIn,
          transform: `scale(${markScale})`,
        }}
      >
        <Mark size={300} />
      </div>

      <div
        style={{
          position: 'absolute',
          top: 700,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            width: 140,
            height: 5,
            background: COLORS.sage,
            transformOrigin: 'center',
            transform: `scaleX(${rule})`,
          }}
        />
      </div>

      <div style={{position: 'absolute', top: 760, left: 0, right: 0, textAlign: 'center', padding: '0 60px'}}>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - line1) * 108}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 132,
              lineHeight: 1.0,
              letterSpacing: '-0.035em',
              color: COLORS.white,
            }}
          >
            ROMA
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - line2) * 108}%)`,
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontWeight: 600,
              fontSize: 78,
              lineHeight: 1.16,
              color: COLORS.sage,
            }}
          >
            Bringing home to you.
          </div>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 220,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          opacity: sub,
        }}
      >
        <Kicker color="rgba(255,255,255,0.5)" size={24}>
          Pretoria Central
        </Kicker>
      </div>
    </div>
  );
};
