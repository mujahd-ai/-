import numpy as np, wave, json
TL=json.load(open('timeline.json')); D=TL['total']; SR=48000; n=int(SR*D); t=np.arange(n)/SR
segs=TL['segs']; SC=[0]+[s['start']-.35 for s in segs[1:]]
out=np.zeros(n); rng=np.random.default_rng(3)
def add(at,sig):
    i=int(at*SR); L=min(len(sig),n-i)
    if i<n and L>0: out[i:i+L]+=sig[:L]
BPM=104; beat=60/BPM; mstart=SC[1]   # music kicks in with the solution
def kick():
    k=np.arange(int(.35*SR))/SR; return .55*np.sin(2*np.pi*(50+90*np.exp(-k*30))*k)*np.exp(-k*9)
def hat():
    k=np.arange(int(.05*SR))/SR; return .05*rng.standard_normal(len(k))*np.exp(-k*90)
def pluck(f,a=.06,d=.45):
    k=np.arange(int(d*SR))/SR; return a*sum(np.sin(2*np.pi*f*m*k)/m**1.5 for m in (1,2,3))*np.exp(-k*7)
# chords: C G Am F  (uplifting)
ch=[[261.6,329.6,392],[246.9,293.7,392],[220,261.6,329.6],[220,261.6,349.2]]
bass=[65.4,98,110,87.3]
b=0; tt=mstart
while tt<D-1.2:
    bar=int(b//4)%4
    add(tt,kick()); add(tt+beat/2,hat())
    if b%2==1: add(tt,0.6*hat()*3)
    for j,f in enumerate(ch[bar]): add(tt+j*beat/6, pluck(f*2,.035))
    add(tt, pluck(bass[bar],.12,beat*.9))
    tt+=beat; b+=1
# pad under everything (soft, warm)
padf=[130.8,196,261.6]
pad=sum(.012*np.sin(2*np.pi*f*t+.4*np.sin(t*.3+f)) for f in padf)
out+=pad*np.minimum(1,t/3)
# intro tension: low drone + ticking clock before solution
dr=.05*np.sin(2*np.pi*55*t)*(t<mstart)*np.minimum(1,t/1)
out+=dr
for k in np.arange(.5,mstart,.5): add(k,np.sin(2*np.pi*1800*np.arange(int(.02*SR))/SR)*.04*np.exp(-np.arange(int(.02*SR))/SR*200))
# power-cut thud
cut=segs[0]['words'][2][0]+.2
k=np.arange(int(.8*SR))/SR; add(cut+.45,.5*np.sin(2*np.pi*45*k)*np.exp(-k*5))
# whooshes on scene changes
def whoosh():
    L=int(.6*SR); k=np.arange(L)/SR; x=rng.standard_normal(L); x=np.convolve(x,np.ones(12)/12,'same')
    return .22*x*np.sin(np.pi*k/.6)**2
for s in SC[1:]: add(s-.3,.8*whoosh())
gen=segs[0]['words'][4][0]-.2
hum=(.05*np.sin(2*np.pi*50*t)+.03*np.sin(2*np.pi*100*t)+.012*rng.standard_normal(n))*((t>gen)&(t<SC[1]))
out+=hum
# brand reveal shimmer
br=segs[1]['words'][4][0]-.15
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(br+j*.06,pluck(f,.05,1.2))
# outro shimmer
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(SC[9]+.1+j*.06,pluck(f,.05,1.2))
# fade out
out*=np.minimum(1,(D-t)/1.5).clip(0,1)
# duck under voice
import subprocess
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','vo/voice.wav','-f','s16le','-ac','1','-ar',str(SR),'-']),np.int16).astype(float)/32768
v=np.pad(v,(0,max(0,n-len(v))))[:n]
env=np.convolve(np.abs(v),np.ones(int(.15*SR))/int(.15*SR),'same'); duck=1-.45*np.clip(env*12,0,1)
mix=out*duck*.8+v*1.0
mix/=max(1,np.abs(mix).max()/.95)
with wave.open('mix.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
print('ok',D)
