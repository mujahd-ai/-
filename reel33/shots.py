# one function per shot: rings, heart, moons, light, camera
def gyro(t,w=1.,only=None):
    for k,r in enumerate(RG): r.rot(spin(k,t,w));r.g.o.location=(0,0,0)
def moon_at(i): return MOONS[i].location
def hide(v=True):
    for o in [CORE]+[q[0] for q in SHELL]+[q for g in RG for q in g.g.k]:
        if o.hide_render!=v: o.hide_render=v
def s_hook(t,u,a,b):
    e=eo(pr(t,0,2.3));w=2.1;[r.f(-9,1.1,.05) for r in RG];gyro(t+.9*(1-math.exp(-t*1.2)),1.25);crust(.55+.25*sin(t*5)**2,None,t);heart(1.25+.35*sin(t*5)**2);BMS.default_value=.05
    moons(t,lambda i:io(pr(t,.62,1.0)) if i==1 else 0,.9);lit(1);g=lerp(-.55,0,e);d=lerp(2.55,9.2,e);cam((d*sin(g),-d*cos(g),lerp(.15,2.3,e)),(0,0,lerp(.28,.42,e)),lerp(34,38,e),lerp(0,0,e),None,lerp(-.22,0,e))
def s_week(t,u,a,b):
    def L_(i):
        if i==1: return io(pr(t,4.0,4.2))
        if i==2: return .0 if t<4.42 else io(pr(t,4.42,4.62))
        return io(pr(t,5.0+(i-3)*.09,5.2+(i-3)*.09)) if 2<i<8 else 0
    gyro(t*.5+1,1.);[r.f(-9,.5) for r in RG];crust(.4,None,t);heart(.9);hide();BMS.default_value=0;moons(t,L_,1.1);lit(.85);q=io(u);A=-pi/2-lerp(.6,4.6,q)/30*TAU;R=MR+2.35;c=Vector((R*cos(A-.25),R*sin(A-.25),-.62));f=Vector((MR*cos(A),MR*sin(A),MZ+.28));cam(c,f,34,1.4,(MR*cos(A-.02),MR*sin(A-.02),MZ))
def s_month(t,u,a,b):
    gyro(t*.5+1,1.);[r.f(-9,.5) for r in RG];crust(.45,None,t);heart(1.);BMS.default_value=.10;p=io(pr(t,6.25,6.7));moons(t,lambda i:(1-io(pr(t,5.9+i*.03,6.2+i*.03))) if 0<i<8 and i!=1 else float(i==1),1.);lit(1.);e=io(u);A=lerp(.0,.35,e);d=lerp(5.2,6.2,e);cam((d*sin(A),-d*cos(A),lerp(6.4,8.4,e)),(0,-.1,-.6+.9),32,0)
def s_core(t,u,a,b):
    gyro(t*.45+2,1.);[r.f(-9,.7) for r in RG];x=io(u);crust(lerp(.3,1.5,x),None,t);heart(lerp(1.,2.3,x));BMS.default_value=.05;moons(t,lambda i:float(i==1));lit(.8);d=lerp(3.5,2.7,x);cam((d*.35,-d*.93,.35),(0,0,.26),38,2.2,(0,-CR,0))
def s_hush(t,u,a,b):
    e=io(cl(u*1.15));[r.f(-9,lerp(.6,.0,e)) for r in RG]
    for k,r in enumerate(RG): r.rot(spin(k,9.3*.45+2+(t-9.3)*.45*(1-.5*u)).slerp(Quaternion(AX[k],.35*(k-2)),e));r.g.o.location=(0,0,0)
    crust(lerp(.8,.25,e),None,t);heart(lerp(1.5,.8,e));BMS.default_value=lerp(.05,.34,io(pr(t,9.5,11)));moons(t,lambda i:0,.6);lit(lerp(.9,.55,e));d=lerp(7.2,6.0,io(u));cam((.9-.9*u,-d,-.75+.25*u),(0,0,.62),32,0)
def stack(t,n,upto=None,ph=None):
    """rings rest at their levels; the n-th one is arriving at time a"""
def phrase(n,t,u,a,b,view):
    for k,r in enumerate(RG):
        if k<n: r.f(-9,.8);r.rot(ID);z=TZ[k]
        elif k==n:
            e=io(pr(t,a-.05,a+.55));ed=r.edge(t+.10);r.f(ed,1.7);c=cl((r.w/2-max(ed,-r.w/2))/r.w) if ed<8 else 0;turn=lerp(-.62,.62,io(c))*r.half;r.rot(Quaternion(AX[k],1.0*(1-e))@Quaternion((0,0,1),turn));z=TZ[k]*e
        else: r.f(9,0,.05);r.rot(Quaternion(AX[k],(.42 if n==0 else .20)*sin(t*.8+k*2.1)+(.25 if n==0 else .10)*(-1)**k)@Quaternion((0,0,1),t*.4*(-1)**k));z=TZ[k]-.12-.10*(k-n)
        r.g.o.location=(0,0,z)
    crust(.25+.16*n+.10*u,None,t);heart(1.+.18*n);BMS.default_value=.16;moons(t,lambda i:float(i<=(n+u)*6-.5),.7);lit(1.);view(io(u))
def V_(az0,az1,d0,d1,h0,h1,look,lens=40,f=2.8):
    def v(n,x): A=lerp(az0,az1,x);d=lerp(d0,d1,x);z=TZ[n];cam((d*sin(A),-d*cos(A),z+lerp(h0,h1,x)),(0,0,z+look),lens,f,(RR[n]*sin(A),-RR[n]*cos(A),z))
    return v
VW=[V_(-.30,.12,5.0,4.5,.9,.45,.34),V_(.34,-.10,4.9,4.6,-.35,-.10,.44),V_(-.28,.16,5.2,4.9,1.15,.55,.62),V_(.30,-.12,6.7,6.2,.25,.45,1.02),V_(-.22,.14,7.0,6.6,.75,.75,1.12,38)]
for n_ in range(5): globals()[f's_p{n_+1}']=(lambda n:lambda t,u,a,b:phrase(n,t,u,a,b,lambda x:VW[n](n,x)))(n_)
def tower(t,pw=2.,orb=0.,amp=.0):
    for k,r in enumerate(RG): r.f(-9,pw);r.rot(Quaternion((0,0,1),amp*sin(t*.7+k*.9)));r.g.o.location=(0,0,TZ[k])
def s_times(t,u,a,b):
    day=io(pr(t,26.95,27.25))*(1-io(pr(t,28.0,28.3)));nt=io(pr(t,28.0,28.3))*(1-io(pr(t,29.0,29.3)));tower(t,1.3,amp=.10);crust(.9,None,t);heart(1.7);BMS.default_value=.16+.25*day
    moons(t,lambda i:cl((t-29.0)*55-i+.5) if t>29 else float(i==0)*day,lerp(.7,1.6,nt));lit(1.-.45*nt+.35*day,day,nt);en(TOP,60+700*day);e=io(u);A=lerp(-.5,.35,e);d=lerp(8.0,8.8,e);cam((d*sin(A),-d*cos(A),1.9+.3*e),(0,0,.52),36,0)
def s_dark(t,u,a,b):
    q=io(pr(t,30.6,33.0));tower(t,1.3*(1-q)+.02,amp=.06);crust(lerp(.9,.03,io(pr(t,30.1,33))),None,t);heart(lerp(1.7,.16,q));BMS.default_value=.16*(1-q);moons(t,lambda i:1-cl((t-30.3)*13-i*1.0),.7*(1-q)+.02,1);lit(lerp(1.,.20,q));e=io(u);d=lerp(7.0,4.5,e);cam((.25-.25*e,-d,1.55+.35*e),(0,0,.42),36,0)
def s_burst(t,u,a,b):
    z=33.86;s=t-z;o=io(pr(t,33.2,33.86));x=eo(pr(t,z,z+.9))
    for k,r in enumerate(RG): r.f(-9,lerp(.05,1.5,x));r.rot(Quaternion(AX[k],.95*x*(1 if k%2 else -1)+.25*max(0,s))@Quaternion((0,0,1),.5*x));r.g.o.location=(0,0,TZ[k]*(1-io(pr(t,33.25,33.95))))
    crust(.03+1.1*o*o,None if s<0 else s,t);heart(lerp(.16,1.4,o*o)+(3.0*math.exp(-max(0,s)*2.2)+1.2 if s>=0 else 0),0,1+.10*x,x);BMS.default_value=(.25+.5*math.exp(-max(s,0)*2))*x;moons(t,lambda i:cl(s*40-i),.5);lit(lerp(.25,1.1,x));d=lerp(4.5,6.4,x);cam((.9*x,-d,lerp(1.2,1.0,x)+.02*sin(s*50)*math.exp(-max(s,0)*5)*(s>0)),(0,0,.36),36,0)
    if s>0:
        for q,c,i in DU: d=Vector((rnd(i*3)-.5,rnd(i*3+1)-.5,rnd(i*3+2)-.5)).normalized();q.location=d*(.55+(1-math.exp(-s*2.2))*(1.+2.6*rnd(i+5)))+Vector((0,0,-.1*s*s));q.scale=(.008+.018*rnd(i+3),)*3
def s_tower(t,u,a,b):
    e=io(pr(t,a-.3,a+.9))
    for k,r in enumerate(RG): r.f(-9,lerp(1.,1.4,e));r.rot((Quaternion(AX[k],.95*(1 if k%2 else -1))@Quaternion((0,0,1),.5)).slerp(Quaternion((0,0,1),.05*sin(t*.8+k)),e));r.g.o.location=(0,0,TZ[k]*e-.10)
    crust(0,9,t);p=io(pr(t,37.3,37.8));heart(1.7+1.0*p,lerp(0,1.46,e),lerp(1.1,.72,e),e);BMS.default_value=.18+.12*p;moons(t,lambda i:1. if i==1 else .0,lerp(.9,1.1,u));lit(1.05);x=io(u);A=lerp(.14,-.10,x);d=lerp(9.2,8.3,x);cam((d*sin(A),-d*cos(A),1.15),(0,0,.80),37,0)
def s_rise(t,u,a,b):
    for k,r in enumerate(RG): r.f(-9,1.5);r.rot(Quaternion((0,0,1),.05*sin(t*.8+k)));r.g.o.location=(0,0,TZ[k]-.10)
    crust(0,9,t);heart(2.9,1.46,.72,1);BMS.default_value=.32;moons(t,lambda i:cl((t-38.5)*26-abs(i-1)),1.);lit(1.1);x=io(u);d=lerp(8.3,9.6,x);cam((-.83+.8*x,-d,1.15+.9*x),(0,0,.80),37,0)
