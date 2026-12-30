# bloom, tone, grade, grain.  python3 post.py <exr dir> <out dir> [frames..]
import sys,os,numpy as np,cv2,OpenEXR,glob
cv2.setNumThreads(1);W,H=1080,1920;yy,xx=np.mgrid[0:H,0:W].astype('f4')
def tone(x): # soft shoulder that keeps colour
    return np.where(x<.6,x,.6+.4*(1-np.exp(-(x-.6)/.4)))
def grade(p,f):
    F=OpenEXR.File(p).channels();img=F['RGB'].pixels if 'RGB' in F else F['RGBA'].pixels[...,:3];img=np.maximum(cv2.resize(np.clip(img.astype('f4'),0,40),(W,H),interpolation=cv2.INTER_LANCZOS4),0)
    l=img.max(-1);b=np.maximum(img-.85,0)*np.minimum(1,5/np.maximum(l,1e-3))[...,None];q=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA);img=img+cv2.resize(cv2.GaussianBlur(q,(0,0),3)*.35+cv2.GaussianBlur(q,(0,0),12)*.28+cv2.GaussianBlur(q,(0,0),42)*.22,(W,H))
    img=img*1.06;mx=np.maximum(img.max(-1,keepdims=True),1e-4);out=.62*img*tone(mx)/mx+.38*tone(img);g=out.mean(-1,keepdims=True);out=np.clip(g+(out-g)*1.09,0,1)**(1/2.2);out=out+(out-.5)*.10*(1-np.abs(2*out-1));v=1-.20*(((xx/W-.5)**2)*1.3+((yy/H-.5)**2))[...,None]*1.6;out*=v
    s=cv2.GaussianBlur(out,(0,0),1.7);out=out+np.clip(out-s,-.09,.09)*.75;out+=(cv2.GaussianBlur(np.random.default_rng(f).standard_normal((H,W)).astype('f4'),(0,0),.7)*.008)[...,None]
    return (np.clip(out,0,1)*255+.5).astype('u1')[...,::-1]
if __name__=='__main__':
    D,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);F=[int(x) for x in sys.argv[3:]] or [int(os.path.basename(p)[:4]) for p in sorted(glob.glob(D+'/????.exr'))];k,n=map(int,os.environ.get('PART','0,1').split(','))
    for f in F[k::n]: cv2.imwrite(f'{O}/{f:04d}.jpg',grade(f'{D}/{f:04d}.exr',f),[cv2.IMWRITE_JPEG_QUALITY,97])
