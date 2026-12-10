import React from 'react';
import {AbsoluteFill, staticFile} from 'remotion';
import {COLORS} from './theme';

/**
 * Warm, textured cream paper: generated fiber scan (multiply) + fine
 * procedural grain + gentle vignette. Screen-fixed, so print content
 * glides over a stable sheet while lens grain stays crisp.
 */
export const Paper: React.FC = () => {
  return (
    <AbsoluteFill style={{backgroundColor: COLORS.paper}}>
      <AbsoluteFill
        style={{
          backgroundImage: `url(${staticFile('paper.jpg')})`,
          backgroundSize: 'cover',
          backgroundPosition: 'center',
          mixBlendMode: 'multiply',
          opacity: 0.45,
        }}
      />
      <svg
        width="100%"
        height="100%"
        style={{position: 'absolute', inset: 0, mixBlendMode: 'multiply', opacity: 0.55}}
      >
        <filter id="paperGrain" x="0" y="0" width="100%" height="100%">
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.82"
            numOctaves={2}
            seed={7}
            stitchTiles="stitch"
          />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#paperGrain)" opacity={0.12} />
      </svg>
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(125% 92% at 50% 44%, rgba(0,0,0,0) 56%, rgba(58,46,32,0.15) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};
