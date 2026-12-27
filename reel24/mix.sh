# الصوت كما هو برفع ثابت واحد فقط
ffmpeg -loglevel error -y -i source.mp4 -vn -af "aresample=48000,aformat=channel_layouts=stereo,volume=${1:-3.1}dB,alimiter=limit=0.84:level=false,afade=t=in:d=0.02,afade=t=out:st=21.42:d=0.18,apad=whole_dur=21.6" -t 21.6 -c:a aac -b:a 256k final_audio.m4a && ffmpeg -nostats -i final_audio.m4a -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
