# where everybody is at each moment (times are those of the source voice)
def K(t,*k):
    """smooth keys: (time,value),..."""
    T=[a for a,_ in k];i=min(max(int(np.searchsorted(T,t,'right'))-1,0),len(k)-1)
    if t<=T[0]: return k[0][1]
    if i>=len(k)-1: return k[-1][1]
    (a,x),(b,y)=k[i],k[i+1];q=io(cl((t-a)/(b-a)));return x+(y-x)*q if not isinstance(x,tuple) else tuple(u+(v-u)*q for u,v in zip(x,y))
g_=np.random.default_rng(3)
# --- lines
NB,NF,NR=6,14,24
def block(nf,nr,sy,sx,gap):
    b,f,r=[a.ravel() for a in np.meshgrid(np.arange(NB),np.arange(nf),np.arange(nr),indexing='ij')];return b,(f-(nf-1)/2)*sy,r*sx,(b-(NB-1)/2)
Rb,Rf,Rd,Rc=block(NF,NR,.29,.37,0);NRo=len(Rb);Ry0=Rc*(NF*.29+.45)+Rf+g_.normal(0,.035,NRo);Rx0=Rd+g_.normal(0,.04,NRo);Rn=g_.normal(0,1,(NRo,2));Rp=g_.uniform(0,1,NRo)
Mb,Mf,Md,Mc=block(NF,8,.29,.40,0);NMu=len(Mb);Mx0=Md+g_.normal(0,.04,NMu);Mn=g_.normal(0,1,(NMu,2));Mp=g_.uniform(0,1,NMu);Mf=Mf+g_.normal(0,.035,NMu)
GAPR=lambda t:K(t,(-1.5,9.),(1.5,.75),(18.6,.75),(20.6,9),(46.6,17),(51.5,10),(59.4,6.5),(61.8,6.5),(63.0,.8),(64.2,.8),(65.6,6.),(65.75,5.5),(67.4,.8),(77.6,.8),(79.6,3.5),(81.5,.75),(86.0,.8),(87.3,5.5),(89.8,6.5),(102.6,6.5),(104.2,.9),(105.1,.9),(105.3,7),(131,7),(135.5,1.4),(150,1.2))
CEN=lambda t:K(t,(-1.5,-1.6),(1.6,-.3),(18.6,0),(20.6,-1.),(61.8,-.6),(63,.3),(65.6,-1),(67.4,0),(77.4,.2),(79.6,-2.6),(81.5,-.4),(86,-.2),(87.3,-1.5),(105,-.6),(105.3,-1.5),(131,-1.5),(135.5,-.4),(150,-.4))
NO=lambda t:K(t,(0,0),(1.9,0),(3.6,4.6),(6.5,4.2),(18.6,4.2),(20.4,0),(68,0),(69.6,4.6),(71.4,4.2),(76.5,3.6),(77.9,0),(81.6,0),(83.3,6.2),(84.8,5.),(86.4,0),(150,0))
SO=lambda t:K(t,(0,0),(3.3,.4),(6.4,7.2),(12.4,7.6),(13.6,7.),(18.6,6.8),(20.4,0),(67.8,0),(69.7,7.),(71.2,7.4),(73.3,6.),(75.2,0),(82,0),(83.3,1.5),(86.0,0),(150,0))
def bulge(y,t): return NO(t)*np.exp(-((y-7.8)/3.0)**2)+SO(t)*np.exp(-((y+7.2)/3.1)**2)
def romans(t,fall=True):
    y=Ry0.copy();F=CEN(t)+bulge(y,t)*(1-.30*Rx0/9);b=bulge(y,t);x=F-GAPR(t)/2-Rx0*(1-.018*np.minimum(b,9))+Rn[:,0]*.03*b;cy=np.where(y>0,7.8,-7.2);y=y+(cy-y)*np.minimum(b,11)*.022+Rn[:,1]*.03*b
    fr=(Rx0<1.1)&(GAPR(t)<1.5);x=x+fr*.07*np.sin(t*9+Rp*40)
    if fall and t>136.2: # struck from behind, the mass runs for the bridge
        q=sst((t-136.4-1.6*(Rx0/9*0+Rp)*.8)/4.6);by=BRY+Rn[:,1]*1.1*(1+.5*Rp);bx=-14.6+Rp*6.5+Rn[:,0]*.35;z=sst((t-136.3)/1.5)*.5;x=x+Rn[:,0]*z;y=y+Rn[:,1]*z;x=x+(bx-x)*q;y=y+(by+ (Rp-.3)*Rn[:,1]*1.5-y)*q
    return x,y
def muslims(t):
    sp=K(t,(41,0.),(52.9,0.),(55.6,1.),(60,1.)) if 38<t<60 else 1.;y=Mc*(NF*.29+.02+.43*sp)+Mf;b=bulge(y,t);F=CEN(t)+b;x=F+GAPR(t)/2+Mx0*(1+.06*b)+Mn[:,0]*.09*b
    if t>38 and t<61: x=1.6+Mx0+K(t,(38,7.),(41.2,0.))
    elif GAPR(t)>3: x=np.maximum(x*0+1.2,CEN(t)*0+1.2)+Mx0
    if 61.8<=t<65.7 or 79.9<t<81.5 or 65.7<=t<67.5 or 77.6<t<79.9 or t<1.8 or 18.6<t<21: x=np.minimum(F+GAPR(t)/2,np.maximum(F+.4,1.2))+Mx0*(1+.06*b)+Mn[:,0]*.09*b
    if 102.5<=t<105.2: x=1.6+Mx0
    if t>131: x=K(t,(131,1.2),(135.5,.35),(138,-1.5),(141.5,-5.5),(150,-5.5))+Mx0+Mn[:,0]*.25*sst((t-136)/3);y=y*(1-.18*sst((t-137)/4))
    y=y+Mn[:,1]*.05*b;fr=(Mx0<.9)&(GAPR(t)<1.5);return x+fr*.07*np.sin(t*9+Mp*40+2),y
def zf(x,y): return np.maximum(hgt(x,y),np.where((np.abs(y-BRY)<.9)&(np.abs(x-_bx)<3.2),.24,-99))
def put(C,fn,t,base,n,pn,home,att=None,show=None,rev=False,dt=.08,scl=1.,walk=.35,rate=1.):
    """feet follow the speed: run when moving, stand when not"""
    x,y=fn(t);a,b=fn(t-dt);vx,vy=(x-a)/dt,(y-b)/dt;v=np.hypot(vx,vy);run=v>walk;yaw=np.full(n,float(home));d=np.arctan2(vy,vx)+(pi if rev else 0);yaw=np.where(v>1.0,d,yaw)+pn*.16;idx=np.where(run,((t*(-1 if rev else 1)*rate*22+np.arange(n)*4.74+pn*6)%12).astype(int),12);s=np.broadcast_to(np.asarray(scl,float),(n,))*(.95+.1*((np.arange(n)*.618)%1))
    if show is not None: s=np.where(show,s,0)
    if att is not None: idx=np.where(run,idx,np.asarray(att)+6)
    C.set(np.stack([x,y,zf(x,y)],1),yaw,idx,s);return x,y
# --- horsemen: a centre that travels, everybody keeps his place with his own delay
from scipy.interpolate import PchipInterpolator as PCH
def rows(nx,ny,sx,sy): a,b=[q.ravel() for q in np.meshgrid(np.arange(nx),np.arange(ny),indexing='ij')];return (a-(nx-1)/2)*sx+g_.normal(0,.05,nx*ny),(b-(ny-1)/2)*sy+g_.normal(0,.04,nx*ny)
NG=8*30;Gx,Gy=rows(8,30,.84,.40);Gl=g_.uniform(0,.45,NG)+.35*(Gy/12+.5);Gr=g_.normal(0,1,NG)
class Path:
    def __init__(s,*k): k=np.array(k,float);s.a,s.b=k[0,0],k[-1,0];s.f=PCH(k[:,0],k[:,1:])
    def __call__(s,t): return s.f(np.clip(t,s.a,s.b))
HX=10.
GPATH=[(0,65.7,Path((0,HX,.3,.72),(1,HX,.3,.72))),(38,65.7,Path((38,7.4,3.4,.5),(54.5,7.4,3.4,.5),(58.0,HX,.3,.72),(65,HX,.3,.72))),
 (65.7,79.8,Path((65.7,HX,.3,.72),(73.2,HX,.3,.72),(74.6,7.,-5.5,.62),(75.3,3.0,-7.2,.5),(76.0,4.6,-3.5,.5),(77.0,5.6,5.6,.55),(77.7,1.5,7.6,.55),(79.6,-.5,6.8,.6))),
 (79.8,87.3,Path((79.9,HX,.3,.72),(83.1,HX,.3,.72),(84.6,5.6,6.6,.55),(85.7,2.0,7.7,.55),(87.2,.4,7.4,.6))),
 (87.3,128.5,Path((87,HX,.3,.72),(128,HX,.3,.72))),
 (128.5,150,Path((128.5,HX,.3,.72),(130.6,7.6,13.2,.62),(132.8,6.5,13.6,.60),(134.4,-5.5,14.2,.55),(135.2,-10.5,13.2,.5),(136.1,-13.4,9.5,.5),(137.2,-11.2,5.0,.6),(138.2,-9.5,1.5,.7),(140.5,-4,-10.,.6),(150,-3,-11,.6))),(150,999,Path((150,HX,.3,.72),(151,HX,.3,.72)))]
def gold(t):
    for a,b,P in reversed(GPATH):
        if t>=a: break
    p=P(t-Gl*1.0);s=p[:,2];return p[:,0]+Gx*s**1.0,p[:,1]+Gy*s
def gold_center(t):
    for a,b,P in reversed(GPATH):
        if t>=a: break
    return P(t-.25)[:2]
# riders of the night, and the four hundred of Ikrima
NN=90;Nl=np.linspace(0,1.5,NN)+g_.uniform(0,.1,NN);Ns=g_.normal(0,.28,NN);_np=Path((117.5,8,10),(118.6,6.5,15),(119.8,0,19.5),(121,-8,20.5),(122.2,-14.5,17.5),(123.2,-15.8,11),(124.1,-15.6,4.6),(124.6,-15.9,2.6),(125.6,-17.5,BRY))
def nightp(t): a=_np(t);b=_np(t+.05);d=b-a;L=np.maximum(np.linalg.norm(d,axis=-1,keepdims=True),1e-5);return a,d/L
def night(t): a,d=nightp(t-Nl);k=np.where(np.abs(a[:,0]-_bx)<2.9,.35,1.);return a[:,0]-d[:,1]*Ns*k,a[:,1]+d[:,0]*Ns*k
NB_=34;Bx=_bx+np.linspace(-2.6,3.2,17).repeat(2);By=BRY+np.tile([-.2,.2],17)
def bridgers(t): return Bx+.0*t,By
NI=8*30;Ix,Iy=rows(8,30,.80,.62);Il=g_.uniform(0,.8,NI)
def ikr(t):
    q=sst((t-100.0-Il*1.6)/1.5);a=sst((t-102.45-Il*.3)/1.3);r=1.6+np.sqrt((np.arange(NI)+.5)/NI)*3.4;th=np.arange(NI)*2.39996;cx,cy=6.4+r*np.cos(th)*.95,r*np.sin(th)*1.35;sx=12+Il*4+(Ix*.3);sy=Iy*1.6;x=sx+(cx-sx)*q;y=sy+(cy-sy)*q;wx=.55+(Ix+2.8)*.10+Il*.3;wy=Iy*1.32;return x+(wx-x)*a,y+(wy-y)*a
# day six: every horseman of the muslims
NW=8*26;Wx,Wy=rows(8,26,.80,.38);Wl=g_.uniform(0,.5,NW);_wp=Path((128.5,8.5,4,1),(130.8,7.8,6.4,.72),(132.9,6.8,7.6,.7),(134.5,-3.5,11.,.6),(135.4,-8,12.,.55),(136.4,-9.8,8.5,.55),(138.,-7.5,4,.6),(140.5,-5,7.5,.6),(150,-5,8,.6))
def white(t): p=_wp(t-Wl);return p[:,0]+Wx*p[:,2],p[:,1]+Wy*p[:,2]
NC=8*16;Cx,Cy=rows(8,16,.82,.42);Cl=g_.uniform(0,1,NC);Cn=g_.normal(0,1,NC)
def rcav(t): q=sst((t-133.4-Cl*.5)/3.2);x=-6.5+CEN(t)*0+Cx*.9;y=13.6+Cy*.62;return x+(-24-5*Cl-x)*q,y+(24+Cn*3-y)*q
# duels
Dy=np.array([-3.2,0,3.3,6.3]);DX=-.5
def duel_m(t): a=np.array([0,1.3,2.1,.7]);return DX+.42+.20*np.sin(t*3.1+a)+2.2*np.array([1-io(pr(t,59.0,60.0+k*.2)) for k in range(4)]),Dy+.20*np.cos(t*2.3+a)
def duel_r(t): a=np.array([0,1.3,2.1,.7]);return DX-.42+.20*np.sin(t*3.1+a+.5)-2.6*np.array([1-io(pr(t,59.0,60.0+k*.2)) for k in range(4)]),Dy+.20*np.cos(t*2.3+a)
# the sword seen from above
def _sword():
    P=[];rs=np.random.default_rng(4)
    def fill(poly,n):
        from shapely.geometry import Polygon,Point
        G=Polygon(poly);x0,y0,x1,y1=G.bounds;s=math.sqrt(G.area/n)*1.02;o=[]
        while len(o)<n:
            o=[];j=0;yy=y0+s/3
            while yy<y1:
                xx=x0+(s/2 if j%2 else 0)*1.0
                while xx<x1:
                    if G.contains(Point(xx,yy)): o.append((xx,yy))
                    xx+=s
                yy+=s*.87;j+=1
            s*=.985
        k=np.linspace(0,len(o)-1,n).astype(int);return [o[i] for i in k]
    L=[(-.62,-4.2),(.62,-4.2),(.72,0),(.72,4),(.55,7.4),(.0,9.6),(-.55,7.4),(-.72,4),(-.72,0)];P+=fill(L,310);P+=fill([(-2.5,-5.1),(2.5,-5.1),(2.9,-4.55),(2.2,-4.25),(-2.2,-4.25),(-2.9,-4.55)],90);P+=fill([(-.34,-8.2),(.34,-8.2),(.34,-5.2),(-.34,-5.2)],52);a=np.linspace(0,TAU,14);P+=fill([(.72*cos(q),-8.7+.62*sin(q)) for q in a],28);return np.array(P)
SW=_sword();NS=len(SW);Sd=g_.uniform(0,1,NS)
def swordp(t): q=sst((t-150.1-Sd*.5)/1.25);r=1+.9*(1-q);a=(1-q)*.9;x,y=SW[:,0],SW[:,1];return (x*np.cos(a)-y*np.sin(a))*r,(x*np.sin(a)+y*np.cos(a))*r+.3
