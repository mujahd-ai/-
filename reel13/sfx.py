import numpy as np, wave
SR=48000; D=59.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(13)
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

def rope(at,a=.02): burst(at,.35,a,5,50,2)
def rumble(s,e,a): # a mass that rolls
  global out; out+=a*env(s,e,.2,.4)*lo*3*(.6+.4*np.sin(t*11)*np.sin(t*4.3))
def paper(at,dur=.35,a=.03): burst(at,dur,a,3,40,1.3)
def whoosh(at,dur=.4,a=.05): burst(at,dur,a,12,200,1.6)
def slam(at,a=.5): boom(at,a,40); thump(at,a*.6,85); burst(at,.35,a*.12,4,60,.6)
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.15+f)*.5) for f,a in [(73.4,.010),(110,.008),(146.8,.005)]); out+=pad*env(0,D,.3,2)
for i in range(26): tick(.02+i*.08,.022); burst(.02+i*.08,.06,.022,3,24,1)      # the printer never stops
boom(.02,.25,46)
whoosh(2.05,.3); thump(2.6,.14,80); thump(2.85,.14,72)                       # two doors stand up
for i in range(5): step(2.3+i*.24,.06)
creak(4.1,.6,.03); chime(4.35,587.3,.02)
for i in range(5): paper(4.4+i*.13,.3,.022); chime(4.5+i*.13,[587.3,740,880,1174.7,1480][i],.008,3)
creak(6.1,.7,.03); chime(6.4,440,.02); chime(6.5,659.3,.014)
for i in range(6): step(6.3+i*.32,.05)
for i in range(4): step(8.5+i*.42,.07)
burst(9.75,.62,.05,20,240,2.2); slam(10.35,.55)
for i in range(16): thump(10.45+rng.random()*.6,.03,160+rng.random()*160)
for i in range(7): thump(11.5+i*.13,.22,58+i*3)
rumble(12.7,14.5,.05)
for at in (15.0,16.25,17.1): paper(at,.25,.045); thump(at+.25,.06,140); paper(at+.65,.3,.025)
burst(18.4,.32,.05,16,200,2); slam(18.72,.62)
creak(20.5,.6,.025); chime(20.75,440,.022); chime(20.85,659.3,.015); chime(20.95,880,.01)
for at,f in ((21.65,659.3),(23.22,587.3)): thump(at+.05,.12,120); chime(at+.05,f,.022); chime(at+.17,f*1.5,.012)
for k in range(2):
  for i in range(15): thump(24.72+i*.11+k*.85,.10,95-i*2)                    # books on books
whoosh(24.45,.5,.03)
out+=(hiw*.022)*env(29.05,33,.2,.3)*(.6+.4*np.sin(t*9)); rumble(29.05,33,.045)
for i in range(16): paper(29.1+i*.23,.28,.024)
chime(33.3,587.3,.022); chime(33.6,880,.014)
for i in range(4): step(35.05+i*.3,.05)
for at,f in ((36.75,293.7),(37.7,440),(38.45,587.3)): chime(at,f,.04,1.2); chime(at+.02,f*2,.02,1.6); boom(at,.2,55)
for i in range(7): chime(39.9+i*.18,[880,987.8,1174.7,1318.5,1480,1760,1975.5][i],.006,3)
out+=(rng.standard_normal(n)*.004+hiw*.018)*env(41.7,44.7,.3,.5)              # the ink lets go
for i in range(60): tick(41.8+rng.random()*2.8,.005+.012*rng.random())
for i in range(9): chime(41.9+i*.3,[440,493.9,587.3,659.3,740,880,987.8,1174.7,1318.5][i],.011,2.4)
whoosh(44.95,.9,.03); whoosh(47.3,.9,.03)
out+=env(44.9,D,1.5,2)*sum(a*np.sin(2*np.pi*f*t+np.sin(t*.3)) for f,a in [(220,.006),(293.7,.006),(370,.004),(440,.004)])
for i in range(5): boom(49.0+i*.952,.13,52); boom(49.2+i*.952,.08,48)         # a calm heart
for at,f in ((50.75,587.3),(51.35,740),(51.9,880)): paper(at,.3,.02); chime(at,f,.02)
for i in range(14): tick(53.75+i*.085,.018); burst(53.75+i*.085,.06,.018,3,24,1)  # one last, short receipt
chime(55.1,293.7,.04,1.2); chime(55.13,587.3,.03); chime(55.18,880,.02); boom(55.1,.2,55)
out*=1+1.9*np.clip((t-53.5)/.8,0,1)
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
