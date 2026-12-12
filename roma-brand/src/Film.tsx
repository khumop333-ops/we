import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {COLORS, FONTS} from './theme';
import {BAR, BEAT, SHOTS} from './timeline';
import {Grain} from './ui';
import {OpenShot} from './shots/OpenShot';
import {StreetShot} from './shots/StreetShot';
import {FoodShot} from './shots/FoodShot';
import {ShopsShot} from './shots/ShopsShot';
import {HomeShot} from './shots/HomeShot';
import {HungryShot} from './shots/HungryShot';
import {RapidShot} from './shots/RapidShot';
import {ServicesShot} from './shots/ServicesShot';
import {BrandShot} from './shots/BrandShot';

const COMPONENTS: Record<string, React.FC<{t: number; frame: number}>> = {
  open: OpenShot,
  street: StreetShot,
  food: FoodShot,
  shops: ShopsShot,
  home: HomeShot,
  hungry: HungryShot,
  rapid: RapidShot,
  services: ServicesShot,
  brand: BrandShot,
};

/**
 * Beat-cut flash: on every downbeat that is *not* a shot change, a 2-frame
 * sage bloom lifts the frame. It is what makes a still-photo edit feel cut to
 * the music rather than slideshowed over it.
 */
const BeatFlash: React.FC<{frame: number}> = ({frame}) => {
  const phase = frame % BEAT;
  if (phase > 2) {
    return null;
  }
  const strength = 0.11 * (1 - phase / 2);
  return (
    <AbsoluteFill
      style={{background: COLORS.sage, opacity: strength, zIndex: 35, pointerEvents: 'none'}}
    />
  );
};

/**
 * Voice windows, in frames. The last line starts on the downbeat of the final
 * bar so it lands *inside* the end card rather than over the outgoing shot.
 */
const VOICE_FOOD = BEAT * 4; // 72 — start of bar 2
const VOICE_BRAND = BAR * 8; // 576 — start of bar 9

/** Duck the score under the two spoken lines (no mixer sidechain available). */
const scoreVolume = (frame: number): number => {
  const foodEnd = VOICE_FOOD + 124;
  const brandEnd = VOICE_BRAND + 100;
  const inWindow = (frame >= VOICE_FOOD && frame < foodEnd) || (frame >= VOICE_BRAND && frame < brandEnd);
  // 6-frame ramp on each side so the duck is felt, not heard
  const near = (a: number) => frame >= a - 6 && frame <= a + 6;
  if (inWindow) {
    return 0.34;
  }
  if (near(VOICE_FOOD) || near(foodEnd) || near(VOICE_BRAND) || near(brandEnd)) {
    return 0.62;
  }
  return 1;
};

export const Film: React.FC = () => {
  const frame = useCurrentFrame();
  const shot = SHOTS.find((s) => frame >= s.from && frame < s.to) ?? SHOTS[SHOTS.length - 1];
  const ShotComp = COMPONENTS[shot.id];
  const local = frame - shot.from;

  return (
    <AbsoluteFill style={{backgroundColor: COLORS.deep, fontFamily: FONTS.sans}}>
      <ShotComp key={shot.id} t={local} frame={frame} />

      <BeatFlash frame={frame} />
      <Grain opacity={0.13} />

      {/* The score carries the film; it ducks under the two spoken lines. */}
      <Audio src={staticFile('audio/score.wav')} volume={scoreVolume} />

      {/* Two spoken lines only — the street hook and the sign-off. */}
      <Sequence from={VOICE_FOOD} name="voice-street">
        <Audio src={staticFile('audio/clip-1.wav')} volume={1.5} />
      </Sequence>
      <Sequence from={VOICE_BRAND} name="voice-brand">
        <Audio src={staticFile('audio/clip-2.wav')} volume={1.5} />
      </Sequence>
    </AbsoluteFill>
  );
};
