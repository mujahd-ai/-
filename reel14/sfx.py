import numpy as np, wave
SR=48000; D=51.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(14)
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

def whoosh(at,dur,a): burst(at,dur,a,12,200,1.6)
wind=lo*(.6+.4*np.sin(t*.7)*np.sin(t*.31+1)); out+=.05*wind*env(0,D,.4,1.5)
for i in range(9): thump(14.2+i*.3,.07,110-i*4); tick(14.2+i*.3,.012)          # lights going out
whoosh(10.2,2.2,.03); whoosh(17.3,2.4,.05)
for i,b in enumerate([.1,0,.14,.28,.56,.84,1.12,1.4]): boom(17.45+b+.85,.16+.015*i,46-i); burst(17.45+b+.85,.5,.03,8,120,.7)
out+=.012*hiw*env(20.8,28,.8,.5)                                                # sand
rs=smooth(rng.standard_normal(n),3); r=env(27.9,32.5,.5,.35); out+=r*(.030*(rng.standard_normal(n)-rs)+.07*mid)
for i in range(120): thump(28.2+rng.random()*4,.006+.010*rng.random(),500+rng.random()*900)
for i in range(6):
  b=32.55+i*.952
  if b<37.5: boom(b,.17,50); boom(b+.17,.10,46)
burst(40.4,1.9,.022,3,60,1.2); burst(41.9,1.2,.03,3,40,1.5)                     # the page
out+=.16*wind*env(44.4,D,1.2,1.8)+.010*hiw*env(44.6,D,1.5,2)*(.5+.5*np.sin(t*.9))
out*=.2+2.0*np.clip((t-44.2)/.9,0,1)  # the recitation leads
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
