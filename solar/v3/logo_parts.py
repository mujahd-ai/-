"""Split the client's logo into parts so it can assemble itself (pixels untouched)."""
from PIL import Image;import numpy as np;from scipy import ndimage as nd
a=np.array(Image.open('../logo.png').convert('RGBA'));al=a[...,3];rust=(al>128)&(a[...,1]<120)
l,k=nd.label(rust);sz=nd.sum(rust,l,range(1,k+1));big=[i+1 for i in np.argsort(-sz)[:2]]
ob=nd.find_objects(l);roof,arc=sorted(big,key=lambda i:ob[i-1][0].start)
gr=lambda m,n:nd.binary_dilation(m,iterations=n)
R=gr(l==roof,3);A=gr(l==arc,4)
inner=rust&(l!=roof)&(l!=arc);I=gr(inner,2)
def save(n,m):
    b=a.copy();b[...,3]=np.where(m,al,0);Image.fromarray(b).save(f'tex/logo_{n}.png')
save('roof',R);save('arc',A);save('mark',I&~R)
d=a.copy();body=(al>0)&~R&~A;d[...,3]=np.where(body,al,0);d[I&~R]=[252,205,90,255]
Image.fromarray(d).save('tex/logo_disc.png');print(a.shape)
