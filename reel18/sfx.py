import numpy as np, wave
SR=48000; D=51.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(18)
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
def sand(at,a=.1): burst(at,.17,a,8,70,.7); thump(at,a*.6,80)
def coin(at,a=.05,f=2600):
  k=np.arange(int(.35*SR))/SR; add(at,a*sum(np.sin(2*np.pi*f*m*k)*np.exp(-k*(16+6*m)) for m in (1,1.51,2.27)))
air=lo*(.6+.4*np.sin(t*.6)*np.sin(t*.29+1)); out+=.055*air*env(0,D,.2,1.5)
creak(.2,.6,.012); coin(.12,.03,2500); whoosh(1.4,1.2,.05)                     # the prize on its string
whoosh(3.5,1.0,.08); coin(4.35,.05,3300); coin(4.4,.03,4700); boom(4.4,.14,44)   # the coin swings aside: a barb
for i in range(8): step(5.85+i*.561,.10)
for i in range(16): coin(5.8+i*.27+rng.random()*.1,.008+.008*rng.random(),2300+rng.random()*1800)
burst(10.1,2.8,.035,30,260,1.0); boom(10.3,.18,40)                               # what holds the strings
for i in range(5): creak(10.7+i*.42,.35,.008)
creak(13.3,1.6,.016); creak(15.4,1.4,.012); whoosh(13.4,1.8,.05)                 # lifted
coin(17.4,.06,1900); boom(17.42,.16,46); out+=.035*hiw*env(17.4,19.6,.05,1.4); step(18.1,.3); thump(18.1,.2,70); whoosh(17.6,1.8,.06)
i=0; s=20.5; g=.72
while s<26.3: tick(s,.045); s+=g; g=max(.12,g*.89)
boom(26.4,.18,38); whoosh(26.3,1.4,.05)
rs=smooth(rng.standard_normal(n),3); r=env(28.45,32.4,.8,.5); out+=r*(.028*(rng.standard_normal(n)-rs)+.065*mid)
for i in range(110): thump(28.7+rng.random()*3.4,.006+.010*rng.random(),500+rng.random()*900)
whoosh(29.4,.7,.04)
for i in range(6):
  b=32.55+i*.952
  if b<37.5: boom(b,.16,50); boom(b+.17,.09,46)
for i in range(3): creak(33.2+i*1.5,.5,.007)
for i in range(5): step(37.75+i*.683,.13)
tick(42.0,.05); thump(42.05,.14,120); creak(42.3,1.5,.018); out+=.10*air*env(42.5,44.8,.8,.6)
for i in range(4): thump(44.6+i*.16,.11,190-i*18)
for i in range(7): step(47.2+i*.714*.8,.09*(1-i*.1))
for i in range(4): chirp(49.0+i*.37+.05*(i%2),.008)
out*=.36+.64*np.clip((t-44.2)/.9,0,1)  # the recitation leads
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
