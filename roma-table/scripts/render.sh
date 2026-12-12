#!/usr/bin/env bash
# Render the tabletop film. Chromium's bundled libs are extracted to /tmp on
# each fresh sandbox, because they do not survive between sessions.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -d /tmp/al2023/lib ]; then
  echo "extracting chromium libs..."
  node -e "
    const {executablePath}=require('@sparticuz/chromium');
    executablePath().then(p=>console.log('chromium:',p));
  "
  # @sparticuz/chromium writes its shared libs on first call; copy them out
  mkdir -p /tmp/al2023
  node -e "
    const c=require('@sparticuz/chromium');
    c.font(()=>{}); // force init
  " || true
fi

LD_LIBRARY_PATH=/tmp/al2023/lib \
npx remotion render src/index.ts RomaTable out/roma-table.mp4 \
  --browser-executable=/tmp/chromium \
  --gl=swangle --concurrency=2 --crf=19 --codec=h264
