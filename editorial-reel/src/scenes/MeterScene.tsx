import React from 'react';
import {interpolate} from 'remotion';
import {Card, SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const TICKS = [0, 25, 50, 75, 100];
const RING_R = 142;
const RING_C = 2 * Math.PI * RING_R;

/**
 * Scene 05 — measurement: an animated slider snaps to 72 while a
 * timer ring sweeps to 8.0s with mono readouts.
 */
export const MeterScene: React.FC<{t: number}> = ({t}) => {
  const sliderP = interpolate(t, [30, 80], [0, 72], {...clamp, easing: EASE.MECH});
  const ringP = interpolate(t, [24, 130], [0, 1], {...clamp, easing: EASE.LINEAR});
  const seconds = (ringP * 8).toFixed(1);
  const recPulse = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t / 5));

  return (
    <>
      <Watermark t={t} numeral="05" top={1420} />
      <SceneHeader
        t={t}
        left="05 · Measure"
        right="Calibrated"
        title={
          <>
            Under <span style={{color: COLORS.terracotta}}>control.</span>
          </>
        }
      />

      {/* slider card */}
      <Card t={t} delay={2} style={{left: 84, top: 452, width: 912, padding: 44}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 600,
              fontSize: 26,
              letterSpacing: '0.16em',
              color: COLORS.ink,
            }}
          >
            EXPOSURE
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontWeight: 500,
              fontSize: 42,
              color: COLORS.terracotta,
            }}
          >
            {Math.round(sliderP)}
          </span>
        </div>

        {/* track */}
        <div style={{position: 'relative', height: 44, marginTop: 52}}>
          <div
            style={{
              position: 'absolute',
              top: 14,
              left: 0,
              right: 0,
              height: 16,
              borderRadius: 8,
              background: 'rgba(36,34,31,0.10)',
            }}
          >
            <div
              style={{
                height: '100%',
                width: `${sliderP}%`,
                background: COLORS.terracotta,
                borderRadius: 8,
              }}
            />
          </div>
          <div
            style={{
              position: 'absolute',
              top: 2,
              left: `calc(${sliderP}% - 21px)`,
              width: 42,
              height: 42,
              borderRadius: 21,
              background: COLORS.card,
              border: `3px solid ${COLORS.ink}`,
              boxShadow: '0 6px 16px rgba(36,34,31,0.28)',
              boxSizing: 'border-box',
            }}
          />
        </div>

        {/* ticks */}
        <div style={{position: 'relative', height: 46, marginTop: 8}}>
          {TICKS.map((v) => (
            <div
              key={v}
              style={{
                position: 'absolute',
                left: `${v}%`,
                transform: 'translateX(-50%)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 8,
              }}
            >
              <div style={{width: 1.5, height: 14, background: 'rgba(36,34,31,0.30)'}} />
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  color: COLORS.inkFaint,
                }}
              >
                {v}
              </span>
            </div>
          ))}
        </div>
      </Card>

      {/* timer card */}
      <Card t={t} delay={14} style={{left: 84, top: 838, width: 912, padding: 44}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 600,
              fontSize: 26,
              letterSpacing: '0.16em',
              color: COLORS.ink,
            }}
          >
            TIMER
          </span>
          <span style={{display: 'flex', alignItems: 'center', gap: 12}}>
            <span
              style={{
                width: 13,
                height: 13,
                borderRadius: 7,
                background: COLORS.terracotta,
                opacity: recPulse,
                display: 'inline-block',
              }}
            />
            <span
              style={{
                fontFamily: FONTS.mono,
                fontWeight: 500,
                fontSize: 23,
                letterSpacing: '0.16em',
                color: COLORS.terracotta,
              }}
            >
              REC
            </span>
          </span>
        </div>

        {/* ring */}
        <div style={{display: 'flex', justifyContent: 'center', marginTop: 40}}>
          <div style={{position: 'relative', width: 320, height: 320}}>
            <svg width={320} height={320} style={{transform: 'rotate(-90deg)'}}>
              <circle
                cx={160}
                cy={160}
                r={RING_R}
                fill="none"
                stroke="rgba(36,34,31,0.10)"
                strokeWidth={16}
              />
              <circle
                cx={160}
                cy={160}
                r={RING_R}
                fill="none"
                stroke={COLORS.terracotta}
                strokeWidth={16}
                strokeLinecap="round"
                strokeDasharray={RING_C}
                strokeDashoffset={RING_C * (1 - ringP)}
              />
            </svg>
            <div
              style={{
                position: 'absolute',
                inset: 0,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 6,
              }}
            >
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontWeight: 500,
                  fontSize: 72,
                  color: COLORS.ink,
                  letterSpacing: '-0.02em',
                }}
              >
                {seconds}
              </span>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 22,
                  letterSpacing: '0.22em',
                  color: COLORS.inkFaint,
                }}
              >
                SEC
              </span>
            </div>
          </div>
        </div>

        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            marginTop: 32,
            fontFamily: FONTS.mono,
            fontSize: 22,
            letterSpacing: '0.12em',
            color: COLORS.inkFaint,
          }}
        >
          <span>ELAPSED</span>
          <span>TARGET 8.0s</span>
        </div>
      </Card>

      <StatStrip
        t={t}
        top={1466}
        items={['TOLERANCE ±0.01', 'SLIDER 72', 'PASS']}
        delay={96}
      />
    </>
  );
};
