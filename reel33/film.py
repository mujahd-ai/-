# reel33: five golden rings, one for each phrase, around a dark cracked sphere; thirty moons for the month
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from timing import *
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon,box as sbox
from shapely.ops import unary_union
from mathutils import Matrix,Quaternion,Euler
S.cycles.glossy_bounces=3;S.cycles.max_bounces=4
NT=lambda m:(m.node_tree.nodes,m.node_tree.links.new)
def light(kind,at,to,col,size=.3):
    l=bpy.data.lights.new('l',kind);l.color=col;l.energy=0
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=link(bpy.data.objects.new('l',l));o.location=at
    if to is not None: o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return o
# ---- arabic lettering (harfbuzz outlines, shapely joins) bent round a ring
FP=D+'/fonts/amiri.ttf';_FT=TTFont(FP);_GS=_FT.getGlyphSet();_GO=_FT.getGlyphOrder();_HF=hb.Font(hb.Face(hb.Blob.from_file_path(FP)));UPM=_FT['head'].unitsPerEm
def outline(txt):
    b=hb.Buffer();b.add_str(txt);b.guess_segment_properties();hb.shape(_HF,b);x=0;Ps=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        pen=DecomposingRecordingPen(_GS);_GS[_GO[i.codepoint]].draw(pen);R=[];c=[]
        for op,a in pen.value:
            if op=='moveTo': c=[a[0]]
            elif op=='lineTo': c.append(a[0])
            elif op=='qCurveTo':
                a=list(a);off=a[:-1];e=a[-1];p0=c[-1]
                for k,q in enumerate(off):
                    p2=e if k==len(off)-1 else ((q[0]+off[k+1][0])/2,(q[1]+off[k+1][1])/2)
                    for u in(.25,.5,.75,1.): c.append(tuple((1-u)**2*p0[d]+2*u*(1-u)*q[d]+u*u*p2[d] for d in(0,1)))
                    p0=p2
            elif op=='curveTo':
                p0=c[-1]
                for u in np.linspace(.166,1,6): c.append(tuple((1-u)**3*p0[d]+3*u*(1-u)**2*a[0][d]+3*u*u*(1-u)*a[1][d]+u**3*a[2][d] for d in(0,1)))
            elif op in('closePath','endPath') and len(c)>2: R.append(c)
        ar=lambda c:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))
        if R:
            sg=ar(max(R,key=lambda c:abs(ar(c))))>0;pl=lambda c:Polygon([((X+x+p.x_offset)/UPM,(Y+p.y_offset)/UPM) for X,Y in c]).buffer(0);g=unary_union([pl(c) for c in R if(ar(c)>0)==sg]);ho=[pl(c) for c in R if(ar(c)>0)!=sg]
            if ho: g=g.difference(unary_union(ho))
            Ps.append(g)
        x+=p.x_advance
    return unary_union([q.buffer(.002) for q in Ps]),x/UPM
def bent(G_,s,dx,dz,R,h,m,off=0.):
    """letters raised h from a cylinder of radius R, facing -y at angle 0"""
    c=bpy.data.curves.new('t','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=h/2;c.bevel_depth=.0035;c.bevel_resolution=0;x0,_,x1,_=G_.bounds;n=max(1,int((x1-x0)*s/.07)+1)
    for k in range(n):
        g=G_.intersection(sbox(x0+(x1-x0)*k/n,-9,x0+(x1-x0)*(k+1)/n,9))
        for P in getattr(g,'geoms',[g]):
            if P.geom_type!='Polygon' or P.area<1e-5: continue
            for r in [P.exterior]+list(P.interiors):
                q=list(r.simplify(.003).coords)[:-1]
                if len(q)<3: continue
                sp=c.splines.new('POLY');sp.points.add(len(q)-1)
                for a,(X,Y) in zip(sp.points,q): a.co=(X*s+dx,Y*s+dz,0,1)
                sp.use_cyclic_u=True
    o=link(bpy.data.objects.new('t',c));bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);N=len(me.vertices);V=np.zeros(N*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);at=me.attributes.new('u','FLOAT','POINT');at.data.foreach_set('value',V[:,0].astype('f'));r=R+h/2+V[:,2];f=V[:,0]/R+off
    me.vertices.foreach_set('co',np.stack([r*np.sin(f),-r*np.cos(f),V[:,1]],1).ravel());me.update();me.materials.clear();me.materials.append(m);return link(bpy.data.objects.new('t',me))
# ---- materials
def gold(c1='#DB9A3A',c2='#EEB652',r=(.18,.27)):
    m=mat(c1,.25,1.,0,1);m=m.copy();n,L=NT(m);p=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(5,5,260);z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.5;z.inputs['Detail'].default_value=3;L(tc.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],z.inputs['Vector']);x=n.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*lin(c1),1);x.inputs[7].default_value=(*lin(c2),1);L(z.outputs[0],x.inputs[0]);L(x.outputs[2],p.inputs['Base Color']);q=n.new('ShaderNodeMapRange');q.inputs[1].default_value=.3;q.inputs[2].default_value=.7;q.inputs[3].default_value=r[0];q.inputs[4].default_value=r[1];L(z.outputs[0],q.inputs[0]);L(q.outputs[0],p.inputs['Roughness']);return m
GOLD=gold();ENAM=mat('#04211F',.16,.0,0,1,0,.6);OBS=mat('#0B0B10',.20,0,.35,7,0,.5)
def letter():
    """gold letters that light from right to left as they are said: edge = how far, soft, power"""
    m=mat('#E0A445',.22,1.,0,1).copy();n,L=NT(m);p=n['Principled BSDF'];a=n.new('ShaderNodeAttribute');a.attribute_name='u';r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';L(a.outputs['Fac'],r.inputs[0]);r.inputs[1].default_value=8;r.inputs[2].default_value=9;k=n.new('ShaderNodeMath');k.operation='MULTIPLY';L(r.outputs[0],k.inputs[0]);k.inputs[1].default_value=3;j=n.new('ShaderNodeMath');j.operation='ADD';L(k.outputs[0],j.inputs[0]);j.inputs[1].default_value=.05;p.inputs['Emission Color'].default_value=(*lin('#FFC566'),1);L(j.outputs[0],p.inputs['Emission Strength']);m.cycles.emission_sampling='NONE'
    def f(edge,pw,base=.05,soft=.12): r.inputs[1].default_value=edge;r.inputs[2].default_value=edge+soft;k.inputs[1].default_value=pw;j.inputs[1].default_value=base
    return m,f
# ---- the rings
PH=['لا إله إلا الله والله أكبر','لا إله إلا الله وحده','لا إله إلا الله لا شريك له','لا إله إلا الله له الملك وله الحمد','لا إله إلا الله ولا حول ولا قوة إلا بالله']
WT=[[13.12,13.90,14.30,14.60,14.94,15.24,15.66],[15.72,16.26,16.62,16.86,17.30,17.95],[18.04,18.28,18.66,18.94,19.24,19.38,19.82,20.0],[20.02,20.52,20.86,21.10,21.34,21.66,22.04,22.32,23.1],[23.16,23.36,23.74,24.02,24.30,24.48,24.76,24.96,25.36,25.64,25.94]]
RR=[1.02,1.18,1.34,1.50,1.66];HH=.175;GAP=.44
class Ring:
    def __init__(s,k):
        R=s.R=RR[k];s.g=Grp();h=HH;q=.035;prof=[(R-.045,-h),(R+.012,-h),(R+.012,-h+q),(R-.012,-h+q+.008),(R-.012,h-q-.008),(R+.012,h-q),(R+.012,h),(R-.045,h),(R-.045,-h)];n=160;a=np.arange(n)/n*TAU;V=[(r*cos(x),r*sin(x),z) for r,z in prof for x in a];F=[];M=[]
        for i in range(len(prof)-1):
            for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));M.append(1 if i==3 else 0)
        o=mesh(V,F,[GOLD,ENAM],True,mi=M);e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=.5;s.g.add(o)
        s.m,s.f=letter();W_=[outline(w) for w in PH[k].split(' ')];sp=.20;tot=sum(a for _,a in W_)+sp*(len(W_)-1);lo=min(w[0].bounds[1] for w in W_);hi=max(w[0].bounds[3] for w in W_);sz=min(.262/(hi-lo),2*R*1.18/tot);s.w=tot*sz;x=s.w/2;z0=-(hi+lo)/2*sz;s.U=[x]
        for G_,a in W_:
            x-=a*sz
            for off in(0,pi): s.g.add(bent(G_,sz,x,z0,R-.012,.022,s.m,off))
            x-=sp*sz;s.U.append(x+sp*sz/2)
        s.half=s.w/2/R;T_=WT[k];s.T=T_;print('ring',k,round(sz,3),round(math.degrees(s.half)))
        # eight pointed studs between the two copies of the text
        for sd in(pi/2,-pi/2):
            for d in(-.13,0,.13):
                r_=.058 if d==0 else .032;P=[(r_*(1 if j%2==0 else .62)*cos(j*pi/8),r_*(1 if j%2==0 else .62)*sin(j*pi/8)) for j in range(16)];o=prism(P,-R-.012,-R+.02,GOLD,.006);o.rotation_euler=(0,0,sd+d/R*1.1);s.g.add(o)
        # pivots
        for sd in(0,pi): o=ball(.045,GOLD,(0,0,0),16);o.location=((R+.02)*cos(sd),(R+.02)*sin(sd),0);s.g.add(o)
    def edge(s,t): return float(np.interp(t,s.T,s.U+[s.U[-1]]*(len(s.T)-len(s.U)))) if t>s.T[0] else 9
    def rot(s,q): s.g.o.rotation_mode='QUATERNION';s.g.o.rotation_quaternion=q
RG=[Ring(k) for k in range(5)]
AX=[Vector((cos(a),sin(a),b)).normalized() for a,b in((.3,.1),(1.5,.25),(2.5,-.2),(4.0,.3),(5.3,-.1))]
# ---- the dark sphere: glowing heart under a shell of cracked black glass
CR=.60;COREM=lamp('#FFB347','#FFB347');COREM.cycles.emission_sampling='NONE';CORE=ball(CR*.90,COREM,(0,0,0),40)
def shell():
    import bmesh
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=5,radius=1);b.verts.ensure_lookup_table();V=np.array([v.co for v in b.verts]);F=[[v.index for v in f.verts] for f in b.faces];b.free();rng=np.random.default_rng(5);n=58;S_=np.stack([(lambda z,a:(math.sqrt(1-z*z)*cos(a),math.sqrt(1-z*z)*sin(a),z))(1-2*(i+.5)/n,i*2.39996) for i in range(n)])+rng.normal(0,.13,(n,3));S_/=np.linalg.norm(S_,axis=1)[:,None]
    N3=np.stack([np.sin(V@np.array(a)*9) for a in((1,.4,.2),(.2,1,.5),(.5,.1,1))],1);C=V[F].mean(1)+.035*N3[F].mean(1);own=(C@S_.T).argmax(1);o=[]
    for k in range(n):
        f=[F[i] for i in np.where(own==k)[0]];u=sorted({v for q in f for v in q});ix_={v:i for i,v in enumerate(u)};c=S_[k];P=V[u];P=P+(c-P)*.055;P/=np.linalg.norm(P,axis=1)[:,None];E={}
        for q in f:
            for a,b_ in zip(q,q[1:]+q[:1]): E[(a,b_)]=1
        bd=[e for e in E if (e[1],e[0]) not in E];m=len(u);r=1+.03*math.sin(k*3.7);VV=[tuple(p*CR*r-c*CR) for p in P]+[tuple(p*CR*.90-c*CR) for p in P];FF=[tuple(ix_[v] for v in q) for q in f]+[tuple(ix_[v]+m for v in reversed(q)) for q in f]+[(ix_[b_],ix_[a],ix_[a]+m,ix_[b_]+m) for a,b_ in bd]
        q=mesh(VV,FF,OBS,False,.008,1);o.append((q,Vector(c*CR),Vector(c),k))
    return o
SHELL=shell()
def crust(op,burst,t):
    """op: how wide the cracks stand, burst: seconds since it broke (or None)"""
    for o,c,n,k in SHELL:
        o.hide_render=burst is not None and burst>1.9
        if burst is None: o.location=c+n*(.006+.05*op*(.5+rnd(k))+.004*sin(t*2+k));o.scale=(1,1,1);o.rotation_euler=(0,0,0)
        else:
            d=(1-math.exp(-burst*2.6))*(1.5+2.2*rnd(k+9));o.location=c+n*(.05+d)+Vector((0,0,-.35*burst*burst+.25*burst));a=burst*(1+3*rnd(k));o.rotation_euler=(a*(rnd(k+1)*2-1)*2,a*(rnd(k+2)*2-1)*2,a);q=cl(1.15-burst*.75);o.scale=(q,q,q)
# ---- thirty moons
def moonmat():
    m=bpy.data.materials.new('mo');m.use_nodes=True;n,L=NT(m);p=n['Principled BSDF'];p.inputs['Base Color'].default_value=(.02,.022,.03,1);p.inputs['Roughness'].default_value=.5;tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],sx.inputs[0]);r=n.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';L(sx.outputs[0],r.inputs[0]);r.inputs[1].default_value=-.01;r.inputs[2].default_value=.025;z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=16;z.inputs['Detail'].default_value=4;L(tc.outputs['Object'],z.inputs['Vector']);y=n.new('ShaderNodeMapRange');y.inputs[1].default_value=.35;y.inputs[2].default_value=.65;y.inputs[3].default_value=.45;y.inputs[4].default_value=1.1;L(z.outputs[0],y.inputs[0]);a=n.new('ShaderNodeMath');a.operation='MULTIPLY';L(r.outputs[0],a.inputs[0]);L(y.outputs[0],a.inputs[1]);i=n.new('ShaderNodeObjectInfo');b=n.new('ShaderNodeMath');b.operation='MULTIPLY';L(a.outputs[0],b.inputs[0]);L(i.outputs['Alpha'],b.inputs[1]);L(i.outputs['Color'],p.inputs['Emission Color']);L(b.outputs[0],p.inputs['Emission Strength']);m.cycles.emission_sampling='NONE';return m
MZ=-1.52;MR=2.75;MM=moonmat();MOONS=[];_s=ball(.135,MM,(0,0,-60),32)
for i in range(30):
    a=-pi/2-i/30*TAU;o=link(bpy.data.objects.new('mo',_s.data));o.location=(MR*cos(a),MR*sin(a),MZ);ph=(i+.5)/30*TAU;o.rotation_euler=(0,-.2,a+pi+ph);MOONS.append(o)
SILV=Vector(lin('#C9D6EE'));GLD=Vector(lin('#FFB640'))
def moons(t,lit=lambda i:0.,pw=.8,dim=1.):
    for i,o in enumerate(MOONS): q=cl(lit(i));c=SILV.lerp(GLD,q);o.color=(*c,(pw+(3.2)*q)*dim);k=1+.28*q;o.scale=(k,k,k);o.location.z=MZ+.03*sin(t*1.1+i*.7)
# ---- dial in the floor
FLZ=-1.92;FM=mat('#031312',.16,0,0,1,0,.5);FLR=rev([(.001,0),(14,0)],FM,64,(0,0,FLZ));INL=gold('#8A5A1C','#C8913C',(.25,.45))
def flat(P,w,m,z=FLZ+.004):
    V=[];F=[]
    for a,b in P: a,b=Vector(a),Vector(b);d=(b-a).normalized();n=Vector((-d.y,d.x))*w/2;k=len(V);V+=[(*(a+n),z),(*(a-n),z),(*(b-n),z),(*(b+n),z)];F.append((k,k+1,k+2,k+3))
    return mesh(V,F,m)
pt_=lambda r,a:(r*cos(a),r*sin(a))
for r,w in((MR-.24,.018),(MR+.24,.018),(MR+.30,.008),(1.98,.014),(3.6,.02),(3.72,.01)): flat([(pt_(r,i/180*TAU),pt_(r,(i+1)/180*TAU)) for i in range(180)],w,INL)
flat([(pt_(MR-.24,-pi/2-i/30*TAU),pt_(MR-.24,-pi/2-(i+11)/30*TAU)) for i in range(30)],.010,INL);flat([(pt_(MR+.24,-pi/2-(i+.5)/30*TAU),pt_(3.6,-pi/2-(i+.5+s_)/30*TAU)) for i in range(30) for s_ in(-1,1)],.010,INL)
for i in range(30): a=-pi/2-i/30*TAU;c=pt_(MR,a);rev([(.085,0),(.10,.012),(.03,.03),(.012,.05),(.010,.24)],INL,20,(*c,FLZ))
# ---- sky, dust, light shaft
def dome():
    m=bpy.data.materials.new('sk');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');g=n.new('ShaderNodeNewGeometry');s=n.new('ShaderNodeSeparateXYZ');L(g.outputs['Position'],s.inputs[0]);r=n.new('ShaderNodeMapRange');L(s.outputs[2],r.inputs[0]);r.inputs[1].default_value=-3;r.inputs[2].default_value=9;c=n.new('ShaderNodeValToRGB');L(r.outputs[0],c.inputs[0]);E=c.color_ramp.elements;E[0].position=0;E[0].color=(*lin('#05221F'),1);E[1].position=1;E[1].color=(*lin('#020B10'),1);q=E.new(.42);q.color=(*lin('#0A3A3A'),1);L(c.outputs[0],e.inputs[0]);L(e.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';return m,e.inputs[1],E
SKY,SKS,SKE=dome();b_=ball(13,SKY,(0,0,0),48);b_.visible_shadow=False
DSM=mat('#FFD58A',.5,0,0,9,3.);DSM.cycles.emission_sampling='NONE';_d=ball(1,DSM,(0,0,-90),6);DU=[]
for i in range(150): q=link(bpy.data.objects.new('m',_d.data));q.scale=(.0035+.006*rnd(i)**3,)*3;DU.append((q,[3.2*(2*rnd(i*3)-1),3.2*(2*rnd(i*3+1)-1),2.4*(2*rnd(i*3+2)-1)+.3],i))
def dust(t,sp=1.):
    for q,c,i in DU: q.location=(c[0]+.15*sin(t*.5+i),c[1]+.15*cos(t*.4+i*2),(c[2]+1.9+t*.10*sp*(.5+rnd(i)))%4.8-1.9)
def beam(P0,P1,r0,r1,st,col=(1,.80,.50)):
    m=bpy.data.materials.new('bm');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');t=n.new('ShaderNodeBsdfTransparent');a=n.new('ShaderNodeAddShader');w=n.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;i=n.new('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;L(w.outputs['Facing'],i.inputs[1]);ge=n.new('ShaderNodeNewGeometry');sz=n.new('ShaderNodeSeparateXYZ');L(ge.outputs['Position'],sz.inputs[0]);fd=n.new('ShaderNodeMapRange');fd.interpolation_type='SMOOTHSTEP';L(sz.outputs[2],fd.inputs[0]);fd.inputs[1].default_value=-1.9;fd.inputs[2].default_value=2.2;fm=n.new('ShaderNodeMath');fm.operation='MULTIPLY';p=n.new('ShaderNodeMath');p.operation='POWER';L(i.outputs[0],p.inputs[0]);p.inputs[1].default_value=4.5
    q=n.new('ShaderNodeMath');q.operation='MULTIPLY';L(p.outputs[0],fm.inputs[0]);L(fd.outputs[0],fm.inputs[1]);L(fm.outputs[0],q.inputs[0]);q.inputs[1].default_value=st;e.inputs[0].default_value=(*col,1);L(q.outputs[0],e.inputs[1]);L(e.outputs[0],a.inputs[0]);L(t.outputs[0],a.inputs[1]);L(a.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';N=40;V=[(r*cos(k/N*TAU),r*sin(k/N*TAU),z) for r,z in((r0,P0),(r1,P1)) for k in range(N)];g=mesh(V,[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)],m,True);g.visible_shadow=g.visible_diffuse=False;return g,q.inputs[1]
BM,BMS=beam(-1.9,7,.55,.95,.3)
KEY=light('AREA',(-4.2,-4.6,3.6),(0,0,0),(1,.80,.55),2.6);FIL=light('AREA',(4.8,-3.4,1.2),(0,0,0),(.45,.85,.95),3.0);RIM=light('AREA',(1.5,5.2,4.2),(0,0,0),(1,.72,.40),2.4);TOP=light('AREA',(0,-.5,6.0),(0,0,0),(1,.88,.68),1.6);_c=bpy.data.collections.new('fl');_c.objects.link(FLR);_c.collection_objects[0].light_linking.link_state='EXCLUDE'
for l_ in(KEY,FIL,RIM,TOP): l_.light_linking.receiver_collection=_c;l_.data.shape='DISK'
CL_=light('POINT',(0,0,0),None,(1,.66,.28),CR*.8)
CD=bpy.data.cameras.new('c');CAM=link(bpy.data.objects.new('c',CD));S.camera=CAM;CD.sensor_fit='VERTICAL';CD.sensor_height=36
def cam(p,e,lens=40,f=0,focus=None,roll=0.):
    p=Vector(p);CAM.location=p;CAM.rotation_euler=((Vector(e)-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),roll)).to_euler();CD.lens=lens;CD.dof.use_dof=f>0
    if f: CD.dof.aperture_fstop=f;CD.dof.focus_distance=(Vector(focus)-p).length
def en(l,e,c=None): l.data.energy=e;l.hide_render=e<=0;l.data.color=c or l.data.color
def lit(k=1.,warm=0.,cold=0.):
    en(KEY,150*k,(1,lerp(.80,.70,warm),lerp(.55,.36,warm)));en(FIL,85*k,(lerp(.45,.35,cold),lerp(.85,.60,cold),1));en(RIM,210*k);en(TOP,60*k);WB.inputs[0].default_value=(.10,.20,.22,1);WB.inputs[1].default_value=.35*k;SKS.default_value=.9*k
def heart(p,z=0.,s=1.,w=0.): glow(COREM,p*(2.2+2.6*w));COREM.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,lerp(lin('#FFB347')[1],.78,w),lerp(lin('#FFB347')[2],.46,w),1);en(CL_,26*p);CORE.location=(0,0,z);CL_.location=(0,0,z);CORE.scale=(s,s,s)
def spin(k,t,w=1.): return Quaternion(AX[k],(1 if k%2 else -1)*(t*w*(.9+.17*k)+k*1.3)+.6)@Quaternion((0,0,1),t*w*.5*(1 if k%2 else -1)+k)
ID=Quaternion();TZ=[(2-k)*GAP for k in range(5)]
def level(k,ph=0.): return Quaternion((0,0,1),ph)
def dim(k,t): RG[k].f(9,0,.04)
def full(k,pw=3.): RG[k].f(-9,pw,.05)
exec(open(D+'/shots.py').read())
def scene(t): n,a,b=shot(t);hide(False);dust(t);[setattr(q,'scale',(.0035+.006*rnd(i)**3,)*3) for q,c,i in DU];globals()['s_'+n](t,(t-a)/(b-a),a,b)
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);m=sys.argv[2]
    if m.startswith('t='): F=[round(float(x)*30) for x in m[2:].split(',')]
    else: k,n=map(int,m[5:].split(','));F=[f for f in range(FR) if key(f)][k::n]
    for f in F:
        p=f'{O}/{f:04d}.exr'
        if os.path.exists(p): continue
        t0=time.time();scene(f/30);S.render.filepath=p[:-4]+f'.{os.getpid()}.exr';S.cycles.seed=f;bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,p);print('F',f,round(time.time()-t0,2),flush=True)
