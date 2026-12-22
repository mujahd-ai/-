"""Score (sampled piano/strings/pizzicato), sound design and final mix."""
import json,subprocess,numpy as np,wave,mido
from scipy.signal import fftconvolve,butter,sosfilt
T=json.load(open('timing.json'));SR=48000;D=T['total'];SC=T['scenes'];w=lambda i,j:T['seg'][i]['w'][j];N=int(D*SR);r=np.random.default_rng(4)
BT=.6;B0=SC[1];bar=lambda b,q=0:B0+(b*4+q)*BT
ev=[]
def note(ch,p,t,d,v): ev.append((t,1,ch,p,int(v)));ev.append((t+d,0,ch,p,0))
PNO,STR,PIZ,MAR,BAS,DRM=0,1,2,3,4,9
cut=w(0,2)+.3
# dusk: two lonely piano figures, everything dies with the power
for t,p in((.15,(35,47,54,62)),(1.35,(33,45,57,61))): [note(PNO,q,t+i*.03,cut-t,46-i*3) for i,q in enumerate(p)]
for p in(35,42,54): note(STR,p,.05,cut-.05,44)
# bills: dry, ticking pizzicato that climbs
s0=w(0,4)-.1
for k in range(int((SC[1]-s0)/.15)): note(PIZ,(47,54,50,54)[k%4]+(k//8)*2,s0+k*.15,.14,48+k*1.6)
CH=[((38,45),(62,66,69,76)),((37,45),(61,64,69,76)),((35,42),(59,62,66,73)),((31,43),(59,62,66,69))]
last=21
for b in range(last):
    lo,hi=CH[b%4];t=bar(b);en=.72 if b<2 else 1;br=17<=b<=18            # small breath before the number
    note(BAS,lo[0],t,2.2,62*en);note(PNO,lo[1],t,2.3,50*en)
    if not br:
        pat=[0,2,1,3,2,1,3,2]
        for k in range(8): note(PNO,hi[pat[k]]+(12 if b%8>=4 and k in(3,6) else 0),t+k*BT/2,.55,(56 if k%4==0 else 43)*en+r.integers(-3,4))
    for p in hi[:3]: note(STR,p-12 if p>62 else p,t,2.45,36+min(b,12)*1.4)
    if b>=4: note(STR,(81,81,78,78)[b%4],t,2.45,30)
    if b>=2 and not br:
        for k in range(4): note(DRM,36,t+k*BT,.1,66 if k%2==0 else 50)
        for k in range(8): note(DRM,82 if k%2 else 42,t+k*BT/2,.05,(34 if k%2 else 20)+r.integers(-4,4))
        for k in(1,3): note(DRM,37,t+k*BT,.1,34)
    if b>=5 and not br:
        for k,q in((1.5,hi[3]),(3,hi[2]),(3.5,hi[1])): note(PIZ,q+12,t+k*BT,.2,46)
t=bar(last)
for i,p in enumerate((38,45,57,62,66,69,74,81)): note(PNO,p,t+i*.045,6,58-i*2)
for p in(50,57,62,66,69): note(STR,p,t,5.6,50)
note(BAS,38,t,5,64);t2=bar(last+1)
for i,p in enumerate((78,81,86)): note(PNO,p,t2+i*.3,4,38)
ev.sort(key=lambda e:(e[0],e[1]))
def stem(chs,name,vol):
    m=mido.MidiFile(ticks_per_beat=480);tk=mido.MidiTrack();m.tracks.append(tk);tk.append(mido.MetaMessage('set_tempo',tempo=500000))
    for c,p in((PNO,0),(STR,48),(PIZ,45),(MAR,12),(BAS,32)): tk.append(mido.Message('program_change',channel=c,program=p))
    lt=0
    for t,on,c,p,v in ev:
        if c not in chs: continue
        n=round(t*960);tk.append(mido.Message('note_on' if on else 'note_off',channel=c,note=int(p),velocity=int(min(127,v)) if on else 0,time=n-lt));lt=n
    m.save('/tmp/st.mid');subprocess.run(['fluidsynth','-ni','-q','-g','.7','-r',str(SR),'-R','0','-C','0','-F','/tmp/st.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2','/tmp/st.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','/tmp/st.wav','-f','f32le','-ac','2','-ar',str(SR),'-']),np.float32).reshape(-1,2);o=np.zeros((N,2));k=min(N,len(a));o[:k]=a[:k];return o*vol
hall=lambda s,l:(r.standard_normal((int(s*SR),2))*np.exp(-np.arange(int(s*SR))/SR*6.9/s)[:,None])*l
IR=hall(2.6,1);IR=sosfilt(butter(2,[180,6500],'band',fs=SR,output='sos'),IR,axis=0);IR/=np.sqrt((IR**2).sum(0))
rev=lambda a:np.stack([fftconvolve(a[:,c],IR[:,c])[:len(a)] for c in(0,1)],1)
dry=stem([PNO],'p',1.0);st=stem([STR],'s',.75);pz=stem([PIZ],'z',.8);bs=stem([BAS],'b',.9);dr=stem([DRM],'d',.55)
mus=dry+st+pz+bs+dr+rev(dry*.30+st*.35+pz*.40+dr*.10)
g=np.ones(N);i=int(cut*SR);j=int(s0*SR);g[i:i+2400]*=np.linspace(1,0,2400);g[i+2400:j]=0;mus*=g[:,None]
# --- sound design
fx=np.zeros((N+SR*4,2))
def put(t,s,v=1.,pan=0.):
    k=int(t*SR);fx[k:k+len(s),0]+=s*v*(1-max(0,pan));fx[k:k+len(s),1]+=s*v*(1+min(0,pan))
tm=lambda d:np.arange(int(d*SR))/SR
bp=lambda s,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),s)
def click(f,d=.09,n=.4): k=tm(d);return(np.sin(6.283*f*k)*np.exp(-k*70)+n*bp(r.standard_normal(len(k)),1500,7000)*np.exp(-k*160))
def air(d,a=300,b=3000): k=tm(d);return bp(r.standard_normal(len(k)),a,b)*np.sin(np.pi*k/d)**2
def paper(): k=tm(.2);return bp(r.standard_normal(len(k)),1800,9000)*np.exp(-k*24)*(1+.7*np.sin(k*330))
def coin(f): k=tm(.4);return sum(np.sin(6.283*f*m*k)*np.exp(-k*(16+7*i))/(i+1) for i,m in enumerate((1,1.51,2.37,3.1)))
k=tm(.9);put(cut,np.sin(6.283*(38*k+30*(1-np.exp(-k*18))/18))*np.exp(-k*6),.55);put(cut-.005,click(900),.3)
k=tm(cut);hum=.012*(np.sin(6.283*50*k)+.5*np.sin(6.283*100*k)+.25*np.sin(6.283*150*k))*np.minimum(1,k*3);put(0,hum)
for i in range(20): put(s0+.02+2.5*(i/20)**.85+.42,paper(),.13+.005*i,r.uniform(-.4,.4))
put(SC[1]-.1,air(1.6,200,1800),.16)
L=w(1,4)-.22;put(L-.15,air(.9,250,2500),.2);put(L+1.0,click(420),.16);put(L+1.25,click(620),.1)
for i in range(14): put(SC[2]+.35+i*.15+.62,click(330+14*(i%7),.1,.7),.13,(i%7-3)/6)
for j in(6,7): put(w(2,j)-.5,air(.8),.13)
put(SC[3]-.2,air(.7,200,1500),.12)
for j in(4,5,6,7): put(w(3,j)-.1,click(520),.06)
put(SC[4]+.6,sum(np.sin(6.283*f*tm(1.2))*np.exp(-tm(1.2)*4) for f in(880,1318.5)),.03)
a=w(5,3)-.55;b=w(5,5)-.55
for i in range(24): put(a+i*.028+.2,coin(2100+i*28+r.integers(-40,40)),.03,.25)
for s in range(6):
    for q in range(4): put(b+s*.13+q*.045+.2,coin(1900+s*120+q*30),.026,-.3)
for i in range(4): put(w(6,6+i)-.05,sum(np.sin(6.283*f*tm(1.))*np.exp(-tm(1.)*6) for f in((587.3,740,880,1174.7)[i],)),.07,(.4,-.4)[i%2])
k=tm(2.4);put(SC[7]+.45,bp(r.standard_normal(len(k)),60,260)*np.sin(np.pi*k/2.4)**2,.5)
put(SC[8]-.4,air(.7,250,2600),.2);put(SC[9]-.1,air(.9,250,2600),.18)
for j in range(5,16): put(w(8,j)-.08,click(700,.05,.3),.06)
fx=fx[:N];fx=fx+rev(fx)*.22
# --- voice chain + ducking
subprocess.run(['ffmpeg','-v','error','-y','-i','voice_raw.wav','-af','highpass=f=75,equalizer=f=220:t=q:w=1.1:g=-1.5,equalizer=f=3400:t=q:w=1:g=2,deesser=i=.25,acompressor=threshold=-21dB:ratio=3:attack=6:release=110:makeup=2','-ar',str(SR),'/tmp/v.wav'],check=True)
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','/tmp/v.wav','-f','f32le','-ac','1','-']),np.float32)[:N];v=np.pad(v,(0,N-len(v)));v=v/np.abs(v).max()*.8
v2=np.stack([v,v],1);v2=v2+rev(v2)*.035
e=np.abs(v);n=int(.25*SR);e=fftconvolve(e,np.hanning(n)/np.hanning(n).sum(),'same');duck=1-.55*np.clip(e*9,0,1)
rms=lambda a:np.sqrt((a[int(8*SR):int(50*SR)]**2).mean());mus*=rms(v2)*10**(-12.5/20)/rms(mus*duck[:,None])
fade=np.minimum(1,(D-np.arange(N)/SR)/1.6)[:,None]
mix=(mus*duck[:,None]+fx*.9)*fade+v2
pcm=(mix/np.abs(mix).max()*.95*32767).astype(np.int16)
with wave.open('/tmp/mx.wav','w') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes(pcm.tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mx.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar',str(SR),'mix.wav'],check=True)
print('voice/music dB in speech',20*np.log10(rms(v2)/rms(mus*duck[:,None])))
