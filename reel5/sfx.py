import numpy as np, wave
SR=48000; D=34.6; n=int(SR*D); t=np.arange(n)/SR; rng=np.random.default_rng(7)
P=(1-.6*np.clip((t-4)/28.6,0,1)**1.4)*(1-np.clip((t-32.9)/.9,0,1))
# fire roar: low-passed noise, breathing with the push/creep
roar=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same')*.35
k=np.floor(t-.53); lt=t-(k+.53); breath=np.where(t<.53,1,np.where(lt<.4,1-.5*np.sin(lt/.4*np.pi/2),.5+.5*np.clip((lt-.4)/.6,0,1)))
out=roar*P*breath
# crackle: sparse clicks
idx=np.where(rng.random(n)<.0009)[0]
for i in idx:
  L=int(.006*SR); seg=rng.standard_normal(L)*np.exp(-np.arange(L)/SR*700)*.25*P[i]; out[i:i+L]+=seg[:n-i]
# calm: soft pad + chime after the fire dies
pad=sum(a*np.sin(2*np.pi*f*t) for f,a in [(196,.02),(293.7,.015),(392,.01)])*np.clip((t-33)/1,0,1)*np.clip((D-t)/.6,0,1)
out+=pad
def chime(at,fs,a):
  i=int(at*SR); L=min(int(3*SR),n-i); kk=np.arange(L)/SR; out[i:i+L]+=sum(np.sin(2*np.pi*f*kk)*np.exp(-kk*1.6) for f in fs)*a
chime(33.0,[392,494,587,784],.04)
out=np.clip(out,-1,1)
with wave.open('sfx.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes())
