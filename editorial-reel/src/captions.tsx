import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {COLORS, EASE, FONTS, SHADOW} from './theme';
import {SCENES} from './timeline';

/** Caption copy — word-for-word the narration tracks. */
const TEXTS = [
  'Good design is a series of small, deliberate decisions.',
  'A checklist keeps the work honest, one line at a time.',
  'Split the numbers apart, and the story finally shows.',
  'Order emerges the moment the details fall into place.',
  'Measure everything: every value, every second, under control.',
  'Less noise. More signal. That is the editorial method.',
];

/** One terracotta keyword per line. */
const HILITE = ['deliberate', 'honest', 'story', 'Order', 'Measure', 'signal'];

const strip = (w: string) => w.replace(/[^A-Za-z]/g, '');

/**
 * Synchronized captions: each word fades up at its proportional moment
 * inside the exact narration window; the pill enters and exits with the
 * clip. Rendered in screen space (never affected by the camera).
 */
export const Captions: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      {SCENES.map((s) => {
        const words = TEXTS[s.index].split(' ');
        const totalChars = words.reduce((n, w) => n + w.length + 1, 0);
        const starts: number[] = [];
        let cum = 0;
        for (const w of words) {
          starts.push(s.audioStart + (cum / totalChars) * s.window);
          cum += w.length + 1;
        }

        const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
        const pillIn = interpolate(frame, [s.audioStart, s.audioStart + 6], [0, 1], clamp);
        const pillOut = interpolate(frame, [s.end - 8, s.end - 1], [1, 0], clamp);
        const pill = Math.min(pillIn, pillOut);
        if (pill <= 0.002) {
          return null;
        }

        const hi = HILITE[s.index];
        return (
          <div
            key={s.index}
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              bottom: 118,
              display: 'flex',
              justifyContent: 'center',
              opacity: pill,
              transform: `translateY(${(1 - pill) * 12}px)`,
            }}
          >
            <div
              style={{
                boxSizing: 'border-box',
                maxWidth: 940,
                display: 'flex',
                alignItems: 'flex-start',
                gap: 18,
                background: 'rgba(251,247,239,0.95)',
                border: '1px solid rgba(36,34,31,0.10)',
                boxShadow: SHADOW.soft,
                borderRadius: 20,
                padding: '22px 34px',
              }}
            >
              <span
                style={{
                  width: 12,
                  height: 12,
                  borderRadius: 3,
                  backgroundColor: COLORS.terracotta,
                  flexShrink: 0,
                  marginTop: 14,
                }}
              />
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 500,
                  fontSize: 36,
                  lineHeight: 1.35,
                  color: COLORS.ink,
                  display: 'flex',
                  flexWrap: 'wrap',
                  gap: '0.05em 0.3em',
                }}
              >
                {words.map((w, j) => {
                  const st = starts[j];
                  const o = interpolate(frame, [st, st + 5], [0, 1], {
                    ...clamp,
                    easing: EASE.OUT,
                  });
                  const isHi = strip(w) === hi;
                  return (
                    <span
                      key={j}
                      style={{
                        display: 'inline-block',
                        opacity: o,
                        transform: `translateY(${(1 - o) * 8}px)`,
                        color: isHi ? COLORS.terracotta : COLORS.ink,
                        fontWeight: isHi ? 600 : 500,
                      }}
                    >
                      {w}
                    </span>
                  );
                })}
              </span>
            </div>
          </div>
        );
      })}
    </div>
  );
};
