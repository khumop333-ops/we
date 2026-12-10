import {staticFile, delayRender, continueRender} from 'remotion';

type Face = {
  family: string;
  weight: string;
  style: 'normal' | 'italic';
  file: string;
};

const FACES: Face[] = [
  {family: 'Fraunces', weight: '400', style: 'normal', file: 'fonts/fraunces-latin-400-normal.woff2'},
  {family: 'Fraunces', weight: '400', style: 'italic', file: 'fonts/fraunces-latin-400-italic.woff2'},
  {family: 'Fraunces', weight: '600', style: 'normal', file: 'fonts/fraunces-latin-600-normal.woff2'},
  {family: 'Fraunces', weight: '700', style: 'normal', file: 'fonts/fraunces-latin-700-normal.woff2'},
  {family: 'Inter', weight: '400', style: 'normal', file: 'fonts/inter-latin-400-normal.woff2'},
  {family: 'Inter', weight: '500', style: 'normal', file: 'fonts/inter-latin-500-normal.woff2'},
  {family: 'Inter', weight: '600', style: 'normal', file: 'fonts/inter-latin-600-normal.woff2'},
  {family: 'IBM Plex Mono', weight: '400', style: 'normal', file: 'fonts/ibm-plex-mono-latin-400-normal.woff2'},
  {family: 'IBM Plex Mono', weight: '500', style: 'normal', file: 'fonts/ibm-plex-mono-latin-500-normal.woff2'},
];

let started = false;

export const ensureFonts = (): void => {
  if (started || typeof document === 'undefined') {
    return;
  }
  started = true;
  const handle = delayRender('Loading editorial fonts');

  const style = document.createElement('style');
  style.textContent = FACES.map(
    (f) =>
      `@font-face{font-family:'${f.family}';font-style:${f.style};font-weight:${f.weight};font-display:block;src:url('${staticFile(
        f.file
      )}') format('woff2');}`
  ).join('\n');
  document.head.appendChild(style);

  Promise.all(
    FACES.map((f) => document.fonts.load(`${f.style} ${f.weight} 48px '${f.family}'`))
  )
    .then(() => document.fonts.ready)
    .then(() => continueRender(handle))
    .catch(() => continueRender(handle));
};
