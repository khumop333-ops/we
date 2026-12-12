import React from 'react';

type IconProps = {size?: number; color?: string; strokeWidth?: number};
const base = (size: number) => ({width: size, height: size, viewBox: '0 0 24 24', fill: 'none'});

/** Fork + knife — ROMA Food (deck service icons). */
export const ForkKnife: React.FC<IconProps> = ({size = 56, color = '#1B4D3E', strokeWidth = 1.6}) => (
  <svg {...base(size)}>
    <path d="M8 3v7a2.4 2.4 0 0 0 2.4 2.4h.2A2.4 2.4 0 0 0 13 10V3" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
    <path d="M10.6 12.4V21" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
    <path d="M8 3v4.6M13 3v4.6" stroke={color} strokeWidth={strokeWidth * 0.85} strokeLinecap="round" />
    <path d="M17.6 3c1.6 0 2.4 1.5 2.4 3.4 0 1.8-.9 3.2-2.4 3.4V21" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

/** Shopping trolley — ROMA Shopping. */
export const Cart: React.FC<IconProps> = ({size = 56, color = '#1B4D3E', strokeWidth = 1.6}) => (
  <svg {...base(size)}>
    <path d="M2.5 4h2.2l2.5 10.2h9.9L20 6.6H6.3" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" />
    <circle cx="9.4" cy="18.6" r="1.8" stroke={color} strokeWidth={strokeWidth} />
    <circle cx="16.6" cy="18.6" r="1.8" stroke={color} strokeWidth={strokeWidth} />
  </svg>
);

/** Shopping bag — ROMA Errands. */
export const Bag: React.FC<IconProps> = ({size = 56, color = '#1B4D3E', strokeWidth = 1.6}) => (
  <svg {...base(size)}>
    <path d="M5 8h14l-1.1 12.2H6.1L5 8Z" stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
    <path d="M8.8 8V6.6a3.2 3.2 0 0 1 6.4 0V8" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
  </svg>
);

export const Arrow: React.FC<IconProps> = ({size = 32, color = '#1B4D3E', strokeWidth = 2}) => (
  <svg {...base(size)}>
    <path d="M4 12h15M13.4 6.2 19.6 12l-6.2 5.8" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);
