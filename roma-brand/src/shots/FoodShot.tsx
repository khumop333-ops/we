import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Photo} from '../ui';
import {BEAT} from '../timeline';

/**
 * Bar 3 — the food montage. Three full-bleed frames on consecutive beats
 * (kota, magwinya, produce), each with its own micro-move so the cuts feel
 * intentional rather than strobing. Voice line lands here.
 */
const FRAMES = [
  {img: 'kota.jpg', word: 'KOTA', from: 0, to: BEAT, scale: [1.18, 1.04] as [number, number], rotate: -2},
  {img: 'magwinya.jpg', word: 'MAGWINYA', from: BEAT, to: BEAT * 2, scale: [1.06, 1.18] as [number, number], rotate: 2},
  {img: 'produce.jpg', word: 'MARKET FRESH', from: BEAT * 2, to: BEAT * 4, scale: [1.2, 1.02] as [number, number], rotate: 0},
];

export const FoodShot: React.FC<{t: number; frame: number}> = ({t}) => {
  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.deep, overflow: 'hidden'}}>
      {FRAMES.map((f) => {
        if (t < f.from || t >= f.to) {
          return null;
        }
        const local = t - f.from;
        const span = f.to - f.from;
        const scale = anim(local, [0, span], f.scale, EASE.LINEAR);
        const wordIn = anim(local, [0, 7], [0, 1], EASE.SNAP);
        return (
          <React.Fragment key={f.img}>
            <Photo src={f.img} grade={0.5} scale={scale} rotate={f.rotate} />
            <div
              style={{
                position: 'absolute',
                bottom: 240,
                left: 0,
                right: 0,
                textAlign: 'center',
                padding: '0 40px',
              }}
            >
              <div
                style={{
                  transform: `translateY(${(1 - wordIn) * 60}px) scale(${0.94 + wordIn * 0.06})`,
                  opacity: wordIn,
                  fontFamily: FONTS.sans,
                  fontWeight: 900,
                  fontSize: f.word.length > 8 ? 82 : 104,
                  letterSpacing: '0.02em',
                  color: COLORS.white,
                  textShadow: '0 14px 50px rgba(6,32,24,0.7)',
                }}
              >
                {f.word}
              </div>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};
