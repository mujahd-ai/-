import numpy as np, wave
SR=48000; D=51.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(16)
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
def pop(at,a=.3,f=520):  # a soap film letting go: a click, a short falling body, fine spray
  k=np.arange(int(.16*SR))/SR; add(at,a*np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-k*70)))/SR)*np.exp(-k*42)); burst(at,.05,a*.5,1,8,.4); burst(at+.02,.5,a*.16,2,14,1.8)
def step2(at,a=.1): burst(at,.16,a,10,90,.8); thump(at,a*.7,90)
wind=lo*(.6+.4*np.sin(t*.7)*np.sin(t*.31+1)); out+=.07*wind*env(0,28,.3,1)          # open meadow air
for i in range(26):
  s=rng.random()*17; 
  for j in range(rng.integers(2,5)): chirp(s+j*.15,.010+.010*rng.random())        # birds, until it bursts
for s in (1.9,3.1,5.75,7.0,10.15): whoosh(s,1.3,.05)                               # bubbles drifting past
for i in range(6): step2(10.3+i*.58,.07)
pop(17.42,.20,300); boom(17.45,.14,58)
for d,a,f in ((.28,.12,420),(.42,.12,470),(.62,.11,560),(.80,.11,510)): pop(17.42+d,a,f)
for i in range(12): pop(17.92+rng.random()*1.3,.05+.04*rng.random(),800+rng.random()*700)
for c in (20.4,27.85,32.3,37.65,44.6): whoosh(c-.05,1.0,.09)                        # the bubble that carries us on
for i in range(int(5.2/.42)): tick(20.9+i*.42-.004*i*i,.05)
whoosh(25.7,1.6,.09)
rs=smooth(rng.standard_normal(n),3); r=env(27.9,32.3,.6,.7); out+=r*(.030*(rng.standard_normal(n)-rs)+.07*mid)
for i in range(130): thump(28.0+rng.random()*3.8,.006+.012*rng.random(),500+rng.random()*900)
for i in range(6):
  b=32.55+i*.952
  if b<37.5: boom(b,.17,50); boom(b+.17,.10,46)
for i in range(9): step2(37.8+i*.58,.06)
out+=.12*wind*env(44.6,D,1.0,1.8); whoosh(44.8,3.2,.10); thump(47.3,.20,120); whoosh(47.2,1.8,.10)
out*=.38+.7*np.clip((t-44.2)/.9,0,1)  # the recitation leads
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
