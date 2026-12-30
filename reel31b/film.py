# python3 film.py <out dir> <t=1.2,3.4|list=part,n> <scale%> <samples>
# a paper pop-up book: turning a page folds one scene flat and stands the next one up (the real 90-degree pop-up mechanism)
import bpy,sys,os,time,math,numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);bpy.ops.wm.read_factory_settings(use_empty=True)
from timing import *
from shapely.geometry import Polygon,Point,box as rect,LineString,MultiPolygon
from shapely.ops import unary_union as U
from shapely import affinity as AF, constrained_delaunay_triangles as CDT
from mathutils import Vector
S=bpy.context.scene;SC=int(sys.argv[3]) if len(sys.argv)>3 else 40;SP=int(sys.argv[4]) if len(sys.argv)>4 else 6
pi=math.pi;sin=math.sin;cos=math.cos;cl=lambda x:max(0.,min(1.,x));pr=lambda t,a,b:cl((t-a)/(b-a));io=lambda x:x*x*(3-2*x);eo=lambda x:1-(1-x)**3;mix=lambda a,b,q:a+(b-a)*q;rnd=lambda i:(math.sin(i*127.1+3.7)*43758.5453)%1
def back(x,s=1.6): x=cl(x)-1;return x*x*((s+1)*x+s)+1
r=S.render;r.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=SP;c.use_adaptive_sampling=False;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_quality=os.environ.get('DN','FAST');c.max_bounces=int(os.environ.get('MB','2'));c.diffuse_bounces=c.max_bounces;c.glossy_bounces=0;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=2;c.sample_clamp_direct=10;c.light_sampling_threshold=.02
r.use_persistent_data=True;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=SC;r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','4'));i_=r.image_settings;i_.file_format='OPEN_EXR';i_.color_depth='16';i_.exr_codec='DWAA'
S.view_settings.view_transform='Standard'
WD=bpy.data.worlds.new('w');S.world=WD;WD.use_nodes=True;BG=WD.node_tree.nodes['Background']
def lin(h): h=h.lstrip('#');return [((v/255+.055)/1.055)**2.4 if v/255>.04045 else v/255/12.92 for v in (int(h[i:i+2],16) for i in(0,2,4))]
MC={}
def mat(col,emit=0.,own=False,grain=.35):
    k=(col,emit)
    if not own and k in MC: return MC[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links.new;n.clear();o=n.new('ShaderNodeOutputMaterial');d=n.new('ShaderNodeBsdfDiffuse');d.inputs[1].default_value=.6
    tc=n.new('ShaderNodeTexCoord');a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=70;a.inputs['Detail'].default_value=4;L(tc.outputs['Object'],a.inputs['Vector'])
    mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=1-.16*grain/.35;mr.inputs[4].default_value=1+.12*grain/.35;L(a.outputs[0],mr.inputs[0]);v=n.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=lin(col);L(mr.outputs[0],v.inputs['Scale']);L(v.outputs[0],d.inputs[0])
    b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=grain;b.inputs['Distance'].default_value=.01;L(a.outputs[0],b.inputs['Height']);L(b.outputs[0],d.inputs['Normal'])
    if emit or own:
        e=n.new('ShaderNodeEmission');e.name='E';L(v.outputs[0],e.inputs[0]);e.inputs[1].default_value=emit;s=n.new('ShaderNodeAddShader');L(d.outputs[0],s.inputs[0]);L(e.outputs[0],s.inputs[1]);L(s.outputs[0],o.inputs[0])
    else: L(d.outputs[0],o.inputs[0])
    if os.environ.get('EN','1')=='1': m.cycles.emission_sampling='NONE'
    if not own: MC[k]=m
    return m
def glow(m,v): m.node_tree.nodes['E'].inputs[1].default_value=v
def link(o,par=None): S.collection.objects.link(o);o.parent=par;return o
def empty(par=None,x=0,y=0,z=0): o=link(bpy.data.objects.new('e',None),par);o.location=(x,y,z);return o
TK=.011
TWK=[];CLS=[];KC_=[]
def cut(g,m,par,y=0.,th=TK,floor=False):
    ty=1 if (m=='#FFE2A0' and par is not None) else 2 if any(g is q for q in KC_) else 0
    if not ty: return cut0(g,m,par,y,th)
    c0=g.centroid;o=cut0(AF.translate(g,-c0.x,-c0.y),m,par,y,th);o.location=(c0.x,y,c0.y);(TWK if ty==1 else CLS).append((o,c0.x,c0.y,g.area));return o
def cut0(g,m,par,y=0.,th=TK):
    """a piece of card: shapely shape in x,z; the front face looks at -y. floor=True puts it on the upper side of a sheet"""
    if isinstance(m,str): m=mat(m)
    V=[];F=[]
    for p in ([g] if g.geom_type=='Polygon' else [q for q in g.geoms if q.geom_type=='Polygon']):
        if p.area<1e-7: continue
        ix={}
        def vi(a):
            k=(round(a[0],6),round(a[1],6))
            if k not in ix: ix[k]=len(V);V.extend([(a[0],-th/2,a[1]),(a[0],th/2,a[1])])
            return ix[k]
        for q in CDT(p).geoms:
            a=[vi(z) for z in q.exterior.coords[:3]];A=q.exterior.is_ccw
            if not A: a=a[::-1]
            F.append(a);F.append([z+1 for z in a[::-1]])
        for R in [p.exterior,*p.interiors]:
            z=[vi(q) for q in R.coords[:-1]]
            for i in range(len(z)): j=(i+1)%len(z);F.append((z[i],z[i]+1,z[j]+1,z[j]))
    me=bpy.data.meshes.new('c');me.from_pydata(V,[],F);me.materials.append(m);o=link(bpy.data.objects.new('c',me),par);o.location=(0,y,0);return o
# ---------------------------------------------------------------- shapes
def blob(P,n=10):
    P=np.array(P,float);N=len(P);O=[]
    for i in range(N):
        a,b,c_,d=P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]
        for u in np.arange(n)/n: O.append(.5*((2*b)+(c_-a)*u+(2*a-5*b+4*c_-d)*u*u+(3*b-a-3*c_+d)*u**3))
    return Polygon(O).buffer(0)
def disc(x,z,q,n=48): return Point(x,z).buffer(q,n//4)
def arch(w,h,x=0,z=0,pt=.18):
    """pointed arch standing on z: width w, full height h"""
    R=w*(.5+pt);a=math.acos((R-w/2)/R);sp=h-R*sin(a);L=[(w/2,0),(w/2,sp)]+[(w/2-R+R*cos(q),sp+R*sin(q)) for q in np.linspace(0,a,14)[1:]];L+=[(-p,q) for p,q in L[::-1][1:]];return AF.translate(Polygon(L),x,z)
def star(x,z,q,n=8,k=.62,rot=0): return Polygon([(x+(q if i%2==0 else q*k)*cos(rot+pi*i/n+pi/2),z+(q if i%2==0 else q*k)*sin(rot+pi*i/n+pi/2)) for i in range(2*n)])
def star8(x,z,q): a=rect(-q*.72,-q*.72,q*.72,q*.72);return AF.translate(U([a,AF.rotate(a,45,(0,0))]),x,z)
def crescent(x,z,q): return disc(x,z,q).difference(disc(x+q*.42,z+q*.2,q*.86))
def cap(P,w): return LineString(P).buffer(w)
def cloud(x,z,s): KC_.append(cloud0(x,z,s));return KC_[-1]
def cloud0(x,z,s): return U([disc(x-.20*s,z,.11*s),disc(x-.04*s,z+.07*s,.16*s),disc(x+.15*s,z+.02*s,.12*s),rect(x-.26*s,z-.11*s,x+.22*s,z-.0*s).buffer(.03*s)])
def dome(x,z,w,h):
    P=[(-.5,0),(-.56,.22),(-.5,.45),(-.32,.68),(-.12,.85),(0,1),(.12,.85),(.32,.68),(.5,.45),(.56,.22),(.5,0)];q=np.array(P);o=[]
    s=LineString(q);L=[s.interpolate(k,True).coords[0] for k in np.linspace(0,1,40)];return AF.translate(AF.scale(Polygon(L).buffer(.03).buffer(-.03),w,h,origin=(0,0)),x,z)
def scallop(x0,x1,z,q,n): w=(x1-x0)/n;return U([rect(x0,z,x1,z+q*.6)]+[disc(x0+w*(i+.5),z,w*.5) for i in range(n)])
# ---------------------------------------------------------------- the book
W=2.3;H=2.95;HW=W/2
SH=[];EL=[];WALLS=['#5588EE','#E85D86','#15AFA8','#7A45D6','#4C7EEA','#FF9A62'];FLO=['#5B78DC','#B8484F','#128A8C','#5A34B8','#F0DBA8','#74BF55']
page=rect(-HW,0,HW,H).buffer(-.03).buffer(.03)
def sheet(k):
    e=empty();f=WALLS[k-1] if k>0 else '#7A1F2B';b=FLO[k] if k<6 else '#EADBB8'
    cut(page,f,e,-.007,.012);cut(page,b,e,.007,.012);SH.append(e)
for k in range(7): sheet(k)
SWAY={}
def stand(s,x,d): e=empty();EL.append((s,x,d,e));return e       # a scene piece standing d in front of the fold
WD_=[[] for _ in range(6)];FD_=[[] for _ in range(6)]
def onwall(s,y=-.03): e=empty(SH[s+1],0,y,0);WD_[s].append(e);return e
def onfloor(s,y=.02): e=empty(SH[s],0,y,0);FD_[s].append(e);return e
def tab(e,x0,x1,col): cut(rect(x0,0,x1,.055),col,empty(e),0).rotation_euler=(pi/2,0,0)
SCN=[[] for _ in range(6)]
base=empty();TAB=mat('#9A5F3C',grain=.6)
def slab(a,b,m):
    V=[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])];me=bpy.data.meshes.new('b');me.from_pydata(V,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.materials.append(mat(m) if isinstance(m,str) else m);o=link(bpy.data.objects.new('b',me));return o
slab((-9,-9,-.30),(9,1.6,-.24),TAB)
[slab((-9,-9+.62*i,-.239),(9,-9+.62*i+.012,-.2385),'#4A2A1C') for i in range(17)];BD=mat('#7C5CF0',.10,own=True,grain=.5);slab((-9,1.6,-3),(9,1.7,9),BD)
for i in range(9): j=.012*rnd(i);slab((-HW+j,-H+j,-.17+i*.017),(HW-j,0,-.17+i*.017+.012),'#EFE2C4' if i%2 else '#DCCBA6')
slab((-HW-.07,-H-.07,-.24),(HW+.07,.24,-.18),'#7A1F2B')
for i in range(8): j=.012*rnd(i+20);slab((-HW+j,.022+i*.018,-.02),(HW-j,.034+i*.018,H-j),'#EFE2C4' if i%2 else '#DCCBA6')
slab((-HW-.07,.18,-.24),(HW+.07,.24,H+.07),'#7A1F2B')
ENDP=empty(None,0,0,.002);cut(page,'#8E2F3A',ENDP,-.0,.006);cut(MultiPolygon([star8(x,z,.13).difference(star8(x,z,.108)) for x in np.linspace(-.92,.92,6) for z in np.linspace(.25,2.7,8)]+[star(x,z,.06,8,.5) for x in np.linspace(-.92,.92,6) for z in np.linspace(.25,2.7,8)]),'#D9A441',ENDP,.006,.006);ENDP.rotation_euler=(pi/2,0,0)
# cover ornament
e=empty(SH[0],0,-.02,0);cut(star8(0,1.5,.5).difference(star8(0,1.5,.44)),'#E3AE45',e);cut(star8(0,1.5,.3),'#E3AE45',e)
def rim(e,z=None): cut(rect(-HW+.05,.05,HW-.05,H-.05).difference(rect(-HW+.065,.065,HW-.065,H-.065)),'#C9963C',e)
# ---------------------------------------------------------------- props
CREAM='#F6E8CB';GOLD='#F2B33D'
WIN=lambda:mat('#FFC45A',0.,own=True)
def house(e,x,w,h,col,kind=0,win=None,rows=2,trim='#F6E8CB',y=0.,door=True,unlit='#22305E'):
    """layered card house; returns its window material"""
    m=win or WIN();b=rect(x-w/2,0,x+w/2,h);W_=[]
    ww=w*.20;n=2 if w>.3 else 1
    for j in range(rows):
        for i in range(n): W_.append(arch(ww,ww*1.65,x+(i-(n-1)/2)*w*.42,h-(j+1)*ww*2.15-.02))
    W_=[q for q in W_ if q.bounds[1]>.06];holes=U(W_) if W_ else Polygon()
    cut(b.difference(holes),col,e,y);cut(U([q.buffer(.004) for q in W_]),m,e,y+.02) if W_ else 0
    cut(U([q.buffer(.014) for q in W_]).difference(U(W_)),trim,e,y-.012) if W_ else 0
    if kind==0: cut(U([rect(x-w/2-.02,h-.01,x+w/2+.02,h+.03)]+[rect(x-w/2+(i+.15)*w/5,h+.02,x-w/2+(i+.7)*w/5,h+.065) for i in range(5)]),trim,e,y-.012)
    if kind==1: cut(rect(x-w/2-.02,h-.01,x+w/2+.02,h+.028),trim,e,y-.012);cut(dome(x,h+.02,w*.62,w*.52),'#2A8C80',e,y+.012);cut(U([cap([(x,h+w*.5),(x,h+w*.62)],.005),disc(x,h+w*.64,.013)]),GOLD,e,y+.012)
    if kind==2: cut(Polygon([(x-w/2-.04,h-.01),(x,h+w*.42),(x+w/2+.04,h-.01)]),'#D9623B',e,y-.012);cut(Polygon([(x-w/2-.04,h-.01),(x,h+w*.42),(x+w/2+.04,h-.01)]).difference(Polygon([(x-w/2+.02,h+.012),(x,h+w*.37),(x+w/2-.02,h+.012)])),trim,e,y-.024)
    if door and h>.4: cut(arch(w*.24,w*.42,x),'#6B3A22',e,y-.012);cut(arch(w*.24+.03,w*.42+.016,x).difference(arch(w*.24,w*.42,x)),trim,e,y-.02)
    return m
SKIN='#D9A074';HAIR='#33211C'
def man(e,s=1.,coat='#E9A92F',robe='#F6E8CB',phone=False):
    """kneeling man in profile, facing left; no face is drawn. returns the two arm pivots"""
    g=empty(e);g.scale=(s,1,s)
    cut(blob([(-.27,.0),(-.31,.07),(-.24,.15),(-.02,.19),(.16,.24),(.27,.17),(.33,.05),(.30,.0),(.1,-.0)]).intersection(rect(-1,0,1,1)),robe,g,0)
    cut(blob([(.20,.0),(.21,.05),(.31,.07),(.37,.03),(.36,.0)]).intersection(rect(-1,0,1,1)),SKIN,g,.012)
    far=empty(g,-.05,.03,.50);cut(cap([(0,0),(-.10,-.13)],.045),'#B97F1D',far);cut(cap([(-.10,-.13),(-.22,.03)],.040),'#B97F1D',far,.004);cut(blob([(-.25,.02),(-.29,.09),(-.285,.165),(-.25,.15),(-.225,.08),(-.20,.05)]),SKIN,far,.010)
    cut(blob([(-.13,.17),(-.14,.33),(-.12,.47),(-.06,.565),(.03,.575),(.11,.52),(.16,.38),(.20,.22),(.19,.12),(.02,.10)]),coat,g,-.014)
    cut(U([blob([(-.128,.17),(-.138,.33),(-.118,.47),(-.06,.565),(-.045,.56),(-.09,.46),(-.105,.33),(-.095,.17)])]),robe,g,-.026)
    cut(U([rect(-.095,.28+.0,.175,.305),rect(-.10,.25,.185,.262)]).intersection(blob([(-.13,.17),(-.14,.33),(-.12,.47),(-.06,.565),(.03,.575),(.11,.52),(.16,.38),(.20,.22),(.19,.12),(.02,.10)])),'#C8472F',g,-.026)
    cut(cap([(-.012,.55),(-.018,.62)],.048),SKIN,g,-.004)
    h=empty(g,-.02,-.02,.60)
    cut(U([disc(-.01,.10,.115),blob([(-.105,.13),(-.143,.085),(-.105,.065)])]),SKIN,h,0)
    cut(blob([(-.11,.045),(-.125,-.0),(-.085,-.055),(-.02,-.045),(.05,.0),(.075,.08),(.05,.10),(.015,.055),(-.04,.045),(-.08,.055)]),HAIR,h,-.012)
    cut(blob([(-.10,.155),(-.08,.21),(-.0,.24),(.09,.205),(.125,.11),(.10,.035),(.065,.03),(.05,.10),(.03,.145),(-.04,.165)]),HAIR,h,-.012)
    cut(U([disc(0,.12,.122).intersection(rect(-.2,.165,.2,.3)).buffer(.004)]),CREAM,h,-.022);cut(rect(-.114,.160,.116,.178),'#2A8C80',h,-.032)
    cut(disc(.048,.085,.021),SKIN,h,-.022)
    near=empty(g,.045,-.045,.50);cut(cap([(0,0),(-.09,-.155)],.053),coat,near);cut(cap([(-.09,-.155),(-.235,-.01)],.046),coat,near,-.006);cut(cap([(-.222,-.024),(-.236,-.009)],.048),'#C8472F',near,-.012);cut(blob([(-.27,-.02),(-.315,.055),(-.31,.145),(-.272,.135),(-.245,.06),(-.215,.02)]),SKIN,near,-.004);return near,far,h
def boy(e,s=1.):
    """standing boy facing right"""
    g=empty(e);g.scale=(s,1,s)
    cut(U([cap([(-.05,.03),(-.05,.12)],.03),cap([(.06,.03),(.06,.12)],.03),blob([(-.08,0),(-.08,.05),(.0,.05),(.02,0)]),blob([(.03,0),(.03,.05),(.11,.05),(.13,0)])]),'#6B3A22',g,.012)
    cut(blob([(-.14,.08),(-.12,.28),(-.08,.44),(0,.485),(.075,.44),(.12,.28),(.15,.08),(0,.065)]),'#3BA79B',g,0)
    cut(U([rect(-.2,.10,.2,.115),rect(-.2,.13,.2,.137)]).intersection(blob([(-.14,.08),(-.12,.28),(-.08,.44),(0,.485),(.075,.44),(.12,.28),(.15,.08),(0,.065)])),CREAM,g,-.012);cut(U([cap([(.02,.47),(.03,.30)],.008)]+[disc(.045,.42-.05*i,.007) for i in range(3)]),CREAM,g,-.012)
    cut(cap([(0,.47),(.0,.53)],.035),SKIN,g,-.002)
    h=empty(g,0,-.012,.50);cut(U([disc(0,.10,.108),blob([(.09,.12),(.125,.085),(.09,.065)])]),SKIN,h,0);cut(blob([(.08,.16),(.0,.20),(-.10,.15),(-.115,.07),(-.075,.025),(-.055,.08),(-.03,.13)]),HAIR,h,-.010);cut(disc(0,.11,.114).intersection(rect(-.2,.15,.2,.3)).buffer(.004),CREAM,h,-.020);cut(rect(-.108,.146,.108,.163),GOLD,h,-.030);cut(disc(-.04,.085,.018),SKIN,h,-.016)
    a=empty(g,0,-.04,.41);cut(cap([(0,0),(.05,-.12),(.17,-.10)],.036),'#2E8A80',a);cut(disc(.205,-.095,.034),SKIN,a,-.002);return a,h
def mother(e,s=1.):
    """standing woman, fully covered, facing left"""
    g=empty(e);g.scale=(s,1,s);B=blob([(-.19,.0),(-.17,.25),(-.13,.50),(-.09,.64),(0,.70),(.10,.64),(.15,.48),(.20,.24),(.24,.0),(0,-.0)]).intersection(rect(-1,0,1,2));cut(B,'#1F6F5C',g,0);cut(U([rect(-1,.05,1,.065),rect(-1,.08,1,.087)]).intersection(B),GOLD,g,-.012)
    cut(disc(-.03,.79,.092),SKIN,g,-.004);cut(blob([(-.10,.88),(0,.935),(.10,.89),(.125,.78),(.13,.62),(.09,.47),(-.03,.45),(-.12,.53),(-.13,.63),(-.085,.70),(-.055,.755),(-.055,.83)]),'#F3D9C4',g,-.014)
    a=empty(g,.0,-.05,.60);cut(cap([(0,0),(-.06,-.15),(-.18,-.12)],.045),'#2A8C70',a);cut(disc(-.225,-.11,.033),SKIN,a,-.002);return a
def lantern(e,s=1.):
    m=mat('#FFC65C',0.,own=True);g=empty(e);g.scale=(s,1,s);bd=Polygon([(-.075,0),(-.095,.16),(.095,.16),(.075,0)])
    cut(bd.buffer(-.012),m,g,.010);fr=bd.difference(U([AF.translate(arch(.045,.115),x,.022) for x in(-.045,.008-.008,.045)]).buffer(.0));cut(fr,'#8A5A1E',g,0);cut(rect(-.09,-.03,.09,.006),GOLD,g,-.010);cut(rect(-.105,.152,.105,.176),GOLD,g,-.010);cut(dome(0,.17,.15,.13),'#8A5A1E',g,0);cut(disc(0,.33,.028).difference(disc(0,.33,.017)),GOLD,g,0);return m,g
def flower(e,x,z,s,col,y=0):
    g=empty(e,x,y,z);cut(cap([(0,0),(.01*s,-.22*s)],.012*s),'#2F7A3E',g,.01);cut(U([AF.rotate(AF.scale(disc(0,.075*s,.05*s),.75,1),72*i,(0,0)) for i in range(5)]),col,g,0);cut(disc(0,0,.032*s),GOLD,g,-.012);cut(blob([(0,-.17*s),(.07*s,-.12*s),(.10*s,-.06*s),(.03*s,-.10*s)]),'#3E9450',g,.004);return g
def lamp(loc,col,par=None,rad=.05): l=bpy.data.lights.new('p','POINT');l.color=col;l.energy=0;l.shadow_soft_size=rad;o=link(bpy.data.objects.new('p',l),par);o.location=loc;return l
# ================================================================ scene 0 : one lit window in the rain
w0=onwall(0);rim(w0);cut(crescent(.72,2.05,.13),'#FFE2A0',w0,-.05)
[cut(star(-.95+1.9*rnd(i),1.25+1.55*rnd(i+50),.012+.016*rnd(i+9),4,.35),'#FFE2A0',w0,-.01) for i in range(38)]
C0=[]
for i,(x,z,s,y,cc) in enumerate([(-.75,2.18,1.5,-.12,'#FFB3C6'),(.62,1.78,1.5,-.20,'#FFFFFF'),(-.60,1.72,1.2,-.26,'#FFD1DC'),(.95,2.36,1.1,-.08,'#BFD4FF')]): g=empty(w0,0,y,0);cut(cloud(x,z,s),cc,g);C0.append((g,1 if x>0 else -1))
DIM=mat('#FFC45A',.0,own=True)
def city(s,cols,d0,win,seed,h0=.55):
    n=len(cols);e=stand(s,0,d0)
    for i,cc in enumerate(cols):
        x=-HW+.17+(W-.34)*i/(n-1);
        if d0>.7 and abs(x)<.42: continue
        house(e,x,.30+.05*rnd(seed+i),h0+.35*rnd(seed+i*3),cc,int(rnd(seed+i*7)*3),win,3)
    return e
N1=['#2FA7B8','#F2849A','#F5B04A','#9A78E8','#2FB59A','#F08A5D','#5C9CF5'];city(0,N1,.22,DIM,3,.85);city(0,['#F5B04A','#35B8A8','#F08A5D','#7FA8FF','#F2849A','#A88AF0','#F7C765'],.50,DIM,17,.52)
def bighouse(s,d,body,trim,sky):
    e=stand(s,0,d);w=.92;h=1.06;A=arch(.56,.70,0,.30);m=WIN();cut(rect(-w/2,0,w/2,h).difference(A),body,e,0);cut(A.buffer(.05).difference(A),trim,e,-.02);cut(A.buffer(.062),m,e,.13);cut(rect(-.36,.25,.36,.30),'#8A4A2A',e,-.05);tab(e,-.4,.4,body)
    cut(U([rect(-w/2-.04,h,w/2+.04,h+.05)]+[rect(-w/2+(i+.15)*w/8,h+.045,-w/2+(i+.72)*w/8,h+.11) for i in range(8)]),trim,e,-.02);cut(dome(0,h+.05,.46,.36),'#2A8C80',e,.03);cut(cap([(0,h+.40),(0,h+.47)],.006),GOLD,e,.03);cut(crescent(0,h+.505,.032),GOLD,e,.03)
    [cut(star8(x,h-.09,.035),trim,e,-.012) for x in np.linspace(-.38,.38,7)];cut(U([rect(-w/2,.16,w/2,.175),rect(-w/2,.19,w/2,.197)]),trim,e,-.012)
    [flower(e,x,.40,.42,'#F7F0E2',-.075) for x in(-.30,-.21,.21,.30)];pl=lamp((0,-.16+.13,.75),(1,.62,.25),e,.06);o=lamp((0,-.30,.45),(1,.62,.25),e,.08);return e,m,pl,o
H0,M0,PL0,PO0=bighouse(0,.86,'#F4795B',CREAM,0);G0=empty(H0,0.03,.07,.30);A0=man(G0,.80)
f0=onfloor(0);cut(U([rect(-.17,0,.17,H-.08)]),'#F2C98A',f0);[cut(blob([(x-.13,z-.05),(x-.02,z-.08),(x+.13,z-.04),(x+.11,z+.05),(x-.05,z+.07)]),'#FFE3B5' if i%2 else '#E8B876',f0,.012) for i,(x,z) in enumerate([(-.02,1.1),(.03,1.32),(-.03,1.54),(.02,1.77),(-.02,2.0),(.03,2.24)])]
for x,d,hh in((-.86,1.12,.5),(.86,1.12,.5),(-.72,1.62,.36),(.74,1.62,.36)): # cypress and bushes
    e=stand(0,x,d);SWAY[id(e)]=.05;tab(e,-.06,.06,'#1C5A58');cut(cap([(0,0),(0,.12)],.014),'#6B3A22',e,.01);cut(blob([(-.10,.08),(-.09,.25),(0,hh+.06),(.09,.25),(.10,.08),(0,.05)]),'#1FA36B',e,0);cut(blob([(-.055,.10),(-.05,.25),(0,hh-.05),(.02,.25),(.0,.10)]),'#5FCB7E',e,-.012)
RN=[cut(cap([(0,0),(-.012,.085+.05*rnd(i))],.0032),mat('#A9C4F5',.25),None) for i in range(70)]
RAY=mat('#FFD777',.0,own=True);ray=empty(H0,0,.05,0);RY=[cut(Polygon([(x-.012,1.12),(x+.012,1.12),(x*2.6+.035,2.9),(x*2.6-.035,2.9)]),RAY,ray,.02*i) for i,x in enumerate((-.20,-.10,0,.10,.20))]
STM=mat('#FFD777',.7,own=True);ST0=[cut(star(0,0,.035+.02*rnd(i),4,.38),STM,empty(None)) for i in range(16)]
# ================================================================ scene 1 : one lantern lights another
w1=onwall(1);rim(w1);TL='#3F6FB5'
def tiles(par,z0,z1,cA,cB,cC,y=-.012):
    q=.23;cut(rect(-HW+.07,z0,HW-.07,z1),cA,par,y);n=int((W-.14)/q);x0=-(n-1)/2*q;P=[(x0+i*q,z0+q*(j+.5)) for i in range(n) for j in range(int(round((z1-z0)/q)))];cut(MultiPolygon([star8(x,z,.098) for x,z in P]),cB,par,y-.010);cut(MultiPolygon([star(x,z,.055,8,.5) for x,z in P]),cC,par,y-.020);cut(U([rect(-HW+.07,z1,HW-.07,z1+.05)]),'#8A4A2A',par,y-.02);cut(scallop(-HW+.07,HW-.07,z1+.0,-.0,1),'#8A4A2A',par,y) if 0 else 0
tiles(w1,.04,.96,'#4A80E8',CREAM,'#FF8A3C');wa=arch(.92,1.22,0,1.10);cut(wa.buffer(.06).difference(wa),'#8A4A2A',w1,-.05);cut(wa,'#24409E',w1,-.012);cut(crescent(.17,1.86,.10),'#FFE2A0',w1,-.025);[cut(star(-.36+.72*rnd(i+3),1.2+.95*rnd(i+70),.016,4,.35),'#FFE2A0',w1,-.022) for i in range(12)]
cut(U([rect(-.012,1.1,.012,2.3),rect(-.46,1.52,.46,1.545)]).intersection(wa),'#8A4A2A',w1,-.04)
for q in(-1,1): # curtains
    P=[(q*.95,1.02),(q*.95,2.42),(q*.10,2.42),(q*.30,2.14),(q*.50,1.8),(q*.58,1.5),(q*.60,1.02)];cut(Polygon(P).buffer(.02),'#FF8A3C',w1,-.08);[cut(cap([(q*(.90-.08*i),1.03),(q*(.88-.11*i),2.40)],.007),'#E06A22',w1,-.09) for i in range(4)];cut(cap([(q*.56,1.42),(q*.95,1.36)],.022),GOLD,w1,-.095)
cut(cap([(-.98,2.44),(.98,2.44)],.024),GOLD,w1,-.10)
f1=onfloor(1);[cut(MultiPolygon([rect(-HW+.07+.36*i,.06+.36*j,-HW+.07+.36*i+.345,.06+.36*j+.345) for i in range(6) for j in range(8) if (i+j)%2==k]),cc,f1,.0) for k,cc in((0,'#F2A07A'),(1,'#FFD0A6'))]
def rug(f,x0,x1,z0,z1,y=.016): b=rect(x0,z0,x1,z1);cut(b,'#1D7C5A',f,y);cut(b.buffer(-.03).difference(b.buffer(-.045)),GOLD,f,y+.010);cut(U([rect(x0+.02+(z)*.0-.05,z0+.02+(z1-z0-.04)*z,x0,z0+.03+(z1-z0-.04)*z) for z in np.linspace(0,1,12)]+[rect(x1,z0+.02+(z1-z0-.04)*z,x1+.05,z0+.03+(z1-z0-.04)*z) for z in np.linspace(0,1,12)]),CREAM,f,y);cut(MultiPolygon([star8(mix(x0,x1,u),(z0+z1)/2,.055) for u in(.2,.5,.8)]),GOLD,f,y+.010)
rug(f1,-.92,.92,.72,1.50)
E1=stand(1,.36,1.12);A1=man(E1,1.12);tab(E1,-.2,.3,CREAM);B1=stand(1,-.50,1.12);A1b=boy(B1,1.12);tab(B1,-.1,.1,'#6B3A22')
L1g=empty(E1,-.33,-.10,.30);L1m,_=lantern(L1g,.95);L2g=empty(B1,.245,-.09,.0);L2m,_=lantern(L2g,.95);P1=lamp((0,-.07,.09),(1,.60,.22),L1g,.05);P2=lamp((0,-.07,.09),(1,.60,.22),L2g,.05)
FLM=mat('#FFE08A',2.2,own=True);FL=cut(blob([(0,-.03),(.024,0),(.012,.035),(0,.065),(-.014,.03),(-.022,0)]),FLM,None)
HNG=[]
for i,(x,z) in enumerate([(-.80,2.18),(.80,2.18)]): g=empty(w1,x,-.22,2.9);cut(cap([(0,0),(0,-.56)],.004),GOLD,g);q=empty(g,0,0,-.88);m,_=lantern(q,.9);HNG.append((g,m))
# ================================================================ scene 2 : send it, and windows light up
w2=onwall(2);rim(w2);cut(crescent(-.70,2.10,.12),'#FFE2A0',w2,-.05);[cut(star(-.95+1.9*rnd(i+5),1.3+1.5*rnd(i+90),.012+.015*rnd(i+1),4,.35),'#FFE2A0',w2,-.01) for i in range(34)]
[cut(cloud(x,z,s),cc,empty(w2,0,y,0)) for x,z,s,y,cc in((.70,2.12,1.4,-.12,'#FFFFFF'),(-.45,1.72,1.1,-.2,'#D5F5F0'),(.30,1.58,.9,-.26,'#FFE0EA'))]
H2=[];HS=[];T2=[]  # each house: window position in the scene, material, time the letter arrives
def h2(x,d,w,h,cc,k,rows=2): e=stand(2,x,d);m=house(e,0,w,h,cc,k,None,rows,unlit='#15304A');tab(e,-w/2,w/2,cc);HS.append((x,d,h,m));H2.append(e);return e
for a in[(-.90,.30,.42,1.10,'#F2849A',1,3),(-.42,.24,.40,1.26,'#F5B04A',0,3),(.05,.30,.42,1.16,'#5C8CF5',2,3),(.50,.24,.40,1.30,'#F4795B',1,3),(.93,.30,.38,1.08,'#A88AF0',0,3),(-.86,.78,.46,.74,'#7A6BE8',2,2),(.86,.78,.46,.78,'#F7C765',1,2)]: h2(*a)
def bigwin(x,d,cc,k):
    e=stand(2,x,d);w=.50;h=.66;A=arch(.32,.42,0,.13);m=WIN();cut(rect(-w/2,0,w/2,h).difference(A),cc,e);cut(A.buffer(.03).difference(A),CREAM,e,-.016);cut(A.buffer(.04),m,e,.09);cut(rect(-w/2-.03,h-.005,w/2+.03,h+.035),CREAM,e,-.014);cut(U([rect(-w/2+(i+.15)*w/5,h+.03,-w/2+(i+.7)*w/5,h+.075) for i in range(5)]),CREAM,e,-.014);g=empty(e,.02 if k else -.0,.045,.13);tab(e,-w/2,w/2,cc);HS.append((x,d,h,m));H2.append(e)
    if k: a=man(g,.44)
    else: a=(mother(g,.40),)
    return e,a
W2A=bigwin(-.80,1.42,'#FF8FA8',0);W2B=bigwin(.80,1.42,'#5CA8FF',1)
PH=stand(2,0,1.12);pb=rect(-.27,.04,.27,1.0).buffer(.05);cut(pb,'#F2B33D',PH,.02,.05);cut(pb.buffer(-.022),'#101A3C',PH,-.012);PS=mat('#1E7F86',.35,own=True);cut(pb.buffer(-.05),PS,PH,-.022);cut(disc(0,.60,.155),CREAM,PH,-.034);cut(Polygon([(-.05,.51),(-.05,.69),(.095,.60)]).buffer(.012),'#D9623B',PH,-.046);cut(U([rect(-.21,.17,.21,.185).buffer(.006)]),'#8FC9CC',PH,-.034);PB=cut(U([rect(-.21,.17,.02,.185).buffer(.008),disc(.02,.1775,.022)]),GOLD,PH,-.044);cut(cap([(-.07,.965),(.07,.965)],.008),'#101A3C',PH,-.034);tab(PH,-.25,.25,'#F2B33D');PH2=lamp((0,-.25,.55),(.45,.9,1),PH,.15)
def envel(): g=empty();g.scale=(1,1,1);b=rect(-.085,-.055,.085,.055);cut(b,mat(CREAM,.25),g);cut(Polygon([(-.085,.055),(.085,.055),(0,-.012)]),'#E9CFA0',g,-.010);cut(disc(0,-.004,.018),'#D9623B',g,-.020);return g
EV=[envel() for _ in range(20)];SR=[cut(star(0,0,.050,5,.45),mat('#FFCF55',1.1),empty()) for _ in range(18)]
f2=onfloor(2);[cut(blob([(x-.22,z-.1),(x,z-.14),(x+.24,z-.08),(x+.2,z+.1),(x-.05,z+.13),(x-.23,z+.06)]),cc,f2) for x,z,cc in((-.75,1.95,'#1FA3A0'),(.70,2.0,'#1FA3A0'),(0,2.2,'#2BB5AE'),(-.4,.6,'#1FA3A0'),(.45,.62,'#1FA3A0'))]
# ================================================================ scene 3 : the supplication, door after door
w3=onwall(3);rim(w3);[cut(star(-.95+1.9*rnd(i+5),.2+2.6*rnd(i+90),.010+.013*rnd(i+1),4,.35),'#FFE2A0',w3,-.01) for i in range(70)];SK=mat('#FFE9B0',0,own=True);cut(crescent(0,1.02,.085),SK,w3,-.03);SK2=mat('#F5B95A',0,own=True);cut(U([Polygon([(0,.7),(cos(a-.05)*1.0,.7+sin(a-.05)*1.0),(cos(a+.05)*1.0,.7+sin(a+.05)*1.0)]) for a in np.linspace(0,2*pi,25)[:-1]]).intersection(arch(.6,1.5)),SK2,w3,-.012)
GT=[] # five gates
OPEN=[17.55,19.45,21.85,23.15,25.65]
for i,(d,w,h,c1,c2) in enumerate([(1.02,1.16,1.52,'#8E55EA','#F6E8CB'),(.84,.98,1.38,'#F0568C','#FFD36A'),(.66,.82,1.24,'#FF8A3C','#F6E8CB'),(.48,.67,1.11,'#19B5A0','#FFD36A'),(.30,.53,.99,'#3E7BFA','#F6E8CB')]):
    e=stand(3,0,d);A=arch(w,h);O_=arch(min(w+.62,W-.08),min(h+.42,1.63)) if i else rect(-HW+.03,0,HW-.03,h+.17).buffer(-.02).buffer(.02);cut(O_.difference(A),c1,e);cut(A.buffer(.030).difference(A).intersection(rect(-2,0,2,3)),c2,e,-.014);cut(O_.buffer(-.03).difference(O_.buffer(-.042)).difference(A.buffer(.05)),c2,e,-.012)
    if i==0: [cut(star8(x,z,.075).difference(star8(x,z,.045)),GOLD,e,-.012) for x in(-.84,.84) for z in(1.22,.98+.0,.62,.34)];[cut(star(x,z,.04,8,.5),CREAM,e,-.020) for x in(-.84,.84) for z in(1.22,.98,.62,.34)]
    dr=[]
    for q in(-1,1):
        hv=A.intersection(rect(0,0,2,3) if q>0 else rect(-2,0,0,3));g=empty(e,q*w/2,-.0,0);p=AF.translate(hv,-q*w/2,0);cut(p,c1,g,.0);cut(p.buffer(-.028).difference(p.buffer(-.040)),c2,g,-.010);cut(MultiPolygon([star8(-q*w/4,z,w*.115).difference(star8(-q*w/4,z,w*.075)) for z in(h*.24,h*.52)]),c2,g,-.010);cut(MultiPolygon([star(-q*w/4,z,w*.06,8,.5) for z in(h*.24,h*.52)]),GOLD if c2!=GOLD else CREAM,g,-.018);cut(disc(-q*(w/2-.045),h*.38,.017),GOLD if c2!=GOLD else CREAM,g,-.018);dr.append((g,q))
    GT.append((e,dr))
GL=lamp((0,-.16,.62),(1,.70,.34),empty(),.12);GL2=lamp((0,-.7,.7),(1,.72,.38),empty(),.12)
f3=onfloor(3);rug(f3,-.52,.52,1.36,2.05);cut(U([rect(-.5,0,.5,1.3)]),'#7B52DC',f3,.004)
E3=stand(3,.05,1.68);A3=man(E3,.92);tab(E3,-.2,.25,CREAM)
FL3=[]
for x,d in((-.80,1.55),(.80,1.55)): e=stand(3,x,d);m,_=lantern(e,1.35);FL3.append((m,lamp((0,-.12,.13),(1,.6,.22),e,.06)))
# ================================================================ scene 4 : the mosque in Madinah
w4=onwall(4);rim(w4);cut(crescent(.74,2.06,.13),'#FFE2A0',w4,-.05);[cut(star(-.95+1.9*rnd(i+15),1.3+1.5*rnd(i+190),.012+.016*rnd(i+1),4,.35),'#FFE2A0',w4,-.01) for i in range(44)];[cut(cloud(x,z,s),cc,empty(w4,0,y,0)) for x,z,s,y,cc in((-.75,2.0,1.2,-.1,'#FFFFFF'),(.55,1.68,1.0,-.16,'#CFE0FF'))]
AM=mat('#FFC45A',0.,own=True);STN='#F1E2BF'
def minaret(e,x,h,w=.13):
    P=[rect(x-w/2,0,x+w/2,h*.62),rect(x-w*.78,h*.60,x+w*.78,h*.635),rect(x-w*.40,h*.63,x+w*.40,h*.82),rect(x-w*.62,h*.81,x+w*.62,h*.84),rect(x-w*.27,h*.84,x+w*.27,h*.92)];cut(U(P),STN,e);cut(dome(x,h*.915,w*.62,h*.075),'#C9A35A',e,-.0);cut(cap([(x,h*.98),(x,h*1.02)],.005),GOLD,e);cut(crescent(x,h*1.045,.024),GOLD,e);cut(U([rect(x-w/2,h*k,x+w/2,h*k+.018) for k in(.2,.4,.56)]),'#C9A35A',e,-.012);cut(U([arch(w*.3,w*.7,x,h*k) for k in(.27,.46,.67)]),AM,e,-.012)
e=stand(4,0,.28);minaret(e,-.93,1.62);minaret(e,.93,1.62);minaret(e,-.50,1.78,.12);minaret(e,.55,1.66,.11)
e=stand(4,0,.46);cut(rect(-.36,0,.36,.98),STN,e);cut(U([rect(-.40,.95,.40,1.0)]),'#C9A35A',e,-.014);D4=dome(0,.99,.62,.56);cut(D4,'#1E8A52',e,.0);cut(U([cap([(x*.27,1.0),(x*.31,1.18),(x*.16,1.40),(0,1.54)],.006) for x in(-1,-.5,.5,1)]+[cap([(0,1.0),(0,1.54)],.006)]).intersection(D4),'#15693D',e,-.010);cut(U([cap([(0,1.54),(0,1.64)],.007),disc(0,1.59,.018)]),GOLD,e);cut(crescent(0,1.69,.045),GOLD,e);cut(U([arch(.09,.17,x,.74) for x in(-.24,-.08,.08,.24)]),AM,e,-.012)
def arcade(d,h,n,w,cc,mm,z=0,sm=1):
    e=stand(4,0,d);q=w/n;H_=[arch(q*.72,h*.72,-w/2+q*(i+.5)) for i in range(n)];cut(rect(-w/2,0,w/2,h).difference(U(H_)),cc,e);cut(U(H_).buffer(.004),mm,e,.07);cut(U([a.buffer(.014) for a in H_]).difference(U(H_)).intersection(rect(-9,0,9,9)),'#B5553A',e,-.012);cut(U([rect(-w/2-.02,h-.01,w/2+.02,h+.03)]+[AF.translate(star(0,0,.03,4,.5),-w/2+w*(i+.5)/(3*n),h+.045) for i in range(3*n)]),'#C9A35A',e,-.014);cut(MultiPolygon([star8(-w/2+q*i,h*.87,.026) for i in range(1,n)]),'#1E8A52',e,-.012);tab(e,-w/2,w/2,cc);return e
arcade(.66,.72,7,1.74,'#E6D3A8',AM);AR=arcade(.98,.50,9,2.10,STN,AM);P4=[lamp((x,-.16,.22),(1,.66,.28),AR,.08) for x in(-.6,.6)]
def palm(s,x,d,h): 
    e=stand(s,x,d);SWAY[id(e)]=.045;cut(blob([(-.028,0),(-.018,h*.5),(-.014,h),(.014,h),(.02,h*.5),(.03,0)]),'#8A5A34',e,.0);tab(e,-.05,.05,'#8A5A34')
    for i,a in enumerate((-20,15,50,90,130,165,200)): L=.30;cut(AF.translate(AF.rotate(blob([(0,0),(L*.35,.055),(L*.8,.03),(L*1.05,-.06),(L*.75,-.005),(L*.35,.005)]) if a<90 else blob([(0,0),(L*.35,-.055),(L*.8,-.03),(L*1.05,.06),(L*.75,.005),(L*.35,-.005)]),a,(0,0)),0,h),'#2C8A56' if i%2 else '#1F6B45',e,-.01-.006*i)
palm(4,-.90,1.42,.74);palm(4,.90,1.42,.82)
f4=onfloor(4);cut(MultiPolygon([star8(x,z,.10).difference(star8(x,z,.082)) for x in np.linspace(-.92,.92,7) for z in np.linspace(1.2,2.75,6)]),'#A88F5E',f4);
# ================================================================ scene 5 : the same street, answered
w5=onwall(5);rim(w5);SU=empty(w5,0,-.03,1.2);SUR=empty(SU,0,.008,0);cut(U([Polygon([(0,0),(cos(a-.075)*1.9,sin(a-.075)*1.9),(cos(a+.075)*1.9,sin(a+.075)*1.9)]) for a in np.linspace(0,2*pi,21)[:-1]]).intersection(disc(0,0,1.02)),'#F8B983',SUR);SUM=mat('#FFD45E',.35,own=True);cut(disc(0,0,.40),SUM,SU,-.02);cut(disc(0,0,.47).difference(disc(0,0,.42)),'#FBE3A6',SU,-.012)
[cut(cloud(x,z,s),cc,empty(w5,0,y,0)) for x,z,s,y,cc in((-.72,2.16,1.4,-.12,'#FCE6D2'),(.74,1.92,1.3,-.2,'#FFF1E2'))]
OPN=mat('#FFE0A0',.15,own=True);city(5,['#D98E6B','#E3A97F','#C97F66','#E9B98C','#D58F6C','#E6AF86','#CF8769'],.22,OPN,3,.85);city(5,['#F0C79A','#E8AE86','#F3D3A8','#EBB98E','#F0C79A','#E8B189','#F2CFA4'],.50,OPN,17,.52)
H5,M5,PL5,PO5=bighouse(5,.86,'#F4DDB4','#C8573A',0)
f5=onfloor(5);cut(rect(-.17,0,.17,H-.08),'#E8CFA0',f5);[cut(blob([(x-.13,z-.05),(x-.02,z-.08),(x+.13,z-.04),(x+.11,z+.05),(x-.05,z+.07)]),'#F6E8CB',f5,.012) for x,z in[(-.02,1.1),(.03,1.32),(-.03,1.54),(.02,1.77),(-.02,2.0),(.03,2.24)]]
E5=stand(5,.10,1.42);A5=man(E5,.90);tab(E5,-.2,.25,CREAM);E5b=stand(5,-.63,1.36);A5b=boy(E5b,.94);E5c=stand(5,.68,1.30);A5c=mother(E5c,.88)
FW=[]
for i in range(26):
    x=-1.02+2.04*rnd(i*3+1);d=1.05+1.35*rnd(i*5+2)
    if abs(x)<.80 and d<1.75: x=(1 if x>0 else -1)*(.86+.18*rnd(i))
    if abs(x)<.2: x+=.3
    e=stand(5,x,d);SWAY[id(e)]=.10;s=.62+.5*rnd(i+8);g=flower(e,0,.22*s*1.0,s*1.05,['#F7F0E2','#E8605A','#F4A3A8','#FFFFFF'][i%4]);FW.append((e,rnd(i+77)))
CB=['#FFD36A','#FF6F91','#4FD8C4','#FFFFFF','#FF9A3C','#7FB0FF'];BUR=[]   # time, place, how many, strength
for j,(T0,o,n,v,s_) in enumerate([(8.32,(-.25,-1.25,.25),16,.9,1),(13.95,(0,-1.25,.8),16,1.15,2),(17.75,(0,-1.2,.95),14,1.15,3),(19.65,(0,-1.1,.95),14,1.15,3),(22.05,(0,-1.0,.95),14,1.15,3),(23.4,(0,-.9,.95),14,1.15,3),(25.85,(0,-.9,.95),22,1.35,3)]):
    BUR.append((T0,o,v,s_,[(cut(AF.scale(star(0,0,.030+.018*rnd(i+j*31),4 if i%2 else 5,.42),1,1),mat((['#FFD36A','#FFFFFF','#FFE9B0'] if s_==3 else CB)[(i+j)%(3 if s_==3 else 6)],.35),None),rnd(i*3+j*17),rnd(i*5+j*11+2),rnd(i*7+j)) for i in range(n)]))
PET=[(cut(AF.scale(disc(0,0,.030),.62,1),mat(['#FF8FA8','#FFFFFF','#FFD36A','#FF6F91'][i%4],.15),None),rnd(i*3+5),rnd(i*7+1),rnd(i*11+3)) for i in range(46)]
DV=[]
for i in range(9): g=empty();cut(blob([(-.10,0),(-.03,.028),(.05,.022),(.09,.045),(.115,.03),(.09,.012),(.05,-.02),(-.03,-.025)]),'#FFFDF6',g);w_=[];[w_.append((lambda q:(cut(blob([(-.03,0),(-.05,.10),(-.02,.17),(.02,.10),(.035,0)]),'#FFFDF6',q),q)[1])(empty(g,0,.008*k,.01))) for k in(-1,1)];DV.append((g,w_))
# ---------------------------------------------------------------- camera, light
CD=bpy.data.cameras.new('c');CAM=link(bpy.data.objects.new('c',CD));S.camera=CAM;CD.sensor_fit='VERTICAL';CD.sensor_height=36
def cam(p,e,lens=50): p=Vector(p);CAM.location=p;CAM.rotation_euler=(Vector(e)-p).to_track_quat('-Z','Y').to_euler();CD.lens=lens
def area(loc,to,size): l=bpy.data.lights.new('a','AREA');l.size=size;o=link(bpy.data.objects.new('a',l));o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return l
KEY=area((-2.6,-3.6,4.6),(0,-.6,.7),1.1);FIL=area((3.4,-4.4,2.4),(0,-.5,1),2.4)
def tree(o): return [o]+[p for q in o.children for p in tree(q)]
ALL=[[] for _ in range(6)]
for s in range(6): ALL[s]=[q for (k,_,_,e) in EL if k==s for q in tree(e)]
DEC=[[q for e in WD_[s]+FD_[s] for q in tree(e)] for s in range(6)];PG=[[q for q in e.children if q.type=='MESH'] for e in SH]
nW=[sum(len(tree(e)) for e in WD_[s]) for s in range(6)]
def topz(o): return max((o.matrix_world@Vector(q)).z for q in o.bound_box)
bpy.context.view_layer.update()
ETOP={id(e):max(topz(q) for q in tree(e) if q.type=='MESH')-e.matrix_world.translation.z+.12 for _,_,_,e in EL}
DTOP=[[(q,topz(q)) for q in DEC[s][:nW[s]] if q.type=='MESH'] for s in range(6)]
def behind(s,al,cp):
    """while a page is turning, whatever the page still covers stays out of the picture (its thick parts would poke through the paper)"""
    a=al[s];ey,ez=-H*sin(a),H*cos(a);k=(ez-cp.z)/(ey-cp.y);see=lambda y:ez+k*(y-ey)
    for z,x,d,e in EL:
        if z==s and d*cos(a)+ETOP[id(e)]<see(-d*sin(a))-.04: vis(tree(e),False)
    for q,z in DTOP[s]:
        if z<see(0)-.04: q.hide_render=True
def dressing(e): return [q for q in tree(e)]
def vis(L,v):
    for q in L:
        if q.hide_render==v: q.hide_render=not v
def ang(k,t):
    u=pr(t,TURN[k],TURN[k]+TD) if k<6 else 0;q=u*u*(3-2*u)
    a=q*pi/2
    s=t-TURN[k]-TD if k<6 else -1
    return a-(.028*math.exp(-s*7)*abs(sin(s*13)) if s>0 else 0)
WC=lambda s,d,x,z,y=0:Vector((x,-d+y,z))
def arc(a,b,u,h): p=a.lerp(b,u);p.z+=h*4*u*(1-u);return p
def scene(t):
    al=[ang(k,t) for k in range(7)]
    for k,e in enumerate(SH): e.rotation_euler=(al[k],0,0)
    live=[t<(TURN[s+1]+TD*.97 if s<5 else 99) and t>TURN[s] for s in range(6)]
    for k,e in enumerate(SH): vis(PG[k],(k<6 and live[k]) or (k>0 and live[k-1]))
    for s in range(6): sh=live[s] and not(s<5 and al[s+1]>1.31);vis(ALL[s],sh);vis(DEC[s][:nW[s]],sh);vis(DEC[s][nW[s]:],live[s])
    for s,x,d,e in EL:
        if not live[s]: continue
        a=al[s];b=al[s+1] if s<5 else 0
        w=SWAY.get(id(e),.006)*sin(t*2.6+x*4+d*3)
        if b>1e-3: e.location=(x,-d,0);e.rotation_euler=(b,0,0);e.scale=(1,1,1)
        else:
            T0=TURN[s]+.34+.13*(1.02 if s==3 and d<1.02 else d)+.05*abs(x);g=mix(.42,1,back(pr(t,T0,T0+.52),2.6)) if s else mix(.8,1,back(pr(t,.0,.5),2.6));e.location=(x,-d*sin(a),d*cos(a));e.rotation_euler=(0,w,0);e.scale=(1+.30*(1-g),1,g)
    up=lambda s:live[s] and al[s]>1.2 and (s==5 or al[s+1]<.25)
    k=max(s for s in range(6) if t>=TURN[s]);u=pr(t,TURN[k],TURN[k]+TD);night=[1,1,1,1,1,0];n=mix(night[max(k-1,0)],night[k],io(u))
    # ---- light
    warm=(1,.80,.60);KC=[(1,.93,.86),(1,.88,.76),(1,.95,.88),(1,.90,.86),(1,.93,.86),(1,.90,.76)];KE=[150,150,165,140,165,200];p=max(k-1,0);KEY.color=[mix(a,b,io(u)) for a,b in zip(KC[p],KC[k])];KEY.energy=mix(KE[p],KE[k],io(u));FIL.color=(mix(1,.72,n),mix(.80,.76,n),mix(.68,1,n));FIL.energy=mix(74,62,n);BG.inputs[0].default_value=(mix(1,.66,n),mix(.86,.70,n),mix(.78,1,n),1);BG.inputs[1].default_value=mix(.62,.50,n)
    glow(BD,mix(.55,.12,n));BD_=0;vis(tree(ENDP),t<TURN[0]+TD)
    fl=lambda q:1+.05*sin(t*7+q)+.04*sin(t*11.3+q*2)
    for i,(o,x,z,ar) in enumerate(TWK): big=ar>.004;q=1 if big else .75+.55*max(0,sin(t*3.2+i*2.4));o.scale=(q,1,q);o.rotation_euler=(0,(.10*sin(t*1.8) if big else t*.9*(1 if i%2 else -1)),0)
    for i,(o,x,z,ar) in enumerate(CLS): o.location.x=x+.075*sin(t*.9+i*1.9);o.location.z=z+.028*sin(t*1.7+i);q=1+.03*sin(t*2.1+i);o.scale=(q,1,2-q)
    # ---- scene 0
    br=.026*sin(t*3.1)
    def rock(A,k=1.): A[0].parent.rotation_euler=(0,.028*k*sin(t*2.7),0)
    def pray(A,v=0.,w=0): v=min(v,.09);w=min(w,.45);rock(A);A[0].rotation_euler=(0,v+br*2.2+w,0);A[1].rotation_euler=(0,v+br*1.7,0);A[2].rotation_euler=(0,.10+br+w*.3,0)
    if live[0]:
        on=.55+.45*eo(pr(t,0,.9));glow(M0,1.25*on*fl(0));PL0.energy=2.6*on*fl(0);PO0.energy=1.5*on;v=back(pr(t,.15,.95),1.5);glow(DIM,1.15*eo(pr(t,1.4,2.2))*fl(3));pray(A0,mix(-.95,.04,v)+.03*back(pr(t,3.9,4.4)),.5*io(pr(t,3.0,3.8)));q=io(pr(t,2.9,3.9))
        for g,s in C0: g.location.x=s*(.05*sin(t*.5)+.42*q)
        for o in RY: o.scale=(1,1,1);o.hide_render=q<.02
        ray.location.z=1.4*(1-q)*0;glow(RAY,1.0*q)
        for i,o in enumerate(RY): v=eo(pr(t,2.95+.07*abs(i-2),3.7+.07*abs(i-2)))*(1-io(pr(t,4.22,4.62)));o.scale=(1,1,max(v,.001));o.location.z=2.9*(1-v);o.hide_render=v<.01 or not up(0)
    ra=up(0)
    for i,o in enumerate(RN):
        o.hide_render=not ra
        if ra: v=((rnd(i+3)+t*(1.35+.6*rnd(i+8)))%1);o.location=(-1.1+2.2*rnd(i*2+1)-.12*v,-.35-1.9*rnd(i*7+5),2.75*(1-v)-.02);z=max(1-pr(t,4.3,4.64),.01) if t<9 else 1;o.scale=(z,1,z if (1-v)*2.75>.03 else .01)
    for i,o in enumerate(ST0):
        e=o.parent;v=pr(t,3.15+.05*i,4.5+.05*i);a=live[0] and 0<v<1 and al[1]<.05;o.hide_render=not a
        if a: e.location=((rnd(i+40)-.5)*mix(.9,.45,v),-1.0-.12*rnd(i),mix(2.6,.75,v));z=min(1,v*6,(1-v)*6);e.scale=(z,1,z);e.rotation_euler=(0,t*1.5+i,0)
    # ---- scene 1
    q1=pr(t,6.35,7.55);lit=eo(pr(t,8.0,8.45));vf=live[1] and 7.15<t<8.3;FL.hide_render=not vf
    if live[1]:
        mv=io(pr(t,6.5,7.6));L1g.location=(-.33-.115*mv,-.10,.30+.0*mv);A1[0].rotation_euler=(0,-.80-.10*mv+br,0);A1[1].rotation_euler=(0,-.62+br,0);A1[2].rotation_euler=(0,-.04-.10*mv,0);h=A1b[0];h.rotation_euler=(0,.0-.05*mv+br,0);A1b[1].rotation_euler=(0,.06-.12*lit,0);bo=.05*math.exp(-((t-8.35)/.16)**2);L2g.location=(.245,-.09,.02+.03*lit+bo)
        hp=.13*abs(sin((t-8.3)*7.5))*math.exp(-(t-8.3)*1.6) if t>8.3 else 0;A1b[0].parent.location.z=hp;L2g.location.z+=hp;rock(A1);A1b[0].parent.rotation_euler=(0,.03*sin(t*3.3+1),0)
        glow(L1m,2.0*fl(1));P1.energy=1.9*fl(1);glow(L2m,2.0*lit*fl(4));P2.energy=1.9*lit*fl(4)
        for i,(g,m) in enumerate(HNG): g.rotation_euler=(0,.13*sin(t*2.4+i*2),0);v=eo(pr(t,8.45+.12*i,8.8+.12*i));glow(m,1.6*v*fl(i))
        if vf: a=L1g.matrix_world.translation if 0 else Vector((.36-.445,-1.22,.40));b=Vector((-.50+.245,-1.22,.14));v=io(pr(t,7.2,8.1));FL.location=arc(a+Vector((0,-.03,0)),b+Vector((0,-.03,0)),v,.22);z=min(1,pr(t,7.15,7.35)*1.0);FL.scale=(1.3*z,1,1.3*z*(1+.1*sin(t*20)))
    # ---- scene 2
    if live[2]:
        glow(PS,.35+.2*sin(t*3));PH2.energy=1.3;PB.location.x=.0;rg=math.exp(-((t-10.0)/.28)**2)+math.exp(-((t-11.6)/.25)**2);PH.rotation_euler=(al[3],.055*rg*sin(t*46),0);PH.location.z+=.07*rg*abs(sin(t*14))
        for i,(x,d,h,m) in enumerate(HS): T0=10.72+.17*i;glow(m,1.35*eo(pr(t,T0,T0+.25))*fl(i));H2[i].scale=(lambda q:(1-.6*q,1,1+q))(.16*sin((t-T0)*16)*math.exp(-(t-T0)*5) if T0<t<T0+1.4 else 0) if t>T0 else H2[i].scale
        for q,(e,a) in enumerate((W2A,W2B)):
            v=back(pr(t,12.75+.15*q,13.3+.15*q))
            if q: pray(a,mix(-.85,0,v))
            else: a[0].rotation_euler=(0,mix(-.0,.95,v)+br*2,0)
    for i,g in enumerate(EV):
        T0=9.80+.165*i;v=pr(t,T0,T0+.95);a=live[2] and 0<v<1;[setattr(q,'hide_render',not a) for q in g.children]
        if a: x,d,h,_=HS[i%len(HS)];q=io(v)*.5+v*.5;g.location=arc(Vector((0,-1.22,.72)),Vector((x,-d-.12,h*.72)),q,.55+.1*rnd(i));z=1.55*min(1,v*7)*(1-.5*q);g.scale=(z,1,z);g.rotation_euler=(.25*sin(v*9),(.5 if x>0 else -.5)*(1-v)-.1,0)
    for i,o in enumerate(SR):
        x,d,h,_=HS[i%len(HS)];T0=13.65+.055*i;v=pr(t,T0,T0+.85);a=live[2] and 0<v<1 and al[3]<.3;o.hide_render=not a;e=o.parent
        if a: e.location=arc(Vector((x,-d-.12,h)),Vector((0,-1.22,.62)),io(v),.5);z=min(1,v*6,(1-v)*5);e.scale=(z,1,z);e.rotation_euler=(0,t*3+i,0)
    # ---- scene 3
    hd=al[3];hd2=al[4];g3=live[3]
    if g3:
        for i,(e,dr) in enumerate(GT):
            v=back(pr(t,OPEN[i],OPEN[i]+1.0),.9)*(1-hd2/(pi/2))
            for g,s in dr: g.rotation_euler=(0,0,s*v*1.42)
        o=[eo(pr(t,x,x+1)) for x in OPEN];pray(A3,mix(-.95,-.02,back(pr(t,15.5,16.4),1.5))+.04*sum(o)+sum(.16*math.exp(-((t-x-.28)/.22)**2) for x in OPEN),.12*sum(o));wm=eo(pr(t,25.7,27));f=(1-pr(t,TURN[4],TURN[4]+.4));glow(SK,(.3+.9*wm)*f);glow(SK2,(.10+.75*wm)*f);GL.energy=(.6+2.4*sum(o)/5)*f*(1 if hd>1.2 else 0);GL2.energy=2.2*wm*f
        for i,(m,l) in enumerate(FL3): glow(m,1.9*fl(i*3));l.energy=1.4*fl(i*3)
    else: GL.energy=GL2.energy=0
    # ---- scene 4
    if live[4]:
        v=eo(pr(t,28.3,29.6));w=io(pr(t,31.9,33.2));glow(AM,(1.05*v+.5*w)*fl(2));[setattr(l,'energy',(1.8*v+1.2*w)) for l in P4]
    # ---- scene 5
    if live[5]:
        v=back(pr(t,33.9,35.6),.8);SU.location.z=mix(.55,1.62,v);SUR.rotation_euler=(0,t*.45,0);SU.scale=(lambda q:(q,1,q))(1+.025*sin(t*5));glow(M5,.25);PL5.energy=.5;PO5.energy=0;glow(OPN,.18);a=io(pr(t,34.9,35.7));pray(A5,.16*a,.6*a);j=abs(sin((t-34.7)*5.2))*io(pr(t,34.6,35.0));A5b[0].parent.location.z=.15*j;A5b[0].rotation_euler=(0,-1.0*a+.25*sin(t*10.4)*a,0);A5c.rotation_euler=(0,1.0*a+.15*sin(t*5)*a,0);A5c.parent.rotation_euler=(0,.03*sin(t*3),0)
        for e,q in FW: v=back(pr(t,34.95+.9*q,35.45+.9*q),2.4);z=max(v,.001);e.scale=(z,1,z)
    for T0,o,vv,s_,L in BUR:
        u=t-T0;on=live[s_] and 0<u<1.5
        for b,a1,a2,a3 in L:
            b.hide_render=not on
            if on: an=-.25+pi*1.5*a1-.25*pi+.25;sp=vv*(.55+.75*a2);e_=(1-math.exp(-3*u))/3;b.location=(o[0]+cos(an)*sp*e_*2.6,o[1]-.25*a3-.3*e_,o[2]+sin(an)*sp*e_*2.6-.55*u*u);z=min(1,u*9)*cl((1.5-u)*2.5)*1.35;b.scale=(z*max(.15,abs(cos(u*7+a3*6))),1,z);b.rotation_euler=(0,u*(3+4*a3),0)
    for i,(b,a1,a2,a3) in enumerate(PET):
        on=live[5] and t>34.5+a3*.7;b.hide_render=not on
        if on: v=((t-34.5-a3*.7)*(.26+.12*a2)+0)%1;b.location=(-1.2+2.4*a1+.12*sin(t*2+i),-.5-1.8*a2,2.9*(1-v)+.02);b.scale=(1.2*max(.2,abs(cos(t*3+i))),1,1.2);b.rotation_euler=(0,t*2+i,0)
    for i,(g,w_) in enumerate(DV):
        if i>=3 and live[4]:
            v=pr(t,28.75+.16*i,31.3+.16*i);a=0<v<1;[setattr(q,'hide_render',not a) for q in tree(g)]
            if a: g.location=(mix(1.45,-1.5,v),-1.15-.07*i,.95+.13*(i%4)+.55*sin(v*pi)*(.6+.1*i));g.scale=(.95,.95,.95);[setattr(q,'rotation_euler',(s*(.55+.75*sin(t*15+i)),0,0)) for q,s in zip(w_,(1,-1))]
            continue
        j=i;i=i%3 if i<3 else i
        v=pr(t,35.5+.20*i,38.4+.20*i);a=live[5] and v>0;[setattr(q,'hide_render',not a) for q in tree(g)]
        if a: g.location=(mix(1.35,-.95+.24*i,eo(v)),-1.0-.06*i,mix(.8+.08*i,1.18+.05*(i*5%9),eo(v))+.04*sin(t*3+i));g.scale=(1.15,1.15,1.15);[setattr(q,'rotation_euler',(s*(.55+.75*sin(t*13+i)),0,0)) for q,s in zip(w_,(1,-1))]
    # ---- camera: every scene starts and ends near the same place so the page can turn
    B=(Vector((0,-8.2,2.75)),Vector((0,-.62,1.16)))
    KF=[(-1,(-1.9,-7.6,2.9),(0,-.62,1.05)),(.9,(-1.0,-6.6,2.2),(0,-.7,1.12)),(3.0,(.9,-5.1,1.55),(.02,-.8,1.10)),(4.2,(.5,-6.5,1.9),(0,-.62,1.32)),(5.3,(-1.3,-8.3,2.8),(0,-.62,1.14)),(8.2,(1.0,-5.9,1.8),(-.04,-.9,1.02)),(9.1,(1.3,-7.0,2.3),(0,-.7,1.1)),(10.0,(1.5,-8.3,3.0),(0,-.62,1.12)),(12.3,(-.9,-7.4,2.3),(0,-.7,1.10)),(14.6,(.7,-7.5,2.0),(0,-.7,1.12)),(15.9,(1.6,-8.2,2.8),(0,-.62,1.12)),(19.4,(-.9,-7.2,2.2),(0,-.65,1.06)),(23.0,(.95,-6.6,2.0),(0,-.7,1.05)),(27.0,(-.25,-5.9,1.8),(0,-.7,1.08)),(28.6,(-1.5,-8.4,2.6),(0,-.62,1.14)),(31.0,(1.1,-7.2,1.5),(0,-.62,1.18)),(33.0,(.3,-6.4,1.4),(0,-.62,1.22)),(34.3,(1.5,-8.2,2.9),(0,-.62,1.12)),(36.3,(-.8,-7.5,2.2),(0,-.7,1.12)),(38.6,(.5,-6.9,1.9),(0,-.75,1.14))]
    for a,b in zip(KF,KF[1:]):
        if a[0]<=t<b[0]: u=io((t-a[0])/(b[0]-a[0]));p=Vector(a[1]).lerp(Vector(b[1]),u);e=Vector(a[2]).lerp(Vector(b[2]),u)
    cam(p+Vector((.05*sin(t*.55),0,.02*sin(t*.8))),e,LENS*(1+sum(.045*min(1,(t-x)/.09)*math.exp(-(t-x-.09)*4.5) for x in HIT if x<t<x+1.5)))
    for s in range(6):
        if live[s] and .0<=al[s]<1.45: behind(s,al,CAM.location)
LENS=66;HIT=[.46,2.68,3.96,8.2,9.72,13.34,14.74,17.7,19.6,22.0,23.35,25.8,28.54,32.9,35.2,37.32]
def frames(): return list(range(FR))
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);m=sys.argv[2]
    if m.startswith('t='): F=[round(float(x)*30) for x in m[2:].split(',')]
    else: k,n=map(int,m[5:].split(','));F=frames()[k::n]
    for f in F:
        p=f'{O}/{f:04d}.exr'
        if os.path.exists(p): continue
        t0=time.time();scene(f/30);t1=time.time();r.filepath=p[:-4]+f'.{os.getpid()}.exr';c.seed=f;bpy.ops.render.render(write_still=True);os.replace(r.filepath,p);print('F',f,round(t1-t0,2),round(time.time()-t0,2),flush=True)
