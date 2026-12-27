# post: depth haze, light shafts, bloom, grain, captions-free plate.  python3 post.py <exr dir> <out dir> [frames..]
import sys,os,json,numpy as np,cv2,OpenEXR,glob
cv2.setNumThreads(1);W,H=1080,1920
def load(p):
    f=OpenEXR.File(p,separate_channels=True);C={}
    for q in f.parts:
        for k,v in q.channels.items(): C[k]=v.pixels
    g=lambda s:next(v for k,v in C.items() if k.endswith(s)).astype('f4')
    return np.stack([g('Combined.R'),g('Combined.G'),g('Combined.B')],-1),g('Depth.V' if any(k.endswith('Depth.V') for k in C) else 'Depth.Z')
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def aces(x): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def grade(p,f):
    img,z=load(p);d=json.load(open(p[:-4]+'.json'));img=cv2.resize(img,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,60);z=cv2.resize(np.minimum(z,400),(W,H),interpolation=cv2.INTER_LINEAR)
    u,v,cz=d['uv'];cx,cy=u*W,v*H;col=np.array(d['col'],'f4');fc=np.array(d['fogc'],'f4')
    r=np.hypot(xx-cx,yy-cy)/H;haze=1-np.exp(-z*d['fog']);glow=np.exp(-r*4.2)*.62+np.exp(-r*12)*1.1+.012
    # slow smoke
    s=d.get('t',f/30);n=np.random.default_rng(5).random((14,9)).astype('f4');N=cv2.resize(np.roll(n,0),(W*2,H*2),interpolation=cv2.INTER_CUBIC);ox=int((s*26)%W);N=N[int(200+60*np.sin(s*.3)):][:H,ox:ox+W];N2=cv2.resize(np.random.default_rng(9).random((44,26)).astype('f4'),(W*2,H*2),interpolation=cv2.INTER_CUBIC)[300:300+H,W-ox:2*W-ox]
    sm=.62+.5*(N*.65+N2*.35);out=img*(1-haze*.40)[...,None]+(haze*glow*sm*d['k']*.30)[...,None]*fc
    # shafts: radial blur of the bright haze seen between the solids
    if d['ray']>0 and cz>0:
        q=4;w,h=W//q,H//q;m=np.clip(haze*glow*(.6+.8*N)*1.2,0,3)*(z>d.get('occ',14))+.9*np.clip(img.max(-1)-.35,0,3)*(z>d.get('occ',14));m=cv2.resize(m.astype('f4'),(w,h),interpolation=cv2.INTER_AREA);X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'));a=np.zeros_like(m);px,py=cx/q,cy/q;ws=0
        for i in range(44): k=1-i/44*.72;g=.965**i;a+=g*cv2.remap(m,px+(X-px)*k,py+(Y-py)*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ws+=g
        a=cv2.GaussianBlur(a/ws,(0,0),2);out+=(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)*.62*d['ray']*d['k'])[...,None]*col
    b=np.clip(out-.75,0,6);q=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA);bl=cv2.GaussianBlur(q,(0,0),6)*.5+cv2.GaussianBlur(q,(0,0),26)*.5;out=out+cv2.resize(bl,(W,H))*.55
    # dust in the air
    g=np.random.default_rng(3);P=g.random((130,5));lay=np.zeros((H//2,W//2),'f4')
    for a_,b_,c_,e_,h_ in P: x=((a_+s*(.02+.05*c_)*(1 if e_>.5 else -1))%1)*W/2;y=((b_-s*(.015+.05*e_))%1)*H/2;cv2.circle(lay,(int(x*8),int(y*8)),int((.5+1.7*c_**3)*8),float((.25+.75*h_)*(.55+.45*np.sin(s*3+9*a_))),-1,cv2.LINE_AA,3)
    out+=(cv2.resize(cv2.GaussianBlur(lay,(0,0),.8),(W,H))*.34*np.clip(glow,0,1.2)*d['k'])[...,None]*col
    out=np.maximum(out,0);out=aces(out*1.05*(out/(out+.055)));l=out.mean(-1,keepdims=True);out=out+(np.array([-.012,.004,.02],'f4')*(1-l)**3);v=1-.36*(((xx/W-.5)**2)*1.5+((yy/H-.5)**2))[...,None]*1.6;out=np.clip(out*v,0,1)**(1/2.2)
    gr=cv2.GaussianBlur(np.random.default_rng(f).standard_normal((H,W)).astype('f4'),(0,0),.7);out+=(gr*.020*(1-.5*l[...,0]))[...,None]
    return (np.clip(out,0,1)*255+.5).astype('u1')[...,::-1]
if __name__=='__main__':
    D,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
    F=[int(x) for x in sys.argv[3:]] or [int(os.path.basename(p)[:4]) for p in sorted(glob.glob(D+'/????.exr'))]
    k,n=map(int,os.environ.get('PART','0,1').split(','))
    for f in F[k::n]: cv2.imwrite(f'{O}/{f:04d}.jpg',grade(f'{D}/{f:04d}.exr',f),[cv2.IMWRITE_JPEG_QUALITY,97])
