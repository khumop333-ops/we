import React from 'react';
import {interpolate, staticFile} from 'remotion';
import {anim, Card, SceneHeader, StatStrip, Watermark} from '../ui';
import {COLORS, EASE, FONTS} from '../theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const TILES = [
  {img: 'restaurant-1.jpg', label: 'South African'},
  {img: 'restaurant-2.jpg', label: 'Grill & BBQ'},
  {img: 'restaurant-3.jpg', label: 'Seafood'},
];

const DISHES = [
  'Pap & Wors',
  'Bunny Chow',
  'Boerewors Roll',
  'Hake & Chips',
  'Malva Pudding',
  'Kotas',
  'Magwinya',
];

/**
 * Scene 02 — browse & search: hero search bar, neighbourhood tiles,
 * dish chips. Copy from roma.africa homepage.
 */
export const BrowseScene: React.FC<{t: number}> = ({t}) => {
  const searchIn = anim(t, [2, 22], [0, 1], EASE.RISE);
  const caret = Math.sin(t / 4) > 0 ? 1 : 0.15;

  return (
    <>
      <Watermark t={t} numeral="02" top={1430} />
      <SceneHeader
        t={t}
        left="02 · Browse"
        right="Pretoria Central"
        title={
          <>
            Find your <span style={{color: COLORS.primary}}>favourite.</span>
          </>
        }
      />

      {/* search bar mock */}
      <div
        style={{
          position: 'absolute',
          top: 440,
          left: 84,
          right: 84,
          opacity: searchIn,
          transform: `translateY(${(1 - searchIn) * 20}px)`,
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 20,
            height: 96,
            borderRadius: 999,
            background: COLORS.card,
            border: '1.5px solid rgba(20,56,38,0.12)',
            boxShadow: '0 16px 40px rgba(20,56,38,0.10)',
            padding: '0 36px',
          }}
        >
          <svg width="30" height="30" viewBox="0 0 24 24" fill="none" style={{flexShrink: 0}}>
            <circle cx="10.5" cy="10.5" r="6.5" stroke={COLORS.inkFaint} strokeWidth={2.4} />
            <path d="M15.5 15.5 L21 21" stroke={COLORS.inkFaint} strokeWidth={2.4} strokeLinecap="round" />
          </svg>
          <span
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 400,
              fontSize: 32,
              color: COLORS.inkFaint,
            }}
          >
            Search for restaurants or dishes…
          </span>
          <span
            style={{
              width: 3,
              height: 38,
              background: COLORS.primary,
              opacity: caret,
              marginLeft: -6,
            }}
          />
        </div>
      </div>

      {/* neighbourhood tiles */}
      {TILES.map((tile, i) => {
        const tileIn = anim(t, [26 + i * 9, 26 + i * 9 + 24], [0, 1], EASE.RISE);
        return (
          <div
            key={tile.label}
            style={{
              position: 'absolute',
              top: 596,
              left: 84 + i * 309,
              width: 293,
              opacity: tileIn,
              transform: `translateY(${(1 - tileIn) * 26}px)`,
            }}
          >
            <Card t={t} delay={26 + i * 9} style={{padding: 0, overflow: 'hidden'}}>
              <img
                src={staticFile(tile.img)}
                alt=""
                style={{
                  display: 'block',
                  width: 293,
                  height: 210,
                  objectFit: 'cover',
                }}
              />
              <div
                style={{
                  padding: '20px 24px 24px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 8,
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontWeight: 700,
                    fontSize: 27,
                    color: COLORS.ink,
                  }}
                >
                  {tile.label}
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontWeight: 400,
                    fontSize: 20,
                    letterSpacing: '0.08em',
                    color: COLORS.inkFaint,
                  }}
                >
                  PRETORIA CENTRAL
                </span>
              </div>
            </Card>
          </div>
        );
      })}

      {/* popular-picks aside */}
      <div
        style={{
          position: 'absolute',
          top: 1020,
          left: 84,
          fontFamily: FONTS.serif,
          fontStyle: 'italic',
          fontWeight: 400,
          fontSize: 34,
          color: COLORS.inkSoft,
          opacity: anim(t, [56, 78], [0, 1], EASE.OUT),
        }}
      >
        Popular picks from the neighbourhood.
      </div>

      {/* dish chips */}
      <div
        style={{
          position: 'absolute',
          top: 1100,
          left: 84,
          right: 84,
          display: 'flex',
          flexWrap: 'wrap',
          gap: 16,
        }}
      >
        {DISHES.map((d, i) => {
          const chipIn = anim(t, [64 + i * 5, 64 + i * 5 + 18], [0, 1], EASE.RISE);
          const hot = i === 5 || i === 6; // kotas + magwinya — brand's own og-image food
          return (
            <span
              key={d}
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 600,
                fontSize: 27,
                color: hot ? '#FFFFFF' : COLORS.ink,
                background: hot ? COLORS.primary : COLORS.card,
                border: hot ? 'none' : '1.5px solid rgba(20,56,38,0.14)',
                borderRadius: 999,
                padding: '15px 30px',
                boxShadow: hot ? '0 10px 24px rgba(190,80,40,0.28)' : '0 6px 16px rgba(20,56,38,0.06)',
                opacity: chipIn,
                transform: `translateY(${(1 - chipIn) * 16}px)`,
              }}
            >
              {d}
            </span>
          );
        })}
      </div>

      <StatStrip
        t={t}
        top={1548}
        items={['PRETORIA CENTRAL', 'NO APP TO INSTALL', 'SEARCH ANY DISH']}
        delay={96}
      />
    </>
  );
};
