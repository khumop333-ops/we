import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {FPS, HEIGHT, TOTAL_FRAMES, WIDTH} from './timeline';
import {ensureFonts} from './fonts';

ensureFonts();

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="MzansiCartReel"
      component={Reel}
      durationInFrames={TOTAL_FRAMES}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
    />
  );
};
