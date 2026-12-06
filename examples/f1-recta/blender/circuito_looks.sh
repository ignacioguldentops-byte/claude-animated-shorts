#!/bin/bash
# lookdev stills of sets/circuito.blend (default 50 %, 6 spp) + contact sheet:  ./circuito_looks.sh [out_dir] [pct] [shots...]
set -e
cd /home/user/f1
O=${1:-/home/user/f1/out/look_circuito}; P=${2:-50}; shift 2 || true; ONLY="$*"; mkdir -p "$O"
L() { if [ -z "$ONLY" ] || [[ " $ONLY " == *" $1 "* ]]; then /home/user/bvenv/bin/python circuito_look.py "$O/$1.png" "$2" "$3" "$4" "$P" 6 2>&1 | grep "^OK"; fi; }
# 1 low chase behind both cars on straight B, grandstand on the left, DRS line + gantry ahead
CARL="30.6,-232,180,0,0" CARD="27.6,-223,180,0,0"   L 01_chase     31.0,-210,1.5      29.5,-245,0.9     50
# 2 side-on tracking shot from the pit wall side, grandstand behind
CARL="31.5,-302,180,0,0" CARD="28.5,-309,180,0,0"   L 02_side      21.0,-301,1.25     40,-306,2.2       42
# 3 the DRS detection line close, both cars just before it, board on the left
CARL="30.8,-246.5,180,0,0" CARD="28.2,-242,180,0,0" L 03_drs       27.5,-234,2.4      32,-253,0.2       52
# 4 the finish gantry, cars approaching, timing tower
CARL="30.5,-318,180,1,0" CARD="28.5,-310,180,0,0"   L 04_finish    33.8,-296,2.2      30,-335,5.0       62
# 5 the U-turn from above (30 m)
CARL="21.2,21.2,-135,0,-8" CARD="11.5,27.7,-112,0,-8" L 05_uturn   0,-38,30           0,14,0            72
# 6 close cockpit 3/4 (the head card goes at carL_head)
CARL="30,-300,180,0,0" CARD="28,-286,180,0,0"       L 06_cockpit   32.2,-302.6,1.75   30,-300.1,0.7     46
# 7 the paddock: pit lane, garages, pit wall stands, pylon
CARL="15.5,-286,180,0,0" CARD="15.5,-350,180,0,0"   L 07_paddock   17.5,-232,4.5      4,-300,2.0        60
# 8 towards the town (east) over the grandstand
CARL="30.5,-150,180,0,0" CARD="28.5,-140,180,0,0"   L 08_town      33,-128,3.2        330,-180,40       50
# 9 straight A at the race start looking south (track continues past -560)
CARL="-30,-500,0,0,0" CARD="-30,-480,0,0,0"         L 09_startA    -27,-548,2.0       -30,-700,0        52
# 10 the rear wing: DRS open (carL) vs closed (carD), from behind and above
CARL="31.2,-320,180,1,0" CARD="28.8,-320,180,0,0"   L 10_wings    30,-310.0,1.35     30,-320,0.75      46
/home/user/bvenv/bin/python sheet.py "$O/sheet.jpg" "$O"/[0-9]*_*.png
