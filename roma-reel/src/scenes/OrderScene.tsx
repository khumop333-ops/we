import React from 'react';
import {interpolate} from 'remotion';
import {anim, Card, SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const ITEMS = [
  {name: 'Bunny Chow', qty: 1, price: '95.00'},
  {name: 'Boerewors Roll', qty: 1, price: '65.00'},
  {name: 'Hake & Chips', qty: 1, price: '95.00'},
];

/**
 * Scene 03 — cart to kitchen: the order card, the WhatsApp send step,
 * and the two ways to pay. Guest checkout, one kitchen per order.
 */
export const OrderScene: React.FC<{t: number}> = ({t}) => {
  const subtotal = ITEMS.reduce((n, it) => n + Number(it.price), 0);

  return (
    <>
      <Watermark t={t} numeral="03" top={1430} />
      <SceneHeader
        t={t}
        left="03 · Order"
        right="WhatsApp"
        title={
          <>
            Cart to <span style={{color: COLORS.primary}}>kitchen.</span>
          </>
        }
      />

      {/* order card */}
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
            Your cart
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontWeight: 500,
              fontSize: 21,
              letterSpacing: '0.1em',
              color: COLORS.inkFaint,
              border: '1.5px solid rgba(20,56,38,0.16)',
              borderRadius: 999,
              padding: '8px 18px',
            }}
          >
            EXAMPLE ORDER
          </span>
        </div>
        <div style={{height: 1, background: 'rgba(20,56,38,0.10)', margin: '30px 0 4px'}} />

        {ITEMS.map((it, i) => {
          const rowIn = anim(t, [10 + i * 9, 10 + i * 9 + 20], [0, 1], EASE.RISE);
          return (
            <div
              key={it.name}
              style={{
                display: 'flex',
                alignItems: 'center',
                height: 116,
                borderBottom:
                  i < ITEMS.length - 1 ? '1px solid rgba(20,56,38,0.09)' : 'none',
                opacity: rowIn,
                transform: `translateX(${(1 - rowIn) * -36}px)`,
              }}
            >
              <span
                style={{
                  width: 52,
                  height: 52,
                  borderRadius: 14,
                  background: 'rgba(190,80,40,0.10)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontFamily: FONTS.mono,
                  fontWeight: 500,
                  fontSize: 24,
                  color: COLORS.primary,
                  flexShrink: 0,
                }}
              >
                {it.qty}×
              </span>
              <span
                style={{
                  marginLeft: 24,
                  fontFamily: FONTS.sans,
                  fontWeight: 500,
                  fontSize: 34,
                  color: COLORS.ink,
                }}
              >
                {it.name}
              </span>
              <span
                style={{
                  marginLeft: 'auto',
                  fontFamily: FONTS.mono,
                  fontWeight: 500,
                  fontSize: 32,
                  color: COLORS.ink,
                }}
              >
                R {it.price}
              </span>
            </div>
          );
        })}

        {/* subtotal */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'baseline',
            marginTop: 30,
            opacity: anim(t, [44, 62], [0, 1], EASE.OUT),
          }}
        >
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 600,
              fontSize: 28,
              color: COLORS.inkSoft,
            }}
          >
            Subtotal
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontWeight: 500,
              fontSize: 40,
              color: COLORS.ink,
            }}
          >
            R {subtotal.toFixed(2)}
          </span>
        </div>
      </Card>

      {/* WhatsApp send */}
      <div
        style={{
          position: 'absolute',
          top: 1268,
          left: 84,
          display: 'flex',
          alignItems: 'center',
          gap: 18,
          fontFamily: FONTS.sans,
          fontWeight: 700,
          fontSize: 28,
          letterSpacing: '0.05em',
          color: '#FFFFFF',
          background: COLORS.green,
          borderRadius: 18,
          padding: '24px 40px',
          boxShadow: '0 16px 36px rgba(45,83,64,0.32)',
          opacity: anim(t, [70, 90], [0, 1], EASE.RISE),
          transform: `translateY(${(1 - anim(t, [70, 90], [0, 1], EASE.RISE)) * 20}px)`,
        }}
      >
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
          <path
            d="M12 3C6.9 3 3 6.6 3 11c0 2.2 1 4.2 2.7 5.6L5 21l4.7-1.7c.7.2 1.5.3 2.3.3 5.1 0 9-3.6 9-8s-3.9-8-9-8z"
            stroke="#FFFFFF"
            strokeWidth={1.8}
            strokeLinejoin="round"
          />
          <path
            d="M8.5 9.5c.6 3 2.9 5.2 5.9 5.9l1.4-1.4-2-1.2-.9.9c-1-.5-1.8-1.3-2.3-2.3l.9-.9-1.2-2-1.4 1.4z"
            fill="#FFFFFF"
          />
        </svg>
        SEND ORDER ON WHATSAPP
      </div>

      {/* payment chips */}
      <div style={{position: 'absolute', top: 1408, left: 84, display: 'flex', gap: 16}}>
        {['PAY BY EFT', 'CASH ON DELIVERY'].map((label, i) => {
          const chipIn = anim(t, [86 + i * 8, 86 + i * 8 + 20], [0, 1], EASE.RISE);
          return (
            <span
              key={label}
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 600,
                fontSize: 24,
                letterSpacing: '0.08em',
                color: i === 0 ? COLORS.green : COLORS.ink,
                background: COLORS.card,
                border: `2px solid ${i === 0 ? COLORS.green : 'rgba(20,56,38,0.20)'}`,
                borderRadius: 999,
                padding: '15px 30px',
                opacity: chipIn,
                transform: `translateY(${(1 - chipIn) * 16}px)`,
              }}
            >
              {label}
            </span>
          );
        })}
      </div>

      {/* aside */}
      <div
        style={{
          position: 'absolute',
          top: 1408,
          right: 84,
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontWeight: 400,
          fontSize: 30,
          color: COLORS.inkSoft,
          textAlign: 'right',
          opacity: anim(t, [100, 120], [0, 1], EASE.OUT),
        }}
      >
        No login.
        <br />
        One kitchen per order.
      </div>

      <StatStrip
        t={t}
        top={1560}
        items={['GUEST CHECKOUT', 'WHATSAPP CONFIRMED', 'EFT · CASH']}
        delay={104}
      />
    </>
  );
};
