import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Mark} from '../ui';
import {ChevronPattern, Glow, ZigZagStrip, Spotlight} from '../pattern';
import {SceneWrap} from '../chrome';
import {QR_SVG} from '../qr-data';
import type {SceneDef} from '../timeline';

/** Scene 06 — end card: mark, domain, scannable QR. Held for a long tail. */
export const CloseScene: React.FC<{t: number; frame: number; s: SceneDef}> = ({t, frame, s}) => {
  const b = (f: number) => f - s.voiceStart;
  const total = s.end - s.start;
  const tail = Math.max(0, frame - s.end);

  const markIn = anim(t, [b(-18), b(4)], [0, 1], EASE.RISE);
  const line1 = anim(t, [b(2), b(18)], [0, 1], EASE.MECH);
  const line2 = anim(t, [b(14), b(30)], [0, 1], EASE.MECH);
  const qrIn = anim(t, [b(34), b(52)], [0, 1], EASE.RISE);
  const urlIn = anim(t, [b(46), b(62)], [0, 1], EASE.OUT);
  const footIn = anim(t, [b(58), b(74)], [0, 1], EASE.OUT);

  // Slow push after the voice stops keeps the end card alive for shares.
  const settle = 1 + 0.018 * Math.min(1, tail / 90);
  // QR gets a one-shot scan sweep to draw the eye.
  const scan = anim(t, [b(52), b(86)], [0, 1], EASE.MECH);

  return (
    <SceneWrap t={t} background={COLORS.forest}>
      <ChevronPattern opacity={0.12} size={190} fade="center" />
      <Spotlight opacity={0.14} />
      <Glow top={-180} left={140} size={900} opacity={0.22} />

      <div style={{position: 'absolute', inset: 0, transform: `scale(${settle})`, transformOrigin: '50% 42%'}}>
        <div
          style={{
            position: 'absolute',
            top: 196,
            left: 0,
            right: 0,
            display: 'flex',
            justifyContent: 'center',
            opacity: markIn,
            transform: `scale(${0.86 + markIn * 0.14})`,
          }}
        >
          <Mark size={268} />
        </div>

        <div style={{position: 'absolute', top: 512, left: 0, right: 0, textAlign: 'center', padding: '0 60px'}}>
          <div style={{overflow: 'hidden'}}>
            <div
              style={{
                transform: `translateY(${(1 - line1) * 106}%)`,
                fontFamily: FONTS.sans,
                fontWeight: 900,
                fontSize: 96,
                lineHeight: 1.04,
                letterSpacing: '-0.035em',
                color: COLORS.white,
              }}
            >
              Local favourites,
            </div>
          </div>
          <div style={{overflow: 'hidden'}}>
            <div
              style={{
                transform: `translateY(${(1 - line2) * 106}%)`,
                fontFamily: FONTS.sans,
                fontWeight: 900,
                fontSize: 96,
                lineHeight: 1.04,
                letterSpacing: '-0.035em',
                color: COLORS.sage,
              }}
            >
              delivered.
            </div>
          </div>
        </div>

        {/* QR card */}
        <div
          style={{
            position: 'absolute',
            top: 772,
            left: '50%',
            marginLeft: -286,
            width: 572,
            borderRadius: 40,
            background: COLORS.white,
            padding: 38,
            boxShadow: '0 40px 96px rgba(6,32,24,0.45)',
            opacity: qrIn,
            transform: `translateY(${(1 - qrIn) * 50}px) scale(${0.94 + qrIn * 0.06})`,
            overflow: 'hidden',
          }}
        >
          <div style={{position: 'relative', width: 496, height: 496}}>
            <div
              style={{position: 'absolute', inset: 0}}
              dangerouslySetInnerHTML={{__html: QR_SVG}}
            />
            {/* scan sweep */}
            <div
              style={{
                position: 'absolute',
                left: 0,
                right: 0,
                top: scan * 496,
                height: 5,
                background: COLORS.sage,
                boxShadow: `0 0 26px 8px rgba(164,180,148,0.85)`,
                opacity: scan > 0 && scan < 1 ? 0.9 : 0,
              }}
            />
          </div>
          <div
            style={{
              marginTop: 22,
              textAlign: 'center',
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 25,
              letterSpacing: '0.24em',
              color: 'rgba(15,58,45,0.62)',
            }}
          >
            SCAN TO EXPLORE ROMA
          </div>
        </div>

        {/* URL + promise */}
        <div
          style={{
            position: 'absolute',
            top: 1476,
            left: 0,
            right: 0,
            textAlign: 'center',
            opacity: urlIn,
            transform: `translateY(${(1 - urlIn) * 20}px)`,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.serif,
              fontStyle: 'italic',
              fontWeight: 600,
              fontSize: 66,
              color: COLORS.white,
            }}
          >
            roma.africa
          </div>
          <div
            style={{
              marginTop: 12,
              fontFamily: FONTS.sans,
              fontWeight: 600,
              fontSize: 27,
              letterSpacing: '0.1em',
              color: 'rgba(255,255,255,0.66)',
            }}
          >
            Pretoria Central · 08:00–18:00 daily
          </div>
        </div>

        <div
          style={{
            position: 'absolute',
            top: 1690,
            left: 0,
            right: 0,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            gap: 16,
            opacity: footIn,
          }}
        >
          <div style={{width: 54, height: 3, background: COLORS.sage, opacity: 0.8}} />
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 22,
              letterSpacing: '0.3em',
              color: 'rgba(255,255,255,0.55)',
            }}
          >
            BRINGING HOME TO YOU
          </span>
          <div style={{width: 54, height: 3, background: COLORS.sage, opacity: 0.8}} />
        </div>
      </div>

      <div style={{position: 'absolute', bottom: 0, left: 0, right: 0}}>
        <ZigZagStrip color={COLORS.sage} height={30} background="transparent" />
      </div>
    </SceneWrap>
  );
};
