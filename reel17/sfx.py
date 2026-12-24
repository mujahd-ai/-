import numpy as np, wave
SR=48000; D=51.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(17)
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
wind=lo*(.6+.4*np.sin(t*.7)*np.sin(t*.31+1)); out+=.10*wind*env(0,28,.2,1)           # desert air
for i in range(8): sand(.15+i*.365,.13)                                              # running
for i in range(8): sand(8.05+i*.285,.13)
for i in range(6): sand(13.1+i*.52,.09)
for i in range(46): coin(5.75+rng.random()**.8*1.9,.012+.02*rng.random(),2200+rng.random()*1900)
burst(10.1,2.9,.035,30,260,1.0); boom(10.3,.16,40)                                    # the whisperer
whoosh(17.35,2.9,.10); out+=.035*hiw*env(17.45,20.3,.5,1.2)                           # a city turning to sand
thump(18.85,.14,75); out+=.010*hiw*env(19,20.3,.3,.4)
for i in range(6): whoosh(20.8+5.4*(i/6)**.62,1.1,.045+.008*i)                         # days racing over
i=0; s=20.6; g=.62
while s<26.4: tick(s,.05); s+=g; g=max(.11,g*.88)
pl=np.arange(int(.5*SR))/SR; add(28.35,.30*np.sin(2*np.pi*(700+900*np.exp(-pl*30))*pl)*np.exp(-pl*18))
rs=smooth(rng.standard_normal(n),3); r=env(28.4,32.4,.7,.5); out+=r*(.030*(rng.standard_normal(n)-rs)+.07*mid)
for i in range(120): thump(28.6+rng.random()*3.5,.006+.011*rng.random(),500+rng.random()*900)
for i in range(6):
  b=32.55+i*.952
  if b<37.5: boom(b,.17,50); boom(b+.17,.10,46)
for i in range(6): sand(37.8+i*.561,.09)
for i in range(4): creak(37.9+i*1.1,.35,.008)
out+=.15*wind*env(41,D,1.5,1.8)
for i in range(6): sand(44.6+i*.476,.05)
for i in range(3): whoosh(44.75+i*.78,.55,.05)
thump(48.0,.10,130); tick(48.0,.02); burst(49.7,.7,.02,6,50,1.2)                      # the lamp is set down, and goes out
out*=.34+.66*np.clip((t-44.2)/.9,0,1)  # the recitation leads
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
