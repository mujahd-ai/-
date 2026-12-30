END=38.34;FR=int(END*30);DUR=FR/30
# shots: name, first second
SHOTS=[('glass',0),('back',3.12),('candle',6.3),('phone',9.12),('wall',11.45),('side',15.15),('hands',19.38),('sky',23.08),('mosque',27.82),('mosque2',31.17),('dawn',33.74)]
def shot(t):
    k=max(i for i,s in enumerate(SHOTS) if t>=s[1]-1e-6);a=SHOTS[k][1];b=SHOTS[k+1][1] if k+1<len(SHOTS) else DUR;return SHOTS[k][0],a,b
if __name__=='__main__': print(DUR,FR)
