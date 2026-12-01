#!/bin/bash
# after the arena queue: redo the frames that were lost when the disk filled up
cd /home/user/ufc
until grep -q QUEUE_DONE out/render4.log; do sleep 30; done
/home/user/bvenv/bin/python render.py arena /home/user/ufc/out/a2 1268-1567 100 6 > out/render5.log 2>&1
echo A2FIX_DONE >> out/render5.log
