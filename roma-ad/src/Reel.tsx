import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONTS} from './theme';
import {SCENES, buildTimeline, type SceneDef} from './timeline';
import {Grain, ProgressRail} from './chrome';
import {Wipe} from './transitions';
import {HookScene} from './scenes/HookScene';
import {DeliverScene} from './scenes/DeliverScene';
import {BrowseScene} from './scenes/BrowseScene';
import {OrderScene} from './scenes/OrderScene';
import {PriceScene} from './scenes/PriceScene';
import {CloseScene} from './scenes/CloseScene';

/** scene id -> component. Ids match the narration clip numbers. */
const SCENE_COMPONENTS: Record<number, React.FC<{t: number; frame: number; s: SceneDef}>> = {
  1: HookScene,
  2: DeliverScene,
  3: BrowseScene,
  4: OrderScene,
  5: PriceScene,
  6: CloseScene,
};

/** Half-width of the wipe window, in frames (12 frames total ~0.4 s). */
const WIPE = 6;

const ReelBase: React.FC<{scenes: SceneDef[]; music?: boolean}> = ({scenes, music = true}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();

  let active = 0;
  for (let i = 0; i < scenes.length; i++) {
    if (frame >= scenes[i].start) {
      active = i;
    }
  }
  const scene = scenes[active];
  const SceneComp = SCENE_COMPONENTS[scene.id];

  const cut = active > 0 ? scene.start : null;
  const wipeProgress =
    cut !== null && frame >= cut - WIPE && frame <= cut + WIPE
      ? (frame - (cut - WIPE)) / (WIPE * 2)
      : null;

  return (
    <AbsoluteFill style={{backgroundColor: COLORS.forest, fontFamily: FONTS.sans}}>
      <SceneComp key={`${scene.id}-${active}`} t={frame - scene.start} frame={frame} s={scene} />

      <Grain />
      <ProgressRail total={durationInFrames} />

      {wipeProgress !== null ? <Wipe progress={wipeProgress} /> : null}

      {/* Music bed, ducked with clip gain rather than a mixer sidechain. */}
      {music ? <Audio src={staticFile('audio/music.wav')} volume={0.42} /> : null}

      {scenes.map((s) => (
        <Sequence key={`${s.id}-${s.index}`} from={s.audioStart} name={`narration-${s.id}`}>
          <Audio src={staticFile(s.wav)} volume={1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

/** 34 s master — all six scenes. */
export const Reel: React.FC = () => <ReelBase scenes={SCENES} />;

/**
 * 20 s short cut: hook, browse, order, end card — four scenes, no music bed so
 * it sits cleanly under platform audio. Built from the same measured narration
 * and the same scene components, so every reveal is still frame-exact.
 */
export const CUTDOWN_IDS = [1, 3, 4, 6];
export const CUTDOWN_OPTS = {preRoll: 14, gap: 5, outro: 45};
export const cutdownScenes = buildTimeline(CUTDOWN_IDS, CUTDOWN_OPTS);

export const Cutdown: React.FC = () => (
  <ReelBase scenes={cutdownScenes} music={false} />
);
