# python3 film.py <dir> <start> <stop> <step> [scale] [samples]   or  t=1.2,3.4 x x
import bpy,sys,os,time,json,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
from math import sin,cos,pi
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
FPS=30;END=20.9;CUT=[0,8.12,10.84,12.92,15.28,18.98];TAU=2*pi
cl=lambda x:max(0.,min(1.,x));pr=lambda t,a,b:cl((t-a)/(b-a));io=lambda x:x*x*(3-2*x);eo=lambda x:1-(1-x)**3;lerp=lambda a,b,q:a+(b-a)*q;rnd=lambda i:(math.sin(i*127.1+3.7)*43758.5453)%1
ICE=(.50,.72,1.);GOLD=(1.,.47,.10);WHITE=(1,.95,.88)
Q=(int(sys.argv[6]) if len(sys.argv)>6 else 8,int(sys.argv[5]) if len(sys.argv)>5 else 70)
def base(bg=(.004,.007,.016),bounces=2):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;r=s.render;r.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=Q[0];c.use_adaptive_sampling=False;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_quality='BALANCED';c.max_bounces=bounces;c.diffuse_bounces=1;c.glossy_bounces=1;c.transmission_bounces=2;c.transparent_max_bounces=40;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=3;c.pixel_filter_type='BLACKMAN_HARRIS'
    r.use_persistent_data=True;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=Q[1];r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','4'))
    i=r.image_settings;i.file_format='OPEN_EXR';i.color_depth='16';i.exr_codec='DWAA'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*bg,1);b.inputs[1].default_value=1
    cam=bpy.data.cameras.new('c');cam.clip_start=.005;cam.clip_end=500;o=bpy.data.objects.new('c',cam);s.collection.objects.link(o);s.camera=o;return o
def look(o,p,t,lens=35,shift=.06,roll=0.):
    o.location=p;q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.rotation_euler=q
    if roll:o.rotation_euler.rotate_axis('Z',roll)
    c=o.data;c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.shift_y=shift
def link(o): bpy.context.scene.collection.objects.link(o);return o
def area(p,t,sx,sy,e,col):
    l=bpy.data.lights.new('l','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=col;o=link(bpy.data.objects.new('l',l));o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
def mesh(V,F,m,u=None,smooth=True,sub=0,at=None):
    V=np.asarray(V,float);at=np.zeros(3) if at is None else np.asarray(at);me=bpy.data.meshes.new('o');me.from_pydata((V-at).tolist(),[],[list(map(int,f)) for f in F]);me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if u is not None: me.attributes.new('u','FLOAT','POINT').data.foreach_set('value',np.asarray(u,'f4'))
    me.update();o=link(bpy.data.objects.new('o',me));o.location=at
    if sub: k=o.modifiers.new('s','SUBSURF');k.levels=k.render_levels=sub
    return o
# ---- shaders. every control is a named Value node, set per frame through CT
CT={}
class N:
    def __init__(s,name): s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.name=name
    def n(s,k,**a):
        x=s.t.nodes.new(k)
        for q,v in a.items(): setattr(x,q,v)
        return x
    def M(s,op,a,b=0.,c=0.):
        x=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.t.links.new(v,x.inputs[i])
        return x.outputs[0]
    def val(s,k,v): x=s.n('ShaderNodeValue');x.outputs[0].default_value=v;CT.setdefault(k,[]).append(x.outputs[0]);return x.outputs[0]
    def ss(s,x,a,b): x=s.M('DIVIDE',s.M('SUBTRACT',x,a),s.M('SUBTRACT',b,a));x=s.M('MINIMUM',s.M('MAXIMUM',x,0.),1.);return s.M('MULTIPLY',s.M('MULTIPLY',x,x),s.M('SUBTRACT',3.,s.M('MULTIPLY',x,2.)))
    def em(s,col,k):
        e=s.n('ShaderNodeEmission')
        if isinstance(col,tuple): e.inputs[0].default_value=(*col,1)
        else: s.t.links.new(col,e.inputs[0])
        s.t.links.new(k,e.inputs[1]) if not isinstance(k,(int,float)) else setattr(e.inputs[1],'default_value',k);return e.outputs[0]
    def add(s,*L):
        o=L[0]
        for q in L[1:]: a=s.n('ShaderNodeAddShader');s.t.links.new(o,a.inputs[0]);s.t.links.new(q,a.inputs[1]);o=a.outputs[0]
        return o
    def out(s,x): o=s.n('ShaderNodeOutputMaterial');s.t.links.new(x,o.inputs[0]);s.m.blend_method='BLEND' if hasattr(s.m,'blend_method') else None;return s.m
    def rim(s,p):
        g=s.n('ShaderNodeNewGeometry');v=s.n('ShaderNodeVectorMath',operation='DOT_PRODUCT');s.t.links.new(g.outputs['Normal'],v.inputs[0]);s.t.links.new(g.outputs['Incoming'],v.inputs[1]);s.g=g;return s.M('POWER',s.M('SUBTRACT',1.,s.M('MINIMUM',s.M('ABSOLUTE',v.outputs['Value']),1.)),p)
    def clear(s,k=1.): t=s.n('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(k,k,k,1);return t.outputs[0]
    def xyz(s): x=s.n('ShaderNodeSeparateXYZ');s.t.links.new(s.g.outputs['Position'],x.inputs[0]);return x.outputs
    def noise(s,sc,det=3.): x=s.n('ShaderNodeTexNoise');x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=det;s.t.links.new(s.g.outputs['Position'],x.inputs['Vector']);return x.outputs[0]
LIT=(((1.,-.45,.30),4.5,.40),((-.95,-.30,.55),5.,.30),((.45,-.75,.85),34.,.50),((-.25,-1.,.10),7.,.07),((0.,-.6,-1.),4.,.07))
def glass(name,col,k,p,b=.01,gloss=0.,back=.25,scan=False,absorb=1.,grain=0.):
    m=N(name);r=m.rim(p);e=m.M('ADD',m.M('MULTIPLY',r,k),b)
    if gloss:
        def dl(v,pw,kk): d=m.n('ShaderNodeVectorMath',operation='DOT_PRODUCT');m.t.links.new(m.g.outputs['Normal'],d.inputs[0]);n=math.sqrt(sum(q*q for q in v));d.inputs[1].default_value=tuple(q/n for q in v);return m.M('MULTIPLY',m.M('POWER',m.M('MAXIMUM',d.outputs['Value'],0.),pw),kk)
        for v,pw,kk in LIT: e=m.M('ADD',e,dl(v,pw,kk*gloss))
    e=m.M('MULTIPLY',e,m.M('SUBTRACT',1.,m.M('MULTIPLY',m.g.outputs['Backfacing'],1-back)))
    if grain: e=m.M('MULTIPLY',e,m.M('ADD',1-grain,m.M('MULTIPLY',m.noise(9.),2*grain)))
    e=m.M('MULTIPLY',e,m.val(name,1.));L=[m.clear(absorb)]
    if scan:
        z=m.M('ADD',m.xyz()[2],m.M('MULTIPLY',m.M('SUBTRACT',m.noise(7.),.5),.5));h=m.val('scan',99.);on=m.ss(z,m.M('ADD',h,.12),h);q=m.M('DIVIDE',m.M('SUBTRACT',z,m.M('SUBTRACT',h,.05)),.16);ring=m.M('EXPONENT',m.M('MULTIPLY',m.M('MULTIPLY',q,q),-1.));e=m.M('MULTIPLY',e,on);L.append(m.em(GOLD,m.M('MULTIPLY',m.M('MULTIPLY',ring,m.M('ADD',m.M('MULTIPLY',r,3.2),.10)),m.val('ring',0.))))
    L.append(m.em(col,e))
    return m.out(m.add(*L))
def wire(name,col,k=.25,w=.09,amp=5.,rep=1.,solid=0.):
    """thread of light: steady glow + a pulse running along u"""
    m=N(name);m.rim(1.);a=m.n('ShaderNodeAttribute',attribute_name='u');u=a.outputs['Fac'];d=m.M('SUBTRACT',m.M('FRACT',m.M('ADD',m.M('SUBTRACT',m.M('MULTIPLY',u,rep),m.val(name+'_p',0.)),.5)),.5);d=m.M('DIVIDE',d,w);p=m.M('EXPONENT',m.M('MULTIPLY',m.M('MULTIPLY',d,d),-1.));on=m.ss(m.M('SUBTRACT',m.val(name+'_on',9.),u),0.,.08);e=m.M('MULTIPLY',m.M('MULTIPLY',m.M('ADD',m.M('MULTIPLY',p,amp),k),on),m.val(name,1.));return m.out(m.add(m.clear(1-solid),m.em(col,e)))
def flesh(name,col,col2,rough=.38,rimc=(1,.45,.25),rimk=.5,scale=9.,bump=.25,ao=None):
    """wet organ: opaque, lit, thin luminous rim; <name>_v = life (1 alive, 0 grey)"""
    m=N(name);r=m.rim(2.6);p=m.n('ShaderNodeBsdfPrincipled');x=m.n('ShaderNodeMix',data_type='RGBA');x.inputs[6].default_value=(*col,1);x.inputs[7].default_value=(*col2,1);nz=m.noise(scale,6.);m.t.links.new(m.ss(nz,.38,.68) if ao is None else ao(m),x.inputs[0]);g=m.n('ShaderNodeMix',data_type='RGBA');g.inputs[6].default_value=(.045,.05,.06,1);m.t.links.new(x.outputs[2],g.inputs[7]);v=m.val(name+'_v',1.);m.t.links.new(v,g.inputs[0]);m.t.links.new(g.outputs[2],p.inputs['Base Color']);m.t.links.new(m.M('SUBTRACT',.72,m.M('MULTIPLY',v,.72-rough)),p.inputs['Roughness']);m.t.links.new(m.M('MULTIPLY',v,.5),p.inputs['Coat Weight']);p.inputs['Coat Roughness'].default_value=.15
    if bump: b=m.n('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.02;m.t.links.new(m.noise(scale*4,4.),b.inputs['Height']);m.t.links.new(b.outputs[0],p.inputs['Normal'])
    return m.out(m.add(p.outputs[0],m.em(rimc,m.M('MULTIPLY',m.M('MULTIPLY',r,rimk),m.val(name,1.)))))
def setv(**k):
    if 'skin' in k: k['skin_']=k['skin']
    for a,v in k.items():
        for s in CT.get(a,[]): s.default_value=float(v)
_g=(1+5**.5)/2;OCT=(np.array([(-1,_g,0),(1,_g,0),(-1,-_g,0),(1,-_g,0),(0,-1,_g),(0,1,_g),(0,-1,-_g),(0,1,-_g),(_g,0,-1),(_g,0,1),(-_g,0,-1),(-_g,0,1)])/1.9,np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]))
class Dust:
    def __init__(s,n,col,k): m=N('d%d'%id(s));s.m=m.out(m.em(col,k));s.n=n;s.o=mesh(np.zeros((n*12,3)),(OCT[1][None]+np.arange(n)[:,None,None]*12).reshape(-1,3),s.m,smooth=False)
    def set(s,P,r): s.o.data.vertices.foreach_set('co',(P[:,None]+OCT[0][None]*np.asarray(r)[:,None,None]).astype('f4').ravel());s.o.data.update()
INFO={}
def outer(v,f):
    """drop the mouth cavity of the base mesh: faces there look at another face at once"""
    from mathutils.bvhtree import BVHTree
    T=BVHTree.FromPolygons(v.tolist(),f);o=[]
    for q in f:
        P=v[q];c=P.mean(0);n=np.cross(P[2]-P[0],P[-1]-P[1]);n/=np.linalg.norm(n)+1e-12;k=True
        if abs(c[0])<.55 and 7.25<c[2]<8.0 and c[1]>-1.52: k=T.ray_cast(Vector(c+n*.004),Vector(n),2.)[0] is None
        o.append(k)
    # keep the cavity as one connected patch, forget stray hits (ears, folds), then drop whatever is cut off from the main skin
    def comps(ix):
        e={};g=[]
        for a in ix:
            for v0 in f[a]: e.setdefault(v0,[]).append(a)
        left=set(ix)
        while left:
            st=[left.pop()];c=list(st)
            while st:
                for v0 in f[st.pop()]:
                    for b in e[v0]:
                        if b in left: left.discard(b);st.append(b);c.append(b)
            g.append(c)
        return sorted(g,key=len,reverse=True)
    bad=comps([i for i,k in enumerate(o) if not k]);bad=set(bad[0]) if bad else set();main=set(comps([i for i in range(len(f)) if i not in bad])[0]);return [i in main for i in range(len(f))]

ALIAS={'skin_':'skin'}
def cull():
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or not o.data.materials: continue
        n=o.data.materials[0].name.split('.')[0]
        if n in CT and not o.get('own'): v=CT[n][0].default_value;o.hide_render=v<.006 or (n=='skin' and CT['scan'][0].default_value>50) or (n=='skin_' and CT['scan'][0].default_value<50) or (n+'_on' in CT and CT[n+'_on'][0].default_value<0) or bool(o.get('off'))
        elif 'off' in o: o.hide_render=bool(o['off'])
R_=np.random.default_rng(11)
# =================================================== the glass man
class Man:
    def __init__(s,full=True):
        from parts import G,HC,EC;from body import part;s.G=G;s.HC=HC;s.EC=EC
        v,f=part(['body'],lambda c:c[2]>1.0 and abs(c[0])<3.6);f=[q for q,k in zip(f,outer(v,f)) if k];s.V=v;s.skin=mesh(v,f,glass('skin',ICE,.80,3.0,.010,.42,.16,scan=True),sub=2);s.skin2=mesh(v,f,glass('skin_',ICE,.80,3.0,.010,.42,.16),sub=2);s.skin2.hide_render=True
        for s_ in(1,-1): V=np.array([[sin(a)*cos(b),-cos(a),sin(a)*sin(b)] for a in np.linspace(0,pi,24) for b in np.arange(32)/32*TAU])*.147+EC*np.array([s_,1,1]);o=mesh(V,[(i*32+j,i*32+(j+1)%32,(i+1)*32+(j+1)%32,(i+1)*32+j) for i in range(23) for j in range(32)],glass('ball',ICE,.22,2.2,.004,.10,.3));s.ball=getattr(s,'ball',[])+[o]
        sk,te=G['skull'];s.skull=mesh(sk['v'],sk['f'],glass('skull',(.62,.76,1.),.42,2.0,.012,0,.3,scan=True));s.teeth=mesh(*te[:2],glass('skull',(.7,.8,1.),.35,1.6,.03,0,.3,scan=True))
        s.bones=mesh(*G['bones'][:2],glass('bones',(.60,.76,1.),.30,1.7,.014,0,.35))
        br,cb,th=G['brain'];gl=glass('brain',(.62,.68,1.),.17,1.5,.004,.05,.2);s.brain=[mesh(br['v'],br['f'],gl),mesh(cb['v'],cb['f'],gl)];s.think=mesh(*th[:2],wire('think',GOLD,.05,.10,2.2,1.),th[2])
        h,ar,gd=G['heart']
        def split(m): x=m.xyz();return m.ss(m.M('ADD',x[2],m.M('MULTIPLY',m.noise(5.,4.),.35)),HC[2]+.30,HC[2]+.62)
        s.heart=[mesh(h['v'],h['f'],flesh('heart',(.42,.035,.022),(.46,.13,.085),.34,(1,.32,.14),.22,7.,.35,split),at=HC),mesh(*ar[:2],flesh('art',(.55,.03,.02),(.75,.10,.05),.3,(1,.35,.15),.25,30,0),at=HC),mesh(*gd[:2],wire('spark',GOLD,.10,.12,3.2),gd[2],at=HC)]
        e=G['ear'];s.ear=[mesh(*e['canal'][:2],glass('canal',(1,.62,.32),.32,1.6,.02,0,.5),e['canal'][2]),mesh(*e['drum'][:2],glass('drum',(1,.62,.35),.9,1.0,.16,.1,.8)),mesh(*e['oss'][:2],flesh('oss',(.72,.55,.36),(.80,.66,.46),.4,(1,.8,.5),.5,40,.1)),mesh(*e['laby'][:2],glass('laby',(1,.60,.27),.42,1.5,.03,.25,.3)),mesh(*e['cochlea'][:2],glass('coch',(1,.55,.22),.42,1.5,.03,.25,.3)),mesh(*e['helix'][:2],wire('helix',GOLD,.30,.10,3.5),e['helix'][2]),mesh(*e['nerve'][:2],wire('audn',GOLD,.16,.10,2.2),e['nerve'][2])]
        y=G['eye'];C2=lambda n,a,b,**k:flesh(n,a,b,**k)
        s.eye=[mesh(*y['sclera'][:2],C2('sclera',(.62,.55,.50),(.70,.62,.56),rough=.3,rimc=(1,.8,.7),rimk=.25,scale=30,bump=.05)),mesh(*y['choroid'][:2],C2('chor',(.22,.02,.012),(.34,.05,.02),scale=60)),mesh(*y['retina'][:2],C2('ret',(.62,.17,.05),(.78,.27,.09),rough=.35,rimc=(1,.5,.2),rimk=.35,scale=14,bump=.05)),mesh(*y['cutS'][:2],C2('sclera',(.72,.62,.55),(.78,.68,.6),rimk=.1,bump=0)),mesh(*y['cutC'][:2],C2('chor',(.20,.02,.01),(.3,.03,.02),bump=0)),mesh(*y['cutR'][:2],C2('ret',(.9,.45,.2),(.95,.5,.25),bump=0)),mesh(*y['rvess'][:2],C2('rv',(.42,.01,.008),(.5,.02,.01),bump=0)),mesh(*y['muscle'][:2],C2('mus',(.42,.06,.04),(.55,.12,.08),scale=26)),mesh(*y['optic'][:2],wire('optn',GOLD,.10,.12,.9),y['optic'][2])]
        s.eye+=[mesh(*y['pupil'][:2],C2('pup',(.001,.001,.001),(.001,.001,.001),rimk=0,bump=0)),s.iris(y['iris'],C2),mesh(*y['cornea'][:2],glass('corn',(.7,.88,1.),.5,2.2,.01,.2,.4)),mesh(*y['lens'][:2],glass('lens',(.85,.92,1.),.4,1.8,.05,.2,.4))]
        s.keep=s.eye[-4:-1]
        for g_,mk in((y['iris'],0),(y['pupil'],1)): V=np.array(g_[0])*np.array([-1,1,1]);mesh(V,[q[::-1] for q in g_[1]],s.irism if not mk else s.eye[-4].data.materials[0],g_[2])
        n,ve=G['nerves'];s.nv=[mesh(*n[k][:2],wire(k,GOLD,.14,.10,2.0),n[k][2]) for k in n];s.ves=mesh(*ve[:2],glass('ves',(1,.18,.10),.55,1.2,.05,0,.5),ve[2])
        s.dust=Dust(2600,GOLD,5.);s.stream=Dust(900,GOLD,7.);s.nz=R_.random((2600,8));i=R_.choice(len(v[v[:,2]>5.6]),2600);s.sp=v[v[:,2]>5.6][i]+R_.normal(0,.03,(2600,3))
        s.beam=R_.random((160,6));s.tr=Dust(160,(1,.8,.5),8.)
    def iris(s,g,C2):
        m=N('iris');m.rim(2.);a=m.n('ShaderNodeAttribute',attribute_name='u');u=a.outputs['Fac'];x=m.xyz();EC=s.EC;an=m.M('ARCTAN2',m.M('SUBTRACT',x[2],float(EC[2])),m.M('SUBTRACT',m.M('ABSOLUTE',x[0]),float(EC[0])));c=m.n('ShaderNodeCombineXYZ');m.t.links.new(m.M('MULTIPLY',an,9.),c.inputs[0]);m.t.links.new(m.M('MULTIPLY',u,1.2),c.inputs[1]);t=m.n('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.2;t.inputs['Detail'].default_value=5;m.t.links.new(c.outputs[0],t.inputs['Vector']);r=m.n('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.36;e[0].color=(.045,.018,.006,1);e[1].position=.68;e[1].color=(.36,.17,.06,1);m.t.links.new(t.outputs[0],r.inputs[0]);d=m.n('ShaderNodeBsdfPrincipled');m.t.links.new(r.outputs[0],d.inputs['Base Color']);d.inputs['Roughness'].default_value=.4;k=m.M('MULTIPLY',m.ss(u,1.,.75),.10);s.irism=m.out(m.add(d.outputs[0],m.em(r.outputs[0],k)));return mesh(*g[:2],s.irism,g[2])
    def show(s,eye=True,head=True):
        for o in s.eye: o['off']=(not eye) and o not in s.keep
        s.ball[0]['off']=bool(eye)
    def beat(s,b):
        for o in s.heart: o.scale=(1-.055*b,1-.055*b,1+.035*b)
    def dustform(s,t,h):
        """gold dust that becomes the man: it falls onto the skin just as the light passes"""
        nz=s.nz;d=(h-s.sp[:,2])/2.2;a=np.clip(1.-np.abs(d+.05)*1.6,0,1);k=np.clip(-d*1.1+.08,0,1.4);off=np.stack([(nz[:,0]-.5)*2.6+.35*np.sin(t*1.7+nz[:,5]*9),(nz[:,1]-.6)*2.4,nz[:,2]*1.3],1);P=s.sp+off*(k**1.3)[:,None];s.dust.set(P,(.003+.0065*nz[:,3]**3)*np.clip(a+.12*(k>.02),0,1)*(k>0.0))
    def streamto(s,t,A_,B_,C_,k,w=.35,sp=.9):
        n=s.stream.n;r=np.random.default_rng(2).random((n,5));q=(r[:,0]+t*sp*(.7+.6*r[:,1]))%1;A_,B_,C_=map(np.array,(A_,B_,C_));P=((1-q)**2)[:,None]*A_+(2*q*(1-q))[:,None]*B_+(q*q)[:,None]*C_;o=np.stack([np.sin(r[:,2]*TAU+q*5+t),np.cos(r[:,3]*TAU+q*4),np.sin(r[:,4]*TAU+q*6+t*1.3)],1);P=P+o*(w*(1-q)**1.2*(r[:,2]**.5))[:,None]+.006*o;s.stream.set(P,k*(.0025+.0055*r[:,4]**4)*np.clip(q*8,0,1)*np.clip((1-q)*7,0,1))
def lamps():
    from parts import HC
    c=HC;return [area(c+np.array([-2.2,-2.6,1.8]),c,1.2,1.6,95,(1,.90,.80)),area(c+np.array([2.4,.6,.9]),c,.8,2.2,120,(1,.55,.30)),area(c+np.array([-1.6,1.6,-.5]),c,.8,2,60,(.45,.65,1.)),area((2.2,-3.0,9.4),(.3,-1.2,8.1),.9,.9,60,(1,.93,.86)),area((1.8,.5,8.6),(.3,-1.0,8.1),.6,1.,26,(1,.6,.35)),area((-3,-4.5,9.5),(0,-.6,8.3),1.4,3,120,(.7,.84,1.)),area((3.2,1.5,9),(0,-.6,8.3),1.,3,110,(.75,.86,1.))]
BPS=1.35
def kick(t,t0=0.): p=((t-t0)*BPS)%1;return math.exp(-((p-.10)/.075)**2)+.55*math.exp(-((p-.36)/.08)**2)
def cam_path(K,t):
    """monotone-eased hermite through (time,pos,target,lens,shift)"""
    n=len(K);i=max(0,min(n-2,sum(t>=k[0] for k in K)-1));f=lambda k:np.array([*k[1],*k[2],math.log(k[3]),k[4]],float);X=[f(k) for k in K];T=[k[0] for k in K]
    def tan(j):
        if j in(0,n-1): return np.zeros(8)
        a=(X[j]-X[j-1])/(T[j]-T[j-1]);b=(X[j+1]-X[j])/(T[j+1]-T[j]);return np.where(a*b>0,2*a*b/(a+b+1e-12),0)
    h=T[i+1]-T[i];q=cl((t-T[i])/h);a,b=X[i],X[i+1];m,p=tan(i)*h,tan(i+1)*h;v=(2*q**3-3*q*q+1)*a+(q**3-2*q*q+q)*m+(-2*q**3+3*q*q)*b+(q**3-q*q)*p;return v[:3],v[3:6],math.exp(v[6]),v[7]
def A():
    cam=base();M=Man();lamps();HC,EC=M.HC,M.EC
    K=[(0,(1.25,-6.7,8.2),(.0,-.62,8.0),64,.150),(1.25,(2.7,-5.5,8.15),(.0,-.72,8.0),64,.150),(2.45,(2.95,-2.15,8.06),(.78,-.47,7.95),66,.10),(3.02,(1.72,-1.40,8.12),(.47,-.60,7.965),66,.085),(3.52,(1.44,-1.50,8.12),(.42,-.615,7.965),66,.085),(4.0,(1.72,-2.30,8.24),(.30,-1.16,8.085),62,.085),(4.52,(1.50,-2.34,8.20),(.29,-1.14,8.085),62,.085),(5.05,(.95,-4.55,5.40),(.14,-.6,5.16),60,.10),(5.85,(.45,-4.15,5.2),(.13,-.6,5.16),60,.10),(7.35,(-.55,-11.4,7.0),(0,-.4,6.3),50,.15),(8.2,(-.45,-11.9,7.0),(0,-.4,6.3),50,.15)]
    def u(t):
        p,g,l,sh=cam_path(K,t);look(cam,p,g,l,sh);e=pr(t,2.2,2.95)*(1-pr(t,3.55,3.9));y=pr(t,3.45,3.95)*(1-pr(t,4.55,4.85));h=pr(t,4.45,5.0);thx=1-io(pr(t,6.6,7.8))
        sc=lerp(7.62,9.75,pr(t,-.12,1.62)**1.1) if t<1.75 else 99;setv(scan=sc,ring=2.4 if t<1.75 else 0);M.dustform(t,min(sc,9.75+3*max(0,t-1.62))) if t<2.2 else M.dust.set(M.sp,np.zeros(2600))
        en=pr(t,.5,1.4)*(1-pr(t,3.3,3.7));M.streamto(t,(4.6,-3.2,9.1),(2.2,-.9,8.4),(.83,-.47,7.95),en,.5) if t<3.8 else M.stream.set(np.zeros((900,3)),np.zeros(900))
        M.show(eye=3.3<t<5.2 or t>99)
        pull=pr(t,6.0,7.2)
        setv(skin=lerp(1.,.20,e)*lerp(1,.24,y)*lerp(1,.42,h*(1-pull))*lerp(.5,1,thx),skull=.55*pr(t,1.5,2.4)*lerp(1,.35,e)*lerp(1,.35,y),bones=pr(t,4.2,5)*lerp(.55,.9,pull),brain=.55*pr(t,1.6,2.6)*lerp(1,.3,max(e,y))*lerp(.25,1,thx),ball=.14,heart_v=lerp(.30,1,thx),art_v=lerp(.30,1,thx),ves=lerp(0,.55,pr(t,3.5,4.6))*lerp(1,.8,pull))
        z=pr(t,2.0,2.7)*lerp(1,.7,pr(t,3.6,4.2));setv(canal=z,drum=z,laby=z,coch=z,oss=z,helix=z*1.1,audn=z*lerp(1.,.6,pull)*lerp(1,thx,.9),helix_on=lerp(-.1,1.2,pr(t,2.75,3.35)),helix_p=t*1.5,audn_on=lerp(-.1,1.2,pr(t,3.15,3.6)),audn_p=t*1.7)
        setv(optn=pr(t,3.7,4.1)*thx,optn_p=t*1.7,optn_on=lerp(-.1,1.2,pr(t,3.75,4.35)),opt=pr(t,3.9,4.3)*lerp(.06,1,thx),opt_p=t*1.6,aud=pull*lerp(.05,1,thx),aud_p=t*1.5,vag=pr(t,4.1,4.7)*lerp(.03,1.2,thx),vag_p=t*1.3,vag_on=lerp(-.1,1.2,pr(t,4.15,4.95)),cord=pr(t,4.2,5)*lerp(.02,.9,thx),cord_p=t*1.1,arm=pull*lerp(.0,1.3,thx),arm_p=t*.9,arm_on=lerp(-.1,1.2,pr(t,6.1,7.0)),think=pull*lerp(0,1.1,thx),think_p=t*1.3)
        b=kick(t,4.68)*h;M.beat(b);setv(spark=h*lerp(.06,1,thx),spark_p=(t-4.68)*BPS,heart=lerp(.15,1.,thx)*(1+.8*b),art=lerp(.2,1,thx)*(1+.6*b))
        r=M.beam;hx=np.array([EC[0],0,EC[2]])
        if y>0: q=(r[:,0]+t*1.6)%1;a=r[:,1]*TAU;w=.10*np.sqrt(r[:,2])*np.where(q<.55,1-q/.55*.75,.25*(1-(q-.55)/.45));P=np.stack([hx[0]+w*np.cos(a),lerp(-2.7,-1.12,q),hx[2]+w*np.sin(a)],1);M.tr.set(P,y*(.0022+.004*r[:,3]**2))
        else: M.tr.set(np.zeros((160,3)),np.zeros(160))
        INFO.update(c=(HC if h>.5 else (0,-.6,8.2)),col=GOLD if thx>.4 else ICE,haze=lerp(1.,.45,1-thx))
    return u
# =================================================== the earth
def img(p,cs='sRGB'): i=bpy.data.images.load(D+'/assets/'+p);i.colorspace_settings.name=cs;return i
def globe(R,sub=128):
    n=sub*2;V=[(R*sin(a)*sin(b),-R*sin(a)*cos(b),R*cos(a)) for a in np.linspace(0,pi,sub+1) for b in np.linspace(-pi,pi,n+1)];F=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(sub) for j in range(n)];return V,F
def ll(lon,lat,R=1.): lon=np.radians(lon);lat=np.radians(lat);return np.stack([R*np.cos(lat)*np.sin(lon),-R*np.cos(lat)*np.cos(lon),R*np.sin(lat)],-1)
def earthmat(mode):
    m=N('earth'+mode);r=m.rim(3.2);tc=m.n('ShaderNodeTexCoord');x=m.n('ShaderNodeSeparateXYZ');m.t.links.new(tc.outputs['Object'],x.inputs[0]);X=x.outputs;lon=m.M('ARCTAN2',X[0],m.M('MULTIPLY',X[1],-1.));c=m.n('ShaderNodeCombineXYZ');m.t.links.new(m.M('ADD',m.M('DIVIDE',lon,TAU),.5),c.inputs[0]);nl=m.n('ShaderNodeVectorMath',operation='NORMALIZE');m.t.links.new(tc.outputs['Object'],nl.inputs[0]);y=m.n('ShaderNodeSeparateXYZ');m.t.links.new(nl.outputs[0],y.inputs[0]);m.t.links.new(m.M('ADD',m.M('DIVIDE',m.M('ARCSINE',y.outputs[2]),pi),.5),c.inputs[1])
    def tex(p,cs='sRGB'): t=m.n('ShaderNodeTexImage',image=img(p,cs),interpolation='Cubic');m.t.links.new(c.outputs[0],t.inputs[0]);return t.outputs[0]
    if mode=='map':
        w=m.M('SUBTRACT',1.,tex('earth-water.png','Non-Color'));tp=tex('earth-topology.png','Non-Color');return m.out(m.add(m.em((.10,.20,.42),m.M('ADD',m.M('MULTIPLY',r,.9),.012)),m.em((.35,.52,.85),m.M('MULTIPLY',w,m.M('ADD',.045,m.M('MULTIPLY',tp,.25))))))
    s=m.n('ShaderNodeCombineXYZ')
    for i,k in enumerate(('sx','sy','sz')): m.t.links.new(m.val(k,0.),s.inputs[i])
    d=m.n('ShaderNodeVectorMath',operation='DOT_PRODUCT');m.t.links.new(m.g.outputs['Normal'],d.inputs[0]);m.t.links.new(s.outputs[0],d.inputs[1]);l=d.outputs['Value'];day=m.M('MULTIPLY',m.ss(l,-.06,.30),m.M('ADD',.25,m.M('MULTIPLY',m.M('MAXIMUM',l,0.),1.7)));ni=m.ss(l,.06,-.16);tw=m.M('EXPONENT',m.M('MULTIPLY',m.M('POWER',m.M('DIVIDE',m.M('SUBTRACT',l,.045),.085),2.),-1.))
    nt=m.n('ShaderNodeRGBToBW');T=tex('earth-night.jpg');m.t.links.new(T,nt.inputs[0]);city=m.M('MULTIPLY',m.M('POWER',m.ss(nt.outputs[0],.05,.25),1.15),m.M("MULTIPLY",ni,15.))
    return m.out(m.add(m.em(tex('earth-blue-marble.jpg'),day),m.em((1,.60,.24),city),m.em(tex('earth-blue-marble.jpg'),.030),m.em((.06,.12,.30),.045),m.em((1,.36,.12),m.M('MULTIPLY',tw,.022)),m.em((.25,.50,1.),m.M('MULTIPLY',r,m.M('ADD',.06,m.M('MULTIPLY',m.ss(l,-.2,.3),1.3))))))
def stars(n=1500,R=60):
    d=Dust(n,(.8,.88,1.),2.2);p=R_.normal(size=(n,3));p/=np.linalg.norm(p,axis=1)[:,None];d.set(p*R,.012+.055*R_.random(n)**5);return d
def folk(col=GOLD,k=1.4,kinds=('ghutra','kufi','hair')):
    import men;ms=glass('folk',col,k,1.6,.10,0,.2,absorb=.2)
    o=[]
    for q in kinds: b=men.Body(q,{a:ms for a in('robe','sleeve','collar','shoe','skin','beard','ghutra','agal','kufi','shirt','trouser','hair')},True);me=b.mesh();b.set(me,men.stand());o.append((b,me))
    return o
def F():
    import cv2
    cam=base((.002,.004,.010));mesh(*globe(1.),earthmat('map'));at=N('atm');r=at.rim(1.);stars();ms=folk(GOLD,1.5)
    w=cv2.imread(D+'/assets/earth-water.png',0);H,W=w.shape;P=[];c0=np.array([42.,23.]);g=np.random.default_rng(8)
    while len(P)<1900:
        lo,z=g.uniform(-180,180),g.uniform(-1,1);la=math.degrees(math.asin(z))
        if la>-58 and la<72 and w[min(H-1,int((90-la)/180*H)),min(W-1,int((lo+180)/360*W))]<100: P.append((lo,la))
    P=np.array(P);n0=ll(*c0);N_=ll(P[:,0],P[:,1]);an=np.arccos(np.clip(N_@n0,-1,1));L=[]
    for i,q in enumerate(N_): o=link(bpy.data.objects.new('p',ms[i%3][1]));e=Vector(q).to_track_quat('Z','Y');e.rotate(Vector(q).to_track_quat('Z','Y').rotation_difference(e));o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(q).to_track_quat('Z','Y');L.append(o)
    tr=Dust(1200,GOLD,5.);r=g.random((1200,3));ti=g.choice(len(N_),1200)
    def u(t):
        s=t-8.12;q=io(pr(t,8.12,10.84))
        for i,o in enumerate(L):
            a=pr(t,8.45+an[i]*.62+.25*rnd(i),8.95+an[i]*.62+.25*rnd(i));e=eo(a);z=.031*(.8+.4*rnd(i+4))*(e+.35*math.sin(e*pi));o.hide_render=bool(z<1e-4);o.scale=(z,)*3;o.location=tuple(N_[i]*1.0)
        k=np.clip((t-8.30-an[ti]*.55-.3*r[:,0])/.75,0,1);om=np.maximum(an[ti],1e-3);sl=(np.sin((1-k)*om)[:,None]*n0+np.sin(k*om)[:,None]*N_[ti])/np.sin(np.minimum(om,3.1))[:,None];sl*= (1+.35*om*np.sin(k*pi)*(.4+.6*r[:,1]))[:,None];tr.set(sl,(.0018+.0035*r[:,2]**3)*((k>0)&(k<1)))
        lo=lerp(30,62,q);la=lerp(2,20,q);d=lerp(2.45,3.5,q);look(cam,ll(np.array(lo),np.array(la),d),(0,0,0),lerp(46,46,q),lerp(.15,.13,q));INFO.update(c=(0,0,0),col=(.45,.65,1.),haze=.7)
    return u
def G_():
    import men
    cam=base((.004,.007,.016));m=N('gr');m.rim(1.);g=m.n('ShaderNodeBsdfPrincipled');g.inputs['Base Color'].default_value=(.012,.018,.032,1);g.inputs['Roughness'].default_value=.24;mesh([(-300,-60,0),(300,-60,0),(300,400,0),(-300,400,0)],[(0,1,2,3)],m.out(g.outputs[0]),smooth=False)
    PH=10;B_=[];gl=glass('folk',(1.,.58,.22),.85,1.7,.022,0,.05,absorb=.06)
    for q in('ghutra','kufi','hair'):
        b=men.Body(q,{a:gl for a in('robe','sleeve','collar','shoe','skin','beard','ghutra','agal','kufi','shirt','trouser','hair')},True);B_.append((b,[b.mesh() for _ in range(PH)]))
    P=[(x*1.05+(.5 if r%2 else 0),r*1.5) for r in range(34) for x in range(-26,27) if abs(x)<9+r*.75];P=np.array(P);n=len(P);r=np.random.default_rng(5).random((n,5));a=r[:,0]*TAU;S_=P+np.stack([np.cos(a),np.sin(a)*.6],1)*(7+16*r[:,1])[:,None];L=[link(bpy.data.objects.new('p',B_[i%3][1][0])) for i in range(n)]
    def u(t):
        s=t-10.84
        for b,ME in B_:
            for j,me in enumerate(ME):
                T=TAU*j/PH;R=men.stand();w=.42*sin(T);R[11]=men.rot(w);R[14]=men.rot(-w);R[12]=men.rot(max(0,.5*cos(T)));R[15]=men.rot(max(0,-.5*cos(T)));R[5]=men.rot(-.35*sin(T),0,-.2);R[8]=men.rot(.35*sin(T),0,.2)
                if j==0:R=men.stand()
                b.set(me,R)
        for i,o in enumerate(L):
            e=pr(t,10.5+.25*r[i,2],12.15+.45*r[i,3]);q=io(e);x,y=S_[i]*(1-q)+P[i]*q;o.location=(x,y,0);d=P[i]-S_[i];mv=e<1;h=math.atan2(d[0],-d[1]);turn=io(pr(e,.82,1.));dh=(pi-h+pi)%TAU-pi;o.rotation_euler=(0,0,(-h if 0 else 0)+lerp(math.atan2(d[1],d[0])+pi/2,math.atan2(d[1],d[0])+pi/2+((pi-math.atan2(d[1],d[0])-pi/2+pi)%TAU-pi),turn));z=1.+.08*r[i,4];o.scale=(z,)*3;o.data=B_[i%3][1][0 if not mv else 1+int((t*1.7*(.85+.3*r[i,4])+r[i,2])*9)%9]
        q=io(pr(t,10.84,12.95));look(cam,(lerp(-2.2,0,q),lerp(-7.5,-11.5,q),lerp(2.6,7.2,q)),(0,lerp(7,9,q),lerp(1.1,.2,q)),lerp(34,36,q),.10);INFO.update(c=(0,45,3.),col=GOLD,haze=1.1)
    return u
def H():
    cam=base();M=Man();lamps();HC=M.HC;M.show(False);M.dust.set(M.sp,np.zeros(2600));M.tr.set(np.zeros((160,3)),np.zeros(160))
    def u(t):
        life=eo(pr(t,13.70,14.05))*(1-io(pr(t,14.72,15.10)));b=kick(t,13.72)*(1 if 13.72<t<14.78 else 0);M.beat(1.25*b);q=pr(t,12.92,15.28)
        k=pr(t,13.0,13.72);M.streamto(t,HC+np.array([-1.8,-1.4,2.6]),HC+np.array([-.9,-.6,1.4]),HC+np.array([0,-.2,.25]),k*(1-pr(t,14.6,14.8)),.55,1.3)
        setv(scan=99,ring=0,skin=.30,skull=.3,bones=.62,brain=.3,ball=.6,heart_v=life,art_v=life,heart=.25+life*(.8+1.6*b),art=.2+life*(.8+b),spark=life,spark_on=lerp(-.1,1.2,pr(t,13.70,14.1)),spark_p=(t-13.72)*BPS,ves=.12+.75*life,vag=.04+.32*life,vag_p=t*1.4,cord=.04+.3*life,arm=.02+.7*life,arm_p=t,opt=0,aud=0,think=0,audn=0,helix=0,canal=0,drum=0,laby=0,coch=0,oss=0,optn=0)
        look(cam,HC+np.array([lerp(-1.25,.55,io(q)),lerp(-3.5,-3.15,io(q)),lerp(.25,.05,q)]),HC+np.array([.02,0,.12]),58,.085);INFO.update(c=tuple(HC),col=GOLD if life>.4 else ICE,haze=.35+.9*life)
    return u
def I():
    cam=base((.0015,.003,.008));o=mesh(*globe(1.,160),earthmat('day'));stars();sun=Dust(1,(1,.86,.62),160.)
    def u(t):
        q=pr(t,15.28,18.98);a=lerp(-2.55,-.72,io(pr(t,16.4,18.7))) if t>16.4 else -2.55;a+=.05*(t-15.28);S=np.array([sin(a),-cos(a)*1.0,.22]);S/=np.linalg.norm(S);setv(sx=S[0],sy=S[1],sz=S[2]);o.rotation_euler=(0,0,-math.radians(38)+.10*(t-15.28));look(cam,(0,lerp(-2.75,-3.05,io(q)),.42),(0,0,.0),lerp(46,50,q),.13,.10);sun.set((S*40)[None],[.9]);INFO.update(c=tuple(S*40),col=(1,.72,.42),haze=.25,sun=1)
    return u
def J():
    cam=base();M=Man();lamps();M.show(False);M.dust.set(M.sp,np.zeros(2600));M.tr.set(np.zeros((160,3)),np.zeros(160));M.stream.set(np.zeros((900,3)),np.zeros(900))
    def u(t):
        q=io(pr(t,18.98,20.9));f=pr(t,19.75,20.35);setv(scan=99,ring=0,skin=.95,skull=.30,bones=.4,ball=.14,brain=lerp(.9,1.25,f),think=lerp(.25,1.8,f),think_p=t*1.5,think_on=lerp(.35,1.2,f),opt=.9,opt_p=t*1.6,aud=.7,aud_p=t*1.5,vag=.35,vag_p=-t*1.2,cord=.3,cord_p=-t*1.2,arm=.4,arm_p=t,ves=.3,canal=.5,drum=.5,laby=.7,coch=.8,oss=.6,helix=.8,helix_p=t*1.4,audn=.8,audn_p=t*1.6,optn=0)
        look(cam,(lerp(-2.9,-.35,q),lerp(-6.4,-6.1,q),lerp(8.6,8.35,q)),(0,-.55,8.14),lerp(56,60,q),.150);INFO.update(c=(0,-.5,8.6),col=GOLD,haze=.7+.8*f)
    return u
SH=[A,F,G_,H,I,J]
if __name__=='__main__':
    out=os.path.abspath(sys.argv[1]);os.makedirs(out,exist_ok=True);T=sys.argv[2];L=[float(x)*FPS for x in T[2:].split(',')] if T.startswith('t=') else range(*map(int,sys.argv[2:5]));cur=None
    for f in L:
        t=f/FPS;n=f'{int(round(f)):04d}';p=f'{out}/{n}.exr'
        if os.path.exists(p) and os.path.exists(f'{out}/{n}.json') and not T.startswith('t='): continue
        i=max(k for k in range(6) if t>=CUT[k]-1e-6);t0=time.time()
        if i!=cur: CT.clear();up=SH[i]();cur=i
        INFO.clear();up(t);cull();s=bpy.context.scene;bpy.context.view_layer.update();s.render.filepath=out+'/tmp%d_'%os.getpid()+n+'.exr';bpy.ops.render.render(write_still=True);c=w2c(s,s.camera,Vector([float(x) for x in INFO['c']]));d={k:v for k,v in INFO.items() if k!='c'};d.update(uv=[c.x,1-c.y,c.z],shot=i,t=t);json.dump(d,open(f'{out}/{n}.json','w'));os.replace(s.render.filepath,p);print('F',n,i,round(time.time()-t0,1),file=sys.stderr,flush=True)
