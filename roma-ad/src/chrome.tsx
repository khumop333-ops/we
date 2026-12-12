import React from 'react';
import {Img, staticFile, useCurrentFrame} from 'remotion';
import {COLORS, EASE, FONTS, WIDTH, HEIGHT} from './theme';
import {anim} from './ui';

/** Brand-consistent photography: forest multiply keeps every photo on-palette. */
export const Photo: React.FC<{
  src: string;
  style?: React.CSSProperties;
  overlay?: number;
  rotate?: number;
  scale?: number;
}> = ({src, style, overlay = 0.55, rotate = 0, scale = 1}) => (
  <div style={{position: 'absolute', overflow: 'hidden', ...style}}>
    <Img
      src={staticFile(`img/${src}`)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: `scale(${scale}) rotate(${rotate}deg)`,
      }}
    />
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: COLORS.forest,
        opacity: overlay,
        mixBlendMode: 'multiply',
      }}
    />
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: `linear-gradient(180deg, ${COLORS.deep} 0%, rgba(15,58,45,0.10) 42%, rgba(15,58,45,0.92) 100%)`,
        opacity: 0.85,
      }}
    />
  </div>
);

/** Thin progress rail across the top — signals "ad" and holds attention. */
export const ProgressRail: React.FC<{total: number}> = ({total}) => {
  const frame = useCurrentFrame();
  const p = Math.min(1, frame / total);
  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width: WIDTH,
        height: 7,
        background: 'rgba(255,255,255,0.16)',
        zIndex: 60,
      }}
    >
      <div
        style={{
          width: `${p * 100}%`,
          height: '100%',
          background: COLORS.sage,
        }}
      />
    </div>
  );
};

/** Fixed film grain + vignette so flat vector scenes gain texture. */
export const Grain: React.FC = () => (
  <>
    {/* Tiled noise still (scripts uses PIL) — a per-frame feTurbulence filter
        costs ~2 s/frame at 1080x1920, so the grain ships as a texture instead. */}
    <div
      style={{
        position: 'absolute',
        inset: 0,
        backgroundImage: `url(${staticFile('img/grain.jpg')})`,
        backgroundRepeat: 'repeat',
        backgroundSize: '420px 420px',
        mixBlendMode: 'overlay',
        opacity: 0.14,
        zIndex: 55,
        pointerEvents: 'none',
      }}
    />
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: 'radial-gradient(120% 88% at 50% 46%, rgba(0,0,0,0) 54%, rgba(6,32,24,0.34) 100%)',
        zIndex: 54,
        pointerEvents: 'none',
      }}
    />
  </>
);

/** Persistent corner lockup: mark + domain, low-key so scenes stay hero. */
export const CornerLockup: React.FC<{opacity?: number}> = ({opacity = 1}) => (
  <div
    style={{
      position: 'absolute',
      bottom: 62,
      left: 0,
      right: 0,
      display: 'flex',
      justifyContent: 'center',
      alignItems: 'center',
      gap: 12,
      opacity: opacity * 0.85,
      zIndex: 58,
    }}
  >
    <span
      style={{
        fontFamily: FONTS.sans,
        fontWeight: 800,
        fontSize: 26,
        letterSpacing: '0.32em',
        color: COLORS.sage,
      }}
    >
      ROMA
    </span>
    <span style={{width: 5, height: 5, borderRadius: 3, background: COLORS.sage, opacity: 0.7}} />
    <span
      style={{
        fontFamily: FONTS.sans,
        fontWeight: 600,
        fontSize: 26,
        letterSpacing: '0.12em',
        color: 'rgba(255,255,255,0.62)',
      }}
    >
      roma.africa
    </span>
  </div>
);

/** Scene entrance: each cut lands with a short scale settle, never a flash. */
export const SceneWrap: React.FC<{
  t: number;
  children: React.ReactNode;
  background: string;
}> = ({t, children, background}) => {
  const p = anim(t, [0, 9], [0, 1], EASE.OUT);
  const s = 1.035 - 0.035 * p;
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background,
        opacity: p,
        transform: `scale(${s})`,
        transformOrigin: '50% 46%',
        overflow: 'hidden',
      }}
    >
      {children}
    </div>
  );
};

export const CANVAS = {WIDTH, HEIGHT, SAFE: 76};
