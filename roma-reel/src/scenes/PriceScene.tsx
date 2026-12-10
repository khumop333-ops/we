import React from 'react';
import {interpolate} from 'remotion';
import {anim, Card, SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const FEES = [
  {big: 'R20', label: 'STANDARD DELIVERY', tone: 'ink'},
  {big: 'R15', label: 'MAGWINYA ZONE', tone: 'green'},
  {big: 'None', label: 'MINIMUM ORDER', tone: 'primary'},
] as const;

/**
 * Scene 04 — the money moment: receipt with a locking total, then the
 * three fee facts (R20 / R15 Magwinya / no minimum) as tactile blocks.
 */
export const PriceScene: React.FC<{t: number}> = ({t}) => {
  const lockP = anim(t, [40, 64], [0, 1], EASE.SNAP);
  const shackle = interpolate(lockP, [0, 1], [-26, 0]);

  return (
    <>
      <Watermark t={t} numeral="04" top={1430} />
      <SceneHeader
        t={t}
        left="04 · Pay"
        right="Locked"
        title={
          <>
            The total is <span style={{color: COLORS.primary}}>locked.</span>
          </>
        }
      />

      {/* receipt card */}
      <Card t={t} delay={2} style={{left: 84, top: 452, width: 912, padding: 44}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 32,
              color: COLORS.ink,
            }}
          >
            Receipt
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontWeight: 500,
              fontSize: 21,
              letterSpacing: '0.1em',
              color: COLORS.inkFaint,
            }}
          >
            #R-20481
          </span>
        </div>
        <div style={{height: 1, background: 'rgba(20,56,38,0.10)', margin: '28px 0 8px'}} />

        {[
          ['Subtotal', 'R 255.00'],
          ['Delivery fee', 'R 20.00'],
        ].map(([label, val], i) => (
          <div
            key={label}
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              padding: '22px 0',
              borderBottom: '1px solid rgba(20,56,38,0.08)',
              opacity: anim(t, [12 + i * 8, 12 + i * 8 + 18], [0, 1], EASE.OUT),
            }}
          >
            <span
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 400,
                fontSize: 30,
                color: COLORS.inkSoft,
              }}
            >
              {label}
            </span>
            <span
              style={{
                fontFamily: FONTS.mono,
                fontWeight: 400,
                fontSize: 30,
                color: COLORS.ink,
              }}
            >
              {val}
            </span>
          </div>
        ))}

        {/* locked total */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginTop: 30,
            padding: '26px 30px',
            borderRadius: 16,
            background: 'rgba(190,80,40,0.08)',
            border: '1.5px solid rgba(190,80,40,0.25)',
            opacity: anim(t, [34, 52], [0, 1], EASE.OUT),
          }}
        >
          <span style={{display: 'flex', alignItems: 'center', gap: 18}}>
            {/* padlock */}
            <span style={{position: 'relative', width: 34, height: 40, display: 'inline-block'}}>
              <svg width="34" height="40" viewBox="0 0 34 40" style={{overflow: 'visible'}}>
                <path
                  d="M8 16 V11 a9 9 0 0 1 18 0 V16"
                  fill="none"
                  stroke={COLORS.primary}
                  strokeWidth={4}
                  strokeLinecap="round"
                  transform={`translate(0 ${shackle})`}
                />
                <rect x="4" y="16" width="26" height="20" rx="5" fill={COLORS.primary} />
                <circle cx="17" cy="25" r="3" fill="#FCFAF7" />
                <rect x="15.5" y="25" width="3" height="6" rx="1.5" fill="#FCFAF7" />
              </svg>
            </span>
            <span
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 27,
                letterSpacing: '0.14em',
                color: COLORS.primary,
              }}
            >
              LOCKED TOTAL
            </span>
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontWeight: 500,
              fontSize: 44,
              color: COLORS.ink,
            }}
          >
            R 275.00
          </span>
        </div>
      </Card>

      {/* fee blocks */}
      <div style={{position: 'absolute', top: 1148, left: 84, display: 'flex', gap: 24}}>
        {FEES.map((f, i) => {
          const blockIn = anim(t, [64 + i * 9, 64 + i * 9 + 24], [0, 1], EASE.RISE);
          const toneColor =
            f.tone === 'green' ? COLORS.green : f.tone === 'primary' ? COLORS.primary : COLORS.ink;
          return (
            <div
              key={f.label}
              style={{
                width: 288,
                boxSizing: 'border-box',
                background: COLORS.card,
                border: '1px solid rgba(20,56,38,0.08)',
                borderRadius: 20,
                boxShadow: '0 14px 34px rgba(20,56,38,0.09)',
                padding: '30px 30px 28px',
                opacity: blockIn,
                transform: `translateY(${(1 - blockIn) * 30}px)`,
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontWeight: 700,
                  fontSize: 64,
                  lineHeight: 1,
                  color: toneColor,
                }}
              >
                {f.big}
              </div>
              <div
                style={{
                  marginTop: 16,
                  fontFamily: FONTS.mono,
                  fontWeight: 500,
                  fontSize: 21,
                  letterSpacing: '0.1em',
                  color: COLORS.inkFaint,
                }}
              >
                {f.label}
              </div>
            </div>
          );
        })}
      </div>

      {/* aside */}
      <div
        style={{
          position: 'absolute',
          top: 1430,
          left: 84,
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontWeight: 400,
          fontSize: 34,
          color: COLORS.inkSoft,
          opacity: anim(t, [96, 116], [0, 1], EASE.OUT),
        }}
      >
        What you see is what you pay.
      </div>

      <StatStrip
        t={t}
        top={1560}
        items={['SERVER-PRICED', 'RECEIPT BY LINK', 'PROMO CODES']}
        delay={104}
      />
    </>
  );
};
