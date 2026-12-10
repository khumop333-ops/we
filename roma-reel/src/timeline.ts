import durations from './durations.json';
import {EASE} from './theme';

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;

/**
 * Timeline is derived from the measured narration WAVs so captions,
 * audio and camera moves stay frame-exact.
 *
 * Structure per scene: camera travel (MOVE) overlaps the start of that
 * scene's narration; content animation begins as the camera settles.
 */
const PRE_ROLL = 30; // 1s of paper + title before the first word
const TAIL = 6; // caption hold after narration ends
const MOVE = 22; // camera travel frames between scenes (~0.73s)
const OUTRO = 95; // closing pull-back hold

const clipSeconds = (i: number): number =>
  (durations as unknown as Record<string, number>)[`clip-${i}`];

export type SceneDef = {
  index: number; // 0-based scene index
  audioStart: number; // narration begins (frames)
  animStart: number; // content animation begins
  mountAt: number; // scene becomes visible
  window: number; // narration length in frames
  end: number; // scene block ends, caption fades out
  x: number; // canvas position
  y: number;
};

// Lateral weave so camera moves pan as well as tilt.
const WEAVE_X = [0, 180, -140, 150, -90, 40];
const STEP_Y = 2180;

export const SCENES: SceneDef[] = (() => {
  const out: SceneDef[] = [];
  let cursor = PRE_ROLL;
  for (let i = 1; i <= 6; i++) {
    const window = Math.round(clipSeconds(i) * FPS);
    const audioStart = cursor;
    const end = audioStart + window + TAIL;
    out.push({
      index: i - 1,
      audioStart,
      animStart: i === 1 ? 4 : audioStart + MOVE,
      mountAt: i === 1 ? 0 : audioStart,
      window,
      end,
      x: WEAVE_X[i - 1],
      y: (i - 1) * STEP_Y,
    });
    cursor = end;
  }
  return out;
})();

export const TOTAL_FRAMES = SCENES[5].end + OUTRO;

/* ----------------------------- camera ----------------------------- */

export type CameraState = {cx: number; cy: number; scale: number};
type Keyframe = CameraState & {frame: number; ease: (t: number) => number};

const BASE_SCALE = [1.0, 1.0, 1.04, 1.0, 1.02, 1.0];
const DRIFT = 0.04; // slow push during each hold — keeps the frame alive

const state = (i: number, scale: number): CameraState => ({
  cx: SCENES[i].x + WIDTH / 2,
  cy: SCENES[i].y + HEIGHT / 2,
  scale,
});

// Final pull-back reveals the last two scenes laid out on the paper.
const PULLBACK: CameraState = {
  cx: (SCENES[4].x + SCENES[5].x) / 2 + WIDTH / 2,
  cy: (SCENES[4].y + SCENES[5].y) / 2 + HEIGHT / 2,
  scale: 0.44,
};

const KEYFRAMES: Keyframe[] = (() => {
  const k: Keyframe[] = [];
  // Opening: camera lands from a slight push-in (crisp, mechanical).
  k.push({frame: -26, ...state(0, 1.1), ease: EASE.LINEAR});
  k.push({frame: 26, ...state(0, BASE_SCALE[0]), ease: EASE.MECH});
  for (let i = 0; i < 6; i++) {
    // end of hold: gentle drift
    k.push({frame: SCENES[i].end, ...state(i, BASE_SCALE[i] + DRIFT), ease: EASE.LINEAR});
    if (i < 5) {
      // arrival at next scene
      k.push({
        frame: SCENES[i].end + MOVE,
        ...state(i + 1, BASE_SCALE[i + 1]),
        ease: EASE.MECH,
      });
    }
  }
  k.push({frame: TOTAL_FRAMES, ...PULLBACK, ease: EASE.MECH});
  return k;
})();

export const evaluateCamera = (frame: number): CameraState => {
  if (frame <= KEYFRAMES[0].frame) {
    return KEYFRAMES[0];
  }
  const last = KEYFRAMES[KEYFRAMES.length - 1];
  if (frame >= last.frame) {
    return last;
  }
  let i = 0;
  while (KEYFRAMES[i + 1].frame < frame) {
    i++;
  }
  const a = KEYFRAMES[i];
  const b = KEYFRAMES[i + 1];
  const t = Math.max(0, Math.min(1, (frame - a.frame) / (b.frame - a.frame)));
  const e = b.ease(t);
  return {
    cx: a.cx + (b.cx - a.cx) * e,
    cy: a.cy + (b.cy - a.cy) * e,
    scale: a.scale + (b.scale - a.scale) * e,
  };
};
