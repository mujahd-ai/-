# anatomy, sculpted/traced in numpy (dm, front=-Y, up=Z). Brain surface: fsaverage5 pial from nilearn.
import numpy as np,os,pickle,sys
from math import sin,cos,pi
from skimage.measure import marching_cubes
from body import joint,V as BV
C=os.environ.get('PC','/tmp/parts26.pkl');A=lambda *a:np.array(a,float)
def cap(p,a,b,r1,r2,s=(1,1,1)):
    m=(A(*a)+A(*b))/2;s=A(*s);q=(p-m)/s+m;a=(A(*a)-m)/s+m;b=(A(*b)-m)/s+m;d=b-a;t=np.clip(((q-a)@d)/(d@d+1e-9),0,1);return (np.linalg.norm(q-a-t[:,None]*d,axis=1)-(r1+(r2-r1)*t))*min(s)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
smax=lambda a,b,k:-smin(-a,-b,k)
def U(p,L,k):
    d=None
    for q in L: x=cap(p,*q);d=x if d is None else smin(d,x,k)
    return d
def poly(f,lo,hi,h):
    ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);v=np.concatenate([f(G[i:i+300000]) for i in range(0,len(G),300000)]).reshape([len(a) for a in ax]);P,F,_,_=marching_cubes(v,0,spacing=(h,)*3);return P+A(*lo),F[:,::-1]
def spline(P,n):
    P=np.array(P,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[];m=len(P)-3
    for x in np.linspace(0,m-1e-6,n): i=int(x);t=x-i;a,b,c,d=P[i:i+4];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def tube(P,r,k=8):
    """-> verts, quads, u along length (0..1)"""
    P=np.array(P);n=len(P);r=np.broadcast_to(r,(n,));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;N=np.cross(T[0],[.3,.5,.8]);N/=np.linalg.norm(N);V=[]
    for i in range(n): N=N-T[i]*(N@T[i]);N/=np.linalg.norm(N)+1e-9;B=np.cross(T[i],N);a=np.arange(k)/k*2*pi;V.append(P[i]+r[i]*(np.cos(a)[:,None]*N+np.sin(a)[:,None]*B))
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)];L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);return np.concatenate(V),F,np.repeat(L/L[-1],k)
def join(L):
    V=[];F=[];U_=[];n=0
    for v,f,u in L: V.append(v);F+=[tuple(int(q)+n for q in x) for x in f];U_.append(u);n+=len(v)
    return np.concatenate(V),F,np.concatenate(U_)
mir=lambda P:np.array(P,float)*A(-1,1,1)
rng=np.random.default_rng(4)
# ---- heart (apex to his left (+x), forward and down)
HC=A(.12,-.62,5.02)
def heart_sdf(p):
    p=p-HC
    v=U(p,[((.0,.02,.12),(.33,-.20,-.46),.36,.13),((-.10,-.14,.10),(.22,-.27,-.38),.31,.13)],.10)
    gr=np.abs((p[:,0]-.02)*.86+(p[:,2]+.02)*.42)       # interventricular groove
    v=v+.022*np.exp(-(gr/.035)**2)*(p[:,1]<-.1)
    a=U(p,[((-.30,.00,.20),(-.30,.02,.36),.21,.18),((.18,.10,.32),(.02,.20,.34),.18,.2),((-.22,-.20,.34),(-.10,-.28,.32),.10,.05),((.26,-.10,.32),(.33,-.18,.24),.09,.05)],.07)
    d=smin(v,a,.045)
    ao=U(p,[((-.03,-.05,.30),(-.08,-.06,.62),.115,.112),((-.08,-.06,.62),(-.02,.0,.82),.112,.108),((-.02,.0,.82),(.10,.10,.86),.108,.1),((.10,.10,.86),(.17,.24,.74),.1,.092),((.17,.24,.74),(.17,.32,.2),.092,.08),((.17,.32,.2),(.12,.36,-.9),.08,.07),((-.08,-.02,.84),(-.14,-.02,1.12),.05,.042),((.02,.05,.92),(.05,.05,1.16),.04,.034),((.10,.10,.92),(.17,.12,1.16),.042,.034)],.03)
    pu=U(p,[((.10,-.24,.26),(.13,-.14,.56),.115,.105),((.13,-.14,.56),(.34,.04,.62),.1,.07),((.13,-.14,.56),(-.02,.06,.6),.09,.075),((-.02,.06,.6),(-.42,.08,.56),.075,.06),((.34,.04,.62),(.52,.08,.66),.06,.045),((.34,.04,.60),(.52,.06,.48),.055,.04)],.03)
    ve=U(p,[((-.31,.04,.36),(-.27,.02,.92),.088,.08),((-.30,.06,.12),(-.24,.12,-.75),.09,.085)],.03)
    return smin(d,smin(smin(ao,pu,.012),ve,.012),.02)
def surf(f,o,dirs,r0=1.1,off=0.):
    d=dirs/np.linalg.norm(dirs,axis=1)[:,None];t=np.full(len(d),r0)
    for _ in range(60): t-=np.clip(f(o+d*t[:,None])-off,-.05,.12)*.8
    return o+d*t[:,None]
def heart():
    v,f=poly(heart_sdf,HC-A(.62,.62,.95),HC+A(.66,.5,1.18),.0135)
    c=HC+A(.07,-.05,-.02);ax=A(.33,-.22,-.58);ax/=np.linalg.norm(ax);e1=np.cross(ax,[0,1,0]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);T=[];G=[]
    def grow(th,s,s1,wob,r,lvl,out):
        n=26;q=np.linspace(0,1,n);S=s+(s1-s)*q;H=th+wob*q+.10*np.sin(q*7+th*5);D=np.cos(S)[:,None]*ax*-1+np.sin(S)[:,None]*(np.cos(H)[:,None]*e1+np.sin(H)[:,None]*e2);P=surf(heart_sdf,c,D,.8,.004);out.append(tube(P,r*(1-.65*q),6))
        if lvl: 
            for k in(4,8,12,16,20): 
                for sg in((1,-1) if lvl>1 else (1 if k%8 else -1,)): grow(H[k],S[k],min(S[k]+.42+.25*rng.random(),2.95),sg*(.45+.35*rng.random()),r*.5,lvl-1,out)
    for th in(1.15,2.7,4.3,5.6): grow(th,1.0,2.9,.25,.017,2,T)
    for th in(.5,1.9,3.5,5.0): grow(th,1.15,2.9,-.3,.0075,1,G)
    return dict(v=v,f=f),join(T),join(G)
# ---- skull, spine, ribs
def skull_sdf(p):
    q=p.copy();q[:,0]=np.abs(q[:,0])
    c=U(q,[((0,-.45,8.55),(0,.02,8.5),.62,.60,(1.05,1,1)),((0,-.85,8.55),(0,-.8,8.4),.42,.42,(1.15,1,1))],.12)
    fc=U(q,[((.30,-1.12,7.96),(.60,-.95,7.92),.085,.07),((.60,-.95,7.92),(.68,-.45,7.93),.055,.045),((0,-1.25,7.62),(0,-1.1,7.8),.26,.25,(1.05,.8,1)),((.0,-1.36,8.02),(.0,-1.28,8.25),.06,.1)],.07)
    d=smin(c,fc,.09);d=smax(d,-(cap(q,(.30,-1.5,8.09),(.24,-.95,8.09),.20,.06)),.04);d=smax(d,-cap(q,(.045,-1.55,7.82),(.03,-1.2,7.92),.085,.05),.03)
    t=np.linspace(-1,1,1);d=smax(d,-(c+.075),.02)
    j=U(q,[((.60,-.55,7.75),(.56,-.72,7.32),.06,.075),((.56,-.72,7.32),(.26,-1.28,7.16),.085,.095),((.26,-1.28,7.16),(0,-1.38,7.15),.095,.10)],.05);return np.minimum(d,j)
def skull():
    v,f=poly(skull_sdf,(-.95,-1.75,6.9),(.95,.8,9.4),.028);T=[]
    for z,s in((7.50,1),(7.34,-1)):
        for i in range(-6,7): a=i*.17;x=.36*sin(a*1.35);y=-1.02-.36*cos(a*1.2);T.append(tube(spline([(x,y,z+s*.055),(x*1.0,y-.012,z),(x*.98,y+.01,z-s*.055)],5),[.026,.036,.036,.034,.02],6))
    return dict(v=v,f=f),join(T)
def bones():
    L=[];sp=spline([(0,-.15,7.55),(0,-.05,7.1),(0,.10,6.4),(0,.38,5.6),(0,.52,4.7),(0,.42,3.7),(0,.2,2.8)],30)
    for i,c in enumerate(sp):
        r=.10+.075*i/30;L.append(tube(c+A(0,0,1)*np.linspace(-.062,.062,5)[:,None],r*np.array([.8,1,.88,1,.8]),12));L.append(tube(spline([c+A(0,.08,0),c+A(0,.22,-.03),c+A(0,.33,-.09)],5),[.05,.045,.04,.03,.015],6))
        for s in(-1,1): L.append(tube(spline([c+A(s*.06,.05,0),c+A(s*.2,.12,0),c+A(s*.27,.15,-.01)],5),[.04,.035,.032,.028,.015],6))
    for i in range(9):
        z=5.95-.31*i;w=[.72,.98,1.16,1.27,1.34,1.36,1.36,1.32,1.26][i];y0=.30+.2*sin(min(i/5,1)*1.5);zf=z-.42-.05*i;yf=[-.62,-.78,-.92,-1.0,-1.04,-1.04,-.98,-.9,-.8][i]
        for s in(-1,1): P=spline([(s*.1,y0,z),(s*w*.66,y0+.1,z-.02),(s*w,-.12,z-.20),(s*w*.82,yf*.72,zf+.02),(s*max(.11,.06+.07*max(0,i-5)),yf*.98,zf+.12+.08*max(0,i-5))],34);L.append(tube(P,.043,8))
    L.append(tube(spline([(0,-.62,5.62),(0,-.80,5.2),(0,-1.0,4.6),(0,-1.04,3.9)],12),np.linspace(.13,.075,12),10))
    for s in(-1,1): L.append(tube(spline([(s*.12,-.58,5.72),(s*.7,-.62,5.86),(s*1.25,-.28,5.95),(s*1.72,-.12,5.98)],22),.058,8));L.append(tube(spline([(s*1.82,-.16,5.72),(s*2.6,-.12,4.75),(s*3.4,-.14,3.85)],14),[.14]+[.085]*12+[.1],10))
    return join(L)
# ---- ear (his left, +x): canal, drum, ossicles, labyrinth, cochlea, nerve
CO=A(.36,-.62,7.97)
def ear():
    E={};E['canal']=tube(spline([(.80,-.47,7.93),(.70,-.46,7.95),(.60,-.48,7.96),(.545,-.50,7.955)],16),np.linspace(.058,.036,16),20)
    a=np.arange(28)/28*2*pi;n=28;R=np.linspace(0.0,1,7);V=[];c=A(.538,-.503,7.955);ex=A(.28,.96,0);ey=A(.18,-.05,.98)
    for r in R: V+= [c+A(-.016,0,0)*(1-r*r)+.040*r*(cos(q)*ex+sin(q)*ey) for q in a]
    E['drum']=(np.array(V),[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(6) for j in range(n)],np.repeat(R,n))
    E['oss']=join([tube(spline([(.522,-.505,7.945),(.522,-.503,7.975),(.512,-.50,8.012)],10),[.004,.005,.006,.007,.009,.013,.018,.02,.016,.004],8),tube(spline([(.512,-.497,8.012),(.497,-.492,8.012),(.484,-.488,7.99),(.478,-.492,7.962)],10),[.008,.017,.018,.015,.011,.008,.007,.006,.006,.005],8),tube(spline([(.476,-.492,7.962),(.462,-.485,7.966),(.446,-.492,7.96)],8),.0045,6),tube(spline([(.476,-.492,7.962),(.462,-.50,7.956),(.446,-.495,7.956)],8),.0045,6),tube([(.447,-.493,7.958),(.441,-.493,7.958)],.015,10)])
    t=np.linspace(0,2.65*2*pi,150);r=.088*(1-t/t[-1])**.8+.012;h=.075*(t/t[-1]);w=A(.42,-.86,.05);w/=np.linalg.norm(w);e1=np.cross(w,[0,0,1]);e1/=np.linalg.norm(e1);e2=np.cross(w,e1);cc=CO
    P=cc+r[:,None]*(np.cos(t)[:,None]*e1-np.sin(t)[:,None]*e2)+h[:,None]*w;E['cochlea']=tube(P,np.linspace(.029,.010,150),14);E['helix']=tube(P,.0055,6);b=P[0];ves=A(.425,-.47,7.965)
    L=[tube(spline([b,(b+ves)/2+A(.01,.0,-.005),ves,ves+A(-.01,.045,.02)],14),[.03,.031,.033,.036,.038,.04,.042,.042,.042,.041,.038,.034,.03,.02],14)]
    for ax,up in((A(1,.0,.05),A(0,.55,.85)),(A(0.1,1,0),A(-.4,0,.92)),(A(0,.15,1),A(.35,.93,0))):
        ax=ax/np.linalg.norm(ax);up=up-ax*(up@ax);up/=np.linalg.norm(up);sd=np.cross(ax,up);q=np.linspace(-.35,pi+.35,40);c0=ves+A(-.005,.03,.03)+up*.035;L.append(tube(c0+.074*(np.cos(q)[:,None]*sd+np.sin(q)[:,None]*up),.0125,10))
    E['laby']=join(L)
    N=[]
    for i in range(22): s=rng.normal(0,.013,(4,3));N.append(tube(spline([cc+w*.02+s[0]*1.5,cc-w*.07+s[1],A(.20,-.46,8.0)+s[2],A(.07,-.27,7.92)+s[3]*.6],26),.0038,5))
    E['nerve']=join(N);return E
# ---- eye (his left): cut open towards +x
EC=joint('l-eye')+A(.0,.02,0);ER=.150
def eye():
    E={};n=96;m=64
    def shell(R,a0,a1,cut=True): # a: angle from the front axis (-y)
        th=np.linspace(a0,a1,m);ph=np.linspace(-1.25,1.25,n)+pi if cut else np.linspace(0,2*pi,n);V=np.array([[R*sin(t)*cos(p),-R*cos(t),R*sin(t)*sin(p)] for t in th for p in ph]);return V,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(m-1) for j in range(n-1)],np.repeat(np.linspace(0,1,m),n)
    # keep the far 3/4 of the globe: phi around the axis, opening of 100 deg toward +x
    def globe(R): 
        th=np.linspace(.50,pi-.10,m);ph=np.linspace(.92,2*pi-.92,n);V=np.array([[R*sin(t)*cos(p),-R*cos(t),R*sin(t)*sin(p)] for t in th for p in ph]);return V,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(m-1) for j in range(n-1)],np.repeat(np.linspace(0,1,m),n)
    E['sclera']=globe(ER);E['choroid']=globe(ER*.955);E['retina']=globe(ER*.925)
    # cut faces between shells
    for nm,r0,r1 in(('cutS',ER,ER*.955),('cutC',ER*.955,ER*.925),('cutR',ER*.925,ER*.905)):
        V=[];F=[]
        for p in(.92,2*pi-.92):
            k=len(V);th=np.linspace(.50,pi-.10,m)
            for t in th:
                for R in(r0,r1): V.append([R*sin(t)*cos(p),-R*cos(t),R*sin(t)*sin(p)])
            F+=[(k+2*i,k+2*i+1,k+2*i+3,k+2*i+2) for i in range(m-1)]
        E[nm]=(np.array(V),F,np.zeros(len(V)))
    def disc(prof,k=96): # (radius,y)
        a=np.arange(k)/k*2*pi;V=np.array([[r*cos(q),y,r*sin(q)] for r,y in prof for q in a]);return V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(prof)-1) for j in range(k)],np.repeat(np.linspace(0,1,len(prof)),k)
    q=np.linspace(0,1,18);E['iris']=disc([(ER*(.17+.31*u),-ER*(.86-.05*sin(u*pi)*1-.02*u)) for u in q]);R=ER*.62
    E['cornea']=disc([(R*sin(t)*.98,-ER*.50-R*cos(t)*.98) for t in np.linspace(.0,.92,26)])
    E['lens']=disc([(ER*.40*sin(t),-ER*.70+(-ER*.17 if t<pi/2 else -ER*.24)*cos(t)) for t in np.linspace(0,pi,30)]);E['pupil']=disc([(0,-ER*.835),(ER*.175,-ER*.835)])
    on=[]
    for i in range(30):
        a=rng.random()*2*pi;r=.032*rng.random()**.5;s=A(r*cos(a),0,r*sin(a));on.append(tube(spline([A(0,ER*.97,0)+s*1.1,A(-.05,ER*1.7,.0)+s,A(-.17,ER*3.4,.01)+s,A(-.285,ER*4.6,.02)+s*.8],24),.0062,5))
    E['optic']=join(on);sh=A(-.06,ER*2.6,0);M=[]
    for d in(A(0,0,1),A(0,0,-1),A(-1,0,.0),A(.62,.0,.80)):
        P=spline([d*ER*1.0+A(0,-ER*.42,0),d*ER*1.10+A(0,0,0),d*ER*1.0+A(0,ER*.65,0),d*ER*.55+A(-.03,ER*1.7,0),d*ER*.25+sh],26)
        for k in range(-3,4): s=np.cross(d,[0,1,0]);M.append(tube(P+s*k*.0125*np.sin(np.linspace(.75,2.7,26))[:,None],.0085*np.sin(np.linspace(.55,2.8,26))+.0015,6))
    E['muscle']=join(M)
    W=[]                       # retinal vessels, from the disc forward
    def ves(a,t,L,r,lv):
        k=22;q=np.linspace(0,1,k);T=pi-.10-t-L*q;H=a+.5*np.sin(q*3+a)*q*(1 if lv else .6);P=np.stack([np.sin(T)*np.cos(H),-np.cos(T),np.sin(T)*np.sin(H)],1)*ER*.915;W.append(tube(P,r*(1-.6*q),5))
        if lv: 
            for c in(5,10,15): ves(H[c]+.12,pi-.10-T[c],L*.45,r*.6,lv-1);ves(H[c]-.12,pi-.10-T[c],L*.4,r*.6,lv-1)
    for a in(1.35,2.2,3.1,4.0,4.9): ves(a,.06,1.35,.0032,2)
    E['rvess']=join(W);return {k:(v[0]+EC,v[1],v[2]) for k,v in E.items()}
# ---- nerves & vessels
def nerves():
    N={};ch=A(0,-.62,8.06)
    N['opt']=[]
    for s in(-1,1):
        e=EC*A(s,1,1)
        for i in range(16): j=rng.normal(0,.012,(3,3));N['opt'].append(tube(spline([e+A(0,ER,0)+j[0],e*A(.5,1,1)+A(0,.42,0)+j[1],ch+j[2],A(-s*.22,-.35,8.12),A(-s*.40,.0,8.28)+j[0]*5,A(-s*.22,.38,8.38)+j[1]*8],44),.0052,5))
    N['aud']=[]
    for i in range(16): j=rng.normal(0,.014,(3,3));N['aud'].append(tube(spline([(-.36,-.62,7.97),A(-.20,-.46,8.0)+j[0],A(-.05,-.25,7.9)+j[1],A(-.03,-.2,7.7)],26),.0045,5))
    N['vag']=[]
    for s in(-1,1):
        for i in range(7):
            j=rng.normal(0,.020,(6,3));N['vag'].append(tube(spline([A(s*.04,-.22,7.95)+j[0],A(s*.12,-.25,7.55)+j[1],A(s*.24,-.34,7.0)+j[2],A(s*.26,-.42,6.4)+j[3],A(s*.17,-.50,5.95)+j[4],HC+A(s*.10-.02,-.12,.62)+j[5],HC+A(s*.2,-.22,.25)+j[1]*3],70),.0068,5))
    N['cord']=[]
    for i in range(9): j=rng.normal(0,.016,(2,3));N['cord'].append(tube(spline([A(0,-.22,8.02)+j[0],A(0,-.12,7.5)+j[1],A(0,.02,6.9)+j[0],A(0,.2,6.1)+j[1],A(0,.42,5.2)+j[0],A(0,.44,4.0)],60),.009,5))
    N['arm']=[]
    for s in(-1,1):
        for i in range(5): j=rng.normal(0,.03,(4,3));N['arm'].append(tube(spline([(0,.0,6.75-.1*i),A(s*.55,-.1,6.2)+j[0],A(s*1.35,-.2,5.75)+j[1],A(s*2.1,-.2,5.1)+j[2],A(s*3.1,-.2,4.1)+j[3]],50),.008,5))
        for i in range(9): z=5.8-.31*i;w=[.72,.98,1.16,1.27,1.34,1.36,1.36,1.32,1.26][i];N['arm'].append(tube(spline([(0,.42,z),(s*w*.66,.48,z-.08),(s*w*.98,-.12,z-.27),(s*w*.8,-.75,z-.42)],40),.0055,5))
    ve=[]
    for s in(-1,1):
        ve.append(tube(spline([HC+A(s*.12,.02,1.1),A(s*.2,-.42,6.6),A(s*.27,-.45,7.1),A(s*.33,-.5,7.45),A(s*.36,-.45,7.9)],36),np.linspace(.05,.03,36),8))
        ve.append(tube(spline([HC+A(s*.12,.02,1.1),A(s*.6,-.42,6.0),A(s*1.3,-.35,5.8),A(s*1.9,-.25,5.4),A(s*2.6,-.25,4.7),A(s*3.4,-.3,3.9)],44),np.linspace(.052,.03,44),8))
    return {k:join(v) for k,v in N.items()},join(ve)
def brain():
    import nibabel as nib,glob
    d=os.environ['FSA'];V=[];F=[];n=0;S=[]
    for h in('left','right'):
        g=nib.load(f'{d}/pial_{h}.gii.gz');v,f=g.darrays[0].data,g.darrays[1].data;V.append(v);F.append(f+n);n+=len(v);S.append(nib.load(f'{d}/sulc_{h}.gii.gz').darrays[0].data)
    v=np.concatenate(V).astype(float);c=(v.max(0)+v.min(0))/2;v=(v-c)/100*A(.93,.95,.93);v=np.stack([-v[:,0],-v[:,1],v[:,2]],1);v+=A(0,-.50,8.56);f=np.concatenate(F)[:,::1];s=np.concatenate(S)
    # firing threads that follow the folds: random walks on the mesh toward the front/top
    from collections import defaultdict
    nb=defaultdict(set)
    for a,b,c_ in f: nb[a]|={b,c_};nb[b]|={a,c_};nb[c_]|={a,b}
    T=[]
    for _ in range(210):
        i=int(rng.integers(len(v)));P=[i];d=rng.normal(size=3);d/=np.linalg.norm(d)
        for _ in range(int(rng.integers(12,34))):
            L=[k for k in nb[P[-1]] if k not in P[-6:]]
            if not L: break
            w=[(v[k]-v[P[-1]])@d*9-.05*s[k]+.15*rng.random() for k in L];P.append(L[int(np.argmax(w))]);d=.75*d+.25*rng.normal(size=3)*.8
        q=v[P];q=q+(q-A(0,-.5,8.5))*.012
        if len(q)>4: T.append(tube(spline(q[::2],len(q)*2),.0052,5))
    cb=lambda p:np.minimum(smin(cap(p,(-.26,-.02,8.02),(.26,-.02,8.02),.23,.23,(1,1,.82)),cap(p,(0,-.0,8.0),(0,.0,8.02),.2,.2),.05)+.010*np.sin(p[:,2]*150+20*p[:,1]**2),cap(p,(0,-.33,8.1),(0,-.18,7.62),.12,.075));cv,cf=poly(cb,(-.6,-.55,7.5),(.6,.35,8.4),.018)
    return dict(v=v,f=f,s=s),dict(v=cv,f=cf),join(T)
def load():
    if os.path.exists(C): return pickle.load(open(C,'rb'))
    o=dict(heart=heart(),skull=skull(),bones=bones(),ear=ear(),eye=eye(),nerves=nerves(),brain=brain());pickle.dump(o,open(C,'wb'));return o
G=load()
