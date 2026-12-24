import numpy as np, wave
SR=48000; D=51.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(15)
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
# nib on paper: loud when the line runs, silent when it rests
wind=lo*(.6+.4*np.sin(t*.7)*np.sin(t*.31+1)); nib=smooth(rng.standard_normal(n),4)-smooth(wn,26); gr=.55+.45*np.sin(t*23+3*np.sin(t*3.1))
for s,e in ((0,10.3),(19.9,24.5),(27.4,29),(32.1,34.1),(37.4,40.9),(44.4,48.8)): out+=.10*nib*gr*env(s-.05,e+.1,.12,.25)
for i in range(9): tick(14+i*.3,.03)
whoosh(17.3,1.9,.16); boom(18.9,.12,60)                                         # the string is pulled flat
whoosh(20.0,1.3,.07); whoosh(27.6,1.1,.05); whoosh(37.5,1.2,.05)
for i in range(6): tick(24.3+i*.45,.06); tick(24.32+i*.45,.03)                  # a clock that stops telling
r=env(28.3,32.5,.6,.35); out+=r*(.030*(rng.standard_normal(n)-smooth(rng.standard_normal(n),3))+.07*mid)
for i in range(110): thump(28.7+rng.random()*3.5,.006+.010*rng.random(),500+rng.random()*900)
for i in range(4):
  b=34.27+i*.952
  if b<37.4: boom(b,.17,50); boom(b+.17,.10,46)
out+=.16*wind*env(44.4,D,1.2,1.8)
thump(48.8,.10,120)
out*=.2+.8*np.clip((t-44.2)/.9,0,1)  # the recitation leads
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
