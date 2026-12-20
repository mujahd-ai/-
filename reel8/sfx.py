import numpy as np, wave
SR=48000; D=32.5; n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n); rng=np.random.default_rng(5)
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.17+f)*.5) for f,a in [(87.3,.014),(130.8,.01),(174.6,.007),(261.6,.003)])
out+=pad*np.minimum(1,t/1.5)*np.minimum(1,(D-t)/2)
def noise_bed(s,e,a,sm=6):
  r=np.convolve(rng.standard_normal(n),np.ones(sm)/sm,'same'); env=np.clip((t-s)/.4,0,1)*np.clip((e-t)/.4,0,1); out[:]+=r*env*a
noise_bed(1.96,4.45,.03); noise_bed(17.88,19.92,.03); noise_bed(22.9,26.4,.035); noise_bed(21.25,22.9,.02,30)
def add(at,sig): i=int(at*SR); L=min(len(sig),n-i); out[i:i+L]+=sig[:L]
def chime(at,f,a,dec=1.8):
  k=np.arange(int(3*SR))/SR; add(at,a*sum(np.sin(2*np.pi*f*m*k)*np.exp(-k*(dec+m))/m for m in (1,2.0,3.01)))
def soft(at,a=.2,f=60):
  k=np.arange(int(.8*SR))/SR; add(at,a*np.sin(2*np.pi*f*k*(1+.4*np.exp(-k*20)))*np.exp(-k*6))
soft(.1,.22); soft(2.2,.22,52); soft(4.75,.12,70); soft(4.95,.12,66)
def twang(at,a=.12):
  k=np.arange(int(.35*SR))/SR; add(at,a*np.sin(2*np.pi*(180+40*np.exp(-k*30))*k)*np.exp(-k*14)*(1+.5*np.sin(2*np.pi*9*k)))
def thud(at,a=.3):
  k=np.arange(int(.25*SR))/SR; add(at,a*np.sin(2*np.pi*95*k)*np.exp(-k*28)+a*.3*np.convolve(rng.standard_normal(len(k)),np.ones(12)/12,'same')*np.exp(-k*60))
twang(13.45); thud(13.72); chime(13.75,659.3,.022); twang(14.1); thud(14.6,.12)
chime(11.0,220,.02,1.2); soft(16.4,.15,48)
chime(25.9,523.3,.02); chime(26.3,659.3,.016); chime(27.6,392,.022,1.0); chime(28.2,784,.01); chime(30.4,392,.02,.8); chime(30.9,587.3,.012,1.2)
with wave.open('sfx.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
