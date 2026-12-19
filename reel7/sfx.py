import numpy as np, wave
SR=48000; D=69.75; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n)
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.15+f)*.6) for f,a in [(98,.014),(146.8,.011),(196,.008)])
out+=pad*np.minimum(1,t/2)*np.minimum(1,(D-t)/1.5)
def chime(at,f,a,dec=2.2):
  i=int(at*SR); L=min(int(2.5*SR),n-i); k=np.arange(L)/SR; out[i:i+L]+=a*sum(np.sin(2*np.pi*f*m*k)*np.exp(-k*(dec+m))/m for m in (1,2.0,3.01))
def thump(at,a=.35,f=55):
  i=int(at*SR); L=int(.6*SR); k=np.arange(L)/SR; out[i:i+L]+=a*np.sin(2*np.pi*f*k*(1+.6*np.exp(-k*20)))*np.exp(-k*7)
def tick(at,a=.04):
  i=int(at*SR); L=int(.03*SR); k=np.arange(L)/SR; out[i:i+L]+=a*np.sin(2*np.pi*2400*k)*np.exp(-k*180)
thump(.06,.3); thump(.85,.3); thump(1.94,.38,48)
for j in range(12): tick(2.0+j*.12)
for a in [3.5,7.6,12.4,15.7,18.5,54.6,59.75,63.7]: chime(a,1568,.006,4)
chime(5.1,523.3,.02); chime(10.3,392,.02); chime(16.6,440,.02)
R=[[23.9,26.18,27.68,29.14,30.74],[34.46,36.76,38.28,39.86,41.48],[45.78,48.1,49.68,51.24,52.92]]
sc=[261.6,329.6,392,523.3,659.3]
for r,P in enumerate(R):
  for j,p in enumerate(P): chime(p,sc[j]*(1+.122*r),.022)
  thump(P[3]+.7,.28,50)
for d in range(6): chime(59.95+d*.7,1046.5,.008,3)
chime(63.8,261.6,.025,1.2)
with wave.open('sfx.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
