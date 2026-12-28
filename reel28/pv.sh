# pv.sh <new dir name> <source times...> : stills at film times made from source seconds
export MB=2;V=/tmp/claude-0/s/968602898444/scratchpad/v28; N=$1; shift; export MC=/tmp/claude-0/s/968602898444/scratchpad/v25/men.pkl
T=$(python3 -c "
import sys
from timing import T
print(','.join(str(round(T(float(x)),3)) for x in sys.argv[1:]))" "$@")
i=0; for g in $(echo $T | tr , '\n' | awk '{a[NR%2]=a[NR%2]","$1}END{for(k in a)print substr(a[k],2)}'); do (TH=2 python3 film.py $V/$N t=$g ${SC:-45} ${SP:-8} 2>&1 | grep -E "^F |Error|error|line" ) & done; wait
python3 post.py $V/$N $V/${N}j; ffmpeg -v error -y -pattern_type glob -i "$V/${N}j/*.jpg" -vf "scale=${WD:-480}:-1,tile=${TL:-4x1}" -frames:v 1 $V/$N.png
