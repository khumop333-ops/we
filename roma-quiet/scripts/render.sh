#!/usr/bin/env bash
# One-shot render: extract the bundled Chromium + NSS libs, then render the spot.
set -euo pipefail
cd "$(dirname "$0")/.."

LIBS=/tmp/al2023
if [ ! -x /tmp/chromium ]; then
  node -e "import('@sparticuz/chromium').then(async c => console.log(await c.default.executablePath()))" > /dev/null
fi
if [ ! -d "$LIBS/lib" ]; then
  mkdir -p "$LIBS"
  node -e "
    const zlib = require('zlib'), fs = require('fs');
    const src = 'node_modules/@sparticuz/chromium/bin/al2023.tar.br';
    fs.writeFileSync('/tmp/al2023.tar', zlib.brotliDecompressSync(fs.readFileSync(src)));
  "
  tar -xf /tmp/al2023.tar -C "$LIBS"
fi

LD_LIBRARY_PATH="$LIBS/lib" npx remotion render src/index.ts RomaSquare out/roma-quiet.mp4 \
  --browser-executable=/tmp/chromium --gl=swangle --concurrency="${CONCURRENCY:-2}" --crf=19
