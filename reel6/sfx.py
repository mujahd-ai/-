import numpy as np, wave
SR=48000; D=48.75; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(11)
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.15+f)*.6) for f,a in [(110,.014),(164.8,.011),(220,.008)])
out+=pad*np.minimum(1,t/2)*np.minimum(1,(D-t)/1.5)
# rain bed for the patience scene
r=np.convolve(rng.standard_normal(n),np.ones(5)/5,'same')*.05; env=np.clip((t-16.6)/.4,0,1)*np.clip((20.33-t)/.4,0,1); out+=r*env
def chime(at,f,a,dec=2.2):
  i=int(at*SR); L=min(int(2.5*SR),n-i); k=np.arange(L)/SR; out[i:i+L]+=a*sum(np.sin(2*np.pi*f*m*k)*np.exp(-k*(dec+m))/m for m in (1,2.0,3.01))
def knock(at):
  i=int(at*SR); L=int(.12*SR); k=np.arange(L)/SR; out[i:i+L]+=.25*np.sin(2*np.pi*140*k)*np.exp(-k*45)
B=[5.08,8.68,11.52,15.12,18.84,22.16,25.5,29.2,31.4,34.88,38.16,41.84,44.32]
sc=[261.6,293.7,329.6,392,440,523.3,587.3,659.3,784,880,1046.5,1174.7,1318.5]
for b,f in zip(B,sc): chime(b,f,.025)
for a in [3.5,6.7,10.13,13.13,16.6,20.33,23.7,26.93,30.3,33.4,36.86,39.7,43.22]: chime(a,1568,.006,4)
knock(37.05); knock(37.3)
def thump(at,a=.35,f=55):
  i=int(at*SR); L=int(.6*SR); k=np.arange(L)/SR; out[i:i+L]+=a*np.sin(2*np.pi*f*k*(1+.6*np.exp(-k*20)))*np.exp(-k*7)
for at in (.06,.32,.56): thump(at,.3)
thump(2.72,.35,48)
def tick(at,a=.05):
  i=int(at*SR); L=int(.03*SR); k=np.arange(L)/SR; out[i:i+L]+=a*np.sin(2*np.pi*2400*k)*np.exp(-k*180)
for j in range(13): tick(1.84+j*.12)
with wave.open('sfx.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
