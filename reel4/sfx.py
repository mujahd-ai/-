import numpy as np, wave
SR=48000; D=101.0; n=int(SR*D); t=np.arange(n)/SR; rng=np.random.default_rng(5); out=np.zeros(n)
p=np.clip((t-.4)/99.8,0,1)
# rain + low rumble early, fading by ~35%
rain=rng.standard_normal(n); rain=np.convolve(rain,np.ones(6)/6,'same')*.05*np.clip(1-(p-.2)/.16,0,1)
out+=rain
# thunder at flashes
for f in [2.6,7.8,13.3,19.9,26.4]:
  i=int((f+.15)*SR); L=int(2.2*SR); k=np.arange(L)/SR; nz=np.convolve(rng.standard_normal(L),np.ones(80)/80,'same')
  out[i:i+L]+=.5*nz*np.exp(-k*1.6)*(1-np.exp(-k*20))
# warm pad rising with the light
pad=sum(a*np.sin(2*np.pi*f*t+np.sin(t*.2+f)) for f,a in [(146.8,.02),(220,.016),(293.7,.012),(440,.006)])
out+=pad*np.clip((p-.35)/.4,0,1)*np.minimum(1,(D-t)/1.5)
# soft chime at 25/50/75 and a full chord at 100
def chime(at,fs,a):
  i=int(at*SR); L=int(3*SR); k=np.arange(L)/SR; s=sum(np.sin(2*np.pi*f*k)*np.exp(-k*1.8) for f in fs)*a; out[i:i+L][:len(s)]+=s[:n-i]
for m,fq in [(25,587),(50,659),(75,784)]: chime(m-1+.86,[fq,fq*2],.03)
chime(99.86,[392,494,587,784],.035)
out=np.clip(out,-1,1)
with wave.open('sfx.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes())
