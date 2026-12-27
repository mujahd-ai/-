/* comic engine: solids -> g-buffer -> ink, screen-tone, paper */
import * as THREE from 'three';
import {MODELS,SKEL} from './models.js';
export {THREE};
export const W=1080,H=1920;
export const V3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), C=h=>new THREE.Color(h);
THREE.ColorManagement.enabled=false;
export const canvas=document.createElement('canvas');
export const R=new THREE.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true}); R.setSize(W,H,false); R.autoClear=false; R.outputColorSpace=THREE.LinearSRGBColorSpace; THREE.ColorManagement.enabled=false;
export const scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(40,W/H,.05,900);
const SS=1536; const F=THREE.NearestFilter;
const gb=new THREE.WebGLRenderTarget(W,H,{count:3,minFilter:F,magFilter:F,depthBuffer:true}); gb.depthTexture=new THREE.DepthTexture(W,H,THREE.UnsignedIntType);
const sm=new THREE.WebGLRenderTarget(SS,SS,{minFilter:F,magFilter:F}); sm.depthTexture=new THREE.DepthTexture(SS,SS,THREE.UnsignedIntType);
const mid=new THREE.WebGLRenderTarget(W,H,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false});
/* ---------- surface material ---------- */
const VS=`#include <common>
#include <skinning_pars_vertex>
varying vec3 vN,vB,vW; flat varying float vI;
void main(){ vI=0.; vec3 objectNormal=normal; vB=position;
#include <skinbase_vertex>
#include <skinnormal_vertex>
vec3 transformed=position;
#include <skinning_vertex>
mat4 M=modelMatrix;
#ifdef USE_INSTANCING
M=modelMatrix*instanceMatrix; vI=float(gl_InstanceID);
#endif
vN=mat3(M)*objectNormal; vec4 w=M*vec4(transformed,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const FS=`precision highp float; varying vec3 vN,vB,vW; flat varying float vI; layout(location=0) out vec4 g0; layout(location=1) out vec4 g1; layout(location=2) out vec4 g2;
uniform vec3 uC,uS,uL; uniform float uK,uId,uP,uT;
float h1(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}
void main(){ vec3 n=vN; if(dot(n,n)<1e-8||uP==9.) n=cross(dFdx(vW),dFdy(vW)); n=normalize(n); if(!gl_FrontFacing&&uP!=9.) n=-n; vec3 c=uC,s=uS; float l=0.;
 float px=length(fwidth(vB));
 if(uP==1.){ float a=atan(vB.x,vB.z+.0001)*(.5+abs(vB.y-1.2)*.0); vec2 q=vec2(a*22.,vB.y*46.); float r=floor(q.y); q.x+=mod(r,2.)*.5; vec2 f=fract(q)-vec2(.5,1.); float d=abs(length(f*vec2(1.,.9))-.62); l=(1.-smoothstep(.05,.13,d))*(1.-smoothstep(.006,.016,px))*.8; }
 if(uP==2.){ float d=abs(fract(vB.y*16.+atan(vB.x,vB.z)*.5)-.5); l=(1.-smoothstep(.03,.09,d))*(1.-smoothstep(.006,.02,px)); }
 if(uP==3.){ float r=length(vB.xy); float d=abs(fract(r*9.)-.5); l=(1.-smoothstep(.03,.08,d))*.7*(1.-smoothstep(.006,.02,px)); }
 if(uP==4.){ float d=abs(fract(vB.y*2.2+.25*sin(vB.x*9.))-.5); l=1.-smoothstep(.03,.12,d); }
 if(uP==5.){ vec2 q=vec2(atan(vB.x,-(vB.z+.03))*5.6,(vB.y+.35*abs(vB.z)*step(1.8,vB.y))*34.); vec2 f=abs(fract(q)-.5); vec2 b=1.-smoothstep(.22,.27,f); l=mix(clamp(b.x*.55+b.y*.55,0.,1.),.42,smoothstep(.012,.03,px)); l=l>.9?1.:l*.75; }
 c=mix(c,uL,l); s=mix(s,uL*.72,l*.75);
 g0=vec4(c,uK/8.); g1=vec4(n*.5+.5,(uK>3.5?1.+mod(vI*37.,250.):uId)/255.); g2=vec4(s,1.); }`;
let nid=1; export function mat(c,s,o={}){ const m=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:VS.replace(/varying/g,'out'),fragmentShader:FS.replace(/varying/g,'in'),side:o.side??THREE.FrontSide,uniforms:{uC:{value:C(c)},uS:{value:C(s)},uL:{value:C(o.line||'#000')},uK:{value:o.k||0},uP:{value:o.p||0},uId:{value:(nid=(nid*37+11)%250+2)}}}); m.setC=(a,b,l)=>{m.uniforms.uC.value=C(a);m.uniforms.uS.value=C(b);if(l)m.uniforms.uL.value=C(l);}; return m; }
/* k: 0 paper-lit  1 spot-black (pale inner lines)  2 self-lit  3 ground  4 puff (dust/cloud) */
/* ---------- composite ---------- */
export const U={tA:{value:gb.textures[0]},tN:{value:gb.textures[1]},tS:{value:gb.textures[2]},tD:{value:gb.depthTexture},tM:{value:sm.depthTexture},iVP:{value:new THREE.Matrix4()},sVP:{value:new THREE.Matrix4()},cP:{value:V3()},L:{value:V3(0,1,0)},nf:{value:new THREE.Vector2()},bo:{value:0},t:{value:0},
 sk:{value:[0,0,0,0].map(()=>new THREE.Color())},ink:{value:C('#0E0D12')},rim:{value:C('#F4E8CC')},tint:{value:C('#fff')},sunA:{value:V3(0,0,1)},sunR:{value:V3(.1,.09,1)},hor:{value:0},stars:{value:0},moon:{value:0},hatch:{value:1},gStroke:{value:1},fog:{value:new THREE.Vector2(30,260)},shA:{value:1},
 lF:{value:V3()},lH:{value:V3()},lW:{value:V3()},lK:{value:0},lZ:{value:1},lG:{value:C('#FFE9A8')},lG2:{value:C('#F0A43A')},lRad:{value:9},
 sp:{value:new THREE.Vector4(540,960,0,0)},spC:{value:C('#0E0D12')},flash:{value:0},neg:{value:0},negA:{value:C('#F6EBD2')},negB:{value:C('#120E14')},fade:{value:0},dust:{value:0},dustC:{value:C('#F3DDB0')},tone:{value:7.5}};
const FQ=`out vec2 u; void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const N=`float h(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} float fb(vec2 p){return ns(p)*.55+ns(p*2.1+7.)*.3+ns(p*4.3+3.)*.15;}`;
const comp=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,depthTest:false,depthWrite:false,uniforms:U,vertexShader:FQ,fragmentShader:`precision highp float; in vec2 u; out vec4 o;
uniform sampler2D tA,tN,tS,tD,tM; uniform mat4 iVP,sVP; uniform vec3 cP,L,ink,rim,tint,sunA,sunR,lF,lH,lW,lG,lG2,spC,negA,negB,dustC,sk[4]; uniform vec2 nf,fog; uniform vec4 sp; uniform float bo,t,hor,stars,moon,hatch,gStroke,shA,lK,lZ,lRad,flash,neg,fade,dust,tone;
const vec2 RS=vec2(1080.,1920.); ${N}
float ld(float d){return nf.x*nf.y/(nf.y-d*(nf.y-nf.x));}
float dotT(vec2 p,float v,float s){ mat2 m=mat2(.866,.5,-.5,.866); vec2 q=m*p/s; q=fract(q)-.5; float r=length(q); return smoothstep(-.09,.09,sqrt(clamp(v,0.,1.))*.74-r); }
vec3 sky(vec2 p,vec3 d){ // rings of flat colour round the disc, tone dots on every seam
 float e=d.y-hor; vec2 q=vec2(atan(d.x,d.z)-sunR.x*0.-atan(sunA.x,sunA.z),d.y-sunA.y); if(q.x>3.1416)q.x-=6.2832; if(q.x<-3.1416)q.x+=6.2832; float r=length(q*vec2(1.,1.12));
 float v=clamp(1.-r/ sunR.z,0.,1.)*2.99+ (fb(vec2(d.x*3.+d.z*2.,d.y*26.))-.5)*.34*hatch; float b=floor(v),f=v-b; f=dotT(p,smoothstep(.25,1.,f)*.72,tone);
 vec3 c=mix(sk[int(b)],sk[min(int(b)+1,3)],f*step(.01,v));
 float st=ns(vec2(p.x*.006+p.y*.0016,p.y*.16-p.x*.02)); float gate=smoothstep(.56,.75,ns(vec2(p.x*.0026,p.y*.007)+3.)); c=mix(c,c*.74,smoothstep(.72,.78,st)*gate*hatch*.8);
 if(stars>0.){ vec2 g=vec2(atan(d.x,d.z),d.y)*46.; vec2 i=floor(g); float a=h(i); vec2 c2=vec2(h(i+3.),h(i+9.))*.7+.15; float R2=length(fract(g)-c2); c=mix(c,rim,stars*step(.8,a)*(1.-smoothstep(.02,.05+.07*step(.965,a),R2))*step(0.,e)); }
 if(sunR.x>0.){ float k=1.-smoothstep(sunR.x-.0016,sunR.x+.0016,r); vec3 dc=mix(sk[3],rim,.75); if(moon>0.){ dc=mix(rim,rim*.82,dotT(p,smoothstep(.45,.75,fb(q*24.+5.)),tone)); } c=mix(c,dc,k); float rg=abs(r-sunR.x*1.16); c=mix(c,dc,.55*(1.-smoothstep(.001,.0035,rg))*step(.3,ns(vec2(atan(q.y,q.x)*3.,1.)))); }
 return c; }
void main(){ vec2 p=u*RS; vec2 wob=(vec2(ns(p*.021+bo*17.),ns(p*.021+40.+bo*17.))-.5)*2.6; vec2 uu=(p+wob)/RS;
 float dz=texture(tD,uu).r; vec4 A=texture(tA,uu),Nn=texture(tN,uu); vec4 w4=iVP*vec4(uu*2.-1.,dz*2.-1.,1.); vec3 P=w4.xyz/w4.w; vec3 dir=normalize(P-cP); float z=ld(dz); bool bg=dz>=.99999; vec3 c; vec3 sd0=vec3(.5); vec3 S=sky(p,dir); float K=floor(A.a*8.+.5); bool far5=K==5.; if(far5)K=4.; float litv=1.;
 if(bg) c=S; else { vec3 n=normalize(Nn.xyz*2.-1.); float nl=dot(n,L);
  vec4 sq=sVP*vec4(P+n*.03+L*.02,1.); vec3 sc=sq.xyz/sq.w*.5+.5; float sh=1.; if(shA>0.&&sc.x>0.&&sc.x<1.&&sc.y>0.&&sc.y<1.&&sc.z<1.){ sh=0.; for(int i=0;i<4;i++){ vec2 of=vec2(float(i%2)-.5,float(i/2)-.5)*1.3/1536.; sh+=step(sc.z-.0005,texture(tM,sc.xy+of).r)*.25; } sh=smoothstep(.3,.7,sh); }
  float l=nl*.5+.5; if(K==4.) l=l*.86+.07; l=min(l,mix(.2,1.,mix(1.,sh,shA)));
  float gl=0.; if(lK>0.){ vec3 q=lW-P; float dd=length(q); gl=lK*clamp(1.-dd/lRad,0.,1.)*(.45+.55*max(dot(n,q/dd),0.)); }
  float a0=.40,a1=.60; if(K==3.){a0=.25;a1=.5;} if(K==4.){a0=.34;a1=.66;} float tv=smoothstep(a0,a1,l); float hh=dotT(p,tv,tone); if(tv>=.99)hh=1.; litv=hh;
  vec3 sd=texture(tS,uu).rgb; sd0=sd; c=mix(sd,A.rgb,hh);
  if(K==4.){ float t2=smoothstep(.3,.02,l); c=mix(c,sd*.72,dotT(p,t2*.8,tone)); }
  if(K==1.){ float f2=pow(1.-abs(dot(n,-dir)),2.6); float r=smoothstep(.5,.62,f2*(.45+.75*max(nl,0.))*step(.5,sh+.6)); c=mix(c,mix(A.rgb,rim,.34),r); }
  if(K==2.) c=A.rgb;
  if(K==3.&&gStroke>0.){ float far=smoothstep(60.,8.,z); vec2 g=P.xz; float sk1=ns(vec2(g.x*.5+g.y*.13,g.y*5.5+sin(g.x*.35)*2.)); float gt=smoothstep(.5,.66,ns(g*.33+9.)); c=mix(c,sd,smoothstep(.70,.73,sk1)*gt*far*gStroke*.85); float ck=abs(ns(g*1.1)-.5)+.12*abs(ns(g*5.)-.5); c=mix(c,ink,(1.-smoothstep(.004,.012+.0006*z,ck))*smoothstep(.55,.62,ns(g*.21+30.))*far*gStroke*.8); float big=fb(g*.09+4.); c=mix(c,mix(c,sd,.55),dotT(p,smoothstep(.5,.7,big)*.7,tone)); }
  if(gl>0.&&K!=2.){ float g2=dotT(p,smoothstep(.02,.5,gl),tone); c=mix(c,mix(max(c,vec3(.0)),lG,K==1.?.14:.40),g2*.9); c=mix(c,mix(c,lG,K==1.?.12:.4),smoothstep(.62,.67,gl)); }
  float fg=floor(smoothstep(fog.x,fog.y,z)*5.+dotT(p,fract(smoothstep(fog.x,fog.y,z)*5.),tone))/5.; vec3 fc=mix(sk[1],sk[2],.5); c=mix(c,fc,far5?0.:fg*.9);
 }
 // ink
 float e1=0.,e2=0.,e3=0.; float wd=1.55; vec2 of[4]; of[0]=vec2(1,0);of[1]=vec2(-1,0);of[2]=vec2(0,1);of[3]=vec2(0,-1); float iz=1./z, sumz=0.,mxz=0.; vec3 n0=Nn.xyz; float nearK=K; float outw=0.;
 for(int i=0;i<4;i++){ vec2 q=uu+of[i]*wd/RS; float d=texture(tD,q).r; vec4 m=texture(tN,q); float zz=ld(d); sumz+=1./zz; if(abs(m.a-Nn.a)>.002||(d>=.99999)!=bg) e1+=1.; e2=max(e2,(bg||d>=.99999)?0.:length(m.xyz-n0)); if(zz<z*.985){ nearK=floor(texture(tA,q).a*8.+.5); outw=1.; } }
 float lap=abs(sumz-4.*iz)/max(iz,1e-5); float fz=(bg||far5)?1.:smoothstep(230.,40.,z); float pr=.62+.76*ns(p*.018+5.);
 e1=smoothstep(.4,1.6,e1)*step(.012,lap+ (nearK!=K?1.:0.)*.02); float eD=smoothstep(.035,.09,lap); float eN=smoothstep(.34,.62,e2*pr)*smoothstep(60.,14.,z);
 if(K==3.) eN*=.0; if(bg){ e1=step(.5,e1); }
 float E=max(max(e1,eD),eN)*fz; if(K==4.) E=max(e1*smoothstep(.002,.007,lap)*step(.36,ns(p*.02+8.)+.25*step(.02,lap)),max(eD,smoothstep(.42,.7,e2*pr)*step(.45,ns(p*.017+3.))*smoothstep(90.,20.,far5?20.:z)))*fz; bool dark=(K==1.); vec3 lc=ink;
 if(dark){ float side=dot(normalize(Nn.xyz*2.-1.),L); lc=mix(mix(A.rgb,rim,.36),rim,smoothstep(.05,.4,side)); E*=mix(.75,1.,max(e1,eD)); if(e1+eD<.3) E*=smoothstep(.45,.6,ns(p*.03+2.)); }
 if(K==4.&&nearK>=4.&&outw+(1.-min(e1,1.))>0.&&!bg) lc=mix(sd0*.62,ink,eD>.5&&e1>.5?.55:.0); if(K==2.) E*=.0; c=mix(c,lc,clamp(E,0.,1.));
 // Ali, may Allah be pleased with him: only light
 if(lK>0.){ vec2 a=lF.xy,b=lH.xy; vec2 ba=b-a; float Ln=length(ba); vec2 m=(a+b)*.5; vec2 ax=ba/Ln; vec2 q=p-m; q=vec2(dot(q,vec2(ax.y,-ax.x)),dot(q,ax)); float hgt=Ln*.60,wid=Ln*.225; float v=q.y/hgt; float ww=wid*(1.-.22*v)*(1.+.05*sin(v*7.-t*4.)); float an=atan(v,q.x/ww); float up=smoothstep(-.2,1.,v); float fl=(ns(vec2(q.x/wid*3.4,v*1.3-t*2.6))-.5)*.34*up+(ns(vec2(an*8.,t*4.))-.5)*.07; float rr=length(vec2(q.x/ww,v))-fl; float occ=bg?1.:smoothstep(lZ-.35,lZ-.1,z); float A0=atan(q.y,q.x);
  float ray=smoothstep(.50,.62,ns(vec2(A0*8.+20.,t*.5))); float far2=length(vec2(q.x/(wid*1.25),v)); float g=clamp(1.-(far2-1.)/(1.5+ray*2.2),0.,1.); c=mix(c,lG2,dotT(p,g*g*.62,tone*1.15)*occ*lK*.8); float g3=clamp(1.-(far2-1.)/(.5+ray*.6),0.,1.); c=mix(c,lG,dotT(p,g3*.95,tone)*occ*lK);
  float rg=abs(far2-1.62-.02*sin(t*2.)); c=mix(c,vec3(1.,.96,.8),(1.-smoothstep(.006,.014,rg))*step(.42,ns(vec2(A0*2.2+t*.25,3.)))*occ*lK*.9);
  c=mix(c,lG2,(1.-smoothstep(1.05,1.075,rr))*occ*lK); c=mix(c,lG,(1.-smoothstep(.98,1.,rr))*occ*lK); float in1=1.-smoothstep(.80,.825,rr); c=mix(c,vec3(1.,.975,.88),in1*occ*lK); float st2=smoothstep(.60,.66,ns(vec2(q.x/wid*7.,v*1.1-t*1.9)))*smoothstep(.25,.75,rr); c=mix(c,lG,st2*in1*occ*lK*.9); }
 // dust curtain
 if(dust>0.){ float f=fb(vec2(p.x*.0032+t*.25,p.y*.0032-t*.12))+dust*1.5-.95; float k=smoothstep(.0,.03,f-.25); vec3 dc=mix(dustC*.8,dustC,dotT(p,smoothstep(.3,.75,f),tone)); c=mix(c,dc,k); c=mix(c,ink,(1.-smoothstep(.0,.012,abs(f-.25)))*.8); }
 c*=mix(vec3(1.),tint,.999);
 if(sp.z>0.){ vec2 q=p-sp.xy; float an=atan(q.y,q.x); float rr=length(q)/1100.; float s1=ns(vec2(an*26.,floor(t*12.)*3.7)); float s2=ns(vec2(an*61.+9.,floor(t*12.)*5.1)); float k=smoothstep(.0,.02,(s1*.7+s2*.3)-(1.02-sp.z*.62*smoothstep(sp.w,sp.w+.55,rr))); c=mix(c,spC,k); }
 if(neg>0.){ float lum=dot(c,vec3(.3,.6,.1)); vec3 q=mix(negA,negB,smoothstep(.36,.4,lum)); c=mix(c,q,neg); }
 float gr=h(p+floor(t*12.)*.37)-.5; float fib=ns(p*vec2(.9,.07))-.5+ns(p*vec2(.07,.9))-.5; c+=gr*.022+fib*.022; vec2 v=u-.5; c*=1.-dot(v,v)*.34; c=mix(c,vec3(1.,.97,.88),flash); c*=1.-fade; o=vec4(c,1.); }`});
const fx=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,depthTest:false,depthWrite:false,uniforms:{s:{value:mid.texture}},vertexShader:FQ,fragmentShader:`precision highp float;in vec2 u;out vec4 o;uniform sampler2D s;const vec2 r=vec2(1./1080.,1./1920.);float l(vec3 c){return dot(c,vec3(.3,.59,.11));}
void main(){vec3 M=texture(s,u).rgb;float m=l(M),a=l(texture(s,u+vec2(-1,-1)*r).rgb),b=l(texture(s,u+vec2(1,-1)*r).rgb),c=l(texture(s,u+vec2(-1,1)*r).rgb),d=l(texture(s,u+vec2(1,1)*r).rgb);float lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));if(hi-lo<.06){o=vec4(M,1.);return;}vec2 D=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float q=max((a+b+c+d)*.03,.008);float k=1./(min(abs(D.x),abs(D.y))+q);D=clamp(D*k,-6.,6.)*r;vec3 A=.5*(texture(s,u+D*(1./3.-.5)).rgb+texture(s,u+D*(2./3.-.5)).rgb);vec3 B=A*.5+.25*(texture(s,u-D*.5).rgb+texture(s,u+D*.5).rgb);float lb=l(B);o=vec4((lb<lo||lb>hi)?A:B,1.);}`});
const tri=new THREE.BufferGeometry(); tri.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3)); const qs=new THREE.Scene(),qm=new THREE.Mesh(tri,comp); qm.frustumCulled=false; qs.add(qm); const qc=new THREE.Camera();
const lc=new THREE.OrthographicCamera(-1,1,1,-1,40,220); export const sun={dir:V3(.5,.8,.3).normalize(),c:V3(),r:14};
export const dot2=v=>{const q=v.clone().project(cam);return [(q.x*.5+.5)*W,(.5-q.y*.5)*H,q.z];};
export function draw(t){ cam.updateMatrixWorld(); scene.updateMatrixWorld();
 U.t.value=t; U.bo.value=Math.floor(t*10)%7; U.L.value.copy(sun.dir); U.cP.value.copy(cam.position); U.nf.value.set(cam.near,cam.far); U.iVP.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse).invert();
 if(U.shA.value>0){ lc.left=-sun.r;lc.right=sun.r;lc.top=sun.r;lc.bottom=-sun.r; lc.position.copy(sun.c).addScaledVector(sun.dir,120); lc.up.set(0,1,.01); lc.lookAt(sun.c); lc.updateProjectionMatrix(); lc.updateMatrixWorld(); U.sVP.value.multiplyMatrices(lc.projectionMatrix,lc.matrixWorldInverse); const hid=[]; scene.traverseVisible(o=>{if(o.isMesh&&o.userData.ns&&o.visible)hid.push(o)}); hid.forEach(o=>o.visible=false); R.setRenderTarget(sm); R.clear(); R.render(scene,lc); hid.forEach(o=>o.visible=true); }
 R.setRenderTarget(gb); R.setClearColor(0,0); R.clear(); R.render(scene,cam); qm.material=comp; R.setRenderTarget(mid); R.render(qs,qc); qm.material=fx; R.setRenderTarget(null); R.render(qs,qc); }
/* ---------- rigs ---------- */
const B=(s,T)=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return new T(a.buffer);};
const geoC={}; export function geo(c,m){ const k=c+m; if(geoC[k])return geoC[k]; const d=MODELS[c][m],q=B(d.v,Int16Array),v=new Float32Array(q.length); for(let i=0;i<q.length;i++)v[i]=q[i]/20000+d.c[i%3]; const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(v,3)); g.setAttribute('normal',new THREE.BufferAttribute(B(d.n,Int8Array),3,true)); g.setAttribute('skinIndex',new THREE.BufferAttribute(B(d.si,Uint8Array),4)); g.setAttribute('skinWeight',new THREE.BufferAttribute(B(d.sw,Uint8Array),4,true)); g.setIndex(new THREE.BufferAttribute(B(d.i,Uint32Array),1)); return geoC[k]=g; }
export function rig(kind,model,mats){ const S=SKEL[kind],bs=S.j.map(()=>new THREE.Bone()); S.p.forEach((p,i)=>{const a=S.j[i],b=p<0?[0,0,0]:S.j[p]; bs[i].position.set(a[0]-b[0],a[1]-b[1],a[2]-b[2]); bs[i].userData.p=bs[i].position.clone(); if(p>=0)bs[p].add(bs[i]);}); const g=new THREE.Group(); g.add(bs[0]); g.updateMatrixWorld(true); const sk=new THREE.Skeleton(bs); const ms={}; for(const m in MODELS[model]){ if(!mats[m])continue; const s=new THREE.SkinnedMesh(geo(model,m),mats[m]); s.frustumCulled=false; g.add(s); s.bind(sk,new THREE.Matrix4()); ms[m]=s; } g.visible=false; scene.add(g); return {g,b:bs,m:ms,reset(){bs.forEach(b=>{b.rotation.set(0,0,0);b.position.copy(b.userData.p);});}}; }
export function bake(r){ // freeze a pose into plain geometry, for instancing
 r.g.updateMatrixWorld(true); r.b.forEach(b=>b.updateMatrixWorld(true)); return Object.entries(r.m).map(([k,s])=>{ s.skeleton.update(); const p=s.geometry.attributes.position,o=new Float32Array(p.count*3),v=V3(); for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);s.applyBoneTransform(i,v);v.toArray(o,i*3);} const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(o,3)); g.setIndex(s.geometry.index); g.computeVertexNormals(); return [k,g]; }); }
export const smRead=()=>{const a=new Uint8Array(SS*SS*4);R.readRenderTargetPixels(sm,0,0,SS,SS,a);const b=[];for(let y=SS-1;y>=0;y-=4)for(let x=0;x<SS;x+=4)b.push(a[(y*SS+x)*4]);return b;};
