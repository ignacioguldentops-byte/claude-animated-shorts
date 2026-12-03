#!/bin/bash
# build despacho and render the look tests given as letters (default: A B C D)
cd /home/user/empa
/home/user/bvenv/bin/python despacho.py 2>&1 | grep -E "Traceback|Error|FREE|SAVED" 
for k in ${@:-A B C D}; do
  case $k in
    A) a="0,-3.4,1.55 0,1.4,1.2 56";;
    B) a="0.5,-1.4,1.4 0,1.9,1.25 42";;
    C) a="-2.2,-2.6,1.6 0.6,1.2,1.1 55";;
    D) a="0.3,0.2,1.5 -0.2,-3.5,1.2 55";;
    E) a="2.2,-2.6,1.6 -0.6,1.2,1.1 55";;
    F) a="0,-1.0,1.45 0,1.9,1.2 40";;
    G) a="-1.2,-3.2,1.3 0.3,-0.6,0.9 50";;
    W) a="-0.6,-0.6,2.5 -1.5,2.0,0.9 70";;
    H) a="1.6,-0.6,1.5 -3.0,-2.6,0.9 55";;
    I) a="-1.6,-0.4,1.5 3.0,-1.2,1.1 55";;
  esac
  /home/user/bvenv/bin/python look.py despacho /home/user/empa/out/desp_$k.png $a 50 6 2>&1 | grep -E "Traceback|Error|^OK"
done
