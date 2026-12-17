import numpy as np, wave
SR=48000; D=32.66; n=int(SR*D); out=np.zeros(n)
t=np.arange(n)/SR; rng=np.random.default_rng(3)
# warm drone bed (D + A), slowly breathing
for f,a in [(73.4,.05),(110,.035),(146.8,.02),(220,.008)]: out+=a*np.sin(2*np.pi*f*t+np.sin(t*.3)*.5)*(0.7+.3*np.sin(t*.25+f))
out*=np.minimum(1,t/2)*np.minimum(1,(D-t)/1.2)
def add(at,sig):
  i=int(at*SR); sig=sig[:n-i]; out[i:i+len(sig)]+=sig
def tap(f=900,dur=.25,a=.12):  # soft paper tap
  k=np.arange(int(dur*SR))/SR; nz=rng.standard_normal(len(k)); 
  return a*(np.sin(2*np.pi*f*k)*.5+nz*.25)*np.exp(-k*40)
def chime(f,dur=2.5,a=.06):
  k=np.arange(int(dur*SR))/SR; return a*sum(np.sin(2*np.pi*f*m*k)*np.exp(-k*(2+m))/m for m in (1,2.76,5.4))
def clunk(a=.35):
  k=np.arange(int(.5*SR))/SR; return a*(np.sin(2*np.pi*80*k)*np.exp(-k*14)+.4*rng.standard_normal(len(k))*np.exp(-k*60)+np.sin(2*np.pi*1400*k)*.15*np.exp(-k*50))
for i,b in enumerate([0.15,0.6,1.05,1.5,1.95,2.4,3.05]): add(b,tap(700+i*60))
add(3.6,chime(587)); add(8.95,clunk(.3)); add(9.4,chime(880,3,.05)); add(18.0,chime(587)); add(20.5,chime(659,3,.04)); add(22.6,chime(784,2,.035))
for i in range(14): add(29.7+i*.05,chime(1175+i*40,1,.012))
add(31.5,clunk(.45))
out=np.clip(out,-1,1)
with wave.open('sfx.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes())
