# python3 film.py <out dir> <t=1.2,3.4|list=k,n> 0 1 <scale%> <samples>    a quiet night, told like a film
from kit import *
from timing import *
import numpy as np
from PIL import Image,ImageDraw
S.cycles.max_bounces=int(os.environ.get('MB','4'));S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transmission_bounces=3;S.cycles.transparent_max_bounces=16;S.cycles.sample_clamp_indirect=3;S.render.use_motion_blur=False;S.view_settings.view_transform='Standard'
NT=lambda m:(m.node_tree.nodes,m.node_tree.links.new)
SETS={}
class Set:
    def __init__(s,n): s.n=n;SETS[n]=s;s.a=set(S.objects)
    def done(s): s.o=[o for o in S.objects if o not in s.a];return s
    def show(s,v):
        for o in s.o:
            if o.hide_render==v: o.hide_render=not v
def light(kind,at,to,col,size=.3,spread=None,**k):
    l=bpy.data.lights.new('l',kind);l.color=col;l.energy=0
    if kind=='AREA': l.size=size;l.spread=spread or 3.1
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=link(bpy.data.objects.new('l',l));o.location=at
    if to is not None: o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False;o.visible_transmission=False;return o
def noise_mat(c1,c2,scale=(4,4,4),rough=(.5,.8),bump=.2,dist=.02,detail=8,distort=0.,sss=0.,sheen=0.,coord='Object'):
    """two-tone procedural surface: colour, roughness and relief all follow the same noise"""
    m=bpy.data.materials.new('n');m.use_nodes=True;n,L=NT(m);p=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=scale;L(tc.outputs[coord],mp.inputs[0]);z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1;z.inputs['Detail'].default_value=detail;z.inputs['Distortion'].default_value=distort;L(mp.outputs[0],z.inputs['Vector'])
    r=n.new('ShaderNodeMapRange');r.inputs[1].default_value=.32;r.inputs[2].default_value=.68;L(z.outputs[0],r.inputs[0]);mx=n.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*lin(c1),1);mx.inputs[7].default_value=(*lin(c2),1);L(r.outputs[0],mx.inputs[0]);L(mx.outputs[2],p.inputs['Base Color'])
    q=n.new('ShaderNodeMapRange');q.inputs[3].default_value=rough[0];q.inputs[4].default_value=rough[1];L(r.outputs[0],q.inputs[0]);L(q.outputs[0],p.inputs['Roughness']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=dist;L(z.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
    if sheen: p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Sheen Roughness'].default_value=.4
    return m
def img_mat(path,rough=.9,bump=.3,sheen=.0):
    m=bpy.data.materials.new('i');m.use_nodes=True;n,L=NT(m);p=n['Principled BSDF'];t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path);L(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=160;c=n.new('ShaderNodeTexCoord');L(c.outputs['Object'],z.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.012;L(z.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal']);p.inputs['Sheen Weight'].default_value=sheen;return m
TMP=os.environ.get('TMPD','/tmp/claude-0/s/968602898444/scratchpad/v31')
# ================================================================ the room
R_=Set('room')
WOODF=noise_mat('#2E190D','#7A4A27',(2.2,34,34),(.28,.55),.18,.01,8,.7);PLAS=noise_mat('#8F7C66','#B7A48B',(3,3,3),(.85,.95),.35,.03,9);WD=noise_mat('#23130A','#4E2D17',(26,26,3),(.35,.6),.2,.008,7,.5);WDH=noise_mat('#23130A','#4E2D17',(3,26,26),(.35,.6),.2,.008,7,.5)
for j in range(24):
    x=-3
    y=-3.4+j*.24
    while x<3: l=1.1+.9*rnd(j*7+x);box((x+l/2,y,-.02),(l/2-.003,.117,.02),WOODF,.004).location=(0,0,.0015*rnd(j+x*3));x+=l
WY=2.2;WZ=.78;WW=1.34;WH=1.95
def hole_wall(x0,x1,z1,A,y0,y1,m):
    n=len(A);O=[(x1,0),(x1,z1),(x0,z1),(x0,0)];from mathutils.geometry import tessellate_polygon as tp
    P=[Vector((x,0,z)) for x,z in [(x0,0),(x1,0),(x1,z1),(x0,z1)]];Q=[Vector((x,0,z)) for x,z in A];T=tp([P,Q]);AL=[(v.x,v.z) for v in P+Q];k=len(AL);V=[(x,y0,z) for x,z in AL]+[(x,y1,z) for x,z in AL];F=[tuple(t) for t in T]+[tuple(i+k for i in t) for t in T]
    for i in range(n): a=4+i;b=4+(i+1)%n;F.append((a,b,b+k,a+k))
    return mesh(V,F,m)
AR=[(x,z+WZ) for x,z in arch(WW,WH,14)];hole_wall(-3,3,3.4,AR,WY,WY+.32,PLAS);box((-2.6,-.6,1.7),(.05,3,1.7),PLAS,0);box((2.6,-.6,1.7),(.05,3,1.7),PLAS,0);box((0,-.6,3.42),(2.7,3,.04),PLAS,0);box((0,WY-.02,.06),(2.6,.02,.06),WDH,.008)
# frame and mullions
def frame():
    A=np.array(AR);c=np.array([0,WZ+.9]);inn=c+(A-c)*np.array([.90,.93]);n=len(A);V=[(x,WY+.10,z) for x,z in A]+[(x,WY+.10,z) for x,z in inn]+[(x,WY+.18,z) for x,z in A]+[(x,WY+.18,z) for x,z in inn];F=[]
    for i in range(n): j=(i+1)%n;F+=[(i,j,j+n,i+n),(i+2*n,i+3*n,j+3*n,j+2*n),(i+n,j+n,j+3*n,i+3*n)]
    mesh(V,F,WD)
    box((0,WY+.14,WZ+.97),(.022,.03,.93),WD,.006);[box((0,WY+.14,z),(WW/2-.03,.028,.018),WDH,.006) for z in(WZ+.62,WZ+1.17)]
frame();box((0,WY-.06,WZ-.03),(WW/2+.14,.17,.03),WDH,.01)
# curtains with real folds
CURT=noise_mat('#6E2F23','#8E4433',(60,60,3),(.8,.95),.15,.004,3,sheen=.3)
def curtain(x0,x1,sg):
    V=[];F=[];nx=90;nz=30
    for k in range(nz+1):
        z=3.0-2.86*k/nz
        for i in range(nx+1):
            u=i/nx;pin=1-.42*math.exp(-((z-1.25)/.45)**2);xx=x0+(x1-x0)*u*pin if sg>0 else x1-(x1-x0)*(1-u)*pin;f=.045*sin(u*TAU*8+.6*sin(z*2))*(.7+.3*sin(u*23))+.012*sin(u*TAU*17+z);V.append((xx,WY-.12+f,z))
    for k in range(nz):
        for i in range(nx): a=k*(nx+1)+i;F.append((a,a+1,a+nx+2,a+nx+1))
    o=mesh(V,F,CURT,True);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.006;return o
curtain(-1.62,-.62,1);curtain(.62,1.62,-1);tube([(-1.8,WY-.12,3.03),(1.8,WY-.12,3.03)],.018,mat('#B8893F',.3,1.))
# prayer rug: own design
def rugimg():
    W_,H_=700,1100;im=Image.new('RGB',(W_,H_),'#3A0F14');d=ImageDraw.Draw(im);d.rectangle((26,26,W_-26,H_-26),fill='#B88A45');d.rectangle((36,36,W_-36,H_-36),fill='#14352B')
    def st(x,y,r,c): d.polygon([(x+(r if i%2==0 else r*.55)*cos(i*pi/8),y+(r if i%2==0 else r*.55)*sin(i*pi/8)) for i in range(16)],fill=c)
    for x in range(74,W_-60,61): st(x,74,24,'#B88A45');st(x,H_-74,24,'#B88A45');st(x,74,11,'#6E1B22');st(x,H_-74,11,'#6E1B22')
    for y in range(135,H_-110,61): st(74,y,24,'#B88A45');st(W_-74,y,24,'#B88A45');st(74,y,11,'#6E1B22');st(W_-74,y,11,'#6E1B22')
    d.rectangle((112,112,W_-112,H_-112),fill='#B88A45');d.rectangle((120,120,W_-120,H_-120),fill='#5E161D')
    A=arch(360,720,20);d.polygon([(W_/2+x,H_-130-y) for x,y in A],fill='#B88A45');A=arch(338,704,20);d.polygon([(W_/2+x,H_-134-y) for x,y in A],fill='#184536')
    d.line((W_/2,255,W_/2,400),fill='#C99B50',width=5);st(W_/2,430,46,'#C99B50');st(W_/2,430,24,'#5E161D')
    for x in(170,W_-170): st(x,200,32,'#C99B50');st(x,200,15,'#14352B')
    a=np.asarray(im).astype(float);g=np.random.default_rng(1).normal(1,.10,(H_,W_,1));a=a*g*(.92+.08*np.sin(np.arange(H_)*1.6))[:,None,None];p=TMP+'/rug.png';Image.fromarray(np.clip(a,0,255).astype('u1')).save(p);return p
nx,ny=30,46;V=[];F=[];UV=[]
for j in range(ny+1):
    for i in range(nx+1): u,v=i/nx,j/ny;V.append((-.42+.84*u,-.72+1.32*v,.016+.004*sin(u*9+v*5)*sin(v*7)));UV.append((u,v))
for j in range(ny):
    for i in range(nx): a=j*(nx+1)+i;F.append((a,a+1,a+nx+2,a+nx+1))
RUG=mesh(V,F,img_mat(rugimg(),.95,.5,.3),True);uv=RUG.data.uv_layers.new();uv.data.foreach_set('uv',np.array([UV[l.vertex_index] for l in RUG.data.loops],'f').ravel());RUG.modifiers.new('s','SOLIDIFY').thickness=.012
FRI=mat('#CDB58C',.95,0,0);[tube([(-.415+.83*i/70,e,.012),(-.415+.83*i/70+.008*(rnd(i)-.5),e+s*.03,.008),(-.415+.83*i/70+.02*(rnd(i+9)-.5),e+s*.06,.004)],.0022,FRI,4) for i in range(71) for e,s in((-.72,-1),(.60,1))]
# man: upper body from the sculpt, the seated robe is lofted with folds
CL=noise_mat('#DDD6C9','#E9E3D6',(9,9,30),(.8,.95),.12,.006,5,sheen=.25);GH=noise_mat('#E6E0D4','#F2EEE4',(30,30,30),(.8,.95),.15,.004,4,sheen=.3);SK=mat('#9C6A48',.55,0,.05,60);SK.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.15;SK.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.02,.008,.004);BR=mat('#17100C',.9,0,.5,120)
MM=dict(robe=CL,sleeve=CL,collar=CL,shoe=BR,skin=SK,beard=BR,ghutra=GH,agal=mat('#0C0B0A',.7,0,.3,90),kufi=CL)
class Seated:
    def __init__(s,at,rz,kind='ghutra',hip=.33):
        b=s.b=Body(kind,MM);keep=~((b.V[b.F][:,:,1].max(1)<.93))|(np.abs(b.V[b.F][:,:,0]).min(1)>.36);b.F=b.F[keep];b.M=b.M[keep];s.me=b.mesh();s.o=link(bpy.data.objects.new('man',s.me));s.o.location=at;s.o.rotation_euler=(0,0,rz);s.hip=hip-.98
        V=[];F=[];n=160;m=34
        for k in range(m+1):
            v=k/m
            for i in range(n):
                a=i/n*TAU;cf=cos(a);sf=sin(a) # front +z
                fr=max(cf,0)**1.0;bk=max(-cf,0);ext=.36+.27*fr**1.3+.02*bk+.05*abs(sf)**2;ky=.225+.045*fr-.02*bk;rw=1/math.sqrt((sf/.215)**2+(cf/.165)**2)
                if v<.55: u=v/.55;r=rw+(ext*.90-rw)*u**.85;r*=.72+.28*min(1,v/.10);y=.52+(ky-.52)*(1-(1-u)**2.2)
                else: u=(v-.55)/.45;r=ext*(.90+.13*sin(u*pi/2)+.03*u);y=ky*(1-u**1.7)+.004
                fo=(.5+.5*sin(7*a+1.6*sin(3*a)+2*v))*.020*min(1,v*2.2)+.010*sin(19*a+5*v+2*sin(4*a))*min(1,v*1.6)+.006*sin(41*a+v*9)*v;r+=fo*(1.2 if v>.4 else .8);y+=.012*sin(11*a+9*v)*v*(1-v)*2.5
                gap=.018*math.exp(-(sf/.10)**2)*fr*sin(min(v,.99)*pi);V.append((r*sf,-(r*cf),max(y-gap,.004)))
        for k in range(m):
            for i in range(n): F.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
        s.d=mesh(V,F,CL,True);s.d.parent=s.o
    def pose(s,R): s.b.set(s.me,R,(0,s.hip,0))
def duaR(t,a=1.,nod=.0,lean=0.):
    w=.012*sin(t*1.7);R=stand();R[1]=rot(.02*sin(t*1.5)+lean*.5,0,0);R[2]=rot(.02*sin(t*1.5+.3)+lean*.4,0,0);R[5]=rot(lerp(.1,-.62,a)+w,0,lerp(-.22,-.10,a));R[8]=rot(lerp(.1,-.62,a)+w,0,lerp(.22,.10,a));R[6]=rot(lerp(-.7,-1.62,a),0,-.86*a);R[9]=rot(lerp(-.7,-1.62,a),0,.86*a);R[7]=rot(-.10*a,0,.0);R[10]=rot(-.10*a,0,0);R[4]=rot(nod,0,0);return R
MAN=Seated((0,-.12,.02),pi)
# lamp on a low table, closed mushaf on its stand, the plant on the sill
TBL=rev([(.0,.36),(.26,.36),(.27,.35),(.27,.335),(.24,.32),(.03,.30),(.025,.05),(.15,.015),(.16,0)],WD,40,(1.05,.35,0));BRS=noise_mat('#7A5320','#D9A450',(12,12,12),(.22,.42),.05,.004,5);BRS.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
from scipy.interpolate import PchipInterpolator as PCH
ZG=np.linspace(.165,.40,120);RG=PCH([.165,.20,.235,.29,.34,.40],[.036,.058,.062,.045,.032,.031])(ZG)
def glass_():
    m=bpy.data.materials.get('gl')
    if m: return m
    m=bpy.data.materials.new('gl');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');t=n.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.97,.95,.92,1);g=n.new('ShaderNodeEmission');g.inputs[0].default_value=(.16,.105,.055,1);w=n.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.07;x=n.new('ShaderNodeMixShader');L(w.outputs['Fresnel'],x.inputs[0]);L(t.outputs[0],x.inputs[1]);L(g.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);return m
def oil(at,s=1.):
    rev([(0,0),(.075,0),(.078,.012),(.05,.03),(.045,.05),(.075,.075),(.08,.11),(.055,.135),(.03,.142),(.032,.16),(.045,.165)],BRS,40,at);g=glass_();o=rev([(float(np.interp(z,ZG,RG)),float(z)) for z in np.linspace(.165,.40,26)],g,40,at);o.visible_shadow=False
def flame(s=1.):
    m=bpy.data.materials.new('fl');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');lw=n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.42;tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],sp.inputs[0]);cr=n.new('ShaderNodeValToRGB');L(sp.outputs[2],cr.inputs[0]);r=cr.color_ramp;r.elements[0].position=0;r.elements[0].color=(.10,.22,1,1);r.elements[1].position=1;r.elements[1].color=(1,.42,.06,1);q=r.elements.new(.16);q.color=(1,.50,.12,1);q=r.elements.new(.5);q.color=(1,.80,.36,1)
    st=n.new('ShaderNodeMapRange');st.inputs[1].default_value=0;st.inputs[2].default_value=.45;st.inputs[3].default_value=.35;st.inputs[4].default_value=9;L(sp.outputs[2],st.inputs[0]);L(cr.outputs[0],e.inputs[0]);L(st.outputs[0],e.inputs[1]);L(lw.outputs['Facing'],mx.inputs[0]);L(e.outputs[0],mx.inputs[1]);L(tr.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
    o=rev([(.0005,0),(.10,.05),(.165,.17),(.18,.30),(.15,.48),(.095,.68),(.045,.86),(.0005,1.0)],m,20);o.modifiers.clear();o.visible_shadow=False;o.scale=(s,s,s);return o
oil((1.05,.35,.36));LF=flame(.055);LF.location=(1.05,.35,.36+.17);LL=light('POINT',(1.05,.35,.62),None,(1,.56,.22),.035)
STD=[box((-.98+q*.0,.42,.17),(.16,.012,.20),WD,.006) for q in(0,1)];[setattr(o,'rotation_euler',(a,0,0)) for o,a in zip(STD,(0,0))]
for o,a in zip(STD,(.62,-.62)): 
    for v in o.data.vertices: v.co.y-=.42;v.co.z-=.17;v.co.x+=.98
    o.location=(-.98,.42,.17);o.rotation_euler=(a,0,0)
box((-.98,.42,.345),(.125,.085,.022),noise_mat('#0E3A2B','#17553F',(40,40,40),(.4,.6),.15,.004,4),.006);box((-.98,.42,.345),(.120,.087,.016),mat('#D8C79A',.8,0,.2,200),0);box((-.98,.42,.3675),(.085,.055,.0012),BRS,0);box((-.98,.42,.3682),(.078,.048,.0012),noise_mat('#0E3A2B','#17553F',(40,40,40),(.4,.6),.15,.004,4),0)
rev([(0,0),(.075,0),(.105,.15),(.115,.155),(.115,.18),(.10,.18),(.095,.15),(0,.15)],noise_mat('#8A4A2C','#B5694090'[:7],(20,20,20),(.75,.9),.2,.004,5),36,(-.40,WY-.05,WZ))
LEAFG=noise_mat('#1E4A22','#3F7A34',(30,30,30),(.45,.6),.1,.003,3);LEAFD=noise_mat('#4A3A1C','#7A6234',(30,30,30),(.8,.9),.2,.003,3);PETM=mat('#F4EDE6',.6,0,.05,60);PETM.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.3;PETM.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.02,.015,.01)
def leaf(m,l,w,at,rx,rz,bend):
    V=[];F=[];n=9
    for i in range(n+1): u=i/n;ww=w*sin(pi*u**.8)*.5+.0004;z=-bend*u*u*l;V+=[(-ww,u*l,z+.15*ww),(0,u*l,z),(ww,u*l,z+.15*ww)]
    for i in range(n): a=i*3;F+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    o=mesh(V,F,m,True);o.location=at;o.rotation_euler=(rx,0,rz);return o
PC=Vector((-.40,WY-.05,WZ+.15));DRY=[];LIV=[];FLW=[]
for i in range(6): # dry stems hang
    a=i*1.05+.3;P=[PC+Vector((cos(a)*.03*u+cos(a)*.16*u**2.2,sin(a)*.5*(.03*u+.16*u**2.2),.30*u-.24*u**3)) for u in np.linspace(0,1,9)];DRY.append(tube(P,.004,LEAFD,6));[DRY.append(leaf(LEAFD,.07,.026,P[k],-1.1,a+rnd(i*5+k)*2,.9)) for k in(4,6,8)]
for i in range(8):
    a=i*.785+.2;h=.24+.14*rnd(i);P=[PC+Vector((cos(a)*.13*u**1.5,sin(a)*.075*u**1.5,h*u)) for u in np.linspace(0,1,8)];LIV.append(tube(P,.0042,LEAFG,6));[LIV.append(leaf(LEAFG,.085,.038,P[k],.25+.3*rnd(k+i),a+(k%2-.5)*1.9,.35)) for k in(2,3,4,5,6)]
    fl=[];[fl.append(leaf(PETM,.052,.040,P[-1],.45,j*TAU/6+i,.25)) for j in range(6)];fl.append(ball(.011,mat('#E8A62A',.7,0,.4,200),P[-1]+Vector((0,0,.006)),12));FLW.append((fl,P[-1]))
# outside: skyline and sky
def sky():
    m=bpy.data.materials.new('sky');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');tc=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],s.inputs[0]);mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=14;L(s.outputs[2],mr.inputs[0]);A=n.new('ShaderNodeValToRGB');B=n.new('ShaderNodeValToRGB');L(mr.outputs[0],A.inputs[0]);L(mr.outputs[0],B.inputs[0])
    def rp(r,P): 
        r.color_ramp.elements[0].position=P[0][0];r.color_ramp.elements[0].color=(*lin(P[0][1]),1);r.color_ramp.elements[1].position=P[-1][0];r.color_ramp.elements[1].color=(*lin(P[-1][1]),1)
        for q,c in P[1:-1]: x=r.color_ramp.elements.new(q);x.color=(*lin(c),1)
    rp(A,[(0,'#22365A'),(.35,'#14233F'),(1,'#080E1E')]);rp(B,[(0,'#FFC27A'),(.18,'#FF9E66'),(.45,'#C98A93'),(1,'#6E8FC2')])
    z=n.new('ShaderNodeTexNoise');z.inputs['Detail'].default_value=9;mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.16,1,.42);L(tc.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],z.inputs['Vector']);z.inputs['Scale'].default_value=1.
    cl_=n.new('ShaderNodeMapRange');cl_.inputs[1].default_value=.46;cl_.inputs[2].default_value=.70;L(z.outputs[0],cl_.inputs[0]);cm=n.new('ShaderNodeMath');cm.operation='MULTIPLY';L(cl_.outputs[0],cm.inputs[0])
    mx=n.new('ShaderNodeMix');mx.data_type='RGBA';L(A.outputs[0],mx.inputs[6]);L(B.outputs[0],mx.inputs[7]);c2=n.new('ShaderNodeMix');c2.data_type='RGBA';L(cm.outputs[0],c2.inputs[0]);L(mx.outputs[2],c2.inputs[6]);cc=n.new('ShaderNodeMix');cc.data_type='RGBA';cc.inputs[6].default_value=(*lin('#33425F'),1);cc.inputs[7].default_value=(*lin('#FFD9B0'),1);L(cc.outputs[2],c2.inputs[7]);L(c2.outputs[2],e.inputs[0]);L(e.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
    def f(day,cloud,st,drift=0): mx.inputs[0].default_value=day;cc.inputs[0].default_value=day;cm.inputs[1].default_value=cloud;e.inputs[1].default_value=st;mp.inputs['Location'].default_value=(drift,0,0)
    return m,f
SKM,SKF=sky();SKP=mesh([(-22,26,-6),(22,26,-6),(22,26,20),(-22,26,20)],[(0,1,2,3)],SKM)
STAR=mat('#FFFFFF',.5,0,0,9,5.);STAR.cycles.emission_sampling='NONE';STV=[];STFc=[]
for i in range(420): x=-14+28*rnd(i);z=.5+17*rnd(i+500);q=.010+.026*rnd(i+900)**4;b=len(STV);STV+=[(x-q,25.8,z),(x,25.8,z-q),(x+q,25.8,z),(x,25.8,z+q)];STFc.append((b,b+1,b+2,b+3))
STO=mesh(STV,STFc,STAR);MOON=ball(.62,mat('#FFF3D6',.9,0,0,9,3.2),(3.0,25,9.2),32);SUNB=ball(.9,mat('#FFE0A0',.9,0,0,9,16.),(-1.2,25,2.2),32)
BL=noise_mat('#151C2C','#222B40',(.5,.5,.5),(.8,.95),.1,.02,4)
def winmat():
    """lit windows on a wall: a grid in object space, each cell on or off"""
    m=bpy.data.materials.new('w');m.use_nodes=True;return m
CWL=mat('#FFB45A',.8,0,0,9,2.2);CWL.cycles.emission_sampling='NONE'
for i in range(46):
    x=-13+26*rnd(i*3);y=11+11*rnd(i*5+1);w=.7+.9*rnd(i);h=(.6+2.6*rnd(i*7+2))*(y/14);box((x,y,h/2-1.6),(w,.8,h/2+.8),BL,0);k=0
    for a in np.arange(x-w+.2,x+w-.15,.42):
        for z in np.arange(-.6,h-1.0,.55):
            k+=1
            if rnd(i*31+k)<.26: box((a,y-.81,z),(.07,.01,.11),CWL,0)
    if i%7==0: ball(.5,BL,(x,y,h-.75),20)
[ (rev([(.16,-2),(.16,3.2),(.26,3.25),(.26,3.4),(.13,3.42),(.13,4.4),(.18,4.45),(.0,5.2)],BL,16,(x,13.5,0)),box((x,13.3,3.32),(.2,.02,.05),CWL,0)) for x in(-3.4,)]
rev([(1.3,1.1),(1.36,1.5),(1.15,2.1),(.7,2.6),(.15,2.95),(.02,3.4)],BL,28,(-5.2,14,0))
ML=light('AREA',(1.6,7.5,5.4),(0,.2,.5),(.62,.76,1),1.6,1.0);SL=light('SUN',(-2,9,3.4),(.15,0,.55),(1,.70,.42),.02);FL_=light('AREA',(0,-2.8,2.9),(0,1,.5),(.62,.72,1),2.6);RL=light('AREA',(-2.2,.9,2.2),(0,-.1,.8),(.6,.75,1),1.2)
box((0,-3.62,1.7),(2.7,.05,1.7),PLAS,0)
# shelves of books on the back wall, seen through the window
for z in(.75,1.18,1.61,2.04):
    box((0,-3.42,z),(1.25,.15,.015),WDH,.004);x=-1.2;k=int(z*100)
    while x<1.18:
        w=.018+.022*rnd(k);h=.13+.045*rnd(k+3);k+=1
        if rnd(k+77)<.9: box((x+w,-3.40,z+.015+h),(w-.001,.10,h),mat(['#5A1E1A','#1E3A2C','#20304A','#6B4A22','#3A2430','#7A6A4A','#2A2A2E'][int(rnd(k*3)*7)],.6,0,.1,60),.003)
        x+=2*w
for x in(-1.27,1.27): box((x,-3.42,1.2),(.02,.16,1.2),WD,.004)
RS=light('SPOT',(0,-2.2,3.1),(0,-3.4,1.4),(1,.62,.30),.1);RS.data.spot_size=1.7;RS.data.spot_blend=.8
R_.done()
# ---------------------------------------------------------------- camera
CD=bpy.data.cameras.new('c');CAM=link(bpy.data.objects.new('c',CD));S.camera=CAM;CD.sensor_fit='VERTICAL';CD.sensor_height=36
def cam(p,e,lens=50,f=0,focus=None,t=0):
    p=Vector(p)+Vector((sin(t*.9)*.006,0,sin(t*1.23+1)*.005));CAM.location=p;CAM.rotation_euler=(Vector(e)-p).to_track_quat('-Z','Y').to_euler();CD.lens=lens;CD.dof.use_dof=f>0
    if f: CD.dof.aperture_fstop=f;CD.dof.focus_distance=(Vector(focus)-p).length
exec(open(D+'/sets.py').read()) if os.path.exists(D+'/sets.py') else None
def en(l,e,c=None): l.data.energy=e;l.hide_render=e<=0;l.data.color=c or l.data.color
def room(t,day=0.,cloud=.8,moon=1.,lamp_=1.,arms=1.,nod=.15,lean=.05):
    fl=1+.05*sin(t*9)+.04*sin(t*14.3+1);SKF(day,cloud,lerp(1.,2.2,day),t*.02);STO.hide_render=day>.3 or cloud>.7;MOON.hide_render=day>.2 or moon<.05;SUNB.hide_render=day<.4;MAN.pose(duaR(t,arms,nod,lean));en(LL,7.5*lamp_*fl);LF.hide_render=lamp_<.05;LF.scale=(.055*(1+.04*sin(t*13)),.055,.058*(1+.10*sin(t*10)+.05*sin(t*17)));LF.rotation_euler=(.05*sin(t*7),.06*sin(t*5.3),0)
    en(ML,260*moon*(1-day));en(SL,5.5*day);en(FL_,lerp(5,75,day),(lerp(.55,1,day),lerp(.68,.86,day),lerp(1,.72,day)));en(RL,lerp(7,34,day),(lerp(.6,1,day),lerp(.75,.60,day),lerp(1,.34,day)));WB.inputs[0].default_value=(lerp(.10,.9,day),lerp(.14,.72,day),lerp(.24,.62,day),1);WB.inputs[1].default_value=lerp(.30,.95,day);live=day>.01;en(RS,34*(1-day));pass
    for o in DRY: o.hide_render=live
    for o in LIV: o.hide_render=not live
    for fl_,_ in FLW:
        for o in fl_: o.hide_render=not live
def scene(t):
    n,a,b=shot(t);u=(t-a)/(b-a);e=io(u)
    use={'glass':'room','back':'room','side':'room','hands':'room','sky':'room','dawn':'room','mosque2':'mosque'}.get(n,n)
    for k,s in SETS.items(): s.show(k==use)
    if n=='glass': room(t,0,.95,.35,1.15,1,.10);en(RS,95);en(FL_,9);en(LL,13);cam((.62-.08*u,4.25-.60*u,1.36),(-.04,.1,1.16),60,2.8,(0,.1,1.),t)
    if n=='back': m=io(pr(t,3.2,4.7));room(t,0,lerp(.95,.25,m),lerp(.25,1.5,m),.8,1,lerp(.12,-.25,m));cam((-.55+.16*u,-3.2+.35*u,1.12),(-.02,1.2,1.12),36,4,(0,0,.9),t)
    if n=='side': room(t,0,.4,1.0,1.1,1,.05);cam((-2.05,.15+.3*u,.86),(.05,-.02+.05*u,.84),42,2.4,(0,-.1,.9),t)
    if n=='hands': room(t,0,.35,1.1,1.1,1,.0);en(ML,170);cam((.10,.42-.10*u,3.05+.12*u),(.03,.06-.02*u,.4),33,0,None,t);CAM.rotation_euler.rotate_axis('Z',.10-.14*u)
    if n=='sky': room(t,0,lerp(.35,.0,u),1.4,.7,1,-.25);cam((.02,-2.7+1.5*e,1.05+.35*e),(0,2.2,1.2+1.6*e),40,0,None,t)
    if n=='dawn': d=io(pr(t,a,a+1.6));room(t,lerp(.55,1,d),.55,0,.0,1,-.12);cam((-.75+.35*u,-2.9+.35*u,1.02),(-.05,1.2,1.05),40,5,(0,0,.9),t)
    if n not in('glass','back','side','hands','sky','dawn'): globals()['s_'+use](t,u,a,b)
def frames(): return [f for f in range(FR) if keyf(f)]
STEP=3
def keyf(f):
    n,a,b=shot(f/30);k=math.ceil(a*30-1e-6);z=min(FR,math.ceil(b*30-1e-6))-1;return n=='candle' or (f-k)%STEP==0 or f>=z
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);m=sys.argv[2]
    if m.startswith('t='): F=[round(float(x)*30) for x in m[2:].split(',')]
    else: k,n=map(int,m[5:].split(','));F=frames()[k::n]
    for f in F:
        p=f'{O}/{f:04d}.exr'
        if os.path.exists(p): continue
        t0=time.time();scene(f/30);t1=time.time();S.render.filepath=p[:-4]+f'.{os.getpid()}.exr';S.cycles.seed=f;bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,p);print('F',f,round(t1-t0,2),round(time.time()-t0,2),flush=True)
