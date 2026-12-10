import React from 'react';
import {interpolate} from 'remotion';
import {anim, Card, SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const DAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];

/**
 * Scene 05 — hours: the08:00–18:00 daily timeline, all seven days lit,
 * and the pre-order card for after-hours cravings.
 */
export const HoursScene: React.FC<{t: number}> = ({t}) => {
  const fill = anim(t, [30, 86], [0, 1], EASE.MECH);
  const glow = 0.5 + 0.5 * Math.sin(t / 6);

  return (
    <>
      <Watermark t={t} numeral="05" top={1430} />
      <SceneHeader
        t={t}
        left="05 · Hours"
        right="Daily"
        title={
          <>
            Eight to six, <span style={{color: COLORS.primary}}>every day.</span>
          </>
        }
      />

      {/* day chips */}
      <div style={{position: 'absolute', top: 448, left: 84, display: 'flex', gap: 14}}>
        {DAYS.map((d, i) => {
          const chipIn = anim(t, [4 + i * 4, 4 + i * 4 + 16], [0, 1], EASE.RISE);
          return (
            <span
              key={d}
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 24,
                letterSpacing: '0.1em',
                color: '#FFFFFF',
                background: COLORS.green,
                borderRadius: 14,
                padding: '16px 0',
                width: 118,
                textAlign: 'center',
                boxShadow: '0 8px 20px rgba(45,83,64,0.25)',
                opacity: chipIn,
                transform: `translateY(${(1 - chipIn) * 16}px)`,
              }}
            >
              {d}
            </span>
          );
        })}
      </div>

      {/* day timeline */}
      <div style={{position: 'absolute', top: 620, left: 84, right: 84}}>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            fontFamily: FONTS.mono,
            fontWeight: 500,
            fontSize: 30,
            color: COLORS.ink,
            marginBottom: 22,
            opacity: anim(t, [24, 42], [0, 1], EASE.OUT),
          }}
        >
          <span>08:00</span>
          <span
            style={{
              color: COLORS.primary,
              letterSpacing: '0.14em',
              fontSize: 26,
              opacity: 0.6 + 0.4 * glow,
            }}
          >
            ● OPEN NOW
          </span>
          <span>18:00</span>
        </div>
        <div
          style={{
            position: 'relative',
            height: 46,
            borderRadius: 23,
            background: 'rgba(20,56,38,0.10)',
            overflow: 'hidden',
            boxShadow: 'inset 0 2px 6px rgba(20,56,38,0.10)',
          }}
        >
          <div
            style={{
              position: 'absolute',
              inset: 0,
              width: `${fill * 100}%`,
              background: `linear-gradient(90deg, ${COLORS.green}, ${COLORS.primary})`,
              borderRadius: 23,
            }}
          />
        </div>
        {/* hour ticks */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            marginTop: 18,
            fontFamily: FONTS.mono,
            fontSize: 22,
            color: COLORS.inkFaint,
            opacity: anim(t, [50, 68], [0, 1], EASE.OUT),
          }}
        >
          {['08', '10', '12', '14', '16', '18'].map((h) => (
            <span key={h}>{h}</span>
          ))}
        </div>
      </div>

      {/* pre-order card */}
      <Card t={t} delay={70} style={{left: 84, top: 900, width: 912, padding: 44}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
          <span
            style={{
              width: 76,
              height: 76,
              borderRadius: 22,
              background: 'rgba(209,163,71,0.18)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
            }}
          >
            <svg width="38" height="38" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="8.5" stroke={COLORS.ink} strokeWidth={2} />
              <path d="M12 7.5 V12 L15 14.5" stroke={COLORS.ink} strokeWidth={2} strokeLinecap="round" />
            </svg>
          </span>
          <div>
            <div
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 34,
                color: COLORS.ink,
                lineHeight: 1.3,
              }}
            >
              Closed now? Send a pre-order.
            </div>
            <div
              style={{
                marginTop: 10,
                fontFamily: FONTS.sans,
                fontWeight: 400,
                fontSize: 27,
                color: COLORS.inkSoft,
                lineHeight: 1.4,
              }}
            >
              Queued for the next <span style={{color: COLORS.primary, fontWeight: 700}}>08:00</span>{' '}
              opening — Roma confirms on WhatsApp.
            </div>
          </div>
        </div>
      </Card>

      {/* preorder chip */}
      <div
        style={{
          position: 'absolute',
          top: 1188,
          left: 84,
          fontFamily: FONTS.sans,
          fontWeight: 700,
          fontSize: 26,
          letterSpacing: '0.08em',
          color: COLORS.ink,
          background: COLORS.gold,
          borderRadius: 999,
          padding: '20px 40px',
          boxShadow: '0 14px 30px rgba(209,163,71,0.35)',
          opacity: anim(t, [96, 116], [0, 1], EASE.RISE),
          transform: `translateY(${(1 - anim(t, [96, 116], [0, 1], EASE.RISE)) * 18}px)`,
        }}
      >
        PRE-ORDER NOW
      </div>

      {/* aside */}
      <div
        style={{
          position: 'absolute',
          top: 1200,
          right: 84,
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontWeight: 400,
          fontSize: 32,
          color: COLORS.inkSoft,
          textAlign: 'right',
          opacity: anim(t, [104, 124], [0, 1], EASE.OUT),
        }}
      >
        Missed the kitchen?
        <br />
        Morning handles it.
      </div>

      <StatStrip
        t={t}
        top={1548}
        items={['08:00 – 18:00 SAST', '7 DAYS A WEEK', 'PRE-ORDERS OPEN']}
        delay={110}
      />
    </>
  );
};
