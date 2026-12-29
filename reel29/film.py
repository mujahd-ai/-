# shadows and a city of words.  python3 film.py <dir> <start> <stop> <step> [scale] [samples]  or  t=1.2,3.4
from kit import *
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
from timing import T as K,FR
S.render.motion_blur_shutter=.3
ramp=lambda t,a,b:pr(t,K(a),K(b))
# ---- arabic lettering as solid geometry (shaped by harfbuzz, joins welded by shapely)
_FT=TTFont(D+'/fonts/k.ttf');_GS=_FT.getGlyphSet();_GO=_FT.getGlyphOrder();_HF=hb.Font(hb.Face(hb.Blob.from_file_path(D+'/fonts/k.ttf')));UPM=_FT['head'].unitsPerEm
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
                    for u in(.2,.4,.6,.8,1.): c.append(tuple((1-u)**2*p0[d]+2*u*(1-u)*q[d]+u*u*p2[d] for d in(0,1)))
                    p0=p2
            elif op=='curveTo':
                p0=c[-1]
                for u in np.linspace(.125,1,8): c.append(tuple((1-u)**3*p0[d]+3*u*(1-u)**2*a[0][d]+3*u*u*(1-u)*a[1][d]+u**3*a[2][d] for d in(0,1)))
            elif op in('closePath','endPath') and len(c)>2: R.append(c)
        ar=lambda c:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))
        if R:
            sg=ar(max(R,key=lambda c:abs(ar(c))))>0;pl=lambda c:Polygon([((X+x+p.x_offset)/UPM,(Y+p.y_offset)/UPM) for X,Y in c]).buffer(0)
            g=unary_union([pl(c) for c in R if(ar(c)>0)==sg]);ho=[pl(c) for c in R if(ar(c)>0)!=sg]
            if ho: g=g.difference(unary_union(ho))
            Ps.append(g)
        x+=p.x_advance
    return unary_union([q.buffer(.002) for q in Ps]),x/UPM
def solid(G_,s,dx,dy,h,m,bev=0.):
    """flat on the ground, reading from above; h tall"""
    c=bpy.data.curves.new('t','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=h/2;c.bevel_depth=bev;c.bevel_resolution=1
    for P in(G_.geoms if hasattr(G_,'geoms') else [G_]):
        for r in [P.exterior]+list(P.interiors):
            q=list(r.simplify(.0012).coords)[:-1];sp=c.splines.new('POLY');sp.points.add(len(q)-1)
            for a,(X,Y) in zip(sp.points,q): a.co=(X*s+dx,Y*s+dy,0,1)
            sp.use_cyclic_u=True
    o=link(bpy.data.objects.new('t',c));bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);me.materials.clear();me.materials.append(m);me.transform(Matrix.Translation((0,0,h/2)));return link(bpy.data.objects.new('t',me))
def line_(txt,width=None,size=None,h=1.,mats=None,y=0,sp=.24,bev=0.,cx=0.):
    """one line of words, right to left; returns objects, height span"""
    L=[outline(w) for w in txt.split(' ')];tot=sum(a for _,a in L)+sp*(len(L)-1);s=size or width/tot;x=tot*s/2+cx;o=[]
    for i,(G_,a) in enumerate(L): x-=a*s;o.append(solid(G_,s,x,y,h,mats[i] if isinstance(mats,list) else mats,bev));x-=sp*s
    b=[G_.bounds for G_,_ in L];return o,min(q[1] for q in b)*s,max(q[3] for q in b)*s
# ---- one stone for everything
LIME=mat('#EFE7DA',.82,0,.16,5);LIME2=mat('#DDD2C0',.85,0,.2,4);FLOOR=mat('#E6DCCB',.8,0,.22,2.2);SEAM=mat('#B9AC97',.9,0,0);RIM=mat('#C98F3A',.3,1.,.03,30);CREAM=mat('#F3E8D2',.7);WOODR=mat('#6B4028',.5,0,.2,18)
THOBE='#F4EFE4'
IVL,GDL=lin('#EFE7DA'),lin('#F0A62A')
def word_lamp(): return lamp('#FF9A1E','#EFE7DA')
def gild(m,u,e): p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*[lerp(a,b,u) for a,b in zip(IVL,GDL)],1);p.inputs['Emission Strength'].default_value=e*u
def ghost_shadow(o):
    o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
def spot(col,ang,r=.05): d=bpy.data.lights.new('s','SPOT');d.color=col;d.energy=0;d.spot_size=math.radians(ang);d.spot_blend=.5;d.shadow_soft_size=r;return link(bpy.data.objects.new('s',d))
def aim(o,p,q): o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def pray(t,nod=.4): R=breath(t);R[5]=rot(-.30,0,-.24);R[8]=rot(-.30,0,.24);R[6]=rot(-.75,0,-1.05);R[9]=rot(-.75,0,1.05);R[4]=rot(nod,0,0);return R
def party(t,i,q=1.,beck=0.):
    s_=sin(t*8+i*1.3);R=breath(t,i);R[5]=rot(-.15*q,0,lerp(-.26,lerp(1.95+.22*s_,1.25,beck),q));R[6]=rot(-.2*(1-q),0,lerp(0,lerp(.55+.3*s_,.75+.55*sin(t*11),beck),q));R[8]=rot(-.15*q,0,lerp(.26,-1.95+.22*s_,q));R[9]=rot(-.2*(1-q),0,lerp(0,-.55+.3*s_,q));R[0]=rot(0,0,.10*s_*q);R[2]=rot(0,0,-.16*s_*q);R[4]=rot(0,0,.14*s_*q);return R,(.05*s_*q,.05*abs(s_)*q,0)
def hold(t,nod=.3): R=breath(t);R[5]=rot(-.62,0,-.10);R[8]=rot(-.62,0,.10);R[6]=rot(-1.0,0,-.85);R[9]=rot(-1.0,0,.85);R[4]=rot(nod,0,0);return R
def mushaf():
    c=mat('#0E5C48',.4,0,.04,30,0,.4);e=link(bpy.data.objects.new('m',None));o=[box((0,0,.05),(.17,.23,.05),CREAM,.004),box((0,0,.105),(.185,.245,.010),c,.006),box((0,0,-.005),(.185,.245,.010),c,.006),box((-.18,0,.05),(.010,.245,.062),c,.006)]
    for a,b,h in((.150,.205,.004),(.128,.183,.0045)): o.append(tube([(-a,-b,.117),(a,-b,.117),(a,b,.117),(-a,b,.117),(-a,-b,.117)],h,RIM,5))
    for i in range(8): q=ball(.045,RIM,(.055*cos(i*TAU/8),.055*sin(i*TAU/8),.115),8,(1,.42,.12));q.rotation_euler=(0,0,i*TAU/8);o.append(q)
    for q in o:q.parent=e
    return e,o
def openbook(pg):
    e=link(bpy.data.objects.new('b',None));n=11;P=[(x,.05*sin(min(1,abs(x)/.26)*pi)*.9+.014) for x in np.linspace(-.27,.27,2*n+1)];m=len(P);V=[(x,-.19,z) for x,z in P]+[(x,.19,z) for x,z in P];o=[mesh(V,[(i,i+1,i+1+m,i+m) for i in range(m-1)],pg,True),box((0,0,0),(.285,.205,.008),mat('#0E5C48',.4,0,0),.004)]
    ink=mat('#6A5A44',.9,0,0)
    for s in(-1,1):
        o+= [tube([(s*a,.15-.03*j+.0,.05*sin(min(1,a/.26)*pi)*.9+.0165) for a in np.linspace(.045,.235,9)],.0032,ink,4) for j in range(11)]
    for q in o:q.parent=e
    return e,o
# ================= set A: the wall and the shadow =================
A=Grp();g=A;WY=3.4
g.add(box((0,WY+.3,5),(14,.3,5.6),LIME,0),box((0,-6,-.1),(14,10,.1),FLOOR,0))
for z in(1.7,3.4,5.1,6.8): g.add(box((0,WY-.002,z),(14,.004,.012),SEAM,0))
for i in range(-6,7):
    for j in range(5): g.add(box((i*2.6+(1.3 if j%2 else 0),WY-.002,j*1.7+.85),(.012,.004,.85),SEAM,0))
    g.add(box((i*1.7,-4,.001),(.012,8,.002),SEAM,0))
for j in range(8): g.add(box((0,WY-j*1.5,.001),(14,.012,.002),SEAM,0))
HE=Man(A,'ghutra',dress(THOBE,0),(0,0,0),pi,False,1.);HE.o.visible_shadow=False
SHA=Grp();SM=Man(SHA,'ghutra',dress(THOBE,0),(0,0,0),pi,False,1.);SM.hat=SHA.add(hat(0));FH=SHA.add(hat(1))
for o in SHA.k: ghost_shadow(o)
KEY=spot((1,.80,.55),75,.045);PA=spot((1,.12,.45),80,.25);PB=spot((.10,.55,1),80,.25)
MU,mo=mushaf();MG_=Grp();[MG_.k.append(o) for o in mo];MU.parent=MG_.o
# ================= confetti and balloons =================
CF=Grp();cc=['#E8413A','#2E8BE0','#F2B632','#9A4FD0','#22B08C','#F06CA8'];cq=[box((0,0,0),(.035,.022,.002),mat(c,.5,0,0),0) for c in cc]
for q in cq:q.location=(0,0,-50);CF.k.append(q)
CO_=[CF.add(link(bpy.data.objects.new('c',cq[i%6].data))) for i in range(170)]
BL=Grp();BO=[]
for i in range(9):
    e=link(bpy.data.objects.new('bl',None));m=mat(cc[i%6],.18,0,0,9,0,.8);p=[ball(.30,m,(0,0,0),24,(1,1,1.18)),tube([(0,0,-.35),(.05,0,-.8),(-.03,0,-1.3)],.006,WHITE,4)]
    for q in p:q.parent=e;BL.k.append(q)
    BO.append(e)
# ================= set B: men walking, shadows celebrating =================
B=Grp();g=B;g.add(box((0,10,-.1),(40,40,.1),FLOOR,0))
for i in range(-14,15): g.add(box((i*2.2,8,.001),(.014,34,.002),SEAM,0),box((0,i*2.2+8,.001),(34,.014,.002),SEAM,0))
BP=[(-2.5,0),(0,.6),(2.6,-.2),(-1.35,3.7),(1.4,4.1),(-3.9,3.9),(4.1,3.7),(-2.6,7.6),(.1,7.9),(2.8,7.5),(0,-3.4),(-3.2,-3.8),(3.3,-3.6)]
BM=[];BS=Grp();robes=['#F4EFE4','#E9DFCB','#F4EFE4','#D8D3C8','#F0E7D6']
for i,(x,y) in enumerate(BP):
    m=Man(B,['ghutra','kufi'][i%2],dress(robes[i%5],i%3),(x,y,0),pi,True,1.);m.o.visible_shadow=False;s=Man(BS,['ghutra','kufi'][i%2],dress(robes[0],0),(x,y,0),pi,True,1.);s.hat=BS.add(hat(i));BM.append((m,s))
for o in BS.k: ghost_shadow(o)
# ================= set C: the day =================
C=Grp();g=C;g.add(box((0,20,-.1),(60,60,.1),mat('#DDE3EA',.8,0,.35,1.6),0));g.add(box((-1.9,0,2.6),(1.55,.28,2.6),LIME,.05));RED=mat('#C4392F',.5,0,.03);INK=mat('#2A2F3A',.6)
g.add(box((-1.9,-.30,4.55),(1.55,.04,.65),RED,.03))
def upright(objs,at,rz=0):
    for o in objs: o.rotation_euler=(pi/2,0,rz);o.location=at;C.add(o)
upright(line_('ديسمبر',width=1.9,h=.06,mats=LIME)[0],(-1.9,-.30,4.40))
def latin(txt,size,at,m): o=glyph(txt,size,.04,m,at,FONTL);return o
C.add(latin('25',2.7,(-1.9,-.29,1.15),INK))
for x in(-2.9,-.9): g.add(tube([(x,-.36,5.0),(x,-.45,5.35),(x,0,5.45)],.045,RIM,8))
WG=lamp('#FFBE62','#F6DFAE');WG2=lamp('#8FB8FF','#C9D8F0');g2=C;cx,cy=4.6,13
st=LIME2;g.add(box((cx,cy+4,3),(3.0,5,3),st,.04),prism([(cx-3.4,6),(cx+3.4,6),(cx,9.6)],cy-1.05,cy+9,mat('#6D7687',.8,0,.2,4),.03),prism([(cx-3.0,5.9),(cx+3.0,5.9),(cx,9.0)],cy-1.12,cy-1.0,st,.0))
g.add(box((cx-4.3,cy+1,5.2),(1.25,1.25,5.2),st,.04),rev([(1.95,0),(.02,5.2)],mat('#6D7687',.8,0,.2,4),4,(cx-4.3,cy+1,10.4),False));g.k[-1].rotation_euler=(0,0,0)
def win(x,y,z,w,h,m): 
    P=arch(w,h);o=prism(P,-.03,.02,m,0);o.location=(x,y,z);f=prism([(p[0]*1.2,p[1]*1.08-.04) for p in P],.0,.06,LIME,.01);f.location=(x,y,z);C.add(o,f)
win(cx,cy-1.14,0,1.5,2.9,WG);win(cx-2.0,cy-1.02,1.6,.7,2.2,WG2);win(cx+2.0,cy-1.02,1.6,.7,2.2,WG2);win(cx-4.3,cy-.27,7.6,1.1,2.0,WG);win(cx-4.3,cy-.27,3.4,.6,1.7,WG2)
for i in range(8): o=ball(.24,[WG,WG2][i%2],(cx+.62*cos(i*TAU/8),cy-1.14,5.0+.62*sin(i*TAU/8)),12,(1,.25,1));g.add(o)
g.add(ball(.3,WG,(cx,cy-1.14,5.0),14,(1,.25,1)));o=rev([(.98,-.05),(1.12,-.05),(1.12,.05),(.98,.05)],LIME,40);o.rotation_euler=(pi/2,0,0);o.location=(cx,cy-1.14,5.0);g.add(o)
bell=rev([(.42,0),(.36,.10),(.26,.42),(.15,.58),(.02,.62)],RIM,24);BE=[C.add(bell)];BE[0].location=(cx-4.3,cy-.6,8.1)
def tree(x,y,s):
    g.add(rev([(.12*s,0),(.10*s,.5*s)],WOODR,10,(x,y,0)))
    for k in range(4): g.add(rev([((1.15-.24*k)*s,(.45+.62*k)*s),(.05,(1.55+.62*k)*s)],mat('#2F5B4C',.9,0,.6,9),18,(x,y,0)));
for x,y,s in((9.2,11,1.4),(10.8,15,1.8),(-3.8,14,1.6),(-6.2,11,1.2)): tree(x,y,s)
CM=[Man(C,'plain',dress('#888888',i%3,shirt=c,trouser='#2C3442',hair='#3A261A'),(0,0,0),pi,True,1.) for i,c in enumerate(('#7A5A6B','#4F6A86','#8A6A48','#5C7A66'))]
CH=Man(C,'ghutra',dress(THOBE,0),(-.35,-1.9,0),pi+.28,False,1.)
SN=Grp();sb=ball(.022,mat('#FFFFFF',.9,0,0,9,.5),n=6);sb.location=(0,0,-50);SN.k.append(sb);SF=[SN.add(link(bpy.data.objects.new('s',sb.data))) for i in range(260)]
# ================= set D: the open sky =================
Dg=Grp();Dg.add(box((0,100,-.1),(300,200,.1),mat('#8E8AA0',.95,0,.5,.6),0),*[ball(1,mat('#5D5F86',1,0,.3,3),(x,y,-.3),40,(w,w*.5,h)) for x,y,w,h in((-60,150,70,9),(50,170,90,13),(5,190,120,8),(110,140,50,8),(-120,170,70,14))]);DH=Man(Dg,'ghutra',dress(THOBE,0),(0,0,0),pi,False,1.)
SG=Grp();sm=lamp('#FFF0D8');glow(sm,7);s0=ball(.10,sm,n=6);s0.location=(0,0,-60);SG.k.append(s0)
for i in range(520): a=rnd(i)*TAU;e=.03+rnd(i+900)*1.3;R_=260;q=inst(s0,(R_*cos(e)*cos(a),R_*cos(e)*sin(a),R_*sin(e)),.8+2.6*rnd(i+50)**4);SG.add(q)
# ================= set E: the city of words =================
E=Grp();g=E;V_=['قل هو الله أحد','الله الصمد','لم يلد ولم يولد','ولم يكن له كفوا أحد'];VT=[[23.15,23.55,23.75,24.15],[25.8,26.15],[28.1,28.35,28.9,29.25],[29.8,30.1,30.45,30.65,31.1]];WL=[];y=0;H_=[3.8,3.6,3.7,3.5];PLZ=mat('#46616A',.8,0,.22,2.2);PLS=mat('#7F969A',.9,0,0)
for j,v in enumerate(V_):
    mt=[word_lamp() for _ in v.split(' ')];ob,lo,hi=line_(v,width=[41,34,42,43][j],h=H_[j],mats=mt,bev=.10);y-=hi
    for o in ob:o.location=(0,y,0);E.add(o)
    WL.append(mt);y+=lo-3.2
YB=y+3.2;YM=YB/2
g.add(box((0,YM,-.1),(260,260,.1),PLZ,0))
for i in range(-26,27): g.add(box((i*3.,YM,.0),(.03,90,.004),PLS,0),box((0,YM+i*3.,.0),(80,.03,.004),PLS,0))
EM_=[]
for r in range(4):
    for i in range(9): m=Man(E,['ghutra','kufi','ghutra'][(i+r)%3],dress(robes[(i*2+r)%5],(i+r)%3),((i-4)*1.12,YB-5.4-r*1.9,0),pi,not(r==3),1.);EM_.append(m)
for r in range(4): g.add(box((0,YB-5.3-r*1.9,.012),(5.4,.72,.012),mat('#8E2A35',.95,0,.3,20),0))
# ================= set R: the reader by a curved wall =================
Rg=Grp();g=Rg;ob,lo,hi=line_('الله',width=26,h=9,mats=LIME,bev=.12);RWL=ob
g.add(box((0,0,-.1),(60,60,.1),FLOOR,0))
wl=[(6.4*sin(a),4.6-6.4*cos(a)*.62) for a in np.linspace(-1.25,1.25,40)];[bpy.data.objects.remove(o) for o in ob]
g.add(mesh([(x,7-y_,z) for z in(0,9) for x,y_ in wl],[(i,i+1,i+41,i+40) for i in range(39)],LIME,True))
for z in(1.5,3.,4.5,6.,7.5): g.add(tube([(x*.998,7-y_-.004,z) for x,y_ in wl],.010,SEAM,4))
RM=Man(Rg,'ghutra',dress(THOBE,0),(0,3.2,0),.35,False,1.);RB,ro=openbook(mat('#FFF8E8',.7,0,0,9,.35));[Rg.k.append(o) for o in ro];RB.parent=Rg.o
# ================= set G: the hall of the Book =================
G_=Grp();g=G_;g.add(box((0,-2,-.1),(14,12,.1),FLOOR,0),box((0,5,6),(14,.3,6),LIME,0))
for k in range(5): w=5.6-k*.62;h=8.2-k*.62;P=arch(w,h,26);P2=arch(w-.62,h-.62,26);n=len(P);g.add(mesh([(x,4.7-.10*(5-k)+.0,z) for x,z in P]+[(x,4.7-.10*(5-k),z) for x,z in P2]+[(x,4.7-.10*(4-k),z) for x,z in P2],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(1,n)]+[(n+i,n+(i+1)%n,2*n+(i+1)%n,2*n+i) for i in range(1,n)],[LIME,LIME2][k%2]))
g.add(box((0,2.2,.18),(1.9,1.3,.18),LIME,.03),box((0,2.2,.50),(1.35,.95,.15),LIME2,.03))
for q in(-1,1): o=box((0,0,.42),(.62,.03,.55),WOODR,.01);o.location=(0,2.2,.62);o.rotation_euler=(q*.52,0,0);g.add(o)
PG=lamp('#FFD48A','#FFF8E8');GB,go=openbook(PG);GB.parent=G_.o;GB.location=(0,2.1,1.62);GB.scale=(3.1,)*3;GB.rotation_euler=(.50,0,0);G_.k.extend(go)
AY=Grp();AL=[];AMt=lamp('#FFB040','#E0A040')
for j,v in enumerate(V_):
    e=link(bpy.data.objects.new('ay',None));ob,lo,hi=line_(v,width=[2.6,1.9,2.7,2.9][j],h=.02,mats=AMt)
    for o in ob:o.parent=e;AY.k.append(o);o.visible_shadow=False
    AL.append(e)
# ================= set J: two carved walls =================
Jg=Grp();g=Jg;JW=[]
g.add(box((8,-6,-.1),(40,12,.1),FLOOR,0))
JV=[(['ومن أصدق','من الله','قيلا'],[[45.9,46.15],[46.62,46.86],[47.15]]),(['ومن أصدق','من الله','حديثا'],[[48.7,49.0],[49.42,49.68],[50.02]])]
for w,(ls,ts) in enumerate(JV):
    X=w*8.6;g.add(box((X,.4,6),(3.9,.4,7),LIME,.05));z=8.1
    for l,tt in zip(ls,ts):
        mt=[word_lamp() for _ in tt];k=len(l);wd={'ومن أصدق':6.0,'من الله':5.0}.get(l,3.9);ob,lo,hi=line_(l,width=wd,h=.16,mats=mt,bev=.012);z-=hi
        for o in ob:o.rotation_euler=(pi/2,0,0);o.location=(X,0,z);Jg.add(o)
        JW+=list(zip(mt,tt));z+=lo-.38
JM=Man(Jg,'ghutra',dress(THOBE,0),(1.7,-2.6,0),pi,False,1.)
DUM=box((0,0,-90),(.1,.1,.1),SEAM,0)
def linked(l,objs,mode='INCLUDE',block=True):
    c=bpy.data.collections.new('ll');[c.objects.link(o) for o in objs]
    for q in c.collection_objects: q.light_linking.link_state=mode
    l.light_linking.receiver_collection=c
    if not block: q=bpy.data.collections.new('none');q.objects.link(DUM);l.light_linking.blocker_collection=q
SETS=[A,SHA,MG_,CF,BL,B,BS,C,SN,Dg,SG,E,Rg,G_,AY,Jg]
SUN=bpy.data.lights.new('sun','SUN');SUN.angle=.012;SO=link(bpy.data.objects.new('sun',SUN))
BMO=[m.o for m,_ in BM];SO2=link(bpy.data.objects.new('sun2',bpy.data.lights.new('sun2','SUN')));SO2.data.angle=.05
HL=spot((1,.86,.68),60,.35);KM=[HE.o]+mo
linked(SO,BMO,'EXCLUDE');linked(SO2,BMO,'INCLUDE',False);linked(KEY,KM,'EXCLUDE');linked(PA,KM,'EXCLUDE');linked(PB,KM,'EXCLUDE');linked(HL,KM,'INCLUDE',False)
nt=W.node_tree;n=nt.nodes;L_=nt.links.new;lp=n.new('ShaderNodeLightPath');tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');L_(tc.outputs['Window'],sx.inputs[0]);mx=n.new('ShaderNodeMix');mx.data_type='RGBA';L_(sx.outputs['Y'],mx.inputs[0]);WC=[mx.inputs[6],mx.inputs[7]];m2=n.new('ShaderNodeMix');m2.data_type='RGBA';L_(lp.outputs['Is Camera Ray'],m2.inputs[0]);WA=m2.inputs[6];L_(mx.outputs[2],m2.inputs[7]);L_(m2.outputs[2],WB.inputs[0]);WB.inputs[1].default_value=1
# ================= shots: start, bottom, top, (ambient), (sun, energy), az, el, sets | camera a -> b : target, az, el, dist, lens, aperture
ct=(0,YM+1.5,0)
SH=[(0,'#20243A','#12162A',('#6F82B8',.16),('#FFFFFF',0),0,40,[A,SHA,CF],((.35,1.4,1.95),-10,3,8.6,42,.02),((.15,1.4,2.0),6,3,7.6,42,.02)),
(3.38,'#8A7F9C','#8A7F9C',('#8E9CD0',.30),('#FFD9A8',3.6),-14,31,[B,BS,CF,BL],((0,2.4,0),-12,46,17,48,.03),((0,3.6,0),10,38,14.5,48,.03)),
(7.1,'#7C86AC','#1B2548',('#8AA0D8',.34),('#A9BCF5',.55),-40,36,[C,SN],((-1.5,0,3.25),-24,1,9.6,42,.04),((.35,5,4.2),-3,2,18.4,36,.03)),
(14.15,'#E8A06C','#0D1536',('#7C90D0',.32),('#FFB98A',1.1),160,8,[Dg,SG],((0,0,2.2),0,-6,6.6,30,.01),((0,0,4.3),0,-15,8.2,26,.01)),
(16.12,'#D9B48C','#7E9CC0',('#A8B8DA',.42),('#FFC892',3.6),-52,30,[Rg],((0,3.2,1.35),-26,5,5.6,46,.035),((0,3.2,1.40),8,3,4.4,46,.035)),
(20.0,'#E9BE93','#6F93BE',('#A6B8E0',.42),('#FFCB98',3.5),-58,26,[E],None,None),
(32.25,'#0E1220','#0E1220',('#5F74B0',.10),('#FFFFFF',0),0,40,[G_],((0,2.2,2.5),-16,8,12.5,42,.03),((0,2.2,2.35),8,14,7.6,42,.03)),
(37.2,'#20243A','#12162A',('#6F82B8',.16),('#FFFFFF',0),0,40,[A,SHA,MG_],((.45,-1.2,1.75),14,2,5.6,44,.03),((.42,-1.2,1.72),-2,2,4.4,44,.03)),
(41.35,'#0E1220','#0E1220',('#5F74B0',.10),('#FFFFFF',0),0,40,[G_,AY],((0,2.5,3.7),0,11,10.6,38,.03),((0,2.6,4.0),0,3,11.8,38,.03)),
(45.72,'#C9A27C','#7E9CC0',('#A6B4DC',.40),('#FFC68C',3.0),-62,34,[Jg],None,None),
(50.8,'#20243A','#12162A',('#6F82B8',.16),('#FFFFFF',0),0,40,[A,SHA],((.15,1.4,2.0),-6,3,8.0,42,.02),((.1,1.2,1.95),4,3,7.0,42,.02))]
ST_=[K(s[0]) for s in SH]
def shot(t): return max(i for i in range(len(SH)) if t>=ST_[i]-1e-6)
cam=bpy.data.cameras.new('c');CA=link(bpy.data.objects.new('c',cam));S.camera=CA;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.clip_end=900;cam.dof.use_dof=True;CA.rotation_mode='QUATERNION'
def camera(f,i):
    t=f/FPS;b=ST_[i+1] if i+1<len(SH) else FR/FPS;u=(t-ST_[i])/(b-ST_[i]);sh=.06
    if SH[i][8] is None and i==5: # rise over the city
        a=io(pr(t,K(20.9),K(24.3)));v=pr(t,ST_[5],K(20.9)+.5);p0=Vector((0,YB-7.6,2.3+.25*v));tg=p0.lerp(Vector(ct),io(cl(a*1.02)));e=math.radians(lerp(5,84,a**.9));az=math.radians(lerp(-16+6*v,0,a)+2.5*(pr(t,K(24.3),K(32.2))-.5)*0);d=math.exp(lerp(math.log(11-1.2*v),math.log(122),a));l=lerp(36,50,a);ap=.02;sh=lerp(.06,.02,a)
    elif SH[i][8] is None: # along the walls
        a=io(pr(t,K(47.75),K(48.85)));tg=Vector((lerp(0,8.6,a),0,4.35));az=math.radians(lerp(-10+6*u,-8+8*u,a));e=math.radians(-2);d=15.2-1.4*u;l=44;ap=.02
    else:
        k=eo(cl(u))*.35+u*.65;P,Q_=SH[i][8:10];tg=Vector(P[0]).lerp(Vector(Q_[0]),k);az,e,d,l,ap=[lerp(p,q,k) for p,q in zip(P[1:],Q_[1:])];az,e=math.radians(az),math.radians(e)
    CA.location=tg+Vector((sin(az)*cos(e),-cos(az)*cos(e),sin(e)))*d
    if CA.location.z<.25: CA.location.z=.25
    cam.lens=l;cam.shift_y=sh;cam.dof.focus_distance=(tg-CA.location).length*.985;cam.dof.aperture_fstop=l/1000/(2*ap);CA.rotation_quaternion=(tg-CA.location).to_track_quat('-Z','Y')
def keycam(f):
    i=shot(f/FPS);CA.animation_data_clear()
    for q in(f-1,f,f+1):
        camera(q,i);[CA.keyframe_insert(w,frame=q) for w in('location','rotation_quaternion')]
    camera(f,i)
def confetti(t,x0,x1,y0,y1,h,n=170,s=1.):
    for i,o in enumerate(CO_):
        z=h-((rnd(i)*h+t*(.9+.8*rnd(i+300)))%h);o.location=(lerp(x0,x1,rnd(i+40))+.25*sin(t*2+i),lerp(y0,y1,rnd(i+80)),z);o.rotation_euler=(t*4+i,t*3+i*2,i);o.scale=(s if i<n else .001,)*3
LIVE=[None]
def stage(i):
    # only what the shot needs stays in the scene: much less to hand to the renderer
    if LIVE[0]==i: return
    LIVE[0]=i
    for s in SETS:
        on=s in SH[i][7]
        for o in s.k:
            here=o.name in S.collection.objects
            if on and not here: S.collection.objects.link(o)
            elif here and not on: S.collection.objects.unlink(o)
def update(t):
    i=shot(t);c=SH[i];stage(i);WC[0].default_value=(*lin(c[1]),1);WC[1].default_value=(*lin(c[2]),1);amb=[q*c[3][1] for q in lin(c[3][0])];SUN.color=lin(c[4][0]);SUN.energy=c[4][1];az,el=c[5],c[6]
    for s in SETS: s.show(s in c[7])
    for l in(KEY,PA,PB,HL): l.data.energy=0
    SO2.data.energy=2.6 if i==1 else 0;SO2.data.color=lin('#FFDDB4')
    glow(WG,5);glow(WG2,2.2);s=t-ST_[i]
    if i==0:
        aim(KEY,(1.0,-4.9,.80),(-.1,3.4,2.4));KEY.data.energy=1700;aim(HL,(2.6,-4.2,3.4),(.45,-1,1));HL.data.energy=330;p=.5+.5*sin(t*7);aim(PA,(-6,-2,1.2),(0,3.4,3));aim(PB,(6.5,-2,1.6),(0,3.4,3));PA.data.energy=520+420*p;PB.data.energy=520+420*(1-p)
        HE.o.location=(.45,-1.0,0);R=breath(t);R[4]=rot(-.10,-.22+.10*sin(t*1.3),0);HE.set(R)
        R,h=party(t,0,1.,io(ramp(t,1.95,2.5)));SM.o.location=(.45,-1.0,0);SM.set(R,h);SM.wear(1.15);FH.hide_render=True;confetti(t,-4,4,-2.,2.8,7,110,1.5)
    if i==1:
        for j,(m,sh) in enumerate(BM):
            x,y=BP[j];y+=.75*s;R,h=walk(t*6.4+j*1.7,.85);R[4]=rot(.05,0,0);m.o.location=(x,y,0);m.set(R,h);R,h=party(t,j);sh.o.location=(x,y,0);sh.set(R,h);sh.wear(1.2)
        confetti(t,-6,6,-6,12,5,170,1.9)
        for j,e in enumerate(BO): e.location=((rnd(j+3)*2-1)*5.2+.2*sin(t+j),-4+13*rnd(j+13),.9+3.2*rnd(j+23)+.55*s);
        PA.data.energy=0
    if i==2:
        u=io(ramp(t,9.6,13.2));CH.set({**breath(t),4:rot(-.28,-.5*u,0)})
        for j,m in enumerate(CM):
            R,h=walk(t*5.6+j*2,.7);m.o.location=(4.6+[-.55,.6,-.3,.8][j],2.2+j*2.2+.8*s,0);m.set(R,h)
        for j,o in enumerate(SF): z=9-((rnd(j)*9+t*(.45+.4*rnd(j+9)))%9);o.location=(-7+16*rnd(j+20)+.3*sin(t*.8+j),-5+17*rnd(j+60)**1.5,z);o.scale=(.7+.9*rnd(j+5),)*3
        BE[0].rotation_euler=(0,.35*sin(t*3.4),0)
    if i==3:
        R=breath(t);R[4]=rot(-.42*io(cl(s/1.2)),0,0);DH.set(R);glow(sm,7*(.6+.4*cl(s)))
    if i==4:
        R=hold(t,.42);R[5]=rot(-.42,0,-.10);R[8]=rot(-.42,0,.10);R[6]=rot(-1.0,0,-.62);R[9]=rot(-1.0,0,.62);RM.set(R);a=.35;d=.47;RB.location=(sin(a)*d,3.2-cos(a)*d,1.13+.004*sin(t*1.7));RB.rotation_euler=(.45,0,a);RB.scale=(.82,)*3;az=lerp(-60,-40,cl(s/4))
    if i==5:
        for j,m in enumerate(EM_): m.set(pray(t+j*.37,.36))
        for mt,tt in zip(WL,VT):
            for m,q in zip(mt,tt): u=io(pr(t,K(q)-.08,K(q)+.30));gild(m,u,.22+.35*max(0,1-abs(t-K(q)-.3)/.5))
        az=lerp(-64,-38,pr(t,ST_[5],K(32.2)));el=lerp(20,34,pr(t,ST_[5],K(32.2)))
    if i in(6,8):
        aim(KEY,(-1.6,-3.2,10.5),(0,2.6,1.2));KEY.data.energy=4200;KEY.data.spot_size=math.radians(44);glow(PG,.35+.9*(io(cl(s/2)) if i==6 else 1));aim(PA,(5,-5,5),(0,5,4));PA.data.color=(.35,.5,1);PA.data.energy=150
        if i==8:
            glow(AMt,1.5)
            for j,e in enumerate(AL):
                u=pr(t,K(41.55)+j*.5,K(41.55)+j*.5+2.4);v=eo(u);e.location=(.25*sin(j*2.1)*(1-u),lerp(2.0,3.6,v),lerp(1.75,6.75-j*1.05,v));e.rotation_euler=(lerp(.5,pi/2,io(cl(u*2.2))),0,.22*sin(j*1.7+t*.6)*(1-v));e.scale=(max(.001,lerp(.35,1.55,v)*cl(u*8)),)*3
    else: PA.data.color=(1,.12,.45);KEY.data.spot_size=math.radians(75)
    if i==7:
        aim(KEY,(-1.3,-5.9,1.05),(.6,3.4,2.4));KEY.data.energy=1700;aim(HL,(-2.6,-5.0,3.2),(0,-1.2,1.1));HL.data.energy=360;PB.data.energy=130;PA.data.energy=130;aim(PA,(-6,-2,1.2),(0,3.4,3));aim(PB,(6.5,-2,1.6),(0,3.4,3))
        HE.o.location=(0,-1.2,0);HE.o.rotation_euler=(0,0,0);R=hold(t,.12);HE.set(R);MU.location=(0,-1.2-.33,1.17);MU.rotation_euler=(pi/2+.02,0,0);MU.scale=(.95,)*3
        SM.o.location=(0,-1.2,0);SM.o.rotation_euler=(0,0,0);SM.set(R);SM.wear(1.15);FH.hide_render=True
    if i!=7: HE.o.rotation_euler=SM.o.rotation_euler=(0,0,pi)
    if i==9:
        for m,q in JW: u=io(pr(t,K(q)-.06,K(q)+.3));gild(m,u,.30)
        a=io(pr(t,K(47.75),K(48.85)));JM.o.location=(lerp(1.9,7.0,a),-2.7,0);v=4*a*(1-a);R,h=walk(t*7.5,.9*min(1,v*1.4));JM.o.rotation_euler=(0,0,pi-1.45*min(1,v*1.6));R[4]=rot(-.30*(1-v),0,0);JM.set(R,h);az=lerp(-66,-44,s/5)
    if i==10:
        aim(KEY,(1.0,-4.9,.80),(-.1,3.4,2.4));aim(HL,(2.6,-4.2,3.4),(.35,-1,1));HL.data.energy=330;u=io(pr(t,K(51.9),K(52.6)));KEY.data.energy=1500+300*u;q=1-u;aim(PA,(-6,-2,1.2),(0,3.4,3));aim(PB,(6.5,-2,1.6),(0,3.4,3));PA.data.energy=520*q;PB.data.energy=520*q
        HE.o.location=(.35,-1.0,0);R=breath(t);R[4]=rot(.38*io(ramp(t,51.0,51.8)),0,0);HE.set(R);C0,h=party(t,0,q);C0[4]=rot(.38*u,0,.14*sin(t*8)*q);SM.o.location=(.35,-1.0,0);SM.set(C0,h);f=pr(t,K(52.0),K(52.75));SM.wear(1.15 if f<=0 else 0);FH.hide_render=f<=0;FH.scale=(1.15,)*3;FH.location=(.35+.75*f,-1.0,max(.14,1.72+.55*f-2.2*f*f));FH.rotation_euler=(0,1.75*min(1,f*1.3),0)
    WA.default_value=(*amb,1);a,e=math.radians(az),math.radians(el);SO2.rotation_euler=SO.rotation_euler=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e))).to_track_quat('Z','Y').to_euler()
if __name__=='__main__':
    out=os.path.abspath(sys.argv[1]);os.makedirs(out,exist_ok=True);Z=sys.argv[2];L=[int(round(float(x)*FPS)) for x in Z[2:].split(',')] if Z.startswith('t=') else list(range(*map(int,sys.argv[2:5])))
    from timing import H0,H1
    for f in L:
        if H0<f<H1 and (f-H0)%3 and not Z.startswith('t='): continue # the camera rests there: fill.py blends the light
        n_=f'{f:04d}';p=f'{out}/{n_}.exr'
        if os.path.exists(p) and not Z.startswith('t='): continue
        t0=time.time();keycam(f);S.frame_set(f);update(f/FPS);S.render.filepath=out+'/tmp%d_'%os.getpid()+n_+'.exr';bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,p);print('F',n_,round(time.time()-t0,1),file=sys.stderr,flush=True)
