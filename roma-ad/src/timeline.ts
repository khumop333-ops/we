import audio from './audio.json';
import {FPS} from './theme';

export type SceneAudio = {dur: number; lead: number; tail: number};

const A = audio as unknown as Record<string, SceneAudio>;

export type SceneDef = {
  /** 1-based narration clip id — also the scene identity */
  id: number;
  /** index of this scene inside its cut */
  index: number;
  /** frame the WAV starts (includes its leading silence) */
  audioStart: number;
  /** frame the first syllable is heard — anchors captions + reveals */
  voiceStart: number;
  /** last frame of the last spoken syllable */
  voiceEnd: number;
  /** scene mount */
  start: number;
  /** scene ends, next one mounts */
  end: number;
  /** spoken length in frames */
  spoken: number;
  wav: string;
};

const toFrames = (s: number): number => Math.round(s * FPS);

/**
 * Narration-driven schedule.
 *
 * Every clip WAV carries ~0.26 s of leading silence and ~0.35 s of trailing
 * silence (measured, not assumed — see `scripts/measure-audio.py`). The
 * timeline anchors on the *first spoken syllable*, not the file start, so
 * reveals and wipes land on the voice instead of drifting ahead of it.
 *
 * Building from a list of ids means one codebase produces the 34 s master and
 * the 15 s paid-social cut with frame-exact sync in both.
 */
export const buildTimeline = (
  ids: number[],
  opts: {preRoll?: number; gap?: number; outro?: number} = {}
): SceneDef[] => {
  const preRoll = opts.preRoll ?? 24;
  const gap = opts.gap ?? 8;
  let cursor = preRoll;
  return ids.map((id, index) => {
    const a = A[`clip-${id}`];
    if (!a) {
      throw new Error(`No measured audio for clip-${id} — run scripts/measure-audio.py`);
    }
    const audioStart = cursor;
    const voiceStart = audioStart + toFrames(a.lead);
    const spoken = toFrames(a.dur - a.lead - a.tail);
    const voiceEnd = voiceStart + spoken;
    const end = voiceEnd + toFrames(a.tail) + gap;
    cursor = end;
    return {
      id,
      index,
      audioStart,
      voiceStart,
      voiceEnd,
      start: index === 0 ? 0 : audioStart,
      end,
      spoken,
      wav: `audio/clip-${id}.wav`,
    };
  });
};

/** The 34 s master: all six scenes, brand house style. */
export const SCENES = buildTimeline([1, 2, 3, 4, 5, 6]);
export const OUTRO = 112;

export const totalFor = (scenes: SceneDef[], outro = OUTRO): number =>
  scenes[scenes.length - 1].end + outro;
