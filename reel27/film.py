# a miniature world of floating islands, one unbroken camera move.  python3 film.py <dir> <start> <stop> <step> [scale] [samples]  or  t=1.2,3.4
import bpy,sys,os,time,json,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
import men
from men import Body,rot,stand
from timing import T as K,FR
from math import sin,cos,pi
from mathutils import Vector
FPS=30;TAU=2*pi
cl=lambda x:max(0.,min(1.,x));pr=lambda t,a,b:cl((t-a)/(b-a));io=lambda x:x*x*(3-2*x);eo=lambda x:1-(1-x)**3;lerp=lambda a,b,q:a+(b-a)*q;rnd=lambda i:(math.sin(i*127.1+3.7)*43758.5453)%1
def back(x,s=1.9): x=cl(x)-1;return x*x*((s+1)*x+s)+1
def lin(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5))
Q=(int(sys.argv[6]) if len(sys.argv)>6 else 12,int(sys.argv[5]) if len(sys.argv)>5 else 66)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def setup():
    r=S.render;r.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=Q[0];c.use_adaptive_sampling=False;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_quality=os.environ.get('DN','BALANCED');c.max_bounces=int(os.environ.get('MB','3'));c.diffuse_bounces=int(os.environ.get('MB','3'))-1;c.glossy_bounces=1;c.transmission_bounces=1;c.transparent_max_bounces=16;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=2.5;c.sample_clamp_direct=12;c.light_sampling_threshold=.03
    r.use_persistent_data=True;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=Q[1];r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','4'));r.fps=FPS;r.use_motion_blur=True;r.motion_blur_shutter=.45
    i=r.image_settings;i.file_format='OPEN_EXR';i.color_depth='16';i.exr_codec='DWAA'
setup()
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;WB=W.node_tree.nodes['Background']
def link(o): S.collection.objects.link(o);return o
# ---- materials
MS={}
def mat(col,rough=.75,metal=0.,bump=.12,scale=9.,emit=0.,coat=0.,ecol=None):
    k=(col,rough,metal,bump,scale,emit,coat,ecol)
    if k in MS: return MS[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links;p=n['Principled BSDF'];p.inputs['Base Color'].default_value=(*lin(col),1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Coat Weight'].default_value=coat
    if emit: p.inputs['Emission Color'].default_value=(*lin(ecol or col),1);p.inputs['Emission Strength'].default_value=emit
    if bump: t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=4;c=n.new('ShaderNodeTexCoord');L.new(c.outputs['Object'],t.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.06;L.new(t.outputs[0],b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal'])
    MS[k]=m;return m
def lamp(col,base='#3A2A18'):
    """own emissive material whose strength is animated"""
    m=bpy.data.materials.new('e');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*lin(base),1);p.inputs['Roughness'].default_value=.35;p.inputs['Emission Color'].default_value=(*lin(col),1);m['e']=1;return m
def glow(m,v): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
class Ghost:
    """golden glass that gathers from dust and scatters again: what never happened"""
    def __init__(s,col='#FFB02E'):
        m=s.m=bpy.data.materials.new('g');m.use_nodes=True;t=m.node_tree;t.nodes.clear();n=t.nodes.new;L=t.links.new
        o=n('ShaderNodeOutputMaterial');mx=n('ShaderNodeMixShader');tr=n('ShaderNodeBsdfTransparent');ad=n('ShaderNodeAddShader');em=n('ShaderNodeEmission');df=n('ShaderNodeBsdfPrincipled');df.inputs['Base Color'].default_value=(*lin('#F2A52B'),1);df.inputs['Metallic'].default_value=.8;df.inputs['Roughness'].default_value=.28
        em.inputs[0].default_value=(*lin(col),1);lw=n('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;mu=n('ShaderNodeMath');mu.operation='MULTIPLY_ADD';L(lw.outputs['Facing'],mu.inputs[0]);mu.inputs[1].default_value=1.15;mu.inputs[2].default_value=.05;L(mu.outputs[0],em.inputs[1]);L(df.outputs[0],ad.inputs[0]);L(em.outputs[0],ad.inputs[1])
        tc=n('ShaderNodeNewGeometry');nz=n('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=7;nz.inputs['Detail'].default_value=3;L(tc.outputs['Position'],nz.inputs['Vector']);s.v=n('ShaderNodeMath');s.v.operation='MULTIPLY_ADD';L(nz.outputs[0],s.v.inputs[0]);s.v.inputs[1].default_value=-9
        c=n('ShaderNodeClamp');L(s.v.outputs[0],c.inputs[0]);L(c.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(ad.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0])
    def set(s,a): s.v.inputs[2].default_value=lerp(1.6,7.6,a)
# ---- geometry
class Grp:
    def __init__(s,at=(0,0,0)): s.o=link(bpy.data.objects.new('g',None));s.o.location=at;s.k=[]
    def add(s,*os_):
        for o in os_: o.parent=s.o;s.k.append(o)
        return os_[0]
    def show(s,v):
        for o in s.k:
            if o.hide_render==v: o.hide_render=not v
    def all(s): return s.k
def mesh(V,F,m,smooth=False,bev=0,seg=2,mi=None):
    me=bpy.data.meshes.new('o');me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F])
    for q in (m if isinstance(m,list) else [m]): me.materials.append(q)
    if mi is not None: me.polygons.foreach_set('material_index',np.array(mi,'i'))
    me.polygons.foreach_set('use_smooth',np.full(len(F),smooth));me.update();o=link(bpy.data.objects.new('o',me))
    if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE'
    return o
def box(c,h,m,bev=.03):
    V=[(c[0]+i*h[0],c[1]+j*h[1],c[2]+k*h[2]) for i in(-1,1) for j in(-1,1) for k in(-1,1)];return mesh(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False,bev)
def rev(prof,m,n=48,at=(0,0,0),smooth=True,wob=None):
    a=np.arange(n)/n*TAU;V=[(at[0]+r*(1+(wob(q,z) if wob else 0))*cos(q),at[1]+r*(1+(wob(q,z) if wob else 0))*sin(q),at[2]+z) for r,z in prof for q in a];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
    o=mesh(V,F,m,smooth)
    if smooth: e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=.7
    return o
def tube(P,r,m,n=8):
    V=[];F=[];P=[Vector(p) for p in P]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();a=d.orthogonal().normalized() if i==0 else (a-d*a.dot(d)).normalized();b=d.cross(a);V+=[p+(a*cos(j/n*TAU)+b*sin(j/n*TAU))*r for j in range(n)]
    for i in range(len(P)-1): F+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    return mesh(V,F,m,True)
def prism(P,y0,y1,m,bev=.02):
    """outline in x,z pushed along y"""
    n=len(P);return mesh([(x,y0,z) for x,z in P]+[(x,y1,z) for x,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m,False,bev)
def ball(r,m,at=(0,0,0),n=20,s=(1,1,1)): 
    o=rev([(max(.0005,r*sin(i/12*pi)),-r*cos(i/12*pi)) for i in range(13)],m,n);o.location=at;o.scale=s;return o
def inst(src,at,sc=1,rz=0): o=link(bpy.data.objects.new('i',src.data));o.location=at;o.scale=(sc,)*3 if not isinstance(sc,tuple) else sc;o.rotation_euler=(0,0,rz);[setattr(o.modifiers.new(q.name,q.type),'split_angle',.7) for q in src.modifiers if q.type=='EDGE_SPLIT'];return o
def arch(w,h,n=10): # pointed arch outline, base at 0
    r=w*.62;P=[(-w/2,0),(w/2,0),(w/2,h*.6)];c=w/2-r
    for i in range(1,n+1): a=i/n*math.acos(-c/r if abs(c/r)<=1 else 0);P.append((c+r*cos(a),h*.6+r*sin(a)))
    for i in range(n-1,-1,-1): a=i/n*math.acos(-c/r if abs(c/r)<=1 else 0);P.append((-c-r*cos(a),h*.6+r*sin(a)))
    return P
def crescent(r,th,m,at=(0,0,0),d=.42,k=.80):
    """opens to the right-up like a young moon, stands in x,z"""
    a0=math.acos((d*d+1-k*k)/(2*d));A=np.linspace(a0,TAU-a0,34);x0,z0=cos(a0),sin(a0);b0=math.atan2(z0,x0-d);B=np.linspace(TAU-b0,b0,34)[1:-1];P=[(r*cos(a),r*sin(a)) for a in A]+[(r*(d+k*cos(b)),r*k*sin(b)) for b in B]
    o=prism(P,-th/2,th/2,m,min(.02,th*.25));o.location=at;o.rotation_euler=(0,-.55,0);return o
F_AR=None
def glyph(txt,size,depth,m,at,font=None,res=4):
    c=bpy.data.curves.new('t','FONT');c.body=txt;c.size=size;c.extrude=depth;c.bevel_depth=size*.018;c.bevel_resolution=1;c.align_x='CENTER';c.align_y='BOTTOM_BASELINE';c.resolution_u=res
    if font: c.font=font
    dg=bpy.context.evaluated_depsgraph_get();o=link(bpy.data.objects.new('t',c));dg.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);me.materials.clear();me.materials.append(m);o=link(bpy.data.objects.new('t',me));o.location=at;o.rotation_euler=(pi/2,0,0);return o
FONT=bpy.data.fonts.load(D+'/fonts/a.ttf');FONTL=bpy.data.fonts.load(D+'/fonts/l.ttf')
GOLD=mat('#D9A441',.24,1.,.03,30);GOLDD=mat('#A87428',.3,1.,.04,30);IVORY=mat('#EFE6D6',.7);IV2=mat('#DCCDB4',.75);EM=mat('#0F6B52',.45,0,.06,14,0,.3);EMD=mat('#0A4A3B',.5);WOOD=mat('#7A4A2C',.6,0,.25,20);WOODD=mat('#4C2C1C',.6,0,.25,20);WHITE=mat('#F4F1EA',.8);STONE=mat('#CDBB9E',.85,0,.3,5);DARK=mat('#1C2530',.5)
def island(at,r,top,rim,under='#B79C7C',seed=0):
    g=Grp(at);w=lambda q,z:.045*sin(3*q+seed)+.03*sin(5*q+2.1*seed+z*1.5)+(.05*sin(9*q+z*3+seed) if z<-.7 else 0)
    g.add(rev([(.001,0),(r*.6,0),(r*.985,0),(r,-.03),(r*1.0,-.16)],mat(top,.9,0,.35,4),72,wob=w),rev([(r,-.15),(r*1.012,-.17),(r*1.012,-.42),(r*.99,-.5)],mat(rim,.7),72,wob=w),rev([(r*.99,-.48),(r*.93,-1.0),(r*.74,-1.9),(r*.5,-2.8),(r*.24,-3.7),(.01,-4.3)],mat(under,.95,0,.9,1.1),72,wob=w))
    return g
def lantern(m,sc=1.,frame=None):
    """a fanous; hangs from its origin; returns [frame, glass]"""
    f=frame or GOLD;n=6
    fr=rev([(.012,0),(.02,-.05),(.07,-.09),(.03,-.13),(.10,-.20),(.17,-.27),(.175,-.30),(.15,-.31),(.15,-.312)],f,n,smooth=False);bt=rev([(.13,-.62),(.17,-.63),(.175,-.67),(.10,-.72),(.03,-.76),(.001,-.80)],f,n,smooth=False);gl=rev([(.14,-.31),(.155,-.46),(.125,-.62)],m,n,smooth=False)
    bars=[tube([(1.05*.14*cos(a),1.05*.14*sin(a),-.31),(1.05*.156*cos(a),1.05*.156*sin(a),-.46),(1.05*.127*cos(a),1.05*.127*sin(a),-.62)],.010,f,5) for a in np.arange(6)/6*TAU]
    bpy.ops.object.select_all(action='DESELECT')
    for o in[fr,bt]+bars:o.select_set(True)
    bpy.context.view_layer.objects.active=fr;bpy.ops.object.join();return fr,gl
def hang(g,src,at,sc): 
    L=[]
    for s in src: o=link(bpy.data.objects.new('l',s.data));o.location=at;o.scale=(sc,)*3;g.add(o);L.append(o)
    return L
def sag(a,b,d,n=16): a,b=np.array(a,float),np.array(b,float);u=np.linspace(0,1,n);return [tuple(a+(b-a)*q-np.array([0,0,4*d*q*(1-q)])) for q in u]
def pt(l,col,r=.15): d=bpy.data.lights.new('p','POINT');d.color=col;d.energy=0;d.shadow_soft_size=r;o=link(bpy.data.objects.new('p',d));o.location=l;return o
AMB=(1,.55,.20)
# ---- people
def cloth(c,k=1): return mat(c,.85,0,.10,22)
SK=['#9A6A48','#7E5136','#B98660']
def dress(robe,skin=0,ghutra='#F3EFE6',agal='#16130F',beard='#1B1310',hair='#1A1210',shirt=None,trouser='#2C3442',kufi='#F3EFE6'):
    r=cloth(robe);return dict(sleeve=r,collar=r,robe=r,shirt=cloth(shirt or robe),trouser=cloth(trouser),shoe=cloth('#3A261A'),skin=mat(SK[skin],.55,0,.02),beard=cloth(beard),hair=cloth(hair),ghutra=cloth(ghutra),agal=cloth(agal),kufi=cloth(kufi))
men.PART['monk']=['robe','sleeve','collar','shoe','skin'];men.PART['plain']=['shirt','trouser','shoe','skin','hair'];men.PART['bearded']=['shirt','trouser','shoe','skin','beard','kufi']
def headpose(R):
    T=[None]*17;O=[None]*17
    for i in range(5):
        r=R.get(i);r=np.eye(3) if r is None else r
        if men.P[i]<0:T[i]=r;O[i]=men.J[0].copy()
        else:q=men.P[i];T[i]=T[q]@r;O[i]=O[q]+T[q]@(men.J[i]-men.J[q])
    return T[4],O[4]
C3=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
from mathutils import Matrix
class Man:
    def __init__(s,g,kind,d,at,face=0.,lo=True,sc=1.): s.b=Body(kind,d,lo);s.o=link(bpy.data.objects.new('h',s.b.mesh()));g.add(s.o);s.o.location=at;s.o.rotation_euler=(0,0,face);s.o.scale=(sc,)*3;s.R=stand();s.hat=None
    def set(s,R=None,hip=(0,0,0)): s.R=R or stand();s.hip=hip;s.b.set(s.o.data,s.R,hip)
    def wear(s,q,up=0.,tilt=0.):
        """party hat: q size 0-1, up lifts it off the head"""
        if s.hat is None: return
        T,O=headpose(s.R);O=O+np.array(getattr(s,'hip',(0,0,0)));p=C3@(O+T@np.array([0,.235+up,-.012]));A=Matrix((C3@T@C3.T).tolist()).to_4x4();h=s.hat;h.parent=s.o;h.matrix_parent_inverse=Matrix();h.matrix_basis=Matrix.Translation(p.tolist())@A@Matrix.Rotation(tilt,4,'Y')@Matrix.Scale(max(q,1e-3),4);h.hide_render=q<.01
def walk(p,a=1.):
    s=sin(p);R=stand();up=lambda x:max(0,x);R[11]=rot(-.42*a*s,0,0);R[14]=rot(.42*a*s,0,0);R[12]=rot(.75*a*up(cos(p)),0,0);R[15]=rot(.75*a*up(-cos(p)),0,0);R[5]=rot(.45*a*s,0,-.22);R[8]=rot(-.45*a*s,0,.22);R[6]=rot(-.35,0,0);R[9]=rot(-.35,0,0);R[1]=rot(.05*a,.08*s*a,0);return R,(0,.025*abs(cos(p))*a-.015*a,0)
def breath(t,i=0): R=stand();R[2]=rot(.015*sin(t*1.7+i),0,0);R[4]=rot(.03*sin(t*.9+i),.12*sin(t*.55+i*2),0);R[5]=rot(.04,0,-.26-.015*sin(t*1.7+i));R[8]=rot(.04,0,.26+.015*sin(t*1.7+i));return R
def cheer(t,i,a=1.): s=sin(t*8+i*1.3);R=stand();R[5]=rot(-2.5*a,0,-.26-.12*s*a);R[8]=rot(-2.5*a,0,.26+.12*s*a);R[6]=rot(-.5*a-.2,0,0);R[9]=rot(-.5*a-.2,0,0);R[4]=rot(-.15*a,.1*s,0);return R,(0,.05*abs(s)*a,0)
HATC=['#D43B34','#2E74C9','#E8B02E','#8A47B8','#D43B34','#2AA58A','#E0632B','#D43B34']
def hat(i):
    m=mat(HATC[i%8],.5,0,0);o=rev([(.135,0),(.138,.012),(.07,.23),(.004,.46)],m,20);b=ball(.06,WHITE,n=12);b.location=(0,0,.47);st=rev([(.138,-.006),(.146,.014),(.130,.055)],WHITE,20)
    bpy.ops.object.select_all(action='DESELECT');[x.select_set(True) for x in(o,b,st)];bpy.context.view_layer.objects.active=o;bpy.ops.object.join();o.hide_render=True;return o
# ================= the world =================
P0=(0,0,0);PC=(-5.6,11,-.3);PJ=(6.2,16,.3);PB=(-3.2,26,.4);PY=(2.5,-13.5,-.4);MS_=.62
def shingle(m,pts,x0,x1,n): pass
def fir(g,at,h,snow=True,lights=None):
    gr=mat('#1F6B4A',.8,0,.5,16);o=[]
    g.add(rev([(.10*h/3,0),(.09*h/3,.25*h)],WOODD,12,at))
    for i in range(5):
        z=.14*h+i*.165*h;r=(.36-.062*i)*h*.86;w=lambda q,zz,i=i:.10*abs(sin(5.5*q+i))
        g.add(rev([(r*.25,z+.03*h),(r,z),(r*.93,z+.03*h),(r*.45,z+.17*h),(.01,z+.27*h)],gr,44,at,True,w))
        if snow: g.add(rev([(r*.80,z+.085*h),(r*.42,z+.19*h),(.01,z+.285*h)],WHITE,44,at,True,lambda q,zz,i=i:.16*abs(sin(5.5*q+i))))
    if lights:
        b=[ball(.030*h,m,n=12) for m in lights]
        for k in range(54): u=k/54;r=(.36*(1-u)+.03)*h*.84;a=k*2.4;o=inst(b[k%len(b)],(at[0]+r*cos(a),at[1]+r*sin(a),at[2]+(.17+.72*u)*h));g.add(o)
        for x in b:x.location=(0,0,-50)
def windows(g,L,m,frame,w=.34,h=.5,rnd_=False):
    for x,y,z,a in L:
        P=arch(w,h) if rnd_ else [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)];o=prism(P,-.02,.03,m,.0);f=prism([(p[0]*1.22,p[1]*1.1-.035) for p in P],-.0,.05,frame,.012)
        for q in(o,f): q.location=(x,y,z);q.rotation_euler=(0,0,a);g.add(q)
def door(g,x,y,z,w,h,m,frame,ar=False,a=0):
    P=arch(w,h) if ar else [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    for q in(prism([(p[0]*1.2,p[1]*1.08) for p in P],-.03,.06,frame,.015),prism(P,-.06,.02,m,.01),ball(.03,GOLD,(w*.28,-.08,h*.45),8)): 
        if len(q.data.vertices)==13*8: q.location=(x+w*.28,y-.08,z+h*.45)
        else: q.location=(x,y,z);q.rotation_euler=(0,0,a)
        g.add(q)
def gable(g,x,y,w,d,h,rh,wall,roof,ov=.22,z=0,snow=None):
    g.add(prism([(x-w/2,z),(x+w/2,z),(x+w/2,z+h),(x,z+h+rh),(x-w/2,z+h)],y-d/2,y+d/2,wall,.02));k=rh/(w/2);t=.12
    for s in(-1,1): g.add(prism([(x,z+h+rh+t),(x+s*(w/2+ov),z+h-ov*k+t),(x+s*(w/2+ov),z+h-ov*k),(x,z+h+rh)],y-d/2-ov,y+d/2+ov,roof,.03))
    if snow:
        for s in(-1,1): g.add(prism([(x,z+h+rh+t+.13),(x+s*(w/2+ov+.03),z+h-ov*k+t+.09),(x+s*(w/2+ov+.03),z+h-ov*k+t-.02),(x,z+h+rh+t-.02)],y-d/2-ov-.03,y+d/2+ov+.03,snow,.05,))
def fence(g,P,m):
    for i,(x,y) in enumerate(P): g.add(box((x,y,.17),(.03,.03,.19),m,.012))
    for a,b in zip(P,P[1:]):
        if math.dist(a,b)<.7: g.add(tube([(*a,.26),(*b,.26)],.018,m,6),tube([(*a,.13),(*b,.13)],.018,m,6))
def bush(g,x,y,s,c,seed=0):
    m=mat(c,.9,0,.6,12)
    for i in range(4): g.add(ball(.2*s*(.8+.5*rnd(seed+i)),m,(x+.16*s*cos(i*1.6),y+.16*s*sin(i*1.6),.12*s+.06*s*rnd(i+seed*3)),14))
def bridge(a,b,n):
    g=Grp();m=mat('#D8C5A2',.85,0,.3,4);a,b=np.array(a,float),np.array(b,float);d=b-a;ang=math.atan2(d[1],d[0])
    for i in range(n): u=(i+.5)/n;p=a+d*u;o=box((0,0,-.06),(.46*np.linalg.norm(d)/n,.62,.07),m,.04);o.location=(p[0],p[1],p[2]+.35*4*u*(1-u)*.5);o.rotation_euler=(0,-math.atan2((1-2*u)*.7,np.linalg.norm(d)),ang);g.add(o)
    return g
def edge(p,r,q): d=np.array(q[:2])-np.array(p[:2]);d=d/np.linalg.norm(d);return (p[0]+d[0]*r,p[1]+d[1]*r,p[2])
# ---- 1. our island: the mosque and its lanterns
G1=island(P0,4.9,'#E9DDC6','#0F6B52','#B98F68',1.);g=G1
g.add(rev([(4.1,.012),(4.35,.02),(4.4,.01)],EM,72),rev([(1.0,.012),(1.08,.02),(1.12,.01)],GOLDD,48,(0,-2.0,0)))
wL=lamp('#FFB347')
g.add(box((0,1.5,.14),(2.55,1.65,.14),IV2),box((0,1.5,1.25),(2.2,1.35,1.0),IVORY,.04),box((0,1.5,2.32),(2.32,1.47,.07),IV2,.03),box((0,1.5,2.52),(1.35,1.2,.18),IVORY,.03))
for i in range(15): 
    for s in(0,1): g.add(box((-2.1+i*.3,1.5+(-1.40 if s==0 else 1.4),2.47),(.075,.05,.09),IVORY,.02))
g.add(rev([(1.02,0),(1.02,.42),(1.08,.46),(1.08,.52)],IVORY,48,(0,1.5,2.66)))
for i in range(12): a=i/12*TAU;q=prism(arch(.2,.32),-.02,.02,wL,0);q.location=(1.02*sin(a),1.5-1.02*cos(a),2.72);q.rotation_euler=(0,0,a);g.add(q)
dome=[(1.05*(1.0+.09*sin(min(1,u*2.2)*pi))*max(0,1-u**2.3)**.5 if u<1 else .02,1.55*u) for u in np.linspace(0,1,26)]
g.add(rev(dome,EM,64,(0,1.5,3.18)),rev([(.11,0),(.05,.10),(.10,.18),(.03,.27),(.06,.33),(.015,.40),(.012,.62)],GOLD,24,(0,1.5,4.70)));g.add(crescent(.19,.05,GOLD,(0,1.5,5.48)))
for i in range(16): 
    a=i/16*TAU;g.add(tube([(1.012*r*sin(a),1.5-1.012*r*cos(a),3.18+z) for r,z in dome[:-2]],.014,GOLD,5))
for s in(-1,1):
    x=s*2.75;y=.9;g.add(box((x,y,.55),(.36,.36,.55),IVORY,.03),rev([(.27,0),(.235,2.6),(.42,2.75),(.42,2.86),(.40,2.86)],IVORY,8,(x,y,1.1),False),rev([(.40,0),(.40,.20),(.37,.20),(.37,0)],GOLDD,8,(x,y,3.94),False),rev([(.21,0),(.19,.95),(.30,1.05),(.30,1.1)],IVORY,8,(x,y,3.92),False),rev([(.27,0),(.25,.25),(.11,.65),(.02,.9)],EM,24,(x,y,5.02)),rev([(.05,0),(.02,.1),(.045,.17),(.01,.24),(.01,.42)],GOLD,16,(x,y,5.86)));g.add(crescent(.12,.035,GOLD,(x,y,6.39)))
door(g,0,.13,.28,.95,1.75,WOOD,EM,True);windows(g,[(x,.13,.75,0) for x in(-1.65,-1.05,1.05,1.65)],wL,GOLDD,.34,.85,True);windows(g,[(s*2.22,y,.75,s*pi/2) for s in(-1,1) for y in(.9,1.6,2.3)],wL,GOLDD,.34,.85,True)
for i in range(3): g.add(box((0,-.28-.16*i,.23-.075*i),(.85+.1*i,.14,.04),IV2,.015))
for x,y in((-3.9,-1.),(3.95,-.6),(-3.7,2.4),(3.7,2.6)):
    g.add(rev([(.09,0),(.06,.9),(.055,1.7)],WOODD,10,(x,y,0)))
    for k in range(9): a=k/9*TAU;g.add(tube([(x+r*cos(a),y+r*sin(a),1.7+.32*sin(min(1,r)*2.4)-.42*r*r) for r in np.linspace(0,.95,8)],.034,mat('#2F7A4C',.8),5))
GL=[lamp('#FF9E2E') for _ in range(8)];src=[lantern(m) for m in GL]
for a_ in src:
    for q in a_: q.location=(0,0,-60)
poles=[(-3.0,-2.9),(3.0,-2.9)]
for x,y in poles: g.add(rev([(.09,0),(.05,.12),(.04,2.7),(.07,2.76),(.001,2.86)],GOLDD,12,(x,y,0)))
LAN=[];n_=0
for a_,b_,d_,k in(((-3,-2.9,2.72),(3,-2.9,2.72),.32,7),((-2.75,.6,3.9),(-3,-2.9,2.72),.35,4),((2.75,.6,3.9),(3,-2.9,2.72),.35,4),((-2.6,.7,3.7),(2.6,.7,3.7),.55,0)):
    C_=sag(a_,b_,d_,30)
    if k: g.add(tube(C_,.012,WOODD,5))
    for i in range(k):
        if a_[0]==-3 and i==2: continue
        u=(i+1)/(k+1);p=C_[int(round(u*29))];L=hang(g,src[n_%8],p,.62 if a_[0]==-3 else .5);LAN.append((L,n_%8,p));n_+=1
cl_=[lamp(c) for c in('#FFC061',)];fl=mat('#EFC85A',.6);
# cloth bunting
for a_,b_ in(((-2.75,.6,3.2),(-3,-2.9,2.2)),((2.75,.6,3.2),(3,-2.9,2.2))):
    C_=sag(a_,b_,.3,24);g.add(tube(C_,.008,WOODD,4))
    for i in range(1,23,2): x,y,z=C_[i];w=.13;q=mesh([(x,y-w,z),(x,y+w,z),(x,y,z-.26)],[(0,1,2)],[EM,GOLDD,IVORY][i//2%3]);g.add(q)
# coffee table
def table(g,x,y,sc=1.,ms=None):
    a,b,c,d=ms or(WOOD,GOLD,mat('#5A2E16',.5,0,.3,30),IVORY);o=[rev([(.05,0),(.05,.38),(.46,.40),(.48,.44),(.0,.44)],a,28),rev([(.0,.47),(.26,.47),(.30,.51)],b,28),rev([(.07,.44),(.10,.52),(.045,.66),(.055,.74),(.01,.86)],b,20)]
    for q in o[:2]: q.location=(x,y,0)
    o[2].location=(x+.32,y+.02,0)
    for i in range(16): q=ball(.042,c,(x+.18*rnd(i+3)*cos(i*2.4),y+.18*rnd(i+3)*sin(i*2.4),.51+.05*(1-rnd(i+3))),8,(1.5,1,1));o.append(q)
    for i in range(3): q=rev([(.03,.44),(.045,.51)],d,14);q.location=(x-.30+.03*i,y-.22+.2*i,0);o.append(q)
    for q in o:g.add(q)
    return o
table(g,1.25,-2.15)
THOBE=['#F1ECE0','#DAD3C2','#EDE7DA','#C9BFA8','#F1ECE0','#3E5C50','#E4DCCB','#8E9AA3']
A1=[Man(g,'ghutra',dress('#F4EFE4',0),(-.24,-2.98,.635),pi+.1,False,MS_),Man(g,'kufi',dress('#0F6B52',1),(2.0,-2.0,0),-pi/2-.1,False,MS_),Man(g,'ghutra',dress('#D9CFBB',2,'#C8453A'),(.62,-1.75,0),pi/2+.3,False,MS_),Man(g,'kufi',dress('#B9AE98',0),(-2.2,-1.5,0),.5,False,MS_),Man(g,'ghutra',dress('#EFE8DA',1),(-1.75,-1.15,0),pi+.7,False,MS_)]
HL=hang(g,src[2],(0,0,0),.62)
for i in range(3): g.add(box((-.24,-2.98,.12+.24*i),(.26,.30-.075*i,.035),WOOD,.012))
for x in(-.48,.0): g.add(tube([(x,-3.30,0),(x,-3.10,.62)],.028,WOODD),tube([(x,-2.66,0),(x,-2.86,.62)],.028,WOODD))
PL=[pt((0,-2.6,2.2),AMB,.3),pt((-2.6,-1.2,2.6),AMB,.3),pt((2.6,-1.2,2.6),AMB,.3)];[G1.add(p) for p in PL]
# ---- 2. a snowy cottage
G2=island(PC,3.7,'#F3F3F0','#6E93B5','#8E8A8C',2.);g=G2;wC=lamp('#FFD9A0','#5B6B7A');TB=[lamp(c) for c in('#FFC23C','#FF4B3A','#57A8FF')]
gable(g,-.5,1.1,2.7,2.1,1.55,1.25,mat('#B65F46',.8,0,.35,7),mat('#5A3A30',.8,0,.3,8),snow=WHITE);g.add(box((.35,1.6,2.75),(.17,.17,.55),mat('#8C4734',.8,0,.4,9)),box((.35,1.6,3.33),(.22,.22,.06),WHITE,.04));door(g,-.5,.05,0,.62,1.18,mat('#2F5D57',.5),WHITE);windows(g,[(-1.35,.05,.5,0),(.35,.05,.5,0),(-.5,.05,1.75,0)],wC,WHITE,.42,.52);windows(g,[(.86,y,.5,pi/2) for y in(.7,1.5)],wC,WHITE,.42,.52)
fir(g,(1.95,.2,0),2.6,True,TB);fir(g,(-2.6,1.4,0),1.9);fence(g,[(-3+.42*i,-2.15-.10*i+.012*i*i) for i in range(6)],WHITE);fence(g,[(1.4+.42*i,-2.62+.2*i) for i in range(4)],WHITE)
for i in range(4): bush(g,*((-1.9,-.3),(2.9,-.9),(-2.9,-.6),(1.1,2.4))[i],.9,'#E9EEF0',i)
M2=Man(g,'plain',dress('#B4433A',2,hair='#6B4324',shirt='#3C5F86',trouser='#5A4B3C'),(-.35,-1.15,0),0,False,MS_)
# ---- 3. a stone house
G3=island(PJ,3.7,'#E8DCC4','#A4573A','#A98C6A',3.);g=G3;st=mat('#E6DAC4',.9,0,.55,6);st2=mat('#C3A98A',.9,0,.5,7);wJ=lamp('#FFD9A0','#5B6B7A')
g.add(box((-.4,1.2,1.05),(1.5,1.15,1.05),st),box((-.4,1.2,2.16),(1.6,1.25,.08),st2),box((.55,1.4,2.7),(.75,.8,.5),st),box((.55,1.4,3.26),(.83,.88,.07),st2));g.add(rev([(.42,0),(.40,.18),(.28,.36),(.01,.46)],st2,28,(-1.15,1.2,2.24)))
door(g,-.4,.05,0,.7,1.35,mat('#35597A',.5),st2,True);windows(g,[(-1.4,.05,.72,0),(.6,.05,.72,0),(.55,.6,2.45,0)],wJ,st2,.38,.68,True)
# candlestick with seven arms on the ledge
gd=GOLDD
for i in range(4): 
    r=.13*i
    if i: g.add(tube([(1.75+r*cos(a),-.1,1.05+r*sin(a)*1.05) for a in np.linspace(pi,TAU,14)],.022,gd,6))
    for s in((-1,1) if i else (1,)): g.add(rev([(.018,0),(.045,.03),(.045,.05)],gd,10,(1.75+s*r,-.1,1.05)))
g.add(tube([(1.75,-.1,.42),(1.75,-.1,1.05)],.026,gd,8),rev([(.2,0),(.17,.05),(.03,.09)],gd,16,(1.75,-.1,.38)),box((1.75,-.1,.19),(.26,.2,.19),st2,.03))
for x,y,s in((-2.7,.5,1.),(2.6,1.5,1.2),(-2.4,-1.4,.8)): bush(g,x,y,s,'#7C8F58',x)
for x,y in((2.5,.4),(-2.75,1.9)): g.add(rev([(.02,0),(.34,.35),(.40,1.0),(.25,1.9),(.01,2.8)],mat('#3D6B45',.85,0,.6,14),24,(x,y,.1)))
M3=Man(g,'bearded',dress('#23272F',2,shirt='#E9E6DE',trouser='#23272F',kufi='#23272F',beard='#5A3B22'),(-.1,-1.15,0),0,False,MS_)
# ---- 4. a pagoda
G4=island(PB,3.9,'#A9BC86','#C9803A','#97846A',4.);g=G4;red=mat('#A93B2B',.6,0,.15,8);tile=mat('#2E4A4F',.6,0,.3,8);wB=lamp('#FFD9A0','#5B6B7A');g.add(box((-.6,1.4,.12),(1.75,1.5,.12),STONE))
for i in range(3):
    s=1-.2*i;z=.24+i*1.22;g.add(box((-.6,1.4,z+.42),(1.05*s,.9*s,.42),red,.02));n=9;N=[]
    for r,h in((1.75*s,.78),(1.50*s,.83),(1.05*s,1.02),(.55*s,1.26)):
        for sd in range(4):
            for j in range(n):
                u=-1+2*j/n;x,y=[(u,-1),(1,u),(-u,1),(-1,-u)][sd];N.append((-.6+x*r,1.4+y*r*.9,z+h+(.26*abs(u)**4 if r>1.2*s else 0)))
    m=4*n;g.add(mesh(N+[(a,b,c-.07) for a,b,c in N[:m]],[(k*m+j,k*m+(j+1)%m,(k+1)*m+(j+1)%m,(k+1)*m+j) for k in range(3) for j in range(m)]+[(4*m+j,4*m+(j+1)%m,(j+1)%m,j) for j in range(m)]+[tuple(range(5*m-1,4*m-1,-1)),tuple(range(3*m,4*m))],tile))
    windows(g,[(-.6+x*s,1.4-.9*s,z+.2,0) for x in((-.65,.65) if i==0 else (-.5,.5))],wB,GOLDD,.3,.42)
g.add(rev([(.12,0),(.05,.12),(.14,.2),(.05,.3),(.10,.38),(.02,.5),(.01,.95)],GOLD,20,(-.6,1.4,4.0)));door(g,-.6,.50,.24,.55,.72,WOODD,GOLDD)
for x,y,s in((2.6,1.8,1.4),(-3.0,.2,1.),(3.0,.2,.8)): bush(g,x,y,s,'#6E9A54',x)
pk=mat('#F2A7B5',.9,0,.6,12);g.add(tube([(2.5,2.2,0),(2.4,2.1,.8),(2.65,2.1,1.6)],.07,WOODD));[g.add(ball(.5+.15*rnd(i),pk,(2.55+.5*cos(i*1.3),2.1+.4*sin(i*1.3),1.8+.35*rnd(i+4)),14)) for i in range(6)]
M4=Man(g,'monk',dress('#D9772B',2),(-.85,-1.25,0),0,False,MS_)
# desk calendar
def card(i,w,h):
    m=bpy.data.materials.new('c');m.use_nodes=True;n=m.node_tree.nodes;t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+f'/assets/day{i}.png');p=n['Principled BSDF'];m.node_tree.links.new(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.6
    o=mesh([(-w/2,0,-h),(w/2,0,-h),(w/2,0,0),(-w/2,0,0)],[(0,1,2,3)],m);u=o.data.uv_layers.new(name='u');[setattr(u.data[k],'uv',c) for k,c in enumerate(((0,0),(1,0),(1,1),(0,1)))];return o
CX,CY,CZ=1.35,-1.05,1.72;g.add(prism([(-.86,0),(.86,0),(.86,1.45),(-.86,1.45)],0,.07,WOOD,.03)).location=(CX,CY+.03,.28);g.add(tube([(CX-.6,CY+.35,0),(CX-.6,CY+.06,1.5)],.035,WOODD),tube([(CX+.6,CY+.35,0),(CX+.6,CY+.06,1.5)],.035,WOODD),tube([(CX-.82,CY-.02,CZ),(CX+.82,CY-.02,CZ)],.028,GOLD))
DAY=[card(i,1.56,1.25) for i in range(3)]
for i,o in enumerate(DAY): o.location=(CX,CY-.012*(3-i),CZ);g.add(o)
# ---- question marks and what never happened
QMAT=mat('#F3B33C',.28,.5,0,9,.28,.4,'#FF9A1F');QM=[]
for i,p in enumerate((PC,PJ,PB)): o=glyph('؟',3.7,.20,QMAT,(0,0,0),FONT);o.location=(p[0]+(-.5,-.4,1.95)[i],p[1]+1.2,p[2]+(3.9,4.0,3.5)[i]);QM.append(o)
GA,GB,GC,GD=Ghost(),Ghost(),Ghost(),Ghost();g2a=Grp(PC);g2b=Grp(PC);g3a=Grp(PJ);g3b=Grp(PJ);g4=Grp(PB)
table(g2a,-1.35,-1.35,1.,[GA.m]*4);gs=lantern(GA.m,1.,GA.m);[setattr(q,'location',(0,0,-60)) for q in gs];C_=sag((-2.6,-.4,2.5),(2.4,-.9,2.5),.35,24);g2a.add(tube(C_,.014,GA.m,5));[hang(g2a,gs,C_[k],.62) for k in(4,8,12,16,20)]
MOON=g2b.add(crescent(.95,.16,GB.m));BEAD=[]
bd=ball(.085,GB.m,n=12);bd.location=(0,0,-60)
for i in range(30): o=inst(bd,(0,0,0));g2b.add(o);BEAD.append(o)
def sheep(g,m,at,sc=1.):
    o=[]
    for i in range(110): a=i*2.399;z=1-2*(i+.5)/110;r=(1-z*z)**.5;o.append(ball(.092,m,(at[0]+.52*r*cos(a),at[1]+.30*r*sin(a),at[2]+.72+.30*z),10))
    o.append(ball(.40,m,(at[0],at[1],at[2]+.72),16,(1.2,.72,.72)));o.append(ball(.17,m,(at[0]-.66,at[1],at[2]+.95),14,(1.25,.8,.95)))
    for s in(-1,1): o.append(ball(.08,m,(at[0]-.60,at[1]+s*.17,at[2]+1.0),8,(.7,1.5,.5)));o+= [rev([(.045,0),(.055,.5)],m,8,(at[0]+x,at[1]+s*.15,at[2])) for x in(-.33,.33)];o.append(tube([(at[0]-.60+.12*sin(a),at[1]+s*(.10+.05*a),at[2]+1.09+.10*cos(a)) for a in np.linspace(0,4.6,12)],.035,m,6))
    for q in o:g.add(q)
sheep(g3a,GC.m,(-1.45,-1.25,0));g3a.add(crescent(.6,.12,GC.m,(1.2,-.3,2.7)))
BX=[]
for i in range(3):
    o=[box((0,0,.2),(.25,.25,.2),GD.m,.03),box((0,0,.2),(.265,.05,.212),GD.m,.01),box((0,0,.2),(.05,.265,.212),GD.m,.01)]
    for q in o: g3b.add(q)
    BX.append(o)
GE=Ghost();gs2=lantern(GE.m,1.,GE.m);[setattr(q,'location',(0,0,-60)) for q in gs2]
for a_,b_ in(((-2.4,-.4,2.9),(1.3,-.4,3.3)),((-2.1,-.0,4.3),(.9,0,4.5))): C_=sag(a_,b_,.35,24);g4.add(tube(C_,.014,GE.m,5));[hang(g4,gs2,C_[k],.62) for k in(4,9,14,19)]
g4.add(crescent(.36,.10,GE.m,(2.05,-1.0,2.2)))
# ---- 5. the party island, facing us as we arrive
G5=island(PY,5.2,'#3A3560','#C2418F','#4A4468',5.);g=G5;FB=[lamp(c) for c in('#FFC23C','#FF3B5C','#38C6FF','#7CFF6B')];fir(g,(0,-3.55,0),5.6,True,FB)
NEON=[lamp('#FF2E88'),lamp('#22D3FF'),lamp('#FFC21A'),lamp('#FF2E88')];YR=Grp((PY[0],PY[1],PY[2]))
for i,c in enumerate('2027'): o=glyph(c,2.25,.16,NEON[i],(0,0,0),FONTL);o.rotation_euler=(pi/2,0,pi);o.location=(2.03-1.37*i,-1.75,.55);g.add(o)
g.add(box((0,-1.75,.27),(2.95,.36,.27),mat('#231F3E',.5)))
for i in range(5): g.add(box((3.1-.0*i,-2.2,.0),(.01,.01,.01),DARK,0))
DISCO=[pt((-2.6,.6,3.2),(1,.12,.45),.3),pt((2.6,.6,3.2),(.1,.6,1),.3),pt((.0,4.4,2.7),(1,.72,.42),.4)];[g.add(q) for q in DISCO]
MAG=lamp('#FF6FA8');BUL=[lamp(c) for c in('#FFD35C','#FF5C8A','#5CD6FF')]
GS=[Grp(PY),Grp(PY)]
for (a_,b_),g in zip((((-4.6,1.0,0),(-2.4,3.9,0)),((4.6,1.0,0),(3.0,3.7,0))),GS):
    for p in(a_,b_): g.add(rev([(.05,0),(.04,2.6)],DARK,10,p))
    C_=sag((a_[0],a_[1],2.6),(b_[0],b_[1],2.6),.35,20);g.add(tube(C_,.012,DARK,5));[g.add(ball(.075,BUL[i%3],C_[i],10)) for i in range(1,20,2)]
g=G5;CR=[]  # "so-and-so": two groups either side
for i,(x,y) in enumerate([(-2.0,.0),(-2.75,.75),(-3.35,-.1),(2.0,-.1),(2.75,.7),(3.4,-.2),(-1.5,-1.0),(1.6,-1.05)]):
    m=Man(g,'plain',dress('#888888',i%3,hair=['#1A1210','#5C3A20','#2B1C14'][i%3],shirt=['#7A4FA3','#C24A5A','#2E7F8C','#C98A2E','#4A62B0','#A33F7A','#3E8C62','#B0503A'][i],trouser='#23283A'),(x,y,0),math.atan2(x,-(y-1.6))*0+pi+(-.5 if x<0 else .5),False,MS_);m.hat=hat(i+1);CR.append(m)
HERO=Man(g,'ghutra',dress('#F4EFE4',0),(.0,1.35,0),pi,False,MS_);HERO.hat=hat(0)
SP=bpy.data.lights.new('s','SPOT');SP.color=(.62,.76,1);SP.spot_size=.30;SP.spot_blend=.7;SP.shadow_soft_size=.15;SPO=link(bpy.data.objects.new('s',SP));SPO.location=(1.0,3.2,8);SPO.rotation_euler=(Vector((0,1.45,.3))-SPO.location).to_track_quat('-Z','Y').to_euler();g.add(SPO)
LH=lamp('#FF9E2E');lh=lantern(LH);LHO=hang(g,lh,(-.62,2.15,.62),.78);[setattr(q,'location',(0,0,-60)) for q in lh];LHP=pt((-.62,2.15,.45),AMB,.12);g.add(LHP)
# hearts and thumbs rising
def heart(r,m): P=[(r*.062*16*sin(a)**3,r*.062*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))) for a in np.linspace(0,TAU,40)[:-1]];return prism(P,-.07,.07,m,.03)
HM=lamp('#FF2D55','#E0244A');HB=lamp('#2F8BFF','#2A6FE0');HR=[]
hs=heart(.26,HM);tb=prism([(-.24,-.2),(-.12,-.2),(-.12,.06),(-.24,.06)],-.06,.06,HB,.02)
tb2=prism([(-.09,-.2),(.16,-.2),(.21,-.12),(.23,.02),(.20,.08),(.05,.08),(.09,.24),(.02,.28),(-.09,.06)],-.06,.06,HB,.02)
for i in range(26):
    o=[inst(hs,(0,0,0))] if i%3 else [inst(tb,(0,0,0)),inst(tb2,(0,0,0))]
    for q in o: b=q.modifiers.new('b','BEVEL');b.width=.03;b.segments=2;g.add(q)
    HR.append(o)
for q in(hs,tb,tb2): q.location=(0,0,-60)
# ---- the file of followers
BR=[bridge(edge(P0,4.85,PC),edge(PC,3.65,P0),6),bridge(edge(P0,4.85,PJ),edge(PJ,3.65,P0),10),bridge(edge(PC,3.65,PB),edge(PB,3.85,PC),9)];BY=bridge(edge(P0,4.8,PY),edge(PY,5.1,P0),7)
FG=Grp();FL=[Man(FG,('ghutra','kufi','ghutra')[i%3],dress(THOBE[i],i%3,['#F3EFE6','#C8453A','#F3EFE6'][i//3%3]),(0,0,0),0,False,MS_) for i in range(8)]
for i,m in enumerate(FL): m.hat=hat(i)
GLN=hang(FG,src[7],(-.72,-3.75,.62),.78);GLP=pt((-.72,-3.75,.45),AMB,.12);FG.add(GLP)
_a,_b=np.array(edge(P0,4.8,PY)),np.array(edge(PY,5.1,P0));PATH=[np.array([.1,-1.0,0]),_a,_b,np.array([PY[0]-.2,PY[1]+1.2,PY[2]])];_L=[0]+list(np.cumsum([np.linalg.norm(PATH[i+1][:2]-PATH[i][:2]) for i in range(3)]))
def along(d):
    d=max(0,min(d,_L[-1]-1e-6));i=max(k for k in range(3) if d>=_L[k]);u=(d-_L[i])/(_L[i+1]-_L[i]);p=PATH[i]+(PATH[i+1]-PATH[i])*u;e=PATH[i+1]-PATH[i]
    if i==1: p=p+np.array([0,0,.35*2*u*(1-u)+.01])
    return p,math.atan2(e[0],-e[1])
# ---- fireworks, stars, clouds
FW=[];fs=[ball(.05,lamp(c),n=8) for c in('#FFC94A','#FF4F8B','#54D2FF')]
for m in fs: m.location=(0,0,-60);glow(m.data.materials[0],26)
FWG=Grp()
for b in range(5):
    o=[inst(fs[b%3],(0,0,0)) for _ in range(44)];[FWG.add(q) for q in o];FW.append(o)
SG=Grp();sm=lamp('#DCE8FF');glow(sm,14);s0=ball(.05,sm,n=6);s0.location=(0,0,-60)
for i in range(420): a=rnd(i)*TAU;e=(rnd(i+900)*1.1-.35);R_=95;o=inst(s0,(R_*cos(e)*cos(a),R_*cos(e)*sin(a),R_*sin(e)),.3+1.0*rnd(i+50)**3);SG.add(o)
CG=Grp();cm=mat('#FFFFFF',1.,0,0);c0=ball(1,cm,n=20);c0.location=(0,0,-90)
for i in range(26):
    x,y,z=[(-11,4,-6),(10,6,-7),(1,20,-7),(-13,18,-5),(14,22,-5),(-4,-7,-8),(9,-5,-9),(-10,33,-4),(8,34,-4),(-9,-2,-9),(0,8,-9),(16,12,-8),(-16,28,-7)][i%13];x+=(i//13)*2.2
    for k in range(5): CG.add(inst(c0,(x+(k-2)*1.5+rnd(i*7+k),y+1.2*rnd(i*5+k),z+.5*rnd(i+k*3)),((1.7-.28*abs(k-2))*(1+.2*rnd(k+i)),1.3,(1.15-.2*abs(k-2)))))
SB=lamp('#FFE2A0');glow(SB,1.5);SBO=ball(8.5,SB,n=48);SBO.visible_diffuse=SBO.visible_glossy=SBO.visible_shadow=False
FILL=pt((0,0,0),(.72,.80,1),.8)
SUN=bpy.data.lights.new('sun','SUN');SUN.angle=.05;SO=link(bpy.data.objects.new('sun',SUN))
# world: gradient for the camera, one colour for light
nt=W.node_tree;n=nt.nodes;L_=nt.links.new;lp=n.new('ShaderNodeLightPath');tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');L_(tc.outputs['Window'],sx.inputs[0]);mx=n.new('ShaderNodeMix');mx.data_type='RGBA';L_(sx.outputs['Y'],mx.inputs[0]);WC=[mx.inputs[6],mx.inputs[7]];m2=n.new('ShaderNodeMix');m2.data_type='RGBA';L_(lp.outputs['Is Camera Ray'],m2.inputs[0]);WA=m2.inputs[6];L_(mx.outputs[2],m2.inputs[7]);L_(m2.outputs[2],WB.inputs[0]);WB.inputs[1].default_value=1
# ================= time =================
def pch(X,Y):
    X=np.array(X,float);Y=np.array(Y,float);h=np.diff(X);d=np.diff(Y,axis=0)/h[:,None];m=np.zeros_like(Y)
    for i in range(1,len(X)-1): a,b=d[i-1],d[i];w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1];ok=a*b>0;m[i]=np.where(ok,(w1+w2)/(w1/np.where(ok,a,1)+w2/np.where(ok,b,1)),0)
    def f(x):
        x=min(max(x,X[0]),X[-1]);i=min(np.searchsorted(X,x,'right')-1,len(X)-2);u=(x-X[i])/h[i];return (1+2*u)*(1-u)**2*Y[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*Y[i+1]+u*u*(u-1)*h[i]*m[i+1]
    return f
rgb=lambda h,k=1.:[c*k for c in lin(h)]
#        t      bottom               top                 ambient              sun colour+energy, az,el
LK=[(0,    '#F4C79A','#8FB4D9',('#C9D3EA',.50),('#FFC98F',3.0),-55,30),(8.6,'#F1CFAE','#8FBBD9',('#CFDCEE',.58),('#FFD9AE',3.4),-50,34),(10.2,'#DCE8F2','#7FA9D6',('#CFE0F5',.62),('#FFE3C4',3.3),-48,36),(16.0,'#DCE8F2','#7FA9D6',('#CFE0F5',.62),('#FFE3C4',3.3),-46,36),(17.6,'#F8DCD2','#9483C6',('#E2D6EC',.60),('#FFDDB6',3.3),-42,34),(24.0,'#F8DCD2','#9483C6',('#E2D6EC',.60),('#FFDDB6',3.3),-40,34),(25.6,'#E6EBC4','#7DBBA6',('#DDEBD6',.58),('#FFE6B8',3.4),-38,36),(28.9,'#E6EBC4','#7DBBA6',('#DDEBD6',.58),('#FFE6B8',3.4),-36,34),(30.6,'#3B2F63','#0C1230',('#5A6CC0',.30),('#8CA2F0',.9),-34,40),(37.7,'#4A2A66','#0B0F2C',('#5A6CC0',.26),('#8CA2F0',.7),-30,40),(38.7,'#FFD48A','#4E8FC7',('#DCE4F2',.55),('#FFC67A',4.6),-62,24),(40.2,'#FFDC9A','#4E8FC7',('#DCE4F2',.60),('#FFCB84',5.0),-58,26),(41.3,'#4A2A66','#0B0F2C',('#5A6CC0',.26),('#8CA2F0',.7),-30,40),(44.45,'#4A2A66','#0B0F2C',('#5A6CC0',.26),('#8CA2F0',.7),-30,40),(44.75,'#10162B','#04060E',('#3A5080',.05),('#7C93E0',.05),-30,40),(46,'#141A30','#04060E',('#3A5080',.055),('#7C93E0',.05),-30,40)]
LF=pch([K(k[0]) for k in LK],[rgb(k[1])+rgb(k[2])+rgb(k[3][0],k[3][1])+rgb(k[4][0],k[4][1])+[k[5],k[6]] for k in LK])
# camera: t, target, azimuth, elevation, distance, lens, aperture radius(m), roll
AT=lambda p,x=0,y=0,z=0:(p[0]+x,p[1]+y,p[2]+z)
CK=[(0,(-.15,-2.6,1.72),-16,7,5.3,42,.050),(1.5,(-.1,-2.2,1.9),-9,10,7.4,42,.055),(3.0,(0,-.6,1.6),-2,20,15.,44,.10),(4.9,(0,8.5,2.0),2,33,47,46,.30),(7.4,(0,9.5,2.2),10,30,43.5,46,.28),
(9.3,AT(PC,-.1,-.4,2.05),-14,13,17.,50,.17),(12.6,AT(PC,-.1,-.5,1.95),6,11,14.6,50,.15),(15.7,AT(PC,-.2,-.5,2.2),16,12,15.6,50,.15),
(17.3,AT(PJ,-.1,-.4,2.1),-18,13,17.,50,.17),(20.8,AT(PJ,-.1,-.5,2.0),0,11,14.6,50,.15),(23.9,AT(PJ,-.1,-.6,1.9),13,11,14.6,50,.15),
(25.4,AT(PB,.2,-.3,2.6),-14,13,20.5,50,.18),(27.5,AT(PB,.35,-.6,2.35),-2,9,16.5,50,.14),(29.1,AT(PB,.45,-.7,2.35),6,9,16.,50,.14),
(30.3,(.05,-2.9,1.55),-6,9,8.6,44,.07),(32.2,(.15,-3.0,1.4),4,8,7.6,44,.065),
(33.2,(.95,-5.2,1.05),42,11,7.4,44,.055),(34.6,(1.45,-7.6,1.2),112,11,8.6,44,.06),(35.9,AT(PY,0,.0,2.3),170,12,17.5,42,.10),(37.4,AT(PY,0,-.2,2.7),184,11,18.5,42,.11),
(38.55,(0,.6,2.75),350,8,16.5,42,.12),(40.1,(0,.8,3.0),368,6,14.2,42,.10),
(41.35,AT(PY,0,1.1,1.55),190,9,12.5,46,.08),(44.3,AT(PY,0,1.2,1.25),180,7,9.6,48,.06),(45.92,AT(PY,-.15,1.5,.95),176,7,6.2,50,.04)]
CF=pch([K(k[0]) for k in CK],[list(k[1])+list(k[2:]) for k in CK])
cam=bpy.data.cameras.new('c');CO=link(bpy.data.objects.new('c',cam));S.camera=CO;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.clip_end=400;cam.dof.use_dof=True;CO.rotation_mode='QUATERNION'
def camera(f):
    x,y,z,a,e,d,l,ap=CF(f/FPS);a,e=math.radians(a),math.radians(e);t=Vector((x,y,z));CO.location=t+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*d;q=(t-CO.location).to_track_quat('-Z','Y');cam.lens=l;cam.shift_y=.075;cam.dof.focus_distance=d*.985;cam.dof.aperture_fstop=l/1000/(2*ap)
    return q
def bake(f0,f1):
    pq=None
    for f in range(max(0,f0-1),f1+2):
        q=camera(f)
        if pq and q.dot(pq)<0: q.negate()
        pq=q;CO.rotation_quaternion=q
        for w in('location','rotation_quaternion'): CO.keyframe_insert(w,frame=f)
        cam.keyframe_insert('lens',frame=f);cam.dof.keyframe_insert('focus_distance',frame=f);cam.dof.keyframe_insert('aperture_fstop',frame=f)
k=K
def on(t,a,b): return k(a)<=t<k(b)
def ramp(t,a,b): return pr(t,k(a),k(b))
def update(t):
    c=LF(t);WC[0].default_value=(*c[0:3],1);WC[1].default_value=(*c[3:6],1);WA.default_value=(*c[6:9],1);e=max(c[9:12]);SUN.color=tuple(c[9:12]/e);SUN.energy=e;a,el=math.radians(c[12]),math.radians(c[13]);d=Vector((sin(a)*cos(el),-cos(a)*cos(el),sin(el)));SO.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    night=io(ramp(t,29.3,30.6))*(1-io(ramp(t,37.8,38.6)))+io(ramp(t,40.4,41.2));see1=t<k(38.) or t>k(37.6)
    vC=t<k(17.4);vJ=on(t,2,25.6);vB=on(t,2,30.2);vY=t>k(28.9) and not on(t,38.6,40.25)
    dn=max(io(ramp(t,7.65,8.95))*(1-io(ramp(t,28.95,30.0))),io(ramp(t,33.5,34.9))*(1-(ramp(t,37.55,38.75) and eo(ramp(t,37.55,38.75)))),io(ramp(t,40.25,41.25)));G1.o.location.z=-15*dn;G1.show(dn<.995)
    for b in BR[:2]:
        b.o.location.z=-15*dn
    x=ramp(t,37.9,39.8);SBO.hide_render=not on(t,37.8,40.7);SBO.location=(-9.5,75,lerp(-6,7.5,eo(x)))
    G2.show(t<k(30.) or on(t,37.8,40.8));G3.show(t<k(30.) or on(t,37.8,40.8));G4.show(t<k(30.) or on(t,37.8,40.8));G5.show(vY or t>k(40.2));GS[0].show(t>k(33.7) and not on(t,38.6,40.4));GS[1].show(t>k(34.5) and not on(t,38.6,40.4));BY.show(t>k(29) and not on(t,38.4,40.6));FG.show(on(t,28.9,38.2));SG.show(on(t,29.6,38.2) or t>k(40.7));CG.show(t<k(30.8) or on(t,37.8,40.9))
    for i,b in enumerate(BR):b.show((t<k(30.) or on(t,37.8,40.8)) and (i==2 or dn<.995))
    # our lanterns: alive, then abandoned, then alive again
    for i,m in enumerate(GL): off=io(ramp(t,30.2+.16*i,30.6+.16*i))*(1-io(ramp(t,38.2+.05*i,38.7+.05*i)));glow(m,(4.2+.6*sin(t*5+i*2))*(1-off)*(1 if t<k(40.4) else 0)+.02)
    of=io(ramp(t,30.3,31.6))*(1-io(ramp(t,38.2,38.8)));glow(wL,1.9*(1-of)*(1 if t<k(40.5) else .0)+.05)
    for p in PL:p.data.energy=(1-of)*(95 if t<k(28) else 60+90*night)*(1 if t<k(40.4) else 0)
    for i,(L,j,p) in enumerate(LAN):
        for o in L:o.rotation_euler=(.10*sin(t*1.7+i),.12*sin(t*1.4+i*1.7),0)
    # the man hanging a lantern
    q=io(ramp(t,.0,1.1));R=breath(t);R[5]=rot(lerp(-2.05,-2.75,q),0,-.18);R[6]=rot(lerp(-.55,-.12,q),0,0);R[4]=rot(lerp(-.25,-.42,q),0,0)
    if t<k(28):
        z=pr(t,k(1.5),k(2.4));R2=breath(t);R[5]=rot(lerp(-2.75,.04,io(z)),0,-.2) if z>0 else R[5];R[6]=rot(lerp(-.12,-.22,io(z)),0,0) if z>0 else R[6];A1[0].set(R)
        pz=C_sag(.405);s_=lerp(.30,0,q);[setattr(o,'location',(pz[0],pz[1]+.02,pz[2]-s_)) for o in HL];[setattr(o,'rotation_euler',(.10*sin(t*2.6),.16*sin(t*2.2)*(1-.5*q),0)) for o in HL]
        for i,m in enumerate(A1[1:]):
            R=breath(t,i+1)
            if i==0:R[5]=rot(-.95-.08*sin(t*3),0,-.1);R[6]=rot(-.55,0,0)
            if i==1:R[8]=rot(-.95+.08*sin(t*3),0,.1);R[9]=rot(-.55,0,0)
            if i in(2,3): w=.12*sin(t*2.2+i);R[5 if i==2 else 8]=rot(-1.05+w,0,0);R[6 if i==2 else 9]=rot(-.7,0,0)
            m.set(R)
    for m in A1: m.o.hide_render=not(t<k(29.5) or on(t,38.1,40.9))
    # neighbours live their own day
    for m,i in((M2,1),(M3,2),(M4,3)): R=breath(t,i);R[4]=rot(0,.35*sin(t*.8+i),0);m.set(R)
    for m in(wC,wJ,wB):glow(m,.9)
    for i,m in enumerate(TB):glow(m,3+2*sin(t*4+i*2))
    a0=[(4.95,16.0),(5.45,24.0),(6.0,29.1)]
    for i,o in enumerate(QM):
        b=back(ramp(t,a0[i][0],a0[i][0]+.7));e=io(ramp(t,a0[i][1]-.5,a0[i][1]));s=b*(1-e);o.hide_render=s<.01 or t>k(30);o.scale=(max(s,.001),)*3;o.rotation_euler=(pi/2,0,.35*sin(t*1.3+i)+(1-b)*3)
    # never happened: gather, scatter
    x=min(eo(ramp(t,11.1,12.5)),1-io(ramp(t,13.0,13.95)));GA.set(x);g2a.show(x>.002)
    x=min(eo(ramp(t,13.8,14.5)),1-io(ramp(t,15.45,16.3)));GB.set(x);g2b.show(x>.002);q=ramp(t,14.0,15.6);MOON.location=(-.4,-.9,lerp(1.6,2.9,io(ramp(t,13.8,14.9))))
    for i,o in enumerate(BEAD): u=back(pr(t,k(14.05)+i*.036,k(14.05)+i*.036+.25));A=pi*(1.06-1.12*i/29);o.location=(-.4-1.75*cos(A)*-1,-.9,1.35+2.15*sin(A)+.0);o.scale=(max(u,.001),)*3
    x=min(eo(ramp(t,19.1,20.3)),1-io(ramp(t,23.6,24.35)));GC.set(x);g3a.show(x>.002);g3a.o.location=(PJ[0]+lerp(-1.3,0,eo(ramp(t,19.1,20.6))),PJ[1],PJ[2]+.05*abs(sin(t*9))*(1-ramp(t,19.1,20.6)))
    x=min(eo(ramp(t,21.7,22.3)),1-io(ramp(t,23.6,24.35)));GD.set(x);g3b.show(x>.002)
    for i,o in enumerate(BX):
        u=back(ramp(t,22.0+.55*i,22.6+.55*i));z=[0,.0,.42][i]
        for q in o:q.location=(1.0+.6*(i%2)+(.3 if i==2 else 0),-1.5+.06*i,z+1.3*(1-cl(u)));q.scale=(max(u,.001),)*3
    x=min(eo(ramp(t,27.8,28.5)),1-io(ramp(t,28.75,29.5)));GE.set(x);g4.show(x>.002)
    for i,o in enumerate(DAY[:2]): u=[(26.75,27.25),(27.35,27.85)][i];o.rotation_euler=(-io(ramp(t,*u))*pi*.94,0,0);o.hide_render=o.hide_render or ramp(t,*u)>=1
    FILL.data.energy=0
    if not on(t,28.8,38.3):
        for m in FL:m.hat.hide_render=True
    # the followers
    if on(t,28.8,38.3):
        for i,m in enumerate(FL):
            d=max(0,(t-k(31.2))*1.95+ [3.2,2.35,1.5,.65,-.2,-1.05,-1.9,-2.75][i]*1.0);d0=[3.2,2.35,1.5,.65][i] if i<4 else 0;st=ramp(t,31.0+.05*i,31.5+.05*i);mv=max(d,d0) if i<4 else d;end=_L[-1]-1.05-(i//2)*.75;mv=min(mv,end+.0);p,h=along(mv);side=(-.3 if i%2 else .3);side=side if i<8 else 0;arr=cl((mv-end+1.2)/1.2);px=p+np.array([cos(h)*side,sin(h)*side,0])+np.array([(-.45 if i%2 else .45)*arr*(1+.2*(i//2)),0,0])
            if i>=4 and mv<=0: px=np.array([[-1.3,.0,0],[1.2,-.3,0],[-2.3,-1.,0],[2.3,-1.2,0]][i-4],float)*1.;h=0
            elif i>=4: u=cl(mv/1.6);px=(1-u)*np.array([[-1.3,0,0],[1.2,-.3,0],[-2.3,-1.,0],[2.3,-1.2,0]][i-4],float)+u*px
            moving=(0 if mv<=.001 else 1)*st*(1-cl((mv-end+.15)/.15));m.o.location=tuple(px);m.o.rotation_euler=(0,0,h);j=ramp(t,35.4+.1*i,35.9+.1*i)
            if moving>.02: m.set(*walk(t*6.2+i*1.1,moving))
            elif j>0: R,hh=cheer(t,i,.0);R=breath(t,i);m.set(R)
            else: m.set(breath(t,i))
            m.wear(back(ramp(t,33.55+.14*i,33.95+.14*i)),.35*(1-eo(ramp(t,33.55+.14*i,34.0+.14*i))))
        c_=np.mean([list(m.o.location) for m in FL[:6]],0);FILL.location=(c_[0]+3.2,c_[1]-2.2,c_[2]+3.4);FILL.data.energy=620*io(ramp(t,32.2,33.2))*(1-.6*io(ramp(t,34.8,35.8)))
        x=1-io(ramp(t,31.1,32.2));fl_=x*(1 if ramp(t,31.1,32.2)<=0 else .75+.25*sin(t*41));glow(src[7][1].data.materials[0],8*max(fl_,0)+.02);GLP.data.energy=26*max(fl_,0)
    # the party
    pw=io(ramp(t,33.0,35.2))*(1-(0 if t<k(44.42) else 1))*(0 if on(t,38.6,40.2) else 1);bt=.75+.25*sin(t*TAU*2)
    for i,m in enumerate(FB):glow(m,pw*(4.2+2.4*sin(t*7+i*1.6))+.01)
    for i,m in enumerate(NEON): x=cl((t-k(35.6)-.13*i)/.12) if t<k(39) else 1;glow(m,pw*x*(5.0+.8*sin(t*9+i))+.01)
    for i,m in enumerate(BUL):glow(m,pw*(6+3*sin(t*6+i*2.1))+.01)
    for i,p in enumerate(DISCO):p.data.energy=pw*(210+110*sin(t*TAU*1.0+i*2.1))
    late=t>k(39);HERO.o.hide_render=not late;SPO.hide_render=not late;LHP.hide_render=not late;[setattr(o,'hide_render',not late) for o in LHO]
    dk=ramp(t,44.42,44.75)
    if vY or late:
        for i,m in enumerate(CR):
            R,h=cheer(t,i,1.);
            if late: # they applaud him
                s_=sin(t*13+i);R=breath(t,i);R[5]=rot(-1.15,0,.12+.16*s_);R[8]=rot(-1.15,0,-.12-.16*s_);R[6]=rot(-.55,0,.35);R[9]=rot(-.55,0,-.35);h=(0,.02*abs(s_),0)
                if dk>0:R=breath(t,i);h=(0,0,0)
                m.o.rotation_euler=(0,0,pi+(-1.0 if m.o.location.x<0 else 1.0)*(1.15 if abs(m.o.location.x)>1.7 else .3))
            else: m.o.rotation_euler=(0,0,pi+(-.35 if m.o.location.x<0 else .35))
            m.set(R,h);m.wear(1.)
            v=not(late and dk>=1);m.o.hide_render=not v;m.hat.hide_render=not v
    else:
        for m in CR:m.hat.hide_render=True
    if late:
        w=io(ramp(t,44.6,45.4));R=breath(t*.6);R[4]=rot(lerp(-.05,.52,w),lerp(.25*sin(t*1.4),0,w),0);R[3]=rot(.16*w,0,0);R[2]=rot(.07*w,0,0);HERO.set(R);fa=ramp(t,44.75,45.35);HERO.wear(1. if fa<=0 else 1.,0,0)
        if fa>0: h=HERO.hat;h.parent=HERO.o;x=fa;h.matrix_basis=Matrix.Translation((-.10-.62*x,-.16-.25*x,max(.10,1.88+.35*x-2.3*x*x)))@Matrix.Rotation(-2.0*x,4,'Y')@Matrix.Rotation(1.1*x,4,'X')
        SP.energy=1500*io(ramp(t,44.5,44.95));lt=io(ramp(t,45.0,45.55));glow(LH,9*lt+.02);LHP.data.energy=42*lt
    else: HERO.hat.hide_render=True;SP.energy=0;glow(LH,0);LHP.data.energy=0
    for i,o in enumerate(HR):
        a=k(41.35)+i*.105;u=(t-a)/1.9;v=late and 0<u;g_=1. if dk<=0 else 0
        sx_=(-1 if i%2 else 1);x=sx_*(.75+1.5*rnd(i+2))+.18*sin(t*2+i);y=1.2-1.2*rnd(i+6);z=.8+min(u,(k(44.42)-a)/1.9)*2.6
        if dk>0 or t>k(44.42): z-=4.2*(t-k(44.42))**2+.0
        s_=back(u*4)*(.55+.4*rnd(i+8))*(1-ramp(t,44.9,45.2));v=v and z>.05 and s_>.02 and u<1.5
        for q in o:q.hide_render=not v;q.location=(x,y,z);q.scale=(max(s_,.001),)*3;q.rotation_euler=(.0,.25*sin(t*2+i),pi+.4*sin(t*1.6+i*2))
    lk=1. if t<k(44.42) else 0;glow(HM,1.6*lk);glow(HB,1.4*lk)
    for b,o in enumerate(FW):
        T0=[35.3,35.95,36.35,36.75,37.1][b];u=(t-k(T0))/1.35;v=0<u<1 and t<k(38.2);cx,cy,cz=PY[0]+[-3,3.2,0,-3.8,2.4][b],PY[1]-6,[8.2,8.8,9.8,9.4,7.6][b]
        for i,q in enumerate(o):
            q.hide_render=not v
            if v: a=i*2.399;zz=1-2*(i+.5)/44;r=(1-zz*zz)**.5;R_=2.5*eo(u);q.location=(cx+R_*r*cos(a),cy+R_*r*sin(a),cz+R_*zz-1.1*u*u);q.scale=(max(.01,1.5*(1-u)**.7),)*3
C_l=sag((-3,-2.9,2.72),(3,-2.9,2.72),.32,30)
def C_sag(u): x=u*29;i=int(x);f=x-i;return tuple(np.array(C_l[i])*(1-f)+np.array(C_l[i+1])*f)
if __name__=='__main__':
    out=os.path.abspath(sys.argv[1]);os.makedirs(out,exist_ok=True);A=sys.argv[2];L=[int(round(float(x)*FPS)) for x in A[2:].split(',')] if A.startswith('t=') else list(range(*map(int,sys.argv[2:5])));bake(min(L),max(L))
    for f in L:
        n_=f'{f:04d}';p=f'{out}/{n_}.exr'
        if os.path.exists(p) and not A.startswith('t='): continue
        t0=time.time();S.frame_set(f);update(f/FPS);S.render.filepath=out+'/tmp%d_'%os.getpid()+n_+'.exr';bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,p);print('F',n_,round(time.time()-t0,1),file=sys.stderr,flush=True)
