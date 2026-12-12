import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim} from '../ui';
import {ChevronPattern} from '../pattern';
import {BEAT, BAR} from '../timeline';

/**
 * Bar 4 — the map beat. A sage grid with three neighbourhood nodes that
 * connect on the beat: the "we know this place" moment, without a real map
 * (a fake map would be a factual claim we can't support).
 */
const NODES = [
  {label: 'Sunnyside', x: 300, y: 780, at: 0.3},
  {label: 'Pretoria Central', x: 620, y: 610, at: 0.9},
  {label: 'Arcadia', x: 790, y: 990, at: 1.5},
];

export const ShopsShot: React.FC<{t: number; frame: number}> = ({t}) => {
  const head = anim(t, [0, 8], [0, 1], EASE.SNAP);
  const line = anim(t, [BEAT * 0.4, BEAT * 1.8], [0, 1], EASE.GLIDE);

  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.forest, overflow: 'hidden'}}>
      <ChevronPattern opacity={0.12} size={170} fade="center" />

      <div style={{position: 'absolute', top: 300, left: 72, right: 72}}>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - head) * 108}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 96,
              lineHeight: 1.05,
              letterSpacing: '-0.035em',
              color: COLORS.white,
            }}
          >
            The shops
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [BEAT * 0.3, BEAT * 0.3 + 8], [0, 1], EASE.SNAP)) * 108}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 96,
              lineHeight: 1.05,
              letterSpacing: '-0.035em',
              color: COLORS.sage,
            }}
          >
            you know.
          </div>
        </div>
      </div>

      {/* connection line: drawn between the three nodes on the beat */}
      <svg width="1080" height="1920" style={{position: 'absolute', inset: 0}}>
        <polyline
          points="300,780 620,610 790,990"
          fill="none"
          stroke={COLORS.sage}
          strokeWidth={4}
          strokeDasharray="12 10"
          strokeLinecap="round"
          pathLength={1}
          strokeDashoffset={1 - line}
          style={{opacity: 0.75}}
        />
      </svg>

      {NODES.map((n) => {
        const at = BEAT * n.at;
        const p = anim(t, [at, at + 9], [0, 1], EASE.PUNCH);
        return (
          <div key={n.label} style={{position: 'absolute', left: n.x, top: n.y}}>
            <div
              style={{
                width: 34,
                height: 34,
                marginLeft: -17,
                marginTop: -17,
                borderRadius: 999,
                background: COLORS.sage,
                boxShadow: `0 0 0 ${8 * p}px rgba(164,180,148,0.22)`,
                transform: `scale(${p})`,
              }}
            />
            <div
              style={{
                position: 'absolute',
                left: 30,
                top: -14,
                whiteSpace: 'nowrap',
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 26,
                letterSpacing: '0.06em',
                color: COLORS.white,
                opacity: p,
              }}
            >
              {n.label}
            </div>
          </div>
        );
      })}

      <div
        style={{
          position: 'absolute',
          bottom: 300,
          left: 72,
          right: 72,
          opacity: anim(t, [BAR * 0.55, BAR * 0.55 + 14], [0, 1], EASE.OUT),
        }}
      >
        <div style={{fontFamily: FONTS.serif, fontStyle: 'italic', fontSize: 54, color: COLORS.whiteSoft, lineHeight: 1.25}}>
          Local kitchens.
          <br />
          Local shops.
          <br />
          One delivery.
        </div>
      </div>
    </div>
  );
};
