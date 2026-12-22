# sound design: every sound belongs to the picture
import numpy as np, wave
SR=48000; D=47.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(9)
def env(s,e,fi=.4,fo=.4): return np.clip((t-s)/fi,0,1)*np.clip((e-t)/fo,0,1)
def smooth(x,k): return np.convolve(x,np.ones(k)/k,'same')
def add(at,sig): i=int(at*SR); L=min(len(sig),n-i); out[i:i+L]+=sig[:L]
# pad: low and warm, brighter at the end
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.15+f)*.5) for f,a in [(65.4,.016),(98,.011),(130.8,.008)])
out+=pad*np.minimum(1,t/1)*np.minimum(1,(D-t)/2)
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
# city murmur: busy traffic hum until the freeze, then muffled; back faintly on the rooftop
hum=smooth(rng.standard_normal(n),40)-smooth(rng.standard_normal(n),400)
out+=hum*(.05*env(0,1.3,.05,.12)+.012*env(1.3,5.4,.1,.6)+.008*env(12.4,23,.6,.6))
for i in range(6): chirp(.15+i*.19,.008)          # phone pings in the crowd
for i in range(7): step(.05+i*.18,.07)            # footsteps before the freeze
boom(1.24,.4,40); chime(1.3,523.3,.03); chime(3.55,659.3,.028)   # the call stops the city
for k in range(3): chime(5.9+k*.35,784*(1+k*.25),.014,2.5)       # ripples into his hearing
burst(5.4,1.4,.03,6,80,2)                         # noise falls away
chime(7.85,392,.03); burst(7.7,.8,.02,30,300,2)  # the door of light opens
for i in range(6): step(8.0+i*.29,.12)
thump(10.0,.12,90); thump(10.55,.25,60)          # barrier comes down
for i in range(4): step(11.35+i*.27,.1)
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.15+f)*.5) for f,a in [(65.4,.015),(98,.01),(130.8,.007)])
out+=pad*env(0,D,1,2)
for i in range(7): chime(23.4+i*.55,880+i*60,.012,3)            # lamps lighting the road
for i in range(14): tick(27.8+i*.45,.012)                        # projector film clicks
k=np.arange(int(6*SR))/SR; add(34.1,.006*np.sin(2*np.pi*55*k)*np.minimum(1,k)*np.minimum(1,(6-k)))  # hollow drone
for s in np.arange(34.2,40.2,.25): tick(s,.01)                  # hours spinning
burst(37.6,2.4,.015,4,40,1.5)                     # him dissolving
boom(40.3,.25,36)                                  # empty seat
dawn=env(43.6,D,1.5,1.5)*sum(a*np.sin(2*np.pi*f*t) for f,a in [(261.6,.006),(329.6,.005),(392,.004),(523.3,.002)]); out+=dawn
chime(43.9,523.3,.02); chime(44.4,659.3,.016)
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
