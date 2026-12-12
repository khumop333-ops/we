import {staticFile, delayRender, continueRender} from 'remotion';

type Face = {family: string; weight: string; style: 'normal' | 'italic'; file: string};

/** Montserrat (primary) + Playfair Display (accent) — brand deck p.05. */
const FACES: Face[] = [
  {family: 'Montserrat', weight: '400', style: 'normal', file: 'fonts/montserrat-latin-400-normal.woff2'},
  {family: 'Montserrat', weight: '500', style: 'normal', file: 'fonts/montserrat-latin-500-normal.woff2'},
  {family: 'Montserrat', weight: '600', style: 'normal', file: 'fonts/montserrat-latin-600-normal.woff2'},
  {family: 'Montserrat', weight: '700', style: 'normal', file: 'fonts/montserrat-latin-700-normal.woff2'},
  {family: 'Montserrat', weight: '800', style: 'normal', file: 'fonts/montserrat-latin-800-normal.woff2'},
  {family: 'Montserrat', weight: '900', style: 'normal', file: 'fonts/montserrat-latin-900-normal.woff2'},
  {family: 'Playfair Display', weight: '400', style: 'italic', file: 'fonts/playfair-display-latin-400-italic.woff2'},
  {family: 'Playfair Display', weight: '600', style: 'normal', file: 'fonts/playfair-display-latin-600-normal.woff2'},
  {family: 'Playfair Display', weight: '700', style: 'normal', file: 'fonts/playfair-display-latin-700-normal.woff2'},
];

let started = false;

export const ensureFonts = (): void => {
  if (started || typeof document === 'undefined') {
    return;
  }
  started = true;
  const handle = delayRender('Loading ROMA ad fonts');

  const style = document.createElement('style');
  style.textContent = FACES.map(
    (f) =>
      `@font-face{font-family:'${f.family}';font-style:${f.style};font-weight:${f.weight};font-display:block;src:url('${staticFile(
        f.file
      )}') format('woff2');}`
  ).join('\n');
  document.head.appendChild(style);

  Promise.all(FACES.map((f) => document.fonts.load(`${f.style} ${f.weight} 48px '${f.family}'`)))
    .then(() => document.fonts.ready)
    .then(() => continueRender(handle))
    .catch(() => continueRender(handle));
};
