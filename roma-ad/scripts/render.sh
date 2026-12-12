#!/usr/bin/env bash
# One-shot render: extract the bundled Chromium + NSS libs, then render the ad.
# Sandbox-friendly: no system Chrome, no display server.
set -euo pipefail

cd "$(dirname "$0")/.."

CHROME_DIR=/tmp/chromium-libs
if [ ! -x /tmp/chromium ]; then
  node -e "import('@sparticuz/chromium').then(async c => console.log(await c.default.executablePath()))" > /dev/null
fi

if [ ! -d "$CHROME_DIR/lib" ]; then
  mkdir -p "$CHROME_DIR"
  node -e "
    const zlib = require('zlib'), fs = require('fs');
    const src = 'node_modules/@sparticuz/chromium/bin/al2023.tar.br';
    fs.writeFileSync('/tmp/al2023.tar', zlib.brotliDecompressSync(fs.readFileSync(src)));
  "
  tar -xf /tmp/al2023.tar -C "$CHROME_DIR"
fi

LD_LIBRARY_PATH="$CHROME_DIR/lib" npx remotion render src/index.ts RomaAd out/roma-ad.mp4 \
  --browser-executable=/tmp/chromium --gl=swangle --concurrency="${CONCURRENCY:-2}" --crf=18
