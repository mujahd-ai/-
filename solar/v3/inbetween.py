"""Fill single missing frames on the slow camera shots by bidirectional optical flow."""
import cv2,numpy as np,os,json,sys
d=sys.argv[1] if len(sys.argv)>1 else 'frames';T=json.load(open('timing.json'));cuts={round(s*T['fps']) for s in T['scenes']}|{93}
p=lambda n:f'{d}/{n:05d}.jpg';R=[(0,230),(306,1206),(1425,1627)];k=0
F=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
for a,b in R:
    for n in range(a,b):
        if os.path.exists(p(n)): continue
        A=p(n-1) if n>a and n not in cuts and os.path.exists(p(n-1)) else None;B=p(n+1) if n+1<b and n+1 not in cuts and os.path.exists(p(n+1)) else None
        if not(A or B): print('MISSING',n);continue
        if not(A and B): im=cv2.imread(A or B)
        else:
            x,y=cv2.imread(A),cv2.imread(B);g,h=(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY) for i in(x,y));H,W=g.shape;gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
            f,q=F.calc(g,h,None),F.calc(h,g,None);wp=lambda i,v:cv2.remap(i,gx-v[...,0]/2,gy-v[...,1]/2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            im=cv2.addWeighted(wp(x,f),.5,wp(y,q),.5,0)
        cv2.imwrite(p(n),im,[cv2.IMWRITE_JPEG_QUALITY,96]);k+=1
print('filled',k)
