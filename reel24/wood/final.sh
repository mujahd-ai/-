# النصوص فوق اللقطات ثم الترميز مع الصوت
export NODE_PATH=$(npm root -g)
CRF=8 node comp.js frames body.mp4 && ffmpeg -loglevel error -y -i body.mp4 -i final_audio.m4a -map 0:v -map 1:a -c:v libx264 -preset slow -crf 15 -maxrate 14M -bufsize 28M -aq-mode 3 -profile:v high -level 4.2 -pix_fmt yuv420p -r 30 -c:a copy -movflags +faststart rijal.mp4
