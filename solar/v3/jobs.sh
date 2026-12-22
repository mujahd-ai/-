# resumable: two independent lanes, 2 threads each. Slow camera shots at half rate, in-between frames interpolated afterwards.
P=/tmp/claude-0/s/100537059748/scratchpad/bl/bin/python; cd /home/user/-/solar/v3; export TH=2
A(){ s=$1;f=$2;t=$3;k=${4:-1}; $P -W ignore shots.py $s --range $f $t --step $k --w 720 --spp 6 --out frames 2>&1 | grep -E "Error|^$s"; }
if [ $1 = a ]; then A dusk 0 44 2; A dusk 44 66; A dusk 66 93 2; A slips 93 162; A sunrise 162 230; A coins 791 827 2; A coins 827 885; A coins 885 900 2; A finale 1425 1627 2; fi
if [ $1 = b ]; then A install 306 461; A macro 461 676 2; A room 676 791 2; A iraq 1113 1183; A iraq 1183 1206 2; A branches 900 1113 2; fi
echo lane $1 finished
