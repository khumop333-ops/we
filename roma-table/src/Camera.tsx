import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {EASE, SCALE} from './theme';
import {MOVES, STRIP_H, STRIP_W, localProgress} from './timeline';

/**
 * One continuous move. The camera never cuts: it accelerates out of a hold,
 * travels, and decelerates hard onto the next mark. It arrives after `travel`
 * of the section and then holds, so type can land on a stationary frame.
 */
export const Camera: React.FC<{children?: React.ReactNode}> = ({children}) => {
  const frame = useCurrentFrame();

  const found = MOVES.findIndex((m) => frame >= m.from && frame < m.to);
  const move = MOVES[found === -1 ? MOVES.length - 1 : found];
  const p = localProgress(frame, move.from, move.to);
  const t = EASE.PUSH(Math.min(1, p / move.travel));

  const x = move.fromX + (move.toX - move.fromX) * t;
  const zoom = move.fromZoom + (move.toZoom - move.fromZoom) * t;

  const scale = SCALE * zoom;
  const w = STRIP_W * scale;
  const h = STRIP_H * scale;

  // The strip is laid out centred, so source x=0 sits at -STRIP_W/2. Bringing
  // an arbitrary source point to the middle of the frame therefore needs the
  // half-width subtracted; without it the camera looks at the mirror image of
  // where it should be.
  const shiftX = -(x - STRIP_W / 2) * scale;

  // Hand-held drift: tiny, slow, and deliberately off the beat. A slider move
  // with no drift at all reads as a render; this is 3px and a fifth of a degree.
  const driftX = Math.sin(frame / 118) * 3.0;
  const driftY = Math.cos(frame / 143) * 2.2;
  const driftR = Math.sin(frame / 197) * 0.2;

  return (
    <AbsoluteFill style={{backgroundColor: '#0B0805', overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          width: w,
          height: h,
          left: '50%',
          top: '50%',
          transform: `translate(-50%, -50%) translate(${shiftX + driftX}px, ${driftY}px) rotate(${driftR}deg)`,
          willChange: 'transform',
        }}
      >
        <Img
          src={staticFile('img/table-strip.jpg')}
          style={{width: '100%', height: '100%', display: 'block'}}
        />
      </div>
      {children}
    </AbsoluteFill>
  );
};
