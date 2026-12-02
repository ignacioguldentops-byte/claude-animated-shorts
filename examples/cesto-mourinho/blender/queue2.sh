#!/bin/bash
# finishes a render that was interrupted: render.py skips the frames that already exist
cd /home/user/cesto
for s in pas dentro; do
  /home/user/bvenv/bin/python render.py $s /home/user/cesto/out/full 0-1542 100 6 >> out/full_$s.log 2>&1
  echo "SET_DONE $s" >> out/full.log
done
echo QUEUE_DONE >> out/full.log
