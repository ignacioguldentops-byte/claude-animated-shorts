#!/bin/bash
# type-check, bundle and re-export the staging (frames/*.json + new cards)
set -e
cd /home/user/spag/src && ../node_modules/.bin/tsc --noEmit --strict --target es2020 --lib es2020,dom s/export.ts
../node_modules/.bin/esbuild s/export.ts --bundle --format=iife --outfile=/home/user/spag/export.js --log-level=error
cd /home/user/spag && NODE_PATH=/opt/node22/lib/node_modules node export.cjs
