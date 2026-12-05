#!/bin/bash
# lookdev stills of sets/pueblo.blend (50 %, 6 spp) + contact sheet:  ./pueblo_looks.sh [out_dir] [pct]
set -e
cd /home/user/escoba
O=${1:-/home/user/escoba/out/look_pueblo}; P=${2:-50}; mkdir -p "$O"
L() { /home/user/bvenv/bin/python pueblo_look.py "$O/$1.png" "$2" "$3" "$4" "$P" 6 2>&1 | grep "^OK"; }
L a_street_eye   0,-5.5,1.6      0,12,2.4        50
L a_street_high  0,-14,11        0,14,0          55
L b_wall_side    -4.2,97.0,1.3   0,100,0.9       50
L b_wall_front   0,95.0,1.25     0,104,1.5       50
L c_patio_wide   0.3,194.6,1.55  0.3,203,1.55    50
L c_hook_close   -0.8,201.45,1.0 -0.8,203,0.88   60
/home/user/bvenv/bin/python sheet.py "$O/sheet.jpg" "$O"/a_*.png "$O"/b_*.png "$O"/c_*.png
