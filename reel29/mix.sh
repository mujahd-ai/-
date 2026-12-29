# same voice, one constant gain and a peak limiter, long pauses shortened with 20 ms joins, no added sound
F=$(python3 -c "
from timing import *
n=len(KEEP);s=''
for i,(a,b) in enumerate(KEEP): s+=f'[0:a]atrim={a}:{b+(.02 if i<n-1 else 0)},asetpts=PTS-STARTPTS[a{i}];'
p='a0'
for i in range(1,n): s+=f'[{p}][a{i}]acrossfade=d=0.02:c1=tri:c2=tri[x{i}];';p=f'x{i}'
print(s+f'[{p}]aresample=48000,aformat=channel_layouts=stereo,volume=${1:--5.4}dB,alimiter=limit=0.86:level=false,afade=t=out:st={FR/30-.1}:d=0.1,apad=whole_dur={FR/30},atrim=0:{FR/30}[o]')")
ffmpeg -loglevel error -y -i source.mp4 -filter_complex "$F" -map "[o]" -c:a aac -b:a 256k final_audio.m4a && ffmpeg -hide_banner -nostats -i final_audio.m4a -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
