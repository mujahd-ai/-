# python3 film.py <out dir> <first|t=1.2,3.4|list=part> <last> <step> <scale%> <samples>
import bpy,sys,os,time,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);bpy.ops.wm.read_factory_settings(use_empty=True)
from timing import *
import yarn as Y
from yarn import *
from mathutils import Vector,Matrix
S=Y.S=bpy.context.scene;SC=int(sys.argv[5]) if len(sys.argv)>5 else 40;SP=int(sys.argv[6]) if len(sys.argv)>6 else 6
cl=lambda x:max(0.,min(1.,x));pr=lambda t,a,b:cl((t-a)/(b-a));io=lambda x:x*x*(3-2*x);eo=lambda x:1-(1-x)**3;mix=lambda a,b,q:a+(b-a)*q;rnd=lambda i:(math.sin(i*127.1+3.7)*43758.5453)%1
def back(x,s=1.9): x=cl(x)-1;return x*x*((s+1)*x+s)+1
r=S.render;r.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=SP;c.use_adaptive_sampling=False;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_quality=os.environ.get('DN','FAST');c.max_bounces=int(os.environ.get('MB','2'));c.diffuse_bounces=max(1,c.max_bounces-1);c.glossy_bounces=1;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=2;c.sample_clamp_direct=10;c.light_sampling_threshold=.03
r.use_persistent_data=True;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=SC;r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','4'));i_=r.image_settings;i_.file_format='OPEN_EXR';i_.color_depth='16';i_.exr_codec='DWAA'
WD=bpy.data.worlds.new('w');S.world=WD;WD.use_nodes=True;BG=WD.node_tree.nodes['Background']
def mat(col,rough=.7,metal=0.,bump=.1,sc=9.,emit=0.):
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links;p=n['Principled BSDF'];p.inputs['Base Color'].default_value=(*lin(col),1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Emission Color'].default_value=(*lin(col),1);p.inputs['Emission Strength'].default_value=emit
    if bump: t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=5;g=n.new('ShaderNodeNewGeometry');L.new(g.outputs['Position'],t.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.05;L.new(t.outputs[0],b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal'])
    return m
def box(a,b,m,bev=.0):
    V=[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])];o=raw(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,smooth=False)
    if bev: q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3
    return o
def ngon(P,m,y0,y1,ax='y',bev=0):
    """outline pushed along y (or x)"""
    n=len(P);f=(lambda a,z,d:(a,d,z)) if ax=='y' else (lambda a,z,d:(d,a,z));me=bpy.data.meshes.new('n');me.from_pydata([f(a,z,y0) for a,z in P]+[f(a,z,y1) for a,z in P],[],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]);me.materials.append(m);o=link(bpy.data.objects.new('n',me))
    if bev: q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3
    return o
def sphere(r,m,n=14):
    a=np.linspace(0,pi,n//2+2);q=np.arange(n)/n*TAU;V=np.stack([np.outer(np.sin(a),np.cos(q)),np.outer(np.sin(a),np.sin(q)),np.repeat(np.cos(a)[:,None],n,1)],-1).reshape(-1,3)*r;i=np.arange(len(a)-1)[:,None]*n;j=np.arange(n)[None];k=(j+1)%n;return raw(V,np.stack([i+j,i+n+j,i+n+k,i+k],-1).reshape(-1,4),m)
# ------------------------------------------------ floor: oak in the living room, dusty round the rug
CX,CY=6.62,.9
def floor():
    m=bpy.data.materials.new('f');m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;p=n['Principled BSDF'];at=n.new('ShaderNodeAttribute');at.attribute_name='col';g=n.new('ShaderNodeNewGeometry');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.3,26,26);L(g.outputs['Position'],mp.inputs[0]);nz=n.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.2;nz.inputs['Detail'].default_value=6;nz.inputs['Distortion'].default_value=.6;ad=n.new('ShaderNodeVectorMath');ad.operation='ADD';L(mp.outputs[0],ad.inputs[0]);L(at.outputs['Alpha'],ad.inputs[1]);L(ad.outputs[0],nz.inputs['Vector'])
    ra=n.new('ShaderNodeMapRange');ra.inputs[1].default_value=.3;ra.inputs[2].default_value=.72;ra.inputs[3].default_value=.5;ra.inputs[4].default_value=1.25;L(nz.outputs[0],ra.inputs[0]);v=n.new('ShaderNodeVectorMath');v.operation='SCALE';L(at.outputs['Color'],v.inputs[0]);L(ra.outputs[0],v.inputs['Scale'])
    # dust: everywhere in the second room except under the rug
    s=n.new('ShaderNodeSeparateXYZ');L(g.outputs['Position'],s.inputs[0])
    def M(op,a,b=None):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: L(x,q.inputs[i])
        return q.outputs[0]
    ex=n.new('ShaderNodeTexNoise');ex.inputs['Scale'].default_value=16;ex.inputs['Detail'].default_value=4;L(g.outputs['Position'],ex.inputs['Vector']);d=M('MAXIMUM',M('SUBTRACT',M('ABSOLUTE',M('SUBTRACT',s.outputs[0],CX)),RH/2),M('SUBTRACT',M('ABSOLUTE',M('SUBTRACT',s.outputs[1],CY)),RW/2));d=M('ADD',d,M('MULTIPLY',M('SUBTRACT',ex.outputs[0],.5),.05));k=M('MULTIPLY',M('MINIMUM',M('MAXIMUM',M('MULTIPLY',d,45.),0.),1.),M('MINIMUM',M('MAXIMUM',M('MULTIPLY',M('SUBTRACT',s.outputs[0],3.3),1.2),0.),.86))
    mx=n.new('ShaderNodeMix');mx.data_type='RGBA';L(k,mx.inputs[0]);L(v.outputs[0],mx.inputs[6]);du=n.new('ShaderNodeVectorMath');du.operation='SCALE';du.inputs[0].default_value=tuple(lin('#CDBEA8'));L(M('ADD',M('MULTIPLY',ra.outputs[0],.35),.55),du.inputs['Scale']);L(du.outputs[0],mx.inputs[7]);L(mx.outputs[2],p.inputs['Base Color']);L(M('ADD',M('MULTIPLY',k,.45),.33),p.inputs['Roughness']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.10;b.inputs['Distance'].default_value=.02;L(nz.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
    V=[];F=[];C=[];w=.165;q=0;B=[lin(x) for x in('#8A4E28','#7A4222','#95592F','#6E3B1E')]
    for j in range(-36,20):
        x=-4-rnd(j)*1.5
        while x<10.2:
            l=1.25+.7*rnd(q+.5);g_=.0035;a=[(x+g_,j*w+g_),(x+l-g_,j*w+g_),(x+l-g_,j*w+w-g_),(x+g_,j*w+w-g_)];o=len(V);V+=[(u,y,0) for u,y in a]+[(u,y,-.03) for u,y in a];F+=[(o,o+1,o+2,o+3)]+[(o+i,o+4+i,o+4+(i+1)%4,o+(i+1)%4) for i in range(4)];C+=[B[int(rnd(q)*4)]*(.85+.3*rnd(q+9))]*8;x+=l;q+=1
    raw(V,F,m,np.array(C),smooth=False);box((-6,-7,-.06),(11,5,-.03),mat('#140A05',.9,0,0))
floor()
WALL=mat('#C98A55',.92,0,.12,7);WALB=mat('#8E97A6',.95,0,.12,7);WOOD=mat('#4A2716',.5,0,.1,20);TRIM=mat('#3A1E10',.55,0,.08,20)
AW=.72;AH=1.25;ARCH=[(CY-AW,0)]+[(CY-AW*cos(a),AH+AW*1.18*sin(a)) for a in np.linspace(0,pi,30)]+[(CY+AW,0)]
RA=[] # living room only
def room():
    RA.append(box((-3.2,2.3,0),(3.0,2.42,3.6),WALL));RA.append(box((-3.32,-7,0),(-3.2,2.4,3.6),WALL));RA.append(box((-3.3,-7,3.6),(3.3,2.4,3.7),mat('#A9683B',.95,0,0)))
    P=[(-7,0)]+ARCH+[(2.42,0),(2.42,3.6),(-7,3.6)];ngon(P,WALL,3.0,3.32,'x')
    box((3.32,3.4,0),(10,3.5,4.2),WALB);box((9.4,-3,0),(9.5,3.5,4.2),WALB);box((3.32,2.42,0),(3.40,3.5,4.2),WALB);box((9.36,-3,0),(9.4,3.4,.14),TRIM);box((3.32,-3,4.2),(9.5,3.5,4.3),WALB)
    for a,b in(((-3.2,2.26,0),(3.0,2.3,.16)),((2.96,CY+AW,0),(3.0,2.3,.16)),((2.96,-7,0),(3.0,CY-AW,.16))): RA.append(box(a,b,TRIM))
    # window with snow
    x0,x1,z0,z1=-2.05,-.85,1.25,2.75;fr_=[box((x0-.07,2.2,z0-.07),(x1+.07,2.3,z0+.03),WOOD,.012),box((x0-.07,2.2,z1-.03),(x1+.07,2.3,z1+.07),WOOD,.012),box((x0-.07,2.2,z0),(x0+.03,2.3,z1),WOOD,.012),box((x1-.03,2.2,z0),(x1+.07,2.3,z1),WOOD,.012),box(((x0+x1)/2-.025,2.21,z0),((x0+x1)/2+.025,2.28,z1),WOOD,.008),box((x0,2.21,(z0+z1)/2-.025),(x1,2.28,(z0+z1)/2+.025),WOOD,.008),box((x0-.14,2.12,z0-.12),(x1+.14,2.3,z0-.06),WOOD,.012)]
    sky=raw([(x0,2.296,z0),(x1,2.296,z0),(x1,2.296,z1),(x0,2.296,z1)],[(0,1,2,3)],mat('#2F62A8',.9,0,0,9,1.0));RA.extend(fr_+[sky]);return (x0,x1,z0,z1)
WN=room();SKY=RA[-1]
snow=Cloud(sphere(1,None and 0 or mat('#FFFFFF',.9,0,0,9,1.5),8),mat('#FFFFFF'));SN=np.random.default_rng(2).random((110,4))
def snowing(t):
    x0,x1,z0,z1=WN;n=len(SN);z=z1-((SN[:,1]+t*(.10+.10*SN[:,2]))%1)*(z1-z0);x=x0+((SN[:,0]+.02*np.sin(t*1.2+SN[:,3]*9))%1)*(x1-x0);snow.set(np.stack([x,np.full(n,2.288),z],1),np.zeros((n,3)),np.repeat((.006+.010*SN[:,2:3]),3,1)*[1,.3,1],np.ones((n,3)))
# ------------------------------------------------ wool things
WI=wool();v,f=stitch();ST=raw(v,f,WI);ST2=raw(v,f,WI)
TR=Tree(ST,WI,mat('#0C3319',.95,0,0));RG=Rug(ST2,WI,mat('#2A0D12',.95,0,0),CX,CY);TH=Thread(.0125)
RA.append(box((-.11,-.11,0),(.11,.11,.36),TRIM,.02));[RA.append(box((-.42+.0*i,-.05,.0),(.42,.05,.07),TRIM,.015)) for i in range(1)]
v,f=pompom();POM=Cloud(raw(v,f,WI),WI)
PD=[] # length on the profile, angle, size, colour
for i,(E,u,n,z) in enumerate([(TR.edge[0],.20,9,.105),(TR.edge[1],.21,8,.092),(TR.edge[2],.16,7,.078),(TR.edge[3],.15,5,.062)]):
    for k in range(n): PD.append((E+u+.05*(k%2),(k+.35*i+.2)/n*TAU,z*(.88+.24*rnd(k+i*9)),[RED,GLD,CRM][(k+i)%3]))
PO=np.array([p[0] for p in PD]);PN=len(PD)
BL=[] # fairy lights
for i,E in enumerate(TR.edge):
    n=[26,21,15,11][i];BL+=[(E+.40+.035*sin(k*1.9)*0+.03*sin(k/n*TAU*3),k/n*TAU) for k in range(n)]
    if i<3: BL+=[(E+.09+.02*sin(k/n*TAU*4),(k+.5)/n*TAU) for k in range(n)]
BL=np.array(sorted(b for b in BL if b[0]<TR.L-.04));BU=Cloud(sphere(1,wool('bulb',True,True),8),None)
BP=np.array([TR.at(o,a,.022) for o,a in BL])
gold=mat('#D8942A',.55,0,.35,60);STAR=[ngon(star5(.17),gold,-.028,.028,bev=.02)]
for k,s in enumerate((.98,.74,.5)):
    P=np.array([(x*s*.17,0,z*s*.17) for x,z in star5(1)+[star5(1)[0]]]);u=np.linspace(0,10,140);P=np.stack([np.interp(u,range(11),P[:,i]) for i in range(3)],1);P[:,1]=-.032;V,F=ply(P,.013,.06,6,3);STAR.append(raw(V,F,FW,np.tile(lin('#F0B03A'),(len(V),1))))
SE=link(bpy.data.objects.new('s',None));[setattr(o,'parent',SE) for o in STAR];SE.rotation_euler=(0,0,0)
GF=[]
def gift(x,y,s,h,c,rb,rz):
    e=link(bpy.data.objects.new('e',None));e.location=(x,y,0);e.rotation_euler=(0,0,rz);R=mat(rb,.4,0,0);L=[box((-s,-s,0),(s,s,h),mat(c,.75,0,.08,30),.015),box((-s-.004,-.035,0),(s+.004,.035,h+.004),R,.004),box((-.035,-s-.004,0),(.035,s+.004,h+.004),R,.004)]
    for q in(-1,1):
        u=np.linspace(0,TAU,24);P=np.stack([q*(.075-.075*np.cos(u)),0*u,h+.02+.05*np.sin(u)*1.0+.02],1);V,F=tubes(P,.014,6);L.append(raw(V,F,R))
    for o in L:o.parent=e
    GF.extend(L)
gift(-.98,-.62,.21,.36,'#B3202A','#F2E6CF',.25);gift(-.62,-1.02,.15,.22,'#EFE3CC','#B3202A',-.2);gift(.98,.35,.18,.40,'#D89A28','#8C1A22',.3);RA+=GF
# words knitted on the floor above the rug
def words():
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype(D+'/fonts/cairo.ttf',200);f.set_variation_by_axes([760] if len(f.get_variation_axes())==1 else [{'Weight':780}.get(a['name'].decode() if isinstance(a['name'],bytes) else a['name'],0) for a in f.get_variation_axes()]);im=Image.new('L',(1400,460));ImageDraw.Draw(im).text((700,230),'وهذا عيدنا',255,f,anchor='mm',direction='rtl',language='ar');a=np.array(im);y,x=np.where(a>99);a=a[y.min():y.max()+1,x.min():x.max()+1];w=92;h=round(w*a.shape[0]/a.shape[1]);m=np.array(Image.fromarray(a).resize((w,h),Image.BOX))>120;y,x=np.where(m);o=np.lexsort((y,-x));return y[o],x[o],w,h
wy,wx,ww,wh=words();WS=.0118;WP=np.stack([CX+RH/2+.16+(wh-wy)*WS,CY-(wx-ww/2+.5)*WS,np.full(len(wy),.010)],1);WR=RG.r[:1].repeat(len(wy),0);WC=lin('#C8182A')*(.85+.3*np.random.default_rng(4).random((len(wy),1)));WO=Cloud(ST2,WI)
# ------------------------------------------------ light
def area(loc,to,sx,sy,col): d=bpy.data.lights.new('a','AREA');d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.color=col;o=link(bpy.data.objects.new('a',d));o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
KEY=area((-2.2,-4.2,3.2),(0,0,1.0),1.5,1.2,(1,.80,.58));RD=bpy.data.lights.new('r','SPOT');RD.spot_size=1.5;RD.spot_blend=1;RD.shadow_soft_size=.35;RD.color=(1,.62,.34);RIM=link(bpy.data.objects.new('r',RD));RIM.location=(2.3,1.7,2.7);RIM.rotation_euler=(Vector((0,0,1.4))-RIM.location).to_track_quat('-Z','Y').to_euler();RIM.visible_camera=False;WL=area((-1.7,2.05,2.0),(-.6,-1.5,0),1.2,1.4,(.36,.58,1));BLU=area((6.2,-2.2,3.2),(5.6,1.6,0),2.4,1.4,(.40,.56,1));CLO=area((-1.0,-1.9,2.0),(0,-.7,1.0),.5,.5,(1,.84,.64))
GP=bpy.data.lights.new('p','POINT');GP.color=(1,.62,.25);GP.shadow_soft_size=.5;GPO=link(bpy.data.objects.new('p',GP));GPO.location=(.1,-1.7,1.1);GPO.visible_camera=False
SUN=bpy.data.lights.new('s','SPOT');SUN.spot_size=1.35;SUN.spot_blend=.15;SUN.shadow_soft_size=.045;SO=link(bpy.data.objects.new('s',SUN));SO.visible_camera=False
GB=[];gm=mat('#000000',1,0,0);ge=link(bpy.data.objects.new('ge',None))
for a,b in(((-3,-3),(-.52,3)),((.52,-3),(3,3)),((-.52,-3),(.52,-.80)),((-.52,.80),(.52,3))): GB.append(box((a[0],a[1],0),(b[0],b[1],.01),gm))
for k in(-.0,): GB.append(box((k-.022,-.8,0),(k+.022,.8,.01),gm))
for k in(-.42,0,.42): GB.append(box((-.52,k-.022,0),(.52,k+.022,.01),gm))
for o in GB: o.parent=ge;o.visible_camera=False;o.visible_diffuse=False;o.visible_glossy=False
def sunlight(px,py,pz,e,col,wd=1.):
    """window light on the floor of the second room"""
    SO.location=(px,py,pz);tg=Vector((CX+.12,CY-.05,0));d=tg-SO.location;SO.rotation_euler=d.to_track_quat('-Z','Y').to_euler();SUN.energy=e;SUN.color=col;ge.location=SO.location+d*.42;ge.rotation_euler=d.to_track_quat('-Z','Y').to_euler();k=d.length*.42/1.9;ge.scale=(k*.86*wd,k*.78*wd,1)
CM=bpy.data.cameras.new('c');CO=link(bpy.data.objects.new('c',CM));S.camera=CO;CM.sensor_fit='VERTICAL';CM.sensor_height=36;CM.clip_start=.01
def cam(p,to,lens=35,fst=0,foc=None,roll=0):
    p,to=Vector(p),Vector(to);CO.location=p;CO.rotation_euler=((to-p).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler();CM.lens=lens;CM.dof.use_dof=fst>0
    if fst: CM.dof.aperture_fstop=fst;CM.dof.focus_distance=foc or (to-p).length
def show(L,v):
    for o in L:
        if o.hide_render==v:o.hide_render=not v
RB=[RG.cl.o,RG.ft,RG.fb]+GB+[SO,BLU];TA=[TR.cl.o,POM.o,BU.o,WL,KEY,RIM,GPO,SE]+STAR
KT=Thread(.017)
def floorpath(P,t,sw=.05,x1=1.15):
    """from the rug, through the arch, to the foot of the tree"""
    x0=P[0];xs=np.array([x0-.10,x0-.45,mix(x0,3.1,.6),3.5,2.7,1.9]);A=[P,P+np.array([-.045,.0,-.004])]
    for i,x in enumerate(xs): A.append((x,mix(CY,P[1],[.8,.35,.1,0,0,0][i])+sw*sin(i*1.9+t*1.7)*(1 if i<5 else .5)+[0,0,0,.0,-.12,-.45][i],TH.r))
    return A
def treeend(o,ang=-.62):
    q=TR.at(max(o-TR.h*.4,0),ang,.012);out=np.array([cos(ang),sin(ang),0]);b=np.array([1.42,-.78,TH.r]);return [b,b+np.array([-.05,-.01,.045]),(b*.55+q*.45)+out*.03,q+out*.02,q]
def ribbon(o,k,full): # pompoms sitting at their places; k = size
    return
# pompoms: position while knitted, then falling when their row is gone
def poms(lim,t=None,goff=None):
    P=[];Z=[];C=[];R=[]
    for i,(o,a,z,c) in enumerate(PD):
        k=back(cl((lim-o)/.10)) if goff is None else 1.
        if k<=.01: continue
        p=TR.at(o,a,z*.62)
        if goff is not None and t>goff(o):
            u=t-goff(o);zf=z*.92;v0=.5;T1=(v0+math.sqrt(v0*v0+2*9*max(p[2]-zf,0)))/9;out=.55+.5*rnd(i);h=p[2]+v0*u-4.5*u*u
            if u>T1: w=u-T1;v1=1.5*(.6+.4*rnd(i+3));h=zf+max(0,v1*w-4.5*w*w) if w<v1/4.5 else zf
            s=out*(T1*1.0+.35*(1-math.exp(-2.5*max(0,u-T1))) if u>T1 else u);p=np.array([p[0]+cos(a)*s*.8,p[1]+sin(a)*s*.8,h]);rr=(u*2*cos(a+1.57) if u<T1+.8 else (T1+.8)*2*cos(a+1.57))
        else: rr=0
        P.append(p);Z.append([z*k]*3);C.append(c*1.05);R.append([rr,rr*.6,rnd(i)*6])
    POM.set(np.array(P).reshape(-1,3),np.array(R).reshape(-1,3),np.array(Z).reshape(-1,3),np.array(C).reshape(-1,3))
def bulbs(lim,on,t):
    i=BL[:,0]<lim-.02;v=on(np.nonzero(i)[0])[:,None];BU.set(BP[i],np.zeros((i.sum(),3)),np.full((i.sum(),3),.017),np.array([1.,.72,.34])*(v*9+.02))
def star(k,o,glow=0.):
    SE.location=(0,-.02,TR.at(min(o,TR.L),0)[2]+.13*k);SE.scale=(max(k,1e-3),)*3;show(STAR,k>.02);SE.rotation_euler=(0,0,.10);b=gold.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];b.default_value=glow
L=TR.L;TS=T(6.75)
def growth(t): return mix(.20*L,L,io(pr(t,A1-.25,TS))*.55+.45*pr(t,A1-.25,TS))
def scene(t):
    RAv=t<A3 or A4<=t<A5;RBv=not(t<A1 or A4<=t<A5);show(RA,RAv);show(TA,RAv);show([GPO],A1<=t<A2 or A4<=t<A5);show(RB,RBv);show([CLO],t<A1);show([WO.o],T(48.7)<t<A6);BG.inputs[0].default_value=(.10,.13,.2,1);BG.inputs[1].default_value=.35;SKY.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.;show([RG.cl.o,RG.bk] if RG.bk else [],RBv)
    if KT.o: show([KT.o],t>=A6)
    KEY.data.energy=215;RIM.data.energy=130;WL.data.energy=45;BLU.data.energy=170;GP.energy=0;CLO.data.energy=0
    if RAv: snowing(t)
    if t<A1: # ---- needle-close: the row being knitted
        u=t/A1;row=round((TR.edge[1]+.0)/TR.h)+6;lim=(row+mix(.690,.765,u))*TR.h;TR.set(lim,True);w=TR.at(lim-TR.h*.4,(lim/TR.h-row)*TAU,.012);poms(lim*.93);bulbs(0,lambda i:np.ones(len(i)),t);star(0,L)
        TH.set(spline([w,w+[.03,-.03,.012],w+[.12,-.10,.0],w+[.30,-.24,-.12],w+[.62,-.42,-.42]],20),t*.28,col=GRN*1.05,ds=.006);cp=(.40+.08*u,-1.50+.05*u,1.36-.02*u);cam(cp,(-.07+.05*u,-.62,1.09),35,1.3,(Vector(cp)-Vector(w)).length);KEY.data.energy=70;CLO.data.energy=16;RG.set(0);show([RG.bk],False);return
    if t<A2: # ---- the tree is knitted by itself, then the camera finds the doorway
        lim=growth(t);TR.set(lim);poms(lim);sk=pr(t,TS-.05,TS+.45);bulbs(lim,lambda i:np.where((i*.7919)%1<.0,0,1)*(.75+.25*np.sin(t*3+i*2.4))*cl(.2+pr(t,A1,TS)),t);star(back(sk),L,.5*sk);GP.energy=19*pr(t,A1+1,TS+.4)
        q=pr(t,A1,A2);RG.set(mix(.985,.93,q));p=np.array([CX-RH/2+.02,CY+.2,.012]);tug=math.exp(-((t-T(10.72))/.10)**2);A=floorpath(p,t*.8 if t<T(10.4) else T(10.4)*.8,.055*(1-.9*pr(t,T(10.4),T(10.6))))+treeend(lim if t<TS else L+.0);A[-3]=A[-3]+np.array([.0,-.02,-.10*(1-pr(t,T(10.45),T(10.6)))]);TH.set(spline(A,18),t*.55+.5*pr(t,T(10.55),T(10.85)))
        a=io(pr(t,A1,TS+.3));b=io(pr(t,TS+.1,T(10.3)));s=pr(t,T(10.55),A2);c_=Vector((.0,-5.0,.95)).lerp(Vector((.10,-5.35,1.25)),a).lerp(Vector((.35,-5.0,1.05)),b);e=Vector((.05,0,.62)).lerp(Vector((.05,0,1.42)),a).lerp(Vector((1.32,.3,1.20)),b);cam(c_+Vector((s*.35,s*s*.9,-s*.25)),e+Vector((s*.6+.01*tug,0,-.35*s*s-.02*tug)),35);sunlight(5.0,-1.9,3.6,500,(.55,.70,1));return
    if t<A4: # ---- along the thread to where it comes from
        TR.set(L);poms(L);bulbs(L,lambda i:np.full(len(i),.9),t);star(1,L,.5);show(TA+STAR,t<T(14.6));show(RA,t<T(16.2));z0=T(21.6)
        q=mix(.93,.80,pr(t,A2,T(18.2))) if t<T(18.2) else mix(.80,0,(lambda u:u*(.65+.35*u))(pr(t,T(18.2),z0-.45)));w=RG.set(q);tail=pr(t,z0-.45,z0+.12)
        if t<z0+.14:
            sw=mix(.05,.10,pr(t,T(16),T(18)));A=spline(floorpath(w,t*1.5,sw)+[np.array([1.42,-.78,TH.r])],18)
            if tail: d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]);k=np.searchsorted(d,2.3*tail**1.6);A=A[min(k,len(A)-20):]
            TH.set(A,t*.9+.9*tail);show([TH.o],True)
        else: show([TH.o],False)
        k=pr(t,A2,T(16.4));k=k*.6+.4*io(k);u=io(pr(t,T(16.0),T(18.9)));c_=Vector((1.22,.60,.26)).lerp(Vector((4.75,.80,.27)),k);e=Vector((3.3,.95,.42)).lerp(Vector((6.1,.9,.16)),k);d=pr(t,T(18.9),A3);ov=Vector((CX-.012,CY,2.62-.10*d));v=c_.lerp(ov,u);v.z=c_.z+(ov.z-c_.z)*u**.8;v.x=c_.x+(ov.x-c_.x)*u**1.35;e=e.lerp(Vector((CX,CY,0)),io(pr(t,T(16.0),T(18.0))));cam(v,e,mix(23,35,io(pr(t,A2,T(15.5)))),2.8 if u<.02 else 0,1.1)
        g=io(pr(t,T(28.2),T(33.6)));m=pr(t,A2,A4);sunlight(mix(4.9,5.6,m),mix(-1.7,-1.9,g),mix(3.4,3.0,g),mix(760,1050,g),(mix(.55,1,g),mix(.70,.74,g),mix(1,.46,g)));BLU.data.energy=mix(190,24,g)*mix(1,.62,pr(t,T(17),T(19)));BG.inputs[0].default_value=(mix(.10,.20,g),mix(.13,.14,g),mix(.2,.12,g),1);KEY.data.energy=215*(1-.6*pr(t,A2,T(15)));return
    if t<A5: # ---- the lights go out, and the wool leaves the tree
        a,b=T(35.5),T(40.6);x0,x1=T(41.0),T(44.75);u=pr(t,x0,x1);lim=L-(L-.02)*(u*(.6+.4*u)) if t>x0 else L
        goff=lambda o:x0+(x1-x0)*((-.6+math.sqrt(.36+1.6*cl((L-o)/(L-.02))))/.8);n=len(BL);k=pr(t,a,b)*(n+6);TR.set(lim);poms(L,t,goff);bulbs(lim,lambda i:np.clip(i+1.-k+3,0,3)/3,t);sk=1-pr(t,T(40.75),T(41.05));star(sk,L,.5*(1-pr(t,b-.3,b+.2)))
        dk=pr(t,a-.3,b);KEY.data.energy=mix(56,26,dk);RIM.data.energy=mix(60,18,dk);WL.data.energy=mix(70,95,dk);GP.energy=mix(13,0,dk);BG.inputs[1].default_value=mix(.3,.22,dk)
        if t>T(40.7): A=[np.array(p,float) for p in((5.2,CY,TH.r),(3.4,CY+.03*sin(t*5),TH.r),(2.5,CY-.2,TH.r),(1.9,.1+.05*sin(t*6),TH.r))]+treeend(max(lim,.02));A[-3]=A[-3]+np.array([.02*sin(t*9),0,0]);TH.set(spline(A,18),-t*2.2,col=None);show([TH.o],True)
        elif TH.o: show([TH.o],False)
        z=io(pr(t,T(40.95),A5));cam((0.02,-5.9+.25*z,1.25-.1*z),(.05,0,1.86-.16*z),35);return
    if t<A6: # ---- it comes back, row by row
        q=mix(.035,1,(lambda u:u*(1.25-.25*u))(pr(t,A5-.05,T(51.6))));w=RG.set(q);g=1.;fin=pr(t,T(51.6),T(52.2));sunlight(5.55,-1.9,3.0,1150,(1,.77,.50),mix(1.,1.5,io(pr(t,A5+.3,T(49.6)))));BLU.data.energy=16;BG.inputs[0].default_value=(.22,.16,.12,1);BG.inputs[1].default_value=.42
        a=io(pr(t,A5+.3,T(49.6)));cx=CX+RH/2;cam((mix(cx-.36,CX-.03,a)-.012,CY,mix(1.08,3.34,a)-.05*pr(t,T(49.6),A6)),(mix(cx-.36,CX-.03,a),CY,0),35)
        e=np.array([CX-RH/2,CY-RW/2+.02,.012]);w=w*(1-io(fin))+e*io(fin);x=min(w[0],CX-RH/2+.3);A=[w,w+[-.04,0,-.002],(w[0]-.22,mix(w[1],CY,.35)+.05*sin(t*3.1),TH.r),(w[0]-.55,CY-.1+.09*sin(t*2.3+1),TH.r),(w[0]-1.1,CY+.10*sin(t*1.9+2),TH.r),(w[0]-1.9,CY-.1,TH.r)];TH.set(spline(A,20),-t*1.3,col=None);show([TH.o],True)
        n=int(len(WP)*pr(t,T(49.0),T(52.6))**.95);k=np.clip((n-np.arange(n))/14,0,1)[:,None];WO.set(WP[:n],WR[:n],np.full((n,3),WS*1.04)*(.3+.7*k),WC[:n]);return
    # ---- the knot
    show([TH.o],False);RG.set(1);show([RG.cl.o,RG.ft,RG.fb,RG.bk],True);u=pr(t,A6-.2,T(55.45));k=1-(1-io(u))**1.3;s=mix(.075,.029,k);h=np.linspace(-2.12,2.12,90);K=np.stack([(h**3-3*h),(h**4-4*h**2),(h**5/5-2*h)],1);K[:,1]-=1.;K*=np.array([1.05,.72,.42])*s;R_=.0125;K[:,2]+=R_*1.3+.55*s*1.0;ang=math.atan2(-.94,-.35);ca,sa=cos(ang),sin(ang);cn=np.array([CX-RH/2-.004,CY-RW/2+.012,.016]);mid=cn+np.array([-.35,-.94,0])*mix(.31,.165,k);K=np.stack([K[:,0]*ca-K[:,1]*sa,K[:,0]*sa+K[:,1]*ca,K[:,2]],1)+mid
    d=np.array([-.35,-.94,0]);A=np.concatenate([[cn+[.05,.03,-.004],cn],K,[K[-1]*[1,1,.6]+d*.07+[0,0,.004],K[-1]*[1,1,.5]+d*.35,K[-1]*[1,1,.4]+d*.9]]);A[:,2]=np.maximum(A[:,2],.0145);KT.set(spline(A,5),-.25*k,col=lin('#C8101C'),pitch=.07,rad=R_,ds=.005)
    sunlight(5.25,-1.7,2.8,900,(1,.80,.55));BLU.data.energy=20;BG.inputs[0].default_value=(.22,.17,.14,1);BG.inputs[1].default_value=.45;z=pr(t,A6,DUR);f=Vector(mid);cp=(cn[0]-.92+.06*z,cn[1]-.52+.03*z,.52-.03*z);cam(cp,(cn[0]+.0,cn[1]-.03,.085),46,2.2,(Vector(cp)-f).length)
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);m=sys.argv[2]
    if m.startswith('t='): F=[round(float(x)*30) for x in m[2:].split(',')]
    elif m.startswith('list='): k,n=map(int,m[5:].split(','));F=frames()[k::n]
    else: F=range(int(m),int(sys.argv[3]),int(sys.argv[4]))
    for f in F:
        p=f'{O}/{f:04d}.exr'
        if os.path.exists(p): continue
        t0=time.time();scene(f/30);t1=time.time();r.filepath=p[:-4]+f'.{os.getpid()}.exr';c.seed=f;bpy.ops.render.render(write_still=True);os.replace(r.filepath,p);print('F',f,round(t1-t0,2),round(time.time()-t0,2),flush=True)
