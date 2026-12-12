import React from 'react';
import {Img, staticFile} from 'remotion';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Photo} from '../ui';
import {BEAT, beatPhase} from '../timeline';

/**
 * Bar 6 — "Hungry?" The deck's sample headline, delivered straight. A thin
 * sage frame pulses on every beat so the still photograph cuts to the music.
 */
export const HungryShot: React.FC<{t: number; frame: number}> = ({t, frame}) => {
  const pulse = 1 - beatPhase(frame); // 1 on the beat, 0 by the next one
  const word = anim(t, [0, 7], [0, 1], EASE.SNAP);
  const nudge = anim(t, [BEAT * 1.1, BEAT * 1.3], [0, 1], EASE.SNAP);

  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.deep, overflow: 'hidden'}}>
      <Photo src="kota.jpg" grade={0.62} scale={1.06 + pulse * 0.012} />

      {/* beat frame */}
      <div
        style={{
          position: 'absolute',
          inset: 44,
          border: `3px solid rgba(164,180,148,${0.25 + pulse * 0.5})`,
        }}
      />

      <div
        style={{
          position: 'absolute',
          top: 0,
          bottom: 0,
          left: 0,
          right: 0,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          alignItems: 'center',
        }}
      >
        <div style={{overflow: 'hidden', paddingBottom: 8}}>
          <div
            style={{
              transform: `translateY(${(1 - word) * 110}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 136,
              lineHeight: 1,
              letterSpacing: '-0.045em',
              color: COLORS.white,
              textShadow: '0 16px 60px rgba(6,32,24,0.6)',
            }}
          >
            Hungry?
          </div>
        </div>
        <div
          style={{
            marginTop: 10,
            opacity: nudge,
            transform: `translateY(${(1 - nudge) * 28}px)`,
            fontFamily: FONTS.serif,
            fontStyle: 'italic',
            fontWeight: 600,
            fontSize: 82,
            color: COLORS.sage,
            textShadow: '0 12px 40px rgba(6,32,24,0.55)',
          }}
        >
          Roma nna.
        </div>
      </div>

      {/* tiny live badge, keeps the frame from feeling like a poster */}
      <div
        style={{
          position: 'absolute',
          bottom: 200,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          gap: 14,
          opacity: 0.7,
        }}
      >
        <span
          style={{
            width: 12,
            height: 12,
            borderRadius: 999,
            background: COLORS.sage,
            opacity: 0.4 + pulse * 0.6,
          }}
        />
        <span
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 22,
            letterSpacing: '0.28em',
            color: COLORS.whiteSoft,
          }}
        >
          DELIVERING NOW
        </span>
      </div>
    </div>
  );
};
