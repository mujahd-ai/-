"""Trim the voice clips, lay them on a timeline, write timing.json + voice.wav"""
import json,subprocess,numpy as np,wave
SR=48000; FPS=25
W=json.load(open('../v2/vo/words.json'))
gap=[.55,.75,.5,.5,.45,.7,.6,.75,.6,0]   # pause after each line
t=.7; seg=[]; tracks=[]
for i in range(10):
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'../v2/vo/b{i+1}.mp3','-f','f32le','-ac','1','-ar',str(SR),'-']),np.float32).copy()
    a=.14; b=W[i][-1][0]+W[i][-1][1]+.18
    y=x[int(a*SR):int(b*SR)]; f=int(.012*SR); y[:f]*=np.linspace(0,1,f); f=int(.08*SR); y[-f:]*=np.linspace(1,0,f)
    tracks.append((t,y)); seg.append(dict(start=round(t,3),end=round(t+b-a-.18,3),w=[round(t+max(0,o-a),3) for o,_,_ in W[i]]))
    t+=b-a-.18+gap[i]
total=round((seg[-1]['end']+2.8)*FPS)/FPS
v=np.zeros(int(total*SR)+SR,np.float32)
for s,y in tracks: k=int(s*SR); v[k:k+len(y)]+=y
v=v[:int(total*SR)]
with wave.open('voice_raw.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((v/np.abs(v).max()*.9*32767).astype(np.int16).tobytes())
sc=[0]+[round((s['start']-.25)*FPS)/FPS for s in seg[1:]]+[total]
json.dump(dict(fps=FPS,total=total,scenes=sc,seg=seg),open('timing.json','w'))
print('total',total,'scenes',sc)
