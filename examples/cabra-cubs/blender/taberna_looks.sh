#!/bin/bash
# test stills of sets/taberna.blend (50 %, 6 samples): ./taberna_looks.sh [suffix] [views, e.g. "a b c d"]
S=${1:-}
V=${2:-a b c d}
P=/home/user/bvenv/bin/python
O=out/taberna_test
cd /home/user/cabra
for v in $V; do
  case $v in
    a) $P look.py taberna $O/a$S.png 0.3,-3.85,1.45 0,0.45,1.25 54 50 6 ;;      # the main frontal view
    b) $P look.py taberna $O/b$S.png 0.3,-2.6,1.45 0.8,2.9,1.9 54 50 6 ;;       # the radio
    c) $P look.py taberna $O/c$S.png 0.2,-3.0,1.5 -1.6,0.9,2.1 54 50 6 ;;       # the sign board
    d) $P look.py taberna $O/d$S.png 1.0,-3.6,1.3 3.2,-1.2,0.5 54 50 6 ;;       # the goat corner
    e) $P look.py taberna $O/e$S.png 0.3,-3.85,1.45 -1.6,0.9,2.15 54 50 6 ;;    # the sign from the main camera position
    f) $P look.py taberna $O/f$S.png -3.6,-3.4,1.6 2.6,1.4,1.2 60 50 6 ;;       # wide, from the left: window, door, kegs
    g) $P look.py taberna $O/g$S.png 3.6,-3.4,1.6 -2.6,1.4,1.3 60 50 6 ;;       # wide, from the right: left wall
    h) $P look.py taberna $O/h$S.png 0.0,1.95,1.55 0.2,-4,1.2 70 50 6 ;;        # from the bartender strip to the room
    i) $P look.py taberna $O/i$S.png -0.4,-0.6,1.5 -0.7,2.9,1.35 40 50 6 ;;     # close on the back bar and the register
    j) $P look.py taberna $O/j$S.png 2.0,-1.4,1.5 4.5,1.2,1.5 54 50 6 ;;        # the window and the door
    k) $P look.py taberna $O/k$S.png 2.2,0.3,1.5 3.9,2.7,1.0 54 50 6 ;;         # the kegs in the nook
    l) $P look.py taberna $O/l$S.png -2.0,-1.0,1.5 -4.5,1.4,1.7 54 50 6 ;;      # left wall: hat, hooks, arrow
    m) $P look.py taberna $O/m$S.png -2.4,0.2,1.5 -4.0,2.9,1.2 54 50 6 ;;       # crates, clock, goat picture
    n) $P look.py taberna $O/n$S.png 0.65,0.1,1.65 0.65,1.36,1.42 40 50 6 ;;    # the taps, close
  esac 2>&1 | grep -E "OK|Error|Traceback"
done
