# the people of this film: today's young men in hoodies and shirts beside men in thobes, caps and turbans; faces carry no features
def wool(a,b): return noise_mat(a,b,(90,90,60),(.85,.97),.16,.003,3,sheen=.3)
WOOL=dict(rust=wool('#A8552F','#B5623A'),white=wool('#DAD3C4','#E8E2D5'),denim=wool('#27364E','#33455F'),char=wool('#25262B','#303238'),sand=wool('#8F7C60','#A08C6E'),sky=wool('#6C8CA8','#7C9CB6'),navy=wool('#22345A','#2A3E68'),olive=wool('#565C34','#626A3E'),oat=wool('#C4B290','#D2C2A0'),grey=wool('#5C616A','#686D77'),wine=wool('#5E2230','#6A2A38'),teal=wool('#24585A','#2E6668'));SKN=[mat(c,.55,0,.05,60) for c in('#9C6A48','#7A4E34','#B98660')];HAIR=mat('#1E1510',.8,0,.9,150);BEARD=mat('#2A1D15',.9,0,.9,170);CAP=noise_mat('#D9CFBB','#F1E9D8',(60,60,60),(.8,.95),.3,.003,3);TURB=noise_mat('#CFC4AE','#EEE6D4',(8,8,60),(.8,.95),.35,.008,4)
def loft(R,n=44,cap=True):
    """R: rings of points"""
    V=[p for r in R for p in r];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(R)-1) for j in range(n)]
    if cap: F+=[tuple(range(n-1,-1,-1)),tuple((len(R)-1)*n+j for j in range(n))]
    return V,F
def interp(T,m):
    T=np.array(T,float);s=np.linspace(0,1,len(T));q=np.linspace(0,1,m);return np.stack([PCH(s,T[:,k])(q) for k in range(T.shape[1])],1)
def ell(z,a,b,yo,n,fold=0.,ph=0.,sq=2.3):
    o=[]
    for j in range(n):
        t=j/n*TAU;c,s=cos(t),sin(t);r=(abs(c)**sq+abs(s)**sq)**(-1/sq);f=1+fold*(.6*sin(9*t+ph+z*1.3)+.4*sin(17*t+2*ph-z*2)+.35*sin(5*t+ph));o.append((a*r*c*f,yo+b*r*s*f,z))
    return o
def sleeve(S_,E_,W_,r=(.060,.072,.058,.054),n=20,m=16):
    S_,E_,W_=map(lambda p:np.array(p,float),(S_,E_,W_));o=[];P=[]
    for k in range(m): q=k/(m-1);P.append((1-q)**2*S_+2*q*(1-q)*(E_+(E_-(S_+W_)/2)*.75)+q*q*W_)
    up=np.array([0,0,1.]);R=np.interp(np.linspace(0,1,m),[0,.45,.8,1],r)
    for k in range(m):
        d=P[min(k+1,m-1)]-P[max(k-1,0)];d/=np.linalg.norm(d);a=np.cross(d,[.3,.9,.1]);a/=np.linalg.norm(a);b=np.cross(d,a);o.append([tuple(P[k]+(a*cos(j/n*TAU)+b*sin(j/n*TAU))*R[k]*(1+.07*sin(3*j/n*TAU+k*.9)+.05*sin(k*2.1))) for j in range(n)])
    return loft(o,n)
def solid(parts,m,vox,sm=3,live=False):
    V=[];F=[]
    for v,f in parts: k=len(V);V+=list(v);F+=[tuple(i+k for i in q) for q in f]
    o=mesh(V,F,m,True);r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;r.use_smooth_shade=True;s=o.modifiers.new('s','SMOOTH');s.iterations=sm;s.factor=.5
    if live: return o
    dg=bpy.context.evaluated_depsgraph_get();dg.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));return o
def hand_(W_,d,nrm,sd,m,s=1.):
    """open hand: wrist, finger direction, palm normal, side of the thumb"""
    d=Vector(d).normalized();nrm=Vector(nrm);nrm=(nrm-d*nrm.dot(d)).normalized();x=d.cross(nrm)*sd;W_=Vector(W_);P=[];cap=lambda A,r:loft([[tuple(Vector(A[min(k,len(A)-1)])+(a_*cos(j/8*TAU)+b_*sin(j/8*TAU))*rr) for j in range(8)] for k,rr in enumerate(r)],8)
    a_,b_=x,nrm
    def tb(A,r): return cap(A,r)
    R=[]
    for k,(q,w,h) in enumerate([(-.03,.024,.020),(.0,.027,.019),(.03,.038,.017),(.065,.042,.014),(.088,.038,.011)]): R.append([tuple(W_+d*q*s+(x*cos(j/14*TAU)*w+nrm*sin(j/14*TAU)*h)*s) for j in range(14)])
    P.append(loft(R,14))
    for i in range(4): b0=W_+d*.078*s+x*(.028-.0186*i)*s;L=(.066,.076,.071,.055)[i]*s;P.append(tb([b0,b0+d*L*.5+nrm*.006*s,b0+d*L*.95+nrm*.014*s,b0+d*L+nrm*.015*s],[.0112*s,.0108*s,.0092*s,.004*s]))
    a_,b_=(d-x*.5).normalized(),nrm;b0=W_+d*.02*s+x*.030*s;P.append(tb([b0,b0+(x*.024+d*.028)*s,b0+(x*.034+d*.056)*s,b0+(x*.035+d*.062)*s],[.012*s,.0105*s,.009*s,.003*s]));return solid(P,m,.0042*s,2)
POSE=dict(fold=lambda s:((s*.158,0,1.395),(s*.285,.03,1.14),(s*.075,.215,1.155+.02*s),(-s,.12,.10),(0,-1,.1)),dua=lambda s:((s*.158,.01,1.395),(s*.265,.10,1.10),(s*.115,.315,1.265),(-s*.10,.42,.95),(-s*.25,-.9,.4)),lap=lambda s:((s*.158,0,1.395),(s*.272,.04,1.12),(s*.170,.27,.985),(-s*.15,1,-.22),(0,.1,-1)),hang=lambda s:((s*.158,0,1.395),(s*.285,-.03,1.12),(s*.285,.05,.895),(0,.15,-1),(-s,0,0)))
BODY=[(.035,.255,.215,0),(.25,.240,.195,0),(.55,.225,.170,0),(.90,.205,.145,0),(1.12,.200,.135,0),(1.30,.205,.132,0),(1.39,.196,.120,-.004),(1.455,.150,.098,-.006),(1.51,.080,.074,-.004),(1.55,.062,.064,-.002)]
TOP=[(.84,.160,.112,0),(.865,.176,.124,0),(.91,.180,.128,0),(1.05,.176,.124,0),(1.25,.196,.130,0),(1.38,.194,.118,-.004),(1.45,.150,.098,-.006),(1.51,.082,.076,-.004),(1.55,.064,.066,-.002)]
def limb(P,r,n=18,m=14):
    """a trouser leg through hip, knee and ankle"""
    P=[np.array(p,float) for p in P];q=np.linspace(0,1,m);o=[];C=[]
    for u in q: a=P[0]+(P[1]-P[0])*min(u*2,1);b=P[1]+(P[2]-P[1])*max(u*2-1,0);C.append(a if u<.5 else b)
    C=np.array(C);C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4;R=np.interp(q,[0,.5,1],r)
    for k in range(m):
        d=C[min(k+1,m-1)]-C[max(k-1,0)];d/=np.linalg.norm(d);a=np.cross(d,[0,1.,.25]);a/=np.linalg.norm(a);b=np.cross(d,a);o.append([tuple(C[k]+(a*cos(j/n*TAU)+b*sin(j/n*TAU))*R[k]*(1+.05*sin(2*j/n*TAU+k*1.1))) for j in range(n)])
    return loft(o,n)
def legs(seated,p=0.,k=0.):
    """returns the two legs and where the feet go"""
    o=[];f=[]
    for sd in(1,-1):
        if seated: o+=[limb([(sd*.085,-.02,.865),(sd*.12,.20,.845),(sd*.155,.43,.755)],(.110,.098,.080)),limb([(sd*.155,.44,.735),(sd*.14,.12,.715),(sd*.115,-.16,.710)],(.074,.070,.050))];f.append((sd*.11,-.25,.700));continue
        a=.46*k*sin(p)*sd;b=.85*k*max(0,-cos(p)*sd);h=np.array([sd*.088,0,.90]);n=h+.42*np.array([0,sin(a),-cos(a)]);c=n+.40*np.array([0,sin(a-b),-cos(a-b)]);o.append(limb([h,n,c],(.108,.082,.064)));f.append((c[0],c[1]+.045,c[2]-.045))
    return o,f
class Fig:
    def __init__(s,kind='hair',top='olive',pose='fold',seated=False,skin=0,at=(0,0,0),rz=0.,live=False,sc=1.,pants='char',hood=True,beard=True):
        """pants=None gives a thobe"""
        m=WOOL[top];s.g=Grp(at);s.g.o.rotation_euler=(0,0,rz);s.g.o.scale=(sc,)*3;s.dz=-.66 if seated else 0;s.live=live;dz=s.dz;ph=rnd(at[0]*7+at[1])*6;s.pants=None
        T=interp(TOP if pants else BODY,26);s.P0=[loft([ell(z,a,b,y,44,.045*max(0,1-z/1.25)**.8 if not pants else .012+.02*max(0,1-abs(z-.95)/.12),ph) for z,a,b,y in T])]
        if hood and pants: s.P0.append(loft([ell(z,a,b,y,24) for z,a,b,y in interp([(1.30,.02,.02,-.135),(1.34,.090,.045,-.135),(1.42,.125,.070,-.110),(1.49,.118,.078,-.070),(1.535,.085,.060,-.050),(1.55,.02,.02,-.05)],12)],24))
        a=[POSE[pose](q) for q in(1,-1)];s.body=solid(s.P0+[sleeve(*q[:3]) for q in a],m,.013 if live else .0095,5,live);s.body.location=(0,0,dz);s.g.add(s.body);s.h={}
        s.feet=[];sock=mat('#D8D2C6',.9,0,.1,80) if pants!='sand' else mat('#3A3C44',.9,0,.1,80)
        if pants:
            L_,f=legs(seated);s.pants=solid(L_+([loft([ell(.80,.10,.08,0,24),ell(.84,.150,.108,0,24),ell(.90,.160,.114,0,24),ell(.93,.10,.08,0,24)],24)] if 1 else []),WOOL[pants],.013,4,live);s.pants.location=(0,0,dz);s.g.add(s.pants);s.P1=L_
            for q in f: o=ball(.1,sock,(q[0],q[1],q[2]+dz),16,(.48,1.15,.42));s.g.add(o);s.feet.append(o)
        for p in ([pose] if not live else ['hang','fold']):
            s.h[p]=[]
            for sd in(1,-1): q=POSE[p](sd);h=hand_(q[2],q[3],q[4],-sd if p!='lap' else sd,SKN[skin]);h.location=(0,0,dz);s.g.add(h);s.h[p].append(h)
        s.H=bpy.data.objects.new('hd',None);link(s.H);s.H.parent=s.g.o;s.H.location=(0,.004,1.515+dz);H=[]
        nose=loft([ell(z,a,b,y,12) for z,a,b,y in interp([(.078,.006,.006,.094),(.088,.015,.018,.100),(.110,.010,.014,.096),(.135,.006,.008,.090)],8)],12)
        H.append(solid([loft([ell(z,a,b,y,28,sq=2.15) for z,a,b,y in interp([(-.10,.056,.058,-.008),(-.02,.053,.056,0),(.015,.056,.072,.016),(.045,.066,.088,.014),(.10,.076,.098,.006),(.16,.079,.101,.0),(.21,.068,.090,-.006),(.245,.040,.055,-.008),(.258,.01,.012,-.008)],26)],28),nose],SKN[skin],.0055,3))
        # hair: a cap of it, high on the forehead, short at the neck
        V=[];R=[]
        for z,a_,b_,y in interp([(.078,.050,.026,-.070),(.096,.072,.050,-.046),(.122,.0815,.076,-.026),(.155,.0845,.096,-.009),(.190,.083,.106,.000),(.228,.073,.097,.001),(.262,.050,.068,.000),(.280,.008,.01,-.002)],20): R.append(ell(z,a_,b_,y,28,.03,z*40,2.15))
        H.append(solid([loft(R,28)],HAIR,.0055,2))
        if beard: H.append(solid([loft([ell(z,a_,b_,y,28,sq=2.15) for z,a_,b_,y in interp([(-.004,.018,.020,.066),(.010,.046,.050,.044),(.028,.0625,.074,.022),(.050,.0695,.0895,.0150),(.062,.072,.074,.012),(.090,.0745,.026,.004),(.118,.0765,.014,-.002)],16)],28)],BEARD,.0050,1))
        for e in(-1,1): H.append(ball(.020,SKN[skin],(e*.081,-.002,.100),12,(.42,.85,1.35)))
        if kind=='cap':
            H.append(rev([(.090,.158),(.094,.163),(.093,.228),(.082,.256),(.045,.268),(.001,.270)],CAP,36));H[-1].scale=(.95,1.14,1);H[-1].location=(0,-.004,0)
        if kind=='turban':
            for i in range(6): a_=.35*(-1)**i;r=[.096,.102,.104,.100,.088,.066][i];q=tube([(r*cos(x),r*1.14*sin(x),.030*sin(x+i)*.5) for x in np.linspace(0,TAU,40)],.021,TURB,10);q.location=(0,-.006,.158+.020*i);q.rotation_euler=(.10*a_,.16*a_,i);H.append(q)
            H.append(ball(.075,TURB,(0,-.006,.250),18,(1,1.1,.5)))
        for o in H: o.parent=s.H;s.g.k.append(o)
        s.nod(.0)
    def nod(s,a,z=0.): s.H.rotation_euler=(-a,0,z)
    def breathe(s,t,i=0):
        w=1+.005*sin(t*1.6+i);s.body.scale=(w,w*1.004,1)
        for v in s.h.values():
            for h in v: h.location=(0,.004*sin(t*1.6+i),s.dz)
    def walk(s,p,k,g):
        """k: how much stride, g: 0 arms hang, 1 folded"""
        A=[]
        for sd in(1,-1):
            h,f=POSE['hang'](sd),POSE['fold'](sd);sw=-.17*k*sin(p)*sd;E=[lerp(h[1][i]+(0,sw*.35,0)[i],f[1][i],g) for i in range(3)];W_=[lerp(h[2][i]+(0,sw,.3*abs(sw))[i],f[2][i],g) for i in range(3)];A.append((h[0],E,W_))
            for q,j in((h,'hang'),(f,'fold')): o=s.h[j][0 if sd>0 else 1];o.location=[W_[i]-q[2][i] for i in range(3)]
        V=[]
        for v,f in s.P0+[sleeve(*a) for a in A]: V+=list(v)
        s.body.data.vertices.foreach_set('co',np.array(V,'f').ravel());s.body.data.update();L_,f=legs(False,p,k);V=[]
        for v,_ in L_: V+=list(v)
        n=len(V);X=np.zeros(len(s.pants.data.vertices)*3,'f');s.pants.data.vertices.foreach_get('co',X);X[:n*3]=np.array(V,'f').ravel();s.pants.data.vertices.foreach_set('co',X);s.pants.data.update();lo=min(q[2] for q in f);b=-(lo-.036)
        for o,q in zip(s.feet,f): o.location=(q[0],q[1],q[2]+b)
        for o in(s.body,s.pants,s.H): o.location.z=b+(1.515 if o==s.H else 0)
        for v in s.h.values():
            for o in v: o.location.z+=b
        s.vis=(g<.55)
    def show(s,v):
        for o in s.g.k:
            if o.hide_render==v: o.hide_render=not v
        if v and s.live:
            for j in('hang','fold'):
                for o in s.h[j]: o.hide_render=(j=='hang')!=getattr(s,'vis',False)
