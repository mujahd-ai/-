# stills.sh out.png cols t1,t2,... — four browsers in parallel
IFS=, read -ra A <<< "$3"; for p in 0 1 2 3; do L=(); for ((i=p;i<${#A[@]};i+=4)); do L+=(${A[i]}); done; [ ${#L[@]} -gt 0 ] && T=$(IFS=,; echo "${L[*]}") node render.js 30 --stills 2>&1 | grep -iE "error|at " | head -4 & done; wait
python3 /tmp/claude-0/s/968602898444/scratchpad/sheet.py $1 $3 $2
