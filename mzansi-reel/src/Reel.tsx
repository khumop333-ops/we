import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {COLORS, FONTS} from './theme';
import {FPS, SCENES} from './timeline';
import {Camera} from './camera';
import {Paper} from './paper';
import {Captions} from './captions';
import {TitleScene} from './scenes/TitleScene';
import {SpecialsScene} from './scenes/SpecialsScene';
import {CompareScene} from './scenes/CompareScene';
import {SplitScene} from './scenes/SplitScene';
import {ChecklistScene} from './scenes/ChecklistScene';
import {ClosingScene} from './scenes/ClosingScene';

const SCENE_COMPONENTS = [
  TitleScene,
  SpecialsScene,
  CompareScene,
  SplitScene,
  ChecklistScene,
  ClosingScene,
];

const pad = (n: number) => String(n).padStart(2, '0');

/** Faint running timecode — editorial/film-slate flavor, screen-fixed. */
const Timecode: React.FC = () => {
  const frame = useCurrentFrame();
  const sec = Math.floor(frame / FPS);
  const f = frame % FPS;
  return (
    <div
      style={{
        position: 'absolute',
        bottom: 56,
        left: 76,
        fontFamily: FONTS.mono,
        fontWeight: 400,
        fontSize: 21,
        letterSpacing: '0.1em',
        color: COLORS.inkSoft,
        opacity: 0.5,
      }}
    >
      {`00:${pad(Math.floor(sec / 60))}:${pad(sec % 60)}:${pad(f)}`}
    </div>
  );
};

/** Print-style corner crop marks, screen-fixed. */
const CropMarks: React.FC = () => {
  const base: React.CSSProperties = {
    position: 'absolute',
    width: 30,
    height: 30,
    borderColor: 'rgba(36,34,31,0.30)',
    borderStyle: 'solid',
    borderWidth: 0,
  };
  return (
    <>
      <div style={{...base, top: 30, left: 30, borderTopWidth: 1.5, borderLeftWidth: 1.5}} />
      <div style={{...base, top: 30, right: 30, borderTopWidth: 1.5, borderRightWidth: 1.5}} />
      <div style={{...base, bottom: 30, left: 30, borderBottomWidth: 1.5, borderLeftWidth: 1.5}} />
      <div style={{...base, bottom: 30, right: 30, borderBottomWidth: 1.5, borderRightWidth: 1.5}} />
    </>
  );
};

export const Reel: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.paper,
        fontFamily: FONTS.sans,
        WebkitFontSmoothing: 'antialiased',
      }}
    >
      <Paper />

      <Camera>
        {SCENES.map((s, i) => {
          if (frame < s.mountAt) {
            return null;
          }
          const SceneComp = SCENE_COMPONENTS[i];
          return (
            <div
              key={s.index}
              style={{
                position: 'absolute',
                left: s.x,
                top: s.y,
                width: 1080,
                height: 1920,
              }}
            >
              <SceneComp t={frame - s.animStart} />
            </div>
          );
        })}
      </Camera>

      <Timecode />
      <CropMarks />
      <Captions />

      {SCENES.map((s) => (
        <Sequence key={s.index} from={s.audioStart} name={`narration-${s.index + 1}`}>
          <Audio src={staticFile(`audio/clip-${s.index + 1}.wav`)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
