# tightens the pauses, leaves out the "save and share" aside, and maps the word times.  python3 cut.py <tr.txt>
import numpy as np,subprocess,json,sys,re
SR=48000;a=np.frombuffer(subprocess.run('ffmpeg -v error -i source.m4a -ac 1 -ar 48000 -f f32le -'.split(),capture_output=True).stdout,np.float32)
n=480;e=np.sqrt(np.add.reduceat(a[:len(a)//n*n]**2,np.arange(0,len(a)//n*n,n))/n);db=np.convolve(20*np.log10(e+1e-6),np.ones(5)/5,'same');Q=[];i=0
while i<len(db):
    if db[i]<-33:
        j=i
        while j<len(db) and db[j]<-33:j+=1
        if j-i>=8:Q.append((i/100,j/100))
        i=j
    else:i+=1
SLOW=[(54,64.5),(73.9,75.9),(78.7,80.9),(84,88.3)];K=[];p=0
for x,y in Q:
    if 9.4<x<17.2: continue
    if 8.9<x<9.1: K.append((p,x+.12));continue
    if 17.2<x<17.3: p=y-.14;continue
    G=.34 if any(u<=x<=v for u,v in SLOW) else .22
    if x>145.4: K.append((p,x+.35));p=None;break
    if y-x>G: K.append((p,x+G/2));p=y-G/2
out=[];T=0;M=[]
for u,v in K:
    s=a[int(u*SR):int(v*SR)].copy();f=240;s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);out.append(s);M.append((u,v,T));T+=len(s)/SR
np.concatenate(out).tofile('cut.f32');subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i cut.f32 cut.wav',shell=True)
def mp(t):
    for x,y in Q:
        if x<=t<y-.03: t=y-.03;break
    for u,v,o in M:
        if t<u: return o
        if t<v: return o+t-u
    return T
W=[]
for l in open(sys.argv[1]):
    for w,s,_ in re.findall(r'(\S+)@([\d.]+)-([\d.]+)',l):
        s=float(s)
        if 9.3<=s<17.2: continue
        W.append((w,round(mp(s),2),s))
json.dump(dict(dur=T,w=W),open('cut.json','w'),ensure_ascii=False);print(T);print(' '.join(f'{w}@{t}' for w,t,_ in W))
