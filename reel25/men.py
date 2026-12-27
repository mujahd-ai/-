# men: the sculpted body of reel24, skinned in numpy; a pose is baked into a mesh, a crowd is many instances of a few phases
import sys,os,numpy as np,bpy,math,pickle
from math import sin,cos,pi
D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D+'/../reel24',D+'/../reel23']
C=os.environ.get('MC','/tmp/men25.pkl')
def load():
    if os.path.exists(C): return pickle.load(open(C,'rb'))
    import importlib.util;sp=importlib.util.spec_from_file_location('s24',D+'/../reel24/sculpt.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);S=m.S;import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as p: r={(c,k):v for c,k,v in p.imap_unordered(S.job,range(len(S.JOBS)))}
    o=dict(r=r,j=np.array(S.HJ,float),p=S.HP);pickle.dump(o,open(C,'wb'));return o
G=load();J,P=G['j'],G['p']
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def tailor(V,I,W,m):
    """a man's cut: flat chest, straight sides, long drape folds from the shoulders to the hem"""
    V=V.astype(float).copy()
    if m in('robe','shirt'):
        arm=(W*np.isin(I,[5,6,7,8,9,10])).sum(1);x,y,z=V.T;Y=np.array([.05,.2,.5,.8,1.0,1.1,1.2,1.3,1.42,1.5]);a=np.interp(y,Y,[.24,.255,.248,.232,.212,.200,.206,.208,.205,.205]);b=np.interp(y,Y,[.180,.190,.186,.182,.162,.150,.148,.150,.142,.132])
        A=np.interp(y,[.05,1.3,1.5],[.262,.212,.205]);Bz=np.interp(y,[.05,.9,1.3,1.5],[.186,.158,.136,.130]);q=np.sqrt((x/a)**2+(z/b)**2);k=(1-ss(.15,.5,arm))*(1-ss(1.36,1.5,y))*ss(.70,.86,q)*ss(.02,.07,y);t=np.arctan2(x/a,z/b)
        f=0 if m=='shirt' else ss(1.25,.35,y)*(.050*np.abs(np.sin(3.5*t+.5+.5*np.sin(y*3.1)))**.7-.028+.018*np.sin(11*t+2.2*y))
        r=np.maximum(q,1e-6);X=x/r/a*A*(1+f);Z=z/r/b*Bz*(1+f)
        V[:,0]+=(X-x)*k;V[:,2]+=(Z-z)*k
    if m=='sleeve':
        for sg in(-1,1):
            p=np.array([sg*.335,1.24,0]);u=np.array([sg*.455,1.03,0])-p;L=np.linalg.norm(u);u/=L;i=V[:,0]*sg>0;d=V[i]-p;h=d@u;c=d-h[:,None]*u;h2=np.where(h>L,L+(h-L)*.25,h);V[i]=p+h2[:,None]*u+c*(np.interp(h/L,[-.3,.3,1.],[.90,.93,.98])[:,None])
    return V
PART={'ghutra':['robe','sleeve','collar','shoe','skin','beard','ghutra','agal'],'kufi':['robe','sleeve','collar','shoe','skin','beard','kufi'],'hair':['shirt','trouser','shoe','skin','beard','hair']}
def rot(x=0,y=0,z=0):
    a,b,c=cos(x),cos(y),cos(z);d,e,f=sin(x),sin(y),sin(z)
    return np.array([[1,0,0],[0,a,-d],[0,d,a]])@np.array([[b,0,e],[0,1,0],[-e,0,b]])@np.array([[c,-f,0],[f,c,0],[0,0,1]])
class Body:
    def __init__(s,kind,mats,lo=False):
        c='manLo' if lo else 'man';V=[];F=[];M=[];I=[];W=[];n=0;ms=[]
        for q,m in enumerate(PART[kind]):
            if (c,m) not in G['r']: continue
            r=G['r'][(c,m)];V.append(tailor(r['v'],r['si'].astype(int),r['sw'],m));F.append(r['i'].astype(int)+n);M+= [len(ms)]*len(r['i']);I.append(r['si']);W.append(r['sw']);n+=len(r['v']);ms.append(mats[m])
        s.V=np.concatenate(V).astype(float);s.F=np.concatenate(F);s.M=np.array(M,'i');s.I=np.concatenate(I).astype(int);s.W=np.concatenate(W);s.mats=ms
    def mesh(s):
        me=bpy.data.meshes.new('m');me.from_pydata(s.co({}).tolist(),[],s.F.tolist());me.polygons.foreach_set('material_index',s.M);me.polygons.foreach_set('use_smooth',np.ones(len(s.F),bool))
        for m in s.mats: me.materials.append(m)
        me.update();return me
    def co(s,R,hip=(0,0,0)):
        T=[None]*17;O=[None]*17
        for i in range(17):
            r=R.get(i);r=np.eye(3) if r is None else r
            if P[i]<0: T[i]=r;O[i]=J[0]+np.array(hip)
            else: q=P[i];T[i]=T[q]@r;O[i]=O[q]+T[q]@(J[i]-J[q])
        T=np.array(T);O=np.array(O);A=np.zeros_like(s.V)
        for k in range(4): b=s.I[:,k];A+=s.W[:,k:k+1]*(np.einsum('nij,nj->ni',T[b],s.V-J[b])+O[b])
        return np.stack([A[:,0],-A[:,2],A[:,1]],1)
    def set(s,me,R,hip=(0,0,0)): me.vertices.foreach_set('co',s.co(R,hip).astype('f').ravel());me.update()
def stand(): return {5:rot(.04,0,-.26),8:rot(.04,0,.26),6:rot(-.22),9:rot(-.22)}
def sway(a,T,up=0.,nod=0.):
    s=sin(T);R=stand();R[0]=rot(0,0,.07*a*s);R[11]=R[14]=rot(0,0,.035*a*s);R[13]=R[16]=rot(0,0,-.07*a*s);R[1]=rot(.03*nod*sin(2*T),.12*a*sin(T-.3),-.20*a*s);R[2]=rot(0,0,-.24*a*sin(T-.45));R[3]=rot(0,0,-.1*a*sin(T-.8));R[4]=rot(.22*nod*sin(2*T+.6),.1*a*sin(T-.6),-.32*a*sin(T-1.))
    if up:
        L=lambda p,q:p+(q-p)*up;R[5]=rot(0,0,L(-.26,1.05+.35*sin(T-.9)));R[6]=rot(0,0,L(0,1.0+.4*sin(T-1.4)));R[8]=rot(0,0,L(.26,-1.05+.35*sin(T-.9)));R[9]=rot(0,0,L(0,-1.0+.4*sin(T-1.4)));R[7]=rot(0,0,.35*up*sin(T-1.9));R[10]=rot(0,0,.35*up*sin(T-1.9))
    return R,(.1*a*s,0,0)
def head(a,T):
    R=stand();R[1]=rot(.05*a*sin(2*T),0,-.05*a*sin(T+.4));R[2]=rot(0,0,-.08*a*sin(T+.3));R[3]=rot(.06*a*sin(2*T+.3),0,-.16*a*sin(T));R[4]=rot(.22*a*sin(2*T+.6),.16*a*sin(T-.8),-.42*a*sin(T-.25));return R,(0,0,0)
