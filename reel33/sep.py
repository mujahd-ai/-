# MDX-net vocal separation (Voc_FT: n_fft 7680, dim_f 3072, dim_t 256, hop 1024)
import numpy as np,onnxruntime as ort,scipy.signal as S,subprocess
sr=44100;N=7680;H=1024;F=3072;T=256;comp=1.021
x=np.frombuffer(subprocess.run('ffmpeg -v error -i a.m4a -f f32le -ac 2 -ar 44100 -'.split(),capture_output=True).stdout,np.float32).reshape(-1,2).T
so=ort.SessionOptions();so.intra_op_num_threads=4;s=ort.InferenceSession('voc.onnx',so);print([i.shape for i in s.get_inputs()])
w=S.get_window('hann',N);chunk=H*(T-1);tr=N//2;gen=chunk-2*tr;n=x.shape[1]
def stft(c): p=np.pad(c,((0,0),(N//2,N//2)),'reflect');I=np.arange(T)[:,None]*H+np.arange(N)[None];return np.fft.rfft(p[:,I]*w,axis=-1).transpose(0,2,1)
def ist(X):
    f=np.fft.irfft(X.transpose(0,2,1),N,axis=-1)*w;L=N+H*(T-1);o=np.zeros((2,L));d=np.zeros(L)
    for k in range(T): o[:,k*H:k*H+N]+=f[:,k];d[k*H:k*H+N]+=w*w
    return (o/np.maximum(d,1e-8))[:,N//2:N//2+chunk]
out=np.zeros((2,n+4*chunk));W=np.zeros(n+4*chunk);px=np.pad(x,((0,0),(tr,4*chunk)));hw=np.hanning(gen+2)[1:-1];st=gen//2
import time;t0=time.time();px=np.pad(x,((0,0),(tr+st,4*chunk)))
for a in range(0,n+st,st):
    c=px[:,a:a+chunk];X=stft(c)[:,:F];X[:,:3]=0;I=np.stack([X[0].real,X[0].imag,X[1].real,X[1].imag])[None].astype('f')
    Y=(s.run(None,{s.get_inputs()[0].name:I})[0]-s.run(None,{s.get_inputs()[0].name:-I})[0])[0]/2;Z=np.zeros((2,N//2+1,T),complex);Z[0,:F]=Y[0]+1j*Y[1];Z[1,:F]=Y[2]+1j*Y[3];y=ist(Z)[:,tr:-tr]
    out[:,a:a+gen]+=y*hw;W[a:a+gen]+=hw
v=(out/np.maximum(W,1e-6))[:,st:st+n]*comp;print('s',time.time()-t0,np.sqrt((v**2).mean()),np.sqrt((x**2).mean()),np.sqrt(((x-v)**2).mean()))
import scipy.io.wavfile as wf;wf.write('voc.wav',sr,v.T.astype('f'));wf.write('rest.wav',sr,(x-v).T.astype('f'))
