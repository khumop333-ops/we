import React from 'react';
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {COLORS, FONTS} from './theme';
import {PLATES} from './timeline';
import {CropMarks, Paper} from './ui';
import {TitlePlate} from './shots/TitlePlate';
import {KitchensPlate} from './shots/KitchensPlate';
import {ShopsPlate} from './shots/ShopsPlate';
import {DoorPlate} from './shots/DoorPlate';
import {ListPlate} from './shots/ListPlate';
import {SignPlate} from './shots/SignPlate';

const COMPONENTS: Record<string, React.FC<{t: number; duration: number}>> = {
  title: TitlePlate,
  kitchens: KitchensPlate,
  shops: ShopsPlate,
  door: DoorPlate,
  list: ListPlate,
  sign: SignPlate,
};

/** 0.8 s cross-fade on both sides of every plate boundary. */
const FADE = 24;

/**
 * The line starts 1 s into the end plate, so the final third of the film is
 * silent before it arrives. One voice, once.
 */
const VO_START = 676;

const opacityFor = (frame: number, from: number, to: number, isFirst: boolean, isLast: boolean) => {
  const fadeIn = isFirst ? 1 : interpolate(frame, [from, from + FADE], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const fadeOut = isLast
    ? 1
    : interpolate(frame, [to - FADE, to], [1, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
  return Math.min(fadeIn, fadeOut);
};

export const Film: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{backgroundColor: COLORS.paper, fontFamily: FONTS.sans}}>
      <Paper />

      {/* Plates are stacked, not swapped: overlapping dissolves need both alive. */}
      {PLATES.map((p, i) => {
        const opacity = opacityFor(frame, p.from, p.to, i === 0, i === PLATES.length - 1);
        if (opacity <= 0.001) {
          return null;
        }
        const Comp = COMPONENTS[p.id];
        return (
          <AbsoluteFill key={p.id} style={{opacity}}>
            <Comp t={frame - p.from} duration={p.to - p.from} />
          </AbsoluteFill>
        );
      })}

      <CropMarks />

      {/* Piano, barely there. It is a texture in this cut, not a track. */}
      <Audio src={staticFile('audio/piano.wav')} volume={0.45} />

      {/* The only spoken words: placed under the sign-off (frame 530), after
          fourteen seconds of nothing but piano and type. */}
      <Sequence from={VO_START} name="voice-signoff">
        <Audio src={staticFile('audio/vo.wav')} volume={1.35} />
      </Sequence>
    </AbsoluteFill>
  );
};
