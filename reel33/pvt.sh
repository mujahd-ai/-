# pvt.sh <name>: puts the words on the preview plates of pv.sh
V=/tmp/claude-0/s/968602898444/scratchpad/v33;N=$1;mkdir -p $V/${N}t;export NODE_PATH=$(npm root -g);STILLS=$(ls $V/${N}j|sed 's/.jpg//'|awk '{print $1+0}'|paste -sd,) node comp.js $V/${N}j $V/${N}t;ffmpeg -v error -y -pattern_type glob -i "$V/${N}t/*.jpg" -vf "scale=${WDT:-440}:-1,tile=${TL:-4x2}" -frames:v 1 $V/${N}t.png
