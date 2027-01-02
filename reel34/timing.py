import math,json,os
_w=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'warp.json')));SEG=_w['seg'];DUR=_w['dur'];FR=int(DUR*30)
def film(s):
    """moment in the source voice -> moment in the film"""
    t=0
    for a,b in SEG:
        if s<a: return t
        if s<=b: return t+s-a
        t+=b-a
    return t
def src(t):
    """smooth inverse, for movement"""
    import bisect
    F,S=_w['f'],_w['s'];i=min(max(bisect.bisect_right(F,t)-1,0),len(F)-2);return S[i]+(S[i+1]-S[i])*(t-F[i])/(F[i+1]-F[i])
# name, first moment (source time), step between rendered frames
SH0=[('hook',0,1),('bend',1.95,2),('flood',3.55,2),('women',6.45,3),('front',11.25,3),('behind',13.65,4),('rewind',18.6,1),('title',20.9,3),('gather',23.15,4),('heraclius',27.65,4),('plain',38.2,3),('ubaida',41.35,4),('hand',46.65,4),('split',52.95,4),('duel',59.3,3),('probe',61.8,2),('day2',65.7,2),('cry',69.7,3),('ride',73.3,1),('push',77.7,2),('day3',79.9,2),('day4',87.35,4),('arrows',89.75,1),('eyes',92.3,3),('ikrima',94.4,4),('pledge',100.1,2),('wall',102.5,2),('day5',105.2,4),('refuse',109.0,4),('turn',112.4,4),('ravine',113.95,4),('night',117.95,2),('bridge',123.55,3),('day6',124.85,3),('mass',128.8,2),('strike',132.95,1),('hookr',135.1,1),('fall',138.0,2),('held',141.55,3),('sham',143.8,4),('sword',150.2,2),('hero',155.4,4),('proof',158.2,4)]
SHOTS=[(n,film(s),k) for n,s,k in SH0]
STARTS=[math.ceil(s[1]*30-1e-6) for s in SHOTS]
def ixf(f):
    i=0
    while i+1<len(STARTS) and f>=STARTS[i+1]: i+=1
    return i
def key(f):
    k=ixf(f);a=STARTS[k];z=(STARTS[k+1] if k+1<len(STARTS) else FR)-1;return (f-a)%SHOTS[k][2]==0 or f>=z
if __name__=='__main__': print(DUR,FR,sum(map(key,range(FR))))
