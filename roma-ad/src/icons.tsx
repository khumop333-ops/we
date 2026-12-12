import React from 'react';

type IconProps = {size?: number; color?: string; strokeWidth?: number};

const base = (size: number) => ({
  width: size,
  height: size,
  viewBox: '0 0 24 24',
  fill: 'none',
  xmlns: 'http://www.w3.org/2000/svg',
});

/** Fork + knife — ROMA Food (as in the brand deck's service icons). */
export const ForkKnife: React.FC<IconProps> = ({size = 56, color = '#1B4D3E', strokeWidth = 1.6}) => (
  <svg {...base(size)}>
    <path d="M8 3v7a2.4 2.4 0 0 0 2.4 2.4h.2A2.4 2.4 0 0 0 13 10V3" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
    <path d="M10.6 12.4V21" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
    <path d="M8 3v4.6M13 3v4.6" stroke={color} strokeWidth={strokeWidth * 0.85} strokeLinecap="round" />    <path d="M17.6 3c1.6 0 2.4 1.5 2.4 3.4 0 1.8-.9 3.2-2.4 3.4V21" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" />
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

export const Search: React.FC<IconProps> = ({size = 40, color = '#1B4D3E', strokeWidth = 1.8}) => (
  <svg {...base(size)}>
    <circle cx="10.8" cy="10.8" r="6.6" stroke={color} strokeWidth={strokeWidth} />
    <path d="M15.7 15.7 21 21" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
  </svg>
);

export const Clock: React.FC<IconProps> = ({size = 40, color = '#1B4D3E', strokeWidth = 1.7}) => (
  <svg {...base(size)}>
    <circle cx="12" cy="12" r="8.6" stroke={color} strokeWidth={strokeWidth} />
    <path d="M12 7.4V12l3.2 2" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const Pin: React.FC<IconProps> = ({size = 40, color = '#1B4D3E', strokeWidth = 1.7}) => (
  <svg {...base(size)}>
    <path d="M12 21s6.4-6.1 6.4-11A6.4 6.4 0 0 0 5.6 10c0 4.9 6.4 11 6.4 11Z" stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
    <circle cx="12" cy="10.1" r="2.4" stroke={color} strokeWidth={strokeWidth} />
  </svg>
);

/** Chat bubble — used for WhatsApp ordering (generic glyph, not the brand logo). */
export const ChatBubble: React.FC<IconProps> = ({size = 40, color = '#1B4D3E', strokeWidth = 1.7}) => (
  <svg {...base(size)}>
    <path d="M20.4 11.4c0 4.3-3.8 7.8-8.4 7.8-1 0-2-.2-2.9-.5L4 20.4l1.5-4A7.4 7.4 0 0 1 3.6 11.4C3.6 7.1 7.4 3.6 12 3.6s8.4 3.5 8.4 7.8Z" stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
    <path d="M8.4 11.6h.02M12 11.6h.02M15.6 11.6h.02" stroke={color} strokeWidth={strokeWidth * 1.8} strokeLinecap="round" />
  </svg>
);

export const Check: React.FC<IconProps> = ({size = 40, color = '#1B4D3E', strokeWidth = 2.2}) => (
  <svg {...base(size)}>
    <path d="M4.6 12.6 9.4 17.4 19.4 6.8" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const Arrow: React.FC<IconProps> = ({size = 32, color = '#1B4D3E', strokeWidth = 2}) => (
  <svg {...base(size)}>
    <path d="M4 12h15M13.4 6.2 19.6 12l-6.2 5.8" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);
