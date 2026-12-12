import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim, Mark} from '../ui';
import {ChevronPattern, Glow, Spotlight} from '../pattern';
import {SceneWrap} from '../chrome';
import type {SceneDef} from '../timeline';

/**
 * Scene 01 — the hook, in ROMA's own voice (deck p.08 sample headlines):
 * "Hungry? ROMA nna." then the brand line "Bringing home to you."
 */
export const HookScene: React.FC<{t: number; frame: number; s: SceneDef}> = ({t, frame, s}) => {
  const voice = s.voiceStart;
  // Beats expressed relative to the spoken window, not wall-clock guesses.
  const b = (f: number) => f - voice;

  const markIn = anim(t, [b(-14), b(4)], [0, 1], EASE.RISE);
  const markScale = anim(t, [b(-14), b(10)], [0.72, 1], EASE.RISE);
  const ruleIn = anim(t, [b(2), b(16)], [0, 1], EASE.MECH);
  const hungry = anim(t, [b(6), b(20)], [0, 1], EASE.MECH);
  const nna = anim(t, [b(24), b(38)], [0, 1], EASE.MECH);
  const tag1 = anim(t, [b(56), b(70)], [0, 1], EASE.MECH);
  const tag2 = anim(t, [b(66), b(80)], [0, 1], EASE.MECH);
  const kicker = anim(t, [b(84), b(96)], [0, 1], EASE.OUT);

  const drift = 1 + 0.02 * (frame / Math.max(1, s.end));

  return (
    <SceneWrap t={t} background={COLORS.deep}>
      <ChevronPattern opacity={0.13} size={190} fade="center" />
      <Glow top={60} left={70} opacity={0.3} size={980} />
      <Glow top={1240} left={250} opacity={0.14} size={820} color={COLORS.sage} />
      <Spotlight />

      <div style={{position: 'absolute', inset: 0, transform: `scale(${drift})`, transformOrigin: '50% 40%'}}>
        <div
          style={{
            position: 'absolute',
            top: 250,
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

        <div
          style={{
            position: 'absolute',
            top: 690,
            left: 0,
            right: 0,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <div
            style={{
              width: 130,
              height: 6,
              background: COLORS.sage,
              transformOrigin: 'center',
              transform: `scaleX(${ruleIn})`,
            }}
          />
        </div>

        <div style={{position: 'absolute', top: 740, left: 0, right: 0, padding: '0 64px'}}>
          <div style={{overflow: 'hidden'}}>
            <div
              style={{
                transform: `translateY(${(1 - hungry) * 104}%)`,
                fontFamily: FONTS.sans,
                fontWeight: 900,
                fontSize: 152,
                lineHeight: 1.02,
                letterSpacing: '-0.035em',
                color: COLORS.white,
                textAlign: 'center',
              }}
            >
              Hungry?
            </div>
          </div>
          <div style={{overflow: 'hidden'}}>
            <div
              style={{
                transform: `translateY(${(1 - nna) * 104}%)`,
                fontFamily: FONTS.sans,
                fontWeight: 900,
                fontSize: 152,
                lineHeight: 1.06,
                letterSpacing: '-0.035em',
                color: COLORS.white,
                textAlign: 'center',
              }}
            >
              Roma <span style={{color: COLORS.sage}}>nna.</span>
            </div>
          </div>
        </div>

        <div
          style={{
            position: 'absolute',
            top: 1092,
            left: 0,
            right: 0,
            textAlign: 'center',
            fontFamily: FONTS.serif,
            fontWeight: 600,
            fontSize: 76,
            lineHeight: 1.2,
            color: COLORS.white,
          }}
        >
          <div style={{overflow: 'hidden'}}>
            <div style={{transform: `translateY(${(1 - tag1) * 108}%)`}}>Bringing home</div>
          </div>
          <div style={{overflow: 'hidden'}}>
            <div style={{transform: `translateY(${(1 - tag2) * 108}%)`}}>
              <span style={{fontStyle: 'italic', color: COLORS.sage}}>to you.</span>
            </div>
          </div>
        </div>

        <div
          style={{
            position: 'absolute',
            top: 1400,
            left: 0,
            right: 0,
            textAlign: 'center',
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 25,
            letterSpacing: '0.3em',
            color: 'rgba(255,255,255,0.55)',
            opacity: kicker,
          }}
        >
          PRETORIA CENTRAL · DELIVERY
        </div>
      </div>
    </SceneWrap>
  );
};
