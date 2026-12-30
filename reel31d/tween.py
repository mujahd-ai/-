# fills the frames between the rendered ones by optical flow, never across a cut.  PART=k,n python3 tween.py plates
import sys,os,cv2,numpy as np
sys.argv=['x','x','t=0']+sys.argv[1:];from timing import *
import math
cv2.setNumThreads(1);P=sys.argv[3];k,n=map(int,os.environ.get('PART','0,1').split(','));STEP=3
def bounds(f): _,a,b=shot(f/30);return math.ceil(a*30-1e-6),min(FR,math.ceil(b*30-1e-6))-1
def key(f): a,z=bounds(f);return shot(f/30)[0]=='candle' or (f-a)%STEP==0 or f>=z
X,Y=np.meshgrid(np.arange(1080,dtype='f4'),np.arange(1920,dtype='f4'));I=[]
f=0
while f<FR:
    if not key(f):
        a=f-1
        while not key(f): f+=1
        I.append((a,f))
    else: f+=1
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(2)
for a,b in I[k::n]:
    if all(os.path.exists(f'{P}/{g:04d}.jpg') for g in range(a+1,b)): continue
    A,B=[cv2.imread(f'{P}/{g:04d}.jpg') for g in(a,b)];s=lambda x:cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(540,960),interpolation=cv2.INTER_AREA);ga,gb=s(A),s(B);up=lambda F:cv2.resize(F,(1080,1920))*2;fw,bw=up(D.calc(ga,gb,None)),up(D.calc(gb,ga,None))
    for g in range(a+1,b):
        q=(g-a)/(b-a);u=cv2.remap(A,X+(-(1-q)*q*fw+q*q*bw)[...,0],Y+(-(1-q)*q*fw+q*q*bw)[...,1],1,borderMode=cv2.BORDER_REPLICATE).astype('f4');G=(1-q)**2*fw-q*(1-q)*bw;v=cv2.remap(B,X+G[...,0],Y+G[...,1],1,borderMode=cv2.BORDER_REPLICATE).astype('f4');cv2.imwrite(f'{P}/{g:04d}.jpg',(u*(1-q)+v*q+.5).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,97])
