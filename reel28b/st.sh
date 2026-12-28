# st.sh <name> <tiles> <frames,...> : review stills
V=/tmp/claude-0/s/968602898444/scratchpad/v28/$1; mkdir -p $V; export NODE_PATH=$(npm root -g)
i=0; for g in $(echo $3 | tr , '\n' | awk '{a[NR%3]=a[NR%3]","$1}END{for(k in a)print substr(a[k],2)}'); do STILLS=$g node shoot.js $V & done; wait
ffmpeg -v error -y -pattern_type glob -i "$V/s*.jpg" -vf "scale=${WD:-480}:-1,tile=$2" -frames:v 1 $V.png
