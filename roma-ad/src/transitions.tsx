import React from 'react';
import {interpolate} from 'remotion';
import {COLORS, HEIGHT, WIDTH} from './theme';

/**
 * Brand wipe between scenes: a sage blade sweeps left-to-right and is fully
 * covering the frame exactly on the cut, so the scene swap is never visible.
 *
 * Implementation note: the blade is a *full-bleed* layer whose `clip-path`
 * moves, rather than a moving box. A box with a skew can leave a sliver of the
 * outgoing scene at the frame edge (the skew displaces the visible edge); a
 * clipped full-bleed layer cannot, because coverage is exact by construction:
 *
 *   phase A (0 -> 0.5)  right edge travels 0 -> WIDTH + SLANT  (grows from left)
 *   phase B (0.5 -> 1)  left edge travels -SLANT -> WIDTH      (leaves to right)
 *
 * Both phases are full-frame at 0.5, which is where the cut lands.
 */
const SLANT = 340;

const full = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const Wipe: React.FC<{progress: number; zIndex?: number}> = ({progress, zIndex = 50}) => {
  const p = Math.max(0, Math.min(1, progress));

  let clip: string;
  if (p <= 0.5) {
    const right = interpolate(p, [0, 0.5], [0, WIDTH + SLANT], full);
    clip = `polygon(0px 0px, ${right}px 0px, ${right - SLANT}px ${HEIGHT}px, 0px ${HEIGHT}px)`;
  } else {
    const left = interpolate(p, [0.5, 1], [-SLANT, WIDTH], full);
    clip = `polygon(${left + SLANT}px 0px, ${WIDTH}px 0px, ${WIDTH}px ${HEIGHT}px, ${left}px ${HEIGHT}px)`;
  }

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        zIndex,
        pointerEvents: 'none',
        background: COLORS.sage,
        clipPath: clip,
        WebkitClipPath: clip,
      }}
    >
      {/* faint chevron echo inside the blade — depth without another colour */}
      <svg width="100%" height="100%" style={{opacity: 0.2}}>
        <defs>
          <pattern id="wipeChev" width="110" height="80" patternUnits="userSpaceOnUse">
            <path d="M0 14 L55 66 L110 14" fill="none" stroke={COLORS.deep} strokeWidth={5} />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#wipeChev)" />
      </svg>
      {/* deep-green hairline riding the trailing edge of the blade */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          bottom: 0,
          right: 0,
          width: 10,
          background: COLORS.deep,
          opacity: 0.55,
        }}
      />
    </div>
  );
};
