# المشاهد السبعة. PYTHON: python3 scene.py <مجلد> <أول لقطة> <آخر> <الخطوة> [نسبة الحجم] [العيّنات]
import bpy,sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dolls import *
from mathutils import Vector
FPS=30;END=21.6
CUT=[0,4.0,7.1,9.2,13.55,16.5,19.35,END]
cl=lambda x:max(0.,min(1.,x));pr=lambda t,a,b:cl((t-a)/(b-a));io=lambda x:x*x*(3-2*x);eo=lambda x:1-(1-x)**3;lerp=lambda a,b,q:a+(b-a)*q
rnd=lambda i:(math.sin(i*127.1+3.7)*43758.5453)%1
def base(samples,scale):
    bpy.ops.wm.read_factory_settings(use_empty=True);M.clear();materials();s=bpy.context.scene;r=s.render;r.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.08;c.denoising_quality='BALANCED';c.adaptive_min_samples=6;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=1;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4
    r.use_persistent_data=True;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=scale;r.image_settings.file_format='JPEG';r.image_settings.quality=96;r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','4'))
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.15
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.42,.4,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
    cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);s.collection.objects.link(o);s.camera=o;cam.dof.use_dof=True;return o
def look(o,p,t,lens=50,f=2.8,focus=None,shift=.12):
    o.location=p;d=Vector(t)-Vector(p);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.sensor_fit='VERTICAL';o.data.sensor_height=36;o.data.shift_y=shift;o.data.dof.aperture_fstop=f/2.2;o.data.dof.focus_distance=(Vector(focus or t)-Vector(p)).length
def area(p,t,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.size=size;l.energy=e;l.color=col;o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o);return o
def stage(back=9.,wall='green',w=26):
    g=Geo();n=int(w/1.15)+1
    for i in range(n):
        x=(i-n/2)*1.15+.6;a=g.n;g._box((x,back/2-7,-.15),(.57,back/2+8.5,.15),0);u=g.v[-1];g.u[-1]=np.stack([u[:,1],u[:,0]+i*7.3,u[:,2]],1)
    t=mesh('table',g,[M['walnut']],False,.025)
    # finer coordinates for the grain
    p=[(-w,back+1.6,-.4)];g=Geo();y=np.array([back+1.6]*2+[back+1.6]);P=np.array([[[-w,back+1.6,z],[w,back+1.6,z]] for z in(-3,0,30)],float);g.grid(P,0);mesh('wall',g,[M[wall]])
def lights(k=1.,key=(1,.84,.64)):
    a=area((-6,-6,9),(0,1,1),3.2,1150*k,key);b=area((7,3,6),(0,1,1),4,520*k,(1,.72,.5));c=area((0,-9,4),(0,2,1),7,150*k,(.7,.9,1));d=area((0,6.5,8),(0,10.6,2.5),4,420*k,(.75,1,.9));return a,b,c,d
KINDS=[('ghutra','maple','white'),('kufi','oak','cream'),('hair','maple','c0'),('check','oak','white'),('hair','dark','c1'),('ghutra','oak','cream'),('hair','maple','c3'),('kufi','dark','white'),('hair','oak','c2'),('check','maple','cream'),('hair','dark','c4'),('ghutra','dark','white')]
def beat(t,k=0.,sp=2.1): return math.sin(TAU*sp*t+k)
def ring(r=1.,w=.018,m='brass'):
    g=Geo();q=np.linspace(0,TAU,90);g.tube(np.stack([0*q,np.cos(q),np.sin(q)],1),w,0,n=8,cap=False);o=mesh('ring',g,[M[m]]);return o
def crowd(rows,cols,dx,dy,y0,lo=2,skip=None,arms=None,facing=0):
    L=[];i=0
    for r in range(rows):
        for c in range(cols):
            i+=1
            if skip and skip(r,c): continue
            x=(c-(cols-1)/2+(.5 if r%2 else 0)-.25)*dx+(rnd(i)-.5)*.15;k=KINDS[(i*5+r*3)%len(KINDS)];L.append(Doll(*k,arms=(arms(i) if arms else 'down'),lo=r>=lo,at=(x,y0+r*dy),yaw=(rnd(i+9)-.5)*.3+facing,seed=i))
    return L

# each shot: build() -> update(t)
def A():
    cam=base(*Q);stage(13);K=lights(1.);H=Doll('ghutra','maple','white',at=(0,0));C=crowd(6,9,1.32,1.45,1.5,1,lambda r,c:False)
    def u(t):
        q=io(pr(t,1.5,3.7));lk=lambda a,b:eo(pr(t,a,b));wob=math.exp(-t*1.6)*math.sin(t*17)*.32
        turn=-.75*io(pr(t,.25,.8))+1.5*io(pr(t,.95,1.75))-.75*io(pr(t,2.1,2.7));H.pose(turn=turn,roll=wob+.05*beat(t),bob=.03*math.sin(t*15)*math.exp(-t*1.2),pitch=.05,lag=-.25*wob)
        for d in C:
            a=2.0+.28*(d.at[1]-1.5)/1.45*.6;on=eo(pr(t,a,a+.35));sh=pr(t,2.4,3.6);d.pose(roll=.16*sh*beat(t,d.seed*.9),bob=.03*sh*beat(t,d.seed,4),turn=0,z=0)
        for l,e in zip(K,(1150,520,150,420)): pass
        cam_p=(lerp(.55,0,q),lerp(-2.6,-9.3,q),lerp(1.95,4.6,q));look(cam,cam_p,(0,lerp(0,2.2,q),lerp(1.95,1.3,q)),lerp(50,48,q),lerp(2.,3.2,q),(0,lerp(-.25,1,q),lerp(1.9,1.6,q)),lerp(.12,.08,q))
    return u
def B():
    cam=base(*Q);stage(11);lights(1.);L=[Doll(*KINDS[k],at=(x,y),seed=j) for j,(k,x,y) in enumerate([(3,-.62,0),(4,.62,.1),(0,-1.32,1.5),(6,0,1.35),(7,1.32,1.5),(2,-2.0,3),(1,-.68,2.9),(8,.68,3.0),(5,2.0,3)])]
    def u(t):
        s=t-4;amp=.05+.5*io(pr(t,5.2,6.1))
        for d in L:
            p=d.seed*.0+(.5*d.at[1]);b=beat(t,-p,1.9);d.pose(roll=amp*b,pitch=.12*amp*beat(t,1.2,3.8),bob=.12*amp*abs(beat(t,.6-p,1.9)),lag=-.5*amp*beat(t,-p-1.,1.9),bend=.05*amp*b)
        q=io(pr(s,0,3.1));look(cam,(lerp(1.6,-1.2,q),-4.6,lerp(1.75,2.05,q)),(0,.6,1.72),44,2.2,(lerp(.5,-.4,q),0,1.8),.17)
    return u
def C():
    cam=base(*Q);stage(11);lights(1.05);z=[mizmar() for _ in range(2)];R=[ring(w=.022) for _ in range(6)];L=[Doll(*KINDS[k],at=(x,y),seed=j,yaw=yw) for j,(k,x,y,yw) in enumerate([(2,-1.5,-.7,2.6),(3,.05,-1.3,3.0),(8,1.5,-.7,3.5)])]
    AX=[Vector((.80,-.55,-.22)),Vector((-.80,-.55,-.22))];BL=[Vector((-.15,.2,3.25)),Vector((.35,2.1,4.55))]
    def u(t):
        s=t-7.1
        for i,o in enumerate(z):
            j=eo(pr(s,-.25+.15*i,.45+.15*i));k=1+.045*beat(t,i*2,3.1);v=(AX[i]+Vector((0,0,.05*beat(t,i,1.7)))).normalized();o.location=BL[i]-v*(1.53*1.45+3.2*(1-j));o.scale=(1.45,1.45*k,1.45*k);o.rotation_euler=v.to_track_quat('X','Z').to_euler()
        for i,o in enumerate(R):
            m=i%2;g=((s*1.1+(i//2)/3+m*.17)%1);v=AX[m].normalized();o.location=BL[m]+v*(.12+1.55*g);o.rotation_euler=v.to_track_quat('X','Z').to_euler();q=1.08+.32*g;w=1-.0*g;o.scale=(w,q,q);o.hide_render=s<.35 or g>.94
        for d in L:
            a=io(pr(s,.3,.9));b=beat(t,d.seed*1.3,2.3);d.pose(bend=.16*a*b,fwd=-.16*a,roll=.3*a*b,pitch=-.22*a,bob=.05*a*beat(t,0,5),lag=-.2*a*b)
        q=io(pr(s,0,2.1));look(cam,(lerp(-.7,.4,q),lerp(-9.0,-8.3,q),2.6),(0,.6,2.2),42,3.0,(0,.2,2.6),.08)
    return u
def D():
    cam=base(*Q);stage(16,w=34);lights(1.25);L=crowd(9,9,1.25,1.4,0,2,arms=lambda i:'swing' if rnd(i+3)>.55 else 'down')
    def u(t):
        s=t-9.2;a=.12+.16*io(pr(t,9.8,10.6))+.38*io(pr(t,11.3,12.2))
        for d in L:
            p=d.at[1]*.42+d.at[0]*.12;b=beat(t,-p,.95);d.pose(bend=1.15*a*b,wave=.45*a*beat(t,-p-.9,.95),roll=.55*a*beat(t,-p-.7,.95),bob=.06*a*beat(t,-p,1.9),lag=-.45*a*beat(t,-p-1.2,.95))
        q=io(pr(s,0,4.35));look(cam,(lerp(-3.2,2.2,q),lerp(-5.2,-7.6,q),lerp(3.0,6.6,q)),(0,lerp(2.0,3.2,q),lerp(1.35,.8,q)),lerp(44,42,q),3.2,(0,lerp(.4,2.4,q),1.5),.12)
    return u
def E():
    cam=base(*Q);stage(11);lights(1.);L=[Doll(*KINDS[k],at=(x,y),seed=j,arms='swing') for j,(k,x,y) in enumerate([(0,-1.15,.2),(1,1.2,.2),(3,.03,-.75)])]
    def u(t):
        s=t-13.55;a=.3+.7*io(pr(t,14.2,15.4))
        for d in L:
            p=.35*d.seed;b=beat(t,-p,.82);d.pose(bend=1.0*a*b,wave=.55*a*beat(t,-p-1.1,.82),roll=.4*a*beat(t,-p-.8,.82),lag=-.5*a*beat(t,-p-1.2,.82),pitch=.05,bob=.05*a*abs(b))
        q=pr(s,0,2.95);look(cam,(lerp(.8,-.5,q),lerp(-9.6,-8.6,q),2.1),(0,0,1.35),46,3.2,(0,-.5,1.5),.07)
    return u
def rose():
    g=Geo();q=np.linspace(0,1,24);g.lathe([(.001,.0),(.26,0),(.33,.06),(.36,.24),(.3,.46),(.16,.62),(.13,.74),(.17,.84),(.15,.84),(.11,.74),(.12,.6),(.001,.5)],2,n=48)
    g.tube(np.stack([0*q,0*q,.55+q*1.05],1),.028,0,w=np.clip(q,.01,1),n=10)
    for j,(h,a) in enumerate([(.95,.4),(1.2,3.4),(1.38,5.6)]):
        u=np.linspace(0,1,10)[:,None];v=np.linspace(-1,1,7)[None];w=.13*np.sin(u*pi)**.8*v;l=.36*u;P=np.stack([l*cos(a)-w*sin(a),l*sin(a)+w*cos(a),h+.18*u-.16*u*u*1.6+.05*np.abs(v)*np.sin(u*pi)],-1);g.grid(P,0,(h-.55)/1.05)
    for j in range(17):
        a=j*2.4;k=(j/16)**.8;r0=.03+.2*k;H=.3-.05*k;op=.12+.75*k*k;u=np.linspace(0,1,10)[:,None];v=np.linspace(-1,1,13)[None];wd=(1.25-.35*k)*(.35+.65*np.sin(np.clip(u*1.15,0,1)*pi/2))*(1-.25*u**6);th=a+v*wd;r=r0*np.sin(np.clip(u*1.4,0,1)*pi/2)+op*.16*u**2.6+.012*v*v
        z=1.6+H*u*(1.0)-op*.12*u**4-.05*u**5*v*v;g.grid(np.stack([r*np.cos(th),r*np.sin(th),z+0*v],-1),1,1.)
    for j in range(5): a=j*TAU/5;u=np.linspace(0,1,7)[:,None];v=np.linspace(-1,1,5)[None];w=.05*(1-u)*v;l=.02+.17*u;g.grid(np.stack([l*cos(a)-w*sin(a),l*sin(a)+w*cos(a),1.6-.07*u+0*v],-1),0,1.)
    o=mesh('rose',g,[M['leaf'],M['rose'],M['glaze']]);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.007;V,W,_=g.arr()
    def pose(b,at):
        G=np.linspace(0,1,60);a=b*G**1.3;d=1.05/59;cx=np.cumsum(np.sin(a)*d);cz=np.cumsum(np.cos(a)*d);P=V.copy();i=W>0;h=np.clip((V[:,2]-.55)/1.05,0,1);A=np.interp(h,G,a);ex=np.maximum(V[:,2]-1.6,0)
        X=np.interp(h,G,cx)+V[:,0]*np.cos(A)+ex*np.sin(A);Z=.55+np.interp(h,G,cz)-V[:,0]*np.sin(A)+ex*np.cos(A);P[i,0]=X[i];P[i,2]=Z[i];P=P*1.12+np.array(at);o.data.vertices.foreach_set('co',P.astype('f').ravel());o.data.update()
    return pose
def F():
    cam=base(*Q);stage(11);lights(1.);area((-1.5,-3,6.5),(0,0,1.6),1.2,330,(1,.88,.74));g=Geo();g.lathe([(.001,0),(.5,0),(.52,.05),(.48,.1),(.17,.16),(.14,.5),(.34,.58),(.42,.61),(.42,.68),(.001,.68)],0,n=64);mesh('ped',g,[M['oak']]);ro=rose()
    L=[]
    for j,(a,k,r) in enumerate([(-2.72,1,1.5),(-3.5,2,1.62),(-4.3,0,1.85),(-.42,3,1.5),(.36,6,1.62),(1.16,7,1.85)]):
        x,y=r*cos(a),r*sin(a);L.append(Doll(*KINDS[k],arms='point',at=(x,y),yaw=math.atan2(-y,-x)+pi/2+.12,seed=j))
    def u(t):
        s=t-16.5;ro(.3*beat(t,0,.62)+.05*beat(t,1,1.3),(0,0,.68))
        for d in L:
            a=eo(pr(s,.05+.1*d.seed,.6+.1*d.seed));n=beat(t,d.seed*1.1,1.7);d.pose(fwd=lerp(-.16,.3,a)+.015*n,roll=0,pitch=.12+.07*n*a,turn=.06*beat(t,d.seed,1.1),bob=.012*n)
        q=io(pr(s,0,2.9));look(cam,(lerp(.5,-.35,q),lerp(-9.7,-8.9,q),lerp(3.3,3.0,q)),(0,0,1.5),44,3.0,(0,-.1,2.0),.08)
    return u
def G_():
    cam=base(*Q);stage(11);K=lights(.62);P=[(-1.25,-.7),(1.25,-.7),(-1.25,1.5),(1.25,1.5)];kk=[0,3,1,5];L=[Doll(*KINDS[k],arms='up',at=p,seed=j) for j,(k,p) in enumerate(zip(kk,P))]
    g=Geo();g._box((0,.4,.07),(1.95,1.95,.09),0);g._box((0,.4,.2),(1.8,1.8,.06),0);mesh('floor',g,[M['oak']],False,.03)
    g=Geo();g._box((0,0,.08),(1.95,1.75,.09),0);g._box((0,0,.24),(2.1,1.9,.07),0)
    for sy in(-1,1): n=g.n;g.v.append(np.array([[-1.95,sy*1.72,.3],[1.95,sy*1.72,.3],[0,sy*1.72,1.42]]));g.u.append(g.v[-1]);g.w.append(np.zeros(3));g.f.append((n,n+1,n+2));g.m.append(1);g.n+=3
    roof=mesh('roof',g,[M['cream'],M['white']],False,.02);g=Geo();g.lathe([(.001,-.03),(.27,-.03),(.27,.04),(.2,.04),(.2,.0),(.001,.0)],0,n=40);V=g.v[0].copy();g.v=[np.stack([V[:,0],V[:,2]-1.76,V[:,1]+.72],1)];w=mesh('win',g,[M['brass']]);w.parent=roof
    T=[];th=math.atan2(1.14,2.0)
    for sx in(-1,1):
        for r in range(6):
            for c in range(9):
                g=Geo();q=np.linspace(0,pi,12);l=np.linspace(-.23,.23,2);A=.21*np.cos(q);B_=.1*np.sin(q);Pn=np.array([[[x,a,b*(1+x*.5)] for a,b in zip(A,B_)] for x in l]);g.grid(Pn,0);Pn2=Pn*[1,.88,.75];g.grid(Pn2,0);o=mesh('t',g,[M['tile']]);T.append((o,sx,r,c))
    T0=[]
    for o,sx,r,c in T:
        d=.18+r*.375;o.parent=roof;p=(sx*d*cos(th),(c-4)*.425,1.5-d*sin(th)+.0);T0.append(p);o.location=p;o.rotation_euler=(0,sx*th if sx>0 else -th,0) if sx>0 else (0,-th,pi) ;o.rotation_euler=(0,th,0) if sx>0 else (0,-th,0)
    g=Geo();g.tube([(-0,-1.95,1.52),(0,1.95,1.52)],.09,0,n=16);rd=mesh('ridge',g,[M['tile']]);rd.parent=roof
    # lamp
    g=Geo();g.tube([(0,0,0),(0,0,-.5)],.012,0,n=8);g.lathe([(.03,-.48),(.1,-.52),(.22,-.7),(.2,-.7),(.02,-.55)],0,n=32);g.ball((0,0,-.7),.085,1,n=20,m=12);lamp=mesh('lamp',g,[M['brass'],M['glow']]);pl=bpy.data.lights.new('p','POINT');pl.energy=95;pl.color=(1,.66,.32);pl.shadow_soft_size=.09;po=bpy.data.objects.new('p',pl);bpy.context.scene.collection.objects.link(po)
    # cradle
    g=Geo();x=np.linspace(-.42,.42,9);q=np.linspace(pi,TAU,14)
    for s_ in(1.,.9): g.grid(np.array([[[a,.27*s_*cos(b),.27*s_*sin(b)*1.05+.5] for b in q] for a in x]),0)
    for sx in(-1,1):
        q2=np.linspace(0,TAU,28,endpoint=False);g.lathe([(.001,-.025),(.3,-.025),(.3,.025),(.001,.025)],0,n=28);V=g.v[-1];g.v[-1]=np.stack([V[:,2]+sx*.43,V[:,0],V[:,1]*1.0+.5],1);q3=np.linspace(-.95,.95,14);g.tube([(sx*.43,.5*sin(b),.62-.5*cos(b)) for b in q3],.03,0,n=8)
    g.ball((0,0,.5),(.38,.22,.13),1,n=24,m=12);cr=mesh('cradle',g,[M['maple'],M['white']]);cr.location=(0,.35,.24);cr.scale=(1.05,)*3;cr.rotation_euler=(0,0,.3)
    def u(t):
        s=t-19.35;a=.03+.10*io(pr(t,19.7,20.2))+.34*io(pr(t,20.25,21.5));w=.8;ph=-19.62*TAU*w;swing=math.sin(TAU*w*t+ph);b=a*swing
        if t>20.9: b=lerp(b,.5,io(pr(t,20.9,21.6))*.9)
        tops=[]
        for d in L:
            j=.05*a*math.sin(9*t+d.seed);d.pose(bend=1.3*b+j,wave=.25*b,roll=-1.0*b,lag=-.4*b,bob=-.045-.03*abs(b),z=.24);tops.append(np.array([d.at[0]+d.top[0],d.at[1]+d.top[1],d.top[2]+.24]))
        m=np.mean(tops,0);dz=(tops[1][2]+tops[3][2]-tops[0][2]-tops[2][2])/2;ang=-math.atan2(dz,2.5)+.26*b;roof.location=(m[0],m[1],m[2]-.03);roof.rotation_euler=(.03*b,ang,0)
        for i,((o,sx,r,c),p) in enumerate(zip(T,T0)):
            t0=20.45+.95*rnd(i+2)+(0 if r>=4 else .5);f=max(0,t-t0) if sx>0 and rnd(i+7)>.35 else 0;o.location=(p[0]+f*.9+f*f*.8,p[1],p[2]-(f*.45+f*f*2.4));o.rotation_euler=(rnd(i)*f*2,(th if sx>0 else -th)+f*1.6,0)
        la=-1.5*a*math.sin(TAU*w*t+ph-.9);x,y,h=roof.location;lamp.location=(x+.0,y,h-.02);lamp.rotation_euler=(0,la,0);po.location=(x-math.sin(la)*.83,y,h-math.cos(la)*.83)
        cr.rotation_euler=(.5*b*0,.0,.3);q=io(pr(s,0,2.25));look(cam,(lerp(-1.4,-.3,q),lerp(-10.9,-10.3,q),2.35),(lerp(0,.2,q),.3,1.95),42,3.2,(0,-.4,1.6),.1)
    return u
SH=[A,B,C,D,E,F,G_]
Q=(int(sys.argv[6]) if len(sys.argv)>6 else 28,int(sys.argv[5]) if len(sys.argv)>5 else 100)
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    F_=[float(x)*FPS for x in sys.argv[2][2:].split(',')] if sys.argv[2].startswith('t=') else range(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
    cur=None
    for f in F_:
        t=f/FPS;p=f'{out}/{int(round(f)):04d}.jpg'
        if os.path.exists(p) and not sys.argv[2].startswith('t='): continue
        i=max(k for k in range(7) if t>=CUT[k]-1e-6);T0_=time.time()
        if i!=cur: up=SH[i]();cur=i
        up(t);bpy.context.scene.render.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True);print('F',int(round(f)),i,round(time.time()-T0_,1),file=sys.stderr,flush=True)
