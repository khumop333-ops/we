import React from 'react';
import {Composition} from 'remotion';
import {CUTDOWN_OPTS, Cutdown, Reel, cutdownScenes} from './Reel';
import {SCENES, OUTRO, totalFor} from './timeline';
import {FPS, HEIGHT, WIDTH} from './theme';
import {ensureFonts} from './fonts';

ensureFonts();

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="RomaAd"
      component={Reel}
      durationInFrames={totalFor(SCENES, OUTRO)}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
    />
    <Composition
      id="RomaAdShort"
      component={Cutdown}
      durationInFrames={totalFor(cutdownScenes, CUTDOWN_OPTS.outro)}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
    />
  </>
);
