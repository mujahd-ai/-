# bloom, tone, grade, grain.  python3 post.py <exr dir> <out dir> [frames..]
import sys,os,numpy as np,cv2,OpenEXR,glob
cv2.setNumThreads(1);W,H=1080,1920;yy,xx=np.mgrid[0:H,0:W].astype('f4')
def tone(x): # soft shoulder that keeps colour
    return np.where(x<.6,x,.6+.4*(1-np.exp(-(x-.6)/.4)))
import json
def load(p):
    c=OpenEXR.File(p).parts[0].channels if hasattr(OpenEXR.File(p),'parts') else OpenEXR.File(p).channels();g=lambda e:next((c[k].pixels for k in c if k.endswith(e)),None);a=g('Combined.R')
    if a is None: k=next(k for k in c if 'Combined' in k or k in('RGB','RGBA'));img=c[k].pixels[...,:3]
    else: img=np.stack([a,g('Combined.G'),g('Combined.B')],-1)
    z=next((c[k].pixels for k in c if 'Depth' in k or k.endswith('.Z')),None);return img.astype('f4'),None if z is None else (z if z.ndim==2 else z[...,0]).astype('f4')
def grade(p,f):
    img,z=load(p);m=p[:-4]+'.json';M=json.load(open(m)) if os.path.exists(m) else {}
    if z is not None and M.get('fog'): # air between the lens and the far ranks
        z=np.minimum(cv2.GaussianBlur(np.minimum(z,90),(0,0),.8),90);k=(1-np.exp(-np.maximum(z-M.get('near',4),0)*M['dens']))[...,None]*M.get('max',.85);img=img*(1-k)+np.array(M['fog'],'f4')*k
    img=np.maximum(cv2.resize(np.clip(img,0,40),(W,H),interpolation=cv2.INTER_LANCZOS4),0)
    l=img.max(-1);b=np.maximum(img-.85,0)*np.minimum(1,5/np.maximum(l,1e-3))[...,None];q=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA);img=img+cv2.resize(cv2.GaussianBlur(q,(0,0),3)*.35+cv2.GaussianBlur(q,(0,0),12)*.28+cv2.GaussianBlur(q,(0,0),42)*.22,(W,H))
    img=img*1.06;mx=np.maximum(img.max(-1,keepdims=True),1e-4);out=.62*img*tone(mx)/mx+.38*tone(img);g=out.mean(-1,keepdims=True);out=np.clip(g+(out-g)*1.10,0,1)**(1/2.2);out=out+(out-.5)*.10*(1-np.abs(2*out-1));v=1-.20*(((xx/W-.5)**2)*1.3+((yy/H-.5)**2))[...,None]*1.6;out*=v
    s=cv2.GaussianBlur(out,(0,0),1.7);out=out+np.clip(out-s,-.09,.09)*.75;out+=(cv2.GaussianBlur(np.random.default_rng(f).standard_normal((H,W)).astype('f4'),(0,0),.7)*.008)[...,None]
    return (np.clip(out,0,1)*255+.5).astype('u1')[...,::-1]
if __name__=='__main__':
    D,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);F=[int(x) for x in sys.argv[3:]] or [int(os.path.basename(p)[:4]) for p in sorted(glob.glob(D+'/????.exr'))];k,n=map(int,os.environ.get('PART','0,1').split(','))
    for f in F[k::n]: cv2.imwrite(f'{O}/{f:04d}.jpg',grade(f'{D}/{f:04d}.exr',f),[cv2.IMWRITE_JPEG_QUALITY,97])
