cd /home/user/ufc
B=/home/user/bvenv/bin/python
O=/home/user/ufc/out/full2
$B render.py arena $O 0-1567 100 6 2>&1 | grep -E "FRAME|DONE|Error|Traceback" >> out/render2.log
echo ARENA_DONE >> out/render2.log
$B render.py office $O 0-1567 100 6 2>&1 | grep -E "FRAME|DONE|Error|Traceback" >> out/render2.log
echo OFFICE_DONE >> out/render2.log
$B render.py warehouse $O 0-1567 100 6 2>&1 | grep -E "FRAME|DONE|Error|Traceback" >> out/render2.log
echo QUEUE_DONE >> out/render2.log
