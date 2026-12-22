import numpy as np, wave
SR=48000; D=75.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(11)
def env(s,e,fi=.4,fo=.4): return np.clip((t-s)/fi,0,1)*np.clip((e-t)/fo,0,1)
def smooth(x,k): return np.convolve(x,np.ones(k)/k,'same')
def add(at,sig): i=int(at*SR); L=min(len(sig),n-i); out[i:i+L]+=sig[:L]
def chime(at,f,a,dec=1.8):
  k=np.arange(int(3*SR))/SR; add(at,a*sum(np.sin(2*np.pi*f*m*k)*np.exp(-k*(dec+m))/m for m in (1,2.0,3.01)))
def boom(at,a=.4,f=42):
  k=np.arange(int(1.4*SR))/SR; add(at,a*np.sin(2*np.pi*f*k*(1+.8*np.exp(-k*12)))*np.exp(-k*3.5))
def thump(at,a=.18,f=70):
  k=np.arange(int(.5*SR))/SR; add(at,a*np.sin(2*np.pi*f*k*(1+.5*np.exp(-k*25)))*np.exp(-k*10))
def tick(at,a=.03):
  k=np.arange(int(.03*SR))/SR; add(at,a*(np.sin(2*np.pi*3200*k)+.5*np.sin(2*np.pi*1900*k))*np.exp(-k*220))
def burst(at,dur,a,lo,hi,shape=None):  # band-limited noise event (fabric, breath, water)
  L=int(dur*SR); x=rng.standard_normal(L); x=smooth(x,lo)-smooth(x,hi); e=np.sin(np.linspace(0,np.pi,L))**(shape or 1); add(at,a*x*e)
def step(at,a=.16):
  k=np.arange(int(.18*SR))/SR; add(at,a*np.sin(2*np.pi*95*k)*np.exp(-k*35)+a*.4*smooth(rng.standard_normal(len(k)),20)*np.exp(-k*60))
def creak(at,dur=.7,a=.035):
  k=np.arange(int(dur*SR))/SR; f=180+90*np.sin(k*7)+40*np.sin(k*31); add(at,a*np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*smooth(np.abs(rng.standard_normal(len(k))),30)*np.sin(np.linspace(0,np.pi,len(k))))
def chirp(at,a=.02):
  k=np.arange(int(.12*SR))/SR; add(at,a*np.sin(2*np.pi*(2800+1800*k/.12)*k)*np.sin(np.linspace(0,np.pi,len(k))))
wn=rng.standard_normal(n); lo=smooth(wn,140); hiw=smooth(wn,6)-smooth(wn,60); mid=smooth(wn,30)-smooth(wn,300)
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.15+f)*.5) for f,a in [(73.4,.014),(110,.010),(146.8,.007)]); out+=pad*env(0,D,.8,2)
def growl(s,e,a): # the smoke: a low breathing rumble, never a voice
  global out; out+=a*env(s,e,.4,.5)*(lo*3+.35*np.sin(2*np.pi*46*t+3*np.sin(t*5)))*(.7+.3*np.sin(t*7))
def hiss(at,d,a): burst(at,d,a,3,30,1.3)
growl(0,3.4,.05); burst(.4,1.4,.05,8,90,3); boom(1.75,.5,44); chime(1.78,587.3,.04); chime(1.84,880,.025); chime(1.92,1174.7,.015)
for s in (3.8,4.5,5.1): hiss(s,.65,.022)
for s in (4.4,5.1,5.7): chime(s,1174.7,.012,3)
for i in range(8): chime(7.25+i*.25,[587.3,659.3,740,880,987.8,1174.7,1318.5,1480][i],.011,2.6)
growl(10.4,13.8,.035); burst(10.8,2.6,.02,12,140,1)
for i in range(3): chime(15.2+i*.18,880+i*150,.018,2.6)
hiss(15.5,1.2,.03); boom(17.65,.5,34); growl(17.6,20.4,.08)
for i in range(3): chime(21.3+i*.3,[587.3,740,880][i],.022)
for i in range(12): chime(23.0+i*.17,[587.3,659.3,740,880,987.8,1174.7][i%6]*(1+(i//6)),.007,3)
out+=(hiw*.02+lo*.05)*env(25.2,34.3,.8,.6)*(.6+.4*np.sin(t*.8)); growl(28,34.2,.03)
for s in np.arange(30.0,34.1,.95): thump(s,.10,58); thump(s+.24,.07,52)          # heartbeat
for i in range(4):                                                                   # the glass cracks
  for j in range(3): tick(32.2+i*.25+j*.05,.05)
for i in range(11): step(34.5+i*.374,.11)                                            # his steps, then silence
growl(34.6,38.8,.04); burst(38.65,.5,.03,8,90,1)
growl(41.3,47,.035); creak(44.6,2.4,.02); boom(47.25,.5,40); thump(47.28,.3,75)      # the gate shuts
out+=lo*.05*env(48.3,63,.6,1)
for i in range(5): tick(50.2+i*.55,.10); thump(50.2+i*.55,.09,120); chime(50.22+i*.55,880+i*90,.012,3)   # threads snap
out+=.09*env(54.6,60,.8,1.5)*mid*(.6+.4*np.sin(t*9)); boom(54.7,.35,32); boom(56.4,.25,30)        # earth parts
out+=env(59.5,63.5,1,1)*hiw*.022
dawn=env(60,D,3,2)*sum(a*np.sin(2*np.pi*f*t) for f,a in [(293.7,.006),(370,.005),(440,.004),(587.3,.002)]); out+=dawn
for b in (60.6,61.4,63.6,64.4,65.9,67.3,70.4,71.1,72.6,73.4):
  for j in range(3): chirp(b+j*.13,.009)
for i in range(9): step(66.3+i*.39,.05)
chime(69.6,587.3,.03); chime(69.8,880,.02); chime(70.05,1174.7,.012)
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
