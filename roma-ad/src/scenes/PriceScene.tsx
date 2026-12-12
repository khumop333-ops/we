import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim} from '../ui';
import {ChevronPattern, ZigZagStrip} from '../pattern';
import {SceneWrap} from '../chrome';
import {Clock, Pin, Check} from '../icons';
import type {SceneDef} from '../timeline';

/** Scene 05 — the practical promises: R20 delivery, no minimum, 08:00–18:00. */
export const PriceScene: React.FC<{t: number; frame: number; s: SceneDef}> = ({t, frame, s}) => {
  const b = (f: number) => f - s.voiceStart;

  const headIn = anim(t, [b(0), b(16)], [0, 1], EASE.MECH);
  const cardIn = anim(t, [b(10), b(26)], [0, 1], EASE.RISE);
  const minIn = anim(t, [b(46), b(60)], [0, 1], EASE.RISE);
  const hoursIn = anim(t, [b(68), b(84)], [0, 1], EASE.RISE);

  // 08:00 -> 18:00 sweep across the day bar, synced to "open eight to six".
  const sweep = anim(t, [b(74), b(104)], [0, 1], EASE.MECH);

  const count = Math.round(anim(t, [b(6), b(22)], [0, 20], EASE.OUT));

  return (
    <SceneWrap t={t} background={COLORS.light}>
      <ChevronPattern color={COLORS.forest} opacity={0.045} size={200} fade="center" />

      <div style={{position: 'absolute', top: 214, left: 72, right: 72}}>
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 24,
            letterSpacing: '0.3em',
            color: 'rgba(27,77,62,0.55)',
            opacity: anim(t, [b(-6), b(8)], [0, 1], EASE.OUT),
          }}
        >
          THE PRACTICALS
        </div>
        <div style={{overflow: 'hidden', marginTop: 18}}>
          <div
            style={{
              transform: `translateY(${(1 - headIn) * 106}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 92,
              lineHeight: 1.05,
              letterSpacing: '-0.035em',
              color: COLORS.deep,
            }}
          >
            Flat <span style={{color: COLORS.forest}}>R20</span>
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [b(8), b(24)], [0, 1], EASE.MECH)) * 106}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 92,
              lineHeight: 1.05,
              letterSpacing: '-0.035em',
              color: COLORS.deep,
            }}
          >
            delivery.
          </div>
        </div>
      </div>

      {/* fee card */}
      <div
        style={{
          position: 'absolute',
          top: 610,
          left: 72,
          right: 72,
          borderRadius: 36,
          background: COLORS.forest,
          padding: '44px 44px 40px',
          boxShadow: '0 30px 70px rgba(15,58,45,0.28)',
          opacity: cardIn,
          transform: `translateY(${(1 - cardIn) * 46}px)`,
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'flex-end',
            gap: 18,
          }}
        >
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 210,
              lineHeight: 0.86,
              letterSpacing: '-0.05em',
              color: COLORS.white,
            }}
          >
            R{count}
          </span>
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 34,
              color: COLORS.sage,
              letterSpacing: '0.02em',
              paddingBottom: 12,
            }}
          >
            per order
          </span>
        </div>

        <div
          style={{
            marginTop: 26,
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            paddingTop: 22,
            borderTop: `1.5px solid ${COLORS.whiteFaint}`,
          }}
        >
          <Pin size={34} color={COLORS.sage} />
          <span style={{fontFamily: FONTS.sans, fontWeight: 600, fontSize: 28, color: COLORS.whiteSoft}}>
            R15 in the Magwinya Zone
          </span>
        </div>

        <div
          style={{
            marginTop: 18,
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            opacity: minIn,
            transform: `translateY(${(1 - minIn) * 14}px)`,
          }}
        >
          <div style={{width: 12, height: 12, borderRadius: 4, background: COLORS.sage}} />
          <span style={{fontFamily: FONTS.sans, fontWeight: 700, fontSize: 30, color: COLORS.white}}>
            No minimum order
          </span>
        </div>
      </div>

      {/* hours card + day sweep */}
      <div
        style={{
          position: 'absolute',
          top: 1090,
          left: 72,
          right: 72,
          borderRadius: 32,
          background: COLORS.white,
          border: `2px solid ${COLORS.forestLine}`,
          padding: '34px 38px',
          boxShadow: '0 22px 54px rgba(15,58,45,0.12)',
          opacity: hoursIn,
          transform: `translateY(${(1 - hoursIn) * 40}px)`,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
          <Clock size={38} color={COLORS.forest} />
          <span style={{fontFamily: FONTS.sans, fontWeight: 800, fontSize: 38, color: COLORS.deep}}>
            08:00 – 18:00
          </span>
          <span
            style={{
              marginLeft: 'auto',
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 20,
              letterSpacing: '0.18em',
              color: COLORS.forest,
            }}
          >
            DAILY
          </span>
        </div>

        <div style={{position: 'relative', height: 16, marginTop: 26, borderRadius: 999, background: COLORS.lightDeep}}>
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 0,
              bottom: 0,
              width: `${sweep * 100}%`,
              borderRadius: 999,
              background: COLORS.sage,
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: `${sweep * 100}%`,
              top: -6,
              width: 6,
              height: 28,
              marginLeft: -3,
              background: COLORS.forest,
              borderRadius: 3,
              opacity: sweep > 0 ? 1 : 0,
            }}
          />
        </div>
        <div
          style={{
            marginTop: 16,
            fontFamily: FONTS.sans,
            fontWeight: 500,
            fontSize: 24,
            color: 'rgba(15,58,45,0.55)',
          }}
        >
          Closed later? Send a pre-order for the morning.
        </div>
      </div>

      {/* promise rows */}
      <div style={{position: 'absolute', top: 1460, left: 72, right: 72}}>
        {[
          {label: 'Server-priced — the total you see is the total you pay', at: b(96)},
          {label: 'One kitchen per order, so it arrives hot', at: b(108)},
        ].map((row) => {
          const p = anim(t, [row.at, row.at + 18], [0, 1], EASE.OUT);
          return (
            <div
              key={row.label}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 16,
                marginBottom: 26,
                opacity: p,
                transform: `translateY(${(1 - p) * 16}px)`,
              }}
            >
              <div
                style={{
                  width: 40,
                  height: 40,
                  borderRadius: 999,
                  background: COLORS.forest,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                <Check size={22} color={COLORS.light} strokeWidth={3} />
              </div>
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 600,
                  fontSize: 27,
                  lineHeight: 1.35,
                  color: 'rgba(15,58,45,0.78)',
                }}
              >
                {row.label}
              </span>
            </div>
          );
        })}
      </div>

      <div style={{position: 'absolute', bottom: 150, left: 0, right: 0}}>
        <ZigZagStrip color={COLORS.sageLine} height={22} />
      </div>
    </SceneWrap>
  );
};
