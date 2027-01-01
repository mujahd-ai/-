# modelling kit (materials, shapes, people) shared by film.py
import bpy,sys,os,time,json,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
import men
from men import Body,rot,stand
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
