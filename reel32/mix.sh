# the reel's own voice at one constant gain (pauses tightened by cut.py); nothing added
read D <<<$(python3 -c "from timing import *;print(DUR)")
ffmpeg -loglevel error -y -i cut.wav -af "atrim=0:$D,aformat=channel_layouts=stereo,volume=${1:-0}dB,alimiter=limit=0.86:level=false,afade=t=out:st=$(python3 -c "print($D-.15)"):d=0.15" -ar 48000 -c:a aac -b:a 256k final_audio.m4a && ffmpeg -hide_banner -nostats -i final_audio.m4a -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
