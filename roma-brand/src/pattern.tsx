import React from 'react';

/**
 * Chevron lattice from the ROMA deck — geometric pattern used selectively,
 * always faded toward the edges so it never reads as wallpaper.
 */
export const ChevronPattern: React.FC<{
  color?: string;
  opacity?: number;
  size?: number;
  id?: string;
  fade?: 'none' | 'center' | 'bottom' | 'top';
}> = ({color = '#A4B494', opacity = 0.1, size = 190, id = 'chev', fade = 'center'}) => {
  const h = size * 0.72;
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
          <path
            d={`M0 ${h * 0.18} L${size / 2} ${h * 0.82} L${size} ${h * 0.18}`}
            fill="none"
            stroke={color}
            strokeWidth={4}
          />
        </pattern>
        <pattern id={`${id}-r`} width={size} height={h} patternUnits="userSpaceOnUse">
          <path
            d={`M0 ${h * 0.82} L${size / 2} ${h * 0.18} L${size} ${h * 0.82}`}
            fill="none"
            stroke={color}
            strokeWidth={4}
          />
        </pattern>
        <radialGradient
          id={`${id}-fade`}
          cx="50%"
          cy={fade === 'top' ? '10%' : fade === 'bottom' ? '90%' : '48%'}
          r="78%"
        >
          <stop offset="0%" stopColor="#000" stopOpacity="0" />
          <stop offset="60%" stopColor="#000" stopOpacity="0.45" />
          <stop offset="100%" stopColor="#000" stopOpacity="1" />
        </radialGradient>
      </defs>
      <g transform={`translate(-${size / 2} 0)`}>
        <rect width={1200} height={2400} fill={`url(#${id})`} />
      </g>
      <g transform={`translate(-${size / 2} ${h / 2})`} opacity={0.5}>
        <rect width={1200} height={2400} fill={`url(#${id}-r)`} />
      </g>
      {fade === 'none' ? null : <rect width={1080} height={1920} fill={`url(#${id}-fade)`} />}
    </svg>
  );
};

/** Soft radial glow behind a subject. */
export const Glow: React.FC<{
  color?: string;
  size?: number;
  opacity?: number;
  top?: number;
  left?: number;
}> = ({color = '#A4B494', size = 900, opacity = 0.3, top = 300, left = -100}) => (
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
