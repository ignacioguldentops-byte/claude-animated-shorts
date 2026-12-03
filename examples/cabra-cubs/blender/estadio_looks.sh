#!/bin/bash
# the look tests of the estadio set: ./estadio_looks.sh [suffix] [which: A B C a b c ...]
S=${1:-}; W=${2:-A B C}
P=/home/user/bvenv/bin/python; O=/home/user/cabra/out/estadio_test
cd /home/user/cabra; mkdir -p $O
for k in $W; do
  case $k in
    A) $P estadio_look.py $O/A$S.png 0.3,-3.85,1.45 0,0.45,1.25 54 50 6 ;;
    B) $P estadio_look.py $O/B$S.png 0.3,56.6,1.3 0,61,1.0 50 50 6 ;;
    C) $P estadio_look.py $O/C$S.png 0.3,-65,1.5 0,-58,1.3 50 50 6 ;;
    a) $P estadio_look.py $O/a$S.png 0.4,-1.2,1.35 -0.1,3.2,1.15 44 50 6 ;;
    b) $P estadio_look.py $O/b$S.png 0.2,58.9,1.15 0,61,0.95 42 50 6 ;;
    c) $P estadio_look.py $O/c$S.png 0.2,-63.2,1.4 0,-58,1.6 36 50 6 ;;
    a2) $P estadio_look.py $O/a2$S.png -0.6,-4.6,1.5 -2.4,2.6,1.5 50 50 6 ;;
    a3) $P estadio_look.py $O/a3$S.png 1.0,-4.6,1.5 2.7,2.4,1.4 50 50 6 ;;
    a4) $P estadio_look.py $O/a4$S.png 0,-4.8,1.4 0,3,4.2 60 50 6 ;;
    b2) $P estadio_look.py $O/b2$S.png 0.3,56.6,1.3 0,61,1.0 50 50 6 0 1 ;;
    Aw) $P estadio_look.py $O/Aw$S.png 0.3,-4.9,1.6 0,3,2.6 95 50 6 ;;
    Bw) $P estadio_look.py $O/Bw$S.png 2,50,2.2 1,61,2.2 90 50 6 ;;
    Cw) $P estadio_look.py $O/Cw$S.png 0.3,-66,2.0 0,-58,3.0 95 50 6 ;;
    Af) $P estadio_look.py $O/Af$S.png 0.3,-3.85,1.45 0,0.45,1.25 54 50 6 0 0 "-0.7,1.0,0;0.75,1.3,0" 0.6 0.6 ;;
    Bf) $P estadio_look.py $O/Bf$S.png 0.3,56.6,1.3 0,61,1.0 50 50 6 0 0 "-0.55,60.92,0.45;0.55,60.92,0.45" 0.6 0.6 ;;
    Cf) $P estadio_look.py $O/Cf$S.png 0.3,-65,1.5 0,-58,1.3 50 50 6 0 0 "-0.8,-58.6,0;0.8,-58,0" 0.6 0.6 ;;
    c2) $P estadio_look.py $O/c2$S.png 0,-64,1.5 0,-14,6 22 50 6 ;;
  esac 2>&1 | grep -E "OK|Error|Traceback"
done
