# pv.sh <new name> <seconds...>   quick looks (use a fresh name every time)
V=/tmp/claude-0/s/968602898444/scratchpad/v31;N=$1;shift;mkdir -p $V/$N $V/${N}j
for g in 0 1 2 3;do L=$(echo $@|tr ' ' '\n'|awk "NR%4==$g"|paste -sd,);[ -n "$L" ]&&(TH=1 timeout 170 python3 film.py $V/$N t=$L ${SC:-30} ${SP:-6} 2>&1|grep -E "^F |Error|error|line"|tail -6)& done;wait
python3 post.py $V/$N $V/${N}j;ffmpeg -v error -y -pattern_type glob -i "$V/${N}j/*.jpg" -vf "scale=${WDT:-400}:-1,tile=${TL:-4x2}" -frames:v 1 $V/$N.png
V2=$V/${N}t;mkdir -p $V2;NODE_PATH=$(npm root -g) STILLS=$(ls $V/${N}j|sed 's/.jpg//;s/^0*\(.\)/\1/'|paste -sd,) node comp.js $V/${N}j $V2
ffmpeg -v error -y -pattern_type glob -i "$V2/*.jpg" -vf "scale=${WDT:-400}:-1,tile=${TL:-4x2}" -frames:v 1 $V/$N.png
