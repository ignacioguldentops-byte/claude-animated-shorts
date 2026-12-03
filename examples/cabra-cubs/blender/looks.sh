#!/bin/bash
# render the four look tests: ./looks.sh [suffix]
S=${1:-}
P=/home/user/bvenv/bin/python
cd /home/user/cabra
$P look.py bar out/bar_A$S.png 0,-3.6,1.55 0,1.2,1.35 56 50 6 2>&1 | grep -E "OK|Error|Traceback" 
$P look.py bar out/bar_B$S.png -0.3,-1.6,1.5 0.9,2.9,2.15 45 50 6 2>&1 | grep -E "OK|Error|Traceback"
$P look.py bar out/bar_C$S.png 0.4,-1.9,1.45 -0.9,1.2,1.3 42 50 6 2>&1 | grep -E "OK|Error|Traceback"
$P look.py bar out/bar_D$S.png -2.6,-2.8,1.6 1.0,1.0,1.3 55 50 6 2>&1 | grep -E "OK|Error|Traceback"
