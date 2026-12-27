# prev.sh <new name> <times> [scale] [samples] [width]: stills of any moments side by side; every preview goes to its own new folder
S=/tmp/claude-0/s/968602898444/scratchpad/v26; export BC=$S/body.pkl PC=$S/parts3.pkl FSA=$S/as/nlx/nilearn/datasets/data/fsaverage5 MC=/tmp/claude-0/s/968602898444/scratchpad/v25/men.pkl; cd /home/user/-/reel26
[ -e "$S/$1" ] && { echo "name used"; exit 1; }
timeout 170 python3 film.py $S/$1 t=$2 x x ${3:-40} ${4:-8} 2>&1 | grep -E "^F|Error|line " | grep -v CUEW; python3 post.py $S/$1 $S/$1j; n=$(ls $S/$1j | wc -l); ffmpeg -loglevel error -y -pattern_type glob -i "$S/$1j/*.jpg" -vf scale=${5:-360}:-1,tile=${n}x1 -frames:v 1 $S/$1.png
