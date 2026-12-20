import numpy as np, wave
SR=48000; D=69.75; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(3)
# low drone (shifts to a brighter chord in the dhikr)
br=np.clip((t-22)/2,0,1)*np.clip((54.6-t)/1.5,0,1)
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.2+f)*.5) for f,a in [(73.4,.016),(110,.011),(146.8,.008)])
pad+=br*sum(a*np.sin(2*np.pi*f*t+np.sin(t*.13+f)*.5) for f,a in [(220,.006),(277.2,.005),(329.6,.004)])
out+=pad*np.clip((t-3.3)/1.5,0,1)*np.minimum(1,(D-t)/1.5)
def env_add(at,sig):
  i=int(at*SR); L=min(len(sig),n-i); out[i:i+L]+=sig[:L]
def boom(at,a=.5,f=46):
  k=np.arange(int(1.2*SR))/SR; env_add(at,a*np.sin(2*np.pi*f*k*(1+1.2*np.exp(-k*14)))*np.exp(-k*4.5) + a*.25*np.convolve(rng.standard_normal(len(k)),np.ones(8)/8,'same')*np.exp(-k*30))
def chime(at,f,a,dec=2.0):
  k=np.arange(int(2.5*SR))/SR; env_add(at,a*sum(np.sin(2*np.pi*f*m*k)*np.exp(-k*(dec+m))/m for m in (1,2.0,3.01)))
def tick(at,a=.035,f=2600):
  k=np.arange(int(.025*SR))/SR; env_add(at,a*np.sin(2*np.pi*f*k)*np.exp(-k*200))
def riser(s,e,a=.03):  # soft tonal rise (no noise whoosh)
  i0,i1=int(s*SR),int(e*SR); k=np.arange(i1-i0)/SR; d=e-s; f=200+600*(k/d)**2; out[i0:i1]+=a*np.sin(2*np.pi*np.cumsum(f)/SR)*(k/d)**2
boom(.24,.55); boom(.85,.55,42); boom(1.94,.5,50)
for j in range(55): tick(.3+j*.048*(1-.35*j/55))
riser(2.7,3.48,.04); boom(3.5,.45,38)
chime(4.4,880,.02); chime(5.5,523.3,.03,1.2); chime(17.2,659.3,.025); chime(20.5,392,.03,1.2)
for c in [7.6,12.4,15.7,18.5,54.6,59.75]: boom(c,.18,60)
for y in np.arange(12.6,14.2,.09): tick(y,.02,3000)
R=[[23.9,26.18,27.68,29.14,30.74],[34.46,36.76,38.28,39.86,41.48],[45.78,48.1,49.68,51.24,52.92]]
sc=[293.7,349.2,440,587.3,698.5]
for r,P in enumerate(R):
  for j,p in enumerate(P): chime(p,sc[j]*(2**(r*2/12)),.024)
  boom(P[3]+.55,.35,44)
for c in [22.05,32.7,43.4]: boom(c,.3,55)
for g in range(1,10): tick(55.2+g*.42,.04,1800+g*120)
for d in np.arange(59.9,62.3,.07): tick(d,.018,2800)
riser(62.4,63.65,.03); chime(63.75,293.7,.03,1.0); chime(64.3,587.3,.015)
with wave.open('sfx.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
