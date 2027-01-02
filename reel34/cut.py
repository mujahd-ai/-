# tightens the pauses of the voice and writes cut.wav + warp.json (film time <-> time in the source)
import numpy as np,json,sys,scipy.io.wavfile as wf
sr,x=wf.read(sys.argv[1]);x=x.mean(1) if x.ndim>1 else x;h=int(sr*.01);n=len(x)//h;e=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1));e=np.convolve(e,np.ones(5)/5,'same');db=20*np.log10(e+1e-6);ref=np.percentile(db,90);q=db<ref-30
KEEP=.30;cuts=[];i=0
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]: j+=1
        L=(j-i)*.01
        if L>KEEP+.08 and i>0: a=i*.01+KEEP*.55;b=j*.01-KEEP*.45;cuts.append((a,b if j<n else n*.01))
        i=j
    i+=1
END=float(sys.argv[2]) if len(sys.argv)>2 else None
seg=[];p=0
for a,b in cuts: seg.append((p,a));p=b
if p<len(x)/sr-.05: seg.append((p,len(x)/sr))
out=[];f=int(sr*.008);F=[];S_=[];t=0
for a,b in seg:
    s=x[int(a*sr):int(b*sr)].copy();w=np.linspace(0,1,f);s[:f]*=w;s[-f:]*=w[::-1];out.append(s);m=(a+b)/2
    F+=[t+.0,t+(b-a)] if 0 else [t+(b-a)*.15,t+(b-a)*.85];S_+=[a+(b-a)*.15,a+(b-a)*.85];t+=b-a
y=np.concatenate(out);wf.write('cut.wav',sr,y.astype('f'));json.dump(dict(f=[0]+F+[t],s=[0]+S_+[seg[-1][1]],seg=seg,dur=t),open('warp.json','w'));print(len(cuts),'cuts',round(len(x)/sr,2),'->',round(t,2))
