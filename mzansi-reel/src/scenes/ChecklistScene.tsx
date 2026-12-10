import React from 'react';
import {interpolate} from 'remotion';
import {anim, Card, SceneHeader, Watermark} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const ITEMS = [
  'Farm eggs ×2',
  'Maize meal 10kg',
  'Cooking oil 2L',
  'Braai packs',
  'Bread & milk',
];
const CHECK_AT = [34, 52, 70, 88];
const PENDING = 4;

const Checkbox: React.FC<{p: number; pending?: boolean}> = ({p, pending}) => (
  <div
    style={{
      position: 'relative',
      width: 44,
      height: 44,
      borderRadius: 12,
      flexShrink: 0,
      boxSizing: 'border-box',
      background: p > 0.5 ? COLORS.emerald : 'transparent',
      border: pending
        ? `2.5px dashed ${COLORS.emerald}`
        : `2.5px solid ${p > 0.5 ? COLORS.emerald : COLORS.ink}`,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
    }}
  >
    <svg width="26" height="26" viewBox="0 0 26 26" style={{overflow: 'visible'}}>
      <path
        d="M5 13.5 L10.5 19 L21 7.5"
        fill="none"
        stroke="#FBF7EF"
        strokeWidth={3.6}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray={30}
        strokeDashoffset={30 * (1 - p)}
      />
    </svg>
  </div>
);

/**
 * Scene 05 — the store-by-store checklist: check-off mode with progress,
 * plus the WhatsApp / share-link export chips.
 */
export const ChecklistScene: React.FC<{t: number}> = ({t}) => {
  const checks = CHECK_AT.map((at) =>
    interpolate(t, [at, at + 14], [0, 1], {...clamp, easing: EASE.SNAP})
  );
  const done = checks.reduce((a, b) => a + b, 0);
  const badgeCount = Math.round(done);

  return (
    <>
      <Watermark t={t} numeral="05" top={1430} />
      <SceneHeader
        t={t}
        left="05 · Checklist"
        right="Shareable"
        title={
          <>
            Tick it <span style={{color: COLORS.emerald}}>off.</span>
          </>
        }
      />

      <Card t={t} delay={2} style={{left: 84, top: 452, width: 912, padding: 44}}>
        {/* card header */}
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 600,
              fontSize: 30,
              color: COLORS.ink,
              letterSpacing: '-0.01em',
            }}
          >
            Shopping list{' '}
            <span style={{color: COLORS.emerald, fontFamily: FONTS.mono, fontSize: 24, letterSpacing: '0.08em'}}>
              · SHOPRITE
            </span>
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontWeight: 500,
              fontSize: 24,
              color: COLORS.emerald,
              background: 'rgba(5,150,105,0.12)',
              padding: '9px 20px',
              borderRadius: 999,
              letterSpacing: '0.06em',
            }}
          >
            {badgeCount}/5
          </span>
        </div>
        <div style={{height: 1, background: 'rgba(36,34,31,0.10)', margin: '30px 0 6px'}} />

        {/* rows */}
        {ITEMS.map((label, i) => {
          const rowIn = interpolate(t, [8 + i * 7, 8 + i * 7 + 18], [0, 1], {
            ...clamp,
            easing: EASE.RISE,
          });
          const c = i < checks.length ? checks[i] : 0;
          const pending = i === PENDING;
          const pulse = 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(t / 5.5));
          return (
            <div
              key={label}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 26,
                height: 118,
                borderBottom: i < ITEMS.length - 1 ? '1px solid rgba(36,34,31,0.09)' : 'none',
                opacity: rowIn,
                transform: `translateX(${(1 - rowIn) * -40}px)`,
              }}
            >
              <Checkbox p={c} pending={pending && c < 0.5} />
              <span style={{position: 'relative', display: 'inline-block'}}>
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontWeight: 500,
                    fontSize: 33,
                    color: c > 0.5 ? COLORS.inkFaint : COLORS.ink,
                  }}
                >
                  {label}
                </span>
                <span
                  style={{
                    position: 'absolute',
                    left: 0,
                    top: '54%',
                    height: 2.5,
                    width: `${c * 100}%`,
                    background: COLORS.inkFaint,
                  }}
                />
              </span>
              {pending ? (
                <span
                  style={{
                    marginLeft: 'auto',
                    fontFamily: FONTS.mono,
                    fontWeight: 500,
                    fontSize: 20,
                    letterSpacing: '0.12em',
                    color: COLORS.emerald,
                    opacity: pulse,
                  }}
                >
                  AT CHECKERS
                </span>
              ) : null}
            </div>
          );
        })}

        {/* footer progress */}
        <div style={{marginTop: 34}}>
          <div
            style={{
              height: 12,
              borderRadius: 8,
              background: 'rgba(36,34,31,0.09)',
              overflow: 'hidden',
            }}
          >
            <div
              style={{
                height: '100%',
                width: `${(done / 5) * 100}%`,
                background: COLORS.emerald,
                borderRadius: 8,
              }}
            />
          </div>
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              marginTop: 18,
              fontFamily: FONTS.mono,
              fontSize: 22,
              letterSpacing: '0.12em',
              color: COLORS.inkFaint,
            }}
          >
            <span>CHECK-OFF MODE</span>
            <span>{badgeCount} OF 5 COMPLETE</span>
          </div>
        </div>
      </Card>

      {/* export chips */}
      <div style={{position: 'absolute', top: 1444, left: 84, display: 'flex', gap: 16}}>
        {[
          {label: 'SHARE TO WHATSAPP', primary: true},
          {label: 'COPY LINK', primary: false},
        ].map((c, i) => {
          const chipIn = anim(t, [96 + i * 8, 96 + i * 8 + 18], [0, 1], EASE.RISE);
          return (
            <span
              key={c.label}
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 600,
                fontSize: 23,
                letterSpacing: '0.1em',
                color: c.primary ? '#FFFFFF' : COLORS.inkSoft,
                background: c.primary ? COLORS.emerald : COLORS.card,
                border: c.primary ? 'none' : '1.5px solid rgba(36,34,31,0.14)',
                borderRadius: 14,
                padding: '16px 28px',
                boxShadow: c.primary
                  ? '0 12px 26px rgba(5,150,105,0.30)'
                  : '0 8px 20px rgba(36,34,31,0.08)',
                opacity: chipIn,
                transform: `translateY(${(1 - chipIn) * 18}px)`,
              }}
            >
              {c.label}
            </span>
          );
        })}
      </div>
    </>
  );
};
