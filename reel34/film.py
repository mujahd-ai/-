# reel34: the six days of Yarmouk
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'world.py')).read())
from timing import *
exec(open(D+'/battle.py').read());exec(open(D+'/mapset.py').read())
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
FP=D+'/fonts/title.ttf';_FT=TTFont(FP);_GS=_FT.getGlyphSet();_GO=_FT.getGlyphOrder();_HF=hb.Font(hb.Face(hb.Blob.from_file_path(FP)));UPM=_FT['head'].unitsPerEm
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
    return unary_union([q.buffer(.012) for q in Ps]),x/UPM
TGM,_=None,0;TG=lamp('#FFA928','#E9A93C');TG.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.;TG.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.22
def letters(txt,width,depth):
    G_,a=outline(txt);s=width/a;c=bpy.data.curves.new('t','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=depth/2;c.bevel_depth=width*.004;c.bevel_resolution=1;x0,y0,x1,y1=G_.bounds
    for P in getattr(G_,'geoms',[G_]):
        for r in [P.exterior]+list(P.interiors):
            q=list(r.simplify(.002).coords)[:-1];sp=c.splines.new('POLY');sp.points.add(len(q)-1)
            for w,(X,Y) in zip(sp.points,q): w.co=((X-(x0+x1)/2)*s,(Y-y0)*s,0,1)
            sp.use_cyclic_u=True
    o=link(bpy.data.objects.new('t',c));o.data.materials.append(TG);return o,(y1-y0)*s
T1,H1=letters('معركة',6.6,.5);T2,H2=letters('اليرموك',7.6,.5)
# ---- everybody
TR0=[foot(f'A{k}','R',0,False,'up') for k in range(1)]
R=RI(NRo);M=MI(NMu);G=CAV('G',NG);N=CAV('G',NN);BRG=CAV('G',NB_);I=CAV('K',NI);WH=CAV('M',NW);RC=CAV('R',NC);DM_=MI(4);DR_=RI(4);SWD=Crowd([horse(f'S{i*12+k:02d}',j,a) for i,j in enumerate('sg') for k,a in enumerate(PHS)]+[horse(f'S{24+i}',j,0,False) for i,j in enumerate('sg')],NS);ENV=CAV('R',1)
NWO=46;WO=Crowd([woman('wa',0),woman('wb',.5),woman('wc',1)],NWO);_wy=np.linspace(-11.6,-3.,NWO)+g_.normal(0,.05,NWO);_wx=14.2+(np.arange(NWO)%2)*.42+g_.normal(0,.06,NWO)+.018*(_wy+7.2)**2
NT_=44;TEN=Crowd([tent(f'tn{k}',k) for k in range(3)],NT_);_ta,_tb=np.meshgrid(np.arange(4),np.arange(11),indexing='ij');_tx=16.8+_ta.ravel()*1.9+g_.normal(0,.2,NT_);_ty=-11+_tb.ravel()*1.95+g_.normal(0,.2,NT_);TEN.set(np.stack([_tx,_ty,hgt(_tx,_ty)],1),g_.normal(0,.15,NT_)+pi/2*(np.arange(NT_)%2),np.arange(NT_)%3,1.15)
RT=Crowd([tent(f'rn{k}',k) for k in range(3)],20);_rx=g_.uniform(-14.6,-12.6,20);_ry=np.linspace(-12,-3.5,20);RT.set(np.stack([_rx,_ry,hgt(_rx,_ry)],1),g_.uniform(0,3,20),np.arange(20)%3,.8)
BK_=vary('#14110E',.05,.7);_bs=lambda c,tr,w=.8:[banner('bn',k/6*TAU,c,tr,.5,w) for k in range(6)];BK=Crowd(_bs(BK_,BRASS,1.0),5);BA=Crowd(_bs(IKC,BRASS),8);BR=Crowd(_bs(RSH,BRASS,.55),14)
def flag(C,P,t,sc=1.,yaw=0.): P=np.array(P,float).reshape(-1,2);n=C.n;Q=np.full((n,2),0.);Q[:len(P)]=P;C.set(np.stack([Q[:,0],Q[:,1],zf(Q[:,0],Q[:,1])],1),yaw,((t*9+np.arange(n)*2)%6).astype(int),np.where(np.arange(n)<len(P),sc,0))
NA=620;_p=PM();_gm,_=glowmat('#FFD9A0',.55);_p.rod((-.22,0,0),(.22,0,0),.009,.007,WOODM,4);_p.rod((.22,0,0),(.32,0,0),.022,.002,STEEL,4);_p.quad([(-.22,0,-.03),(-.12,0,-.03),(-.12,0,.03),(-.22,0,.03)],IKC);_p.quad([(-.22,-.03,0),(-.12,-.03,0),(-.12,.03,0),(-.22,.03,0)],IKC);ARW=Crowd([_p.done('ar')],NA);As_=g_.uniform(88.9,92.1,NA);Ax0=g_.uniform(-9,-4,NA);Ay0=g_.uniform(-9,9,NA);Ax1=g_.uniform(.6,7.5,NA);Ay1=Ay0+g_.normal(0,.7,NA);Ah=g_.uniform(3,4.6,NA)
def arrows(t): u=np.clip((t-As_)/1.35,0,1.0);x=Ax0+(Ax1-Ax0)*u;y=Ay0+(Ay1-Ay0)*u;z=.4+(hgt(x,y)+.10-.4)*u+4*Ah*u*(1-u);vz=4*Ah*(1-2*u);ARW.set(np.stack([x,y,z],1),np.arctan2(Ay1-Ay0,Ax1-Ax0),0,np.where(t>As_,1.25,0),-np.arctan2(vz,Ax1-Ax0))
# night trail
_tm,_ts=glowmat('#FFB32E',1.6);_tu=np.linspace(117.5,125.3,260);_tp,_td=nightp(_tu);_V=[]
for sd in(-1,1): q=_tp+np.stack([-_td[:,1],_td[:,0]],1)*.07*sd;_V+=[(a,b,c+.05) for a,b,c in zip(q[:,0],q[:,1],zf(q[:,0],q[:,1]))]
TRL=mesh(_V,[(i,i+1,i+261,i+260) for i in range(259)],_tm);TRL.visible_shadow=False;_at=TRL.data.attributes.new('u','FLOAT','POINT');_at.data.foreach_set('value',np.tile(_tu,2).astype('f'));_nn,_LL=NT(_tm);_a=_nn.new('ShaderNodeAttribute');_a.attribute_name='u';_c=_nn.new('ShaderNodeMath');_c.operation='LESS_THAN';_LL(_a.outputs['Fac'],_c.inputs[0]);_x=_nn.new('ShaderNodeMixShader');_t=_nn.new('ShaderNodeBsdfTransparent');_LL(_c.outputs[0],_x.inputs[0]);_LL(_t.outputs[0],_x.inputs[1]);_LL(next(q for q in _nn if q.type=='EMISSION').outputs[0],_x.inputs[2]);_LL(_x.outputs[0],next(q for q in _nn if q.type=='OUTPUT_MATERIAL').inputs[0]);TRV=_c.inputs[1]
FIRE,_=glowmat('#FF9A3C',9.);FI=Crowd([(lambda p:(p.ell((0,0,.12),(.07,.07,.13),FIRE,6,4),p.done('fi'))[1])(PM())],30);_fx=np.r_[g_.uniform(15.2,20,15),g_.uniform(-14,-12,15)];_fy=np.r_[np.linspace(-11,9,15),np.linspace(-13,-2,15)]
# ---- cameras: (time, eye, aim, lens)
C=dict(hook=[(0,(-1.9,2.2,.40),(-6,2.1,.52),24),(.75,(-.2,2.0,.85),(-6,1.9,.3),25),(1.95,(7.4,-1.2,4.6),(-3,1.,.2),30)],
bend=[(1.95,(7.6,-1.6,5.6),(-.5,5.2,0),32),(3.55,(9.0,.6,5.4),(1.2,7.4,0),34)],flood=[(3.55,(14,-.5,7.2),(.5,-6,0),32),(6.45,(14.6,-2.6,4.8),(5.6,-7.0,0),33)],
women=[(6.45,(16.2,-9.0,1.25),(9,-6.2,.55),30),(11.25,(15.5,-8.2,1.1),(8.6,-6.0,.6),32)],front=[(11.25,(11.0,-5.2,.95),(15,-7.8,.72),30),(13.65,(11.9,-5.8,.85),(15,-7.6,.78),33)],
behind=[(13.65,(17.2,-5.6,3.4),(8,.4,.2),32),(18.6,(14.6,-3.6,1.9),(8.6,.3,.55),35)],rewind=[(18.6,(13.8,-3.6,3.2),(4,0,0),32),(20.9,(17,-9,20),(-1,0,0),30)],
plain=[(38.2,(17,-10,11),(4,1,0),32),(41.35,(13,-8,7),(3,.5,0),34)],ubaida=[(41.35,(8.2,-7.5,2.9),(3,-.6,.3),34),(46.65,(8.4,-4.4,2.1),(2.6,0,.45),38)],hand=[(46.65,(12.4,-2.8,3.7),(0,1.6,.2),32),(52.95,(11.2,-1.2,3.1),(0,2.2,.3),34)],
split=[(52.95,(15,-9,11),(3.5,.2,0),32),(59.3,(17,-4.5,10.5),(4,.4,0),33)],duel=[(59.3,(1.2,-8.2,1.5),(-.5,0,.3),34),(61.8,(.6,-6.4,1.1),(-.5,1,.35),36)],probe=[(61.8,(4.5,-13.5,6),(-.5,-1,0),32),(65.7,(2.5,-12.6,5.0),(-.5,0,0),33)],
day2=[(65.7,(13,-12,6.4),(0,-3,0),32),(69.7,(13,-9.5,5),(3,-5.6,0),33)],cry=[(69.7,(11.4,-8.6,1.0),(15,-6.6,.72),30),(71.4,(11.9,-8.3,1.0),(15,-6.6,.72),32),(73.3,(15.9,-8.6,1.7),(7,-6.6,.3),32)],
ride=[(73.3,(14.2,-2.4,1.5),(9,0,.55),32),(74.6,(11.2,-9.2,2.7),(6,-4.8,.3),30),(76.0,(9.8,-6.4,2.8),(3.8,-3.2,.3),30),(77.7,(8.8,1.8,3.0),(1.5,7.2,.3),31)],push=[(77.7,(8.8,1.8,5.4),(-1.5,6,0),31),(79.9,(11.5,-1.5,8.6),(-3,2.5,0),31)],
day3=[(79.9,(9.5,-11,7),(-.5,1,0),32),(82.6,(10,-3,6),(0,4,0),32),(84.4,(10.4,2.,3.4),(3,7.2,.2),32),(87.35,(7.2,2.9,2.7),(-.6,7.8,.2),33)],
day4=[(87.35,(7.5,-10,5.2),(-4,0,0),32),(89.75,(6.9,-8,3.6),(-4,.5,.2),32)],arrows=[(89.75,(6.3,-1.6,1.1),(-3,.2,2.1),27),(92.3,(6.0,-1.2,1.05),(-3,.4,1.7),27)],eyes=[(92.3,(5.4,-5.2,1.5),(1.8,-2,.25),32),(94.4,(5.2,-4.6,1.25),(1.8,-1.6,.3),34)],
ikrima=[(94.4,(12.6,-5.6,2.7),(6.2,0,.5),34),(100.1,(10.8,-4.2,1.7),(6.2,0,.55),36)],pledge=[(100.1,(13.5,-7.4,6.8),(5.6,0,0),32),(102.5,(13.8,-6,7.6),(5,0,0),31)],wall=[(102.5,(6.4,-9.6,3.4),(0,-1.5,.1),32),(105.2,(4.4,-8.6,2.3),(-.4,-1.4,.25),33)],
day5=[(105.2,(9.2,-4.0,2.7),(-2,.8,.2),32),(109.0,(8.6,-2.9,2.0),(0,.5,.4),33)],refuse=[(109,(3.6,-3.4,1.25),(9.6,.5,.62),33),(112.4,(4.6,-2.8,1.1),(9.6,.5,.65),34)],turn=[(112.4,(4.9,.2,.72),(10,.3,.80),32),(113.95,(6.0,.25,.72),(10,.3,.84),32)],
ravine=[(113.95,(-7,-10,10.5),(-16,2,-1),31),(117.95,(-12.2,-6.2,5.2),(-18.2,2.2,-1.3),32)],night=[(117.95,(15,1,8.5),(5.5,11,0),30),(119.6,(7,8,9.5),(-1.5,18,0),29),(121.4,(-4,9,9.5),(-11,19,0),29),(123.55,(-8.6,-2.6,6.2),(-16,6.5,0),30)],bridge=[(123.55,(-12.6,-2.0,2.6),(-18.1,2.2,.1),32),(124.85,(-13.4,-1.3,2.1),(-18.1,2.2,.2),33)],
day6=[(124.85,(19,-16,13.5),(-2.5,2,0),31),(128.8,(16,-14,10.5),(-2.5,2.5,0),32)],mass=[(128.8,(15.6,3.2,4.6),(7.4,8.6,0),32),(132.95,(13.8,6.6,3.0),(5.6,11.6,.3),32)],strike=[(132.95,(11.6,9.6,2.0),(4,13.2,.4),30),(135.1,(-1.2,8.0,3.3),(-9.5,13.8,.2),30)],hookr=[(135.1,(-14.5,-1.5,6.4),(-10.5,11,0),30),(138.,(-15.2,-2.6,5.0),(-8.4,4.5,0),31)],
fall=[(138,(5,-11.5,13),(-6,1,0),31),(141.55,(-4,-10.5,10.5),(-13.5,1.8,0),31)],held=[(141.55,(-23.4,.2,2.9),(-15.6,2.1,-.1),31),(143.8,(-22.8,1.0,2.3),(-15.6,2.1,.1),32)],sword=[(150.2,(0,-.1,31),(0,4.0,0),30),(155.4,(0,-1.8,27.5),(0,3.3,0),31)],hero=[(155.4,(4.6,-3.9,1.05),(9.6,.6,.72),33),(158.2,(4.9,-2.2,.95),(9.8,.5,.76),34)],proof=[(158.2,(16.4,-3.6,2.5),(-2,.6,1.8),31),(160.5,(17.2,-1.4,3.1),(-2,.2,2.5),30),(163.4,(18.2,-.3,3.6),(-2,0,2.7),30)])
_Y,_A,_H,_D,_J=[CITY[k] for k in('yar','ant','homs','dam','jer')]
at_=lambda c,dx,dy,z:(c[0]+dx,c[1]+dy,z)
C.update(title=[(20.9,at_(_Y,0,-9.5,7.5),at_(_Y,0,1.,.6),30),(23.15,at_(_Y,.4,-7.6,5.2),at_(_Y,0,.8,.9),30)],gather=[(23.15,at_(_D,1.5,-12,11),at_(_D,.2,1.2,0),30),(27.65,at_(_Y,2.0,-7.5,5.6),at_(_Y,.3,.9,0),31)],heraclius=[(27.65,at_(_H,.5,-15,17),at_(_H,-1.2,.4,0),29),(31.9,at_(_A,1.5,-8.5,7.5),at_(_A,-.1,.5,0),30),(34.9,at_(_A,1.5,-7.5,7),at_(_A,.2,-.1,0),30),(38.2,at_(_D,2.5,-11,11),at_(_D,0,.9,0),30)],sham=[(143.8,at_(_Y,1,-8,9),at_(_Y,0,1,0),30),(146.9,at_(_H,1.2,-16,19),at_(_H,-1.2,0,0),29),(150.2,at_(_H,.8,-12.5,17),at_(_H,-1.4,3.6,0),29)])
LT=dict(hook=[(0,'dawn')],title=[(0,'dusk')],duel=[(0,'morn')],day2=[(65.7,'dawn'),(69.7,'morn')],push=[(77.7,'noon'),(79.9,'dusk')],day3=[(79.9,'morn')],day4=[(87.3,'grim')],arrows=[(0,'grim')],eyes=[(0,'grim')],ikrima=[(0,'grim')],pledge=[(0,'grim')],wall=[(0,'grim')],behind=[(13.6,'dawn'),(15.2,'dusk')],refuse=[(0,'duskw')],turn=[(0,'duskw')],ravine=[(114,'duskw'),(118.3,'night')],night=[(0,'night')],bridge=[(0,'night')],day6=[(125,'dawn'),(128,'morn')],sword=[(0,'edge')],hero=[(0,'duskw')],proof=[(0,'duske')],day5=[(0,'noon')],sham=[(0,'morn')],plain=[(0,'noon')],split=[(0,'noon')])
LT.update({k:[(0,'dawn')] for k in('bend','flood','women','front','rewind')});MAPS=('title','gather','heraclius','sham')
ALL=[R,M,G,N,BRG,I,WH,RC,DM_,DR_,SWD,ENV,WO,TEN,RT,BK,BA,BR,ARW,FI,DUST]
def cams(n,t):
    k=C[n];p,e,l=[K(t,*[(q[0],q[j]) for q in k]) for j in(1,2,3)] if len(k)<3 else [pch(k,j,t) for j in(1,2,3)];return p,e,l
def pch(k,j,t): T=[q[0] for q in k];V=np.array([np.atleast_1d(q[j]) for q in k],float);r=PCH(T,V)(np.clip(t,T[0],T[-1]));return tuple(r) if len(r)>1 else float(r[0])
def dust(n,t,kind):
    i=np.arange(ND);life=1.7;ph=(t/life+i*.618)%1;cyc=np.floor(t/life+i*.618);rr=lambda k:np.modf(np.sin(i*12.9+cyc*78.2+k*37.7)*43758.5)[0]%1;s=.35+1.3*ph;y=-11+22*rr(1);tb=t-ph*life
    if kind=='line': x=np.array([CEN(a) for a in tb])+np.array([float(bulge(np.array([q]),a)[0]) for q,a in zip(y,tb)])+(rr(2)-.6)*3.2
    elif kind=='gold':
        c=np.array([gold_center(a) for a in tb]);v=np.array([np.linalg.norm(gold_center(a)-gold_center(a-.2))/.2 for a in tb]);x=c[:,0]+(rr(2)-.5)*5;y=c[:,1]+(rr(1)-.5)*6;s=s*np.clip(v/3,0,1)
    elif kind=='fall': x=-3-12*rr(2);y=-9+18*rr(1);s=s*1.3
    z=hgt(x,y)+.12+.45*ph;f=np.clip(np.minimum(ph*5,(1-ph)*1.4),0,1);cp=np.array(CAM.location);d=cp-np.stack([x,y,z],1);ds=np.linalg.norm(d,axis=1);s=np.where(ds<2.2,0,s*f**.5);DUST.set(np.stack([x,y,z],1),np.arctan2(d[:,1],d[:,0]),0,s,-np.arcsin(np.clip(d[:,2]/ds,-1,1)))
def labels(n,t):
    """names that follow their people: (x,y,z,text,sub,colour,from,to)"""
    L=[];a=L.append
    if n in('hook','bend'): a((CEN(t)-GAPR(t)/2-2.6,2.2 if n=='hook' else 5,1.2,'الروم','','r',.9,3.5));a((3.0 if n=='hook' else CEN(t)+float(bulge(np.array([6.]),t)[0])+1.9,-1.2 if n=='hook' else 6.0,.9,'المسلمون','','s',1.2,3.5))
    if n=='women': a((14.3,-7.1,1.05,'نساء المسلمين','','s',6.9,11.2))
    if n=='behind': a((8.6,.3,1.75,'خالد بن الوليد','رضي الله عنه','g',15.0,18.6))
    if n=='gather': [a((*CITY[k],1.25,s,'','s' if k!='yar' else 'g',b,27.6)) for k,s,b in(('homs','حمص',23.3),('dam','دمشق',23.3),('yar','اليرموك',25.4))]
    if n=='heraclius': [a((*CITY[k],1.25,s,u,c,b,38.2)) for k,s,u,c,b in(('ant','أنطاكية','','s',28 if t<32.1 else 99),('homs','حمص','','s',28),('dam','دمشق','','s',28),('jer','القدس','','s',28),('yar','اليرموك','','g',28))];a((_A[0]-1.9,_A[1]+1.5,.7,'هرقل','إمبراطور الروم','r',32.4,38))
    if n=='ubaida': a((2.5,0,1.7,'أبو عبيدة بن الجرّاح','رضي الله عنه','s',43.3,46.6))
    if n=='hand': a((2.6,-1.6,1.55,'أبو عبيدة','رضي الله عنه','s',46.8,51.6));a((7.0,3.2,1.7,'خالد بن الوليد','رضي الله عنه','g',48.6,52.9));a((CEN(t)-GAPR(t)/2-1,6.5,1.1,'الروم','','r',47,52.9))
    if n=='split': a((HX,.3,1.8,'فرسان خالد','','g',56.4,59.2))
    if n in('ride','day3') and(73.5<t<77.6 or 83.6<t<87.2): c=gold_center(t);a((c[0],c[1],1.7,'خالد بن الوليد','رضي الله عنه','g',73.4 if n=='ride' else 83.6,77.6 if n=='ride' else 87.2))
    if n=='ikrima': a((6.4,0,1.75,'عكرمة بن أبي جهل','رضي الله عنه','s',95.0,100))
    if n=='day5' : e=envoy(t);a((e[0],e[1],1.15,'رسول الروم','','r',106.6,108.9))
    if n in('refuse','turn','hero'): a((8.0,.4,1.75,'خالد بن الوليد','رضي الله عنه','g',*((109.3,113.9) if n!='hero' else (155.5,158.1))))
    if n=='ravine': a((_bx,BRY,.9,'الجسر','','g',116.6,117.9));a((-18.6,-4.5,.4,'وادي الرقّاد','','s',115.2,117.9))
    if n=='bridge': a((_bx,BRY,1.6,'الجسر','','g',123.7,124.8))
    if n=='strike': a((-6.5,13.8,1.3,'خيّالة الروم','','r',132.9,134.6))
    if n=='mass': a((7.6,9.2 if t<130.8 else 12.6,1.8,'فرسان المسلمين كلهم','','g',130.4,132.9))
    if n=='held': a((_bx,BRY,1.7,'الجسر','','g',141.7,143.7))
    if n=='sham': [a((*CITY[k],1.25,s,'',c,143.9,150.1)) for k,s,c in(('ant','أنطاكية','s'),('homs','حمص','s'),('dam','دمشق','s'),('jer','القدس','s'),('yar','اليرموك','g'))];q=io(pr(t,147.6,150));p=TH.f(q);a((p[0]-.4,p[1]+.5,.9,'هرقل','','r',147.5,150.1))
    return L
def envoy(t): return K(t,(105.4,(-3.6,0.)),(108.5,(5.7,.05)),(109.7,(5.7,.05)),(112.6,(-3.4,0.)))
def fog(n,t):
    d=dict(title=.006,gather=.006,heraclius=.006,sham=.006,sword=.0,night=.018,bridge=.02,hook=.035,behind=.030).get(n,.022);return dict(fog=[float(x) for x in FOG[0]],dens=d,near=3 if n in('hook','women','front','cry','turn','refuse','hero') else 7,max=.8)
def scene(f):
    t=src(f/30);k=ixf(f);n,_,_=SHOTS[k];s0=SH0[k][1];t=max(t,s0);mp=n in MAPS
    for c in ALL: c.show(False)
    for o in FIELD: o.hide_render=mp
    for o in MAPO: o.hide_render=not mp
    for o in(RINGK,RINGA,BEAM,TRL,T1,T2): o.hide_render=True
    p,e,l=cams(n,t);sh=dict(hook=.02,strike=.03,ride=.022,hookr=.02,fall=.012,probe=.008).get(n,0);p=(p[0]+sh*sin(t*23),p[1]+sh*sin(t*19+1),p[2]+sh*.7*sin(t*27+2));cam(p,e,l)
    lt=LT.get(n,[(0,'morn')]);v=DAY[lt[0][1]] if len(lt)==1 else DAY[lt[0][1]]*(1-io(pr(t,lt[0][0],lt[1][0])))+DAY[lt[1][1]]*io(pr(t,lt[0][0],lt[1][0]));dim=K(t,(13.7,1.),(15.3,.50),(18.6,.55)) if n=='behind' else 1.;sky(v,dim)
    def ring(o,c,r): o.hide_render=False;o.location=(c[0],c[1],float(zf(np.array([c[0]]),np.array([c[1]]))[0])+.07);o.scale=(r,r,1)
    def beam_(c,r,st): BEAM.hide_render=False;BEAM.location=(c[0],c[1],0);BEAM.scale=(r,r,1);BMS.default_value=st
    if mp:
        SPREAD.default_value=-5;on=lambda *q:[setattr(x.o,'hide_render',x not in q) or setattr(x.c.o,'hide_render',x not in q) for x in(TR_,TM1,TM2,TM3,TH)]
        if n=='title':
            on();glow(TG,.10+.12*io(pr(t,20.95,22.4)))
            for o,h,y,a in((T1,H1,1.3+H2*.0,20.9),(T2,H2,0,21.5)): o.hide_render=False;q=eo(pr(t,a,a+.7));o.location=(_Y[0],_Y[1]+.9,.35+(H2*1.06 if o is T1 else 0)-4.5*(1-q));o.scale=(.78,)*3;o.rotation_euler=(pi/2-.12,0,0)
            T1.location.z=.35+H2*.80-4.5*(1-eo(pr(t,20.9,21.6)))
        elif n=='gather': on(TM1,TM2);TM1.set(t,23.3,27.0);TM2.set(t,24.0,26.8)
        elif n=='heraclius': on(TR_);TR_.set(t,34.6,38.1)
        else: on(TH);TH.set(t,147.2,150.3);SPREAD.default_value=K(t,(143.9,0.),(149.5,19.))
        fogm=fog(n,t);return t,n,fogm
    sh_=lambda *q:[c.show(True) for c in q];TEN.show(n not in('sword',));RT.show(n in('fall','held','day6','hookr','ravine','split') )
    night_=n in('night','bridge')
    if n!='sword':
        rv=n=='rewind'
        if n not in('ubaida','plain','hero','proof','turn'): sh_(R,BR);x,y=put(R,lambda q:romans(q),t,0,NRo,Rn[:,0],0,att=np.where((Rx0<1.2)&(GAPR(t)<1.5),6,7),rev=rv);ii=[int(q) for q in np.where((Rf**2<.04)&(np.abs(Rd-.37*(Rb%3+1)*3)<.05))[0]][:14];flag(BR,np.stack([x[ii],y[ii]],1),t,1.15)
        if n not in('hero','turn','proof'): sh_(M);put(M,muslims,t,0,NMu,Mn[:,0],pi,att=np.where((Mx0<.9)&(GAPR(t)<1.5),6,7),rev=rv)
        if n not in('ikrima','pledge','wall','plain','night'): sh_(G);put(G,gold,t,0,NG,Gr*.5,pi,rev=False)
    if n in('women','front','flood','cry','day2','behind'): sh_(WO);u=np.sin(t*5+np.arange(NWO)*1.3);WO.set(np.stack([_wx,_wy,hgt(_wx,_wy)],1),pi+.12*np.sin(np.arange(NWO)*3.3),np.clip(np.round(1+u),0,2).astype(int),1.02)
    gc=gold_center(t)
    if n in('behind','ride','day3','refuse','turn','hero','proof','split','hand','strike','hookr','mass','fall','push') and not(n=='day3' and t<83):
        c=np.array(gc)+np.array({'behind':(-1.6,0),'refuse':(-2.1,.1),'turn':(-2.1,0),'hero':(-2.1,.1),'proof':(-2.,0),'hand':(0,0),'mass':(-1.2,1)}.get(n,(0,0)));s=dict(behind=.9,hand=.8,hero=.55,refuse=.55,turn=.5).get(n,1.1);sh_(BK);flag(BK,[c],t,1.5,yaw=pi/2 if n in('turn','refuse','hero') else 0.)
        if n not in('proof','push') and not(n=='hand' and t<48.5): ring(RINGK,c,s*(1+.04*sin(t*4)));RKS.default_value=2.6
        if n in('behind','refuse','turn','hero'): beam_(c,.5,.14 if n=='behind' else .06)
    if n in('ubaida','hand'): sh_(BA);c=(2.5,0);flag(BA,[c,(2.5,-4),(2.5,4)],t,1.4);a_=1-io(pr(t,51.9,52.7));(ring(RINGA,c,.7*a_+.01));RAS.default_value=1.6
    elif n in('duel','probe','split','day2','push','day4','day5','day6','arrows'): sh_(BA);xs=3.6 if n!='day2' else 4.;flag(BA,[(xs,q) for q in(-9.6,-5.2,.0,5.2,9.6)],t,1.3)
    if n in('duel',): sh_(DM_,DR_);put(DM_,duel_m,t,0,4,np.zeros(4),pi,att=6,scl=1.05,rate=.5);put(DR_,duel_r,t,0,4,np.zeros(4),0,att=6,scl=1.05,rate=.5)
    if n in('arrows','eyes') or(n=='day4' and t>88.8): sh_(ARW);arrows(t)
    if n in('ikrima','pledge','wall'): sh_(I,BA);put(I,ikr,t,0,NI,g_.standard_normal(NI)*0,pi);flag(BA,[(6.4,0)] if n!='wall' else [(.6,0),(.6,-4),(.6,4)],t,1.5)
    if n in('ikrima','pledge'): ring(RINGA,(6.4,0),.8);RAS.default_value=1.8
    if n in('day5','refuse'): sh_(ENV);e_=envoy;put(ENV,lambda q:tuple(np.array([v]) for v in e_(q)),t,0,1,np.zeros(1),0)
    if night_: sh_(FI);FI.set(np.stack([_fx,_fy,hgt(_fx,_fy)],1),0,0,1+.25*np.sin(t*9+np.arange(30)*2.))
    if n=='night': sh_(N);put(N,night,t,0,NN,Ns*.3,pi);TRL.hide_render=False;TRV.default_value=t-.35
    if n in('bridge','held','fall','hookr','day6'): sh_(BRG);BRG.set(np.stack([Bx,By,np.full(NB_,.24)],1),0,12,1.);sh_(BK);flag(BK,([c] if n in('fall','hookr') else [])+[(_bx+2.6,BRY),(_bx-1.4,BRY)],t,1.3)
    if n in('mass','strike','hookr','fall'): sh_(WH);put(WH,white,t,0,NW,Gr[:NW]*.5,pi)
    if n in('day6','mass','strike','hookr','ravine','split'): sh_(RC);put(RC,rcav,t,0,NC,Cn*.4,0)
    if n=='sword': sh_(SWD);x,y=swordp(t);u,v_=swordp(t-.08);mv=np.hypot(x-u,y-v_)>.03;gd=(np.arange(NS)>=310).astype(int);SWD.set(np.stack([x,y,hgt(x,y)],1),np.where(mv,np.arctan2(y-v_,x-u),pi/2),np.where(mv,gd*12+((t*22+np.arange(NS)*4.74)%12).astype(int),24+gd),1.15)
    if n=='proof':
        q=eo(pr(t,160.45,161.4));q2=eo(pr(t,161.2,162.1));glow(TG,.10+.14*io(pr(t,160.6,162.2)))
        for o,z,qq in((T1,2.2+H2*1.30,q),(T2,2.2,q2)): o.hide_render=t<160.3;o.location=(-3,0,z-9*(1-qq));o.scale=(1.42,)*3;o.rotation_euler=(pi/2,0,pi/2)
    dk={'hook':'line','bend':'line','flood':'line','women':'line','behind':'line','rewind':'line','probe':'line','day2':'line','cry':'line','push':'line','day3':'line','wall':'line','ride':'gold','mass':'gold','strike':'gold','hookr':'gold','fall':'fall','held':'fall'}.get(n)
    if dk: DUST.show(True);dust(n,t,dk)
    return t,n,fog(n,t)
def project(p):
    R_=CAM.rotation_euler.to_matrix();v=R_.transposed()@(Vector(p)-CAM.location);k=CD.lens/36*1920
    return (None if v.z>-.1 else (540+v.x/-v.z*k,960-v.y/-v.z*k))
def label_file():
    o=[]
    for f in range(FR):
        t=src(f/30);k=ixf(f);n=SHOTS[k][0];t=max(t,SH0[k][1]);cam(*cams(n,t));r=[]
        for x,y,z,s,u,c,a,b in labels(n,t):
            if not a<=t<=b: continue
            zz=z+(float(mz(x,y)[0]) if n in MAPS else max(0,float(hgt(x,y))));q=project((x,y,zz))
            if n in MAPS and q and q[1]<800 and s!='هرقل': continue
            if q and -100<q[0]<1180 and 250<q[1]<1900: r.append([round(q[0]),round(q[1]),s,u,c,round(float(min(1,(t-a)/.25,max(0,(b-t))/.2 if b-t<.2 else 1)),2)])
        o.append(r)
    open(D+'/labels.js','w').write('const LB='+json.dumps(o,ensure_ascii=False)+';')
if __name__=='__main__':
    O=sys.argv[1];m=sys.argv[2]
    if m=='labels': label_file();sys.exit()
    os.makedirs(O,exist_ok=True)
    if m.startswith('t='): F=[min(FR-1,round(film(float(x))*30)) for x in m[2:].split(',')]
    else: k,n=map(int,m[5:].split(','));F=[f for f in range(FR) if key(f)][k::n]
    for f in F:
        p=f'{O}/{f:04d}.exr'
        if os.path.exists(p): continue
        t0=time.time();t,n,fg=scene(f);t1=time.time();json.dump(fg,open(p[:-4]+'.json','w'));S.render.filepath=p[:-4]+f'.{os.getpid()}.exr';S.cycles.seed=f;bpy.ops.render.render(write_still=True);os.replace(S.render.filepath,p);print('F',f,n,round(t1-t0,2),round(time.time()-t0,2),flush=True)
