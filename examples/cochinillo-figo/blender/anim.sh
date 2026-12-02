#!/bin/bash
# quick animatic: every 10th frame at 25 % into out/an
cd /home/user/coch
L=$(python3 -c "print(','.join(str(f) for f in range(0,1501,10)))")
for s in bar fede stadium; do /home/user/bvenv/bin/python render.py $s /home/user/coch/out/an $L 25 4 > out/an_$s.log 2>&1; done
echo ANIM_DONE > out/an_done
