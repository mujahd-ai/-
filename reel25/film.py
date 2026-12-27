# python3 film.py <dir> <start> <stop> <step> [scale] [samples]   or  t=1.2,3.4
import bpy,sys,os,time,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from men import *
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
FPS=30;CUT=[0,4.0,7.1,9.2,13.55,16.5,19.35,21.6];TAU=2*pi
cl=lambda x:max(0.,min(1.,x));pr=lambda t,a,b:cl((t-a)/(b-a));io=lambda x:x*x*(3-2*x);eo=lambda x:1-(1-x)**3;lerp=lambda a,b,q:a+(b-a)*q;rnd=lambda i:(math.sin(i*127.1+3.7)*43758.5453)%1
BPM=1.9
def kick(t): p=(t*BPM)%1;return math.exp(-p*7)
def lin(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5))+(1,)
def mat(col,rough=.7,metal=0.,emit=0.,bump=0.,sheen=0.,scale=30.):
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes;p=n['Principled BSDF'];p.inputs['Base Color'].default_value=lin(col);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Sheen Weight'].default_value=sheen
    if emit: p.inputs['Emission Color'].default_value=lin(col);p.inputs['Emission Strength'].default_value=emit
    if bump: t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=6;c=n.new('ShaderNodeTexCoord');m.node_tree.links.new(c.outputs['Object'],t.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.05;m.node_tree.links.new(t.outputs[0],b.inputs['Height']);m.node_tree.links.new(b.outputs[0],p.inputs['Normal'])
    return m
Q=(int(sys.argv[6]) if len(sys.argv)>6 else 16,int(sys.argv[5]) if len(sys.argv)>5 else 80)
def base():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;r=s.render;r.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=Q[0];c.use_adaptive_sampling=True;c.adaptive_threshold=.06;c.adaptive_min_samples=6;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_quality='BALANCED';c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=2;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=3;c.light_sampling_threshold=.02
    r.use_persistent_data=True;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=Q[1];r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','4'));bpy.context.view_layer.use_pass_z=True
    i=r.image_settings;i.media_type='MULTI_LAYER_IMAGE' if hasattr(i,'media_type') else None;i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='16';i.exr_codec='DWAA'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.10,.16,.30,1);b.inputs[1].default_value=.035
    cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);s.collection.objects.link(o);s.camera=o;return o
def look(o,p,t,lens=35,f=0,focus=None,shift=.06,roll=0.):
    o.location=p;d=Vector(t)-Vector(p);q=d.to_track_quat('-Z','Y').to_euler();o.rotation_euler=q
    if roll:o.rotation_euler.rotate_axis('Z',roll)
    c=o.data;c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.shift_y=shift;c.dof.use_dof=f>0;c.dof.aperture_fstop=f or 8;c.dof.focus_distance=(Vector(focus or t)-Vector(p)).length
def link(o): bpy.context.scene.collection.objects.link(o);return o
def area(p,t,sx,sy,e,col,spread=pi):
    l=bpy.data.lights.new('l','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=col;l.spread=spread;o=link(bpy.data.objects.new('l',l));o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
def mesh(V,F,m,smooth=False,name='o'):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,v)) for v in V],[],F);me.materials.append(m);me.polygons.foreach_set('use_smooth',np.full(len(F),smooth));me.update();return link(bpy.data.objects.new(name,me))
def box(c,h,m,bev=0):
    V=[(c[0]+i*h[0],c[1]+j*h[1],c[2]+k*h[2]) for i in(-1,1) for j in(-1,1) for k in(-1,1)];o=mesh(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def lathe(prof,m,n=64): # axis -y, profile (r, y)
    a=np.arange(n)/n*TAU;V=[(r*cos(q),y,r*sin(q)) for r,y in prof for q in a];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)];return mesh(V,F,m,True)
def ground(col='#2A2620',rough=.55): return mesh([(-150,-60,0),(150,-60,0),(150,150,0),(-150,150,0)],[(0,1,2,3)],mat(col,rough,0,0,.5,0,2.2))
AMB=(1,.36,.085);WARM=(1,.55,.24);COLD=(.55,.74,1)
class Wall:
    """a wall of loudspeakers; cones move with the beat"""
    def __init__(s,y=26,nx=5,nz=5,w=3.3,h=3.3,gap=.34,z0=.2):
        cab=mat('#17161A',.5,0,0,.25,0,40);rim=mat('#4A4640',.25,1.);cone=mat('#242126',.42,0,0,.1,0,60);sur=mat('#0E0D10',.35);cap=mat('#C8882E',.22,1.);s.c=[];s.y=y
        N=40;pc=[(.02,-.02),(.3,-.0),(.33,.10),(.8,.40),(.98,.50)];s.pc=pc
        me={}
        cone_o=lathe([(.001,.10),(.33,.10),(.6,.27),(.98,.5)],cone,N);sur_o=lathe([(.96,.5),(1.02,.44),(1.09,.44),(1.15,.5),(1.17,.52)],sur,N);rim_o=lathe([(1.15,.47),(1.17,.42),(1.32,.42),(1.35,.47),(1.35,.56)],rim,N);cap_o=lathe([(.001,-.09),(.12,-.075),(.24,-.02),(.33,.10)],cap,N)
        for o in(cone_o,sur_o,rim_o,cap_o): o.hide_render=True
        for i in range(nx):
            for k in range(nz):
                x=(i-(nx-1)/2)*(w+gap);z=z0+h/2+k*(h+gap);y2=y
                V=box((x,y2+1.1,z),(w/2,1.05,h/2),cab,.06)
                # the opening is suggested by a deep black disc behind the cone
                L=[]
                for src in(cone_o,sur_o,rim_o,cap_o): o=link(bpy.data.objects.new('p',src.data));o.location=(x,y2-.52,z);o.scale=(1.08,1,1.08);L.append(o)
                s.c.append((L,i,k,x,z))
    def beat(s,t,amp=.30):
        for L,i,k,x,z in s.c:
            e=kick(t-.012*(abs(i-2)+k))*amp
            for j in(0,3): L[j].location.y=s.y-.52-e
def mats(dark=False):
    w='#A39C90'
    base=dict(sleeve=None,collar=None,robe=None,shoe=mat('#1C1512',.5),skin=mat('#7A4E34',.5),beard=mat('#0E0B0B',.8),hair=mat('#0C0A0B',.6,0,0,.3,0,80),ghutra=mat('#B8B0A4',.8,0,0,0,.3,14),agal=mat('#0B0A0B',.5),kufi=mat('#B0A899',.8,0,0,.06,.2,60),trouser=mat('#15161C',.8,0,0,.2,0,30))
    o=[]
    for r,sh in((w,'#23262E'),('#857A68','#4A1E18'),('#4A4A50','#2B3A44')): d=dict(base);d['robe']=d['sleeve']=d['collar']=mat(r,.8,0,0,0,.3,9);d['shirt']=mat(sh,.8,0,0,0,.2,14);o.append(d)
    return o
def spot(x,y,e,col=(1,.93,.82),size=.16,h=11,dy=-2.):
    l=bpy.data.lights.new('s','SPOT');l.energy=e;l.color=col;l.spot_size=size;l.spot_blend=.5;l.shadow_soft_size=.12;o=link(bpy.data.objects.new('s',l));o.location=(x,y+dy,h);o.rotation_euler=(Vector((x,y,.5))-o.location).to_track_quat('-Z','Y').to_euler()
class Crowd:
    def __init__(s,pos,face=pi,NP=14,lo=True,seed=0):
        ms=mats();s.K=[('ghutra',0),('hair',0),('kufi',1),('ghutra',1),('hair',1),('kufi',0),('hair',2)];s.NP=NP;s.b=[Body(k,ms[i],lo) for k,i in s.K];s.me=[[b.mesh() for _ in range(NP)] for b in s.b];s.o=[]
        for n,(x,y) in enumerate(pos):
            k=int(rnd(n*3.3+seed)*len(s.K))%len(s.K);o=link(bpy.data.objects.new('m',s.me[k][0]));o.location=(x,y,0);o.rotation_euler=(0,0,face+(rnd(n+5)-.5)*.35);z=.95+.1*rnd(n+8);o.scale=(z,z,z);s.o.append((o,k,x,y,n))
    def pose(s,fn,g,off):
        """g: cycles so far (smooth in time); off(x,y,n): each man's own fixed phase"""
        for b,ms in zip(s.b,s.me):
            for j,me in enumerate(ms): b.set(me,*fn(TAU*(j/s.NP+g)))
        for o,k,x,y,n in s.o: o.data=s.me[k][int(math.floor((off(x,y,n)%1)*s.NP))%s.NP]
class Man:
    def __init__(s,kind='ghutra',m=0,at=(0,0),face=pi,scale=1.): s.b=Body(kind,mats()[m]);s.o=link(bpy.data.objects.new('h',s.b.mesh()));s.o.location=(*at,0);s.o.rotation_euler=(0,0,face);s.o.scale=(scale,)*3
    def set(s,R,hip=(0,0,0)): s.b.set(s.o.data,R,hip)
def grid(x0,x1,y0,y1,dx,dy,skip=None,seed=0):
    L=[];n=seed;y=y0;r=0
    while y<y1:
        x=x0+(r%2)*dx/2
        while x<x1:
            n+=1;p=(x+(rnd(n)-.5)*dx*.45,y+(rnd(n+70)-.5)*dy*.45)
            if not(skip and skip(*p)): L.append(p)
            x+=dx
        y+=dy;r+=1
    return L
INFO={}
def sun(p,col,k=1.,fog=.02,fogc=None,ray=1.): INFO.update(p=p,col=col,k=k,fog=fog,fogc=fogc or col,ray=ray)
def A():
    cam=base();ground();W=Wall();lt=[area((0,29,20),(0,0,0),20,5,60000,AMB),area((-12,28,8),(0,2,1),4,14,16000,WARM),area((12,28,8),(0,2,1),4,14,16000,WARM)];area((0,-2,14),(0,26,7),14,4,2600,(.6,.72,1));area((2.6,-4.6,4.2),(0,0,1.2),1.6,2.4,210,COLD);area((-2.4,2.2,3.4),(0,0,1.3),.8,2.4,260,WARM)
    H=Man('ghutra',0,(0,0));C=Crowd(grid(-11,11,2.6,23.5,.95,1.05,lambda x,y:abs(x)<.9 and y<4.5))
    def u(t):
        W.beat(t);b=kick(t);a=.35+.55*pr(t,1.4,2.6);C.pose(lambda T:sway(a,T,0,.6),t*BPM/2,lambda x,y,n:-y*.02+rnd(n)*.12)
        y=-.8*io(pr(t,.45,.95))+1.6*io(pr(t,1.05,1.75))-.8*io(pr(t,2.0,2.5));R=stand();R[4]=rot(-.22+.12*pr(t,.3,.8),y*.8,0);R[3]=rot(-.06,y*.25,0);R[2]=rot(0,y*.2,0);H.set(R)
        q=io(pr(t,1.7,3.95));q0=eo(pr(t,0,1.7));z=lerp(lerp(.75,.95,q0),4.3,q);look(cam,(lerp(.0,-.0,q),lerp(lerp(-2.6,-2.9,q0),-3.6,q),z+.012*b),(0,lerp(6,14,q),lerp(3.9,3.4,q)),lerp(27,27,q),0,None,.0)
        sun((0,26,18.5),AMB,.8+.7*b,.020)
    return u
def B():
    cam=base();ground();area((0,24,7),(0,0,1.4),16,6,30000,AMB);area((-9,10,5),(0,0,1.5),2,5,5000,WARM);area((5,-7,5),(0,0,1.6),3,3,160,COLD)
    C=Crowd(grid(-6.5,6.5,-1.2,14,.82,.95),pi,18,False)
    def u(t):
        a=.25+.85*io(pr(t,5.2,6.0));C.pose(lambda T:head(a,T),t*BPM/2,lambda x,y,n:-.05*y+rnd(n)*.10);s=t-4;q=io(pr(s,0,3.1));look(cam,(lerp(-1.0,.9,q),-6.6,2.95),(lerp(-.15,.15,q),1.2,1.62),84,1.6,(0,-.4,1.75),.16);sun((0,24,5.2),AMB,.75+.55*kick(t),.032)
    return u
def C_():
    cam=base();cone=mat('#2B2620',.42,0,0,.12,0,90);cap=mat('#D89A3A',.2,1.);rim=mat('#7A7064',.25,1.);sur=mat('#0E0D10',.35);n=96
    def disc(pr_,m): o=lathe(pr_,m,n);o.rotation_euler=(-pi/2,0,0);return o
    P=[disc([(.001,.10),(.33,.10),(.6,.27),(.98,.5)],cone),disc([(.001,-.09),(.1,-.08),(.2,-.045),(.28,.02),(.33,.10)],cap)];S_=disc([(.96,.5),(1.02,.44),(1.09,.44),(1.15,.5),(1.17,.52)],sur);disc([(1.15,.47),(1.17,.42),(1.34,.42),(1.37,.47),(1.37,.56),(6,.56)],rim).data.materials[0]=mat('#141317',.4,0,0,.2,0,20);disc([(1.16,.47),(1.18,.41),(1.32,.41),(1.34,.47)],rim)
    # men standing in the cone, no bigger than grains
    N=[];i=0
    for r,c in((.47,8),(.66,12),(.86,16)):
        for j in range(c): i+=1;a=(j+.5*(c%2)+.3*rnd(i))/c*TAU;N.append((r*cos(a),r*sin(a),r))
    C=Crowd([(x,y) for x,y,r in N],0,14)
    for o,*_ in C.o: o.scale=(.135,)*3
    gr=mesh(*(lambda g:(g[0],g[1]))(ico()),mat('#F0C070',.5));gr.hide_render=True;GR=[]
    for k in range(420): o=link(bpy.data.objects.new('g',gr.data));GR.append(o)
    area((-.3,3.4,2.2),(0,0,0),3,1.4,330,AMB);area((-3.0,-.7,1.8),(0,0,0),1,2,190,WARM);area((2.6,-2.4,2.6),(0,0,0),2,2,70,COLD)
    def u(t):
        s=t-7.1;b=kick(t);dz=.13*b
        for o in P: o.location=(0,0,dz)
        hz=lambda r:-(.10+(.17/.27*(r-.33) if r<.6 else .17+.23/.38*(r-.6)))
        C.pose(lambda T:sway(1.0,T,.9,.5),t*BPM/2,lambda x,y,n:rnd(n)*.25)
        p=(t*BPM)%1
        for o,k,x,y,n in C.o: r=math.hypot(x,y);o.location.z=hz(r)+dz+.10*max(0,4*p*(1-p))*(.4+.6*rnd(n));o.rotation_euler=(0,0,math.atan2(-y,-x)+pi/2)
        for k,o in enumerate(GR): r=.36+.6*rnd(k);a=rnd(k+300)*TAU+.05*t;h=(.25+.55*rnd(k+9))*max(0,4*p*(1-p));o.location=(r*cos(a),r*sin(a),hz(r)+dz+h*.55+.006);g=.003+.0045*rnd(k+4);o.scale=(g,)*3
        q=io(pr(s,0,2.1));a=lerp(-.35,.25,q);look(cam,(2.35*sin(a),-2.35*cos(a),lerp(1.75,1.35,q)),(0,-.05,-.02),42,2.6,(0,-.35,-.1),.07);sun((-.2,3.0,1.6),AMB,.45+.5*b,.02)
    return u
def ico():
    f=(1+5**.5)/2;V=[(-1,f,0),(1,f,0),(-1,-f,0),(1,-f,0),(0,-1,f),(0,1,f),(0,-1,-f),(0,1,-f),(f,0,-1),(f,0,1),(-f,0,-1),(-f,0,1)];return V,[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
def D_():
    cam=base();ground('#5A4632',.6);W=Wall(24,5,3);area((0,23.5,9),(0,0,0),16,3,42000,AMB);area((-3,-12,16),(0,4,0),6,6,900,COLD)
    st=(.3,3.2);spot(*st,5200,(1,.95,.88),.17,13,-3);H=Man('ghutra',0,st);C=Crowd(grid(-12,12,-9,21,1.12,1.2,lambda x,y:math.hypot(x-st[0],y-st[1])<1.25),pi,20)
    def u(t):
        s=t-9.2;W.beat(t);a=.25+.35*io(pr(t,9.8,10.6))+.75*io(pr(t,11.3,12.1));up=.9*pr(t,11.2,12.2);C.pose(lambda T:sway(a,T,up,.3),t*.9,lambda x,y,n:.055*math.hypot(x,y-24));H.set(stand());q=io(pr(s,0,4.35));look(cam,(lerp(-1.2,.3,q),lerp(-9.5,-6.2,q),lerp(5.6,14.5,q)),(lerp(0,.3,q),lerp(6.5,4.4,q),lerp(.8,0,q)),lerp(32,36,q),0,None,.04);sun((0,24,10),AMB,.55+.45*kick(t),.012)
    return u
def E():
    cam=base();ground();area((0,16,6.5),(0,0,1),12,5,20000,AMB);area((-7,3,4),(0,0,1.2),1.6,5,1700,WARM);area((5,-7,4),(0,0,1.2),3,4,300,COLD)
    X=[(-1.55,.1,'hair',0),(1.5,0,'kufi',1),(-.85,1.7,'kufi',0),(.95,1.8,'hair',1),(-2.6,1.6,'ghutra',1),(2.7,1.7,'ghutra',0)];L=[Man(k,m,(x,y),0) for x,y,k,m in X];H=Man('ghutra',0,(0,.25),0);spot(0,.25,1500,(1,.93,.84),.17,9,-3.5);C=Crowd(grid(-6,6,3.6,10,1.0,1.1),0,14)
    def u(t):
        s=t-13.55;a=.55+.75*io(pr(t,14.3,15.3))
        for i,m in enumerate(L): m.set(*sway(a,TAU*(t*.85)-i*.35,.95,.2))
        C.pose(lambda T:sway(a,T,.9,.2),t*.85,lambda x,y,n:-.03*x+.1*rnd(n));R=stand();R[4]=rot(.10,0,0);H.set(R);q=io(pr(s,0,2.95));look(cam,(lerp(-.9,.35,q),lerp(-7.6,-6.0,q),lerp(1.1,1.35,q)),(0,.3,1.22),46,2.2,(0,.1,1.4),.13);sun((0,16,5.2),AMB,.7+.45*kick(t),.03)
    return u
def F():
    cam=base();ground('#2A2C30',.35);wl=mat('#7F8791',.8,0,0,.25,0,1.4);mesh([(-14,4.2,-1),(14,4.2,-1),(14,4.2,16),(-14,4.2,16)],[(0,1,2,3)],wl)
    nx,nz=56,70;cloth=mat('#0C0B0F',.6,0,0,.05,.6,30);hook=mat('#C9C2B4',.25,1.);AB=[];XS=[-1.28,-.64,0,.64,1.28]
    def sheet(nx,nz): o=mesh([(0,0,0)]*(nx*nz),[(k*nx+i,k*nx+(i+1)%nx,(k+1)*nx+(i+1)%nx,(k+1)*nx+i) for k in range(nz-1) for i in range(nx)],cloth,True);o.modifiers.new('s','SOLIDIFY').thickness=.007;return o
    def tube(pts,r):
        V=[];n=12;F2=[]
        for i,p in enumerate(pts):
            d=Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)]);d.normalize();a=Vector((1,0,0)) if abs(d.y)>.9 else Vector((0,1,0));b=d.cross(a)
            for j in range(n): V.append(Vector(p)+a*r*cos(j/n*TAU)+b*r*sin(j/n*TAU))
        for i in range(len(pts)-1): F2+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
        return mesh(V,F2,hook,True)
    tube([(-1.85,0,2.12),(1.85,0,2.12)],.022)
    for q in(-1.85,1.85): tube([(q,0,2.12),(q,0,.06)],.022);tube([(q,-.42,.06),(q,.42,.06)],.022)
    for x0 in XS: tube([(x0-.2,0,1.86),(x0,0,1.95),(x0+.2,0,1.86)],.010);tube([(x0,0,1.95),(x0,0,2.02)]+[(x0+.035*sin(a),0,2.105-.05*cos(a)) for a in np.linspace(.2,4.2,12)],.007);AB.append((sheet(nx,nz),sheet(18,30),sheet(18,30),x0))
    l=bpy.data.lights.new('s','SPOT');l.energy=2600;l.color=(.82,.91,1);l.spot_size=.86;l.spot_blend=.35;l.shadow_soft_size=.05;o=link(bpy.data.objects.new('s',l));o.location=(0,-5.6,4.6);o.rotation_euler=(Vector((0,2,1.3))-o.location).to_track_quat('-Z','Y').to_euler();area((0,3.6,5),(0,0,1),3,1,150,COLD)
    # pointing men, out of frame light: only their arms and shadows enter
    L=[Man(k,m,(x,y),f) for k,m,x,y,f in(('ghutra',0,-1.25,-1.9,pi/2+.95),('kufi',1,1.3,-1.8,-pi/2-.95),('hair',0,-.35,-2.7,pi-.1))]
    def u(t):
        s=t-16.5;k=np.linspace(0,1,nz)[:,None];a=np.arange(nx)[None]/nx*TAU;kz=np.linspace(0,1,30)[:,None];az=np.arange(18)[None]/18*TAU
        for n,(o,l1,l2,x0) in enumerate(AB):
            T=t*TAU*.55-n*.75;S=lambda k:.17*np.sin(T-k*.8)*k**1.4;z=1.89-1.60*k;hw=np.where(k<.09,.03+.19*np.sqrt(np.clip(k/.09,0,1)),.22+.13*np.clip((k-.09)/.9,0,1)**1.2);dp=np.where(k<.09,.03+.05*k/.09,.08+.16*np.clip((k-.09)/.9,0,1));c=np.clip(k-.12,0,1)
            fo=1+.20*c*np.sin(a*8+n+1.2*np.sin(k*4+T))+.07*c*np.sin(a*15+n*2);V=np.stack([x0+hw*np.cos(a)*fo+S(k),dp*np.sin(a)*fo+.05*k*np.sin(T*1.3-k*3+1),z+0*a],-1);o.data.vertices.foreach_set('co',V.astype('f').ravel());o.data.update()
            for sg,m in((-1,l1),(1,l2)):
                r=.055+.05*kz;V=np.stack([x0+sg*(.17+.17*kz**.8)+r*np.cos(az)*(1+.1*np.sin(3*az+kz*6))+S(kz*.5)*1.4,r*.8*np.sin(az)-.03*kz,1.84-.78*kz+0*az-sg*.0],-1);m.data.vertices.foreach_set('co',V.astype('f').ravel());m.data.update()
        for i,m in enumerate(L):
            e=eo(pr(s,.05+.12*i,.6+.12*i));n=sin(t*TAU*1.6+i);R=stand();R[1]=rot(.10*e);R[4]=rot(.08+.07*n*e);R[8]=rot(-1.38*e+.05*n*e,0,.26-.10*e) ;R[9]=rot(-.22*(1-e)-.05,0,-.25*e);R[10]=rot(.1*n*e);m.set(R)
        q=io(pr(s,0,2.85));look(cam,(lerp(.6,-.4,q),lerp(-9.4,-8.4,q),1.75),(0,.0,1.3),46,3.2,(0,0,1.3),.12);sun((0,-1,9),COLD,.25,.012,None,.0)
    return u
def G_():
    cam=base();ground();W=Wall(22,5,4);area((0,21.6,13),(0,0,0),18,5,26000,(1,.8,.55));area((-7,2,5),(0,0,1.2),2,5,1700,(1,.8,.6));area((4,-8,4),(0,0,1.2),3,4,340,COLD)
    H=Man('ghutra',0,(0,0),0);C=Crowd(grid(-9.5,9.5,-.6,17,1.18,1.2,lambda x,y:math.hypot(x,(y+.4)*.8)<1.35 or (abs(x)<.8 and y<0)),0,6)
    def u(t):
        s=t-19.35;W.beat(t,.3*(1-pr(t,20.7,20.9)));q=io(pr(t,20.3,21.3));lean=lerp(.5*sin(TAU*(t*.85)),1.0,q)
        def f(T): 
            k=T/TAU;R,h=sway(lerp(.9,1.5,q),lerp(TAU*(t*.85)-T*.12,pi/2+.6*k,q),.9*(1-.55*q));return R,h
        C.pose(f,0,lambda x,y,n:rnd(n));e=io(pr(t,20.4,21.45))
        for o,k,x,y,n in C.o: o.rotation_euler=(0,e*(.42+.30*rnd(n+3)),(rnd(n+5)-.5)*.35)
        R=stand();R[4]=rot(.16-.20*pr(t,20.5,21.3),0,0);H.set(R);z=io(pr(s,0,2.25));look(cam,(lerp(.8,0,z),lerp(-8.4,-5.6,z),lerp(1.0,1.25,z)),(0,0,lerp(1.5,1.25,z)),38,2.8,(0,-.1,1.4),.13);sun((0,21,12),(1,.74,.46),.8+.35*kick(t)*(1-q)+.5*q,.022)
    return u
SH=[A,B,C_,D_,E,F,G_]
if __name__=='__main__':
    out=os.path.abspath(sys.argv[1]);os.makedirs(out,exist_ok=True);T=sys.argv[2];L=[float(x)*FPS for x in T[2:].split(',')] if T.startswith('t=') else range(*map(int,sys.argv[2:5]));cur=None
    for f in L:
        t=f/FPS;n=f'{int(round(f)):04d}';p=f'{out}/{n}.exr'
        if os.path.exists(p) and os.path.exists(f'{out}/{n}.json') and not T.startswith('t='): continue
        i=max(k for k in range(7) if t>=CUT[k]-1e-6);t0=time.time()
        if i!=cur: up=SH[i]();cur=i
        up(t);s=bpy.context.scene;bpy.context.view_layer.update();s.render.filepath=out+'/tmp%d_'%os.getpid()+n+'.exr';bpy.ops.render.render(write_still=True);c=w2c(s,s.camera,Vector(INFO['p']));d=dict(INFO);d['uv']=[c.x,1-c.y,c.z];d['shot']=i;json.dump(d,open(f'{out}/{n}.json','w'));os.replace(s.render.filepath,p);print('F',n,i,round(time.time()-t0,1),file=sys.stderr,flush=True)
