// embroidered people: folk-tapestry robes with tatreez bands, no facial features
const SK=['#C98A5E','#A9683F','#D9A074'];
function diam(x0,x1,y,h,a,b,n){const w=(x1-x0)/n;for(let i=0;i<n;i++){const X=x0+w*(i+.5);fill([[X,y-h/2],[X+w*.46,y],[X,y+h/2],[X-w*.46,y]],i%2?b:a,0,{flat:1,sp:4.2,satin:1})}}
// front (or back) standing person, feet at 0,0 ; about 600 tall
function person(o){const {robe='#F5E9D0',cloak,trim='#F2A922',band='#8E1F35',head='turban',hc='#F5E9D0',skin=0,beard='#2A1A16',back=0,walk=0,wa=0,L=[.12,.05],Rr=[.12,.05],lean=0,tilt=0,hem=0}=o,sk=SK[skin],W=o.w||1;
 const f=sin(walk)*wa;for(const s of[-1,1])fill(ell(s*36*W,-8-Math.max(0,s*f)*26,26,14),'#4A2A1C',0,{sp:5});
 g.save();g.translate(0,-Math.abs(cos(walk))*8*wa);g.rotate(lean);
 const hw=118*W,sw=f*9,arm=(s,[a,b],bk)=>{const x=s*62*W,y=-436,ux=x+s*sin(a)*118,uy=y+cos(a)*118,q=a+b,hx=ux+s*sin(q)*112,hy=uy+cos(q)*112;fill(ell(hx+s*sin(q)*36,hy+cos(q)*36,23,17,PI/2-s*q),sk,q,{sp:4.6,satin:1});const c=cloak&&!o.sleeve?cloak:robe;fill(cap(ux,uy,hx,hy,33,30),c,Math.atan2(hy-uy,hx-ux)+PI/2,{satin:1});fill(cap(x,y,ux,uy,42,33),c,Math.atan2(uy-y,ux-x)+PI/2,{satin:1});{const cx=hx+s*sin(q)*16,cy=hy+cos(q)*16,nx=cos(q)*29,ny=-s*sin(q)*29;line([[cx-nx,cy-ny],[cx+nx,cy+ny]],trim,9)};return[hx+s*sin(q)*42,hy+cos(q)*42]};
 let hl,hr;const up=a=>a[0]>1.2;if(!o.front){if(!up(L))0;}
 const body=sm([[-34,-482],[34,-482],[84*W,-462],[88*W,-380],[80*W,-250],[hw+sw,-26],[hw-6+sw,-14],[-hw+6+sw,-14],[-hw+sw,-26],[-80*W,-250],[-88*W,-380],[-84*W,-462]],2);
 const drawArms=()=>{if(o.noarms)return;hl=arm(-1,L);hr=arm(1,Rr)};if(!o.front)drawArms();
 fill(body,robe,PI/2);diam(-hw*.93+sw,hw*.93+sw,-48,44,band,trim,8);line([[-hw*.95+sw,-78],[hw*.95+sw,-78]],trim,6);
 if(cloak){for(const s of[-1,1]){fill(sm([[s*30,-484],[s*86*W,-464],[s*98*W,-300],[s*(hw+20)+sw,-20],[s*62*W+sw,-14],[s*40*W,-250]],2),cloak,PI/2+s*.10);line([[s*33,-470],[s*42*W,-250],[s*63*W+sw,-20]],trim,8)}if(back)fill(sm([[-34,-484],[34,-484],[88*W,-462],[100*W,-300],[hw+20+sw,-18],[-hw-20+sw,-18],[-100*W,-300],[-88*W,-462]],2),cloak,PI/2),line([[-hw-8+sw,-46],[hw+8+sw,-46]],trim,9)}
 else if(head!='hijab'){if(!back){fill(rect(-13,-472,26,120),band,0,{sp:4.4,flat:1});line([[-15,-470],[-15,-352],[15,-352],[15,-470]],trim,4)}fill(rect(-84*W,-288,168*W,28,8),band,.06,{sp:5,flat:1})}
 if(o.front)drawArms();
 g.save();g.translate(0,-486);g.rotate(tilt);hat(head,hc,sk,beard,back,trim);g.restore();g.restore();return[hl,hr]}
function hat(head,hc,sk,beard,back,trim){if(head=='hijab'){fill(sm([[-64,30],[-58,-60],[-30,-118],[30,-118],[58,-60],[64,30],[40,62],[-40,62]],3),hc,PI/2);if(!back){fill(ell(0,-52,33,43),sk,0,{sp:4.8,flat:1});line(ell(0,-52,37,47,0,24),trim,4)}return}
 fill(rect(-19,-20,38,34,8),sk,0,{sp:4.8,flat:1});if(head=='ghutra'){fill(sm([[-60,20],[-54,-70],[-34,-112],[34,-112],[54,-70],[60,20],[30,46],[-30,46]],2),hc,PI/2);if(!back){fill(ell(0,-54,35,46),sk,0,{sp:4.8,flat:1});if(beard)fill(sm([[-34,-50],[34,-50],[30,-14],[0,8],[-30,-14]],2),beard,PI/2,{sp:4.4,flat:1})}for(const y of[-86,-97])line(curve([-46,y],[46,y],[0,-10],8),'#1C1420',8);return}
 fill(ell(0,-54,38,48),back?beard||'#2A1A16':sk,0,{sp:4.8});if(!back&&beard)fill(sm([[-38,-56],[-26,-38],[26,-38],[38,-56],[33,-14],[0,12],[-33,-14]],2),beard,PI/2,{sp:4.4,flat:1});
 if(head=='turban'){fill(ell(0,-98,54,26,.06),hc,.12,{sp:6});fill(ell(-4,-110,44,22,-.25),hc,-.35,{sp:6,flat:1});fill(ell(10,-120,28,15,.4),hc,.4,{sp:6,flat:1});fill(ell(0,-96,9,9),trim,0,{sp:4,flat:1})}
 if(head=='kufi'){fill(sm([[-42,-70],[-38,-114],[-20,-124],[20,-124],[38,-114],[42,-70]],2),hc,PI/2,{sp:5.4});line([[-39,-76],[39,-76]],trim,7)}}
// profile, facing right, kneeling u=0 ... prostrating u=1 ; ground y=0
function kneel(o){const {robe='#F5E9D0',trim='#F2A922',band='#8E1F35',hc='#F5E9D0',skin=0,beard='#2A1A16',head='turban',u=0,arms='dua',nod=.1}=o,sk=SK[skin],hip=[lerp(-46,26,u),lerp(-74,-178,u)],th=lerp(.10,1.93,u),T=[sin(th),-cos(th)],sh=[hip[0]+T[0]*196,hip[1]+T[1]*196],kn=[lerp(108,96,u),-36],toe=[-116,-18];
 fill(ell(-128,-14,24,13),sk,0,{sp:4.8});fill(cap(toe[0],toe[1]-12,kn[0],kn[1]+4,26,36),robe,PI/2,{});fill(cap(hip[0],hip[1],kn[0],kn[1],62,40),robe,.5,{});line([[toe[0]-8,-8],[kn[0]+20,-6]],trim,7);
 const nk=[sh[0]+T[0]*34,sh[1]+T[1]*34];
 // far arm then torso
 const A=(dx,dy)=>{const e=arms=='read'?[92,34]:[78,42],h=arms=='read'?[150,6]:[138,-48],el=[sh[0]+lerp(e[0],52,u)+dx,sh[1]+lerp(e[1],44,u)+dy],hd=[sh[0]+lerp(h[0],84,u)+dx,lerp(sh[1]+h[1]+dy,-14,u)];const s0=[sh[0]+dx*.3,sh[1]+18*(1-u)];fill(ell(hd[0]+8,hd[1]-6*(1-u),17,lerp(22,10,u)),sk,.4,{sp:4.4,satin:1});fill(cap(...el,...hd,28,25),robe,Math.atan2(hd[1]-el[1],hd[0]-el[0])+PI/2,{satin:1});fill(cap(...s0,...el,36,29),robe,Math.atan2(el[1]-s0[1],el[0]-s0[0])+PI/2,{satin:1});line([[hd[0]-13,hd[1]-20],[hd[0]-7,hd[1]+20]],trim,7)};
 A(16,-8);fill(cap(...hip,...sh,66,50),robe,th,{});fill(cap(hip[0]+T[0]*36-T[1]*-58,hip[1]+T[1]*36+T[0]*-58,hip[0]+T[0]*36+T[1]*-58,hip[1]+T[1]*36-T[0]*-58,12,12),band,th,{sp:5,flat:1});
 g.save();g.translate(...nk);g.rotate(th*.96+lerp(nod,.42,u));fill(rect(-20,-20,36,40,8),sk,0,{sp:4.8,flat:1});fill(sm([[-34,-66],[-20,-96],[22,-96],[38,-70],[42,-50],[34,-22],[4,-8],[-30,-24]],2),sk,0,{sp:4.8});if(beard&&head!='hijab')fill(sm([[-6,-58],[8,-40],[38,-40],[42,-18],[22,6],[-4,-10],[-14,-34]],2),beard,PI/2,{sp:4.4,flat:1});
 if(head=='turban'){fill(ell(-2,-92,52,27,-.12),hc,-.2,{});fill(ell(-10,-106,40,20,.2),hc,.3,{flat:1});fill(sm([[-46,-90],[-28,-84],[-34,-6],[-56,-4]],2),hc,PI/2,{flat:1})}else if(head=='kufi'){fill(sm([[-40,-66],[-36,-108],[-14,-118],[18,-116],[34,-104],[38,-74]],2),hc,PI/2,{sp:5.4});line([[-38,-72],[37,-78]],trim,7)}else fill([sm([[-60,40],[-50,-70],[-24,-116],[20,-114],[44,-84],[34,-70],[10,-60],[6,-26],[24,-6],[30,40]],2)],hc,PI/2,{});
 g.restore();A(0,0)}
