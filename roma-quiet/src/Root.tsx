import React from 'react';
import {Composition} from 'remotion';
import {Film} from './Film';
import {TOTAL_FRAMES} from './timeline';
import {FPS, HEIGHT, WIDTH} from './theme';
import {ensureFonts} from './fonts';

ensureFonts();

export const RemotionRoot: React.FC = () => (
  <Composition
    id="RomaSquare"
    component={Film}
    durationInFrames={TOTAL_FRAMES}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
  />
);
