import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {ZigZagStrip} from '../pattern';
import {Img, staticFile} from 'remotion';
import {anim} from '../ui';
import {ChevronPattern} from '../pattern';
import {SceneWrap} from '../chrome';
import {Search} from '../icons';
import type {SceneDef} from '../timeline';

const DISHES = ['Pap & wors', 'Bunny chow', 'Kota', 'Magwinya', 'Boerewors roll', 'Hake & chips'];

const TYPE = 'Pap and wors';

/** Scene 03 — browse the kitchens, search any dish, no app to install. */
export const BrowseScene: React.FC<{t: number; frame: number; s: SceneDef}> = ({t, frame, s}) => {
  const b = (f: number) => f - s.voiceStart;

  const headIn = anim(t, [b(0), b(16)], [0, 1], EASE.MECH);
  const barIn = anim(t, [b(14), b(30)], [0, 1], EASE.RISE);
  const caretOn = Math.sin(t / 4) > -0.2;

  // Typed query — deterministic, completes inside the "search any dish" beat.
  const typeStart = b(30);
  const typeEnd = b(66);
  const typed = Math.round(
    Math.max(0, Math.min(1, (t - typeStart) / Math.max(1, typeEnd - typeStart))) * TYPE.length
  );

  const resultsIn = anim(t, [b(66), b(82)], [0, 1], EASE.OUT);

  return (
    <SceneWrap t={t} background={COLORS.light}>
      <ChevronPattern color={COLORS.forest} opacity={0.05} size={200} fade="center" />

      <div style={{position: 'absolute', top: 236, left: 72, right: 72}}>
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 24,
            letterSpacing: '0.3em',
            color: 'rgba(27,77,62,0.55)',
            opacity: anim(t, [b(-6), b(8)], [0, 1], EASE.OUT),
          }}
        >
          BROWSE · SEARCH · ORDER
        </div>
        <div style={{overflow: 'hidden', marginTop: 18}}>
          <div
            style={{
              transform: `translateY(${(1 - headIn) * 106}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 96,
              lineHeight: 1.05,
              letterSpacing: '-0.035em',
              color: COLORS.deep,
            }}
          >
            Find your
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              transform: `translateY(${(1 - anim(t, [b(8), b(24)], [0, 1], EASE.MECH)) * 106}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 96,
              lineHeight: 1.05,
              letterSpacing: '-0.035em',
              color: COLORS.forest,
            }}
          >
            favourite<span style={{color: COLORS.sage}}>.</span>
          </div>
        </div>
      </div>

      {/* search bar */}
      <div
        style={{
          position: 'absolute',
          top: 640,
          left: 72,
          right: 72,
          height: 132,
          borderRadius: 999,
          background: COLORS.white,
          border: `2px solid ${COLORS.forestLine}`,
          boxShadow: '0 26px 64px rgba(15,58,45,0.16)',
          display: 'flex',
          alignItems: 'center',
          gap: 24,
          padding: '0 44px',
          opacity: barIn,
          transform: `translateY(${(1 - barIn) * 30}px)`,
        }}
      >
        <Search size={44} color="rgba(27,77,62,0.55)" />
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 600,
            fontSize: 42,
            color: typed > 0 ? COLORS.deep : 'rgba(27,77,62,0.42)',
          }}
        >
          {typed > 0 ? TYPE.slice(0, typed) : 'Search a dish or kitchen'}
        </div>
        <div
          style={{
            width: 3,
            height: 44,
            background: COLORS.forest,
            opacity: caretOn ? 1 : 0,
            marginLeft: -14,
          }}
        />
      </div>

      {/* dish chips */}
      <div
        style={{
          position: 'absolute',
          top: 836,
          left: 72,
          right: 60,
          display: 'flex',
          flexWrap: 'wrap',
          gap: 16,
          opacity: resultsIn,
        }}
      >
        {DISHES.map((d, i) => {
          const p = anim(t, [b(70 + i * 5), b(70 + i * 5) + 14], [0, 1], EASE.RISE);
          return (
            <span
              key={d}
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 600,
                fontSize: 28,
                color: COLORS.forest,
                background: 'rgba(164,180,148,0.34)',
                border: `1.5px solid ${COLORS.sageLine}`,
                borderRadius: 999,
                padding: '16px 30px',
                opacity: p,
                transform: `translateY(${(1 - p) * 18}px)`,
              }}
            >
              {d}
            </span>
          );
        })}
      </div>

      {/* store tiles */}
      <div style={{position: 'absolute', top: 1062, left: 72, right: 72, display: 'flex', gap: 22}}>
        {['restaurant-1.jpg', 'restaurant-2.jpg', 'restaurant-3.jpg'].map((img, i) => {
          const p = anim(t, [b(84 + i * 8), b(84 + i * 8) + 20], [0, 1], EASE.RISE);
          return (
            <div
              key={img}
              style={{
                flex: 1,
                height: 330,
                borderRadius: 26,
                overflow: 'hidden',
                position: 'relative',
                boxShadow: '0 22px 50px rgba(15,58,45,0.22)',
                opacity: p,
                transform: `translateY(${(1 - p) * 34}px)`,
              }}
            >
              <Img
                src={staticFile(`img/${img}`)}
                style={{width: '100%', height: '100%', objectFit: 'cover'}}
              />
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  background: `linear-gradient(180deg, rgba(15,58,45,0.05) 30%, rgba(15,58,45,0.85) 100%)`,
                }}
              />
            </div>
          );
        })}
      </div>

      {/* no-app statement */}
      <div
        style={{
          position: 'absolute',
          top: 1470,
          left: 72,
          right: 72,
          display: 'flex',
          alignItems: 'center',
          gap: 18,
          opacity: anim(t, [b(104), b(120)], [0, 1], EASE.OUT),
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            background: COLORS.forest,
            borderRadius: 999,
            padding: '18px 34px',
          }}
        >
          <div style={{width: 12, height: 12, borderRadius: 4, background: COLORS.sage}} />
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 27,
              letterSpacing: '0.14em',
              color: COLORS.white,
            }}
          >
            NO APP TO INSTALL
          </span>
        </div>
      </div>
      {/* bottom band: what happens next, in ROMA's own words */}
      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          paddingBottom: 58,
          opacity: anim(t, [b(116), b(132)], [0, 1], EASE.OUT),
        }}
      >
        <ZigZagStrip color={COLORS.sageLine} height={20} />
        <div
          style={{
            marginTop: 30,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            gap: 18,
          }}
        >
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 23,
              letterSpacing: '0.22em',
              color: 'rgba(27,77,62,0.62)',
            }}
          >
            BROWSE ONLINE
          </span>
          <span style={{width: 42, height: 2, background: COLORS.sageLine}} />
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 23,
              letterSpacing: '0.22em',
              color: 'rgba(27,77,62,0.62)',
            }}
          >
            ORDER ON WHATSAPP
          </span>
        </div>
      </div>
    </SceneWrap>
  );
};
