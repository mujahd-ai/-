# the plain of Yarmouk and everybody on it: figurines built from code, crowds as points with instances
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Matrix,Quaternion
S.render.use_motion_blur=False;S.cycles.glossy_bounces=1;S.cycles.transparent_max_bounces=12
S.view_layers[0].use_pass_z=True;_i=S.render.image_settings
try: _i.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
_i.file_format='OPEN_EXR_MULTILAYER';_i.color_depth='16'
NT=lambda m:(m.node_tree.nodes,m.node_tree.links.new)
RNG=np.random.default_rng(7);sst=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
def light(kind,at,to,col,size=.3):
    l=bpy.data.lights.new('l',kind);l.color=col;l.energy=0
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=link(bpy.data.objects.new('l',l));o.location=at
    if to is not None: o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return o
def vary(col,amt=.35,rough=.7,metal=0.,hue=.02,coat=0.):
    """painted figurine: every copy a little different"""
    m=bpy.data.materials.new('v');m.use_nodes=True;n,L=NT(m);p=n['Principled BSDF'];i=n.new('ShaderNodeObjectInfo');h=n.new('ShaderNodeHueSaturation');h.inputs['Color'].default_value=(*lin(col),1);a=n.new('ShaderNodeMapRange');L(i.outputs['Random'],a.inputs[0]);a.inputs[3].default_value=1-amt;a.inputs[4].default_value=1+amt;L(a.outputs[0],h.inputs['Value']);w=n.new('ShaderNodeMath');w.operation='MULTIPLY';L(i.outputs['Random'],w.inputs[0]);w.inputs[1].default_value=17.3;f=n.new('ShaderNodeMath');f.operation='FRACT';L(w.outputs[0],f.inputs[0]);b=n.new('ShaderNodeMapRange');L(f.outputs[0],b.inputs[0]);b.inputs[3].default_value=.5-hue;b.inputs[4].default_value=.5+hue;L(b.outputs[0],h.inputs['Hue']);L(h.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Coat Weight'].default_value=coat;return m
def glowy(c,e):
    m=vary(c,.08,.4);p=m.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(*lin(c),1);p.inputs['Emission Strength'].default_value=e;m.cycles.emission_sampling='NONE';return m
SKIN=vary('#8A5A3C',.3,.6);STEEL=vary('#AEB4BA',.15,.28,1.);WOODM=vary('#5A3A22',.3,.7);BRASS=vary('#E0A23A',.1,.25,1.)
RSH=vary('#B01A1E',.18,.38,0,.01,.5);RCL=vary('#8E1519',.25,.8,0,.01);RTU=vary('#6A2420',.25,.8);CREST=vary('#C8272A',.1,.8)
MCL=vary('#DDD0B6',.18,.85,0,.03);MTU=vary('#F0E8D8',.08,.85);MSH=vary('#6E4526',.3,.6,0,.02);GCL=vary('#D98F1C',.14,.6,0,.012);GDK=vary('#231A14',.3,.7);IKC=vary('#F2EBDD',.06,.8);ABY=vary('#17303A',.3,.8,0,.05);ABV=vary('#22485A',.3,.8,0,.05)
HBR=vary('#4A2A18',.5,.5,0,.02);SWS=glowy('#F4F6FA',.55);SWG=glowy('#FFB02A',1.0);HBK=vary('#1C1410',.5,.5);HWH=vary('#D8CDBB',.15,.55);HRO=vary('#3A2016',.4,.5)
class PM:
    """a little mesh builder"""
    def __init__(s): s.V=[];s.F=[];s.M=[];s.S=[];s.m=[]
    def put(s,V,F,m,smooth=True):
        if m not in s.m: s.m.append(m)
        k=len(s.V);s.V+=[tuple(v) for v in V];s.F+=[tuple(i+k for i in f) for f in F];s.M+=[s.m.index(m)]*len(F);s.S+=[smooth]*len(F)
    def lathe(s,prof,m,n=10,at=(0,0,0),sx=1,sy=1,R=None):
        V=[Vector((r*cos(j/n*TAU)*sx,r*sin(j/n*TAU)*sy,z)) for r,z in prof for j in range(n)];V=[(R@v if R else v)+Vector(at) for v in V];s.put(V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range((len(prof)-1)*n,len(prof)*n))],m)
    def ell(s,c,r,m,n=10,k=6,R=None): s.lathe([(max(.02,sin(i/k*pi))*r[0],-cos(i/k*pi)*r[2]) for i in range(k+1)],m,n,c,1,r[1]/r[0],R)
    def rod(s,a,b,r0,r1,m,n=6):
        a,b=Vector(a),Vector(b);R=(b-a).to_track_quat('Z','Y').to_matrix();s.lathe([(r0,0),(r1,(b-a).length)],m,n,a,1,1,R)
    def quad(s,P,m): k=len(P);s.put(P,[tuple(range(k))],m,False)
    def done(s,name,sc=1.):
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(c*sc for c in v) for v in s.V],[],s.F)
        for q in s.m: me.materials.append(q)
        me.polygons.foreach_set('material_index',np.array(s.M,'i'));me.polygons.foreach_set('use_smooth',np.array(s.S,bool));me.update();return bpy.data.objects.new(name,me)
def foot(name,army,ph,run=True,spear='fwd',sc=.5):
    p=PM();w=sin(ph) if run else .12;tu,cl_,sh={'R':(RTU,RCL,RSH),'M':(MCL,MCL,MSH),'K':(IKC,IKC,MSH)}[army];bob=.03*abs(cos(ph)) if run else 0;lean=.14 if run else .03;q=lambda x,y,z:(x+(z-.4)*lean,y,z+bob)
    for sd in(1,-1): a=.62*w*sd;k=(.22*sin(a),sd*.065,.42-.22*cos(a));b=a-(.9*max(0,-w*sd) if run else 0);p.rod(q(0,sd*.065,.44),q(*k),.055,.045,tu);p.rod(q(*k),q(k[0]+.2*sin(b),k[1],max(.02,k[2]-.2*cos(b))),.042,.035,SKIN)
    T=[(.175,.33),(.15,.46),(.118,.58),(.135,.72),(.13,.79),(.05,.84)];p.lathe([(r,z+bob) for r,z in T],tu,10,(.05*lean*3,0,0),.82,1)
    p.ell(q(.0,0,.915),(.062,.058,.075),SKIN)
    if army=='R':
        p.lathe([(.082,0),(.085,.04),(.062,.095),(.012,.125)],STEEL,10,q(0,0,.925));p.lathe([(.05,-.03),(.085,.0)],STEEL,8,q(-.03,0,.9));f=.035;c=q(0,0,1.03);p.quad([(c[0]-.11,0,c[2]-.06),(c[0]+.07,0,c[2]-.02),(c[0]+.06,0,c[2]+.07),(c[0]-.04,0,c[2]+.10),(c[0]-.13,0,c[2]+.03)],CREST);p.ell((c[0]-.02,0,c[2]+.02),(.085,.02,.06),CREST,8,4)
    else: p.ell(q(-.005,0,.965),(.09,.088,.048),MTU,10,5);p.lathe([(.07,0),(.05,.05),(.01,.085 if army=='M' else .07)],STEEL if army=='M' else MTU,8,q(0,0,.985));p.ell(q(.035,0,.875),(.045,.05,.04),GDK,8,4)
    # cloak
    W_=[(-.10,.12,.80),(-.10,-.12,.80),(-.24-(.10 if run else 0),-.17,.36),(-.24-(.10 if run else 0),.17,.36)];W_=[q(*v) for v in W_];p.put(W_+[(a+.03,b,c) for a,b,c in W_],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],cl_)
    # shield on the left arm, spear in the right
    R=Matrix.Rotation(pi/2,3,'Y')
    if army=='R': p.lathe([(.01,-.02),(.17,-.004),(.19,.012),(.15,.03),(.05,.05),(.01,.052)],sh,14,q(.20,.10,.60),1.45,1,R);p.ell(q(.255,.10,.60),(.022,.05,.05),BRASS,8,4);p.lathe([(.185,.005),(.197,.012),(.185,.02)],BRASS,14,q(.20,.10,.60),1.45,1,R)
    else: p.lathe([(.01,-.02),(.15,-.004),(.165,.012),(.13,.03),(.04,.045),(.01,.046)],sh,14,q(.19,.10,.62),1,1,R);p.ell(q(.24,.10,.62),(.02,.04,.04),BRASS,8,4)
    p.rod(q(0,.12,.76),q(.16,.11,.64),.045,.032,tu);p.rod(q(0,-.13,.76),q(.08,-.20,.66 if spear=='fwd' else .74),.045,.032,tu)
    if spear=='fwd': a,b=q(-.45,-.20,.60),q(1.05,-.14,.78)
    else: a,b=q(.10,-.22,.02),q(.06,-.22,1.62)
    p.rod(a,b,.014,.012,WOODM,5);d=(Vector(b)-Vector(a)).normalized();p.rod(b,tuple(Vector(b)+d*.05),.012,.032,STEEL,5);p.rod(tuple(Vector(b)+d*.05),tuple(Vector(b)+d*.17),.032,.002,STEEL,5);return p.done(name,sc)
def horse(name,kind,ph,run=True,sc=.5,sword=False):
    p=PM();cl_,hm,tu,sh={'G':(GCL,HBK,GDK,BRASS),'K':(IKC,HWH,IKC,MSH),'M':(MCL,HBR,MCL,MSH),'R':(RCL,HRO,RTU,RSH),'s':(SWS,HWH,SWS,BRASS),'g':(SWG,HBR,SWG,BRASS)}[kind];g=ph if run else 0;up=.05*sin(g) if run else 0;pit=.10*cos(g) if run else 0;q=lambda x,y,z:(x,y,z+up+x*pit);Ry=lambda a:Matrix.Rotation(a,3,'Y')
    p.ell(q(0,0,.66),(.40,.155,.17),hm,12,8);p.ell(q(.24,0,.68),(.20,.15,.20),hm,10,6);p.ell(q(-.26,0,.69),(.20,.165,.19),hm,10,6)
    p.rod(q(.33,0,.72),q(.60,0,1.02),.125,.072,hm,9);p.ell(q(.55,0,1.02),(.10,.065,.09),hm,8,5);p.rod(q(.57,0,1.05),q(.80,0,.90),.075,.042,hm,8);p.ell(q(.80,0,.895),(.045,.042,.042),hm,8,4)
    for sd in(1,-1): p.rod(q(.55,sd*.035,1.09),q(.55,sd*.045,1.18),.022,.004,hm,5)
    p.quad([q(.28,0,.86),q(.50,0,1.12),q(.56,0,1.16),q(.44,0,.98),q(.32,0,.78)],HBK);p.rod(q(-.42,0,.74),q(-.66,0,.72 if run else .45),.05,.015,HBK,6)
    for i,(x,y,o) in enumerate([(.27,.09,0),(.27,-.09,.9),(-.30,.09,pi+.2),(-.30,-.09,pi+1.1)]):
        a=.85*sin(g+o) if run else (.05,-.08,.06,-.04)[i];b=(a-.35-1.1*max(0,cos(g+o))) if run else a-.05;h=Vector(q(x,y,.58));k=h+Vector((.30*sin(a),0,-.30*cos(a)));f=k+Vector((.30*sin(b),0,-.30*cos(b)));p.rod(h,k,.065,.036,hm,7);p.rod(k,f,.034,.028,hm,6);p.rod(f,f+Vector((.03,0,-.04)),.034,.042,HBK,6)
    # saddle cloth, rider, cloak
    p.lathe([(.175,-.17),(.182,0),(.175,.17)],cl_,10,q(-.03,0,.68),1.02,.93,Ry(pi/2));z=.80
    for sd in(1,-1): p.rod(q(-.02,sd*.10,z+.04),q(.12,sd*.19,z-.14),.065,.05,tu);p.rod(q(.12,sd*.19,z-.14),q(.04,sd*.18,z-.36),.045,.035,GDK)
    L=.10 if run else .02;r=lambda x,y,h:q(x+(h)*L*2,y,z+h);p.lathe([(.135,0),(.12,.14),(.14,.28),(.13,.35),(.045,.40)],tu,10,q(.02,0,z),.85,1);p.ell(r(.02,0,.475),(.062,.058,.075),SKIN)
    if kind=='R': p.lathe([(.084,0),(.085,.04),(.06,.1),(.012,.13)],STEEL,10,r(.02,0,.49));p.ell(r(0,0,.62),(.085,.02,.06),CREST,8,4)
    elif kind=='G': p.lathe([(.084,-.04),(.088,.03),(.06,.09),(.010,.19)],BRASS,10,r(.02,0,.49));p.ell(r(.0,0,.50),(.09,.09,.035),GDK,10,4)
    else: p.ell(r(.01,0,.53),(.09,.088,.05),MTU,10,5);p.ell(r(.055,0,.44),(.04,.05,.04),GDK,8,4)
    b_=.16 if run else .0;f=.06*sin(g*1.0+1) if run else 0;W_=[r(-.07,.12,.36),r(-.07,-.12,.36),q(-.34-b_,-.20,z-.02+b_+f),q(-.34-b_,.20,z-.02+b_-f)];p.put(W_+[(a+.03,c,d+.03) for a,c,d in W_],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],cl_)
    p.lathe([(.01,-.02),(.15,-.004),(.165,.012),(.12,.03),(.01,.046)],sh,14,r(.10,.20,.20),1,1,Matrix.Rotation(-pi/2,3,'X')@Matrix.Rotation(pi,3,'X'))
    if sword: h=Vector(r(.16,-.22,.52));p.rod(r(.02,-.13,.31),h,.045,.032,tu);e=h+Vector((.16,0,.52));p.rod(h,e,.022,.006,STEEL,4)
    else:
        a,b=(r(-.45,-.20,.16),r(1.15,-.17,.20)) if run else (r(.12,-.22,-.55),r(.08,-.22,1.15));p.rod(r(.02,-.13,.31),r(.14,-.21,.18),.045,.032,tu);p.rod(a,b,.015,.013,WOODM,5);d=(Vector(b)-Vector(a)).normalized();p.rod(b,Vector(b)+d*.17,.034,.002,STEEL,5)
    return p.done(name,sc)
def woman(name,a,sc=.5):
    p=PM();p.lathe([(.23,0),(.20,.2),(.155,.48),(.15,.68),(.125,.78),(.06,.84)],ABY,12,sx=.85);p.lathe([(.155,.66),(.13,.78),(.10,.86),(.098,.95),(.06,1.02),(.01,1.035)],ABV,12,(-.01,0,0));p.ell((.065,0,.925),(.03,.045,.055),GDK,8,4)
    for sd in(1,-1): p.rod((0,sd*.13,.74),(.20,sd*.06,.80+.12*a),.055,.045,ABY)
    b=Vector((.20,0,.82+.12*a));d=Vector((.45+.35*(1-a),.25,.9*a+.1)).normalized();p.rod(b-d*.5,b+d*.75,.022,.026,WOODM,6);return p.done(name,sc)
def banner(name,ph,c,trim=None,sc=.5,w=.8,h=.5):
    p=PM();p.rod((0,0,0),(0,0,2.6),.02,.016,WOODM,6);p.ell((0,0,2.63),(.035,.035,.06),BRASS,8,4);n=10;V=[]
    for z in(2.5,2.5-h):
        for i in range(n+1): u=i/n;V.append((-u*w,.10*u*sin(u*7-ph),z+.03*sin(u*5-ph)-.06*u))
    p.put(V,[(i,i+1,n+2+i,n+1+i) for i in range(n)],c)
    if trim:
        for z0 in(0,1):
            A=V[:n+1] if z0==0 else V[n+1:];p.put([(x,y+.004*s_,z+e*(-1 if z0==0 else 1)) for s_ in(1,) for e in(0,.06) for x,y,z in A],[(i,i+1,n+2+i,n+1+i) for i in range(n)],trim)
    return p.done(name,sc)
def tent(name,k,sc=.5):
    p=PM();c=vary(('#4A3A2C','#6A563E','#2E2620')[k],.15,.9);n=9
    V=[];prof=[(-1.1,.15),(-.55,.75),(0,1.15),(.55,.75),(1.1,.15)]
    for i in range(n): x=-1.2+2.4*i/(n-1);V+=[(x,y,z-(.10*sin(i/(n-1)*pi*2)**2)*(z>.2)) for y,z in prof]
    p.put(V,[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(n-1) for j in range(4)],c)
    for x in(-1.2,0,1.2): p.rod((x,0,0),(x,0,1.28),.03,.025,WOODM)
    return p.done(name,sc)
# ---- crowds
class Crowd:
    def __init__(s,protos,n):
        c=bpy.data.collections.new('c');[c.objects.link(o) for o in protos];s.np=len(protos);s.n=n;me=bpy.data.meshes.new('p');me.vertices.add(n);me.attributes.new('rot','FLOAT_VECTOR','POINT');me.attributes.new('scl','FLOAT','POINT');me.attributes.new('idx','INT','POINT');s.o=link(bpy.data.objects.new('p',me));g=bpy.data.node_groups.new('g','GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes.new;L=g.links.new;a=N('NodeGroupInput');b=N('NodeGroupOutput');i=N('GeometryNodeInstanceOnPoints');k=N('GeometryNodeCollectionInfo');k.inputs[0].default_value=c;k.inputs['Separate Children'].default_value=True;k.inputs['Reset Children'].default_value=True;L(a.outputs[0],i.inputs['Points']);L(k.outputs[0],i.inputs['Instance']);i.inputs['Pick Instance'].default_value=True
        def at(nm,ty): q=N('GeometryNodeInputNamedAttribute');q.data_type=ty;q.inputs['Name'].default_value=nm;return next(o for o in q.outputs if o.enabled and o.name=='Attribute')
        L(at('idx','INT'),i.inputs['Instance Index']);L(at('rot','FLOAT_VECTOR'),i.inputs['Rotation']);L(at('scl','FLOAT'),i.inputs['Scale']);L(i.outputs[0],b.inputs[0]);s.o.modifiers.new('g','NODES').node_group=g
    def set(s,P,yaw,idx,scl=None,pitch=None):
        """P n,3  yaw n  idx n; scale 0 hides"""
        me=s.o.data;n=s.n;P=np.asarray(P,'f');me.vertices.foreach_set('co',P.ravel());R=np.zeros((n,3),'f');R[:,2]=yaw
        if pitch is not None: R[:,1]=pitch
        me.attributes['rot'].data.foreach_set('vector',R.ravel());me.attributes['scl'].data.foreach_set('value',np.broadcast_to(np.asarray(1. if scl is None else scl,'f'),(n,)).copy());me.attributes['idx'].data.foreach_set('value',np.broadcast_to(np.asarray(idx),(n,)).astype('i').copy());me.update()
    def show(s,v): s.o.hide_render=not v
PHS=[k/12*TAU for k in range(12)] # twelve moments of a stride; the collection sorts by name
RI=lambda n:Crowd([foot(f'R{k:02d}','R',a) for k,a in enumerate(PHS)]+[foot('R12','R',0,False,'fwd'),foot('R13','R',0,False,'up')],n)
MI=lambda n:Crowd([foot(f'M{k:02d}','M',a) for k,a in enumerate(PHS)]+[foot('M12','M',0,False,'fwd'),foot('M13','M',0,False,'up')],n)
CAV=lambda c,n,sw=False:Crowd([horse(f'{c}{k:02d}',c,a,True,.5,sw and k%2==0) for k,a in enumerate(PHS)]+[horse(c+'12',c,0,False)],n)
# ---- the ground
BRY=2.0
def rav(x,y):
    """how far inside the ravines, 0..1"""
    xw=-19+1.1*np.sin(y*.25)+.5*np.sin(y*.7+1)+.18*np.sin(y*2.1);d=np.abs(x-xw);ww=1.9+.35*np.sin(y*.5+2)+.2*np.sin(y*1.9);a=1-sst((d-ww*.35)/(ww*.75));yr=-18+1.0*np.sin(x*.22+1)+.5*np.sin(x*.63)+.2*np.sin(x*1.7);e=np.abs(y-yr);we=1.9+.4*np.sin(x*.4);b=1-sst((e-we*.35)/(we*.75));return np.maximum(a,b),xw,yr
def hgt(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r,_,_=rav(x,y);u=.10*np.sin(x*.31+y*.17)+.08*np.sin(y*.43-x*.21+1)+.03*np.sin(x*1.1+2)*np.sin(y*.9);far=sst((np.hypot(x+4,y*.9)-27)/22)*(2.6+1.6*np.sin(x*.16+2)*np.cos(y*.13));return u+far-4.2*r+.25*r*np.sin(x*3+y*2)*(1-r)*4
def groundmat():
    m=bpy.data.materials.new('gr');m.use_nodes=True;n,L=NT(m);p=n['Principled BSDF'];tc=n.new('ShaderNodeNewGeometry')
    def noise(sc,det,dist=0.): z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=sc;z.inputs['Detail'].default_value=det;z.inputs['Distortion'].default_value=dist;L(tc.outputs['Position'],z.inputs['Vector']);return z.outputs[0]
    def ramp(f,a,b): r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';L(f,r.inputs[0]);r.inputs[1].default_value=a;r.inputs[2].default_value=b;return r.outputs[0]
    def mix(f,a,b):
        x=n.new('ShaderNodeMix');x.data_type='RGBA';L(f,x.inputs[0])
        for s_,c in((6,a),(7,b)):
            if isinstance(c,str): x.inputs[s_].default_value=(*lin(c),1)
            else: L(c,x.inputs[s_])
        return x.outputs[2]
    c=mix(ramp(noise(.55,6,.6),.38,.62),'#A98047','#C9A263');c=mix(ramp(noise(.33,5,1.),.52,.66),c,'#7F7A3E');c=mix(ramp(noise(7,6),.50,.72),c,'#8A6636');s_=n.new('ShaderNodeSeparateXYZ');L(tc.outputs['Normal'],s_.inputs[0]);rk=mix(ramp(noise(2.2,8,1.5),.35,.65),'#5A4636','#8C7458');c=mix(ramp(s_.outputs[2],.80,.93),rk,c);L(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.95;b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=.05;L(noise(9,10),b.inputs['Height']);L(b.outputs[0],p.inputs['Normal']);return m
GR=groundmat()
def grid(xs,ys,f,m):
    X,Y=np.meshgrid(xs,ys);Z=f(X,Y);nx,ny=len(xs),len(ys);me=bpy.data.meshes.new('g');I=np.arange(nx*ny).reshape(ny,nx);Q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);me.vertices.add(nx*ny);me.vertices.foreach_set('co',np.stack([X,Y,Z],-1).astype('f').ravel());me.loops.add(Q.size);me.loops.foreach_set('vertex_index',Q.ravel().astype('i'));me.polygons.add(len(Q));me.polygons.foreach_set('loop_start',np.arange(0,Q.size,4,dtype='i'));me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool));me.update();me.validate();me.materials.append(m);return link(bpy.data.objects.new('g',me))
FIELD=[];fx=np.concatenate([np.linspace(-60,-24,40)[:-1],np.linspace(-24,-14,90)[:-1],np.linspace(-14,18,110)[:-1],np.linspace(18,60,40)]);fy=np.concatenate([np.linspace(-60,-22,40)[:-1],np.linspace(-22,-14,80)[:-1],np.linspace(-14,26,140)[:-1],np.linspace(26,70,40)]);FIELD.append(grid(fx,fy,hgt,GR))
WATER=mat('#1E5A58',.08,0,.25,6);FIELD.append(mesh([(-60,-60,-3.75),(60,-60,-3.75),(60,70,-3.75),(-60,70,-3.75)],[(0,1,2,3)],WATER))
def scatter(protos,n,sc,seed,box_=(-34,-32,30,40),keep=None):
    r=np.random.default_rng(seed);P=np.stack([r.uniform(box_[0],box_[2],n*3),r.uniform(box_[1],box_[3],n*3)],1);k=rav(P[:,0],P[:,1])[0]<.03
    if keep is not None: k&=keep(P[:,0],P[:,1])
    P=P[k][:n];c=Crowd(protos,len(P));c.set(np.stack([P[:,0],P[:,1],hgt(P[:,0],P[:,1])-.01],1),r.uniform(0,6.3,len(P)),r.integers(0,len(protos),len(P)),r.uniform(.5,1.3,len(P))*sc);FIELD.append(c.o);return c
def bush(name,c,seed):
    p=PM();r=np.random.default_rng(seed);m=vary(c,.35,.95,0,.03)
    for i in range(7): a=r.uniform(0,6.3);d=r.uniform(0,.3);s_=r.uniform(.12,.24);p.ell((d*cos(a),d*sin(a),s_*.6),(s_,s_,s_*.8),m,6,4)
    return p.done(name)
def rock(name,seed):
    p=PM();r=np.random.default_rng(seed);p.ell((0,0,.05),(.3,.22,.18),vary('#9A8060',.25,.95),7,4);p.V=[tuple(np.array(v)*(1+r.uniform(-.2,.2))) for v in p.V];p.S=[False]*len(p.S);return p.done(name)
free=lambda x,y:~((np.abs(y)<13.5)&(x>-9)&(x<16.5))
scatter([bush('b0','#5E6230',1),bush('b1','#6E6A38',2),bush('b2','#4C5228',3)],900,.55,11,keep=lambda x,y:free(x,y)|((np.sin(x*9+y*7)>.93)&(x<6)));scatter([rock('k0',1),rock('k1',2),rock('k2',3)],900,.45,12)
# bridge over the west ravine
_bx=rav(0,BRY)[1];STO=mat('#B59C78',.9,0,.5,3);_P=[(-3.2,.12),(3.2,.12)]+[(2.3*cos(a),-3.2+2.75*sin(a)) for a in np.linspace(0,pi,18)];_P=[(-3.2,.12),(3.2,.12),(3.2,-3.9),(2.35,-3.9)]+[(2.35*cos(a),-2.6+2.25*sin(a)) for a in np.linspace(0,pi,18)]+[(-2.35,-3.9),(-3.2,-3.9)]
_o=prism(_P,-.55,.55,STO,.01);_o.location=(_bx,BRY,.12);FIELD.append(_o)
for s_ in(-1,1): _o=box((_bx,BRY+s_*.50,.36),(3.2,.06,.12),STO,.02);FIELD.append(_o)
# road
# ---- glow ring, light column, trail
def glowmat(col,st,alpha=1.):
    m=bpy.data.materials.new('gl');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*lin(col),1);e.inputs[1].default_value=st;L(e.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';return m,e.inputs[1]
def ringobj(col):
    m,st=glowmat(col,3.);n=96;V=[];F=[]
    for r,z in((1.0,0),(1.05,0)): V+=[(r*cos(k/n*TAU),r*sin(k/n*TAU),z) for k in range(n)]
    F=[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)];o=mesh(V,F,m);o.visible_shadow=False;return o,st
RINGK,RKS=ringobj('#FFB52E');RINGA,RAS=ringobj('#FFF2D8')
def beamobj(col):
    m=bpy.data.materials.new('bm');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');t=n.new('ShaderNodeBsdfTransparent');a=n.new('ShaderNodeAddShader');w=n.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;i=n.new('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;L(w.outputs['Facing'],i.inputs[1]);p=n.new('ShaderNodeMath');p.operation='POWER';L(i.outputs[0],p.inputs[0]);p.inputs[1].default_value=3;tc=n.new('ShaderNodeTexCoord');s_=n.new('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],s_.inputs[0]);f=n.new('ShaderNodeMapRange');f.interpolation_type='SMOOTHSTEP';L(s_.outputs[2],f.inputs[0]);f.inputs[1].default_value=9;f.inputs[2].default_value=0;u=n.new('ShaderNodeMath');u.operation='MULTIPLY';L(p.outputs[0],u.inputs[0]);L(f.outputs[0],u.inputs[1]);q=n.new('ShaderNodeMath');q.operation='MULTIPLY';L(u.outputs[0],q.inputs[0]);q.inputs[1].default_value=.5;e.inputs[0].default_value=(*lin(col),1);L(q.outputs[0],e.inputs[1]);L(e.outputs[0],a.inputs[0]);L(t.outputs[0],a.inputs[1]);L(a.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';N=36;V=[(cos(k/N*TAU),sin(k/N*TAU),z) for z in(0,9) for k in range(N)];g=mesh(V,[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)],m,True);g.visible_shadow=g.visible_diffuse=False;return g,q.inputs[1]
BEAM,BMS=beamobj('#FFC65A')
# ---- dust: soft sprites turned to the camera
def dustmat():
    m=bpy.data.materials.new('du');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');x=n.new('ShaderNodeMixShader');t=n.new('ShaderNodeBsdfTransparent');e=n.new('ShaderNodeEmission');tc=n.new('ShaderNodeTexCoord');oi=n.new('ShaderNodeObjectInfo');g=n.new('ShaderNodeVectorMath');g.operation='LENGTH';L(tc.outputs['Object'],g.inputs[0]);r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';L(g.outputs['Value'],r.inputs[0]);r.inputs[1].default_value=1;r.inputs[2].default_value=0;ad=n.new('ShaderNodeVectorMath');ad.operation='ADD';sc=n.new('ShaderNodeMath');sc.operation='MULTIPLY';L(oi.outputs['Random'],sc.inputs[0]);sc.inputs[1].default_value=90;L(tc.outputs['Object'],ad.inputs[0]);L(sc.outputs[0],ad.inputs[1]);z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.7;z.inputs['Detail'].default_value=5;L(ad.outputs[0],z.inputs['Vector']);zr=n.new('ShaderNodeMapRange');zr.interpolation_type='SMOOTHSTEP';L(z.outputs[0],zr.inputs[0]);zr.inputs[1].default_value=.36;zr.inputs[2].default_value=.72;k=n.new('ShaderNodeMath');k.operation='MULTIPLY';L(r.outputs[0],k.inputs[0]);L(zr.outputs[0],k.inputs[1]);k2=n.new('ShaderNodeMath');k2.operation='MULTIPLY';L(k.outputs[0],k2.inputs[0]);k2.inputs[1].default_value=.6;L(k2.outputs[0],x.inputs[0]);L(t.outputs[0],x.inputs[1]);L(e.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';return m,e,k2.inputs[1]
DM,DE,DA=dustmat()
def _dq(): p=PM();n=16;p.put([(0,cos(k/n*TAU),sin(k/n*TAU)) for k in range(n)],[tuple(range(n))],DM,False);return p.done('dq')
ND=170;DUST=Crowd([_dq()],ND);DUST.o.visible_shadow=DUST.o.visible_diffuse=DUST.o.visible_glossy=False
# ---- camera, sun, sky
SUN=light('SUN',(0,0,10),(0,0,0),(1,.8,.6),.02);FILL=light('SUN',(0,0,10),(0,0,0),(.6,.7,1),1.2)
CD=bpy.data.cameras.new('c');CAM=link(bpy.data.objects.new('c',CD));S.camera=CAM;CD.sensor_fit='VERTICAL';CD.sensor_height=36;CD.clip_end=300
_n,_L=W.node_tree.nodes,W.node_tree.links.new;_g=_n.new('ShaderNodeNewGeometry');_s=_n.new('ShaderNodeSeparateXYZ');_L(_g.outputs['Incoming'],_s.inputs[0]);_r=_n.new('ShaderNodeMapRange');_L(_s.outputs[2],_r.inputs[0]);_r.inputs[1].default_value=.02;_r.inputs[2].default_value=-.45;_m=_n.new('ShaderNodeMix');_m.data_type='RGBA';_L(_r.outputs[0],_m.inputs[0]);_L(_m.outputs[2],WB.inputs[0]);SKH,SKT=_m.inputs[6],_m.inputs[7]
# time of day: sun azimuth(deg), height, colour, power, horizon, zenith, sky power, fog colour
DAY=dict(dawn=(70,11,(1,.60,.34),4.2,(.95,.52,.30),(.16,.22,.42),.55,(.80,.50,.34)),morn=(60,30,(1,.84,.62),4.6,(.86,.72,.52),(.24,.42,.66),.65,(.80,.68,.50)),noon=(35,50,(1,.92,.78),4.6,(.84,.78,.64),(.26,.46,.74),.75,(.80,.72,.56)),dusk=(285,10,(1,.46,.20),4.4,(1.,.42,.18),(.20,.16,.34),.5,(.78,.38,.20)),grim=(300,24,(1,.72,.50),2.9,(.62,.42,.30),(.20,.18,.20),.55,(.52,.36,.25)),duskw=(212,15,(1,.58,.30),4.8,(1.,.50,.24),(.20,.17,.36),.7,(.78,.42,.24)),duske=(338,15,(1,.58,.30),4.6,(1.,.46,.20),(.16,.14,.34),.6,(.78,.38,.20)),edge=(300,26,(1,.72,.44),3.6,(.9,.5,.3),(.14,.16,.30),.45,(.5,.3,.2)),night=(215,38,(.42,.60,1),1.9,(.09,.16,.30),(.014,.03,.09),1.3,(.06,.11,.21)))
DAY={k:np.array([v for q in d for v in(q if isinstance(q,tuple) else (q,))]) for k,d in DAY.items()}
FOG=[(0,0,0),0.]
def sky(v,k=1.):
    a,h=math.radians(v[0]),math.radians(v[1]);d=Vector((cos(a)*cos(h),sin(a)*cos(h),sin(h)));SUN.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();SUN.data.color=v[2:5];SUN.data.energy=v[5]*k;SKH.default_value=(*v[6:9],1);SKT.default_value=(*v[9:12],1);WB.inputs[1].default_value=v[12]*k;FILL.data.color=v[9:12]/max(v[9:12]);FILL.data.energy=.35*k if v[5]>1 else .2;FOG[0]=tuple(v[13:16]*k);DE.inputs[0].default_value=(*(v[13:16]*.75*k+.12*np.array((1,.8,.55))*min(1,v[5]/3)*k),1)
def cam(p,e,lens): CAM.location=p;CAM.rotation_euler=(Vector(e)-Vector(p)).to_track_quat('-Z','Y').to_euler();CD.lens=lens
