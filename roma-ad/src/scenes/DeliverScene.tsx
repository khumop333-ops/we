import React from 'react';
import {COLORS, EASE, FONTS} from '../theme';
import {anim} from '../ui';
import {ChevronPattern} from '../pattern';
import {Photo, SceneWrap} from '../chrome';
import {ForkKnife, Cart, Bag} from '../icons';
import type {SceneDef} from '../timeline';

type Card = {icon: React.ReactNode; title: string; sub: string; img: string};

const CARDS: Card[] = [
  {
    icon: <ForkKnife size={54} color={COLORS.deep} strokeWidth={1.7} />,
    title: 'ROMA Food',
    sub: 'Street food, meals',
    img: 'restaurant-1.jpg',
  },
  {
    icon: <Cart size={54} color={COLORS.deep} strokeWidth={1.7} />,
    title: 'ROMA Shopping',
    sub: 'Groceries, staples',
    img: 'restaurant-2.jpg',
  },
  {
    icon: <Bag size={54} color={COLORS.deep} strokeWidth={1.7} />,
    title: 'ROMA Errands',
    sub: 'Everyday essentials',
    img: 'restaurant-3.jpg',
  },
];

/** Hero photograph column layout: one wide frame + three service cards. */
export const DeliverScene: React.FC<{t: number; frame: number; s: SceneDef}> = ({t, s}) => {
  const b = (f: number) => f - s.voiceStart;

  const headIn = anim(t, [b(2), b(18)], [0, 1], EASE.MECH);
  const subIn = anim(t, [b(14), b(30)], [0, 1], EASE.OUT);
  const heroIn = anim(t, [b(-8), b(10)], [0, 1], EASE.RISE);
  const heroScale = anim(t, [b(-8), s.end - s.start], [1.12, 1], EASE.OUT);

  return (
    <SceneWrap t={t} background={COLORS.forest}>
      <ChevronPattern opacity={0.1} size={200} fade="bottom" />

      {/* hero photograph */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 640,
          opacity: heroIn,
          transform: `scale(${heroScale})`,
          transformOrigin: '50% 0%',
        }}
      >
        <Photo
          src="hero-food.jpg"
          overlay={0.42}
          style={{position: 'absolute', inset: 0}}
          scale={1.1}
        />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `linear-gradient(180deg, rgba(15,58,45,0.55) 0%, rgba(27,77,62,0.10) 34%, ${COLORS.forest} 96%)`,
          }}
        />
      </div>

      {/* scrim that dissolves the photo edge into the green field (no seam) */}
      <div
        style={{
          position: 'absolute',
          top: 300,
          left: 0,
          right: 0,
          height: 420,
          background: `linear-gradient(180deg, rgba(27,77,62,0) 0%, rgba(27,77,62,0.55) 34%, ${COLORS.forest} 88%)`,
          pointerEvents: 'none',
        }}
      />

      {/* headline block */}
      <div style={{position: 'absolute', top: 398, left: 72, right: 72}}>
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 24,
            letterSpacing: '0.3em',
            color: COLORS.sage,
            opacity: anim(t, [b(-6), b(8)], [0, 1], EASE.OUT),
          }}
        >
          WE DELIVER
        </div>
        <div style={{overflow: 'hidden', marginTop: 18}}>
          <div
            style={{
              transform: `translateY(${(1 - headIn) * 106}%)`,
              fontFamily: FONTS.sans,
              fontWeight: 900,
              fontSize: 92,
              lineHeight: 1.04,
              letterSpacing: '-0.03em',
              color: COLORS.white,
              maxWidth: 900,
              textShadow: '0 6px 30px rgba(6,32,24,0.55)',
            }}
          >
            Directly from <span style={{color: COLORS.sage}}>this store.</span>
          </div>
        </div>
        <div
          style={{
            marginTop: 22,
            fontFamily: FONTS.sans,
            fontWeight: 500,
            fontSize: 32,
            lineHeight: 1.45,
            color: COLORS.whiteSoft,
            opacity: subIn,
            transform: `translateY(${(1 - subIn) * 18}px)`,
            maxWidth: 780,
          }}
        >
          The kitchens and shops you already know — now at your door.
        </div>
      </div>

      {/* service cards */}
      <div style={{position: 'absolute', top: 960, left: 60, right: 60}}>
        {CARDS.map((c, i) => {
          const p = anim(t, [b(26 + i * 26), b(26 + i * 26) + 22], [0, 1], EASE.RISE);
          const press = anim(t, [b(96 + i * 10), b(96 + i * 10) + 10], [0, 1], EASE.SNAP);
          return (
            <div
              key={c.title}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 26,
                height: 208,
                marginBottom: 22,
                padding: 18,
                borderRadius: 30,
                background: COLORS.light,
                boxShadow: '0 24px 60px rgba(6,32,24,0.34)',
                opacity: p,
                transform: `translateY(${(1 - p) * 46}px) scale(${1 - press * 0.012})`,
              }}
            >
              <div
                style={{
                  width: 250,
                  height: 172,
                  borderRadius: 20,
                  overflow: 'hidden',
                  position: 'relative',
                  flexShrink: 0,
                }}
              >
                <Photo src={c.img} overlay={0.5} style={{position: 'absolute', inset: 0}} scale={1.06} />
              </div>
              <div style={{flex: 1}}>
                <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
                  <div
                    style={{
                      width: 62,
                      height: 62,
                      borderRadius: 20,
                      background: COLORS.sageSoft,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    {c.icon}
                  </div>
                  <div
                    style={{
                      fontFamily: FONTS.sans,
                      fontWeight: 800,
                      fontSize: 42,
                      letterSpacing: '-0.02em',
                      color: COLORS.deep,
                    }}
                  >
                    {c.title}
                  </div>
                </div>
                <div
                  style={{
                    marginTop: 12,
                    marginLeft: 76,
                    fontFamily: FONTS.sans,
                    fontWeight: 500,
                    fontSize: 28,
                    color: 'rgba(15,58,45,0.62)',
                  }}
                >
                  {c.sub}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* trust strip — concrete, verifiable promises only */}
      <div
        style={{
          position: 'absolute',
          top: 1688,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          gap: 26,
          opacity: anim(t, [b(120), b(138)], [0, 1], EASE.OUT),
        }}
      >
        {['NO APP', 'NO MINIMUM', 'R20 DELIVERY'].map((label, i) => (
          <React.Fragment key={label}>
            {i > 0 ? (
              <span style={{width: 6, height: 6, borderRadius: 3, background: COLORS.sage, opacity: 0.7}} />
            ) : null}
            <span
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 23,
                letterSpacing: '0.2em',
                color: 'rgba(255,255,255,0.7)',
              }}
            >
              {label}
            </span>
          </React.Fragment>
        ))}
      </div>
    </SceneWrap>
  );
};
