import React from 'react';

/**
 * The chevron lattice from the ROMA brand deck ("use geometric patterns
 * selectively"). Two mirrored bands of nested chevrons, drawn as SVG so the
 * pattern stays crisp at any scale and needs no raster asset.
 */
export const ChevronPattern: React.FC<{
  color?: string;
  opacity?: number;
  size?: number;
  id?: string;
  /** Fade the lattice toward the frame edges so it never reads as wallpaper. */
  fade?: 'none' | 'center' | 'bottom' | 'top';
}> = ({color = '#A4B494', opacity = 0.07, size = 168, id = 'chev', fade = 'center'}) => {
  const h = size * 0.72;
  const path = `M0 ${h * 0.18} L${size / 2} ${h * 0.82} L${size} ${h * 0.18}`;
  return (
    <svg
      width="100%"
      height="100%"
      viewBox="0 0 1080 1920"
      preserveAspectRatio="xMidYMid slice"
      style={{position: 'absolute', inset: 0, opacity}}
    >
      <defs>
        <pattern id={id} width={size} height={h} patternUnits="userSpaceOnUse">
          <path d={path} fill="none" stroke={color} strokeWidth={4} strokeLinecap="square" />
        </pattern>
        <pattern id={`${id}-r`} width={size} height={h} patternUnits="userSpaceOnUse">
          <path
            d={`M0 ${h * 0.82} L${size / 2} ${h * 0.18} L${size} ${h * 0.82}`}
            fill="none"
            stroke={color}
            strokeWidth={4}
            strokeLinecap="square"
          />
        </pattern>
      </defs>
      <g transform={`translate(-${size / 2} 0)`}>
        <rect width={1200} height={2400} fill={`url(#${id})`} />
      </g>
      <g transform={`translate(-${size / 2} ${h / 2})`} opacity={0.5}>
        <rect width={1200} height={2400} fill={`url(#${id}-r)`} />
      </g>
      {fade === 'none' ? null : (
        <rect
          width={1080}
          height={1920}
          fill={`url(#${id}-fade)`}
        />
      )}
      <defs>
        <radialGradient
          id={`${id}-fade`}
          cx={fade === 'top' ? '50%' : fade === 'bottom' ? '50%' : '50%'}
          cy={fade === 'top' ? '10%' : fade === 'bottom' ? '90%' : '48%'}
          r="78%"
        >
          <stop offset="0%" stopColor="#000" stopOpacity="0" />
          <stop offset="60%" stopColor="#000" stopOpacity="0.45" />
          <stop offset="100%" stopColor="#000" stopOpacity="1" />
        </radialGradient>
      </defs>
    </svg>
  );
};

/** The zig-zag band printed on ROMA packaging. A thin, tactile accent strip. */
export const ZigZagStrip: React.FC<{
  color?: string;
  background?: string;
  height?: number;
  width?: number;
  teeth?: number;
}> = ({color = '#A4B494', background = 'transparent', height = 26, width = 1080, teeth = 22}) => {
  const step = width / teeth;
  const pts = Array.from({length: teeth + 1})
    .map((_, i) => `${(i * step).toFixed(1)},${i % 2 === 0 ? 4 : height - 4}`)
    .join(' ');
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} style={{display: 'block'}}>
      <rect width={width} height={height} fill={background} />
      <polyline points={pts} fill="none" stroke={color} strokeWidth={5} strokeLinejoin="miter" />
    </svg>
  );
};

/** Soft radial glow used behind the mark. */
export const Glow: React.FC<{color?: string; size?: number; opacity?: number; top?: number; left?: number}> = ({
  color = '#A4B494',
  size = 900,
  opacity = 0.3,
  top = 300,
  left = -100,
}) => (
  <div
    style={{
      position: 'absolute',
      top,
      left,
      width: size,
      height: size,
      borderRadius: '50%',
      background: `radial-gradient(circle, ${color} 0%, rgba(0,0,0,0) 68%)`,
      opacity,
      pointerEvents: 'none',
    }}
  />
);

/** Soft top-light cone — gives flat green fields depth without adding colour. */
export const Spotlight: React.FC<{opacity?: number; color?: string}> = ({
  opacity = 0.16,
  color = '#FFFFFF',
}) => (
  <div
    style={{
      position: 'absolute',
      top: -520,
      left: '50%',
      marginLeft: -700,
      width: 1400,
      height: 1400,
      borderRadius: '50%',
      background: `radial-gradient(circle, ${color} 0%, rgba(255,255,255,0) 62%)`,
      opacity,
      pointerEvents: 'none',
    }}
  />
);
