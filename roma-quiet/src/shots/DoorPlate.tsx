import React from 'react';
import {staticFile} from 'remotion';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Caption, Fade} from '../ui';

/**
 * Plate iv — full-bleed photograph with type reversed out. The one moment the
 * cut gets cinematic; used once so it still lands.
 */
export const DoorPlate: React.FC<{t: number; duration: number}> = ({t, duration}) => {
  const drift = anim(t, [0, duration], [1.04, 1.14], EASE.LINEAR);
  const reveal = anim(t, [0, 30], [0, 1], EASE.DRIFT);
  const line1 = anim(t, [16, 58], [0, 1], EASE.SOFT);
  const line2 = anim(t, [34, 76], [0, 1], EASE.SOFT);

  return (
    <>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          overflow: 'hidden',
          opacity: reveal,
        }}
      >
        <div
          style={{
            position: 'absolute',
            inset: 0,
            transform: `scale(${drift})`,
            backgroundImage: `url(${staticFile('img/sq-magwinya.jpg')})`,
            backgroundSize: 'cover',
            backgroundPosition: 'center',
          }}
        />
        {/* grade to green so the palette holds, then darken for the type */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: COLORS.deep,
            opacity: 0.6,
            mixBlendMode: 'multiply',
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background:
              'linear-gradient(180deg, rgba(15,58,45,0.72) 0%, rgba(15,58,45,0.22) 40%, rgba(15,58,45,0.86) 100%)',
          }}
        />
      </div>

      <div
        style={{
          position: 'absolute',
          bottom: 300,
          left: 132,
          right: 132,
          color: COLORS.white,
        }}
      >
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - line1) * 104}%)`,
              fontFamily: FONTS.serif,
              fontWeight: 600,
              fontSize: 100,
              lineHeight: 1.1,
              letterSpacing: '-0.02em',
            }}
          >
            Someone knocks.
          </div>
        </div>
        <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
          <div
            style={{
              transform: `translateY(${(1 - line2) * 104}%)`,
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontWeight: 400,
              fontSize: 100,
              lineHeight: 1.1,
              letterSpacing: '-0.02em',
              color: COLORS.sage,
            }}
          >
            It's your food.
          </div>
        </div>
      </div>

      <div style={{position: 'absolute', bottom: 96, left: 132}}>
        <Caption color="rgba(255,255,255,0.6)">iv. &nbsp;Delivery</Caption>
      </div>
    </>
  );
};
