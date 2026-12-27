# the glass man: MakeHuman base mesh (CC0) + the CC0 male targets, as numpy arrays. Units: decimetres, Blender axes (front = -Y, up = Z)
import numpy as np,os,pickle
MH=os.environ.get('MHD','/home/user/makehumancommunity/makehuman/makehuman/data');C=os.environ.get('BC','/tmp/body26.pkl')
def load():
    if os.path.exists(C): return pickle.load(open(C,'rb'))
    V=[];g='';F={}
    for l in open(MH+'/3dobjs/base.obj'):
        if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:2]=='g ': g=l[2:].strip()
        elif l[:2]=='f ': F.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in l.split()[1:]])
    V=np.array(V);m=MH+'/targets/'
    def T(p,w):
        for l in open(m+p+'.target'):
            q=l.split()
            if len(q)==4 and q[0][0]!='#': V[int(q[0])]+=w*np.array([float(x) for x in q[1:]])
    for e,w in(('caucasian',.62),('african',.18),('asian',.2)): T(f'macrodetails/{e}-male-young',w)
    T('macrodetails/universal-male-young-averagemuscle-averageweight',.55);T('macrodetails/universal-male-young-maxmuscle-averageweight',.45)
    T('head/head-oval',.35);T('head/head-fat-decr',.25)
    V=np.stack([V[:,0],-V[:,2],V[:,1]],1);o=dict(V=V,F={k:v for k,v in F.items()});pickle.dump(o,open(C,'wb'));return o
B=load();V=B['V'];F=B['F']
def joint(n): i=np.unique(np.array(F['joint-'+n]).ravel());return V[i].mean(0)
def part(names,keep=None):
    f=[q for n in names for q in F[n] if keep is None or keep(V[q].mean(0))];i=np.unique(np.concatenate(f));m=np.full(len(V),-1);m[i]=range(len(i));return V[i],[[int(m[k]) for k in q] for q in f]
