cd /home/user/ufc
B=/home/user/bvenv/bin/python
O=/home/user/ufc/out/full
$B render.py arena $O 0-1525 100 6 2>&1 | grep -E "FRAME|DONE|Error|Traceback" >> out/render.log
echo ARENA_DONE >> out/render.log
$B render.py office $O 0-1525 100 6 2>&1 | grep -E "FRAME|DONE|Error|Traceback" >> out/render.log
echo OFFICE_DONE >> out/render.log
$B render.py warehouse $O 0-1525 100 6 2>&1 | grep -E "FRAME|DONE|Error|Traceback" >> out/render.log
echo QUEUE_DONE >> out/render.log
