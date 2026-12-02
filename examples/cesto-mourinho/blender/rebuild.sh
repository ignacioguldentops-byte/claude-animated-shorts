#!/bin/bash
# type-check, bundle and re-export the staging (frames/*.json + new cards)
set -e
cd /home/user/maradona/src && ../node_modules/.bin/tsc --ignoreConfig --noEmit --strict --target es2020 --module esnext --moduleResolution bundler --skipLibCheck --lib es2020,dom z/export.ts
../node_modules/.bin/esbuild z/export.ts --bundle --format=iife --outfile=/home/user/cesto/export.js --log-level=error
cd /home/user/cesto && NODE_PATH=/opt/node22/lib/node_modules node export.cjs
