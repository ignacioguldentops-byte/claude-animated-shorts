#!/bin/bash
# finishes a render that was interrupted: render.py skips the frames that already exist
cd /home/user/empa
for s in campo bar despacho; do
  /home/user/bvenv/bin/python render.py $s /home/user/empa/out/full 0-1458 100 6 >> out/full_$s.log 2>&1
  echo "SET_DONE $s" >> out/full.log
done
echo QUEUE_DONE >> out/full.log
