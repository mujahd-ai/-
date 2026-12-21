# sound design: every sound belongs to the picture
import numpy as np, wave
SR=48000; D=62.0; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(9)
def env(s,e,fi=.4,fo=.4): return np.clip((t-s)/fi,0,1)*np.clip((e-t)/fo,0,1)
def smooth(x,k): return np.convolve(x,np.ones(k)/k,'same')
def add(at,sig): i=int(at*SR); L=min(len(sig),n-i); out[i:i+L]+=sig[:L]
# wind: shaped noise, gusting; outside = full, inside = muffled
wn=rng.standard_normal(n); w_hi=smooth(wn,6)-smooth(wn,60); w_lo=smooth(wn,120)
gust=.6+.4*np.sin(t*.9)*np.sin(t*.37+1)
out+=w_hi*gust*.10*(env(0,6.6,.05,.4)+env(32.47,38.3,.6,.5)*.7+env(56.5,62,.6,1)*.25)
out+=w_lo*gust*.9*(env(6.4,32.5,.4,.4)+env(38.1,48.7,.4,.4))*.06  # muffled through the walls
out+=w_lo*.9*env(48.6,54.1,.3,1.5)*.02
# pad: low and warm, brighter at the end
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.15+f)*.5) for f,a in [(65.4,.016),(98,.011),(130.8,.008)])
out+=pad*np.minimum(1,t/1)*np.minimum(1,(D-t)/2)
glowc=env(48.6,62,1.5,2)*sum(a*np.sin(2*np.pi*f*t) for f,a in [(261.6,.006),(329.6,.005),(392,.004),(523.3,.002)]); out+=glowc
hope=env(40.2,48.6,1.5,1.5)*sum(a*np.sin(2*np.pi*f*t+np.sin(t*.3)) for f,a in [(196,.005),(246.9,.004),(293.7,.003)]); out+=hope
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
# hook
boom(0.03,.45,38); chime(1.9,523.3,.012); thump(2.5,.22,55)
chime(5.15,659.3,.024); chime(5.55,784,.022)
# the room: a clock that never stops
for s in range(7,63):
  inside=(6.42<=s<22.62) or (26<=s<27.55) or (31<=s<32.47) or (38.15<=s<56.5)
  if inside: tick(s, .028 if s<38 else .016)
burst(17.05,.7,.12,4,40,2); burst(18.0,.5,.08,4,40,2)  # blanket thrown off, standing up
for k in range(4): burst(19.0+k*1.43,.6,.05,12,200,1.5)  # cold breath
for b in (23.04,24.6,26.08,27.6): thump(b,.14,62)       # «ترك» ×4
for k in range(10): tick(24.5+h if (h:=rng.random()*1.4) else 0,.02)  # coals
for k in range(3): step(24.55+k*.63)
creak(27.6); [step(28.25+k*.7,.13) for k in range(2)]
burst(29.3,1.7,.09,2,14,.6); [burst(29.4+k*.18,.12,.05,2,8) for k in range(8)]  # water over the hands
chime(31.15,392,.022,1.2)                               # takbir
chime(33.6,261.6,.016,.8); chime(34.1,329.6,.012,.8)    # the moon comes out
for k in range(6): chime(38.3+k*.45,1568+k*130,.004,3)  # light descending
boom(46.0,.12,36)                                       # fear
boom(51.92,.25,44); chime(51.95,293.7,.03,.7); chime(52.3,587.3,.016,1)   # «أُشهِدُكم»
chime(54.1,392,.022,.9); chime(54.5,493.9,.016,1); chime(54.9,587.3,.012,1)  # dawn
for k in range(5): chirp(57.2+k*.9+rng.random()*.3)     # first birds
chime(58.9,293.7,.022,.8)
with wave.open('sfx.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
