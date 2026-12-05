#!/bin/bash
# look tests of the night stadium at 50 %: python noche_look.py <out> <pos> <look> <fov> [pct] [spp] [exposure] [cheer] [figs]
cd /home/user/escoba; B=/home/user/bvenv/bin/python; O=out/lk
$B noche_look.py $O/v1.png 0.3,86,1.6 0,100,2.6 55 50 6 -2.5 0 "0,92,0;0.9,93,0" > /dev/null 2>&1
$B noche_look.py $O/v2.png 5.2,95.4,2.0 0.2,99.6,2.4 56 50 6 > /dev/null 2>&1
$B noche_look.py $O/v3.png 2.4,95.4,1.55 4.3,97.4,1.2 46 50 6 -2.5 0 "4.3,96.8,0" > /dev/null 2>&1
$B noche_look.py $O/v4.png 0.5,95.6,1.4 0,101,1.3 50 50 6 -2.5 0 "-0.8,99.4,0.85;0.8,99.4,0.85" > /dev/null 2>&1
$B noche_look.py $O/v5.png 0.2,195,1.7 0,200.5,1.9 52 50 6 -2.5 0 "-0.4,200.4,0.6;0.4,200.4,0.6" > /dev/null 2>&1
$B noche_look.py $O/v6.png -3,84,8 0,100,3 60 50 6 > /dev/null 2>&1
python3 /home/user/escoba/sheet.py $O/sheet.jpg $O/v1.png $O/v2.png $O/v3.png $O/v4.png $O/v5.png $O/v6.png 2>/dev/null || python3 -c "
from PIL import Image
fs=['$O/v%d.png'%i for i in range(1,7)]; W=360;H=640; s=Image.new('RGB',(W*3,H*2))
for i,f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((W,H)),((i%3)*W,(i//3)*H))
s.save('$O/sheet.jpg',quality=88)"
