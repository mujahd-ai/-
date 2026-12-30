# ================================================================ one flame lights the next
C_=Set('candle')
box((0,1.2,-.04),(3,1.8,.04),WDH,.004);box((0,3.4,1),(4,.05,2),PLAS,0)
LMP=[(-.13+.17*(i%2)+.035*i,.27*i,0) for i in range(6)];LFL=[];LPT=[]
for i,p in enumerate(LMP): oil(p,1);f=flame(.055);f.location=(p[0],p[1],.17);LFL.append(f);q=light('POINT',(p[0],p[1],.25),None,(1,.56,.22),.03);LPT.append(q)
TP=Grp();TP.add(tube([(0,0,0),(.30,-.55,.34)],.0035,mat('#C9A36A',.8,0,.2,80),8));TFL=flame(.032);TPL=light('POINT',(0,0,0),None,(1,.56,.22),.02)
CF=light('AREA',(-1,-1.5,1.6),(0,.2,.1),(.5,.65,1),1.4)
C_.done()
def s_candle(t,u,a,b):
    SKF(0,0,0,0);LF.hide_render=True
    for i,(f,q) in enumerate(zip(LFL,LPT)):
        g=eo(pr(t,a-1+i*0,a-.5)) if i==0 else back(pr(t,a+.62+.40*(i-1),a+.95+.40*(i-1)),1.4);f.hide_render=g<=.02;w=.055*max(g,.02);f.scale=(w*(1+.05*sin(t*13+i)),w,w*(1+.10*sin(t*10+i*2)+.05*sin(t*17+i)));f.rotation_euler=(.05*sin(t*7+i),.08*sin(t*5.3+i),0);en(q,2.6*g*(1+.06*sin(t*9+i*2)))
    # a taper carries the first lamp's flame to the others
    K=[(a-.5,0),(a+.25,0)]+[(a+.62+.40*k,k+1) for k in range(5)]+[(b+.4,6)];tip=lambda k:Vector((*(LMP[k][:2] if k<6 else (.5,1.7)),.185))
    for (t0,k0),(t1,k1) in zip(K,K[1:]):
        if t0<=t<=t1: q=io(pr(t,t0,t1));p=tip(k0).lerp(tip(k1),q)+Vector((0,0,.05*sin(pi*q)))
    TP.o.location=p;TFL.location=p;TFL.scale=(.032,.032,.034*(1+.1*sin(t*12)));TPL.location=p+Vector((.02,-.02,.05));en(TPL,1.0)
    en(CF,30);WB.inputs[0].default_value=(.10,.14,.26,1);WB.inputs[1].default_value=.22;e=io(u);cam((-.20+.10*e,-.72-.06*e,.50+.06*e),(.05+.02*e,.42,.235+.02*e),36,2.8,(0,.1+.35*e,.17),t)
# ================================================================ the clip goes out to family
P_=Set('phone')
box((0,.3,-.04),(1.6,1.4,.04),WDH,.004);PG=Grp((0,0,.012))
def rrect(w,h,r,n=8): return [(sx*(w-r)+r*cos(a),sy*(h-r)+r*sin(a)) for sx,sy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)) for a in np.linspace(a0,a0+pi/2,n)]
def slab(P,z0,z1,m,bev=0): n=len(P);return mesh([(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P],[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,False,bev)
PG.add(slab(rrect(.0375,.079,.009),-.004,.0040,mat('#2A2C30',.25,1.,0),.0015),slab(rrect(.0362,.0777,.008),.0035,.0045,mat('#050507',.08,0,0,9,0,1.),0))
SCM=bpy.data.materials.new('scr');SCM.use_nodes=True;_n,_L=NT(SCM);_p=_n['Principled BSDF'];_t=_n.new('ShaderNodeTexImage');SCI=[bpy.data.images.load(f'{D}/tex/s{i}.png') for i in range(5)];_t.image=SCI[0];_L(_t.outputs[0],_p.inputs['Emission Color']);_p.inputs['Emission Strength'].default_value=1.0;_p.inputs['Base Color'].default_value=(0,0,0,1);_p.inputs['Roughness'].default_value=.12;SCT=_t
_P=rrect(.0350,.0765,.007);SC_=mesh([(x,y,.0047) for x,y in _P],[tuple(range(len(_P)))],SCM);uv=SC_.data.uv_layers.new();uv.data.foreach_set('uv',np.array([(_P[l.vertex_index][0]/.070+.5,_P[l.vertex_index][1]/.153+.5) for l in SC_.data.loops],'f').ravel());PG.add(SC_);PG.o.rotation_euler=(0,0,.10)
for o in S.objects: pass
oil((-.13,.17,0));PFL=flame(.055);PFL.location=(-.13,.17,.17);PPL=light('POINT',(-.13,.17,.25),None,(1,.56,.22),.03);PKL=light('AREA',(.5,.5,.9),(0,0,0),(.62,.75,1),.6)

for i in range(33): a=i/33*TAU+.1;ball(.0042,noise_mat('#4A2412','#7A4422',(90,90,90),(.25,.4),.05,.0005,3) if i==0 else S.objects[-1].data.materials[0],(.095+.040*cos(a)+.006*sin(3*a),.02+.055*sin(a),.0042),12)
P_.done()
def s_phone(t,u,a,b):
    LF.hide_render=True;SCT.image=SCI[0 if t<a+.55 else 1 if t<a+.95 else 2 if t<a+1.35 else 3 if t<a+1.75 else 4];PFL.scale=(.055,.055,.055*(1+.1*sin(t*10)));PFL.rotation_euler=(.05*sin(t*7),.07*sin(t*5),0);en(PPL,1.1*(1+.05*sin(t*9)));en(PKL,3.2);WB.inputs[0].default_value=(.10,.14,.26,1);WB.inputs[1].default_value=.25
    cam((.030-.03*u,-.225+.03*u,.335-.035*u),(.004,.026,.0),50,4,(0,0,.01),t)
# ================================================================ homes: one window after another
H_=Set('wall')
BRK=noise_mat('#6E6256','#9A8B78',(1.6,1.6,1.6),(.85,.95),.4,.03,10);FLRM=noise_mat('#A98A63','#C7A87E',(3,3,3),(.85,.95),.1,.01,3);HW=[];HX=[-1.75,0,1.75];HZ=[0,2.35,4.70]
AW=arch(1.0,1.55,10)
for r_,z0 in enumerate(HZ):
    for c_,x0 in enumerate(HX):
        i=r_*3+c_;A=[(x,z+.62) for x,z in AW];w=hole_wall(-.875,.875,2.35,A,0,.22,BRK);w.location=(x0,0,z0)
        n=len(A);cc=np.array([0,1.35]);B=[tuple(cc+(np.array(q)-cc)*1.12) for q in A];V=[(x,-.045,z) for x,z in A]+[(x,-.045,z) for x,z in B]+[(x,.01,z) for x,z in B]+[(x,.02,z) for x,z in A];F=[f for k in range(n) for j in[(k+1)%n] for f in[(k,j,j+n,k+n),(k+n,j+n,j+2*n,k+2*n),(k,k+3*n,j+3*n,j)]];o=mesh(V,F,IV2);o.location=(x0,0,z0);box((x0,-.07,z0+.55),(.66,.13,.04),IV2,.012)
        box((x0,1.7,z0+1.17),(.86,.02,1.15),FLRM,0);box((x0-.87,.95,z0+1.17),(.01,.75,1.15),FLRM,0);box((x0+.87,.95,z0+1.17),(.01,.75,1.15),FLRM,0);box((x0,.95,z0+2.30),(.86,.75,.01),FLRM,0);box((x0,.95,z0+.02),(.86,.75,.02),WDH,0)
        l=light('POINT',(x0+(.45 if i%2 else -.45),1.0,z0+1.75),None,(1,.60,.28),.10);HW.append(l);lamp_=ball(.09,mat('#FFD9A0',.6,0,0,9,5.),(x0+(.45 if i%2 else -.45),1.35,z0+1.80),16);lamp_.name='wl%d'%i
        for sg in(-1,1):
            V=[];F=[]
            for k in range(13):
                for j in range(25): uu=j/24;V.append((x0+sg*(.52-(.26+.03*sin(k*.4))*uu),.30+.022*sin(uu*TAU*4+k*.2),z0+2.2-1.7*k/12))
            for k in range(12):
                for j in range(24): q=k*25+j;F.append((q,q+1,q+26,q+25))
            mesh(V,F,[CURT,noise_mat('#2F4A5E','#4A6A80',(60,60,3),(.8,.95),.15,.004,3),noise_mat('#C9B894','#E0D2B2',(60,60,3),(.8,.95),.15,.004,3)][i%3],True)
HM={}
def hum(kind,at,rz,i,sc=1.):
    b=Body(kind,MM if kind!='hair' else dict(shirt=noise_mat('#2C4A66','#3F6385',(20,20,20),(.8,.95),.1,.005,4),trouser=BR,shoe=BR,skin=SK,beard=BR,hair=BR));o=link(bpy.data.objects.new('hu',b.mesh()));o.location=at;o.rotation_euler=(0,0,rz);o.scale=(sc,)*3;HM[i]=(b,o);return o
hum('ghutra',(.0,.95,HZ[1]-.33),.35,4);hum('kufi',(-1.75,.75,HZ[2]-.10),2.7,6);hum('hair',(1.75,.95,HZ[0]-.33),.5,2,.98)
# covered women from behind / the side: long khimar, hands raised under it
KH=[noise_mat('#1B1A22','#2B2A36',(16,16,16),(.8,.95),.15,.006,5,sheen=.3),noise_mat('#4A3A4E','#66546C',(16,16,16),(.8,.95),.15,.006,5,sheen=.3)]
def khimar(at,rz,m,sc=1.):
    n=72;V=[];F=[];PR=[(1.66,.004),(1.655,.05),(1.62,.095),(1.55,.118),(1.47,.12),(1.40,.115),(1.34,.15),(1.28,.205),(1.18,.235),(1.0,.26),(.8,.285),(.55,.31),(.3,.335),(0,.36)]
    for z,r in PR:
        for k in range(n):
            a=k/n*TAU;d=max(0,(1.35-z)/1.35);f=1+.05*d*sin(9*a+2*z)+.025*d*sin(17*a);ov=.80 if z<1.4 else 1.05;y=-r*cos(a)*ov*f;x=r*sin(a)*f*(1.0 if z<1.4 else .86);y-=.13*math.exp(-((z-1.12)/.14)**2)*max(cos(a),0)**1.5;V.append((x,y,z))
    for j in range(len(PR)-1): F+=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n)]
    o=mesh(V,F,m,True);s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1;o.location=at;o.rotation_euler=(0,0,rz);o.scale=(sc,)*3;return o
khimar((1.72,.95,HZ[1]-.30),2.5,KH[0]);khimar((-1.72,.95,HZ[1]-.32),-.7+pi,KH[1],.98);khimar((.05,.75,HZ[2]-.10),2.9,KH[1]);hum('ghutra',(1.70,.75,HZ[2]-.10),2.6,8);khimar((-1.70,.95,HZ[0]-.32),2.4,KH[0]);hum('kufi',(.02,.95,HZ[0]-.33),-.4,1)
HK=light('AREA',(-3,-6,7),(0,0,3.4),(.55,.70,1),3.);SNW=None
box((0,-.11,2.32),(2.7,.10,.05),IV2,.01);box((0,-.11,4.67),(2.7,.10,.05),IV2,.01)
box((0,.10,7.16),(2.75,.24,.12),IV2,.015);SK2=link(bpy.data.objects.new('st',STO.data));SK2.location=(0,-3,-1)
H_.done()
ORD=[4,2,6,5,3,7,0,8,1]
def s_wall(t,u,a,b):
    LF.hide_render=True;en(HK,520);WB.inputs[0].default_value=(.10,.15,.30,1);WB.inputs[1].default_value=.35
    for i,l in enumerate(HW): k=ORD.index(i);g=io(pr(t,a-.6 if k==0 else a+.35+.27*(k-1),a-.4 if k==0 else a+.65+.27*(k-1)));en(l,38*g);S.objects['wl%d'%i].hide_render=g<.3
    for i,(b_,o) in HM.items(): b_.set(o.data,duaR(t+i,1,-.05))
    e=io(u);cam((-.35+.5*e,-3.1-5.6*e,3.9+.2*e),(0,.3,3.75+1.55*e),36,0,None,t)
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
M_.done()
def s_mosque(t,u,a,b):
    LF.hide_render=True;WB.inputs[0].default_value=(.35,.32,.34,1);WB.inputs[1].default_value=.22
    for l in MLN: en(l,26)
    en(ML2,240);[en(l,260) for l in MWN]
    v=u
    if a<30: cam((.0,-1.4+2.4*v,1.25+.15*v),(0,12,2.35),30,0,None,t)
    else: cam((-.9+.5*v,4.6+1.0*v,1.0),(.9-.3*v,12,3.35),32,0,None,t)
