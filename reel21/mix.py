# voice only: trims three long pauses, mutes the hum in the remaining ones, one constant gain
import subprocess, numpy as np, sys
SR=48000
a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','source.mp4','-af','highpass=f=75:p=2','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
env=np.ones(len(a),np.float32)
for s,e in [(5.95,7.03),(7.84,10.70),(21.13,21.62),(21.95,22.39),(28.6,31.95),(33.91,34.47),(42.13,42.57),(44.38,46.18),(48.44,48.97)]:
    A,B=int((s+.10)*SR),int((e-.05)*SR); r=int(.12*SR); q=int(.05*SR)
    A2=min(A+r,B); env[A:A2]=np.minimum(env[A:A2],np.linspace(1,.0,A2-A)); env[A2:B]=0
    n=min(q,len(env)-B); env[B:B+n]=np.minimum(env[B:B+n],np.linspace(0,1,n))
a*=env[:,None]
keep=[(0,8.15),(10.35,28.85),(31.55,44.75),(45.9,48.96)]
v=np.concatenate([a[int(s*SR):int(e*SR)] for s,e in keep])
out=np.zeros((int(47.8*SR),2),np.float32); o=int(.2*SR); out[o:o+len(v)]=v*10**(float(sys.argv[1])/20)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=limit=0.82:level=false:attack=3:release=60','-c:a','aac','-b:a','256k','final_audio.m4a'],stdin=subprocess.PIPE); p.communicate(out.tobytes())
