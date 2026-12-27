# الدمى والأدوات: كل المجسّمات تُبنى هنا بالكود (بلا نماذج جاهزة)
import bpy,numpy as np,math
from math import sin,cos,pi
TAU=2*pi
class Geo:
    """vertices, faces, material per face, head weight per vertex, texture coords"""
    def __init__(s): s.v=[];s.f=[];s.m=[];s.w=[];s.u=[];s.n=0
    def grid(s,P,mat,w=0.,U=None,cu=False,cv=False):
        a,b=P.shape[:2];P=P.reshape(-1,3);n=s.n
        s.v.append(P);s.w.append(np.broadcast_to(np.asarray(w,float).reshape(-1),(len(P),)) if np.ndim(w) else np.full(len(P),w));s.u.append(P if U is None else U.reshape(-1,3))
        for i in range(a if cu else a-1):
            for j in range(b if cv else b-1):
                s.f.append((n+i*b+j,n+((i+1)%a)*b+j,n+((i+1)%a)*b+(j+1)%b,n+i*b+(j+1)%b));s.m.append(mat)
        s.n+=len(P);return s
    def lathe(s,pr,mat,w=0.,n=40,at=(0,0,0),sq=(1,1)):
        pr=np.array(pr,float);ph=np.arange(n)/n*TAU
        P=np.stack([pr[:,None,0]*np.cos(ph)*sq[0]+at[0],pr[:,None,0]*np.sin(ph)*sq[1]+at[1],np.repeat(pr[:,1:2],n,1)+at[2]],-1)
        return s.grid(P,mat,w,cv=True)
    def tube(s,path,r,mat,w=0.,n=10,cap=True):
        p=np.array(path,float);r=np.broadcast_to(np.asarray(r,float),(len(p),)).copy()
        if cap:
            d0=p[0]-p[1];d1=p[-1]-p[-2];d0/=np.linalg.norm(d0)+1e-9;d1/=np.linalg.norm(d1)+1e-9
            q=[(1,.02),(.8,.6),(.45,.9)]
            p=np.concatenate([[p[0]+d0*r[0]*k for k,_ in q],p,[p[-1]+d1*r[-1]*k for k,_ in q[::-1]]]);r=np.concatenate([[r[0]*c for _,c in q],r,[r[-1]*c for _,c in q[::-1]]])
            if np.ndim(w): w=np.concatenate([[w[0]]*3,w,[w[-1]]*3])
        T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
        up=np.array([0,1,0.]) if abs(T[0][1])<.9 else np.array([1,0,0.]);A=[]
        for t in T: up=up-t*(up@t);up/=np.linalg.norm(up)+1e-9;A.append(up)
        A=np.array(A);B=np.cross(T,A);ph=np.arange(n)/n*TAU
        P=p[:,None]+r[:,None,None]*(A[:,None]*np.cos(ph)[None,:,None]+B[:,None]*np.sin(ph)[None,:,None])
        return s.grid(P,mat,np.repeat(np.asarray(w)[:,None],n,1) if np.ndim(w) else w,cv=True)
    def ball(s,c,r,mat,w=0.,n=28,m=18):
        a=np.linspace(.001,pi-.001,m);r=np.broadcast_to(r,(3,))
        ph=np.arange(n)/n*TAU;P=np.stack([np.sin(a)[:,None]*np.cos(ph)*r[0]+c[0],np.sin(a)[:,None]*np.sin(ph)*r[1]+c[1],np.repeat(np.cos(a)[:,None],n,1)*r[2]+c[2]],-1)
        return s.grid(P,mat,w,cv=True)
    def box(s,c,h,mat,b=.03):
        x,y,z=h
        return s.lathe([(0.001,-z),(1-b/x,-z),(1,-z+b),(1,z-b),(1-b/x,z),(.001,z)],mat,n=4) if 0 else s._box(c,h,mat)
    def _box(s,c,h,mat):
        c=np.array(c);h=np.array(h);n=s.n
        V=np.array([[i,j,k] for i in(-1,1) for j in(-1,1) for k in(-1,1)],float)*h+c
        s.v.append(V);s.u.append(V);s.w.append(np.zeros(8));s.n+=8
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): s.f.append(tuple(n+i for i in f));s.m.append(mat)
        return s
    def arr(s): return np.concatenate(s.v),np.concatenate(s.w),np.concatenate(s.u)

def mesh(name,g,mats,smooth=True,bevel=0):
    V,W,U=g.arr();me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],g.f)
    me.polygons.foreach_set('material_index',np.array(g.m,'i'));me.polygons.foreach_set('use_smooth',np.full(len(g.f),smooth))
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',U.astype('f').ravel())
    for m in mats: me.materials.append(m)
    me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if bevel: b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=3;o.data.polygons.foreach_set('use_smooth',np.full(len(g.f),True));b.harden_normals=False
    return o

# ---------- materials
M={}
def mat(name,col,rough=.4,metal=0.,coat=0.,tex=None,col2=None,scale=1.,emit=0.,bump=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF']
    lin=lambda h:tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)<11 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(1,3,5))+(1,)
    p.inputs['Base Color'].default_value=lin(col);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.18
    if emit: p.inputs['Emission Color'].default_value=lin(col);p.inputs['Emission Strength'].default_value=emit
    if tex:
        a=n.new('ShaderNodeAttribute');a.attribute_name='rest';mp=n.new('ShaderNodeMapping');l.new(a.outputs['Vector'],mp.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=lin(col);r.color_ramp.elements[1].color=lin(col2)
        if tex=='wood':
            mp.inputs['Scale'].default_value=(5*scale,5*scale,.7*scale);t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.2;t.inputs['Detail'].default_value=5;t.inputs['Distortion'].default_value=1.1;r.color_ramp.elements[0].position=.36;r.color_ramp.elements[1].position=.66
            l.new(mp.outputs[0],t.inputs['Vector']);l.new(t.outputs[0],r.inputs[0])
        elif tex=='woody':
            mp.inputs['Scale'].default_value=(.35*scale,4*scale,4*scale);t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.;t.inputs['Detail'].default_value=6;t.inputs['Distortion'].default_value=1.4;r.color_ramp.elements[0].position=.34;r.color_ramp.elements[1].position=.68
            l.new(mp.outputs[0],t.inputs['Vector']);l.new(t.outputs[0],r.inputs[0])
        elif tex=='check':
            t=n.new('ShaderNodeTexChecker');t.inputs['Scale'].default_value=scale;t.inputs['Color1'].default_value=lin(col);t.inputs['Color2'].default_value=lin(col2);l.new(a.outputs['Vector'],t.inputs['Vector']);l.new(t.outputs[0],p.inputs['Base Color'])
        if tex!='check': l.new(r.outputs[0],p.inputs['Base Color'])
        if bump and tex!='check': b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.02;l.new(t.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    M[name]=m;return m
def materials():
    mat('maple','#E9BE8A',.36,0,.5,'wood','#D29A60',1.3)
    mat('oak','#C98F58',.38,0,.5,'wood','#A86E3E',1.3)
    mat('dark','#8A5532',.38,0,.5,'wood','#6B3D22',1.3)
    mat('walnut','#6E3F24',.33,0,.35,'woody','#3E2114',.8,0,.12)
    mat('reed','#7A4322',.3,0,.6,'woody','#4A2613',2.2)
    mat('white','#F3EADB',.42,0,.25);mat('cream','#E8D6B4',.45,0,.2)
    mat('check','#C62F2B',.6,0,0,'check','#F6EFE4',1.)
    mat('sheer','#F7F1E6',.6);mat('black','#141211',.45,0,.3);mat('hair','#2A1A12',.5,0,.2)
    mat('brass','#E2A646',.2,1.);mat('steel','#C9C4BC',.22,1.)
    mat('c0','#C8452F',.4,0,.35);mat('c1','#E3A43A',.4,0,.35);mat('c2','#2F6F73',.4,0,.35);mat('c3','#26334F',.4,0,.35);mat('c4','#7A8F5B',.4,0,.35);mat('c5','#B77454',.4,0,.35)
    mat('green','#0E4A41',.75);mat('leaf','#3E7A3C',.45,0,.3);mat('rose','#D61F3C',.42,0,.2);mat('glaze','#F4EFE6',.12,0,.8);mat('tile','#C65A34',.5,0,.15);mat('hole','#0B0705',.9);mat('glow','#FFC46B',.5,emit=14.)

# ---------- the bobble-head man. front = -y
TOP=1.27
def man(kind,skin,cloth,arms='down',lo=False):
    g=Geo();n=22 if lo else 44;S=[skin,cloth,'steel','black','sheer','brass','hair','walnut'];sk,cl,st,bl,sh,br,ha,wa=range(8)
    if kind=='check': S[4]='check'
    g.lathe([(.001,0),(.5,0),(.53,.02),(.53,.07),(.5,.1),(.001,.1)],wa,n=n)
    if kind in('ghutra','check','kufi'):
        k=20;z=np.linspace(0,1,k);r=.395-.05*np.sin(z*pi*.55)-.03*z;pr=[(r_,.1+z_*.92) for r_,z_ in zip(r,z)]+[(.305,1.08),(.27,1.15),(.21,1.21),(.14,1.25),(.1,TOP),(.001,TOP)];g.lathe([(.001,.1)]+pr,cl,n=n,sq=(1,.86))
        for z in(1.12,.98,.84): g.ball((0,-.27-.02*(1.1-z)*4,z),(.022,.014,.022),br,n=8,m=6)
    else:
        for x in(-.15,.15): g.lathe([(.14,.1),(.145,.3),(.16,.62)],S.index('hair') if 0 else 3,n=n//2,at=(x,0,0))
        z=np.linspace(0,1,14);pr=[(.31-.02*np.sin(a*pi)+.02*a,.55+a*.5) for a in z]+[(.31,1.1),(.27,1.16),(.21,1.21),(.14,1.25),(.1,TOP),(.001,TOP)];g.lathe([(.001,.54),(.3,.54)]+pr,cl,n=n,sq=(1,.86));g.lathe([(.318,.55),(.325,.57),(.325,.62),(.318,.64)],7,n=n,sq=(1,.87))
    for s in(-1,1):
        if arms=='down': p=[(s*.3,0,1.1),(s*.39,-.01,.98),(s*.43,-.03,.8),(s*.44,-.07,.62)]
        elif arms=='up': p=[(s*.3,0,1.08),(s*.46,-.03,1.12),(s*.56,-.04,1.3),(s*.53,-.03,1.62),(s*.5,-.02,1.9)]
        elif arms=='point' and s==1: p=[(s*.28,-.02,1.08),(s*.33,-.2,1.1),(s*.27,-.41,1.22),(s*.2,-.59,1.37)]
        elif arms=='swing': p=[(s*.3,0,1.1),(s*.48,-.04,1.02),(s*.66,-.08,1.02),(s*.8,-.1,1.14)]
        else: p=[(s*.3,0,1.1),(s*.39,-.01,.98),(s*.43,-.03,.8),(s*.44,-.07,.62)]
        p=np.array(p);t=np.linspace(0,len(p)-1,14);q=np.stack([np.interp(t,range(len(p)),p[:,i]) for i in range(3)],1)
        for _ in range(3): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        g.tube(q,np.linspace(.105,.085,14),cl,n=n//2);d=q[-1]-q[-2];d/=np.linalg.norm(d);g.ball(q[-1]+d*.09,.082,sk,n=16,m=10)
        if arms=='point' and s==1: g.tube([q[-1]+d*.12,q[-1]+d*.27],.03,sk,n=10)
    # spring neck
    k=(60 if lo else 130);t=np.linspace(0,1,k);H=.3;p=np.stack([.1*np.cos(t*TAU*4.5),.1*np.sin(t*TAU*4.5),TOP-.01+t*H],1);g.tube(p,.021,st,w=t,n=6 if lo else 9)
    hz=TOP+H+.29;R=np.array([.31,.31,.34]);g.ball((0,0,hz),R,sk,w=1.,n=n,m=n//2)
    g.lathe([(.001,hz-.36),(.13,hz-.36),(.15,hz-.33),(.13,hz-.3)],br,w=1.,n=20)
    if kind in('ghutra','check'):
        a=34 if lo else 64;b=22 if lo else 40;t=np.linspace(0,1,b)[:,None];ph=np.linspace(0,1,a)[None]
        zt=np.where(t<.42,hz+.375*np.cos(t/.42*pi/2*.93),hz+.04-(t-.42)/.58*.72);op=np.clip((t-.27)/.16,0,1);op=op*op*(3-2*op)*.98
        th=-pi/2+op+ph*(TAU-2*op);rr=np.where(t<.42,.355*np.sin(np.clip(t/.42,0,1)*pi/2),.355+np.clip((t-.42)/.58,0,1)**1.2*.17);fold=np.clip((t-.45)/.5,0,1)*.035*np.sin(ph*TAU*5.5)
        rr=rr+fold;fr=np.clip(-np.sin(th),0,1);P=np.stack([rr*np.cos(th)*1.0,rr*np.sin(th)*(1+.02*fr),zt-0*ph+np.clip((t-.6)/.4,0,1)*.06*np.cos(ph*TAU*2)],-1)
        U=np.stack([ph*22+0*t,t*13+0*ph,0*t*ph+.5],-1);g.grid(P,sh,1.,U)
        g.grid(P*[.985,.985,1]+[0,0,-.006],sh,1.,U)
        for dz in(.165,.215): g.tube([(.337*cos(q),.337*sin(q)-.0,hz+dz-.02*sin(q)) for q in np.linspace(0,TAU,40)],.026,bl,w=1.,n=8,cap=False)
    elif kind=='kufi': g.lathe([(.318,hz+.09),(.33,hz+.1),(.325,hz+.24),(.31,hz+.33),(.27,hz+.37),(.001,hz+.385)],4,w=1.,n=n);g.lathe([(.332,hz+.1),(.338,hz+.12),(.332,hz+.14)],5,w=1.,n=n)
    else:
        a=n;t=np.linspace(0,1,14)[:,None];ph=np.arange(a)[None]/a*TAU;low=1.05+.75*(.5+.5*np.sin(ph))**.8;an=t*low+.001;P=np.stack([.328*np.sin(an)*np.cos(ph),.328*np.sin(an)*np.sin(ph),hz+.365*np.cos(an)],-1);g.grid(P,ha,1.,cv=True)
    return g,[M[x] for x in S]

class Doll:
    def __init__(s,kind='ghutra',skin='maple',cloth='white',arms='down',lo=False,at=(0,0),yaw=0.,size=1.,seed=0):
        g,ms=man(kind,skin,cloth,arms,lo);s.o=mesh('d',g,ms);s.V,s.W,_=g.arr();s.at=np.array(at,float);s.yaw=yaw;s.size=size;s.seed=seed;s.arms=arms
    def pose(s,bend=0.,wave=0.,ph=0.,fwd=0.,roll=0.,pitch=0.,turn=0.,bob=0.,lag=0.,z=0.):
        """bend/fwd: total body angle; roll/pitch/turn: head; bob: spring stretch"""
        V,W=s.V,s.W;G=np.linspace(0,2.2,111);k=np.clip((G-.1)/(TOP-.1),0,None);sat=np.minimum(k,1);kk=sat**1.25
        a=bend*kk+wave*np.sin(sat*pi*1.6+ph)*sat;b=fwd*kk;d=G[1]-G[0]
        cx=np.concatenate([[0],np.cumsum(np.sin(a)*np.cos(b)*d)[:-1]]);cy=np.concatenate([[0],np.cumsum(-np.sin(b)*np.cos(a)*d)[:-1]]);cz=np.concatenate([[0],np.cumsum(np.cos(a)*np.cos(b)*d)[:-1]])
        h=V[:,2];A,B=np.interp(h,G,a),np.interp(h,G,b);X,Y=V[:,0],V[:,1]
        P=np.stack([np.interp(h,G,cx)+X*np.cos(A),np.interp(h,G,cy)+Y*np.cos(B),np.interp(h,G,cz)-X*np.sin(A)+Y*np.sin(B)],1)
        i=W>0;hb=TOP
        def rot(ax,t):
            c,q=cos(t),sin(t);return np.array({'x':[[1,0,0],[0,c,-q],[0,q,c]],'y':[[c,0,q],[0,1,0],[-q,0,c]],'z':[[c,-q,0],[q,c,0],[0,0,1]]}[ax])
        at,bt=np.interp(hb,G,a),np.interp(hb,G,b);R=rot('y',at+roll)@rot('x',bt+pitch)@rot('z',turn);c0=np.array([np.interp(hb,G,c) for c in(cx,cy,cz)])
        L=V[i]-[0,0,hb];low=np.clip(1.55-V[i][:,2]+.1,0,1)*(W[i]>=1);L=L+np.stack([lag*low,0*low,0*low],1);L[:,2]+=bob*1.
        Q=c0+L@R.T;s.top=c0+R@np.array([0,0,TOP+.3+.29+.36-hb+bob]);w=W[i][:,None];w=w*w*(3-2*w);P[i]=P[i]*(1-w)+Q*w
        c,q=cos(s.yaw),sin(s.yaw);P=P*s.size;P=np.stack([P[:,0]*c-P[:,1]*q+s.at[0],P[:,0]*q+P[:,1]*c+s.at[1],P[:,2]+z],1)
        s.o.data.vertices.foreach_set('co',P.astype('f').ravel());s.o.data.update()

def mizmar():
    """a wooden reed pipe lying along +x, bell at the +x end"""
    g=Geo();pr=[(.001,-1.72),(.035,-1.72),(.05,-1.5),(.2,-1.49),(.2,-1.44),(.07,-1.43),(.075,-1.3),(.15,-1.28),(.16,-1.2),(.13,-1.18),(.14,-.6),(.165,0),(.2,.5),(.25,.8)];bell=[(.25,.8),(.29,.8),(.3,.86),(.29,.9),(.36,1.1),(.5,1.32),(.7,1.47),(.76,1.5),(.77,1.53),(.74,1.53),(.5,1.38),(.3,1.12),(.2,.8),(.15,.2),(.001,.1)]
    g.lathe(pr,0,n=56);g.lathe(bell,1,n=72)
    for z in(-1.0,.62): r=.15 if z<0 else .222;g.lathe([(r-.02,z-.05),(r+.02,z-.03),(r+.02,z+.03),(r-.02,z+.05)],1,n=48)
    for i in range(6): z=-.8+i*.23;r=.137+.05*(z+.8)/1.3+.012;g.ball((0,r-.012,z),(.05,.02,.05),2,n=16,m=10)
    V,_,U=g.arr();R=lambda P:np.stack([P[:,2],-P[:,0],P[:,1]],1);g.v=[R(V)];g.u=[R(V)]
    return mesh('miz',g,[M['reed'],M['brass'],M['hole']])
