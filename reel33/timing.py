import math
END=40.6;FR=int(END*30);DUR=FR/30
SHOTS=[('hook',0,2),('week',2.62,3),('month',5.88,3),('core',7.84,3),('hush',9.32,3),('p1',12.95,3),('p2',15.66,3),('p3',17.98,3),('p4',20.0,3),('p5',23.1,3),('times',25.94,3),('dark',29.55,3),('burst',33.2,2),('tower',34.9,3),('rise',38.5,3)]
def ix(t): return max(i for i,s in enumerate(SHOTS) if t>=s[1]-1e-6)
def shot(t): k=ix(t);return SHOTS[k][0],SHOTS[k][1],SHOTS[k+1][1] if k+1<len(SHOTS) else DUR
# fast moves, rendered frame by frame
DENSE=[(0,2.3),(12.95,13.5),(15.66,16.25),(17.98,18.6),(20.0,20.6),(23.1,23.7),(33.2,35.8)]
def key(f):
    if any(a<=f/30<=b for a,b in DENSE): return True
    k=ix(f/30);a=math.ceil(SHOTS[k][1]*30-1e-6);z=(math.ceil(SHOTS[k+1][1]*30-1e-6) if k+1<len(SHOTS) else FR)-1;return (f-a)%SHOTS[k][2]==0 or f>=z
if __name__=='__main__': print(DUR,FR,sum(map(key,range(FR))))
