#!/bin/bash
# type-check, bundle and re-export the staging (frames/*.json + new cards)
set -e
cd /home/user/f1/src && ../node_modules/.bin/tsc --noEmit --strict --target es2020 --lib es2020,dom r/export.ts
../node_modules/.bin/esbuild r/export.ts --bundle --format=iife --outfile=/home/user/f1/export.js --log-level=error
cd /home/user/f1 && NODE_PATH=/opt/node22/lib/node_modules node export.cjs
