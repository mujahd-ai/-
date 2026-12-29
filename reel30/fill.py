# blend the frames between the rendered ones (camera is still there), then a slow push-in done on the picture
import cv2,sys,numpy as np
from timing import *
O=(sys.argv[1] if len(sys.argv)>1 else 'plates')+'/%04d.jpg'
for n,(a,b,st) in enumerate(steps()):
    K=[f for f in range(a,b) if (f-a)%st==0 or f==b-1];B={f:cv2.imread(O%f).astype('f4') for f in K};H,W=B[a].shape[:2]
    for f in range(a,b):
        p=max(k for k in K if k<=f);q=min(k for k in K if k>=f);u=(f-p)/(q-p) if q>p else 0;im=B[p]*(1-u)+B[q]*u
        if n==0: v=(f-a)/(b-a);k=1+.05*v*v*(3-2*v);im=cv2.warpAffine(im,np.array([[k,0,W/2*(1-k)],[0,k,H*.5*(1-k)]],'f4'),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        cv2.imwrite(O%f,np.clip(im,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,97])
print('filled')
