from PIL import Image,ImageDraw,ImageFilter
import numpy as np
r=np.random.default_rng(2)
# mono all-black panel, half-cut cells
w,h=1320,2280;im=Image.new('RGB',(w,h),(30,34,42));d=ImageDraw.Draw(im);c,n=6,20;cw,ch=(w-40)/c,(h-60)/n
for j in range(n):
    for i in range(c):
        x=20+i*cw;y=20+j*ch+(20 if j>=n//2 else 0);k=int(r.integers(-2,3))
        d.rounded_rectangle([x+3,y+2,x+cw-3,y+ch-2],9,fill=(9+k,13+k,26+k*2))
        for b in range(1,11): d.line([x+cw*b/11,y+3,x+cw*b/11,y+ch-3],fill=(62,70,88),width=2)
        for b in range(1,26): d.line([x+4,y+ch*b/26,x+cw-4,y+ch*b/26],fill=(16+k,21+k,36),width=1)
im.save('tex/panel.png')
# oak planks
W=2048;a=np.zeros((W,W,3));y=np.arange(W)
for p in range(12):
    x0,x1=p*W//12,(p+1)*W//12;base=np.array([176,138,98])*(1+r.normal(0,.05))
    g=np.cumsum(r.normal(0,1,(x1-x0)));g=(g-g.mean())/ (g.std()+1e-6)
    wob=np.sin(y/W*6.28*r.integers(1,4)+r.random()*6)*6
    for q in range(x0,x1):
        s=g[np.clip((q-x0+wob).astype(int),0,x1-x0-1)]
        a[:,q]=base*(1+.045*s[:,None])
    a[:,x0:x0+3]*=.45
    cut=r.integers(0,W);a[cut:cut+3,x0:x1]*=.45
a+=r.normal(0,3,a.shape);Image.fromarray(a.clip(0,255).astype('uint8')).save('tex/oak.png')
# paper slip with printed lines (deliberately no figures)
im=Image.new('RGB',(600,1200),(246,244,238));d=ImageDraw.Draw(im)
d.rectangle([60,70,330,100],fill=(40,40,42));d.rectangle([60,125,220,140],fill=(150,150,150))
for i in range(11): 
    y=230+i*62;d.rectangle([60,y,60+int(r.integers(150,280)),y+13],fill=(120,120,122));d.rectangle([470,y,540,y+13],fill=(70,70,72))
d.rectangle([60,960,540,964],fill=(40,40,42));d.rectangle([60,1000,240,1030],fill=(40,40,42));d.rectangle([400,1000,540,1030],fill=(168,65,42))
im.save('tex/slip.png')
# inverter display
im=Image.new('RGB',(900,420),(8,9,11));d=ImageDraw.Draw(im)
for i in range(24):
    v=np.exp(-((i-12)/5.5)**2);x=90+i*30;d.rounded_rectangle([x,330-v*230,x+16,330],8,fill=(252,205,90) if v>.1 else (60,60,60))
im.save('tex/screen.png')
