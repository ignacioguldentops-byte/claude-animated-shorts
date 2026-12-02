#!/bin/bash
# stills.sh <out_dir> <pct> <frames comma list>: render the listed frames in whichever set they belong to
cd /home/user/cesto
for s in lav vest pas dentro; do /home/user/bvenv/bin/python render.py $s /home/user/cesto/out/$1 $3 $2 6 2>&1 | grep -E "Traceback|Error|FRAME" | grep -v FRAME; done
echo STILLS_DONE
