import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {Camera} from './Camera';
import {Dissolve, Label, Line, Reveal, Rule, Scrim} from './ui';
import {COLORS, FONTS} from './theme';
import {DISSOLVE, MOVES, TOTAL_FRAMES, settleFrame} from './timeline';

/** Fades a block of type in and back out inside a camera move. */
const Window: React.FC<{
  from: number;
  to: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({from, to, children, style}) => {
  const frame = useCurrentFrame();
  const inT = interpolate(frame, [from, from + 22], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const outT = interpolate(frame, [to - 20, to], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return <div style={{opacity: Math.min(inT, outT), ...style}}>{children}</div>;
};

/** Type block on the deck's lower-left margin. */
const Margin: React.FC<{children: React.ReactNode; bottom?: number}> = ({
  children,
  bottom = 124,
}) => (
  <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'flex-start'}}>
    <div style={{position: 'absolute', left: 132, bottom, width: 1200}}>
      {children}
    </div>
  </AbsoluteFill>
);

const settle = MOVES.map(settleFrame);

export const Film: React.FC = () => {
  const frame = useCurrentFrame();

  const openFade = interpolate(frame, [0, 14], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  // sign-off dims the table so the mark reads
  const endDim = interpolate(frame, [MOVES[4].from, MOVES[4].from + 40], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{backgroundColor: '#0B0805'}}>
      <Audio src={staticFile('audio/score.wav')} volume={0.82} />

      {/* Two spoken lines only; the score carries everything else. */}
      {/* Each wav opens with 250-310 ms of silence. trimBefore/trimAfter drop
          it, so the frame number is the moment of speech rather than the moment
          the file starts — otherwise every line runs a third of a second late. */}
      <Sequence from={69}>
        <Audio src={staticFile('audio/vo-1.wav')} volume={1}
               trimBefore={9} trimAfter={95} />
      </Sequence>
      <Sequence from={636}>
        <Audio src={staticFile('audio/vo-2.wav')} volume={1}
               trimBefore={8} trimAfter={73} />
      </Sequence>

      <AbsoluteFill style={{opacity: openFade}}>
        <Camera>
          <Scrim strength={0.9} />

          {/* i. the cooked plate -------------------------------------------- */}
          <Window from={settle[0]} to={MOVES[0].to}>
            <Margin>
              <Rule at={settle[0]} />
              <Reveal at={settle[0] + 6} style={{marginTop: 30}}>
                <Label>Pretoria Central</Label>
              </Reveal>
              <Reveal at={settle[0] + 14} style={{marginTop: 26}}>
                <Line size={86}>
                  Everything on this table
                  <br />
                  started somewhere else.
                </Line>
              </Reveal>
            </Margin>
          </Window>

          {/* ii. the kitchens ------------------------------------------------ */}
          <Dissolve at={MOVES[1].from} dur={DISSOLVE}>
          <Window from={MOVES[1].from + DISSOLVE} to={MOVES[1].to}>
            <Margin>
              <Rule at={settle[1]} />
              <Reveal at={settle[1] + 6} style={{marginTop: 30}}>
                <Label>The kitchens</Label>
              </Reveal>
              <Reveal at={settle[1] + 14} style={{marginTop: 26}}>
                <Line size={96}>
                  A kitchen down
                  <br />
                  the road.
                </Line>
              </Reveal>
            </Margin>
          </Window>
          </Dissolve>

          {/* iii. the shops -------------------------------------------------- */}
          <Dissolve at={MOVES[2].from} dur={DISSOLVE}>
          <Window from={MOVES[2].from + DISSOLVE} to={MOVES[2].to}>
            <Margin>
              <Rule at={settle[2]} />
              <Reveal at={settle[2] + 6} style={{marginTop: 30}}>
                <Label>The shops</Label>
              </Reveal>
              <Reveal at={settle[2] + 14} style={{marginTop: 26}}>
                <Line size={96}>
                  A shop on
                  <br />
                  the corner.
                </Line>
              </Reveal>
            </Margin>
          </Window>
          </Dissolve>

          {/* iv. the table ---------------------------------------------------- */}
          <Dissolve at={MOVES[3].from} dur={DISSOLVE}>
          <Window from={MOVES[3].from + DISSOLVE} to={MOVES[3].to}>
            <Margin>
              <Rule at={settle[3]} />
              <Reveal at={settle[3] + 6} style={{marginTop: 30}}>
                <Label>The table</Label>
              </Reveal>
              <Reveal at={settle[3] + 14} style={{marginTop: 26}}>
                <Line size={96}>
                  All that's left
                  <br />
                  is to sit down.
                </Line>
              </Reveal>
            </Margin>
          </Window>
          </Dissolve>

          {/* v. sign-off ------------------------------------------------------ */}
          <Window from={MOVES[4].from} to={TOTAL_FRAMES + 1}>
            <AbsoluteFill
              style={{backgroundColor: `rgba(10,6,2,${0.5 * endDim})`}}
            />
            <AbsoluteFill
              style={{
                alignItems: 'center',
                justifyContent: 'center',
                flexDirection: 'column',
                textAlign: 'center',
              }}
            >
              <Reveal at={MOVES[4].from + 8} rise={16}>
                <Img
                  src={staticFile('img/roma-mark.png')}
                  style={{
                    width: 108,
                    height: 108,
                    display: 'block',
                    filter: 'brightness(0) invert(1)',
                    opacity: 0.94,
                  }}
                />
              </Reveal>
              <Reveal at={MOVES[4].from + 20} rise={20} style={{marginTop: 32}}>
                <div
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 72,
                    fontWeight: 800,
                    letterSpacing: '0.30em',
                    textIndent: '0.30em',
                    color: COLORS.cream,
                    textShadow: '0 2px 30px rgba(10,6,2,0.6)',
                  }}
                >
                  ROMA
                </div>
              </Reveal>
              <Reveal at={MOVES[4].from + 34} rise={14} style={{marginTop: 30}}>
                <div style={{width: 54, height: 3, background: COLORS.ember, margin: '0 auto'}} />
              </Reveal>
              <Reveal at={MOVES[4].from + 46} rise={14} style={{marginTop: 28}}>
                <div
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 23,
                    fontWeight: 600,
                    letterSpacing: '0.42em',
                    textIndent: '0.42em',
                    color: COLORS.honey,
                  }}
                >
                  ROMA.AFRICA
                </div>
              </Reveal>
            </AbsoluteFill>
          </Window>
        </Camera>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
