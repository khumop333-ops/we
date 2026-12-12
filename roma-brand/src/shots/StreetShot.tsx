import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Photo, SpeedBand} from '../ui';
import {BEAT} from '../timeline';

/**
 * Bar 2 — the street. Vertical type rides a slow push-in on the braai shot:
 * the film's establishing image, and the only place the word PRETORIA lands
 * as a graphic rather than a caption.
 */
export const StreetShot: React.FC<{t: number; frame: number}> = ({t}) => {
  const push = anim(t, [0, 72], [1.16, 1.02], EASE.LINEAR);
  const band = anim(t, [BEAT * 0.2, BEAT * 2.2], [0, 1], EASE.GLIDE);
  const vert = anim(t, [0, 10], [0, 1], EASE.SNAP);
  const words = ['YOUR', 'STREET.', 'YOUR SHOPS.', 'YOUR FOOD.'];

  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.deep, overflow: 'hidden'}}>
      <Photo src="braai.jpg" grade={0.55} scale={push} />

      <SpeedBand progress={band} color={COLORS.sage} opacity={0.9} />

      {/* vertical kicker, hangs off the right edge */}
      <div
        style={{
          position: 'absolute',
          top: 210,
          right: 62,
          transform: `translateY(${(1 - vert) * -40}px)`,
          opacity: vert,
          writingMode: 'vertical-rl',
          fontFamily: FONTS.sans,
          fontWeight: 700,
          fontSize: 26,
          letterSpacing: '0.42em',
          color: COLORS.sage,
        }}
      >
        PRETORIA CENTRAL
      </div>

      {/* stacked statement, one line per beat */}
      <div style={{position: 'absolute', bottom: 300, left: 72, right: 72}}>
        {words.map((w, i) => {
          const at = BEAT * (0.5 + i * 0.9);
          const p = anim(t, [at, at + 8], [0, 1], EASE.SNAP);
          const isLast = i === words.length - 1;
          return (
            <div key={w} style={{overflow: 'hidden'}}>
              <div
                style={{
                  transform: `translateY(${(1 - p) * 106}%)`,
                  fontFamily: FONTS.sans,
                  fontWeight: 900,
                  fontSize: isLast ? 116 : 96,
                  lineHeight: 1.02,
                  letterSpacing: '-0.035em',
                  color: isLast ? COLORS.sage : COLORS.white,
                  textShadow: '0 10px 40px rgba(6,32,24,0.6)',
                }}
              >
                {w}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
