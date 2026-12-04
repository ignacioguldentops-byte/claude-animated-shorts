#!/bin/bash
# look tests of the pista set: ./pista_looks.sh [suffix] [which]
S=${1:-}; W=${2:-A B C}
P=/home/user/bvenv/bin/python; O=/home/user/oro/out/pista_test
cd /home/user/oro; mkdir -p $O
for k in $W; do
  case $k in
    A) $P pista_look.py $O/A$S.png 0.8,-5.2,1.5 0,1.5,1.6 56 50 6 0 0 "-0.8,-1.0,0;0.9,-0.6,0" ;;
    A2) $P pista_look.py $O/A2$S.png 3.6,-4.4,1.3 -0.5,2.5,1.8 54 50 6 ;;
    B) $P pista_look.py $O/B$S.png 2.6,94.4,0.9 0,100.5,2.6 58 50 6 0 0 "0,96.5,0" ;;
    B2) $P pista_look.py $O/B2$S.png 0.4,92.0,1.6 0,101,3.4 60 50 6 ;;
    C) $P pista_look.py $O/C$S.png 0.3,194.5,1.5 0,200.5,1.3 54 50 6 0 1 "-0.6,200.5,0.6;0.6,200.5,0.6" ;;
  esac 2>&1 | grep -E "OK|Error|Traceback"
done
