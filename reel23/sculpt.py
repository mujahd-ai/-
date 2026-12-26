# sculpts the cast as smooth signed-distance solids -> meshes with skin weights (models.js). No downloaded models.
import numpy as np, json, base64
from skimage.measure import marching_cubes
from concurrent.futures import ProcessPoolExecutor
V=lambda *a: np.array(a,float)
def rc(p,a,b,r1,r2,sx=1.,sz=1.):   # tapered capsule, optionally squashed in x / z around its axis
    a=V(*a);b=V(*b); q=p.copy(); m=(a+b)/2
    q[:,0]=(q[:,0]-m[0])/sx+m[0]; q[:,2]=(q[:,2]-m[2])/sz+m[2]
    if sx!=1: a=a.copy();b=b.copy();a[0]=(a[0]-m[0])/sx+m[0];b[0]=(b[0]-m[0])/sx+m[0]
    if sz!=1: a=a.copy();b=b.copy();a[2]=(a[2]-m[2])/sz+m[2];b[2]=(b[2]-m[2])/sz+m[2]
    d=b-a; L=(d@d)+1e-9; t=np.clip(((q-a)@d)/L,0,1); return (np.linalg.norm(q-a-t[:,None]*d,axis=1)-(r1+(r2-r1)*t))*min(sx,sz,1)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def field(prims,p,k):
    d=None; ds=[]
    for pr in prims:
        x=rc(p,*pr[1:3],*pr[3:5],*(pr[5:7] if len(pr)>5 else ())); ds.append(x); d=x if d is None else smin(d,x,k)
    return d,ds
def mesh(prims,h,k,post=None,skin=None):
    P=np.array([[*q[1]] for q in prims]+[[*q[2]] for q in prims]); R=max(max(q[3],q[4]) for q in prims)*1.25+.06
    lo=P.min(0)-R; hi=P.max(0)+R; ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)]; sh=tuple(map(len,ax))
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    f=np.empty(len(G))
    for i in range(0,len(G),400000):
        g=G[i:i+400000]; d,_=field(prims,g,k); f[i:i+400000]=post(g,d) if post else d
    v,fa,n,_=marching_cubes(f.reshape(sh),0,spacing=(h,h,h)); v+=lo
    sp=skin or prims; _,ds=field(sp,v,.02); D=np.stack(ds,1); W=1/(np.maximum(D,0)+.012)**4
    bones=sorted({q[0] for q in sp}); B=np.stack([np.max(W[:,[i for i,q in enumerate(sp) if q[0]==b]],1) for b in bones],1)
    o=np.argsort(-B,1)[:,:4]
    if o.shape[1]<4: o=np.pad(o,((0,0),(0,4-o.shape[1])))
    w=np.take_along_axis(B,o,1); 
    for c in range(len(bones),4): w[:,c]=0
    w/=w.sum(1,keepdims=True)
    return dict(v=v.astype('f4'),n=(-n).astype('f4'),i=fa.astype('u4'),si=np.array(bones)[o].astype('u2'),sw=w.astype('f4'))
# ---------- human: 0 hips 1 spine 2 chest 3 neck 4 head | L: 5 up 6 fore 7 hand | R: 8 9 10 | L leg 11 12 13 | R leg 14 15 16
HJ=[(0,.98,0),(0,1.12,0),(0,1.32,0),(0,1.54,0),(0,1.63,.01),(.2,1.47,0),(.345,1.22,0),(.475,.995,0),(-.2,1.47,0),(-.345,1.22,0),(-.475,.995,0),(.1,.95,0),(.11,.51,.02),(.115,.09,-.01),(-.1,.95,0),(-.11,.51,.02),(-.115,.09,-.01)]
HP=[-1,0,1,2,3,2,5,6,2,8,9,0,11,12,0,14,15]
def both(b,db,a,c,*r): return [(b,a,c,*r),(b+db,(-a[0],a[1],a[2]),(-c[0],c[1],c[2]),*r)]
def folds(n,amp,ph=0,y0=9): 
    def f(p,d): a=np.arctan2(p[:,0],p[:,2]); return d+amp*np.sin(a*n+p[:,1]*5+ph+1.5*np.sin(p[:,1]*7))*np.clip((y0-p[:,1])*2,0,1)
    return f
torso=[(0,(0,1.0,0),(0,1.1,0),.165,.15,1.05,.78),(1,(0,1.1,0),(0,1.24,0),.15,.17,1.08,.78),(2,(0,1.3,.005),(0,1.42,0),.185,.17,1.18,.8),(2,(-.17,1.46,0),(.17,1.46,0),.085,.085),(3,(0,1.48,0),(0,1.6,.01),.08,.07)]
uparm=both(5,3,(.2,1.47,0),(.335,1.24,0),.078,.058); fore=both(6,3,(.345,1.22,0),(.465,1.015,0),.055,.04)
hand=both(7,3,(.478,.99,.005),(.51,.93,.015),.036,.036,.75,1.15)+both(7,3,(.512,.925,.02),(.53,.88,.03),.03,.022)+both(7,3,(.475,.97,.03),(.487,.93,.06),.016,.014)
legs=both(11,3,(.1,.93,0),(.11,.53,.015),.1,.07)+both(12,3,(.11,.51,.02),(.115,.14,-.01),.066,.045); shins=both(12,3,(.11,.47,.02),(.115,.14,-.012),.074,.056)
boot=both(12,3,(.112,.3,.005),(.115,.12,-.01),.07,.06)+both(13,3,(.115,.075,-.03),(.12,.045,.13),.055,.04,1.0,1.0)
skirtA=[(0,(0,1.0,0),(0,.9,0),.18,.2,1.05,.85)]+both(11,3,(.07,.9,0),(.1,.62,.01),.14,.15)
robeA=[(0,(0,1.0,0),(0,.85,0),.18,.2,1.02,.85)]+both(11,3,(.05,.85,0),(.07,.5,.01),.17,.17)+both(12,3,(.07,.5,.01),(.075,.2,0),.17,.185)
cut=lambda y: (lambda p,d: np.maximum(d,y-p[:,1]))
def chain(*fs):
    def f(p,d):
        for g in fs: d=g(p,d)
        return d
    return f
headp=[(4,(0,1.72,.02),(0,1.76,.0),.092,.1,.88,1.0),(4,(0,1.655,.05),(0,1.69,.045),.055,.07,.85,1.)]
helm=[(4,(0,1.76,0),(0,1.8,-.005),.122,.115,.92,1.05),(4,(0,1.84,-.005),(0,1.95,-.01),.08,.012)]
avent=[(4,(0,1.75,-.012),(0,1.655,-.008),.118,.108,.93,1.04),(3,(0,1.61,-.005),(0,1.525,-.005),.098,.145,1.3,.9)]
facecut=lambda p,d: np.maximum(d,-np.maximum(np.maximum(np.abs(p[:,0])-.062,np.abs(p[:,1]-1.715)-.05),.03-p[:,2]))
sword=None
H={'warrior':{
 'mail':(torso[:4]+uparm+skirtA,.0155,.05,chain(folds(11,.007,0,1.0),cut(.56))),
 'trouser':(legs,.018,.03,None),'boot':(boot,.0145,.035,None),'glove':(fore+hand,.0125,.022,None),
 'bracer':(both(6,3,(.36,1.19,0),(.45,1.04,0),.066,.052),.013,.01,None),
 'belt':([(0,(0,1.035,0),(0,1.06,0),.196,.192,1.08,.86)],.013,.01,lambda p,d:np.maximum(d,np.abs(p[:,1]-1.045)-.032)),
 'helm':(helm+[(4,(0,1.78,.118),(0,1.76,.122),.012,.012)],.0115,.018,cut(1.752) ),
 'nasal':([(4,(0,1.8,.121),(0,1.692,.138),.012,.014),(4,(0,1.768,0),(0,1.772,0),.134,.134,.92,1.05)],.0085,.008,lambda p,d:np.maximum(d,np.minimum(np.abs(p[:,1]-1.768)-.019,np.maximum(np.abs(p[:,0])-.014,.1-p[:,2])))),
 'avent':(avent,.0125,.035,chain(facecut,folds(13,.004,0,1.62))),
 'face':(headp,.013,.04,None),
 'pauld':(both(5,3,(.2,1.475,0),(.262,1.37,0),.094,.074),.014,.02,None)},
'comp':{
 'robe':(torso+uparm+robeA,.0165,.06,chain(folds(9,.011,0,1.05),cut(.14),lambda p,d:np.maximum(d,p[:,1]-1.555))),
 'sleeve':(both(6,3,(.335,1.24,0),(.455,1.03,0),.066,.08),.0145,.02,lambda p,d:d+.005*np.sin(p[:,1]*70)),
 'boot':(boot,.016,.035,None),'skin':(headp+hand+[(4,(0,1.715,.105),(0,1.69,.125),.012,.018)],.0125,.03,None),
 'beard':([(4,(0,1.665,.066),(0,1.575,.095),.078,.036,.95,1.),(4,(0,1.7,.02),(0,1.665,.03),.098,.09,.9,.95)],.0125,.03,lambda p,d:np.maximum(d,p[:,1]-1.695)+.004*np.sin(p[:,0]*160)),
 'belt':([(0,(0,1.03,0),(0,1.08,0),.212,.206,1.06,.86)],.013,.01,lambda p,d:np.maximum(d,np.abs(p[:,1]-1.055)-.045)+.004*np.sin(p[:,1]*150)),
 'turban':([(4,(0,1.785,.01),(0,1.83,-.015),.125,.115,1.,1.12),(4,(0,1.76,-.11),(0,1.5,-.15),.045,.05,1.2,.6)],.0125,.03,lambda p,d:np.maximum(d+.007*np.sin(p[:,1]*90+p[:,0]*38+3*np.abs(p[:,2])),-(1e9 if 0 else 1)))}}
# ---------- horse: 0 body 1 neck 2 neck2 3 head | FL 4 5 6 FR 7 8 9 | HL 10 11 12 13 HR 14 15 16 17
KJ=[(0,1.25,0),(0,1.33,.5),(0,1.62,.78),(0,1.93,1.0),(.15,1.02,.46),(.15,.5,.46),(.15,.16,.44),(-.15,1.02,.46),(-.15,.5,.46),(-.15,.16,.44),(.14,1.2,-.5),(.16,.93,-.38),(.15,.56,-.7),(.15,.17,-.63),(-.14,1.2,-.5),(-.16,.93,-.38),(-.15,.56,-.7),(-.15,.17,-.63)]
KP=[-1,0,1,2,0,4,5,0,7,8,0,10,11,12,0,14,15,16]
hbody=[(0,(0,1.2,.38),(0,1.225,-.3),.3,.285,.86,1.),(0,(0,1.12,.5),(0,1.2,.45),.235,.26,.9,1.),(0,(0,1.3,-.42),(0,1.24,-.58),.265,.24,.98,1.),(0,(0,1.45,.36),(0,1.4,.05),.1,.12)]
hbody+=both(0,0,(.13,1.3,.4),(.15,1.03,.5),.15,.12)+both(0,0,(.12,1.27,-.52),(.14,1.1,-.52),.2,.17)
hneck=[(1,(0,1.32,.52),(0,1.6,.76),.215,.155,.68,1.),(2,(0,1.6,.76),(0,1.9,.98),.155,.112,.68,1.),(2,(0,1.72,.74),(0,1.97,.93),.05,.045,.8,1.)]
hhead=[(3,(0,1.92,1.02),(0,1.72,1.18),.118,.094,.78,1.),(3,(0,1.72,1.18),(0,1.55,1.31),.085,.062,.82,1.),(3,(0,1.8,1.04),(0,1.72,1.1),.1,.07,.62,1.),(3,(0,1.535,1.325),(0,1.52,1.315),.066,.06,.95,1.)]+both(3,0,(.052,2.0,.965),(.07,2.13,.985),.03,.006)+both(3,0,(.075,1.87,1.09),(.078,1.86,1.1),.024,.022)
def hleg(s): 
    b=0 if s>0 else 3; c=0 if s>0 else 4; X=lambda q:(s*q[0],q[1],q[2])
    return [(4+b,X((.15,1.03,.47)),X((.15,.8,.44)),.125,.08,.85,1.),(4+b,X((.15,.8,.44)),X((.15,.52,.46)),.08,.054),(5+b,X((.15,.51,.465)),X((.15,.46,.46)),.06,.052),(5+b,X((.15,.46,.455)),X((.15,.19,.44)),.043,.036),(5+b,X((.15,.17,.435)),X((.15,.155,.435)),.047,.046),(6+b,X((.15,.15,.44)),X((.15,.08,.49)),.04,.044),
     (10+c,X((.13,1.18,-.48)),X((.15,.95,-.42)),.2,.155,.75,1.),(11+c,X((.15,.93,-.42)),X((.15,.6,-.66)),.13,.058,.85,1.),(12+c,X((.15,.57,-.7)),X((.15,.5,-.69)),.062,.05),(12+c,X((.15,.5,-.69)),X((.15,.2,-.64)),.047,.039),(12+c,X((.15,.18,-.64)),X((.15,.165,-.64)),.05,.048),(13+c,X((.15,.15,-.63)),X((.15,.08,-.58)),.042,.046)]
hoof=[(6,(.15,.055,.5),(.15,.03,.515),.05,.064),(9,(-.15,.055,.5),(-.15,.03,.515),.05,.064),(13,(.15,.055,-.57),(.15,.03,-.555),.052,.066),(17,(-.15,.055,-.57),(-.15,.03,-.555),.052,.066)]
hall=hbody+hneck+hhead+hleg(1)+hleg(-1)
off=lambda o,reg:(lambda p,d:np.maximum(np.abs(d-o)-.009,reg(p)))
def slab(a,n,w): a=V(*a);n=V(*n);n=n/np.linalg.norm(n); return lambda p:np.abs((p-a)@n)-w
mx=lambda *f:(lambda p:np.maximum.reduce([g(p) for g in f])); mn=lambda *f:(lambda p:np.minimum.reduce([g(p) for g in f]))
H['horse']={'coat':(hall,.0155,.075,None),'hoof':(hoof,.014,.02,cut(.0)),
 'cloth':(hbody,.0165,.075,off(.02,mx(lambda p:np.abs(p[:,2]-.02)-.34,lambda p:1.02+.06*np.abs(np.sin(p[:,2]*30))-p[:,1]))),
 'strap':(hbody+hneck,.013,.075,off(.012,mn(mx(slab((0,1.2,.62),(0,1,.35),.026),lambda p:.2-p[:,2]),mx(slab((0,1.2,-.55),(0,1,-.25),.024),lambda p:p[:,2]+.2),mx(slab((0,1.2,.3),(0,0,1),.028),lambda p:p[:,1]-1.3)))),
 'bridle':(hhead[:4],.0095,.05,off(.009,mn(slab((0,1.6,1.27),(0,-.8,.62),.012),slab((0,1.86,1.07),(0,-.75,.62),.012),mx(slab((0,1.8,1.03),(0,.62,.78),.011),lambda p:1.55-p[:,1])))),
 'saddle':([(0,(0,1.53,.16),(0,1.54,-.16),.1,.12,1.6,1.),(0,(0,1.6,.23),(0,1.66,.25),.06,.045,1.3,1.),(0,(-.08,1.62,-.24),(.08,1.62,-.24),.06,.06)],.014,.06,None)}
for c in ('warrior','comp'):   # light versions for the armies
    H[c+'Lo']={m:(pr,(.044 if m not in('nasal','face','beard','belt','skin','turban') else .027),k,(post if m in('robe','mail','helm','beard','belt','avent') else None)) for m,(pr,h,k,post) in H[c].items() if m not in('nasal','trouser' if c=='comp' else '-','bracer','pauld')}
JOBS=[(c,m) for c in H for m in H[c]]
def job(n):
    c,m=JOBS[n]; pr,h,k,post=H[c][m]; return c,m,mesh(pr,h,k,post)
if __name__=='__main__':
    import multiprocessing as mp
    out={c:{} for c in H}; b64=lambda a: base64.b64encode(a.tobytes()).decode()
    with mp.get_context('fork').Pool(4) as ex:
        for c,m,r in ex.imap_unordered(job,range(len(JOBS))):
            nv=len(r['v']); q=np.round(r['v']*16000).clip(-32767,32767).astype('i2'); nn=np.linalg.norm(r['n'],axis=1,keepdims=True)
            ce=(r['v'].max(0)+r['v'].min(0))/2; q=np.round((r['v']-ce)*20000).clip(-32767,32767).astype('i2')
            out[c][m]=dict(c=ce.tolist(),v=b64(q),n=b64(np.round(r['n']/np.maximum(nn,1e-6)*127).astype('i1')),i=b64(r['i']),si=b64(r['si'].astype('u1')),sw=b64(np.round(r['sw']*255).astype('u1'))); print(c,m,nv,len(r['i']))
    J=dict(human=dict(j=HJ,p=HP),horse=dict(j=KJ,p=KP)); open('models.js','w').write('export const MODELS='+json.dumps(out)+';export const SKEL='+json.dumps(J)+';')
