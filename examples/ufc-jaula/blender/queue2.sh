cd /home/user/ufc
B=/home/user/bvenv/bin/python
O=/home/user/ufc/out/full2
$B render.py office $O 0-1567 100 6 2>&1 | grep --line-buffered -E "FRAME|DONE|Error|Traceback" >> out/render3.log
echo OFFICE_DONE >> out/render3.log
$B render.py warehouse $O 0-1567 100 6 2>&1 | grep --line-buffered -E "FRAME|DONE|Error|Traceback" >> out/render3.log
echo WAREHOUSE_DONE >> out/render3.log
