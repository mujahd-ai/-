# bash mix.sh, then: bash render.sh   (about five minutes on 4 cores)
export NODE_PATH=$(npm root -g)
for i in 0 1 2 3; do CRF=9 node shoot.js seg$i.mp4 $((i*182)) $(( (i+1)*182<726 ? (i+1)*182 : 726 )) & done; wait
printf "file seg%d.mp4\n" 0 1 2 3 > segs.txt
ffmpeg -loglevel error -y -f concat -i segs.txt -i final_audio.m4a -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 18M -bufsize 36M -aq-mode 3 -profile:v high -level 4.2 -pix_fmt yuv420p -r 30 -c:a copy -movflags +faststart ramadan.mp4
