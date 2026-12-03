#!/bin/bash
# stills.sh <out_dir> <pct> <frames comma list>: render the listed frames in whichever set they belong to
cd /home/user/empa
for s in campo bar despacho; do /home/user/bvenv/bin/python render.py $s /home/user/empa/out/$1 $3 $2 6 2>&1 | grep -E "Traceback|Error|FRAME" | grep -v FRAME; done
echo STILLS_DONE
