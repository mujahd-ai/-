# ---------------------------------------------------------------- helpers
def pic(path,w,h,m=None,emit=0.,rough=.6,off=.0015):
    """a printed plate facing -y, centred on its origin"""
    k=bpy.data.materials.new('p');k.use_nodes=True;n,L=NT(k);p=n['Principled BSDF'];t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path,check_existing=True);L(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough
    if emit: L(t.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=emit
    o=mesh([(-w/2,-off,-h/2),(w/2,-off,-h/2),(w/2,-off,h/2),(-w/2,-off,h/2)],[(0,1,2,3)],k);u=o.data.uv_layers.new();u.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'));return o
def plate(path,w,h,at,rx=0.,emit=.15):
    g=Grp(at);b=box((0,.012,0),(w/2+.012,.012,h/2+.012),BRS,.004);q=pic(path,w,h,emit=emit,off=.002);g.add(b,q);g.o.rotation_euler=(rx,0,0);return g
def beam(P0,P1,r0,r1,st,col=(1,.80,.50)):
    """a shaft of light"""
    m=bpy.data.materials.new('bm');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');t=n.new('ShaderNodeBsdfTransparent');a=n.new('ShaderNodeAddShader');w=n.new('ShaderNodeLayerWeight');w.inputs[0].default_value=.5;i=n.new('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;L(w.outputs['Facing'],i.inputs[1]);p=n.new('ShaderNodeMath');p.operation='POWER';L(i.outputs[0],p.inputs[0]);p.inputs[1].default_value=2.2
    q=n.new('ShaderNodeMath');q.operation='MULTIPLY';L(p.outputs[0],q.inputs[0]);q.inputs[1].default_value=st;e.inputs[0].default_value=(*col,1);L(q.outputs[0],e.inputs[1]);L(e.outputs[0],a.inputs[0]);L(t.outputs[0],a.inputs[1]);L(a.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
    A,B=Vector(P0),Vector(P1);d=(B-A);z=d.normalized();x=z.orthogonal().normalized();y=z.cross(x);N=40;V=[A+(x*cos(k/N*TAU)+y*sin(k/N*TAU))*r0 for k in range(N)]+[B+(x*cos(k/N*TAU)+y*sin(k/N*TAU))*r1 for k in range(N)];g=mesh(V,[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)],m,True);g.visible_shadow=False;g.visible_diffuse=False;return g,q
DSM=mat('#FFE2B0',.5,0,0,9,2.4);DSM.cycles.emission_sampling='NONE'
def motes(n,c,s,r=.0022,seed=0):
    D_=ball(1,DSM,(0,0,-90),6);o=[]
    for i in range(n): q=link(bpy.data.objects.new('m',D_.data));q.scale=(r*(.5+rnd(i+seed)),)*3;o.append((q,[c[k]+s[k]*(2*rnd(i*3+k+seed)-1) for k in range(3)],i))
    def f(t):
        for q,p,i in o: q.location=(p[0]+.05*sin(t*.35+i),p[1]+.04*sin(t*.27+i*2),p[2]+.06*sin(t*.3+i*1.7))
    return f
def rollmesh(W_=.84,L_=1.32,ns=120,nw=10,m=None):
    V=[(0,0,0)]*((ns+1)*(nw+1));F=[];U=[]
    for j in range(ns+1):
        for i in range(nw+1): U.append((i/nw,j/ns))
    for j in range(ns):
        for i in range(nw): a=j*(nw+1)+i;F.append((a,a+1,a+nw+2,a+nw+1))
    o=mesh(V,F,m or RUGM,True);u=o.data.uv_layers.new();u.data.foreach_set('uv',np.array([U[l.vertex_index] for l in o.data.loops],'f').ravel());s=o.modifiers.new('s','SOLIDIFY');s.thickness=.009;s.offset=1
    def f(q,th=.014,core=.018):
        s0=L_*q;R=math.sqrt(core**2+(L_-s0)*th/pi);Y=[];Z=[]
        for j in range(ns+1):
            l=L_*j/ns
            if l<=s0: Y.append(l);Z.append(.012)
            else:
                d=l-s0;k=th/(4*pi);D_=max(R*R-4*k*d,0);a=(R-math.sqrt(D_))/(2*k);r=max(R-th*a/TAU,core*.6);Y.append(s0+r*sin(a));Z.append(.012+R-r*cos(a))
        V=np.zeros(((ns+1)*(nw+1),3),'f');V[:,0]=np.tile(np.linspace(-W_/2,W_/2,nw+1),ns+1);V[:,1]=np.repeat(Y,nw+1);V[:,2]=np.repeat(Z,nw+1);o.data.vertices.foreach_set('co',V.ravel());o.data.update();return R
    return o,f
SH={}
# ================================================================ extras in the room: the rolled rug, the clock
_r=SETS['room'];_b=set(S.objects)
RR,RRf=rollmesh();RRf(.0);RR.rotation_euler=(0,1.45,0);RR.location=(-1.90,WY-.20,.47)     # leaning under the clock
UR,URf=rollmesh();UR.location=(0,-.72,0);UF=[tube([(-.415+.83*i/40,-.72,.012),(-.415+.83*i/40,-.75,.008),(-.415+.83*i/40+.01*(rnd(i)-.5),-.78,.004)],.0025,FRI,4) for i in range(41)]
CK=Grp((-1.98,WY-.03,1.52));CK.add(rev([(0,0),(.27,0),(.29,.02),(.29,.05),(.262,.065),(.255,.045),(0,.045)],BRS,56));CK.k[0].rotation_euler=(pi/2,0,0)
_f=pic(D+'/tex/clock.png',.50,.50,emit=.05);_q=_f.data.materials[0];bpy.data.objects.remove(_f);_A=[(.249*cos(a_),.249*sin(a_)) for a_ in np.linspace(0,TAU,64,endpoint=False)];_f=mesh([(x,-.049,z) for x,z in _A],[tuple(range(64))],_q);_u=_f.data.uv_layers.new();_u.data.foreach_set('uv',np.array([(_A[l.vertex_index][0]/.5+.5,_A[l.vertex_index][1]/.5+.5) for l in _f.data.loops],'f').ravel());CK.add(_f)
def hand(l,w,y): o=prism([(-w,-.04),(w,-.04),(w*.35,l),(-w*.35,l)],-.003,.003,mat('#1E1712',.4,.5,0),.0);o.location=(0,y,0);CK.add(o);return o
HH=hand(.125,.010,-.056);HMn=hand(.19,.007,-.064);_c=ball(.014,BRS,(0,-.066,0),12);CK.add(_c)
CK.o.scale=(1.3,)*3;WS=light('SPOT',(-1.5,6.2,4.3),(-.05,-.1,.1),(1,.62,.30),.05);WS.data.spot_size=.50;WS.data.spot_blend=.3;RL_.add(WS.name)
EX=[o for o in S.objects if o not in _b];_r.o+=EX;CKO=CK.k;
def ex(roll=False,unroll=None,clock=None,sun=0):
    en(SL,0);en(WS,sun)
    RR.hide_render=not roll;UR.hide_render=unroll is None;[setattr(o,'hide_render',unroll is None) for o in UF];[setattr(o,'hide_render',clock is None) for o in CKO]
    if unroll is not None: URf(unroll)
    if clock is not None: HMn.rotation_euler=(0,clock*TAU,0);HH.rotation_euler=(0,clock*TAU/12,0)
def s_ask(t,u,a,b): room(t,0,.5,1.1,.0,0,.42,.10,rug=False);en(ML,420);en(FL_,11);ex(roll=True);cam((.95-.15*u,-2.75+.35*u,1.15),(-.42,1.2,.98),38,4,(0,0,.9),t)
def s_clock(t,u,a,b):
    e=pr(t,a+.9,b-1.6);d=1-io(pr(e,.15,.85));room(t,lerp(.0,1,d),.45,0 if d>.3 else .8,0,0,.2,man=False,rug=False);ex(roll=True,clock=4.15+2.95*io(e),sun=5200*d);en(FL_,lerp(14,170,d));CF2=sin(pi*cl(pr(e,.25,.9)));en(RL,lerp(10,40,CF2)+12*d,(1,lerp(.85,.45,CF2),lerp(.7,.18,CF2)) if e<.8 else (lerp(1,.6,pr(e,.8,1)),lerp(.5,.75,pr(e,.8,1)),lerp(.25,1,pr(e,.8,1))));cam((-1.02+.06*u,-1.05+.30*u,1.35),(-1.52,2.2,1.30),33,0,None,t)
def s_think(t,u,a,b): q=io(pr(t,85.6,86.6));room(t,0,.4,1.0,.02+1.1*q,0,lerp(.5,.12,q),lerp(.12,.03,q),rug=False);ex();cam((-2.05,.10+.25*u,.86),(.05,-.02,.84),42,2.4,(0,-.1,.9),t)
def s_unroll(t,u,a,b):
    q=eo(pr(t,a+.15,a+2.5));d=io(pr(t,a,a+3.5));room(t,lerp(.45,1,d),.5,0,0,1,man=False,rug=False);ex(unroll=.10+.90*q,sun=7500*d)
    for o in FRG: o.hide_render=not(q>.985) 
    en(FL_,lerp(30,130,d));e=io(u);cam((.55-.35*e,-2.25+.25*e,.62+.75*e),(.0,.35+.3*e,.10+.45*e),36,0,None,t)
def s_calm(t,u,a,b): room(t,1,.5,0,0,1,.05);ex(sun=5200);en(FL_,46);en(RL,40,(1,.82,.60));cam((-2.05,-.35+.35*u,.84),(.05,.0,.84),41,3,(0,-.1,.9),t)
SH.update(ask=(s_ask,'room'),clock=(s_clock,'room'),think=(s_think,'room'),unroll=(s_unroll,'room'),calm=(s_calm,'room'))
# ================================================================ the forgotten rug
K_=Set('hook')
for j in range(14):
    x=-2.2
    while x<2.2: l=.7+.8*rnd(j*7+x);box((x+l/2,-.9+j*.20,-.02),(l/2-.003,.097,.02),WOODF,.004);x+=l
box((0,1.9,1.4),(3,.05,1.6),PLAS,0);box((0,1.84,.07),(3,.02,.07),WDH,.01)
DUST=noise_mat('#6B5F52','#8A7C6A',(5,5,5),(.95,1),.2,.004,8)
KR,KRf=rollmesh();KRf(.16);KR.rotation_euler=(0,0,-.42);KR.location=(-.10,.02,0);KF=[]
for i in range(41): p=Vector((-.415+.83*i/40,0,0));p.rotate(KR.rotation_euler);d=Vector((0,-1,0));d.rotate(KR.rotation_euler);p+=KR.location;KF.append(tube([p+Vector((0,0,.012)),p+d*.03+Vector((0,0,.008)),p+d*.06+Vector((.01*(rnd(i)-.5),0,.004))],.0025,FRI,4))
# a cobweb from the roll to the wall and dust lying on the floor
WEB=mat('#C9CCD6',.5,0,0,9,.10);_c0=Vector((.52,.62,.16));_w=[Vector((1.15,1.82,.95)),Vector((.25,1.82,1.05)),Vector((.40,.30,.05)),Vector((1.25,.9,.0))]
[tube([_c0,_c0.lerp(p,.5)-Vector((0,0,.03)),p],.0012,WEB,4) for p in _w];[tube([_c0.lerp(_w[i],k)-Vector((0,0,.03*sin(pi*k))) for i in(0,1,2,3,0)],.0009,WEB,4) for k in np.linspace(.15,.6,4)]
for i in range(260): a_=rnd(i)*TAU;r_=.25+1.1*rnd(i+50)**.7;ball(.004+.008*rnd(i+99)**2,DUST,(r_*cos(a_),.2+r_*sin(a_)*.8,.001),6,(1,1,.35))
BEADM=noise_mat('#4A2412','#7A4422',(90,90,90),(.25,.4),.05,.0005,3)
for i in range(33): a_=i/33*TAU;ball(.011,BEADM,(-.52+.13*cos(a_)+.02*sin(3*a_),-.33+.09*sin(a_),.011),12)
BMg,BMq=beam((-.95,1.2,3.2),(.06,.22,-.05),.07,.50,.05);KL=light('SPOT',(-.95,1.2,3.2),(.06,.22,0),(1,.78,.48),.05);KL.data.spot_size=.50;KL.data.spot_blend=.55;KA=light('AREA',(1.8,-1.6,1.6),(0,.2,.1),(.45,.60,1),1.5);KM=motes(70,(-.25,.45,1.0),(.45,.45,.95))
K_.done()
def s_hook(t,u,a,b):
    LF.hide_render=True;SKF(0,0,0,0);g=io(pr(t,2.9,4.6)) if t>2.9 else 0;en(KL,lerp(420,760,g));BMq.inputs[1].default_value=lerp(.045,.085,g);en(KA,26);WB.inputs[0].default_value=(.10,.14,.26,1);WB.inputs[1].default_value=.16;KM(t)
    if a<1: v=t/3;cam((.50-.22*v,-1.55+.28*v,.80-.10*v),(.0,.30,.22),40,3.2,(0,.1,.1),t)
    else: cam((-.75+.30*u,-.95-.18*u,.30+.10*u),(.02,.45,.32),33,2.8,(0,.12,.12),t)
SH.update(hook=(s_hook,'hook'),hook2=(s_hook,'hook'))
# ================================================================ two doors
D_=Set('doors')
STN=noise_mat('#7E7060','#A39480',(2.2,2.2,2.2),(.85,.95),.45,.03,10);box((0,-1.2,-.03),(3,3.2,.03),noise_mat('#4A4038','#6E6156',(1.5,1.5,1.5),(.35,.6),.15,.008,9),0)
DA=arch(1.10,2.35,14);DX=[.95,-.95];HNG=[];PL5=[]
for s_ in(0,1):
    x0=DX[s_];w=hole_wall(-.95,.95,6.5,DA,0,.30,STN);w.location=(x0,1.2,0);box((x0*3,1.35,3.25),(.95,.15,3.25),STN,0)
    n=len(DA);B=[(x*1.16,z*1.055) for x,z in DA];V=[(x,-.05,z) for x,z in DA]+[(x,-.05,z) for x,z in B]+[(x,.01,z) for x,z in B]+[(x,.03,z) for x,z in DA];F=[f for k in range(n) for j in[(k+1)%n] for f in[(k,j,j+n,k+n),(k+n,j+n,j+2*n,k+2*n),(k,k+3*n,j+3*n,j)]];o=mesh(V,F,IV2);o.location=(x0,1.2,0)
    piv=Grp((x0+.55*(1 if s_==0 else -1),1.34,0));sg=-1 if s_==0 else 1;leaf_=prism([(x+sg*.55,z) for x,z in DA],-.035,.035,noise_mat('#3A1E12','#5E3520',(14,14,2),(.4,.65),.25,.006,7,.5) if s_==0 else noise_mat('#17352C','#28574A',(14,14,2),(.4,.65),.25,.006,7,.5),.006);piv.add(leaf_)
    for z in(.35,1.05,1.75): piv.add(box((sg*.55,-.045,z),(.50 if z<1.5 else .42,.008,.030),BRS,.004));[piv.add(ball(.020,BRS,(sg*.55+xx,-.058,z),10)) for xx in(-.38,-.19,0,.19,.38)]
    rg=rev([(.050,-.008),(.058,0),(.050,.008),(.042,0),(.050,-.008)],BRS,24,(0,0,0));rg.rotation_euler=(pi/2,0,0);rg.location=(sg*.95,-.07,1.15);piv.add(rg);HNG.append(piv);PL5+=plate(D+f'/tex/d{s_+1}.png',.86,.287,(x0,1.13,2.80),emit=.25).k
box((0,4.2,1.8),(3,.05,1.8),STN,0);box((0,2.85,1.8),(.05,1.33,1.8),STN,0);box((0,2.6,-.03),(3,1.5,.03),WDH,0);box((2.9,2.7,1.8),(.05,1.5,1.8),STN,0);box((-2.9,2.7,1.8),(.05,1.5,1.8),STN,0);box((0,2.9,3.5),(3,1.33,.05),STN,0)
DRL=light('POINT',(.95,2.5,1.5),None,(1,.16,.08),.25);DGL=light('POINT',(-.95,3.0,2.1),None,(1,.66,.32),.20);DK=light('AREA',(-1.5,-3.0,3.6),(0,1.2,1.2),(.70,.80,1),1.8)
# behind the second door the rug waits on a chair
box((-.95,3.0,.46),(.25,.23,.02),WDH,.008);[box((-.95+x,3.0+y,.22),(.02,.02,.22),WD,.004) for x in(-.21,.21) for y in(-.19,.19)];box((-.95,3.21,.80),(.25,.018,.035),WDH,.008);[box((-.95+x,3.21,.62),(.018,.018,.20),WD,.004) for x in(-.21,.21)];DR,DRf=rollmesh(W_=.62);DRf(.0);DR.location=(-.95,2.95,.475)
D_.done()
def s_doors(t,u,a,b):
    LF.hide_render=True;WB.inputs[0].default_value=(.20,.20,.26,1);WB.inputs[1].default_value=.22;en(DK,150)
    for o in PL5: o.hide_render=a>24
    o1=.55*io(pr(t,13.9,15.6))*(1-eo(pr(t,24.0,24.5)));o2=1.35*io(pr(t,24.9,27.2))+.10;HNG[0].o.rotation_euler=(0,0,o1*1.0);HNG[1].o.rotation_euler=(0,0,-o2);en(DRL,60*min(1,o1*2.2+.02));en(DGL,70)
    if a<14: cam((0,-4.1+.55*u,1.55),(0,1.2,2.22),33,0,None,t)
    elif a<20: cam((.55+.15*u,-2.35+.35*u,1.50),(.97,1.2,2.30),30,0,None,t)
    else: e=io(u);cam((-.55-.30*e,-2.1+2.2*e,1.50-.15*e),(-.95,2.2,2.25-.95*e),lerp(30,36,e),0,None,t)
SH.update(doors=(s_doors,'doors'),door1=(s_doors,'doors'),door2=(s_doors,'doors'))
# ================================================================ five lamps, five prayers
C_=Set('five')
box((0,.4,-.04),(3,2.6,.04),WDH,.004);box((0,2.6,1),(4,.05,2),PLAS,0);L5=[(.66,.16),(.36,-.02),(0,-.09),(-.36,-.02),(-.66,.16)];L5=[(x*.53,y) for x,y in L5];F5=[];P5=[]
for i,(x,y) in enumerate(L5):
    oil((x,y,0));f=flame(.055);f.location=(x,y,.17);F5.append(f);P5.append(light('POINT',(x,y,.25),None,(1,.56,.22),.03));g=plate(D+f'/tex/l{i}.png',.160,.065,(x,y-.145,.040),rx=-.32,emit=.35)
C5=light('AREA',(-1,-1.5,1.6),(0,.2,.1),(.5,.65,1),1.4);SMK=mat('#9AA4B8',1,0,0,9,.05);SM=[]
C_.done()
def s_five(t,u,a,b):
    LF.hide_render=True;off=a<50
    for i,(f,q) in enumerate(zip(F5,P5)):
        g=1-eo(pr(t,34.7+.50*i,34.95+.50*i)) if off else back(pr(t,109.0+.34*i,109.35+.34*i),1.4);f.hide_render=g<=.03;w=.055*max(g,.03);f.scale=(w*(1+.05*sin(t*13+i)),w,w*(1+.10*sin(t*10+i*2)+.05*sin(t*17+i)));f.rotation_euler=(.05*sin(t*7+i),.08*sin(t*5.3+i),0);en(q,2.3*g*(1+.06*sin(t*9+i*2)))
    en(C5,24);WB.inputs[0].default_value=(.10,.14,.26,1);WB.inputs[1].default_value=.22;e=io(u)
    if off: cam((.10-.2*e,-1.50+.10*e,.62),(0,.05,.25),33,3.5,(0,-.05,.15),t)
    else: cam((-.15+.3*e,-1.22-.30*e,.46+.10*e),(0,.05,.25),33,3.5,(0,-.05,.15),t)
SH.update(out=(s_five,'five'),on=(s_five,'five'))
# ================================================================ the balance
B_=Set('scale')
box((0,.6,-.04),(3,1.6,.04),WDH,.004);box((0,2.4,1),(4,.05,2),PLAS,0);rev([(0,0),(.20,0),(.205,.02),(.17,.035),(.10,.05),(.06,.075),(.028,.10),(.022,.14),(.030,.17),(.020,.20),(.017,.60),(.028,.63),(.018,.66),(.018,.70),(.032,.72),(.022,.745),(0,.755)],BRS,48)
BMM=Grp((0,0,.70));_p=[(-.29,0,.012),(-.21,0,.045),(-.10,0,.030),(0,0,.0),(.10,0,.030),(.21,0,.045),(.29,0,.012)];BMM.add(tube([Vector(_p[0]).lerp(Vector(_p[0]),0)]+[Vector(p) for p in _p],.011,BRS,12),ball(.030,BRS,(0,0,0),20),ball(.016,BRS,(-.29,0,.012),14),ball(.016,BRS,(.29,0,.012),14),prism([(-.006,0),(.006,0),(0,.13)],-.004,.004,BRS,0))
PAN=[]
for s_ in(-1,1):
    g=Grp();g.add(rev([(0,-.345),(.07,-.340),(.125,-.320),(.140,-.300),(.134,-.300),(.12,-.314),(.07,-.332),(0,-.337)],BRS,44));[g.add(tube([(0,0,-.005),(.136*cos(a_),.136*sin(a_),-.300)],.0022,BRS,5)) for a_ in(.5,.5+TAU/3,.5+2*TAU/3)];PAN.append(g)
STW=noise_mat('#141418','#2C2C34',(14,14,14),(.25,.45),.1,.003,6);WDW=noise_mat('#4A3A2A','#7A6248',(14,14,14),(.5,.7),.15,.003,6)
for s_,(m_,w_,h_,im) in enumerate([(STW,.088,.088,'w1'),(WDW,.082,.070,'w2')]): PAN[s_].add(box((0,0,-.335+h_),(w_,.06,h_),m_,.008));q=pic(D+f'/tex/{im}.png',w_*1.84,w_*1.2267*(.94 if s_ else 1),emit=.30);q.location=(0,-.0625,-.335+h_+(.022 if s_ else .016));PAN[s_].add(q)
B1=light('AREA',(-.9,-1.2,1.7),(0,0,.45),(1,.74,.44),.7);B2=light('AREA',(1.3,-.8,1.0),(0,0,.4),(.50,.66,1),.9);B3=light('AREA',(.4,1.6,1.9),(0,0,.5),(1,.72,.45),.6)
B_.done()
def s_scale(t,u,a,b):
    LF.hide_render=True;q=pr(t,40.15,41.9);th=.20*(1-math.exp(-4.2*q)*cos(q*11)) if q>0 else .012*sin(t*1.8);th=-th;BMM.o.rotation_euler=(0,th,0)
    for s_,g in zip((-1,1),PAN): x,z=s_*.29,.012;g.o.location=(x*cos(th)+z*sin(th),0,.70-x*sin(th)+z*cos(th));g.o.rotation_euler=(0,.05*sin(t*2.6+s_)*(1-q*.6)*(1 if q>0 else .4),0)
    en(B1,46);en(B2,20);en(B3,24);WB.inputs[0].default_value=(.10,.12,.20,1);WB.inputs[1].default_value=.20;cam((.24-.30*u,-1.86+.20*u,.62),(0,0,.53),38,3.5,(0,-.06,.45),t)
SH['scale']=(s_scale,'scale')
# ================================================================ the Book
Q_=Set('quran')
box((0,.6,-.04),(3,2.2,.04),WDH,.004);box((0,3.0,1),(4,.05,2),PLAS,0);PGM=[]
def page(sg,path,lift=.0):
    nx,ny=26,10;V=[];F=[];U=[]
    for j in range(ny+1):
        for i in range(nx+1): u=i/nx;x=sg*u*.30;z=.040*math.exp(-u*9)*0+.050*sin(pi*min(u*1.15,1)**.55)*(1-u*.55)+.004;V.append((x,-.215+.43*j/ny,z));U.append((u if sg>0 else 1-u,j/ny))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i;q=(a,a+1,a+nx+2,a+nx+1);F.append(q if sg>0 else q[::-1])
    k=bpy.data.materials.new('pg');k.use_nodes=True;n,L=NT(k);p=n['Principled BSDF'];t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path);L(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.8;o=mesh(V,F,k,True);u=o.data.uv_layers.new();u.data.foreach_set('uv',np.array([U[l.vertex_index] for l in o.data.loops],'f').ravel());PGM.append(t);return o
IQ=[bpy.data.images.load(D+f'/tex/{n}.png') for n in('q1r','q1l','q2r','q2l')];BK=Grp((0,0,.30));BK.add(page(1,D+'/tex/q1r.png'),page(-1,D+'/tex/q1l.png'));PGE=mat('#D8C79A',.85,0,.3,160);GRN=noise_mat('#0E3A2B','#17553F',(40,40,40),(.4,.6),.15,.004,4)
for sg in(1,-1):
    P=[(0,.0)]+[(sg*u*.30,.050*sin(pi*min(u*1.15,1)**.55)*(1-u*.55)+.002) for u in np.linspace(0,1,16)]+[(sg*.30,-.012),(0,-.022)];BK.add(prism(P if sg<0 else P[::-1],-.214,.214,PGE,0))
BK.add(box((.157,0,-.022),(.157,.228,.006),GRN,.003),box((-.157,0,-.022),(.157,.228,.006),GRN,.003));BK.o.rotation_euler=(.42,0,0)
for o,a_ in [(box((0,0,0),(.24,.012,.155),WD,.006),.95),(box((0,0,0),(.24,.012,.155),WD,.006),-.95)]: o.rotation_euler=(a_,0,0);o.location=(0,.05 if a_>0 else -.03,.12)
Q1=light('SPOT',(-.9,1.1,2.4),(0,0,.32),(1,.80,.52),.10);Q1.data.spot_size=.62;Q1.data.spot_blend=.7;Q2=light('AREA',(1.1,-1.0,1.5),(0,0,.3),(.50,.66,1),.9);QB,QBq=beam((-.9,1.1,2.4),(0,0,.25),.06,.40,.035);QM=motes(60,(-.2,.3,.95),(.5,.4,.6),.0016,7)
oil((.62,.42,0));QF=flame(.055);QF.location=(.62,.42,.17);QP=light('POINT',(.62,.42,.25),None,(1,.56,.22),.03)
Q_.done()
def s_quran(t,u,a,b):
    LF.hide_render=True;k=0 if a<60 else 2;PGM[0].image=IQ[k];PGM[1].image=IQ[k+1];en(Q1,210);en(Q2,16);en(QP,1.7*(1+.05*sin(t*9)));QF.scale=(.055,.055,.055*(1+.1*sin(t*10)));WB.inputs[0].default_value=(.10,.12,.20,1);WB.inputs[1].default_value=.20;QM(t);e=io(u)
    if k==0: cam((.42-.34*e,-1.45+.52*e,.98+.02*e),(-.02,.02,.52-.02*e),40,3.2,(0,-.03,.33),t)
    else: cam((-.55+.30*e,-1.15+.20*e,.90+.08*e),(-.02,.04,.53),38,3.2,(-.1,0,.33),t)
SH.update(quran=(s_quran,'quran'),quran2=(s_quran,'quran'))
# ================================================================ a valley of fire: rock and light only
V_=Set('valley')
def fbm(x,y,o=6,s=3):
    r=np.zeros_like(x);a=1.;R=np.random.default_rng(s);G=R.random((256,256))
    for k in range(o):
        X=x*2**k;Y=y*2**k;xi=np.floor(X).astype(int);yi=np.floor(Y).astype(int);fx=X-xi;fy=Y-yi;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);g=lambda i,j:G[(i+k*17)%256,(j+k*31)%256];r+=a*((g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy);a*=.5
    return r/2
nx,ny=240,320;X,Y=np.meshgrid(np.linspace(-9,9,nx),np.linspace(-4,46,ny));CX=1.6*np.sin(Y*.16)+.5*np.sin(Y*.41);d=np.abs(X-CX);N1=fbm(X*.35+9,Y*.35+4);N2=np.abs(fbm(X*.9,Y*.9,6,5)-.5)*2;Z=-.9+np.clip(d-.55,0,None)**1.25*2.3*(.55+.9*N1)+(N2*1.5-.3)*np.clip(d-.45,0,1.6)*.75
def skymat(c,st,sc):
    m=bpy.data.materials.new('sm');m.use_nodes=True;n,L=NT(m);n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=sc;z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1;z.inputs['Detail'].default_value=8;L(tc.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],z.inputs['Vector']);q=n.new('ShaderNodeValToRGB');L(z.outputs[0],q.inputs[0]);q.color_ramp.elements[0].position=.40;q.color_ramp.elements[0].color=(*lin(c[0]),1);q.color_ramp.elements[1].position=.68;q.color_ramp.elements[1].color=(*lin(c[1]),1);L(q.outputs[0],e.inputs[0]);e.inputs[1].default_value=st;L(e.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';return m
RSK=skymat(('#1E0604','#A8260C'),1.0,(.05,.05,.11));BSK=skymat(('#6FB2E2','#F4F8FC'),1.0,(.10,.10,.22));FSK=skymat(('#3A0A05','#F2521A'),1.0,(.16,.2,.34))
VR=mesh(np.stack([X,Y,Z],-1).reshape(-1,3),[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],noise_mat('#120C0B','#33221C',(1.4,1.4,2.2),(.6,.9),.9,.12,10),True)
LV=bpy.data.materials.new('lv');LV.use_nodes=True;n,L=NT(LV);n.clear();o=n.new('ShaderNodeOutputMaterial');e_=n.new('ShaderNodeEmission');tc=n.new('ShaderNodeTexCoord');LVm=n.new('ShaderNodeMapping');LVm.inputs['Scale'].default_value=(1.1,.55,1);z=n.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.3;z.inputs['Detail'].default_value=8;z.inputs['Distortion'].default_value=1.6;L(tc.outputs['Object'],LVm.inputs[0]);L(LVm.outputs[0],z.inputs['Vector']);c_=n.new('ShaderNodeValToRGB');L(z.outputs[0],c_.inputs[0]);r_=c_.color_ramp;r_.elements[0].position=.36;r_.elements[0].color=(.05,.004,.001,1);r_.elements[1].position=.66;r_.elements[1].color=(1,.52,.10,1);k=r_.elements.new(.50);k.color=(.95,.10,.010,1);L(c_.outputs[0],e_.inputs[0]);e_.inputs[1].default_value=2.0;L(e_.outputs[0],o.inputs[0])
mesh([(-9,-4,-.62),(9,-4,-.62),(9,46,-.62),(-9,46,-.62)],[(0,1,2,3)],LV);mesh([(-60,60,-8),(60,60,-8),(60,60,50),(-60,60,50)],[(0,1,2,3)],RSK)
VL=[light('POINT',(1.6*sin(y*.16)+.5*sin(y*.41),y,.3),None,(1,.20,.04),.5) for y in range(1,40,5)];EMB=mat('#FF7A1E',.5,0,0,9,7.);EMB.cycles.emission_sampling='NONE';_e=ball(1,EMB,(0,0,-90),6);VE=[]
for i in range(150): q=link(bpy.data.objects.new('e',_e.data));q.scale=(.008+.016*rnd(i),)*3;VE.append((q,i))
VT=light('AREA',(-6,6,16),(0,16,0),(.35,.45,.9),6)
V_.done()
def s_valley(t,u,a,b):
    LF.hide_render=True;WB.inputs[0].default_value=(.16,.05,.04,1);WB.inputs[1].default_value=.30;LVm.inputs['Location'].default_value=(0,-t*.16,0);[en(l,120*(1+.12*sin(t*3+i))) for i,l in enumerate(VL)];en(VT,3200)
    for q,i in VE: y=2+24*rnd(i+7);q.location=(1.6*sin(y*.16)+1.6*(2*rnd(i+70)-1)+.2*sin(t+i),y,-.5+((rnd(i+33)+t*(.10+.12*rnd(i)))%1)*5)
    e=u;y=-1.6+6.5*e;cam((1.6*sin(y*.16)+.5*sin(y*.41)+.15,y,3.4-1.5*e),(1.6*sin((y+8)*.16),y+8,1.55-.75*e),30,0,None,t*.6)
SH['valley']=(s_valley,'valley')
# ================================================================ the wall between the garden and the fire
G_=Set('gate')
GX,GY=np.meshgrid(np.linspace(-9,9,120),np.linspace(-8,6,100));GZ=.22*fbm(GX*.5+3,GY*.5+1)-.11+.10*np.clip(np.abs(GX)-1.2,0,3);GZ=np.where(np.abs(GX)<.75,GZ*.25,GZ);gn=120
mesh(np.stack([GX,GY,GZ],-1).reshape(-1,3),[(j*gn+i,j*gn+i+1,(j+1)*gn+i+1,(j+1)*gn+i) for j in range(99) for i in range(gn-1)],noise_mat('#28521E','#4E7E2C',(3,3,3),(.8,.95),.3,.02,6),True)
from scipy.interpolate import RegularGridInterpolator as RGI
gz=RGI((np.linspace(-8,6,100),np.linspace(-9,9,120)),GZ);R=np.random.default_rng(4);V=[];F=[]
for i in range(26000):
    x=R.uniform(-4.2,4.2);y=R.uniform(-6.5,5.6)
    if abs(x)<.62+.1*sin(y*3): continue
    z=float(gz((y,x)));a_=R.uniform(0,TAU);h=R.uniform(.06,.17);w=.007;dx,dy=cos(a_)*w,sin(a_)*w;l=R.uniform(-.05,.05,2);k=len(V);V+=[(x-dx,y-dy,z),(x+dx,y+dy,z),(x+l[0],y+l[1],z+h)];F.append((k,k+1,k+2))
mesh(V,F,noise_mat('#3E7A24','#7FB33E',(2,2,2),(.5,.7),0,.0,3),False)
V=[];F=[];MI=[]
for i in range(900):
    x=R.uniform(-4,4);y=R.uniform(-6,5.5)
    if abs(x)<.72: continue
    z=float(gz((y,x)))+R.uniform(.09,.20);q=R.uniform(.016,.032);c=R.integers(0,3)
    for p in range(5): a_=p/5*TAU;k=len(V);V+=[(x,y,z),(x+q*cos(a_-.5),y+q*sin(a_-.5),z+q*.4),(x+q*1.3*cos(a_),y+q*1.3*sin(a_),z+q*.55),(x+q*cos(a_+.5),y+q*sin(a_+.5),z+q*.4)];F.append((k,k+1,k+2,k+3));MI.append(c)
mesh(V,F,[mat('#FFF6EA',.6,0,0),mat('#F4B6C4',.6,0,0),mat('#F7D25A',.6,0,0)],False,0,mi=MI)
for i in range(46): x=(.66+.16*rnd(i))*(1 if i%2 else -1);y=-6.5+12*(i/46);ball(.07+.06*rnd(i+4),STN,(x,y,.02),10,(1.2,1,.6))
box((0,0,.005),(.60,6.8,.02),noise_mat('#A8977E','#CDBDA2',(5,5,5),(.8,.95),.3,.02,8),0)
def tree(x,y,h,s=1.):
    z=float(gz((y,x)));tube([(x,y,z-.1),(x+.05*s,y,z+h*.4),(x-.03*s,y+.04,z+h*.75)],.07*s,WD,10);V=[];F=[]
    for c in range(16):
        cx,cy,cz=R.normal(0,.36,3)*np.array([1,1,.75])*s+np.array([x,y,z+h]);r=R.uniform(.24,.42)*s
        for l in range(190): v=R.normal(size=3);v/=np.linalg.norm(v);p=np.array([cx,cy,cz])+v*r*R.uniform(.8,1.05);e1=np.cross(v,R.normal(size=3));e1/=np.linalg.norm(e1);e2=np.cross(v,e1)*.5+v*.35;q=.055*s;k=len(V);V+=[p-e1*q,p-e2*q*.6,p+e1*q,p+e2*q*.6];F.append((k,k+1,k+2,k+3))
    mesh(V,F,LFM,False)
LFM=noise_mat('#2C6420','#79A83A',(2.5,2.5,2.5),(.45,.65),0,0,4)
for x,y,h in((-2.3,3.6,2.2),(2.4,3.9,2.4),(-2.7,.6,2.1),(2.8,1.0,2.2),(-2.9,-2.4,2.2),(3.1,-2.2,2.3),(-3.9,4.4,2.5),(4.0,4.6,2.6)): tree(x,y,h,1.15)
GA=arch(1.9,3.0,18);w=hole_wall(-6,6,5.2,GA,0,.9,STN);w.location=(0,6,0);n=len(GA);B=[(x*1.15,z*1.06) for x,z in GA];V=[(x,-.07,z) for x,z in GA]+[(x,-.07,z) for x,z in B]+[(x,.01,z) for x,z in B]+[(x,.03,z) for x,z in GA];F=[f for k in range(n) for j in[(k+1)%n] for f in[(k,j,j+n,k+n),(k+n,j+n,j+2*n,k+2*n),(k,k+3*n,j+3*n,j)]];o=mesh(V,F,IV2);o.location=(0,6,0)
_m=mat('#5E5346',.95)
for z in np.arange(.45,5,.45):
    if z<3.2: [box((s_*3.6,5.995,z),(2.42,.004,.006),_m,0) for s_ in(-1,1)]
    else: box((0,5.995,z),(6,.004,.006),_m,0)
    for k in range(-9,10):
        x=k*.66+(.33 if int(z/.45+.5)%2 else 0)
        if (abs(x)>1.2 or z>3.2) and z<4.6: box((x,5.995,z+.225),(.005,.004,.22),_m,0)
nx,ny=120,120;X,Y=np.meshgrid(np.linspace(-9,9,nx),np.linspace(6.8,24,ny));Z=-.35+.55*np.abs(fbm(X*.7,Y*.7,6,8)-.5)*4*np.clip(np.abs(X)*.6+.05,0,1.6);mesh(np.stack([X,Y,Z],-1).reshape(-1,3),[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],VR.data.materials[0],True);mesh([(-9,6.8,-.20),(9,6.8,-.20),(9,24,-.20),(-9,24,-.20)],[(0,1,2,3)],LV)
GF=mesh([(-14,25,-3),(14,25,-3),(14,25,30),(-14,25,30)],[(0,1,2,3)],FSK);GR=[light('POINT',(x,y,1.2),None,(1,.18,.03),.6) for x,y in((0,9.5),(-2.2,13),(2.2,13))];GE=[]
for i in range(90): q=link(bpy.data.objects.new('e',_e.data));q.scale=(.008+.014*rnd(i),)*3;GE.append((q,i))
GS=light('SUN',(-3,-6,7),(0,2,0),(1,.90,.70),.03);GSKY=mesh([(-40,6.95,5.0),(40,6.95,5.0),(40,60,40),(-40,60,40)],[(0,1,2,3)],BSK);
G_.done()
def s_gate(t,u,a,b):
    LF.hide_render=True;GSKY.hide_render=a>60;GF.scale=(1,1,1 if a>60 else .3);LVm.inputs['Location'].default_value=(0,-t*.16,0);e=io(u)
    for q,i in GE: q.location=(3.0*(2*rnd(i+70)-1)+.2*sin(t+i),7.4+6*rnd(i+5),((rnd(i+33)+t*(.10+.12*rnd(i)))%1)*4)
    [en(l,420*(1+.1*sin(t*3+i))) for i,l in enumerate(GR)]
    if a<60: WB.inputs[0].default_value=(.55,.72,.95,1);WB.inputs[1].default_value=.75;en(GS,3.4);cam((.35-.3*u,-5.6+3.2*e,1.55),(0,6,2.05),33,0,None,t)
    else: d=io(pr(t,a,a+.8));WB.inputs[0].default_value=(.20,.08,.06,1);WB.inputs[1].default_value=.35;en(GS,.0);cam((-.35+.3*u,4.1+1.7*u,1.55),(0,14,1.75),30,0,None,t)
SH.update(gate=(s_gate,'gate'),ember=(s_gate,'gate'))
# ================================================================ PHONE
# ================================================================ the clip goes out to family
P_=Set('phone')
box((0,.3,-.04),(1.6,1.4,.04),WDH,.004);PG=Grp((0,0,.012))
def rrect(w,h,r,n=8): return [(sx*(w-r)+r*cos(a),sy*(h-r)+r*sin(a)) for sx,sy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)) for a in np.linspace(a0,a0+pi/2,n)]
def slab(P,z0,z1,m,bev=0): n=len(P);return mesh([(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P],[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,False,bev)
PG.add(slab(rrect(.0375,.079,.009),-.004,.0040,mat('#2A2C30',.25,1.,0),.0015),slab(rrect(.0362,.0777,.008),.0035,.0045,mat('#050507',.08,0,0,9,0,1.),0))
SCM=bpy.data.materials.new('scr');SCM.use_nodes=True;_n,_L=NT(SCM);_p=_n['Principled BSDF'];_t=_n.new('ShaderNodeTexImage');SCI=[bpy.data.images.load(f'{D}/tex/b{i}.png') for i in range(5)];_t.image=SCI[0];_L(_t.outputs[0],_p.inputs['Emission Color']);_p.inputs['Emission Strength'].default_value=1.0;_p.inputs['Base Color'].default_value=(0,0,0,1);_p.inputs['Roughness'].default_value=.12;SCT=_t
_P=rrect(.0350,.0765,.007);SC_=mesh([(x,y,.0047) for x,y in _P],[tuple(range(len(_P)))],SCM);uv=SC_.data.uv_layers.new();uv.data.foreach_set('uv',np.array([(_P[l.vertex_index][0]/.070+.5,_P[l.vertex_index][1]/.153+.5) for l in SC_.data.loops],'f').ravel());PG.add(SC_);PG.o.rotation_euler=(0,0,.10)
for o in S.objects: pass
oil((-.13,.17,0));PFL=flame(.055);PFL.location=(-.13,.17,.17);PPL=light('POINT',(-.13,.17,.25),None,(1,.56,.22),.03);PKL=light('AREA',(.5,.5,.9),(0,0,0),(.62,.75,1),.6)

for i in range(33): a=i/33*TAU+.1;ball(.0042,noise_mat('#4A2412','#7A4422',(90,90,90),(.25,.4),.05,.0005,3) if i==0 else S.objects[-1].data.materials[0],(.095+.040*cos(a)+.006*sin(3*a),.02+.055*sin(a),.0042),12)

CBL=tube([(0,-.079,.012),(0,-.10,.011),(.01,-.14,.006),(.05,-.20,.005),(.14,-.26,.005),(.3,-.30,.005)],.0032,mat('#E8E4DA',.5,0,0),10);box((0,-.088,.012),(.006,.009,.004),mat('#F2EEE4',.4,0,0),.002)
P_.done()
def s_phone(t,u,a,b):
    LF.hide_render=True;SCT.image=SCI[0 if t<94.45 else min(4,1+int((t-94.45)/.42))];PFL.scale=(.055,.055,.055*(1+.1*sin(t*10)));PFL.rotation_euler=(.05*sin(t*7),.07*sin(t*5),0);en(PPL,1.1*(1+.05*sin(t*9)));en(PKL,3.2);WB.inputs[0].default_value=(.10,.14,.26,1);WB.inputs[1].default_value=.25
    cam((.030-.03*u,-.235+.03*u,.335-.035*u),(.004,.030,.0),50,4,(0,0,.01),t)
SH['charge']=(s_phone,'phone')
# ================================================================ MOSQUE
# ================================================================ the Prophet's mosque: a quiet arcade, nobody drawn
M_=Set('mosque')
def mimg():
    im=Image.new('RGB',(512,1024),'#6E1620');d=ImageDraw.Draw(im);A=arch(400,860,20);d.polygon([(256+x,980-y) for x,y in A],fill='#C39A55');A=arch(376,838,20);d.polygon([(256+x,978-y) for x,y in A],fill='#7E1A24');A=arch(300,700,20);d.polygon([(256+x,950-y) for x,y in A],fill='#5C1018')
    for y in(20,1000): d.rectangle((0,y-8,512,y+8),fill='#C39A55')
    d.rectangle((0,0,8,1024),fill='#C39A55');d.rectangle((504,0,512,1024),fill='#C39A55');a=np.asarray(im).astype(float)*np.random.default_rng(2).normal(1,.09,(1024,512,1));p=TMP+'/carpet%d.png'%os.getpid();Image.fromarray(np.clip(a,0,255).astype('u1')).save(p);return p
CRP=img_mat(mimg(),.95,.4,.2);MRB=noise_mat('#D9CFC0','#F3ECE0',(2.5,2.5,1.2),(.12,.25),.03,.004,9,1.2);GRY=noise_mat('#5A5652','#807A72',(3,3,3),(.4,.6),.08,.005,8)
V=[];F=[];U=[]
for i in range(-9,10):
    for j in range(0,26): k=len(V);x,y=i*.62-.31,j*1.24-2;V+=[(x,y,0),(x+.62,y,0),(x+.62,y+1.24,0),(x,y+1.24,0)];F.append((k,k+1,k+2,k+3));U+=[(0,0),(1,0),(1,1),(0,1)]
o=mesh(V,F,CRP);uv=o.data.uv_layers.new();uv.data.foreach_set('uv',np.array([U[l.vertex_index] for l in o.data.loops],'f').ravel())
COLS=[-4.5,-1.5,1.5,4.5];ROW=[1.5+3*k for k in range(9)];CO=None
def column():
    a=[rev([(.36,0),(.36,.10),(.30,.16),(.33,.24),(.25,.30),(.235,.36),(.225,2.55),(.24,2.6)],MRB,32),rev([(.24,2.58),(.27,2.62),(.25,2.68),(.30,2.80),(.40,2.98),(.42,3.02),(.42,3.12)],GOLD,32),box((0,0,3.16),(.36,.36,.05),MRB,.01)];return a
CC=column()
for x in COLS:
    for y in ROW:
        for c in CC: q=link(bpy.data.objects.new('c',c.data));q.location=(x,y,0);[setattr(q.modifiers.new(z.name,z.type),'split_angle',.7) for z in c.modifiers if z.type=='EDGE_SPLIT']
for c in CC: c.location=(0,0,-60)
def vous(w,m1,m2,dep=.30,n=15):
    """two-tone round arch spanning w, foot at 0"""
    ri=w/2-.30;ro=ri+.42;o=[]
    V=[];F=[];MI=[]
    for k in range(n):
        for a in(k/n*pi,(k+1)/n*pi):
            for r in(ri,ro):
                for y in(-dep,dep): V.append((r*cos(a),y,r*sin(a)*1.05))
        b=k*8;F+=[(b,b+4,b+6,b+2),(b+1,b+3,b+7,b+5),(b,b+1,b+5,b+4),(b+2,b+6,b+7,b+3)];MI+=[k%2]*4
    return mesh(V,F,[m1,m2],False,0,mi=MI)
AX=vous(3,MRB,GRY);AY=vous(3,MRB,GRY);AY.rotation_euler=(0,0,pi/2)
def spand(): 
    ro=1.6;P=[(1.5,0),(1.5,2.05),(-1.5,2.05),(-1.5,0)]+[(ro*.93*cos(a),ro*.93*sin(a)*1.05) for a in np.linspace(pi,0,24)];P=[(max(-1.5,min(1.5,x)),z) for x,z in P];return prism(P,-.24,.24,PLW,0)
PLW=noise_mat('#CFC3AE','#E6DCC9',(2,2,2),(.8,.9),.12,.01,6);SX=spand();SY=spand();SY.rotation_euler=(0,0,pi/2);SRC=[AX,SX],[AY,SY]
for y in ROW:
    for x in(-3,0,3):
        for c in SRC[0]: q=link(bpy.data.objects.new('a',c.data));q.location=(x,y,3.2)
for x in COLS:
    for y in ROW[:-1]:
        for c in SRC[1]: q=link(bpy.data.objects.new('a',c.data));q.location=(x,y+1.5,3.2);q.rotation_euler=(0,0,pi/2)
for c in SRC[0]+SRC[1]: c.location=(0,0,-60)
box((0,13,5.28),(6,14,.04),PLW,0);box((0,27,3),(6,.05,3),PLW,0)
# brass lanterns down the nave
LGM=mat('#FFE3B0',.5,0,0,9,7.);LGM.cycles.emission_sampling='NONE';MLN=[]
for k,y in enumerate([3+3*i for i in range(8)]):
    for x in(-3,0,3):
        tube([(x,y,5.25),(x,y,3.75)],.008,BRS,6);rev([(.01,3.80),(.03,3.74),(.11,3.66),(.13,3.62),(.13,3.60),(.11,3.60)],BRS,8,(x,y,0),smooth=False);rev([(.105,3.60),(.12,3.45),(.10,3.28)],LGM,8,(x,y,0),smooth=False);rev([(.11,3.28),(.12,3.25),(.06,3.18),(.01,3.10)],BRS,8,(x,y,0),smooth=False);[tube([(x+.108*cos(a),y+.108*sin(a),3.60),(x+.124*cos(a),y+.124*sin(a),3.45),(x+.104*cos(a),y+.104*sin(a),3.28)],.006,BRS,5) for a in np.arange(8)/8*TAU]
        if x==0 or k%2==0: MLN.append(light('POINT',(x,y,3.0),None,(1,.70,.40),.12))
# mihrab niche at the far end with its own light
MA=arch(1.7,3.3,16);n=len(MA);prism([(x*1.25,z*1.10) for x,z in MA],26.80,26.94,GOLD,.02);prism([(x*1.17,z*1.065) for x,z in MA],26.72,26.85,MRB,.02);prism(MA,26.66,26.76,GRY,0);prism([(x*.86,z*.93) for x,z in MA],26.60,26.68,MRB,.01);ML2=light('AREA',(0,24.6,4.2),(0,26.8,1.6),(1,.84,.58),.8);MWN=[light('AREA',(-5.8,y,3.6),(0,y+1.0,0),(.66,.80,1),1.0,.9) for y in(4.5,10.5,16.5)]

KD=[('hair','sky','sand'),('cap','white',None),('hair','navy','char'),('turban','oat',None),('hair','olive','denim'),('cap','grey',None),('hair','wine','char'),('cap','white',None)]
def jm(x,y,i): k,c,p=KD[i%8];f=Fig(k,c,'fold',False,i%3,(x,y,0),0,sc=.97+.06*rnd(i),pants=p,hood=i%8 in(2,6),beard=True);f.nod(.26+.10*rnd(i+4));return f
ROW1=[jm(x*.62,3.05,k) for k,x in enumerate((-4,-3,-2,-1,1,2,3,4))];ROW2=[jm(x*.62+.31,4.25,(k*3+2)) for k,x in enumerate((-4,-3,-2,-1,0,1,2,3))];HIM=Fig('hair','rust','hang',live=True,beard=False);HIM.vis=True;GAP=light('SPOT',(0,2.4,3.1),(0,3.0,0),(1,.80,.50),.1);GAP.data.spot_size=.55;GAP.data.spot_blend=.6
M_.done()
def mosk(t,row,him):
    LF.hide_render=True;WB.inputs[0].default_value=(.35,.32,.34,1);WB.inputs[1].default_value=.24
    for l in MLN: en(l,26)
    en(ML2,240);[en(l,260) for l in MWN]
    [(f.show(row),f.breathe(t,i)) for i,f in enumerate(ROW1+ROW2)];HIM.show(him);en(GAP,90 if row else 0)
def s_row(t,u,a,b): mosk(t,True,False);cam((.25-.2*u,-.9+.55*u,1.72),(0,8,1.60),29,0,None,t)
def s_stand(t,u,a,b): HIM.g.o.location=(0,3.0,0);HIM.walk(0,0,1);HIM.nod(.26+.02*sin(t));mosk(t,False,True);e=io(u);cam((-.5+.45*e,-1.9+2.1*e,1.35+.1*e),(0,9,1.95),30,0,None,t)
def s_fill(t,u,a,b):
    q=pr(t,a+.1,a+2.35);y=lerp(.75,3.05,q*(2-q)*.35+q*.65);HIM.g.o.location=(0,y,0);k=cl(min(q*6+.3,(1-q)*5));g=io(pr(t,a+2.35,a+3.0));HIM.walk((y-.75)*5.2,k,g);HIM.nod(lerp(.02,.28,g));mosk(t,True,True);cam((.12-.1*u,-1.05+.42*u,1.74),(0,8,1.60),29,0,None,t)
SH.update(row=(s_row,'mosque'),stand=(s_stand,'mosque'),fill=(s_fill,'mosque'))
# ================================================================ dawn over the minaret; nobody is shown
T_=Set('minaret')
WHT=noise_mat('#C9B99C','#E6DAC2',(1.2,1.2,1.2),(.8,.92),.25,.02,9);DMG=noise_mat('#1E5A44','#2F7A5E',(3,3,3),(.35,.55),.12,.01,6);SK3=link(bpy.data.objects.new('sk',SKP.data));SK3.location=(0,10,-18);SK3.scale=(2,1,6);LMM=mat('#FFC56A',.6,0,0,9,5.)
def ring(r,z,h,m,x,y,n=40): return rev([(0,z),(r,z),(r,z+h),(0,z+h)],m,n,(x,y,0),smooth=False)
mx_,my_=1.35,9.
rev([(.62,0),(.62,3.0)],WHT,8,(mx_,my_,0),smooth=False);[ring(.66+.05*k,3.0+.10*k,.10,WHT,mx_,my_,8) for k in range(3)];rev([(.46,3.3),(.44,6.2)],WHT,24,(mx_,my_,0));[ring(.48+.06*k,6.2+.10*k,.10,WHT,mx_,my_,24) for k in range(3)];rev([(.32,6.5),(.31,8.3)],WHT,24,(mx_,my_,0));[ring(.34+.04*k,8.3+.07*k,.07,WHT,mx_,my_,24) for k in range(2)]
rev([(.33,8.44),(.38,8.62),(.34,8.95),(.18,9.35),(.04,9.65),(.02,9.9)],DMG,28,(mx_,my_,0));[ball(r,GOLD,(mx_,my_,z),16) for r,z in((.07,9.95),(.045,10.07))];c=crescent(.13,.03,GOLD,(mx_,my_,10.25))
for z0,r,n in((3.35,.72,16),(6.55,.56,14)):
    for k in range(n): a_=k/n*TAU;box((mx_+r*cos(a_),my_+r*sin(a_),z0+.14),(.014,.014,.14),WHT,0)
    q=rev([(r-.02,z0+.28),(r+.03,z0+.28),(r+.03,z0+.32),(r-.02,z0+.32)],WHT,n*2,(mx_,my_,0))
for z0,r in((1.2,.625),(4.0,.455),(4.9,.45),(7.0,.318)):
    for a_ in(-pi/2,-pi/2-.9,-pi/2+.9): P=[(x*.5,z*.55) for x,z in arch(.34,.9,8)];o=prism(P,-.02,.02,LMM if z0 in(3.35,7.0,4.0) else mat('#3A2A18',.8),0);o.location=(mx_+r*cos(a_),my_+r*sin(a_),z0);o.rotation_euler=(0,0,a_+pi/2)
rev([(1.75,0),(1.75,2.5),(1.85,2.55),(1.85,2.7),(1.70,2.75),(1.72,3.1),(1.84,3.5),(1.80,4.0),(1.52,4.6),(1.02,5.1),(.45,5.45),(.10,5.65),(.03,5.9)],DMG,64,(-1.7,12,0));rev([(1.76,0),(1.76,2.55),(1.87,2.57),(1.87,2.72),(1.0,2.75)],WHT,64,(-1.7,12,0));ball(.10,GOLD,(-1.7,12,5.95),16);crescent(.19,.04,GOLD,(-1.7,12,6.35))
for k in range(16): a_=-pi/2+(k-7.5)*.2;P=[(x*.5,z*.9) for x,z in arch(.42,.95,8)];o=prism(P,-.02,.02,LMM,0);o.location=(-1.7+1.765*cos(a_),12+1.765*sin(a_),1.5);o.rotation_euler=(0,0,a_+pi/2)
for k in range(-6,7):
    w=hole_wall(-.75,.75,2.3,arch(.95,1.85,12),0,.35,WHT);w.location=(k*1.5,7.6,0);box((k*1.5,8.6,1.0),(.74,.02,1.0),mat('#8A5A2E',.8,0,0,9,.35),0);[prism([(k*1.5-.56+.37*j,2.3),(k*1.5-.28+.37*j,2.3),(k*1.5-.28+.37*j,2.48),(k*1.5-.42+.37*j,2.62),(k*1.5-.56+.37*j,2.48)],7.62,7.80,WHT,0) for j in range(4)]
box((0,4,-.05),(14,9,.05),noise_mat('#8E8474','#B5AA96',(1.5,1.5,1.5),(.25,.5),.1,.006,8),0)
TS=light('SUN',(6,-2,3.0),(0,9,4),(1,.62,.36),.03);TA=light('AREA',(-6,-4,9),(0,9,3),(.62,.70,1),6);TW=[light('POINT',(x,8.3,1.5),None,(1,.60,.26),.2) for x in(-3,0,3)]
BRD=mat('#2A2430',.9,0,0);BR_=[]
for i in range(11): g=Grp();[g.add(mesh([(0,-.03,0),(0,.05,0),(s_*.17,.0,.05),(s_*.10,-.02,.03)],[(0,1,2,3)],BRD)) for s_ in(-1,1)];BR_.append(g)
T_.done()
def s_minaret(t,u,a,b):
    LF.hide_render=True;SKF(.75,.6,1.5,t*.02);WB.inputs[0].default_value=(.60,.52,.60,1);WB.inputs[1].default_value=.38;en(TS,2.6);en(TA,500);[en(l,45) for l in TW];e=io(u)
    for i,g in enumerate(BR_):
        k=i*.9;g.o.location=(-3.6+(t-a)*.75+(i%4)*.38+.3*sin(i),8.0+.4*i%2,5.4+.16*((i*5)%7)+.10*sin(t*1.1+i));f_=.55*sin(t*9+k*2);g.k[0].rotation_euler=(0,f_,0);g.k[1].rotation_euler=(0,-f_,0);g.o.rotation_euler=(0,0,-pi/2)
    cam((-.5+.5*e,-2.6+.9*e,1.0+1.6*e),(.15,9,6.1+1.0*e),27,0,None,t)
SH['minaret']=(s_minaret,'minaret')
