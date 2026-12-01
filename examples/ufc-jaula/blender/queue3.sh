cd /home/user/ufc
B=/home/user/bvenv/bin/python
O=/home/user/ufc/out/a2
until grep -q WAREHOUSE_DONE out/render3.log 2>/dev/null; do sleep 30; done
for R in 1268-1567 56-99 414-599 774-940; do
  $B render.py arena $O $R 100 6 2>&1 | grep --line-buffered -E "FRAME|DONE|Error|Traceback" >> out/render4.log
  echo "RANGE_DONE $R" >> out/render4.log
done
echo QUEUE_DONE >> out/render4.log
