import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {HEIGHT, WIDTH, evaluateCamera} from './timeline';

/**
 * Camera wrapper: renders the tall paper canvas in camera space.
 * All scene coordinates are canvas coordinates; this maps them to the
 * 9:16 viewport with pan / zoom driven by mechanical easing keyframes.
 */
export const Camera: React.FC<{children: React.ReactNode}> = ({children}) => {
  const frame = useCurrentFrame();
  const {cx, cy, scale} = evaluateCamera(frame);
  const tx = WIDTH / 2 - cx * scale;
  const ty = HEIGHT / 2 - cy * scale;

  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: 0,
          height: 0,
          transformOrigin: '0 0',
          transform: `translate(${tx}px, ${ty}px) scale(${scale})`,
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};
