# bash stills.sh out.png cols t1,t2,...
D=$(mktemp -d); IFS=, read -ra A <<< "$3"; for p in 0 1 2; do L=(); for ((i=p;i<${#A[@]};i+=3)); do L+=(${A[i]}); done; [ ${#L[@]} -gt 0 ] && T=$(IFS=,; echo "${L[*]}") DIR=$D node render.js 2>&1 | grep -v Driver | head -6 & done; wait
python3 - "$1" "$2" "$3" "$D" ${4:-440} <<'P'
import sys,os
from PIL import Image
o,c,ts,D,w=sys.argv[1:]; c=int(c);w=int(w);ts=ts.split(',');h=w*16//9;r=-(-len(ts)//c);S=Image.new('RGB',(w*c,h*r))
for i,t in enumerate(ts):
    f=f'{D}/{t}.jpg'
    if os.path.exists(f): S.paste(Image.open(f).resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(o)
P
