export NODE_PATH=$(npm root -g);N=$(python3 -c "from timing import FR;print(FR)");K=$(((N+3)/4))
for i in 0 1 2 3; do CRF=9 node comp.js plates seg$i.mp4 $((i*K)) $(( (i+1)*K<N ? (i+1)*K : N )) & done; wait
printf "file seg%d.mp4\n" 0 1 2 3 > segs.txt
ffmpeg -loglevel error -y -f concat -i segs.txt -i final_audio.m4a -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -maxrate 5600k -bufsize 11M -aq-mode 3 -profile:v high -level 4.2 -pix_fmt yuv420p -r 30 -c:a copy -movflags +faststart salah.mp4;rm -f segs.txt
