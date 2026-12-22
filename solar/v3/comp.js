/* Type + graphic layer over the rendered frames. One text system: the voice, set large. */
const W=1080,H=1920,INK='#1d1a17',PAPER='#f1ebe0',CREAM='#f6efe2',YEL='#FCCD5A',RUST='#A8412A',M=84;
const c=document.getElementById('c'),x=c.getContext('2d');let T,TR,IMG={},SC,FPS;
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),pr=(t,a,b)=>cl((t-a)/(b-a)),eo=v=>1-Math.pow(1-cl(v),4),eio=v=>(v=cl(v),v<.5?8*v**4:1-(-2*v+2)**4/2),lerp=(a,b,k)=>a+(b-a)*k;
const w=(i,j)=>T.seg[i].w[j];
const F=(s,wt=700,f='AR')=>`${wt} ${s}px ${f},AR`;
let EXIT=0;function word(s,px,y,size,col,k,al='right',f='AR',wt=700){ // rises out of a mask
  if(k<=0||EXIT>=1)return;x.save();x.beginPath();x.rect(0,y-size*1.12,W,size*1.72);x.clip();x.font=F(size,wt,f);x.textAlign=al;x.textBaseline='alphabetic';x.direction=f=='AR'?'rtl':'ltr';x.fillStyle=col;x.fillText(s,px,y+(1-eo(k))*size*1.65-EXIT**2*size*1.75);x.restore();
}
function mw(s,size,f='AR',wt=700){x.font=F(size,wt,f);x.direction=f=='AR'?'rtl':'ltr';return x.measureText(s).width}
/* lines: [[ [text, wordIndex, color?], ...], ...] */
function block(t,seg,lines,{y=410,size=128,col=INK,lh=1.24,out=1e9,d=.42}={}){
  const o=pr(t,out-.24,out);if(o>=1)return;x.save();EXIT=o;
  const fit=Math.min(1,...lines.map(l=>(W-2*M)/l.reduce((a,q)=>a+mw(q[0]+' ',size),0)));size*=fit;
  lines.forEach((l,r)=>{let px=W-M;for(const[s,j,cc]of l){const a=(typeof j=='number'&&Number.isInteger(j)?w(seg,j):j)-.1;word(s,px,y+r*size*lh,size,cc||col,pr(t,a,a+d));px-=mw(s,size)+size*.26}});EXIT=0;x.restore();
}
const mix=(a,b,k)=>`rgb(${a.map((v,i)=>Math.round(lerp(v,b[i],k)))})`;
function hair(y,k,col=INK,a=.25){x.save();x.globalAlpha=a;x.fillStyle=col;const L=(W-2*M)*eo(k);x.fillRect(W-M-L,y,L,2);x.restore()}
function brand(col,a=1){x.save();x.globalAlpha=a;const s=74;x.drawImage(IMG.logo,M,176,s,s*1170/1186);x.font=F(33);x.textAlign='left';x.direction='rtl';x.fillStyle=col;x.textBaseline='middle';x.fillText('البيت السعيد',M+s+16,214);x.restore()}
function logoBuild(t,t0,cx,cy,S){ // parts of the real logo assemble
  const s=S/1186,hh=S*1170/1186,X=cx-S/2,Y=cy-hh/2,cyD=Y+592*s,k=eo(pr(t,t0,t0+.7));
  x.save();x.translate(cx,cyD);x.scale(k,k);const ro=pr(t,t0+.42,t0+.6);if(ro<1){x.fillStyle=YEL;x.beginPath();x.arc((591.0-593)*s,(593.5-592)*s,417.5*s,0,7);x.globalAlpha=1-ro;x.fill()}x.globalAlpha=ro;x.drawImage(IMG.disc,X-cx,Y-cyD,S,hh);x.restore();
  const r=eo(pr(t,t0+.22,t0+.95));if(r>0){x.save();x.globalAlpha=cl(r*2);x.drawImage(IMG.roof,X,Y-(1-r)*S*.34,S,hh);x.restore()}
  const a=eio(pr(t,t0+.35,t0+1.15));if(a>0){x.save();x.beginPath();x.moveTo(cx,cyD);x.arc(cx,cyD,S,Math.PI*1.03,Math.PI*1.03-a*Math.PI*1.06,true);x.closePath();x.clip();x.drawImage(IMG.arc,X,Y,S,hh);x.restore()}
  const m=pr(t,t0+.6,t0+1.25);if(m>0){x.save();x.beginPath();const top=Y+355*s,h=485*s*eo(m);x.rect(X,top+485*s-h,S,h);x.clip();x.drawImage(IMG.mark,X,Y,S,hh);x.restore()}
}
const shade=(y0,y1,col,a0)=>{const g=x.createLinearGradient(0,y0,0,y1);g.addColorStop(0,`rgba(${col},${a0})`);g.addColorStop(1,`rgba(${col},0)`);x.fillStyle=g;x.fillRect(0,Math.min(y0,y1),W,Math.abs(y1-y0))};
const tr=(n,t)=>{const a=TR[n];const f=cl(t*FPS-a.f0,0,a.p.length-1),i=Math.floor(f),q=a.p[Math.min(i+1,a.p.length-1)];return a.p[i].map((p,k)=>[lerp(p[0],q[k][0],f-i)*W,lerp(p[1],q[k][1],f-i)*H])};
const LOGOT=()=>w(1,4)-.22;
function overlay(t){
  const s=SC.findIndex((_,i)=>t<SC[i+1]);
  if(s==0){const m=w(0,4)-.1;if(t>=m)shade(0,900,'16,14,17',.75);brand(CREAM,.9);
    if(t<m)block(t,0,[[['تعبت',0],['من',1]],[['انقطاع',2]],[['الكهرباء؟',3]]],{col:CREAM,size:150,out:m});
    else{block(t,0,[[['ومن',4],['فواتير',5]],[['المولّدة',6]],[['كل',7],['شهر؟',8]]],{col:CREAM,size:150})}}
  if(s==1){const L=LOGOT();if(t<L+.5){brand(INK,1-pr(t,L-.3,L));block(t,1,[[['الحل',0],['صار',1]],[['قريب',2],['منك',3]]],{size:160,out:L+.1})}
    if(t>=L){const[d]=tr('sunrise',t),k=eio(pr(t,L,L+.55));x.fillStyle='#f9bf3a';x.beginPath();x.arc(d[0],d[1],lerp(330,2100,k),0,7);if(k>0)x.fill();
      const q=eio(pr(t,L+.42,L+1.0));if(q>0){x.fillStyle=PAPER;x.fillRect(0,H*(1-q),W,H)}
      if(q>0){logoBuild(t,L+.75,W/2,760,560);const b=w(1,6)-.1;x.save();x.textAlign='center';
        word('البيت السعيد',W/2,1230,150,INK,pr(t,b,b+.5),'center');word('للطاقة الشمسية',W/2,1345,66,RUST,pr(t,w(1,8)-.1,w(1,8)+.35),'center','AR',500);x.restore()}}}
  if(s==2){brand(INK);const g=w(2,5)-.3;
    block(t,2,[[['نصمّم',0],['ونركّب',1]],[['منظومتك',2]],[['حسب',3],['احتياجك',4]]],{size:140,out:g});
    const it=[['البيوت',5],['المحلّات',6],['المشاريع',7]];it.forEach(([n,j],i)=>{const a=w(2,j)-.12,nx=i<2?w(2,it[i+1][1])-.12:1e9;if(t>a-.01){word(n,W-M,430+i*170,150,mix([29,26,23],[203,197,186],pr(t,nx,nx+.3)),pr(t,a,a+.42))}})}
  if(s==3){shade(0,980,'8,9,13',.8);shade(H,900,'8,9,13',.85);{const k=.46*pr(t,w(3,4)-.5,w(3,4)+.1);x.fillStyle=`rgba(8,9,13,${k})`;x.fillRect(0,0,W,H)}brand(CREAM,.9);block(t,3,[[['نشتغل',0],['مع',1]],[['أفضل',2],['الماركات',3]]],{col:CREAM,size:138});
    [['JINKO','جينكو',4],['FELICITY','فلستي',5],['GROWATT','كروات',6],['DEYE','ديا',7]].forEach(([e,a,j],i)=>{const t0=w(3,j)-.12,y=860+i*148,k=pr(t,t0,t0+.45);hair(y-112,k,CREAM,.4);word(e,M,y,96,CREAM,k,'left','LT',600);word(a,W-M,y-4,52,YEL,k,'right','AR',500)});
    const t8=w(3,8)-.12,k=pr(t,t8,t8+.45);hair(860+4*148-112,k,CREAM,.4);word('وكل الماركات المعروفة',W-M,860+4*148-22,60,CREAM,k,'right','AR',500)}
  if(s==4){brand(INK);block(t,4,[[['ضمان',0],['حقيقي',1]]],{size:176,y:440});block(t,4,[[['وصيانة',2],['مستمرة',3],['بعد',4],['التركيب',5]]],{size:78,y:562,col:RUST})}
  if(s==5){brand(INK);block(t,5,[[['والدفع',0]],[['على',1],['راحتك',2]]],{size:150,out:w(5,3)-.12});block(t,5,[[['كاش',3]],[['أو',4],['بالأقساط',5]]],{size:176})}
  if(s==6){brand(INK);const g=w(6,4)-.12;block(t,6,[[['مقرّنا',0],['في',1]],[['صلاح',2],['الدين',3]]],{size:140,out:g});block(t,6,[[['وفروعنا',4],['في',5]]],{size:140});
    const P=tr('branches',t);['الضلوعية','سامرّاء','المعتصم','الإسحاقي'].forEach((n,i)=>{const a=w(6,6+i)-.05;word(n,P[i][0],P[i][1]+70,66,INK,pr(t,a,a+.42),'center')})}
  if(s==7){brand(INK);block(t,7,[[['ونركّب',0],['لكم',1]],[['في',2],['كل',3],['محافظات',4]],[['العراق',5,RUST]]],{size:140})}
  if(s==8||(s==7&&t>SC[8]-.35)){const u=eio(pr(t,SC[8]-.35,SC[8]+.2));x.fillStyle='#fcc74a';x.fillRect(0,H*(1-u),W,H);if(s==8){brand(INK,pr(t,SC[8]+.1,SC[8]+.4));
      block(t,8,[[['اتصل',0],['بنا',1],['الآن',2]]],{size:120,y:440});
      const G=['0773','590','6888'];let j=5,S=400;x.font=F(S,700,'LT');x.direction='ltr';x.textAlign='left';const dw=x.measureText('0').width;
      G.forEach((g,r)=>[...g].forEach((ch,i)=>{const a=w(8,j++)-.1;word(ch,M-14+i*dw,870+r*345,S,r==1?RUST:INK,pr(t,a,a+.4),'left','LT',700)}))}}
  if(s==9){const t0=SC[9],[d]=tr('finale',t),k=eio(pr(t,t0,t0+.7));if(k<1){x.fillStyle='#f9c341';x.globalAlpha=1-pr(k,.82,1);x.beginPath();x.arc(d[0],d[1],lerp(2100,300,k),0,7);x.fill();x.globalAlpha=1}
    x.save();x.globalAlpha=pr(t,t0+.45,t0+.9);x.drawImage(IMG.logo,W/2-68,176,136,136*1170/1186);x.restore();
    const cc=(s,y,z,col,j,wt=700)=>word(s,W/2,y,z,col,pr(t,j-.1,j+.35),'center','AR',wt);cc('البيت السعيد',428,132,INK,w(9,0));
    cc('خلّي بيتك سعيد، بطاقة الشمس',520,60,RUST,w(9,2),500);
    const n=w(9,5)+.2,q=pr(t,n,n+.5);hair(1512,q);word('07735906888',W/2,1610,104,INK,q,'center','LT',700);word('الضلوعية  ·  سامرّاء  ·  المعتصم  ·  الإسحاقي',W/2,1688,38,INK,pr(t,n+.25,n+.75),'center','AR',500)}
}
const load=u=>new Promise((r,e)=>{const i=new Image;i.onload=()=>r(i);i.onerror=()=>e(u);i.src=u});
window.init=async()=>{T=await(await fetch('timing.json')).json();TR=await(await fetch('track.json')).json();SC=T.scenes;FPS=T.fps;for(const n of['disc','roof','arc','mark'])IMG[n]=await load(`tex/logo_${n}.png`);IMG.logo=await load('../logo.png');
  await Promise.all(['700 50px AR','500 50px AR'].map(f=>document.fonts.load(f,'ابجد')).concat(['600 50px LT','700 50px LT'].map(f=>document.fonts.load(f,'0A'))));x.imageSmoothingQuality='high';return T};
window.frame=async(n,src)=>{x.globalAlpha=1;let im=null;try{if(src)im=await load(src)}catch(e){}if(im){x.filter='saturate(.9)';x.drawImage(im,0,0,W,H);x.filter='none'}else{x.fillStyle=n/FPS>=SC[8]&&n/FPS<SC[9]?'#fcc74a':PAPER;x.fillRect(0,0,W,H)}overlay(n/FPS);return c.toDataURL('image/jpeg',.95)};
