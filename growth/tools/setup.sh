#!/usr/bin/env bash
# Makes sure a fresh session can render posts: Playwright with Chromium, and ffmpeg.
set -e
python3 -c "import playwright" 2>/dev/null || pip install --quiet --break-system-packages playwright
python3 - <<'PY' 2>/dev/null || python3 -m playwright install chromium
from playwright.sync_api import sync_playwright
with sync_playwright() as p: p.chromium.launch().close()
PY
command -v ffmpeg >/dev/null || (apt-get install -y -qq ffmpeg >/dev/null 2>&1 || pip install --quiet --break-system-packages imageio-ffmpeg)
echo "render tools ready"
