# the men: same body and skeleton as reel23, new clothes (thobe, ghutra, kufi, shirt). Sculpted solids, nothing downloaded.
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../reel23'))
import sculpt as S
from sculpt import *
neck=lambda p,d:np.maximum(d,p[:,1]-1.555)
def torus(ys,r=.0135):
    def f(p,d):
        q=np.sqrt((p[:,0]/.93)**2+((p[:,2]+.012)/1.06)**2);o=None
        for y in ys: e=np.sqrt((q-.128)**2+(p[:,1]-y+.10*(p[:,2]))**2)-r;o=e if o is None else np.minimum(o,e)
        return o
    return f
gh=[(4,(0,1.785,-.005),(0,1.81,-.012),.128,.122,.95,1.07),(4,(0,1.74,-.045),(0,1.62,-.07),.122,.13,1.05,.75),(3,(0,1.62,-.075),(0,1.45,-.105),.13,.165,1.25,.5)]+both(4,0,(.092,1.745,.02),(.108,1.62,.03),.034,.036,.8,1.2)+both(3,0,(.108,1.62,.03),(.15,1.46,.055),.036,.048,1.1,.9)
def ghcut(p,d):
    y=p[:,1];u=np.clip((y-1.70)/.085,0,1);w=.079*np.sqrt(np.maximum(1-u**2.6,0))+.012*np.clip((1.66-y)/.2,0,1);return np.maximum(d,-np.maximum(np.maximum(np.abs(p[:,0])-w,y-1.785),.0-p[:,2]))
armfull=both(6,3,(.335,1.24,0),(.455,1.03,0),.062,.056)
man={
 'robe':(torso+uparm+robeA,.0155,.06,chain(folds(8,.008,0,.95),cut(.13),neck)),
 'sleeve':(both(6,3,(.335,1.24,0),(.455,1.03,0),.064,.062),.0135,.02,lambda p,d:d+.003*np.sin(p[:,1]*60)),
 'placket':([(2,(0,1.5,.115),(0,1.38,.135),.02,.02),(2,(0,1.38,.135),(0,1.22,.13),.02,.018)],.0085,.02,None),
 'collar':([(3,(0,1.53,.0),(0,1.55,.0),.09,.082,1.05,1.)],.0105,.01,lambda p,d:np.maximum(np.maximum(d,1.515-p[:,1]),p[:,1]-1.572)),
 'shoe':(boot,.016,.035,cut(-9)),
 'skin':(headp+hand+both(4,0,(.093,1.735,.0),(.095,1.71,.0),.02,.014)+[(3,(0,1.5,0),(0,1.62,.012),.062,.058),(4,(0,1.715,.105),(0,1.69,.125),.012,.018)],.0118,.03,None),
 'beard':([(4,(0,1.632,.066),(0,1.60,.078),.056,.036,.95,1.),(4,(0,1.69,.012),(0,1.655,.026),.097,.084,.9,.95)],.0118,.03,lambda p,d:np.maximum(d,p[:,1]-(1.638+.075*np.clip((np.abs(p[:,0])-.035)/.05,0,1)**1.5+.02*np.clip((.03-p[:,2])/.05,0,1)))+.002*np.sin(p[:,0]*160)),
 'ghutra':(gh,.0118,.035,chain(ghcut,lambda p,d:d+.006*np.sin(np.arctan2(p[:,0],p[:,2])*13+p[:,1]*6)*np.clip((1.72-p[:,1])*5,0,1))),
 'agal':([(4,(-.13,1.83,0),(.13,1.83,0),.16,.16)],.0085,.01,torus((1.822,1.85))),
 'kufi':([(4,(0,1.79,-.006),(0,1.86,-.012),.118,.11,.93,1.07)],.0105,.02,lambda p,d:np.maximum(np.maximum(d,1.772-p[:,1]-.12*p[:,2]),p[:,1]-1.9)),
 'hair':([(4,(0,1.775,-.012),(0,1.8,-.012),.118,.112,.94,1.07)],.0105,.02,lambda p,d:np.maximum(d,np.where(p[:,2]>.045,1.785,np.where(p[:,2]>-.005,1.735,1.675))-p[:,1])+.002*np.sin(p[:,0]*150+p[:,2]*60)),
 'shirt':(torso+uparm+armfull+[(0,(0,1.0,0),(0,.94,0),.175,.178,1.06,.82)],.0155,.05,chain(folds(10,.004,0,1.2),cut(.93),neck)),
 'trouser':(legs+[(0,(0,1.0,0),(0,.95,0),.165,.16,1.05,.82)]+both(12,3,(.11,.5,.02),(.115,.1,.0),.075,.068),.0155,.04,lambda p,d:np.maximum(d,p[:,1]-1.0)),
 'belt':([(0,(0,.955,0),(0,.985,0),.19,.19,1.06,.84)],.012,.01,lambda p,d:np.maximum(d,np.abs(p[:,1]-.97)-.02)),
}
S.H.clear();S.H['man']=man
S.H['manLo']={m:(q[0],{'robe':.03,'shirt':.03,'trouser':.03,'sleeve':.024,'shoe':.03,'skin':.021,'beard':.019,'ghutra':.021,'agal':.0125,'kufi':.019,'hair':.019}[m],q[2],q[3]) for m,q in man.items() if m not in('placket','collar','belt')}
S.JOBS[:]=[(c,m) for c in S.H for m in S.H[c]]
if __name__=='__main__':
    import multiprocessing as mp
    out={c:{} for c in S.H};b64=lambda a:base64.b64encode(a.tobytes()).decode()
    with mp.get_context('fork').Pool(4) as ex:
        for c,m,r in ex.imap_unordered(S.job,range(len(S.JOBS))):
            nn=np.linalg.norm(r['n'],axis=1,keepdims=True);ce=(r['v'].max(0)+r['v'].min(0))/2;q=np.round((r['v']-ce)*20000).clip(-32767,32767).astype('i2')
            out[c][m]=dict(c=ce.tolist(),v=b64(q),n=b64(np.round(r['n']/np.maximum(nn,1e-6)*127).astype('i1')),i=b64(r['i']),si=b64(r['si'].astype('u1')),sw=b64(np.round(r['sw']*255).astype('u1')));print(c,m,len(r['v']))
    open('models.js','w').write('export const MODELS='+json.dumps(out)+';export const SKEL='+json.dumps(dict(human=dict(j=HJ,p=HP)))+';')
