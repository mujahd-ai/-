# source seconds -> film seconds: long pauses are shortened, the voice itself is untouched
CUTS=[(0,.35),(1.65,2.55),(4.7,5.4),(7.2,7.9),(21.6,23.1)]
END=56.15
def T(s): return s-sum(min(max(s-a,0),b-a) for a,b in CUTS)
DUR=T(END);FR=int(DUR*30)
KEEP=[(a,b) for a,b in zip([c[1] for c in CUTS],[c[0] for c in CUTS[1:]]+[END])]
# shots (film seconds): close-up, room, follow, empty floor, dark room, rug again, knot
A1=T(2.72);A2=T(11.6);A3=T(23.35);A4=T(35.1);A5=T(45.1);A6=T(53.75)
fr=lambda s:round(s*30)
# frames that are really rendered; the rest are blended by fill.py (only light changes there)
def steps():
    F=[]
    a,b=fr(A3),fr(A4);F+=[(a,b,8)]
    a,b=fr(A4),fr(T(40.9));F+=[(a,b,3)]
    return F
def frames():
    s=steps();L=[]
    for f in range(FR):
        r=[q for q in s if q[0]<=f<q[1]]
        if not r or (f-r[0][0])%r[0][2]==0 or f==r[0][1]-1: L.append(f)
    return L
if __name__=='__main__': print(DUR,FR,len(frames()),A1,A2,A3,A4,A5,A6)
