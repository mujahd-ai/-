import numpy as np, wave
SR=48000; D=51.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(12)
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
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.15+f)*.5) for f,a in [(65.4,.012),(98,.009),(130.8,.006)]); out+=pad*env(0,D,.6,2)
boom(.06,.34,38); rumble(0,2.9,.04)
for i in range(5): step(.2+i*.33,.13); rope(.15+i*.33,.02)
burst(1.65,1.1,.05,20,260,1.2); boom(1.72,.38,44)
for i in range(4): thump(1.95+i*.22,.16,62)                              # it wins, rolling back
boom(3.55,.34,50); chime(3.6,523.3,.03); chime(3.75,784,.02)             # the light catches it
chime(5.55,659.3,.016)
for i in range(4): rope(6.2+i*.33,.04); thump(6.25+i*.33,.06,95)
out+=(hiw*.035+mid*.03)*env(7.4,9.5,.25,.35)*(.6+.4*np.sin(t*5)); boom(8.05,.34,46); chime(8.08,587.3,.025)
for i,f in enumerate([523.3,587.3,659.3,784,880,1046.5,1174.7]): chime(9.7+i*.2,f,.011,3)
chime(11.15,1568,.016)
for i in range(12): thump(12.0+i*.08,.045,150+i*9)                       # planks settle
for i in range(5): step(13.0+i*.35,.11)
for i in range(9): tick(14.65+i*.09,.022)
burst(15.35,.9,.022,4,40,1)
for i in range(9): k=16.1+i*.12; thump(k,.09,120-i*6); tick(k,.03)       # it was never solid
for i in range(5): chime(17.65+i*.16,[587.3,659.3,784,880,1046.5][i],.018,2.4)
r1=env(19.5,20.75,.15,.35)+.3*env(20.6,21.6,.2,.3); out+=(hiw*.035+(rng.standard_normal(n)*.004))*r1
for i in range(5): step(19.65+i*.22,.1)
chime(20.75,523.3,.022)
fr=env(21.4,24.4,.5,.9); out+=fr*(lo*.10+mid*.05*(.6+.4*np.sin(t*13)))
for i in range(38): tick(21.6+rng.random()*2.4,.012+.03*rng.random())    # embers
burst(23.8,1.5,.05,6,70,1.6); chime(23.9,1046.5,.022); chime(24.05,1318.5,.016); chime(24.25,1568,.012)
for i in range(6): chime(25.1+i*.22,[659.3,784,880,1046.5,1174.7,1318.5][i],.007,3)
boom(26.8,.26,40); chime(26.9,659.3,.018)
burst(28.9,.8,.018,30,240,1.4); thump(29.65,.06,80)
warm=env(30.6,37.4,1,1)*sum(a*np.sin(2*np.pi*f*t+np.sin(t*.3)) for f,a in [(196,.005),(261.6,.004),(329.6,.003)]); out+=warm
chime(31.9,523.3,.016)
burst(33.6,.5,.02,20,200,1); 
for i in range(7): rope(34.3+i*.17,.018); chime(34.35+i*.17,587.3+i*80,.006,3)
for i in range(6): step(35.6+i*.36,.06); step(35.7+i*.27,.03)
for b in (35.8,36.6,46.2,47.0,48.1,49.0,49.8):
  for j in range(3): chirp(b+j*.13,.008)
for i in range(5): step(38.35+i*.37,.09)
chime(38.05,659.3,.018)
boom(40.35,.4,36); rumble(40.3,41.4,.06); step(40.4,.1); step(40.8,.1)   # the load again
out+=env(41,43.4,1.6,.4)*sum(a*np.sin(2*np.pi*f*t) for f,a in [(130.8,.008),(196,.007),(261.6,.005)])
for i in range(9): chime(43.7+i*.29,[523.3,587.3,659.3,784,880,1046.5,1174.7,1318.5,1568][i],.010,2.6)  # thread by thread
chime(46.35,523.3,.035); chime(46.38,784,.026); chime(46.42,1046.5,.02); boom(46.35,.2,50)
out+=env(43.5,D,2.5,2)*sum(a*np.sin(2*np.pi*f*t) for f,a in [(261.6,.008),(329.6,.006),(392,.005),(523.3,.003)])
out*=1+2.6*np.clip((t-46.3)/1.0,0,1)  # the voice ends: let the dawn fill the space
out=np.clip(out,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
