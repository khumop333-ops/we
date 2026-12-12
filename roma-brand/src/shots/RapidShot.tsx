import React from 'react';
import {COLORS} from '../theme';
import {Photo, WordHit} from '../ui';
import {RAPID_CUTS} from '../timeline';

/**
 * Bar 7 — the rapid bar. Three one-beat cuts, each with a single word. This is
 * the only place the film gets loud, and it exists to make bar 8's calm land.
 */
export const RapidShot: React.FC<{t: number; frame: number}> = ({t}) => {
  const cut = RAPID_CUTS.find((c) => t >= c.from && t < c.to) ?? RAPID_CUTS[RAPID_CUTS.length - 1];
  const local = t - cut.from;

  return (
    <div style={{position: 'absolute', inset: 0, background: COLORS.deep, overflow: 'hidden'}}>
      <Photo src={cut.img} grade={0.46} scale={1.1 - local * 0.004} />
      <WordHit t={local} size={cut.word.length > 8 ? 108 : 150}>
        {cut.word}
      </WordHit>
    </div>
  );
};
