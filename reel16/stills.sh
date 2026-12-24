# stills.sh out.jpg cols t1,t2,... — four browsers in parallel
IFS=, read -ra A <<< "$3"; for p in 0 1 2 3; do L=(); for ((i=p;i<${#A[@]};i+=4)); do L+=(${A[i]}); done; [ ${#L[@]} -gt 0 ] && T=$(IFS=,; echo "${L[*]}") node render.js --stills & done; wait
python3 - "$@" <<'P'
import sys
from PIL import Image
ts=sys.argv[3].split(',');c=int(sys.argv[2]);w=1920//c;h=w*16//9
S=Image.new('RGB',(w*c,h*((len(ts)+c-1)//c)))
for i,t in enumerate(ts): S.paste(Image.open(f'preview_{t}s.jpg').resize((w,h)),(i%c*w,i//c*h))
S.save(sys.argv[1])
P
