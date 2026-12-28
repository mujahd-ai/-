// a tiny embroidery engine: every shape is really filled with rows of stitches
const PI=Math.PI,TAU=2*PI,cos=Math.cos,sin=Math.sin,cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,u)=>a+(b-a)*u,io=u=>u*u*(3-2*u),eo=u=>1-(1-u)**3,pr=(t,a,b)=>cl((t-a)/(b-a)),back=(u,s=1.4)=>u<=0?0:1+(s+1)*(u-1)**3+s*(u-1)**2,rnd=i=>{const v=sin(i*127.1+11.7)*43758.5453;return v-Math.floor(v)};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),mul=(c,k,add=0)=>`rgb(${c.map(v=>Math.round(cl(v*k+add,0,255))).join()})`;
let g,NEED=null; const LA=-.9; // light angle
function wrot(){const m=g.getTransform();return Math.atan2(m.b,m.a)}
// poly: [[x,y]..] or list of rings
function fill(poly,col,ang=0,o={}){const R=typeof poly[0][0]=='number'?[poly]:poly,sp=o.sp||6.4,L=o.L||54,c=hex(col),ca=cos(-ang),sa=sin(-ang),p=o.p===undefined?1:o.p;if(p<=0)return;
 const Q=R.map(r=>r.map(([x,y])=>[x*ca-y*sa,x*sa+y*ca]));let y0=1e9,y1=-1e9;for(const r of Q)for(const v of r){y0=Math.min(y0,v[1]);y1=Math.max(y1,v[1])}
 const n=Math.ceil((y1-y0)/sp),np=p*n,B=[[],[],[],[]],D=[],H=[];let last=null;
 for(let i=0;i<n&&i<np;i++){const y=y0+(i+.5)*sp,X=[];for(const r of Q)for(let j=0,m=r.length;j<m;j++){const a=r[j],b=r[(j+1)%m];if((a[1]<=y)!=(b[1]<=y))X.push(a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]))}X.sort((a,b)=>a-b);
  for(let j=0;j+1<X.length;j+=2){let a=X[j]-1.5-2.5*rnd(i*3.1+j),b=X[j+1]+1.5+2.5*rnd(i*7.7+j);if(b-a<2)continue;const f=np-i<1?np-i:1;if(f<1)b=a+(b-a)*f;last=[i%2?a:b,y];D.push(a,y,b,y);
   if(o.satin||b-a<L*1.35){B[Math.floor(rnd(i*1.7+j)*4)].push(a,y,b,y);const w=b-a;H.push(a+w*.22,y,b-w*.22,y);}
   else{let s=a-((i*L*.382)%L)*1;while(s<b){const u=Math.max(a,s)+.8,v=Math.min(b,s+L)-.8;if(v-u>2){B[Math.floor(rnd(i*1.7+s*.013)*4)].push(u,y,v,y);const w=v-u;H.push(u+w*.25,y,v-w*.25,y)}s+=L}}}}
 const P=(A,dy=0)=>{g.beginPath();for(let i=0;i<A.length;i+=4){g.moveTo(A[i],A[i+1]+dy);g.lineTo(A[i+2],A[i+3]+dy)}g.stroke()};
 const wa=ang+wrot(),sh=.80+.34*Math.abs(cos(wa-LA))**1.6;g.save();g.lineCap='round';
 if(!o.flat){g.save();g.shadowColor='rgba(0,0,10,.5)';g.shadowBlur=10;g.shadowOffsetX=5;g.shadowOffsetY=8;if(p>=1){g.fillStyle=mul(c,.42);g.beginPath();for(const r of R){r.forEach((v,i)=>i?g.lineTo(...v):g.moveTo(...v));g.closePath()}g.fill('evenodd')}g.restore()}
 g.rotate(ang);g.strokeStyle=mul(c,.44*sh);g.lineWidth=sp*1.3;P(D,.6);
 [.90,.97,1.03,1.11].forEach((k,i)=>{g.strokeStyle=mul(c,k*sh);g.lineWidth=sp*.80;P(B[i])});
 g.strokeStyle=mul(c,1.14*sh,38*sh);g.globalAlpha=.62;g.lineWidth=sp*.26;P(H,-sp*.17);g.restore();
 if(p<1&&last){const m=g.getTransform(),X=last[0]*cos(ang)-last[1]*sin(ang),Y=last[0]*sin(ang)+last[1]*cos(ang);NEED=[m.a*X+m.c*Y+m.e,m.b*X+m.d*Y+m.f]}return}
// rope / stem stitch along a polyline
function line(pts,col,w=7,p=1,o={}){const L=o.L||w*2.6,c=hex(col);let S=[],d=0,T=0;for(let i=1;i<pts.length;i++)T+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);const end=T*p;let k=0,nx=0;
 const at=q=>{let a=0;for(let i=1;i<pts.length;i++){const l=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);if(a+l>=q||i==pts.length-1){const u=l?(q-a)/l:0;return[lerp(pts[i-1][0],pts[i][0],u),lerp(pts[i-1][1],pts[i][1],u)]}a+=l}};
 for(let q=0;q<end-.5;q+=L)S.push([at(q),at(Math.min(end,q+L*(o.gap||1.12)))]);if(!S.length)return;g.save();g.lineCap='round';const go=(st,lw,dx=0,dy=0,f=1)=>{g.strokeStyle=st;g.lineWidth=lw;g.beginPath();for(const [a,b] of S){const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;g.moveTo(mx+(a[0]-mx)*f+dx,my+(a[1]-my)*f+dy);g.lineTo(mx+(b[0]-mx)*f+dx,my+(b[1]-my)*f+dy)}g.stroke()};
 g.shadowColor='rgba(0,0,10,.45)';g.shadowBlur=6;g.shadowOffsetX=3;g.shadowOffsetY=5;go(mul(c,.48),w*1.25);g.shadowColor='transparent';go(mul(c,1),w*.92,0,0,.9);g.globalAlpha=.7;go(mul(c,1.15,45),w*.28,-w*.12,-w*.2,.55);g.restore();return S[S.length-1][1]}
// ---- polygons
const ell=(x,y,a,b=a,r=0,n=40)=>Array.from({length:n},(_,i)=>{const q=i/n*TAU,X=a*cos(q),Y=b*sin(q);return[x+X*cos(r)-Y*sin(r),y+X*sin(r)+Y*cos(r)]});
const rect=(x,y,w,h,r=0)=>{if(!r)return[[x,y],[x+w,y],[x+w,y+h],[x,y+h]];const P=[];[[x+w-r,y+r,-PI/2],[x+w-r,y+h-r,0],[x+r,y+h-r,PI/2],[x+r,y+r,PI]].forEach(([a,b,q])=>{for(let i=0;i<=5;i++)P.push([a+r*cos(q+i/5*PI/2),b+r*sin(q+i/5*PI/2)])});return P};
const cap=(x0,y0,x1,y1,r0,r1)=>{const a=Math.atan2(y1-y0,x1-x0),P=[];for(let i=0;i<=8;i++){const q=a+PI/2+i/8*PI;P.push([x0+r0*cos(q),y0+r0*sin(q)])}for(let i=0;i<=8;i++){const q=a-PI/2+i/8*PI;P.push([x1+r1*cos(q),y1+r1*sin(q)])}return P};
const sm=(P,k=3)=>{for(let q=0;q<k;q++){const O=[];for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length];O.push([a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25],[a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75])}P=O}return P};
const cres=(x,y,r,k=.8,off=.36,rot=-.55)=>{const O=[],n=44;const d=r*off,ri=r*k,ix=(d*d+r*r-ri*ri)/(2*d),h=Math.sqrt(r*r-ix*ix),a=Math.atan2(h,ix),b=Math.atan2(h,ix-d);for(let i=0;i<=n;i++){const q=a+(TAU-2*a)*i/n;O.push([r*cos(q),r*sin(q)])}for(let i=0;i<=n;i++){const q=(TAU-b)-(TAU-2*b)*i/n;O.push([d+ri*cos(q),ri*sin(q)])}return O.map(([X,Y])=>[x+X*cos(rot)-Y*sin(rot),y+X*sin(rot)+Y*cos(rot)])};
const arch=(x,y,w,h,k=.62)=>{const P=[[x-w/2,y],[x-w/2,y-h*k]],n=12;for(let i=1;i<n;i++){const u=i/n;P.push([x-w/2+w/2*(1-cos(u*PI/2))**.95,y-h*k-h*(1-k)*sin(u*PI/2)**.85])}P.push([x,y-h]);for(let i=n-1;i>0;i--){const u=i/n;P.push([x+w/2-w/2*(1-cos(u*PI/2))**.95,y-h*k-h*(1-k)*sin(u*PI/2)**.85])}P.push([x+w/2,y-h*k],[x+w/2,y]);return P};
const at=(x,y,s,f,r=0)=>{g.save();g.translate(x,y);if(r)g.rotate(r);typeof s=='number'?g.scale(s,s):g.scale(...s);f();g.restore()};
// ---- cloth: woven ground, one per colour
const CL={};function cloth(col){if(CL[col])return CL[col];const w=1300,h=2200,k=document.createElement('canvas');k.width=w;k.height=h;const q=k.getContext('2d'),d=q.createImageData(w,h),c=hex(col),D=d.data;
 const N=[];for(let i=0;i<4096;i++)N.push(rnd(i+.5));
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const u=(x>>2),v=(y>>2),o=(u+v)&1,fx=(x&3)/3-.5,fy=(y&3)/3-.5,b=o?1-1.6*fy*fy:1-1.6*fx*fx,n=N[(u*37+v*1013)&4095],n2=N[(x*7+y*911)&4095],fold=.05*sin(x*.006+y*.0031+1.2*sin(y*.0024))+.035*sin(x*.0021-y*.0052);let m=(o?.86:.98)*b*(.90+.16*n)+(n2-.5)*.07+fold;const vg=1-.38*(((x/w-.5)*1.7)**2+((y/h-.52)*1.7)**2);m=(m*.95+.13)*vg*1.12;const i=(y*w+x)*4;D[i]=c[0]*m;D[i+1]=c[1]*m;D[i+2]=c[2]*m;D[i+3]=255}
 q.putImageData(d,0,0);return CL[col]=k}
// stitched lettering
const TX={};function word(s,x,y,size,col,k=1){const id=s+size+col;if(!TX[id]){const c=document.createElement('canvas'),q=c.getContext('2d');c.width=size*s.length*.95+80;c.height=size*2;q.font=`700 ${size}px M`;q.textAlign='center';q.textBaseline='middle';q.direction='rtl';const C=hex(col);q.fillStyle=mul(C,1);q.fillText(s,c.width/2,c.height/2);q.globalCompositeOperation='source-atop';q.translate(c.width/2,c.height/2);q.rotate(-.5);for(let i=-c.width;i<c.width;i+=4.6){q.strokeStyle=mul(C,.55);q.lineWidth=1.5;q.beginPath();q.moveTo(i,-c.width);q.lineTo(i,c.width);q.stroke();q.strokeStyle=mul(C,1.12,40);q.lineWidth=1;q.beginPath();q.moveTo(i+2.1,-c.width);q.lineTo(i+2.1,c.width);q.stroke()}TX[id]=c}const c=TX[id];g.save();g.shadowColor='rgba(0,0,10,.6)';g.shadowBlur=5;g.shadowOffsetX=2;g.shadowOffsetY=4;g.translate(x,y);g.scale(k,k);g.drawImage(c,-c.width/2,-c.height/2);g.restore()}
// needle with a thread tail (screen space)
function needle(x,y,a=-.9,s=1){g.save();g.translate(x,y);g.rotate(a);g.scale(s,s);g.shadowColor='rgba(0,0,10,.55)';g.shadowBlur=16;g.shadowOffsetX=14;g.shadowOffsetY=20;const G=g.createLinearGradient(0,-9,0,9);G.addColorStop(0,'#8D93A0');G.addColorStop(.35,'#FFFFFF');G.addColorStop(.6,'#C5CBD6');G.addColorStop(1,'#5C6270');g.fillStyle=G;g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(70,-7,250,-8);g.quadraticCurveTo(300,-13,345,-9);g.quadraticCurveTo(362,0,345,9);g.quadraticCurveTo(300,13,250,8);g.quadraticCurveTo(70,7,0,0);g.moveTo(290,-3.5);g.lineTo(336,-3);g.quadraticCurveTo(342,0,336,3);g.lineTo(290,3.5);g.closePath();g.fill('evenodd');const m=g.getTransform();g.restore();return[m.a*318+m.e,m.b*318+m.f]}
const curve=(a,b,sag,n=26)=>Array.from({length:n+1},(_,i)=>{const u=i/n;return[lerp(a[0],b[0],u)+sag[0]*sin(u*PI),lerp(a[1],b[1],u)+sag[1]*sin(u*PI)]});
