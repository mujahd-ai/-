# pv.sh <name> <source seconds...>
V=/tmp/claude-0/s/968602898444/scratchpad/v30;N=$1;shift;T=$(python3 -c "
import sys
from timing import T
print(' '.join(str(round(T(float(x)),3)) for x in sys.argv[1:]))" "$@")
G0=$(echo $T|tr ' ' '\n'|awk 'NR%2'|paste -sd,);G1=$(echo $T|tr ' ' '\n'|awk 'NR%2==0'|paste -sd,)
for g in $G0 $G1;do (TH=2 timeout ${TO:-110} python3 film.py $V/$N t=$g 0 1 ${SC:-40} ${SP:-6} 2>&1|grep -E "^F |Error|error|line"|tail -8)& done;wait
python3 post.py $V/$N $V/${N}j;ffmpeg -v error -y -pattern_type glob -i "$V/${N}j/*.jpg" -vf "scale=${WDT:-400}:-1,tile=${TL:-5x2}" -frames:v 1 $V/$N.png
