#!/usr/bin/env node
// Decode the QR out of the *exported video* — not the source SVG.
//
//   node scripts/check-qr.mjs out/roma-ad.mp4 31.5
//
// Extracts the end-card frame with the bundled ffmpeg, crops the QR card, and
// runs a real QR decoder over it at full size and at phone-camera scale.
// Fails if the payload is not https://roma.africa.
import {spawnSync} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import Jimp from 'jimp';
import jsQR from 'jsqr';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const FFMPEG_DIR = path.join(root, 'node_modules/@remotion/compositor-linux-x64-gnu');
const EXPECTED = 'https://roma.africa';

const file = process.argv[2] ?? path.join(root, 'out/roma-ad.mp4');
const at = process.argv[3] ?? '31.5';
const frame = '/tmp/roma-ad-qr-frame.png';

const ff = spawnSync(
  path.join(FFMPEG_DIR, 'ffmpeg'),
  ['-v', 'error', '-y', '-ss', at, '-i', file, '-frames:v', '1', frame],
  {env: {...process.env, LD_LIBRARY_PATH: FFMPEG_DIR}, encoding: 'utf8'}
);
if (ff.status !== 0) {
  console.error(`FAIL  could not extract frame at ${at}s\n${ff.stderr}`);
  process.exit(1);
}

const decode = async (buffer) => {
  const img = await Jimp.read(buffer);
  const {data, width, height} = img.bitmap;
  const rgba = new Uint8ClampedArray(data.buffer ?? data);
  return jsQR(rgba, width, height, {inversionAttempts: 'dontInvert'})?.data ?? null;
};

// QR card sits at 250,745 -> 830,1325 in the 1080x1920 end card.
const full = await Jimp.read(frame);
const crop = full.clone().crop(250, 745, 580, 580);

let failures = 0;
for (const size of [580, 300, 200]) {
  const scaled = crop.clone().resize(size, size, Jimp.RESAMPLE_BICUBIC);
  const payload = await decode(await scaled.getBufferAsync(Jimp.MIME_PNG));
  const ok = payload === EXPECTED;
  console.log(`${ok ? 'PASS' : 'FAIL'}  decodes at ${size}px — ${payload ?? 'no code found'}`);
  if (!ok) failures++;
}

console.log(failures === 0 ? '\nQR CHECK PASSED' : '\nQR CHECK FAILED');
process.exit(failures === 0 ? 0 : 1);
