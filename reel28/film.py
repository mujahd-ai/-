# the Ramadan train.  python3 film.py <dir> <start> <stop> <step> [scale] [samples]  or  t=1.2,3.4
from kit import *
import kit
from timing import T as K,FR
k=K;MS_=.62
ramp=lambda t,a,b:pr(t,K(a),K(b));on=lambda t,a,b:K(a)<=t<K(b)
RIM=mat('#C98F3A',.3,1.,.03,30);BRN=mat('#8A4F2B',.5,0,.2,18);BRND=mat('#5C3119',.55,0,.2,18);TEAL=mat('#1C5A57',.5,0,.06,14,0,.3);CREAM=mat('#F3E8D2',.7);PLAT=mat('#C9B79C',.85,0,.3,3);LINE=mat('#E9B949',.6);IRON=mat('#23282E',.45,.6,.05,20);GRY=mat('#5D636B',.7,0,.12,8);GRYD=mat('#3C4149',.7,0,.12,8);GRW=mat('#22262C',.35)
def img(name,w,h,rough=.6,em=0.):
    m=bpy.data.materials.new('c');m.use_nodes=True;n=m.node_tree.nodes;t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+f'/assets/{name}.png');p=n['Principled BSDF'];L=m.node_tree.links.new;L(t.outputs[0],p.inputs['Base Color']);L(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=em;p.inputs['Roughness'].default_value=rough
    o=mesh([(-w/2,0,-h),(w/2,0,-h),(w/2,0,0),(-w/2,0,0)],[(0,1,2,3)],m);u=o.data.uv_layers.new(name='u');[setattr(u.data[q],'uv',c) for q,c in enumerate(((0,0),(1,0),(1,1),(0,1)))];return o
def xprism(P,x0,x1,m,bev=.02):
    n=len(P);return mesh([(x0,y,z) for y,z in P]+[(x1,y,z) for y,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m,False,bev)
def mv(o,p,rz=None): 
    o.location=p
    if rz is not None:o.rotation_euler=(0,0,rz)
    return o
S.render.motion_blur_shutter=.28
# ---- the book, closed, with a gold frame
def mushaf(sc=1.):
    c=mat('#0E5C48',.4,0,.04,30,0,.4);o=[box((0,0,.05),(.17,.23,.05),CREAM,.004),box((0,0,.105),(.185,.245,.010),c,.006),box((0,0,-.005),(.185,.245,.010),c,.006),box((-.18,0,.05),(.010,.245,.062),c,.006)]
    for a,b,h in((.150,.205,.004),(.128,.183,.0045)): o.append(tube([(-a,-b,.117),(a,-b,.117),(a,b,.117),(-a,b,.117),(-a,-b,.117)],h,RIM,5))
    for i in range(8): q=ball(.045,RIM,(.055*cos(i*TAU/8),.055*sin(i*TAU/8),.115),8,(1,.42,.12));q.rotation_euler=(0,0,i*TAU/8);o.append(q)
    o.append(ball(.035,RIM,(0,0,.116),10,(1,1,.25)))
    e=bpy.data.objects.new('m',None);link(e)
    for q in o:q.parent=e
    e['k']=1;return e,o
def openbook(g,at,sc=1.,rx=0):
    e=link(bpy.data.objects.new('b',None));e.location=at;e.scale=(sc,)*3;e.rotation_euler=(rx,0,0);V=[];n=9
    pg=[(x,.05*sin(min(1,abs(x)/.26)*pi)*.9+.012) for x in np.linspace(-.27,.27,2*n+1)];V=[(x,-.19,z) for x,z in pg]+[(x,.19,z) for x,z in pg];m=len(pg);a=mesh(V,[(i,i+1,i+1+m,i+m) for i in range(m-1)],mat('#FFF8E8',.7,0,0,9,.12),True);b=box((0,0,0),(.285,.205,.008),mat('#0E5C48',.4,0,0),.004)
    for q in(a,b):q.parent=e;g.k.append(q)
    e.parent=g.o;return e
def stand_(g,x,y,z,s=1.):
    for q in(-1,1): o=box((0,0,.15),(.22*s,.012,.2*s),WOOD,.006);o.location=(x,y,z);o.rotation_euler=(q*.55,0,0);g.add(o)
# ================= the train =================
wG=lamp('#FFC98A','#F3E2C2');HL=lamp('#FFE3A0','#FFF2D0')
class Car:
    L=4.3
    def __init__(s,kind,x=0):
        g=s.g=Grp();s.kind=kind;l=s.L/2-.12;R=[(1.02*cos(a),1.72+.36*sin(a)) for a in np.linspace(0,pi,16)]
        g.add(xprism(R,-l-.08,l+.08,TEAL,.02),box((0,0,1.70),(l+.10,1.05,.035),RIM,.01),box((0,0,-.02),(l,.98,.09),TEAL,.02),box((0,0,-.12),(l,.94,.04),RIM,.01),box((0,.94,.85),(l,.04,.86),wG,.0),box((0,.89,.34),(l,.02,.27),WOOD,.01),box((0,.87,.62),(l,.03,.018),RIM,.006),box((0,.89,1.62),(l,.02,.05),WOOD,.01),*[box((q*l/3,.885,.98),(.022,.02,.62),WOOD,.006) for q in(-2,-1,0,1,2)],box((0,0,.075),(l-.02,.93,.006),mat('#7B1F2B',.9,0,.3,30),0))
        for x_ in(-l+.03,l-.03): g.add(box((x_,0,.85),(.03,.95,.85),CREAM,.01))
        dr=kind=='door';XS=[-l,-l/3,l/3,l] if not dr else [-l,-.52,.52,l]
        for a,b in zip(XS,XS[1:]):
            if dr and abs(a+b)<.01: g.add(box((0,-.99,.055),(.5,.06,.02),RIM,.01));continue
            g.add(box(((a+b)/2,-.96,.25),((b-a)/2,.045,.25),TEAL,.01),box(((a+b)/2,-1.0,.50),((b-a)/2,.05,.022),RIM,.006),box(((a+b)/2,-1.008,.25),((b-a)/2-.14,.008,.13),RIM,.004),box(((a+b)/2,-1.016,.25),((b-a)/2-.165,.008,.105),TEAL,.003))
        for a,b in zip(XS,XS[1:]):
            w=b-a;h=.44;A=[(a,1.70),(b,1.70),(b,1.18)]+[(a+w/2+w/2*.94*cos(q),1.20+h*sin(q)**.8) for q in np.linspace(0,pi,18)]+[(a,1.18)];g.add(prism(A,-1.0,-.93,TEAL,.0));g.add(tube([(a+w/2+w/2*.94*cos(q),-1.005,1.20+h*max(0,sin(q))**.8) for q in np.linspace(0,pi,18)],.018,RIM,5))
        for x_ in XS: g.add(box((x_*(1-.02),-.96,.85),(.05,.05,.86),TEAL,.012),rev([(.035,0),(.035,.04),(.018,.07),(.018,.60),(.035,.63),(.035,.67)],RIM,10,(x_*(1-.02),-1.03,.52)))
        for x_ in(-1.35,-.75,.75,1.35): 
            o=rev([(.001,-.05),(.20,-.05),(.235,-.04),(.235,.04),(.20,.05),(.001,.05)],IRON,22);o.rotation_euler=(pi/2,0,0);o.location=(x_,-.80,-.24);g.add(o);o=rev([(.001,.0),(.10,.0),(.11,.03),(.001,.05)],RIM,16);o.rotation_euler=(pi/2,0,0);o.location=(x_,-.85,-.24);g.add(o)
        g.add(box((l+.14,0,.0),(.14,.12,.05),IRON,.01))
        s.lan=hang(g,LANT,(-.72 if dr else 0,-.15,1.70),.42);s.p=pt((0,-.35,1.35),AMB,.18);g.add(s.p)
        f=getattr(s,'k_'+kind,None);s.men=[]
        if f:f(g)
    def man(s,g,kind,d,x,y,f,fn,sit=0): m=Man(g,kind,d,(x,y,.08+sit),f,False,MS_);s.men.append((m,fn));return m
    def k_door(s,g):
        for x in(-1.32,1.32): g.add(box((x,.55,.30),(.55,.24,.05),mat('#A3323E',.9,0,.2,20),.03),box((x,.78,.55),(.55,.05,.24),mat('#A3323E',.9,0,.2,20),.03),box((x,.55,.17),(.5,.2,.09),WOODD,.01))
        s.man(g,'kufi',dress('#0F6B52',1),1.3,.35,-.5,lambda t:breath(t,2))
    def k_quran(s,g):
        for x in(-1.0,.95): stand_(g,x,-.28,.08+.10,1.1);openbook(g,(x,-.30,.08+.44),.95,.5)
        s.man(g,'ghutra',dress('#F4EFE4',0),-1.0,.22,0,lambda t:pray(t,.55));s.man(g,'kufi',dress('#0F6B52',1),.95,.22,0,lambda t:pray(t+1,.55))
    def k_pray(s,g):
        for i,x in enumerate((-1.3,-.45,.4,1.25)): g.add(box((x,-.05,.088),(.27,.62,.006),[EM,mat('#8C2F3A',.9),EM,mat('#2C4F7C',.9)][i],0));s.man(g,['ghutra','kufi'][i%2],dress(['#F1ECE0','#DAD3C2','#EDE7DA','#8E9AA3'][i],i%3),x,.2,.0,lambda t,i=i:pray(t+i*.2,.35))
    def k_charity(s,g):
        s.man(g,'ghutra',dress('#F4EFE4',2,'#C8453A'),-.62,0,pi/2,lambda t:give(t));s.man(g,'kufi',dress('#6E8B7E',1),.62,0,-pi/2,lambda t:give(t+.6))
        for a,b,c in((0,0,.70),): 
            for q in(box((0,0,0),(.17,.15,.13),mat('#D8A24A',.7),.02),box((0,0,.0),(.178,.03,.135),EM,.005),box((0,0,.0),(.03,.158,.135),EM,.005)): q.location=(a,b,c);g.add(q)
        for x,z in((-1.6,.22),(-1.6,.50),(1.6,.22)): g.add(box((x,.3,z),(.2,.2,.13),mat('#C98F4A',.8),.02))
    def k_iftar(s,g):
        g.add(box((0,-.1,.40),(1.2,.36,.025),WOOD,.01));[g.add(box((x,-.1,.24),(.04,.25,.15),WOODD,.01)) for x in(-.9,.9)];d=mat('#5A2E16',.5,0,.3,30)
        for x in(-.8,0,.8):
            g.add(rev([(.0,.43),(.16,.43),(.19,.47)],RIM,24,(x,-.12,0)));[g.add(ball(.035,d,(x+.10*rnd(i)*cos(i*2.4),-.12+.10*rnd(i)*sin(i*2.4),.47+.03*(1-rnd(i))),8,(1.5,1,1))) for i in range(9)];g.add(rev([(.04,.43),(.05,.55)],mat('#E8F1F4',.2),14,(x+.33,-.2,0)))
        for i,x in enumerate((-1.0,0,1.0)): s.man(g,['kufi','ghutra','ghutra'][i],dress(['#E4DCCB','#F4EFE4','#C9BFA8'][i],i),x,.42,0,lambda t,i=i:dua(t+i,.75))
def pray(t,nod=.4): R=breath(t);R[5]=rot(-.30,0,-.24);R[8]=rot(-.30,0,.24);R[6]=rot(-.75,0,-1.05);R[9]=rot(-.75,0,1.05);R[4]=rot(nod,0,0);return R
def give(t): R=breath(t);w=.06*sin(t*2);R[5]=rot(-.95+w,0,0);R[8]=rot(-.95+w,0,0);R[6]=rot(-.45,0,0);R[9]=rot(-.45,0,0);R[4]=rot(.15,0,0);return R
def dua(t,a=1.): R=breath(t);w=.03*sin(t*1.6);R[5]=rot(lerp(0,-.75,a)+w,0,lerp(-.26,-.22,a));R[8]=rot(lerp(0,-.75,a)+w,0,lerp(.26,.22,a));R[6]=rot(lerp(-.2,-1.45,a),0,-.10*a);R[9]=rot(lerp(-.2,-1.45,a),0,.10*a);R[4]=rot(lerp(0,-.32,a),0,0);return R
LM=lamp('#FF9E2E');LANT=lantern(LM);[setattr(q,'location',(0,0,-60)) for q in LANT]
class Loco:
    def __init__(s):
        g=s.g=Grp();l=1.9;P=lambda r,h,z0:[(r*cos(a),z0+h*sin(a)) for a in np.linspace(0,pi,18)]
        g.add(box((-1.15,0,.85),(.72,1.0,.95),TEAL,.05),box((-1.15,0,1.84),(.84,1.12,.05),RIM,.02));b=rev([(.001,0),(.60,0),(.66,.05),(.66,2.0),(.60,2.12),(.30,2.2),(.001,2.22)],TEAL,40);b.rotation_euler=(0,pi/2,0);b.location=(-.5,0,.92);g.add(b)
        for x in(-.1,.6,1.3): q=rev([(.665,-.035),(.685,-.03),(.685,.03),(.665,.035)],RIM,40);q.rotation_euler=(0,pi/2,0);q.location=(x,0,.92);g.add(q)
        g.add(rev([(.14,0),(.14,.35),(.22,.48),(.24,.56),(.12,.56)],RIM,24,(1.2,0,1.52)),rev([(.17,0),(.17,.14),(.10,.24),(.02,.27)],RIM,24,(.35,0,1.54)),box((.45,0,.12),(1.75,.85,.16),TEAL,.03),box((.45,0,-.03),(1.8,.9,.03),RIM,.01))
        q=rev([(.001,0),(.24,0),(.27,.05),(.27,.10),(.25,.12)],RIM,30);q.rotation_euler=(0,pi/2,0);q.location=(1.70,0,.98);g.add(q);q=rev([(.23,.10),(.12,.15),(.001,.16)],HL,30);q.rotation_euler=(0,pi/2,0);q.location=(1.70,0,.98);g.add(q)
        c=crescent(.30,.07,RIM,(0,0,0));c.rotation_euler=(0,-.55,0);c.location=(-1.1,0,2.26);g.add(c)
        cow=mesh([(1.7,-.8,.1),(1.7,.8,.1),(2.25,0,-.28),(1.7,-.8,-.28),(1.7,.8,-.28),(2.0,0,.05)],[(0,3,2,5),(1,5,2,4),(0,5,1)],RIM);g.add(cow);windows(g,[(-1.15,-1.0,.95,0)],wG,RIM,.62,.62)
        for x,r in((-1.2,.40),(-.25,.40),(.70,.40),(1.45,.24)):
            for y in(-.86,): o=rev([(.001,-.04),(r*.86,-.04),(r,-.035),(r,.035),(r*.86,.04),(r*.80,.02),(.001,.02)],IRON,30);o.rotation_euler=(pi/2,0,0);o.location=(x,y,-.36+r);g.add(o);o=rev([(r*.78,.0),(r*.82,.02),(r*.86,.0)],RIM,30);o.rotation_euler=(pi/2,0,0);o.location=(x,y-.04,-.36+r);g.add(o);o=ball(r*.22,RIM,(x,y-.04,-.36+r),12);g.add(o)
        g.add(box((-.05,-.95,.02),(1.0,.025,.035),RIM,.01));s.p=pt((2.3,0,.95),(1,.8,.45),.1);g.add(s.p)
def windows(g,L,m,frame,w=.34,h=.5):
    for x,y,z,a in L:
        P=arch(w,h);o=prism(P,-.02,.03,m,.0);f=prism([(p[0]*1.22,p[1]*1.1-.035) for p in P],-.0,.05,frame,.012)
        for q in(o,f): q.location=(x,y,z);q.rotation_euler=(0,0,a);g.add(q)
LO=Loco();CARS=[Car(q) for q in('door','quran','pray','charity','iftar')];TR=[LO]+CARS;OFF=[0]+[-4.35-4.55*i for i in range(5)]
def train(place):
    """place(d): (x,y,z,yaw) of a point d metres behind the front car"""
    for c,o in zip(TR,OFF): x,y,z,a=place(o);c.g.o.location=(x,y,z);c.g.o.rotation_euler=(0,0,a)
# ================= the station =================
ST=Grp();g=ST;YT=4.35
g.add(box((0,-.3,-.18),(26,3.45,.18),PLAT,.03),box((0,3.02,.004),(26,.07,.006),LINE,0),box((0,3.15,-.02),(26,.10,.03),IV2,.01))
for i in range(-13,14): g.add(box((i*1.6,-.5,.002),(.008,3.2,.003),mat('#A8977D',.9),0))
for x in(-7.5,-2.9,2.9,7.5):
    g.add(rev([(.16,0),(.13,.08),(.07,.16),(.055,2.75),(.11,2.86),(.11,2.92)],IRON,14,(x,1.9,0)));[g.add(tube([(x,1.9,2.35),(x+s*.25,1.9,2.55),(x+s*.62,1.9,2.88)],.025,IRON,6)) for s in(-1,1)]
g.add(box((0,1.9,2.98),(9,1.0,.05),TEAL,.02));[g.add(prism([(x-.2,0),(x+.2,0),(x,-.24)],0,.02,[CREAM,TEAL][i%2],0)) for i,x in enumerate(np.arange(-8.8,8.9,.4))];[setattr(o,'location',(0,.90,2.94)) for o in g.k[-45:]]
CAN=Grp()
for o in g.k[-45:]+[g.k[-46]]: g.k.remove(o);CAN.add(o)
sl=[hang(CAN,LANT,(x,1.9,2.9),.6) for x in(-6.2,-4.4,-1.6,1.6,4.4,6.2)];SP_=[pt((x,1.5,2.1),AMB,.25) for x in(-3.2,3.2)];[g.add(p) for p in SP_]
# track and dunes
TK=Grp();g=TK
for y in(-.55,.55): g.add(box((0,YT+y,-.55),(80,.035,.05),IRON,0))
sl_=box((0,0,0),(.12,1.0,.04),WOODD,.01);mv(sl_,(0,0,-60))
for i in range(-60,61): g.add(inst(sl_,(i*.62,YT,-.62)))
SAND=mat('#C78F62',.95,0,.5,2.2)
def dune(x,y): return (1.5*sin(x*.105+.8*sin(y*.09))+.8*sin(x*.21+y*.17+1)+1.1*sin(y*.13+2)+1.2)*cl((y-YT-1.4)/14)-.66-.25*cl((y-YT-1.2)/2)
nx,ny=240,60;X=np.linspace(-120,120,nx);Y=YT-2+np.linspace(0,1,ny)**1.7*95;DN=Grp();DN.add(mesh([(x,y,dune(x,y)) for y in Y for x in X],[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],SAND,True))
DN.add(mesh([(-120,-60,-.7),(120,-60,-.7),(120,YT-1.8,-.7),(-120,YT-1.8,-.7)],[(0,1,2,3)],SAND));PALM=[]
def palm(g,x,y,z,h=2.4):
    g.add(rev([(.10,0),(.07,h*.5),(.06,h)],WOODD,10,(x,y,z)))
    for q in range(10): a=q/10*TAU;g.add(tube([(x+r*cos(a),y+r*sin(a),z+h+.42*sin(min(1,r)*2.4)-.42*r*r) for r in np.linspace(0,1.15,8)],.045,mat('#2F7A4C',.8),5))
for x,y in((-13,9),(-11.5,10.5),(12,9.5),(27,11),(-30,9.5),(-42,11),(44,9),(-56,10),(-70,9.4),(-84,10.4),(60,10)): palm(DN,x,y,dune(x,y)-.1,2.2+.8*rnd(x))
# clock and board, hung on a post
CK_=Grp((-.0,1.0,0));g=CK_;FACE=mat('#FBF3E2',.5,0,0,9,.25)
g.add(rev([(.22,0),(.18,.10),(.09,.2),(.07,2.0),(.12,2.08)],IRON,16));q=rev([(.001,-.10),(.72,-.10),(.80,-.06),(.80,.06),(.72,.10),(.001,.10)],RIM,56);q.rotation_euler=(pi/2,0,0);q.location=(0,0,2.85);g.add(q)
q=rev([(.001,.0),(.70,.0)],FACE,56);q.rotation_euler=(pi/2,0,0);q.location=(0,-.108,2.85);g.add(q)
for i in range(12): a=i/12*TAU;w=.022 if i%3 else .036;o=box((0,0,.59),(w,.008,.055 if i%3 else .085),TEAL,.004);o.location=(0,-.115,2.85);o.rotation_euler=(0,a,0);g.add(o)
HH=box((0,0,.17),(.030,.010,.21),TEAL,.006);HM_=box((0,0,.24),(.020,.010,.30),RIM,.006);[g.add(h) for h in(HH,HM_)];HH.location=(0,-.128,2.85);HM_.location=(0,-.146,2.85);g.add(ball(.05,RIM,(0,-.15,2.85),12))
g.add(crescent(.20,.05,RIM,(0,0,3.90)),rev([(.03,0),(.02,.16)],RIM,10,(0,0,3.63)));g.add(box((0,-.12,1.56),(.93,.06,.55),IRON,.03),tube([(-.88,-.21,2.07),(.88,-.21,2.07)],.025,RIM))
DAY=[img(f'd{i}',1.74,1.0,.6,.35) for i in range(4)]
for i,o in enumerate(DAY): o.location=(0,-.185-.012*(4-i),2.07);g.add(o)
# ================= the case =================
CS=Grp((0,.9,0));g=CS;g.add(box((0,.0,.17),(.72,.45,.17),WOOD,.02),box((0,0,.345),(.76,.49,.02),WOODD,.01));CZ=.37
in_=mat('#1C5A57',.9,0,.1,30)
for c,h in(((0,0,CZ+.02),(.56,.36,.02)),((0,-.35,CZ+.13),(.56,.018,.13)),((0,.35,CZ+.13),(.56,.018,.13)),((-.55,0,CZ+.13),(.018,.36,.13)),((.55,0,CZ+.13),(.018,.36,.13))): g.add(box(c,h,BRN,.012))
g.add(box((0,0,CZ+.05),(.53,.33,.012),in_,0))
for x in(-.55,.55): [g.add(box((x,y,CZ+.13),(.035,.035,.135),RIM,.01)) for y in(-.345,.345)]
g.add(tube([(-.13,-.37,CZ+.15),(-.13,-.44,CZ+.13),(.13,-.44,CZ+.13),(.13,-.37,CZ+.15)],.02,BRND,8));[g.add(box((x,-.372,CZ+.2),(.05,.012,.045),RIM,.008)) for x in(-.33,.33)]
LID=Grp((0,.36,CZ+.26));LID.o.parent=CS.o;g=LID
for c,h in(((0,-.36,.055),(.56,.36,.015)),((0,-.71,.0),(.56,.018,.06)),((0,-.01,.0),(.56,.018,.06)),((-.55,-.36,0),(.018,.36,.06)),((.55,-.36,0),(.018,.36,.06))): g.add(box(c,h,BRN,.01))
g.add(box((0,-.36,.036),(.53,.33,.006),in_,0));[g.add(box((x,-.36,.073),(.03,.365,.006),BRND,.004)) for x in(-.33,.33)]
for x in(-.55,.55): [g.add(box((x,y,.01),(.035,.035,.065),RIM,.01)) for y in(-.70,-.02)]
IT=[]
def item(os_): e=link(bpy.data.objects.new('i',None));e.parent=CS.o;[setattr(o,'parent',e) for o in os_];CS.k.extend(os_);IT.append(e);return e
rg=mat('#A3323E',.9,0,.5,40);r1=rev([(.001,-.30),(.085,-.30),(.09,-.28),(.09,.28),(.085,.30),(.001,.30)],rg,24);r1.rotation_euler=(0,pi/2,0);rb=[]
for x in(-.2,.2): q=rev([(.092,-.02),(.096,0),(.092,.02)],RIM,24);q.rotation_euler=(0,pi/2,0);q.location=(x,0,0);rb.append(q)
item([r1]+rb+[tube([(s*.30,.05*sin(i),.05*cos(i)),(s*.37,.06*sin(i),.06*cos(i))],.006,CREAM,4) for s in(-1,1) for i in range(6)])
th=mat('#F4EFE4',.9,0,.25,14);item([box((0,0,0),(.20,.15,.035),th,.03),box((0,-.01,.045),(.19,.14,.015),th,.014),box((0,-.03,.066),(.035,.10,.004),IV2,.002)])
dt=mat('#5A2E16',.45,0,.3,30);item([rev([(.0,0),(.12,0),(.155,.06),(.15,.065),(.12,.012)],RIM,28)]+[ball(.032,dt,(.085*rnd(i+3)*cos(i*2.4)*1.1,.085*rnd(i+3)*sin(i*2.4)*1.1,.05+.045*(1-rnd(i+3))),8,(1.5,1,1)) for i in range(16)])
bm=mat('#C9772C',.25,0,0,9,0,.6);item([ball(.017,bm,(.12*cos(a)*(1+.12*sin(3*a)),.085*sin(a),0),8) for a in np.arange(33)/33*TAU]+[tube([(.12,0,0),(.17,-.02,0),(.23,-.03,0)],.007,EM,5)])
lm2=hang(CS,LANT,(0,0,0),.5);e=item([]);[setattr(o,'parent',e) for o in lm2]
mf,mo=mushaf();mf.parent=CS.o;CS.k.extend(mo);IT.append(mf)
CP=pt((0,-.1,CZ+.55),AMB,.12);CS.add(CP)
#        rest in the case                                hover
REST=[((-.02,.20,CZ+.13),(0,0,0)),((-.28,-.08,CZ+.11),(0,0,0)),((.34,-.16,CZ+.08),(0,0,0)),((.32,.03,CZ+.10),(0,0,.4)),((.41,.17,CZ+.36),(0,0,0)),((.03,-.08,CZ+.12),(0,0,.0))]
HOV=[((-.62,.10,1.10),(.3,.25,.5)),((-.55,-.12,1.62),(.3,.2,-.4)),((.56,-.10,1.05),(.15,-.1,0)),((.62,0,1.62),(1.2,.3,.5)),((.18,.12,2.02),(0,.1,0)),((0,-.05,1.36),(1.0,0,0))]
# hero and the case he carries
PE=Grp();HERO=Man(PE,'ghutra',dress('#F4EFE4',0),(0,1.75,0),0,False,MS_)
BG=Grp();g=BG;g.add(box((0,0,0),(.30,.085,.20),BRN,.02),*[box((x,0,0),(.022,.09,.204),BRND,.006) for x in(-.17,.17)],tube([(-.07,0,.2),(-.07,0,.26),(.07,0,.26),(.07,0,.2)],.014,BRND,6),*[box((x,0,z),(.03,.092,.03),RIM,.008) for x in(-.28,.28) for z in(-.18,.18)])
def handpos(m,R,j=7):
    T=[None]*17;O=[None]*17
    for i in range(17):
        q=R.get(i);q=np.eye(3) if q is None else q
        if men.P[i]<0:T[i]=q;O[i]=men.J[0].copy()
        else:p=men.P[i];T[i]=T[p]@q;O[i]=O[p]+T[p]@(men.J[i]-men.J[p])
    v=C3@(O[j]+T[j]@np.array([0,-.09,.02]))*MS_;a=m.o.rotation_euler[2];x,y,z=m.o.location;return (x+v[0]*cos(a)-v[1]*sin(a),y+v[0]*sin(a)+v[1]*cos(a),z+v[2])
# ================= the people of this world and their goods =================
WL=Grp();g=WL;POP=[]
def goods(os_,at,w): e=link(bpy.data.objects.new('p',None));e.parent=WL.o;e.location=at;[setattr(o,'parent',e) for o in os_];WL.k.extend(os_);POP.append((e,w));return e
gb=mat('#F0B83A',.22,1.,.02,20);bar=lambda c:prism([(c[0]-.13,c[2]),(c[0]+.13,c[2]),(c[0]+.095,c[2]+.085),(c[0]-.095,c[2]+.085)],c[1]-.055,c[1]+.055,gb,.008)
goods([bar(((j-(3-i)/2)*.28,q*.13,i*.088)) for i in range(4) for j in range(4-i) for q in range(2)],(-2.35,.55,0),.05)
mny=mat('#4F8F5B',.8,0,.2,30);bn=mat('#EFE8D0',.8);goods(sum([[box(((i%3-1)*.27,(i//3%2)*.17,.04+.075*(i//6)),(.125,.075,.034),mny,.006),box(((i%3-1)*.27,(i//3%2)*.17,.04+.075*(i//6)),(.03,.077,.0352),bn,.002)] for i in range(24)],[]),(-1.55,.75,0),.15)
def bag(c,h=.42,w=.17):
    m=mat(c,.6);return [box((0,0,h/2),(w,.09,h/2),m,.008)]+[tube([(-.06,y,h),(-.05,y,h+.10),(.05,y,h+.10),(.06,y,h)],.008,WHITE,5) for y in(-.05,.05)]
for i,(c,x,y,h) in enumerate((('#D8433B',-.75,.35,.44),('#2E74C9',-.38,.62,.56),('#E8B02E',-.10,.30,.36),('#8A47B8',.22,.66,.50),('#1F9E8E',.42,.30,.40))): goods(bag(c,h),(x,y,0),.25+.06*i)
def car(c):
    m=mat(c,.2,.2,0,9,0,1.);gl=mat('#16202A',.08);P=[(-.80,.14),(.80,.14),(.83,.26),(.74,.36),(.36,.40),(.16,.58),(-.32,.60),(-.56,.42),(-.80,.38)];o=[prism(P,-.33,.33,m,.05),prism([(.30,.41),(.13,.55),(-.29,.57),(-.48,.42)],-.335,.335,gl,.01),box((.80,0,.27),(.03,.24,.025),HLW,.005)]
    for x in(-.5,.5):
        for y in(-.33,.33): w=rev([(.001,-.05),(.09,-.05),(.15,-.05),(.155,0),(.15,.05),(.09,.05),(.001,.05)],IRON,22);w.rotation_euler=(pi/2,0,0);w.location=(x,y,.15);o.append(w);w=rev([(.001,-.055),(.085,-.055),(.09,0)],WHITE,14);w.rotation_euler=(-pi/2 if y>0 else pi/2,0,0);w.location=(x,y,.15);o.append(w)
    return o
HLW=lamp('#FFF3D0');glow(HLW,4);goods(car('#D2322E'),(1.55,.72,0),.5)
def suit(c,z,w=.32): m=mat(c,.5,0,.1,18);return [box((0,0,z+.13),(w,.13,.125),m,.03),box((0,-.135,z+.13),(.05,.012,.02),RIM,.004)]
goods(suit('#3A4B7A',0,.36)+suit('#B0563B',.26,.32)+suit('#3D7A62',.52,.28)+suit('#C99A3C',.78,.23),(2.55,.55,0),.6)
tv=goods([box((0,0,.42),(.50,.03,.30),IRON,.01),box((0,-.032,.42),(.47,.004,.27),lamp('#2B6CB8','#1B3D66'),0),box((0,0,.06),(.16,.10,.05),IRON,.01)],(-3.2,.9,0),.1)
WM=[Man(g,'plain',dress('#888888',0,shirt='#C24A5A',trouser='#23283A',hair='#2B1C14'),(-1.95,1.45,0),.1,False,MS_),Man(g,'ghutra',dress('#C9BFA8',1,'#C8453A'),(-.45,1.45,0),-.1,False,MS_),Man(g,'plain',dress('#888888',2,shirt='#2E7F8C',trouser='#3A2F28',hair='#1A1210'),(.75,1.5,0),.15,False,MS_),Man(g,'kufi',dress('#E4DCCB',0),(2.15,1.45,0),-.15,False,MS_)]
# ================= other months: grey trains side by side =================
YD=Grp();g=YD;g.add(mesh([(-60,-30,-.65),(60,-30,-.65),(60,40,-.65),(-60,40,-.65)],[(0,1,2,3)],mat('#4B4F63',.95,0,.4,1.5)));GT=[]
def gcar(name):
    l=2.05;o=[xprism([(-.95,-.1),(.95,-.1),(1.0,.1),(1.0,1.5),(.88,1.72),(.6,1.82),(-.6,1.82),(-.88,1.72),(-1.0,1.5),(-1.0,.1)],-l,l,GRY,.03)]+[box((x,-1.0,1.05),(.36,.02,.28),GRW,.02) for x in(-1.4,-.47,.47,1.4)]+[box((0,-1.01,.45),(l,.012,.04),GRYD,0),box((l+.12,0,0),(.12,.1,.05),IRON,0)]+[box((x,-.8,-.28),(.22,.05,.2),IRON,.08) for x in(-1.3,-.7,.7,1.3)]
    if name is not None: r=img(name,3.3,1.1);r.rotation_euler=(-pi/2,0,0);r.data.transform(Matrix.Translation((0,0,.55)));r.location=(0,0,1.845);r.rotation_euler=(-pi/2,0,0);o.append(r)
    return o
ROWS=[(-5.6,'m5',1),(-2.8,'m3',2),(2.8,'m1',0),(5.6,'m0',3),(8.4,'m2',1)]
for y,nm,sh in ROWS:
    e=link(bpy.data.objects.new('t',None));e.location=(0,y,0);e.parent=g.o;GT.append((e,sh));P_=gcar(nm)
    for j in range(-2,4):
        for q in P_: 
            o=q if j==-2 else link(q.copy())
            o.parent=e;o['bx']=q.location.x if j==-2 else P_x[id(q)] if 0 else 0;g.k.append(o)
        if j==-2: base_=[q.location.copy() for q in P_]
        for o,b in zip(g.k[-len(P_):],base_):o.location=(b.x+j*4.45,b.y,b.z)
for y in [r[0] for r in ROWS]+[0]:
    for d in(-.55,.55): g.add(box((0,y+d,-.55),(60,.035,.05),IRON,0))
    for i in range(-32,33): g.add(inst(sl_,(i*.62,y,-.62)))
RL=[]
for c in CARS: r=img('m4',3.0,.62,.5,.9);r.data.transform(Matrix.Translation((0,0,.31)));r.rotation_euler=(-pi/2,0,0);r.location=(0,-.02,2.105);c.g.add(r);RL.append(r)
# ================= the great clock =================
GC=Grp();g=GC;RR=8.6;g.add(rev([(.001,-.45),(5.4,-.45),(5.9,-.5),(5.9,-.9),(.001,-.9)],mat('#F6ECD8',.7,0,.1,3),96),rev([(5.9,-.52),(6.1,-.42),(6.25,-.52),(6.25,-.9)],RIM,96),rev([(6.25,-.62),(10.7,-.62),(11.0,-.72),(11.0,-1.6),(9,-3.2),(.01,-5)],mat('#1B4A47',.8,0,.3,2),96),rev([(10.75,-.6),(10.9,-.5),(11.05,-.6)],RIM,96))
for d in(-.55,.55): g.add(rev([(RR+d-.035,-.55),(RR+d-.03,-.5),(RR+d+.03,-.5),(RR+d+.035,-.55)],IRON,120))
for i in range(88): a=i/88*TAU;g.add(inst(sl_,(RR*cos(a),RR*sin(a),-.58),1,a+pi/2))
for i in range(60): a=i/60*TAU;big=i%5==0;o=box((0,5.25-(.42 if big else .16),-.43),((.11 if big else .035),(.42 if big else .16),.03),RIM if big else EM,.01);o.rotation_euler=(0,0,-a);g.add(o)
GH=prism([(-.20,-.9),(.20,-.9),(.13,2.6),(.34,2.75),(0,3.35),(-.34,2.75),(-.13,2.6)],-.05,.05,EM,.02);GM=prism([(-.12,-1.1),(.12,-1.1),(.07,4.3),(.20,4.42),(0,4.9),(-.20,4.42),(-.07,4.3)],-.05,.05,RIM,.02)
for q in(GH,GM):q.data.transform(Matrix.Rotation(-pi/2,4,'X'));g.add(q)
GH.location=(0,0,-.34);GM.location=(0,0,-.22);g.add(rev([(.42,-.45),(.42,-.12),(.34,-.06),(.001,-.05)],RIM,40));HB=Man(g,'ghutra',dress('#F4EFE4',0),(0,0,-.05),0,False,.85);GCP=pt((0,-1.2,2.4),AMB,.3);g.add(GCP)
# ================= sky =================
SG=Grp();sm=lamp('#FFF0D8');glow(sm,9);s0=ball(.05,sm,n=6);s0.location=(0,0,-60)
for i in range(300): a=rnd(i)*TAU;e=.04+rnd(i+900)*1.2;R_=150;SG.add(inst(s0,(R_*cos(e)*cos(a),R_*cos(e)*sin(a),R_*sin(e)),.9+2.4*rnd(i+50)**3))
MG=Grp();MM=lamp('#FFE7B0');glow(MM,3.2);MO=MG.add(crescent(5.2,.7,MM));MO.location=(0,112,20);MO.visible_shadow=False
DU=Grp();dm=lamp('#FFB547');glow(dm,9);d0=ball(.014,dm,n=6);d0.location=(0,0,-60);DS=[DU.add(inst(d0,(0,0,0))) for _ in range(90)]
SUN=bpy.data.lights.new('sun','SUN');SUN.angle=.05;SO=link(bpy.data.objects.new('sun',SUN));FILL=pt((0,0,0),(1,.86,.7),.6)
nt=W.node_tree;n=nt.nodes;L_=nt.links.new;lp=n.new('ShaderNodeLightPath');tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');L_(tc.outputs['Window'],sx.inputs[0]);mx=n.new('ShaderNodeMix');mx.data_type='RGBA';L_(sx.outputs['Y'],mx.inputs[0]);WC=[mx.inputs[6],mx.inputs[7]];m2=n.new('ShaderNodeMix');m2.data_type='RGBA';L_(lp.outputs['Is Camera Ray'],m2.inputs[0]);WA=m2.inputs[6];L_(mx.outputs[2],m2.inputs[7]);L_(m2.outputs[2],WB.inputs[0]);WB.inputs[1].default_value=1
# ================= shots: start, [bottom, top, ambient, sun, az, el], camera a -> b =================
#   camera: target, az, el, dist, lens, aperture
SH=[(0,('#F0B48C','#4E7F95',('#B9C8D8',.55),('#FFC088',3.0),-50,28),((0,.95,.95),-14,24,4.6,50,.045),((0,1.1,.98),10,15,5.2,50,.04)),
(1.68,('#F0B48C','#4E7F95',('#B9C8D8',.55),('#FFC088',3.0),-48,28),((-2.3,.95,.72),-20,11,5.6,42,.05),((1.55,.95,.78),18,11,6.0,42,.05)),
(4.55,('#EFA98A','#3E6E8C',('#A9BCD2',.48),('#FFB27C',2.7),-48,24),((0,1.1,.85),-8,12,4.6,48,.04),((0,1.3,1.85),0,8,8.6,44,.07)),
(6.22,('#C77F86','#2B4F78',('#8FA2CC',.36),('#FF9E70',1.8),-46,20),((0,.1,2.86),-13,-2,6.8,48,.05),((0,.1,2.72),5,1,5.5,48,.045)),
(9.02,('#8E5F8C','#142A52',('#6F86C0',.30),('#9FB0F0',.8),-40,34),((-.6,2.2,1.75),14,5,10.5,34,.05),((.2,2.4,1.65),-3,7,9.4,36,.06)),
(11.7,('#7A5488','#142A52',('#6F86C0',.28),('#9FB0F0',.7),-40,34),((0,2.2,.85),20,9,5.6,42,.05),((0,2.8,.9),7,7,4.6,42,.045)),
(13.6,('#8A5C88','#122650',('#7C90C8',.30),('#A8B6F0',.8),-36,34),((.05,2.0,.95),-16,4,4.6,46,.05),((.0,2.0,1.02),12,7,3.4,46,.035)),
(18.1,('#F2A877','#2D5F8E',('#B4C2DA',.42),('#FFB778',2.4),-44,20),((-3.7,YT-.6,1.05),16,8,8.2,42,.05),((-9.4,YT-.6,1.05),-6,6,7.4,42,.05)),
(20.02,('#3B4468','#151B38',('#6E7CA8',.34),('#B4C0EC',1.0),-40,46),((-2.5,1.0,.2),-14,52,21.,44,.12),((-1.8,.35,.3),4,46,14.0,44,.10)),
(25.75,('#2C6A63','#0B2440',('#7F98B8',.34),('#FFD9A0',1.6),-40,42),((0,0,-.2),-30,58,38.,44,.16),((0,.2,.1),4,38,26.,44,.14))]
ST_=[K(s[0]) for s in SH]
def shot(t): return max(i for i in range(len(SH)) if t>=ST_[i]-1e-6)
rgb=lambda h,q=1.:[c*q for c in lin(h)]
cam=bpy.data.cameras.new('c');CO=link(bpy.data.objects.new('c',cam));S.camera=CO;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.clip_end=600;cam.dof.use_dof=True;CO.rotation_mode='QUATERNION'
def camera(f,i):
    t=f/FPS;b=ST_[i+1] if i+1<len(SH) else FR/FPS;u=(t-ST_[i])/(b-ST_[i]);u=u+.10*sin(TAU*u)/TAU*-1 if 0 else (eo(cl(u))*.45+u*.55);A,B=SH[i][2],SH[i][3];tg=Vector(A[0]).lerp(Vector(B[0]),u);a,e,d,l,ap=[lerp(p,q,u) for p,q in zip(A[1:],B[1:])];a,e=math.radians(a),math.radians(e);CO.location=tg+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*d;cam.lens=l;cam.shift_y=.085;cam.dof.focus_distance=d*.985;cam.dof.aperture_fstop=l/1000/(2*ap);CO.rotation_quaternion=(tg-CO.location).to_track_quat('-Z','Y')
def keycam(f):
    i=shot(f/FPS)
    for q in(f-1,f,f+1):
        camera(q,i);[CO.keyframe_insert(w,frame=q) for w in('location','rotation_quaternion')]
    camera(f,i)
BD=(0,0,0)
def hero(R,p,a,h=(0,0,0),bag=True,arm=5):
    HERO.o.location=p;HERO.o.rotation_euler=(0,0,a);HERO.set(R,h);BG.show(bool(bag))
    if bag: q=handpos(HERO,R,7);BG.o.location=(q[0],q[1],q[2]-.27);BG.o.rotation_euler=(0,0,a+pi/2)
def update(t):
    i=shot(t);c=SH[i][1];WC[0].default_value=(*lin(c[0]),1);WC[1].default_value=(*lin(c[1]),1);WA.default_value=(*rgb(*c[2]),1);SUN.color=lin(c[3][0]);SUN.energy=c[3][1];a,el=math.radians(c[4]),math.radians(c[5]);SO.rotation_euler=Vector((sin(a)*cos(el),-cos(a)*cos(el),sin(el))).to_track_quat('Z','Y').to_euler()
    stn=i in(0,1,2,3,4,5,6);tr=i in(4,5,6,7,8,9);ST.show(stn);CAN.show(stn and i not in(5,6));TK.show(stn or i==7);DN.show(stn or i==7);CK_.show(i in(3,4));CS.show(i==0 or(i==2 and t<K(5.55)));LID.show(i==0 or(i==2 and t<K(5.55)));WL.show(i==1);YD.show(i==8);GC.show(i==9);SG.show(i in(4,5,6,9));MG.show(i in(4,5));DU.show(i in(0,6,9));PE.show(i in(0,2,4,5,6));BG.show(False)
    for x in TR:x.g.show(tr)
    for r in RL:r.hide_render=i!=8
    CK_.o.location=(0,.1,0) if i!=4 else (1.12,.25,0)
    FILL.data.energy=0;DN.o.location=(0,0,0);fl=.92+.08*sin(t*9);glow(LM,5*fl);glow(wG,.42);glow(HL,14)
    for p in SP_:p.data.energy=0 if i in(5,6) else [40,40,45,60,75,0,0,0,0,0][i]
    for x in CARS:x.p.data.energy=34;x.p.hide_render=not tr
    LO.p.data.energy=120;CP.data.energy=0
    if tr:
        for x in CARS:
            for m,fn in x.men:m.set(fn(t))
    if i==0: # the case is packed
        w=t/ST_[1];LID.o.rotation_euler=(-1.95,0,0)
        for j,e in enumerate(IT):
            s0_=[.16,.34,.55,.72,.90,1.02][j]*ST_[1]-.18;u=io(pr(t,s0_,s0_+.55));bob=.03*sin(t*4+j*1.7);h,r=HOV[j],REST[j];e.location=tuple(lerp(h[0][q],r[0][q],u)+(bob*(1-u) if q==2 else 0)+(.16*sin(pi*u) if q==2 else 0) for q in range(3));e.rotation_euler=tuple(lerp(h[1][q]+(.3*sin(t*2+j) if q==2 else 0)*(1-u),r[1][q],u) for q in range(3))
        CP.data.energy=16;R=breath(t);b=.5+.5*sin(t*5);R[1]=rot(.10,0,0);R[2]=rot(.12,0,0);R[5]=rot(-.95-.12*b,0,-.30);R[8]=rot(-.95-.12*(1-b),0,.30);R[6]=rot(-.55,0,0);R[9]=rot(-.55,0,0);R[4]=rot(.22,0,0);hero(R,(0,1.78,0),0,bag=False)
    if i==1:
        for e,w in POP: u=back(pr(t,ST_[1]-.25+w*1.1,ST_[1]+.20+w*1.1),1.5);e.scale=(max(u,.01),)*3
        for j,m in enumerate(WM):
            R=breath(t,j);s=sin(t*6+j*1.4)
            if j in(0,2):R[5]=rot(-1.0+.15*s,0,-.1);R[8]=rot(-1.0-.15*s,0,.1);R[6]=rot(-.6,0,0);R[9]=rot(-.6,0,0);R[4]=rot(.28,.2*sin(t*2+j),0)
            else:R,h=cheer(t,j,.75);R[4]=rot(.05,.25*sin(t*2+j),0)
            m.set(R)
    if i==2:
        for e,r in zip(IT,REST):e.location=r[0];e.rotation_euler=r[1]
        u=pr(t,ST_[2],ST_[2]+.42);LID.o.rotation_euler=(-1.95*(1-min(1,u*u*1.02)),0,0);CP.data.energy=16*(1-u);R=breath(t);v=io(pr(t,K(5.15),K(5.75)));w=t>=K(5.55)
        R[1]=rot(.10*(1-v),0,0);R[4]=rot(.2*(1-v)-.12*v,.35*v*sin((t-ST_[2])*1.2),0);R[8]=rot(-1.0*(1-v)+.04,0,.26);R[9]=rot(-.5*(1-v)-.2,0,0);R[5]=rot(-1.0*(1-v)+.02,0,-.24);R[6]=rot(-.5*(1-v)-.05,0,0);hero(R,(0,1.78,0),0,bag=w)
    CLK=lambda a_:(setattr(HM_,'rotation_euler',(0,a_,0)),setattr(HH,'rotation_euler',(0,a_/12+1.9,0)))
    q=io(pr(t,K(6.4),K(8.9)));CLK(TAU*.6+TAU*5.5*q)
    FT=[(7.75,8.1),(8.35,8.7),(10.05,10.45)]
    for j,o in enumerate(DAY[:3]): u=io(ramp(t,*FT[j]));o.rotation_euler=(-u*pi*.96,0,0);o.hide_render=o.hide_render or u>=1
    if i==4: # it arrives
        s=pr(t,ST_[4]-.1,K(11.45));x=4.35-30*(1-s)**2.4;train(lambda d:(x+d,YT,0,0));MO.location=(lerp(-13,-11,s),112,lerp(4,24,eo(ramp(t,9.0,10.9))));glow(MM,3.2);R=breath(t);R[4]=rot(-.05,-.9*(1-s)+.1,0);hero(R,(-.75,1.65,0),pi-.35*(1-s)-.2,bag=True);LO.p.data.energy=300
    if i==5:
        train(lambda d:(4.35+d,YT,0,0));MO.location=(-13,112,15.5);s=t-ST_[5];u=pr(t,ST_[5]-.05,K(13.45));y=lerp(1.15,2.75,u);a_=1-cl((u-.92)/.08);R,h=walk(s*7.4+.6,.8*a_);R[5]=rot(.12*sin(s*7.4)*a_,0,-.22);R[6]=rot(-.06,0,0);R[4]=rot(-.08,0,0);hero(R,(.02,y,0),pi,h,True);CARS[0].p.data.energy=70
    if i==6:
        train(lambda d:(4.35+d,YT,0,0));MO.location=(-7.5,112,33);CARS[0].p.data.energy=55;u=back(ramp(t,13.75,14.75),.8);FILL.location=(-1.1,-.1,1.7);FILL.data.energy=95;hero(dua(t,u),(0,2.25,0),0,bag=False);BG.show(True);BG.o.location=(.52,2.3,.20);BG.o.rotation_euler=(0,0,.25)
        for j,o in enumerate(DS): z=(rnd(j)*2.6+t*(.12+.2*rnd(j+7)))%2.6;o.location=(1.5*(rnd(j+20)*2-1)+.08*sin(t*1.5+j),1.3+1.6*rnd(j+40),z);o.scale=((.5+1.1*rnd(j+60))*(sin(pi*z/2.6)),)*3
    if i==7:
        s=t-ST_[7];DN.o.location=(-9.5*s+6,0,0);b=.012*sin(t*31);train(lambda d:(4.35+d,YT,b,0));TK.o.location=(-(9.5*s)%.62,0,0)
    else:TK.o.location=(0,0,0)
    if i==8:
        s=t-ST_[8];li=io(ramp(t,21.6,22.3));train(lambda d:(4.9+d+1.5*s*(.25+.75*li),0,0,0))
        for e,sh in GT:e.location.x=-2.0*sh+.42*s*(1 if sh%2 else -1)*.6
        glow(LM,5*li+.02);glow(wG,.6*li+.02);glow(HL,14*li+.02);LO.p.data.energy=200*li
        for x in CARS:x.p.data.energy=60*li
        for r in RL:r.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.05+1.5*li
    if i==9:
        s=(t-ST_[9]);ph=-1.15+eo(cl(s/1.6))*1.0+.10*s;tr_=lambda d:(lambda a_:(RR*cos(a_),RR*sin(a_),-.10,a_-pi/2))(-pi/2-ph*1.0+(-d)/RR)
        train(tr_);GM.rotation_euler=(0,0,-(.9+eo(cl(s/1.6))*2.0+.25*s));GH.rotation_euler=(0,0,-(-.75+.3*s));HB.o.hide_render=False;HB.set(dua(t,back(cl(s/.8),.6)));GCP.data.energy=170
        for x in CARS:x.p.data.energy=60
        for j,o in enumerate(DS): z=(rnd(j)*6+t*(.4+.4*rnd(j+7)))%6;o.location=(6*(rnd(j+20)*2-1),6*(rnd(j+40)*2-1),z);o.scale=((2.5+3*rnd(j+60))*sin(pi*z/6),)*3
if __name__=='__main__':
    out=os.path.abspath(sys.argv[1]);os.makedirs(out,exist_ok=True);A=sys.argv[2];L=[int(round(float(x)*FPS)) for x in A[2:].split(',')] if A.startswith('t=') else list(range(*map(int,sys.argv[2:5])))
    for f in L:
        n_=f'{f:04d}';p=f'{out}/{n_}.exr'
        if os.path.exists(p) and not A.startswith('t='): continue
        t0=time.time();keycam(f);S.frame_set(f);update(f/FPS);S.render.filepath=out+'/tmp%d_'%os.getpid()+n_+'.exr';bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,p);print('F',n_,round(time.time()-t0,1),file=sys.stderr,flush=True)
