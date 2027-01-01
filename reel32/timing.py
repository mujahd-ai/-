END=126.74;FR=int(END*30);DUR=FR/30
# shots: name, first second, distance between rendered frames (the rest is filled by optical flow)
SHOTS=[('hook',0,5),('hook2',2.98,5),('row',8.36,6),('ask',10.82,6),('doors',13.3,6),('door1',18.58,5),('door2',24.74,5),('out',31.38,3),('scale',37.2,4),('quran',42.32,6),('valley',50.12,5),('gate',57.84,6),('ember',64.3,5),('quran2',69.52,6),('clock',74.5,3),('think',82.78,6),('unroll',86.98,2),('charge',93.1,1),('stand',96.87,6),('minaret',101.48,6),('on',108.86,3),('calm',114.54,6),('fill',122.05,2)]
def ix(t): return max(i for i,s in enumerate(SHOTS) if t>=s[1]-1e-6)
def shot(t): k=ix(t);return SHOTS[k][0],SHOTS[k][1],SHOTS[k+1][1] if k+1<len(SHOTS) else DUR
def key(f):
    import math
    k=ix(f/30);a=math.ceil(SHOTS[k][1]*30-1e-6);z=(math.ceil(SHOTS[k+1][1]*30-1e-6) if k+1<len(SHOTS) else FR)-1;return (f-a)%SHOTS[k][2]==0 or f>=z
if __name__=='__main__': print(DUR,FR,sum(map(key,range(FR))))
