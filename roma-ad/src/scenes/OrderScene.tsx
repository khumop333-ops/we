import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim} from '../ui';
import {ChevronPattern, Spotlight} from '../pattern';
import {SceneWrap} from '../chrome';
import {ChatBubble, Check, Arrow} from '../icons';
import type {SceneDef} from '../timeline';

/**
 * Scene 04 — cart -> WhatsApp, pay by EFT or cash.
 * The chat card is generic UI (no third-party logo), matching the brand rule
 * against importing other companies' marks into ROMA creative.
 */
export const OrderScene: React.FC<{t: number; frame: number; s: SceneDef}> = ({t, frame, s}) => {
  const b = (f: number) => f - s.voiceStart;

  const headIn = anim(t, [b(0), b(16)], [0, 1], EASE.MECH);
  const cardIn = anim(t, [b(-6), b(12)], [0, 1], EASE.RISE);
  const msg1 = anim(t, [b(18), b(32)], [0, 1], EASE.OUT);
  const msg2 = anim(t, [b(34), b(48)], [0, 1], EASE.OUT);
  const sent = anim(t, [b(52), b(60)], [0, 1], EASE.SNAP);

  const payIn = anim(t, [b(64), b(80)], [0, 1], EASE.RISE);

  return (
    <SceneWrap t={t} background={COLORS.forest}>
      <ChevronPattern opacity={0.1} size={200} fade="center" />
      <Spotlight opacity={0.1} />

      <div style={{position: 'absolute', top: 214, left: 72, right: 72}}>
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 24,
            letterSpacing: '0.3em',
            color: COLORS.sage,
            opacity: anim(t, [b(-6), b(8)], [0, 1], EASE.OUT),
          }}
        >
          ORDER
        </div>
        <div style={{overflow: 'hidden', marginTop: 18}}>
          <div
            style={{
              transform: `translateY(${(1 - headIn) * 106}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 92,
              lineHeight: 1.06,
              letterSpacing: '-0.03em',
              color: COLORS.white,
            }}
          >
            Send it on
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [b(8), b(24)], [0, 1], EASE.MECH)) * 106}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 92,
              lineHeight: 1.06,
              letterSpacing: '-0.03em',
              color: COLORS.sage,
            }}
          >
            WhatsApp.
          </div>
        </div>
      </div>

      {/* chat card */}
      <div
        style={{
          position: 'absolute',
          top: 700,
          left: 72,
          right: 72,
          borderRadius: 34,
          background: COLORS.light,
          padding: '34px 34px 30px',
          boxShadow: '0 34px 80px rgba(6,32,24,0.40)',
          opacity: cardIn,
          transform: `translateY(${(1 - cardIn) * 48}px)`,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 16, marginBottom: 24}}>
          <div
            style={{
              width: 58,
              height: 58,
              borderRadius: 18,
              background: COLORS.forest,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <ChatBubble size={34} color={COLORS.white} />
          </div>
          <div>
            <div style={{fontFamily: FONTS.sans, fontWeight: 800, fontSize: 28, color: COLORS.deep}}>
              Roma
            </div>
            <div style={{fontFamily: FONTS.sans, fontWeight: 500, fontSize: 21, color: 'rgba(15,58,45,0.55)'}}>
              Order · Pretoria Central
            </div>
          </div>
          <div
            style={{
              marginLeft: 'auto',
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 19,
              letterSpacing: '0.14em',
              color: COLORS.forest,
              border: `1.5px solid ${COLORS.sageLine}`,
              borderRadius: 999,
              padding: '9px 18px',
            }}
          >
            LIVE
          </div>
        </div>

        {[
          {p: msg1, text: '2× Kota · 1× Magwinya', time: '18:04'},
          {p: msg2, text: 'Deliver to Sunnyside, please.', time: '18:04'},
        ].map((m) => (
          <div
            key={m.text}
            style={{
              display: 'flex',
              justifyContent: 'flex-end',
              marginBottom: 14,
              opacity: m.p,
              transform: `translateY(${(1 - m.p) * 16}px) scale(${0.96 + m.p * 0.04})`,
            }}
          >
            <div
              style={{
                maxWidth: 640,
                background: 'rgba(164,180,148,0.42)',
                borderRadius: '24px 24px 8px 24px',
                padding: '18px 26px',
              }}
            >
              <div style={{fontFamily: FONTS.sans, fontWeight: 600, fontSize: 30, color: COLORS.deep}}>
                {m.text}
              </div>
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 500,
                  fontSize: 18,
                  color: 'rgba(15,58,45,0.48)',
                  textAlign: 'right',
                  marginTop: 6,
                }}
              >
                {m.time} <span style={{color: COLORS.forest}}>✓✓</span>
              </div>
            </div>
          </div>
        ))}

        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            marginTop: 20,
            paddingTop: 20,
            borderTop: `1.5px solid ${COLORS.forestFaint}`,
            opacity: sent,
          }}
        >
          <div
            style={{
              width: 34,
              height: 34,
              borderRadius: 999,
              background: COLORS.forest,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Check size={20} color={COLORS.white} strokeWidth={3} />
          </div>
          <span style={{fontFamily: FONTS.sans, fontWeight: 700, fontSize: 25, color: COLORS.forest}}>
            Order sent — Roma confirms on WhatsApp
          </span>
        </div>
      </div>

      {/* payment row */}
      <div
        style={{
          position: 'absolute',
          top: 1330,
          left: 72,
          right: 72,
          display: 'flex',
          gap: 22,
          opacity: payIn,
          transform: `translateY(${(1 - payIn) * 30}px)`,
        }}
      >
        {[
          {title: 'EFT', sub: 'Bank transfer'},
          {title: 'Cash', sub: 'On delivery'},
        ].map((p, i) => {
          const tick = anim(t, [b(84 + i * 12), b(84 + i * 12) + 12], [0, 1], EASE.SNAP);
          return (
            <div
              key={p.title}
              style={{
                flex: 1,
                borderRadius: 28,
                background: COLORS.deep,
                border: `1.5px solid ${COLORS.whiteFaint}`,
                padding: '30px 34px',
                display: 'flex',
                alignItems: 'center',
                gap: 18,
              }}
            >
              <div
                style={{
                  width: 52,
                  height: 52,
                  borderRadius: 999,
                  border: `2px solid ${COLORS.sage}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  transform: `scale(${0.8 + tick * 0.2})`,
                  background: tick > 0.5 ? COLORS.sage : 'transparent',
                }}
              >
                <Check size={28} color={tick > 0.5 ? COLORS.deep : COLORS.sage} strokeWidth={3} />
              </div>
              <div>
                <div style={{fontFamily: FONTS.sans, fontWeight: 800, fontSize: 40, color: COLORS.white}}>
                  {p.title}
                </div>
                <div style={{fontFamily: FONTS.sans, fontWeight: 500, fontSize: 24, color: COLORS.sage}}>
                  {p.sub}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div
        style={{
          position: 'absolute',
          top: 1548,
          left: 72,
          right: 72,
          textAlign: 'center',
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontWeight: 600,
          fontSize: 44,
          color: COLORS.sage,
          opacity: anim(t, [b(104), b(122)], [0, 1], EASE.OUT),
        }}
      >
        Real people, on the other end.
      </div>
    </SceneWrap>
  );
};
