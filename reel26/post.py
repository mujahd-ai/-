# post: glow around the subject, bloom, dust, grade, grain.  python3 post.py <exr dir> <out dir> [frames..]
import sys,os,json,numpy as np,cv2,OpenEXR,glob
cv2.setNumThreads(1);W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def aces(x): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
NZ=[cv2.resize(np.random.default_rng(s).random(sh).astype('f4'),(W*2,H*2),interpolation=cv2.INTER_CUBIC) for s,sh in((5,(12,8)),(9,(34,20)))]
def grade(p,f):
    F_=OpenEXR.File(p,separate_channels=True).channels();img=np.stack([next(v for k,v in F_.items() if k.split('.')[-1]==c).pixels for c in 'RGB'],-1).astype('f4')
    d=json.load(open(p[:-4]+'.json'));img=np.maximum(cv2.resize(np.clip(img,0,60),(W,H),interpolation=cv2.INTER_LANCZOS4),0);s=d['t'];u,v,cz=d['uv'];cx,cy=u*W,v*H;col=np.array(d['col'],'f4');r=np.hypot(xx-cx,yy-cy)/H;ox=int(s*22)%W
    sm=.35+.9*(NZ[0][300:300+H,ox:ox+W]*.6+NZ[1][200:200+H,W-ox:2*W-ox]*.4);gl=np.exp(-(r/.34)**2);sun=d.get('sun');k=d['haze']
    if not sun: img=img+(gl*sm*.050*k)[...,None]*(col*.45+np.array([.10,.17,.32],'f4')*.9)
    lum=img.max(-1);b=np.maximum(img-.35,0)*np.minimum(1,6/np.maximum(lum,1e-3))[...,None];q=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA);bl=cv2.GaussianBlur(q,(0,0),3)*.42+cv2.GaussianBlur(q,(0,0),12)*.30+cv2.GaussianBlur(q,(0,0),44)*.34;img=img+cv2.resize(bl,(W,H))*.62
    if sun and cz>0:
        vis=1. if (0<cx<W and 0<cy<H and lum[int(cy),int(cx)]>8) else .0;vis=max(vis,d.get('v',0));img+= vis*((np.exp(-r*9)*1.1+np.exp(-r*3)*.20+np.exp(-((yy-cy)/14)**2-np.abs(xx-cx)/420)*.35))[...,None]*np.array([1,.74,.46],'f4')
    g=np.random.default_rng(3);P=g.random((110,5));lay=np.zeros((H//2,W//2),'f4')
    for a_,b_,c_,e_,h_ in P: x=((a_+s*(.015+.04*c_)*(1 if e_>.5 else -1))%1)*W/2;y=((b_-s*(.012+.035*e_))%1)*H/2;cv2.circle(lay,(int(x*8),int(y*8)),int((.4+1.5*c_**3)*8),float((.2+.7*h_)*(.55+.45*np.sin(s*3+9*a_))),-1,cv2.LINE_AA,3)
    if not sun: img+=(cv2.resize(cv2.GaussianBlur(lay,(0,0),.8),(W,H))*.16*(.2+gl)*k)[...,None]*(col*.6+.25)
    out=aces(img*1.15);v_=1-.42*(((xx/W-.5)**2)*1.2+((yy/H-.5)**2))[...,None]*1.6;out=np.clip(out*v_,0,1)**(1/2.2);l=out.mean(-1,keepdims=True);out=out+np.array([-.006,.002,.014],'f4')*(1-l)**3
    out+=(cv2.GaussianBlur(np.random.default_rng(f).standard_normal((H,W)).astype('f4'),(0,0),.7)*.013*(1-.5*l[...,0]))[...,None];return (np.clip(out,0,1)*255+.5).astype('u1')[...,::-1]
if __name__=='__main__':
    D,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);F=[int(x) for x in sys.argv[3:]] or [int(os.path.basename(p)[:4]) for p in sorted(glob.glob(D+'/????.exr'))];k,n=map(int,os.environ.get('PART','0,1').split(','))
    for f in F[k::n]: cv2.imwrite(f'{O}/{f:04d}.jpg',grade(f'{D}/{f:04d}.exr',f),[cv2.IMWRITE_JPEG_QUALITY,97])
