# the reel's own sound at one constant gain; long pauses shortened with 60 ms joins, nothing added
F=$(python3 -c "
from timing import *
X=.06;n=len(KEEP);s=''
for i,(a,b) in enumerate(KEEP): s+=f'[0:a]atrim={a}:{b+(X if i<n-1 else 0)},asetpts=PTS-STARTPTS[a{i}];'
p='a0'
for i in range(1,n): s+=f'[{p}][a{i}]acrossfade=d={X}:c1=qsin:c2=qsin[x{i}];';p=f'x{i}'
print(s+f'[{p}]aresample=48000,aformat=channel_layouts=stereo,volume=${1:-0}dB,alimiter=limit=0.86:level=false,afade=t=out:st={FR/30-.25}:d=0.25,apad=whole_dur={FR/30},atrim=0:{FR/30}[o]')")
ffmpeg -loglevel error -y -i source.mp4 -filter_complex "$F" -map "[o]" -c:a aac -b:a 256k final_audio.m4a && ffmpeg -hide_banner -nostats -i final_audio.m4a -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
