#!/bin/bash
# full render: stadium, then bar, then the federation office -> out/full (existing frames are skipped)
cd /home/user/coch
for s in stadium bar fede; do
  /home/user/bvenv/bin/python render.py $s /home/user/coch/out/full 0-1500 100 6 >> out/full_$s.log 2>&1
  echo "SET_DONE $s" >> out/full.log
done
echo QUEUE_DONE >> out/full.log
