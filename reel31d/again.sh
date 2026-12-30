# renders whatever is missing, then only the segments that hold it
export MB=3 DN=FAST
for i in 0 1 2 3; do TH=1 python3 film.py fr list=$i,4 0 1 45 6 >r$i.log 2>&1 & done; wait
L=$(for f in fr/????.exr; do b=$(basename $f .exr); [ -f plates/$b.jpg ] || echo $((10#$b)); done); python3 post.py fr plates $L; python3 tween.py plates; bash final.sh; ls plates | wc -l
