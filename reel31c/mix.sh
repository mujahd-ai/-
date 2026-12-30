# the reel's own sound at one constant gain, cut after the last word; nothing added
read D <<<$(python3 -c "from timing import *;print(DUR)")
ffmpeg -loglevel error -y -i source.m4a -af "atrim=0:$D,aresample=48000,aformat=channel_layouts=stereo,volume=${1:-0}dB,alimiter=limit=0.86:level=false,afade=t=out:st=$(python3 -c "print($D-.3)"):d=0.3" -c:a aac -b:a 256k final_audio.m4a && ffmpeg -hide_banner -nostats -i final_audio.m4a -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
