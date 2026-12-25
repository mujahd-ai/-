import numpy as np, wave
SR=48000; D=80.6; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(19)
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
O=5.32
def T(s): return s+O
rs=smooth(rng.standard_normal(n),3); rn=.030*(rng.standard_normal(n)-rs)+.075*mid
def rain_(s,e,a,fi=.5,fo=.5): global out; out=out+a*rn*env(s,e,fi,fo)
def fire_(s,e,a):  # low roar and crackle
  global out; out=out+a*.10*lo*env(s,e,.4,.4)
  for _ in range(int((e-s)*9)):
    burst(s+rng.random()*(e-s),.02+.03*rng.random(),a*(.05+.10*rng.random()),3,25,.6)
rain_(0,2.7,1.5,.02,.35)
boom(0,.55,38); burst(0,1.9,.20,60,500,.55); burst(.34,1.2,.12,60,500,.6)      # thunder
step(.12,.3); step(.42,.26); step(1.4,.2); step(1.85,.2)
creak(1.72,.45,.03); thump(2.22,.95,52); boom(2.22,.6,40); burst(2.22,.3,.35,10,120,.5); rain_(2.68,5.3,.12)
for q in (2.72,2.96,3.2,3.44): burst(q,.28,.13,6,80,.7); thump(q,.12,120)
fire_(2.8,4.1,.5); whoosh(3.5,.65,.07); boom(4.1,.42,36); burst(4.15,.9,.05,14,160,1.4)
out+=.05*lo*env(5.2,T(3.4),.3,.5)
for i in range(6): step(T(.25)+i*.64,.13)
boom(T(3.52),.28,36); rain_(T(3.1),T(5.3),1.15,.6,.3)
for i in range(6): step(T(3.4)+i*.42,.15)
rain_(T(5.1),T(16.6),.22,.4,.3)                                           # through the walls
for i in range(4): step(T(6.8)+i*.38,.13)
whoosh(T(8.05),.4,.06); whoosh(T(12.2),1.0,.05)
rain_(T(16.4),T(23.7),1.0,.3,.4); creak(T(16.6),.8,.02); thump(T(18.1),.4,58); boom(T(18.1),.2,45)
for i in range(4): step(T(16.6)+i*.55,.10)
for i in range(6): step(T(19.0)+i*.45,.12)
for a,b in ((23.6,39.05),(40.6,61.0),(64.45,67.9)): rain_(T(a),T(b),.13); fire_(T(a),T(b),1.0)
for i in range(3): step(T(26.3)+i*.36,.10)
thump(T(27.6),.12,140)
for q in (29.3,31.1,31.84,32.72,33.56): whoosh(T(q-.34),.34,.07); thump(T(q),.34,95); burst(T(q)+.02,.5,.07,4,40,.7)
for i in range(4): whoosh(T(39.0)+i*.42,.4,.06)
for i in range(8): burst(T(48.5+i*.42),.25,.05,8,90,.8); tick(T(48.5+i*.42),.03)
burst(T(52.4),.7,.04,14,160,1.4)
whoosh(T(57.4),.7,.05); burst(T(59.5),.6,.13,6,90,.7); boom(T(59.55),.26,48); whoosh(T(59.4),1.5,.08)
rain_(T(61.0),T(64.5),.6); whoosh(T(61.1),2.7,.06)
for i in range(3): step(T(64.6)+i*.38,.11)
rain_(T(67.7),D,1.0,.5,1.4)
out*=.62+.6*np.clip((t-T(69.9))/.8,0,1)
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
