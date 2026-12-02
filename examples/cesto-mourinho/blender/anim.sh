#!/bin/bash
# quick animatic: every 8th frame at 25 % into out/an
cd /home/user/cesto
L=$(python3 -c "print(','.join(str(f) for f in range(0,1543,8)))")
for s in lav vest pas dentro; do /home/user/bvenv/bin/python render.py $s /home/user/cesto/out/an $L 25 4 > out/an_$s.log 2>&1; done
echo ANIM_DONE > out/an_done
