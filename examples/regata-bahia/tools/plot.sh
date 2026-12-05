#!/bin/bash
# bundle the race module, dump tracks, plot them
cd /home/user/regata && node_modules/.bin/esbuild tools/dump.ts --bundle --platform=node --outfile=tools/dump.cjs --log-level=error && node tools/dump.cjs > tools/dump.json && python3 tools/plot.py tools/dump.json ${1:-/tmp/claude-0/-home-user-claude-animated-shorts/a83c384e-b8e1-5414-8473-73c2b623a20a/scratchpad/race.png}
