/* captions: [start,end,[[word,time,style]..]..,english]  style 1 gold, 2 gold and swaying */
const T=[
[0,2.0,[[['انظُر',-1,0],['حولَك',-1,1]]],['LOOK AROUND YOU']],
[2.1,3.92,[[['لِتَرى',2.1,0]],[['عَجَبَ',2.45,1],['العُجاب',2.75,1]]],['and see a wonder of wonders']],
[4.25,6.98,[[['كم',4.25,0],['رأينا',4.42,0]],[['رؤوسًا',5.5,0],['تهتزّ',5.95,2]]],['How many heads have we seen shaking']],
[7.35,9.08,[[['على',7.35,0],['أصواتِ',7.52,0]],[['المزامير',7.95,1]]],['to the sound of the pipes?']],
[9.45,11.16,[[['كم',9.45,0],['رأينا',9.6,0]],[['أجسادًا',9.92,1]]],['How many bodies have we seen']],
[11.38,13.45,[[['تهتزّ',11.38,2],['على',11.82,0]],[['نغماتِ',12.04,0],['الألحان',12.6,1]]],['swaying to the melodies?']],
[13.8,16.4,[[['الرجالُ',13.8,0]],[['يتمايلون',15.2,2]]],['Men, swaying.']],
[16.78,19.22,[[['نلومُ',16.78,0],['النساء',17.18,0]],[['إن',17.82,0],['تمايلن',18.05,1]]],['We blame women if they sway']],
[19.68,99,[[['فكيفَ',19.68,0],['إذا',20.08,0]],[['تمايلَ',20.34,2],['الرجال؟',20.78,1]]],['So what when it is the men?']]];
const cl=v=>Math.max(0,Math.min(1,v)),W=1080;
export const fonts=Promise.all([document.fonts.load('700 100px K','رجال'),document.fonts.load('50px Br','abc')]);
export function words(x,t){ for(const [a,b,L,E] of T){ if(t<a-.001||t>b+.14)continue; const out=cl((t-b)/.14),S=146,LH=172; let y=L.length>1?285:350; x.save();x.globalAlpha=1-out;x.translate(0,-30*out);x.lineJoin='round';x.textBaseline='alphabetic';
 for(const l of L){ x.font=`700 ${S}px K`;x.direction='rtl';x.letterSpacing='0px';x.wordSpacing='0px';x.textAlign='center';const sp=36,w=l.map(q=>x.measureText(q[0]).width);let X=W/2+(w.reduce((p,q)=>p+q,0)+sp*(l.length-1))/2; l.forEach(([s,ts,m],i)=>{const cx=X-w[i]/2;X-=w[i]+sp;const u=t-ts;if(u<0)return;const k=cl(u/.09),g=1-Math.exp(-u*13)*Math.cos(u*22);x.save();x.globalAlpha*=k;x.translate(cx,y);let r=(1-g)*.12;if(m==2)r+=.11*Math.min(1,u*2.2)*Math.sin(u*2*Math.PI*1.2);x.rotate(r);x.scale(1+.25*(1-g),1+.25*(1-g)); x.strokeStyle='#120E14';x.lineWidth=30;x.strokeText(s,7,9);x.lineWidth=24;x.strokeText(s,0,0);x.fillStyle=m?'#FFC046':'#FFF8E8';x.fillText(s,0,0);x.restore();});y+=LH; }
 y+=-LH+100;x.direction='ltr';x.letterSpacing='1px';x.wordSpacing='9px';x.font=`${E[0]===E[0].toUpperCase()?56:54}px Br`;x.textAlign='center';x.globalAlpha*=a?cl((t-a-.1)/.2):1;for(const e of E){const ww=x.measureText(e).width;if(ww>900)x.font=`${Math.floor(54*900/ww)}px Br`;x.strokeStyle='#120E14';x.lineWidth=15;x.strokeText(e,W/2,y);x.fillStyle='#FFF8E8';x.fillText(e,W/2,y);y+=62;}x.restore(); } }
