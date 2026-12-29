# everything made of wool: plied stitches, loose thread, the tree and the prayer rug
import bpy,os,math,numpy as np
from math import pi,sin,cos
TAU=2*pi
def lin(h): return np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5)])
S=bpy.context.scene
def link(o): S.collection.objects.link(o);return o
def raw(V,F,m,col=None,smooth=True,old=None):
    """fast mesh from arrays (quads)"""
    me=bpy.data.meshes.new('y');n=len(F);me.vertices.add(len(V));me.vertices.foreach_set('co',np.asarray(V,'f4').ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',np.asarray(F,'i4').ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype='i4')*4);me.polygons.foreach_set('use_smooth',np.full(n,smooth))
    if col is not None: a=me.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).astype('f4').ravel())
    me.update(calc_edges=True);me.materials.append(m)
    if old is None: return link(bpy.data.objects.new('y',me))
    q=old.data;old.data=me;bpy.data.meshes.remove(q);return old
def tubes(P,r,k=6):
    """P: strands x points x 3 -> verts, faces"""
    P=np.asarray(P,float)
    if P.ndim==2:P=P[None]
    r=np.broadcast_to(np.asarray(r,float),P.shape[:2]);d=np.gradient(P,axis=1);d/=np.linalg.norm(d,axis=2,keepdims=True)+1e-9
    up=np.where(np.abs(d[...,2:])>.9,[1.,0,0],[0,0,1.]);a=np.cross(up,d);a/=np.linalg.norm(a,axis=2,keepdims=True)+1e-9;b=np.cross(d,a);q=np.arange(k)/k*TAU
    V=(P[:,:,None]+(a[:,:,None]*np.cos(q)[:,None]+b[:,:,None]*np.sin(q)[:,None])*r[:,:,None,None]).reshape(-1,3);s,n=P.shape[:2]
    i=np.arange(s)[:,None,None]*n*k;j=np.arange(n-1)[None,:,None]*k;u=np.arange(k)[None,None];w=(u+1)%k
    F=np.stack([i+j+u,i+j+w,i+j+k+w,i+j+k+u],-1).reshape(-1,4);return V,F
def ply(P,r,pitch,k=6,n=3,ph=0.):
    """n twisted plies along a path"""
    P=np.asarray(P,float);d=np.gradient(P,axis=0);L=np.linalg.norm(d,axis=1);s=np.cumsum(L)-L[0];d/=L[:,None]+1e-9;up=np.where(np.abs(d[:,2:])>.93,[1.,0,0],[0,0,1.]);a=np.cross(up,d);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(d,a)
    Q=[]
    for i in range(n): w=(s[:]+ph)/pitch*TAU+i*TAU/n;Q.append(P+(a*np.cos(w)[:,None]+b*np.sin(w)[:,None])*r*.52)
    return tubes(np.array(Q),r*.60,k)
def wool(name='w',inst=True,emit=False,rough=.9):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links;p=n['Principled BSDF'];at=n.new('ShaderNodeAttribute');at.attribute_name='col';at.attribute_type='INSTANCER' if inst else 'GEOMETRY'
    if emit: L.new(at.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1;p.inputs['Base Color'].default_value=(.35,.3,.22,1);p.inputs['Roughness'].default_value=.3;return m
    tc=n.new('ShaderNodeNewGeometry');nz=n.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=260;nz.inputs['Detail'].default_value=2;L.new(tc.outputs['Position'],nz.inputs['Vector']);mx=n.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.55;L.new(at.outputs['Color'],mx.inputs[6]);rp=n.new('ShaderNodeMapRange');rp.inputs[1].default_value=.3;rp.inputs[2].default_value=.7;rp.inputs[3].default_value=.45;rp.inputs[4].default_value=1.35;L.new(nz.outputs[0],rp.inputs[0]);cb=n.new('ShaderNodeCombineColor');[L.new(rp.outputs[0],cb.inputs[i]) for i in range(3)];L.new(cb.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=rough;p.inputs['Sheen Weight'].default_value=.35;p.inputs['Sheen Roughness'].default_value=.4;p.inputs['Specular IOR Level'].default_value=.15;return m
def stitch(k=7,n=9):
    """one knitted V, x along the row, y up the column, z out of the cloth; size 1"""
    V=[];F=[];o=0
    for sx in(-1,1):
        C=np.array([(.03,-.52,-.16),(.10,-.34,.02),(.21,-.05,.13),(.27,.25,.13),(.27,.52,.03),(.20,.72,-.12)]);u=np.linspace(0,len(C)-1,n);P=np.stack([np.interp(u,range(len(C)),C[:,i]) for i in range(3)],1);P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4;P[:,0]*=sx
        v,f=ply(P,.215,.85*sx,k);V.append(v);F.append(f+o);o+=len(v)
    return np.concatenate(V),np.concatenate(F)
class Cloud:
    """instances of one mesh on points, each with its own rotation, size and colour"""
    def __init__(s,src,m):
        s.src=src;src.hide_render=True;s.me=bpy.data.meshes.new('c');s.o=link(bpy.data.objects.new('c',s.me));g=bpy.data.node_groups.new('g','GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes.new;L=g.links.new
        i=N('NodeGroupInput');o=N('NodeGroupOutput');p=N('GeometryNodeInstanceOnPoints');ob=N('GeometryNodeObjectInfo');ob.inputs['Object'].default_value=src;ob.inputs['As Instance'].default_value=True;L(i.outputs[0],p.inputs['Points']);L(ob.outputs['Geometry'],p.inputs['Instance'])
        r=N('GeometryNodeInputNamedAttribute');r.data_type='FLOAT_VECTOR';r.inputs['Name'].default_value='rot';e=N('FunctionNodeEulerToRotation');L(r.outputs[0],e.inputs[0]);L(e.outputs[0],p.inputs['Rotation']);c=N('GeometryNodeInputNamedAttribute');c.data_type='FLOAT_VECTOR';c.inputs['Name'].default_value='scl';L(c.outputs[0],p.inputs['Scale']);L(p.outputs[0],o.inputs[0]);q=s.o.modifiers.new('n','NODES');q.node_group=g
    def set(s,P,R,Z,C):
        n=len(P);me=s.me;me.clear_geometry()
        if n==0: return
        me.vertices.add(n);me.vertices.foreach_set('co',np.asarray(P,'f4').ravel())
        for k,t,v in(('rot','FLOAT_VECTOR',R),('scl','FLOAT_VECTOR',Z),('col','FLOAT_COLOR',np.concatenate([C,np.ones((n,1))],1))):
            a=me.attributes.get(k) or me.attributes.new(k,t,'POINT');a.data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'color',np.asarray(v,'f4').ravel())
        me.update()
def euler(X,Y,Z):
    """columns -> XYZ euler"""
    return np.stack([np.arctan2(Y[:,2],Z[:,2]),-np.arcsin(np.clip(X[:,2],-1,1)),np.arctan2(X[:,1],X[:,0])],1)
RED,GRN,GRD,CRM,GLD,WIN,SAGE=[lin(x) for x in('#C3202C','#1F7A3E','#12502B','#F0E3C8','#E2A02E','#5E1226','#4F9A5A')]
PAL=[GRN,CRM,RED,GLD,GRN,RED,CRM,GLD]
def flow(s):
    """colour along the thread, in stretches"""
    k=s/.42;i=np.floor(k).astype(int);f=np.clip((k-i-.75)/.25,0,1)[:,None];P=np.array(PAL);return P[i%len(P)]*(1-f)+P[(i+1)%len(P)]*f
# ---------------------------------------------------------------- tree
TIER=[(.34,1.00,.98,.60),(.98,.80,1.52,.44),(1.52,.62,2.02,.29),(2.02,.45,2.62,.035)]
class Tree:
    w=.036;h=.033
    def __init__(s,src,m,mb):
        P=[];K=[]
        for i,(z0,r0,z1,r1) in enumerate(TIER): 
            for u in np.linspace(0,1,12): P.append((r0+(r1-r0)*(u*.62+.38*u**.6),z0+(z1-z0)*u));K.append(i)
        P=np.array(P);d=np.linalg.norm(np.diff(P,axis=0),axis=1);A=np.concatenate([[0],np.cumsum(d)]);s.P=P;s.A=A;s.L=A[-1];s.edge=[A[12*i] for i in range(4)]
        rows=int(s.L/s.h);a=[];o=[];rng=np.random.default_rng(5)
        for j in range(rows):
            r=np.interp(j*s.h,A,P[:,0]);n=max(5,round(TAU*r/s.w));q=np.arange(n)/n;a.append(q*TAU);o.append((j+q)*s.h)
        a=np.concatenate(a);o=np.minimum(np.concatenate(o),s.L);s.s=o;s.a=a;r,z=[np.interp(o,A,P[:,i]) for i in(0,1)];e=.004;dr,dz=[np.interp(o+e,A,P[:,i])-np.interp(o-e,A,P[:,i]) for i in(0,1)];l=np.hypot(dr,dz)+1e-9;dr/=l;dz/=l
        ca,sa=np.cos(a),np.sin(a);s.p=np.stack([r*ca,r*sa,z],1);X=np.stack([-sa,ca,0*a],1);Y=np.stack([dr*ca,dr*sa,dz],1);Z=np.cross(X,Y);s.Z=Z;s.r=euler(X,Y,Z);n=len(a);s.n=n;sz=np.minimum(s.w*1.04,TAU*r/np.maximum(5,np.round(TAU*r/s.w))*1.04)
        s.z=np.stack([sz,np.full(n,s.h*1.02),np.full(n,s.w)],1);t=rng.random(n)[:,None];s.c=GRN*(.80+.35*t)
        for i,E in enumerate(s.edge):
            k=(o-E)/s.h;b=(k>=1.)&(k<3.);s.c[b]=CRM*(.9+.12*t[b]);b=(k>=3)&(k<5);s.c[b]=GRD*(.9+.3*t[b])
        s.cl=Cloud(src,m);s.back=mb;s.in_=None
    def at(s,o,a,out=0.):
        r,z=[np.interp(o,s.A,s.P[:,i]) for i in(0,1)];return np.array([(r+out)*cos(a),(r+out)*sin(a),z])
    def set(s,lim,seq=False):
        """lim: knitted length. seq: stitch by stitch round the row, otherwise the whole row swells in"""
        k=np.clip((lim-s.s)/(s.h*.05),0,1) if seq else np.clip((lim-np.floor(s.s/s.h)*s.h)/s.h,0,1);i=k>.02;Z=s.z[i]*(.25+.75*k[i])[:,None];s.cl.set(s.p[i],s.r[i],Z,s.c[i])
        o=np.linspace(0,max(lim-s.h*1.2,.001),50);r,z=[np.interp(o,s.A,s.P[:,j]) for j in(0,1)];q=np.arange(64)/64*TAU;V=np.stack([(r[:,None]-.012)*np.cos(q),(r[:,None]-.012)*np.sin(q),np.repeat(z[:,None],64,1)],-1).reshape(-1,3);a=np.arange(49)[:,None]*64;b=np.arange(64)[None];c=(b+1)%64;F=np.stack([a+b,a+c,a+64+c,a+64+b],-1).reshape(-1,4);s.in_=raw(V,F,s.back,old=s.in_)
# ---------------------------------------------------------------- prayer rug
RC,RR=85,126;RW=1.12;RS=RW/RC;RH=RR*RS
def rugmap():
    """own design: arch, hanging lamp, two columns, eight-point stars in the border. row 0 = top"""
    M=np.zeros((RR,RC),int);C=[RED,CRM,GLD,GRN,GRD,WIN];y,x=np.mgrid[0:RR,0:RC];X=np.abs(x-42);d=np.minimum(np.minimum(x,RC-1-x),np.minimum(y,RR-1-y));M[:]=0
    M[d<2]=5;M[(d==2)]=1;M[d==14]=2;M[(d==15)]=1;M[d==16]=2;M[d>16]=5
    def star(cy,cx,r=5):
        dy,dx=np.abs(y-cy),np.abs(x-cx);s=(np.maximum(dx,dy)<=r-1)|(dx+dy<=r+1);t=(np.maximum(dx,dy)<=r-3)|(dx+dy<=r-2);M[s&(d>2)&(d<14)]=2;M[t&(d>2)&(d<14)]=1;M[(dx+dy<=1)]=4
    for i in range(6): star(8,8+i*13.8//1)if 0 else star(8,round(8+i*13.8));star(RR-9,round(8+i*13.8))
    for i in range(1,8): star(round(8+i*13.625),8);star(round(8+i*13.625),RC-9)
    # field with the arch
    top=22;h=np.where(X<=22,top+34*(1-np.sqrt(np.clip(1-(X/23.)**2,0,1)))**1.0*.9+ (X**1.25)*.12,999);inside=(y>=h)&(X<=22)&(d>17)&(y<RR-18);edge=inside&~((y>=h+3)&(X<=20)&(y<RR-20));M[inside]=3;M[edge]=2
    M[(d>17)&(X<=24)&(X>22)&(y>56)&(y<RR-18)]=1
    # stars in the corners above the arch
    for cy,cx in((24,23),(24,RC-24),(34,20),(34,RC-21)):
        dy,dx=np.abs(y-cy),np.abs(x-cx);M[(dx+dy<=3)&(M==5)]=2;M[(dx+dy<=1)]=1
    # lamp on its chain
    ch=(X==0)&(y>=24)&(y<46);M[ch&(y%3!=2)]=2
    prof={46:2,47:4,48:5,49:3,50:3,51:4,52:6,53:8,54:9,55:10,56:10,57:10,58:9,59:8,60:6,61:4,62:3,63:4,64:5}
    for r,wd in prof.items(): M[r][X[r]<=wd]=2
    for r in range(52,61): M[r][X[r]<=prof[r]-3]=0
    for r in range(54,59): M[r][X[r]<=3]=1
    # columns
    for r in range(58,RR-20): M[r][(X[r]>=15)&(X[r]<=17)]=1
    for r in(56,57,RR-22,RR-21): M[r][(X[r]>=13)&(X[r]<=19)]=2
    # small vine below the lamp
    for r in range(72,RR-24):
        M[r][X[r]==0]=2;k=(r-72)%9;M[r][(X[r]==9-k)&(k<=8)&(k>=2)]=2
        if k==1: M[r][(X[r]>=8)&(X[r]<=9)]=0
    return np.array(C)[M]
class Rug:
    def __init__(s,src,m,mb,cx,cy,z=.012):
        """top edge toward +x (away from the tree); rows run along y"""
        s.cx,s.cy,s.z0=cx,cy,z;c=rugmap();r,k=np.mgrid[0:RR,0:RC];sn=np.where(r%2==0,k,RC-1-k);o=np.argsort((r*RC+sn).ravel());s.row=r.ravel()[o];s.col=k.ravel()[o];rng=np.random.default_rng(3);s.p=s.pos(s.row,s.col)+np.stack([0*o,0*o,rng.normal(0,.0006,len(o))],1)
        n=len(o);s.n=n;s.r=euler(np.tile([0,-1.,0],(n,1)),np.tile([1.,0,0],(n,1)),np.tile([0,0,1.],(n,1)));s.sz=np.full((n,3),RS*1.03);s.c=c.reshape(-1,3)[o]*(.86+.26*rng.random((n,1)));s.cl=Cloud(src,m);s.mb=mb;s.bk=None
        P=[];Q=[]
        for e,L in((1,P),(-1,Q)):
            for j in range(RC):
                y=cy-(j-42)*RS;x=cx+e*RH/2;l=.075+.02*rng.random();b=rng.normal(0,.012);u=np.linspace(0,1,7);L.append(np.stack([x+e*l*u,y+b*u**2+.004*np.sin(u*5+j),z+.004+.006*np.sin(u*pi)-.008*u],1))
        s.ft=s.fr(P,m);s.fb=s.fr(Q,m)
    def fr(s,P,m):
        V,F=tubes(np.array(P),np.tile(np.linspace(.0055,.004,7),(len(P),1)),6);return raw(V,F,FW,np.tile(CRM*.95,(len(V),1)))
    def pos(s,row,col): return np.stack([s.cx+RH/2-(np.asarray(row)+.5)*RS,s.cy-(np.asarray(col)-42)*RS,np.full(np.shape(row),s.z0)],-1).astype(float)
    def set(s,q):
        """q: knitted share 0..1; returns the working point"""
        n=int(round(q*s.n));k=np.clip((n-np.arange(s.n))/5,0,1)[:n];s.cl.set(s.p[:n],s.r[:n],s.sz[:n]*(.4+.6*k)[:,None],s.c[:n]);s.ft.hide_render=n<RC;s.fb.hide_render=n<s.n
        a=s.cx+RH/2;b=a-max((n//RC)*RS,1e-4);w=RW/2-.004;s.bk=raw([(a,s.cy-w,.006),(b,s.cy-w,.006),(b,s.cy+w,.006),(a,s.cy+w,.006)],[(0,1,2,3)],s.mb,old=s.bk);i=min(max(n-1,0),s.n-1);return s.p[i].copy()
FW=wool('thread',False)
class Thread:
    def __init__(s,r=.011): s.r=r;s.o=None
    def set(s,P,fl=0.,col=None,pitch=None,rad=None,ds=None):
        P=np.asarray(P,float);d=np.linalg.norm(np.diff(P,axis=0),axis=1);A=np.concatenate([[0],np.cumsum(d)]);r=rad or s.r;n=max(8,int(A[-1]/(ds or r*.9)));u=np.linspace(0,A[-1],n);Q=np.stack([np.interp(u,A,P[:,i]) for i in range(3)],1)
        for _ in range(2): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
        V,F=ply(Q,r,pitch or r*7,6,3,-fl);c=np.tile(col,(n,1)) if col is not None else flow(u-fl);C=np.tile(np.repeat(c,6,0),(3,1));s.o=raw(V,F,FW,C,old=s.o);return A[-1]
def spline(K,n=24):
    """catmull-rom through key points"""
    K=np.asarray(K,float);K=np.concatenate([[2*K[0]-K[1]],K,[2*K[-1]-K[-2]]]);O=[]
    for i in range(1,len(K)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None];a,b,c,d=K[i-1:i+3];O.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(O+[K[-2:-1]])
def pompom(r=1.,n=900):
    rng=np.random.default_rng(1);k=np.arange(n)+.5;ph=np.arccos(1-2*k/n);th=pi*(1+5**.5)*k;D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1);L=r*(.92+.13*rng.random(n));T=rng.normal(0,.16,(n,3));P=np.stack([D*.45*r,D*.75*r+T*.1*r,D*L[:,None]+T*.45*r],1);return tubes(P,np.tile(np.array([.05,.052,.030])*r,(n,1)),5)
def star5(r,ri=.44): return [((r if i%2==0 else r*ri)*sin(i*pi/5),(r if i%2==0 else r*ri)*cos(i*pi/5)) for i in range(10)]
