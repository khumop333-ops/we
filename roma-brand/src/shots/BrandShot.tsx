import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Kicker, Mark} from '../ui';
import {ChevronPattern, Glow} from '../pattern';
import {BEAT} from '../timeline';

/**
 * Bar 9 + tail — the sign-off. No numbers, no hours, no prices: this cut is
 * brand awareness, so the end card is the mark, the line and the domain.
 */
export const BrandShot: React.FC<{t: number; frame: number}> = ({t, frame}) => {
  const markIn = anim(t, [0, 9], [0, 1], EASE.PUNCH);
  const markScale = anim(t, [0, 14], [1.3, 1], EASE.PUNCH);
  const rule = anim(t, [BEAT * 0.6, BEAT * 1.4], [0, 1], EASE.GLIDE);
  const line1 = anim(t, [BEAT * 0.8, BEAT * 0.8 + 8], [0, 1], EASE.SNAP);
  const line2 = anim(t, [BEAT * 1.4, BEAT * 1.4 + 8], [0, 1], EASE.SNAP);
  const domain = anim(t, [BEAT * 2.2, BEAT * 2.2 + 12], [0, 1], EASE.OUT);
  const foot = anim(t, [BEAT * 2.8, BEAT * 2.8 + 12], [0, 1], EASE.OUT);

  // gentle breathing after the music stops, so the hold isn't dead
  const breathe = 1 + Math.sin(frame / 26) * 0.006;

  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.deep, overflow: 'hidden'}}>
      <ChevronPattern opacity={0.14} size={200} fade="center" />
      <Glow top={140} left={120} size={940} opacity={0.24} />

      <div style={{position: 'absolute', inset: 0, transform: `scale(${breathe})`, transformOrigin: '50% 46%'}}>
        <div
          style={{
            position: 'absolute',
            top: 400,
            left: 0,
            right: 0,
            display: 'flex',
            justifyContent: 'center',
            opacity: markIn,
            transform: `scale(${markScale})`,
          }}
        >
          <Mark size={330} />
        </div>

        <div style={{position: 'absolute', top: 800, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
          <div
            style={{
              width: 150,
              height: 5,
              background: COLORS.sage,
              transformOrigin: 'center',
              transform: `scaleX(${rule})`,
            }}
          />
        </div>

        <div style={{position: 'absolute', top: 858, left: 0, right: 0, textAlign: 'center', padding: '0 60px'}}>
          <div style={{overflow: 'hidden'}}>
            <div
              style={{
                transform: `translateY(${(1 - line1) * 108}%)`,
                fontFamily: FONTS.sans,
                fontWeight: 900,
                fontSize: 92,
                lineHeight: 1.04,
                letterSpacing: '-0.035em',
                color: COLORS.white,
              }}
            >
              Bringing home
            </div>
          </div>
          <div style={{overflow: 'hidden'}}>
            <div
              style={{
                transform: `translateY(${(1 - line2) * 108}%)`,
                fontFamily: FONTS.serif,
                fontStyle: 'italic',
                fontWeight: 600,
                fontSize: 96,
                lineHeight: 1.1,
                color: COLORS.sage,
              }}
            >
              to you.
            </div>
          </div>
        </div>

        <div
          style={{
            position: 'absolute',
            top: 1180,
            left: 0,
            right: 0,
            textAlign: 'center',
            opacity: domain,
            transform: `translateY(${(1 - domain) * 22}px)`,
          }}
        >
          <div
            style={{
              display: 'inline-block',
              padding: '20px 46px',
              borderRadius: 999,
              border: `2px solid ${COLORS.sage}`,
              fontFamily: FONTS.sans,
              fontWeight: 800,
              fontSize: 46,
              letterSpacing: '0.02em',
              color: COLORS.white,
            }}
          >
            roma.africa
          </div>
        </div>

        <div
          style={{
            position: 'absolute',
            bottom: 240,
            left: 0,
            right: 0,
            display: 'flex',
            justifyContent: 'center',
            opacity: foot,
          }}
        >
          <Kicker color="rgba(255,255,255,0.55)" size={24}>
            Pretoria Central · Local delivery
          </Kicker>
        </div>
      </div>
    </div>
  );
};
