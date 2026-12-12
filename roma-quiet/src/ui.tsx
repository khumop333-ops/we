import React from 'react';
import {Img, interpolate, staticFile} from 'remotion';
import {COLORS, EASE, FONTS} from './theme';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const anim = (
  t: number,
  from: [number, number],
  to: [number, number],
  easing = EASE.OUT
): number => interpolate(t, from, to, {...clamp, easing});

/** Photograph held inside a printed frame — the whole visual language here. */
export const Plate: React.FC<{
  src: string;
  /** slow drift, e.g. [1.02, 1.10] across the hold */
  scale?: number;
  style?: React.CSSProperties;
  grayscale?: number;
}> = ({src, scale = 1, style, grayscale = 0}) => (
  <div style={{position: 'absolute', overflow: 'hidden', ...style}}>
    <Img
      src={staticFile(`img/${src}`)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: `scale(${scale})`,
        filter: grayscale ? `grayscale(${grayscale})` : undefined,
      }}
    />
  </div>
);

/** Paper ground: warm off-white, faint fibre grain, nothing else. */
export const Paper: React.FC = () => (
  <div style={{position: 'absolute', inset: 0, background: COLORS.paper}}>
    <div
      style={{
        position: 'absolute',
        inset: 0,
        backgroundImage: `url(${staticFile('img/grain.jpg')})`,
        backgroundRepeat: 'repeat',
        backgroundSize: '420px 420px',
        opacity: 0.35,
        mixBlendMode: 'multiply',
      }}
    />
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background:
          'radial-gradient(120% 100% at 50% 42%, rgba(0,0,0,0) 55%, rgba(58,46,32,0.10) 100%)',
      }}
    />
  </div>
);

/** Small caps label set like a figure caption. */
export const Caption: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
  color?: string;
}> = ({children, style, color = COLORS.inkFaint}) => (
  <div
    style={{
      fontFamily: FONTS.sans,
      fontWeight: 600,
      fontSize: 20,
      letterSpacing: '0.28em',
      textTransform: 'uppercase',
      color,
      ...style,
    }}
  >
    {children}
  </div>
);

/** Thin drawn rule — the only graphic device allowed in this cut. */
export const Rule: React.FC<{progress: number; style?: React.CSSProperties}> = ({progress, style}) => (
  <div
    style={{
      height: 1.5,
      background: COLORS.rule,
      transformOrigin: 'left center',
      transform: `scaleX(${progress})`,
      ...style,
    }}
  />
);

/** Line of type that lifts into place, slowly, with no bounce. */
export const Lift: React.FC<{
  t: number;
  delay?: number;
  duration?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({t, delay = 0, duration = 34, children, style}) => {
  const p = anim(t, [delay, delay + duration], [0, 1], EASE.SOFT);
  return (
    <div style={{overflow: 'hidden', padding: '0.14em 0 0.18em'}}>
      <div style={{transform: `translateY(${(1 - p) * 104}%)`, ...style}}>{children}</div>
    </div>
  );
};

/** Fade with a small rise, used for body copy. */
export const Fade: React.FC<{
  t: number;
  delay?: number;
  distance?: number;
  duration?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({t, delay = 0, distance = 18, duration = 30, style, children}) => {
  const p = anim(t, [delay, delay + duration], [0, 1], EASE.SOFT);
  return <div style={{opacity: p, transform: `translateY(${(1 - p) * distance}px)`, ...style}}>{children}</div>;
};

/** The mark, small and unadorned. */
export const Mark: React.FC<{size?: number; style?: React.CSSProperties}> = ({size = 120, style}) => (
  <Img
    src={staticFile('img/roma-mark.png')}
    style={{width: size, height: size, objectFit: 'contain', ...style}}
  />
);

/** Print-style corner crops, screen fixed, very faint. */
export const CropMarks: React.FC = () => {
  const base: React.CSSProperties = {
    position: 'absolute',
    width: 26,
    height: 26,
    borderColor: 'rgba(20,39,31,0.22)',
    borderStyle: 'solid',
    borderWidth: 0,
    zIndex: 40,
  };
  return (
    <>
      <div style={{...base, top: 34, left: 34, borderTopWidth: 1.5, borderLeftWidth: 1.5}} />
      <div style={{...base, top: 34, right: 34, borderTopWidth: 1.5, borderRightWidth: 1.5}} />
      <div style={{...base, bottom: 34, left: 34, borderBottomWidth: 1.5, borderLeftWidth: 1.5}} />
      <div style={{...base, bottom: 34, right: 34, borderBottomWidth: 1.5, borderRightWidth: 1.5}} />
    </>
  );
};
