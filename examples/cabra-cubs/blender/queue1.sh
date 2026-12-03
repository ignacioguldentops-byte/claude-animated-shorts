#!/bin/bash
cd /home/user/cabra
for s in estadio taberna; do
  /home/user/bvenv/bin/python render.py $s /home/user/cabra/out/full 0-1458 100 6 >> out/full_$s.log 2>&1
  echo "SET_DONE $s" >> out/full.log
done
echo QUEUE_DONE >> out/full.log
