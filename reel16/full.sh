# full.sh — 16 parts, four at a time; finished parts are kept
F=1545; seq 0 15 | N=12 xargs -P4 -I{} bash -c 'i={}; a=$((1545*i/16)); b=$((1545*(i+1)/16)); [ -f part$i.mp4 ] || { RANGE=$a,$b OUT=tmp$i.mp4 node render.js > r$i.log 2>&1 && mv tmp$i.mp4 part$i.mp4; }'; ls part*.mp4 | wc -l
