#!/bin/bash
# lookdev stills of sets/bahia.blend (50 %, 6 spp) + contact sheet:  ./bahia_looks.sh [out_dir] [pct]
set -e
cd /home/user/regata
O=${1:-/home/user/regata/out/look_bahia}; P=${2:-50}; mkdir -p "$O"
L() { /home/user/bvenv/bin/python bahia_look.py "$O/$1.png" "$2" "$3" "$4" "$P" 6 2>&1 | grep "^OK"; }
# 1 close chase: 5 m off the yellow boat's starboard quarter, 1.6 m up; port tack, heel 15, boom + sails to starboard
BOATY="-10,-30,-40,15,14,9,S,1.0" BOATB="25,-10,-40,14,14,9,S,1.0" RIB="-30,-55,-30,0,0.8" \
  L 1_chase      -14.8,-32.5,1.6      -8.6,-28.0,3.4     70
# 2 crossing 10 m apart, seen from 25 m, low
BOATY="-5,0,-45,15,14,9,S,1.0" BOATB="5,4,45,-15,-14,-9,P,1.0" RIB="-10,-25,-20,0,0.6" \
  L 2_crossing   21,-14,1.8           0,3,3.2            48
# 3 drone 45 m up over the start line
BOATY="-8,-12,-40,14,14,9,S,1.0" BOATB="6,-16,40,-14,-14,-9,P,1.0" RIB="0,-30,0,0,0.6" ROLL=90 \
  L 3_drone      0,-44,45             0,-4,0             78
# 4 looking north to the town over the boats
BOATY="-6,-30,-35,14,14,9,S,1.0" BOATB="9,-22,30,-12,-14,-9,P,1.0" RIB="-20,-60,-10,0,0.5" \
  L 4_north      -2,-52,3.2           40,400,35          44
# 5 looking south to open sea, the RIB close
BOATY="-10,10,-40,15,14,9,S,1.0" BOATB="10,20,40,-15,-14,-9,P,1.0" RIB="-1,-46,165,0,1.0" \
  L 5_south      4.6,-38.2,2.6        -1.6,-49.5,0.6     56
# 6 cockpit close-up, 3 m away, 2 m up
BOATY="-10,-30,0,0,10,6,S,0.3" BOATB="10,-30,0,0,10,6,S,0.3" \
  L 6_cockpit    -11.5,-34.6,2.0      -10,-32.1,0.5      58
/home/user/bvenv/bin/python sheet.py "$O/sheet.jpg" "$O"/[1-6]_*.png
