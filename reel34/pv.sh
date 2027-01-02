# pv.sh <new name> <seconds...>
V=/tmp/claude-0/s/968602898444/scratchpad/v34;N=$1;shift;mkdir -p $V/$N $V/${N}j
for g in 0 1 2 3;do L=$(echo $@|tr ' ' '\n'|awk "NR%4==$g"|paste -sd,);[ -n "$L" ]&&(TH=1 timeout 170 python3 film.py $V/$N t=$L 0 1 ${SC:-30} ${SP:-10} 2>&1|grep -E "^F |Error|error|line"|tail -6)& done;wait
python3 post.py $V/$N $V/${N}j;ffmpeg -v error -y -pattern_type glob -i "$V/${N}j/*.jpg" -vf "scale=${WDT:-480}:-1,tile=${TL:-3x2}" -frames:v 1 $V/$N.png
