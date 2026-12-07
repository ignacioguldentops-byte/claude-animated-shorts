#!/bin/bash
# lookdev stills of sets/salto.blend + contact sheet:  ./looks.sh [out_dir] [pct] [shots...]
set -e
cd /home/user/salto
O=${1:-/home/user/salto/out/look}; P=${2:-30}; shift 2 || true; ONLY="$*"; mkdir -p "$O"
L() { if [ -z "$ONLY" ] || [[ " $ONLY " == *" $1 "* ]]; then /home/user/bvenv/bin/python look.py "$O/$1.png" "$2" "$3" "$4" "$P" 6 2>&1 | grep "^OK\|Error"; fi; }
L 01_top      -9,-9,156.0      0,0,154.6     50      # the top deck: scale, table, bar, in-run going down
L 02_inrun    -6,-14,160       60,0,115      55      # down the in-run from the side, the hill beyond
L 03_side     60,-70,75        150,0,60      50      # side of the landing hill (flight view)
L 04_takeoff  80,-6,104       150,0,70      55      # the take-off from the side, landing hill below
L 05_outrun   300,-30,6        250,10,12     55      # out-run looking back up at the hill
L 06_up       420,0,30         100,0,90      40      # the whole hill from the valley
L 07_judges   140,10,40        160,40,50     50      # judges tower, boards
L 08_village  300,0,12         700,0,20      50      # village
/home/user/bvenv/bin/python sheet.py "$O/sheet.jpg" "$O"/[0-9]*_*.png
