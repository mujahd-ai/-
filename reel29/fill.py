# frames between the rendered ones of the resting shot (only light changes there), with a slow push-in
import cv2,sys,numpy as np
from timing import H0,H1,FR,T
from math import ceil
O='plates/%04d.jpg';B={f:cv2.imread(O%f).astype('f4') for f in range(H0,H1+1,3)};last=ceil(T(32.25)*30-1e-6)-1
for f in range(H0,last+1):
    a=min(H0+(f-H0)//3*3,H1);b=min(a+3,H1);u=(f-a)/3 if b>a else 0;im=B[a]*(1-u)+B[b]*u;v=(f-H0)/(last-H0);k=1+.065*v*v*(3-2*v)*.5+.0325*v*v
    cv2.imwrite(O%f,np.clip(cv2.warpAffine(im,np.array([[k,0,540*(1-k)],[0,k,980*(1-k)]],'f4'),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,97])
print(H0,H1,last)
