#!/bin/bash
# type-check, bundle and re-export the staging (frames/*.json + new cards)
set -e
cd /home/user/maradona/src && ../node_modules/.bin/tsc --ignoreConfig --noEmit --strict --target es2020 --module esnext --moduleResolution bundler --skipLibCheck --lib es2020,dom b/export.ts
../node_modules/.bin/esbuild b/export.ts --bundle --format=iife --outfile=/home/user/cabra/export.js --log-level=error
cd /home/user/cabra && NODE_PATH=/opt/node22/lib/node_modules node export.cjs
