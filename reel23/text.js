/* lettering: paper captions for the narrator, a black burst for Amr, a gold-edged balloon for Ali, ribbons for verse */
const {sin,cos,PI,abs,max,min,floor}=Math; const cl=(x,a=0,b=1)=>max(a,min(b,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),eo=k=>1-(1-k)**3; const rnd=i=>{const x=sin(i*91.7+47.3)*43758.5453;return x-floor(x);};
const N='n',A='a',L='l',P='p',Q='q'; // narrator / Amr says / Ali says / Amr verse / Ali verse
export const T=[
[0,1.62,N,'خرج *عمرو بن عبد ودّ* فنادى','Amr ibn Abd Wudd came out and called:',{}],[1.62,2.72,A,'مَن *يُبارِز؟*','WHO WILL FIGHT ME?',{fs:170,tail:[.42,1]}],
[2.78,4.62,N,'فقام *عليٌّ* رضي الله عنه','Ali, may Allah be pleased with him, stood up,'],[4.68,6.2,N,'وهو *مُقنَّعٌ في الحديد*','clad in iron,'],
[6.24,8.12,L,'أنا لها *يا نبيَّ الله*','I am for him, O Prophet of Allah!',{fs:122}],
[8.18,10.66,N,'فقال ﷺ: «إنّه عمرو، *اجلِس*»','The Prophet ﷺ said: “It is Amr. Sit down.”'],
[10.74,13.12,A,'ألا *رجل؟*','IS THERE NO MAN?',{fs:160,y:235,pre:['ونادى عمرو:','Amr called again:']}],
[13.18,14.96,N,'وهو *يؤنِّبُهم* ويقول','He taunted them, saying:'],
[15.02,17.28,A,'أين *جنّتُكم* التي تزعمون','WHERE IS THIS PARADISE YOU CLAIM',{fs:124}],[17.34,19.98,A,'أنّه مَن قُتِلَ منكم *دخلَها؟*','THE SLAIN AMONG YOU WILL ENTER?',{fs:118}],
[20.02,22.32,A,'أفلا تُبرِزون *إليَّ رجلًا؟*','WILL YOU NOT SEND ME ONE MAN?',{fs:122}],
[22.44,23.62,N,'فقام *عليٌّ* فقال','Ali stood up and said:'],[23.66,25.46,L,'أنا *يا رسولَ الله*','I will, O Messenger of Allah!',{fs:130}],
[25.54,26.84,N,'فقال ﷺ: *«اجلِس»*','He ﷺ said: “Sit down.”'],[26.88,29.1,N,'ثمّ نادى *الثالثة* فقال','Then he called a third time:'],
[29.18,31.72,P,'ولقد *بَحِحتُ* من النداءِ بجمعِكم','I have grown hoarse from calling to you all:',{fs:108}],[31.78,33.02,P,'هل من *مُبارِز؟*','“Will anyone fight me?”',{fs:140}],
[33.1,35.42,P,'ووقفتُ إذ *جَبُنَ المُشجَّعُ*','I stood firm when the brave lost heart,'],[35.48,37.45,P,'مَوقفَ *القِرنِ المُناجِز*','like a champion ready for the duel.'],
[37.72,40.45,P,'ولذاك إنّي لم أزَل *متسرِّعًا*','And so I have always raced ahead'],[40.5,41.98,P,'قبلَ *الهَزاهِز*','before the battle shakes.',{fs:140}],
[42.08,44.36,P,'إنّ *الشجاعةَ* في الفتى','Courage in a young man,'],[44.42,46.18,P,'*والجودَ* من خيرِ الغرائز','and generosity, are the best of traits.'],
[46.24,47.96,N,'فقام *عليٌّ* رضي الله عنه فقال','Ali stood up and said:'],[48.0,49.22,L,'يا رسولَ الله، *أنا*','O Messenger of Allah, I will!',{fs:130}],
[49.28,51.06,N,'فقال ﷺ: *«إنّه عمرو»*','He ﷺ said: “It is Amr.”'],[51.1,52.6,L,'*وإن كان عَمرًا*','EVEN IF IT IS AMR.',{fs:158}],
[52.66,55.6,N,'فأذِنَ له *رسولُ الله* ﷺ','So the Messenger of Allah ﷺ gave him leave.'],[55.72,58.84,N,'فمشى إليه *حتّى أتاه* وهو يقول','He walked until he reached him, saying:'],
[58.9,61.2,Q,'لا تَعجَلَنَّ *فقد أتاك*','Do not rush, for there has come to you'],[61.24,63.18,Q,'مُجيبُ صوتِك *غيرُ عاجز*','one who answers your call, and is not weak:'],
[63.28,64.96,Q,'ذو *نيّةٍ وبصيرة*','a man of resolve and insight,',{fs:134}],[65.0,67.94,Q,'والصدقُ *مَنجى كلِّ فائز*','and truth is what saves all who win.'],
[68.06,69.52,Q,'إنّي *لأرجو أن أُقيم*','I hope to raise over you'],[69.56,71.9,Q,'عليكَ *نائحةَ الجنائز*','the wailing of funerals,'],
[71.98,73.36,Q,'من *ضربةٍ نَجلاء*','from one great blow',{fs:140}],[73.4,75.58,Q,'يبقى *ذِكرُها* عند الهَزاهِز','remembered whenever battles shake.'],
[75.68,76.92,N,'فقال له *عمرو*','Amr said to him:'],[76.94,78.26,A,'مَن *أنت؟*','WHO ARE YOU?',{fs:180,tail:[.75,1]}],
[78.34,79.0,L,'أنا *عليّ*','I am Ali.',{fs:180}],[79.06,80.46,A,'ابنُ *عبدِ مناف؟*','SON OF ABD MANAF?',{fs:140}],[80.56,82.78,L,'عليُّ *بنُ أبي طالب*','Ali, son of Abu Talib.',{fs:134}],
[82.88,85.16,A,'غيرُك *يا ابنَ أخي*','SOMEONE ELSE, MY NEPHEW.',{fs:124}],[85.2,86.72,A,'ومِن أعمامِك مَن هو *أسَنُّ منك*','YOU HAVE UNCLES OLDER THAN YOU.',{fs:112}],[86.78,89.3,A,'فإنّي *أكرهُ أن أُهريقَ دمَك*','I WOULD HATE TO SHED YOUR BLOOD.',{fs:112}],
[89.4,91.86,N,'فقال *عليٌّ* رضي الله عنه','Ali, may Allah be pleased with him, said:'],[91.92,95.1,L,'ولكنّي *واللهِ أشتهي* أن أُهريقَ دمَك','But I, by Allah, long to shed yours.',{fs:112}],
[95.18,96.92,N,'فغضِبَ *ونزل*','Enraged, he dismounted'],[96.98,99.36,N,'وسَلَّ سيفَه *كأنّه شُعلةُ نار*','and drew his sword, like a flame of fire.'],
[99.42,101.86,N,'ثمّ أقبلَ نحوَ عليٍّ *مُغضَبًا*','Then he came at Ali in a rage,'],[101.94,104.76,N,'واستقبلَه عليٌّ *بدَرَقتِه*','and Ali met him with his leather shield.'],
[104.84,107.3,N,'فضربَه عمرٌو في الدَّرَقةِ *فقَدَّها*','Amr struck the shield and split it,'],[107.44,109.4,N,'وأثبتَ فيها *السيف*','and his sword stuck fast in it,'],[109.5,111.66,N,'وأصابَ رأسَه *فشجَّه*','and it reached his head and wounded him.'],
[111.78,114.3,N,'وضربَه عليٌّ *على حبلِ العاتق*','And Ali struck him at the shoulder.'],[114.4,116.55,N,'فسقطَ، *وثارَ العَجاج*','He fell, and the dust rose.'],
[116.62,119.4,N,'وسمِعَ *رسولُ الله* ﷺ','The Messenger of Allah ﷺ heard'],[119.44,120.6,N,'*التكبير*','the cry: Allahu akbar!',{fs:170}],
[120.68,123.2,N,'فعَرَفَ أنَّ عليًّا *قد قتلَه*','and knew that Ali had killed him.'],[123.4,126.55,N,'ثمّ *عليٌّ* رضي الله عنه وهو يقول','Then came Ali, saying:'],
[126.64,129.3,Q,'أعَلَيَّ *تَقتَحِمُ الفوارسُ*','Is it at me the horsemen charge?'],[129.38,132.8,Q,'أعَلَيَّ تَقتَحِمُ الفوارسُ *هكذا*','Is it at me they charge like this?'],
[132.9,135.88,Q,'عنّي وعنهم *أخِّروا أصحابي*','Hold my companions back from me and them.'],[135.98,138.82,Q,'اليومَ يَمنعُني الفِرارَ *حَفيظتي*','Today my honour forbids me to flee,'],[139.05,141.98,Q,'ومُصَمِّمٌ في الرأسِ *ليس بنابي*','and a cutting blade that never fails.'],
[142.1,145.02,Q,'فصَدَدتُ حينَ تركتُه *مُتَجَدِّلًا*','I turned away and left him on the ground,'],[145.2,148.02,Q,'كالجِذعِ بينَ *دَكادِكٍ ورَوابي*','like a palm trunk among sands and hills.'],
[148.18,150.74,Q,'وعَفَفتُ عن أثوابِه *ولو أنّني*','I left his garments untouched. Had I'],[150.82,153.95,Q,'كنتُ المُقَطَّرَ *بَزَّني أثوابي*','been the one to fall, he would have taken mine.'],
[154.2,157.4,Q,'لا تَحسَبُنَّ اللهَ *خاذِلَ دينِه*','Never think Allah will forsake His religion'],[157.56,160.88,Q,'لا تَحسَبُنَّ اللهَ *خاذِلَ دينِه*','Never think Allah will forsake His religion'],[160.96,163.46,Q,'ونبيِّه، *يا مَعشرَ الأحزاب*','or His Prophet, O allied tribes!'],
[163.6,167.02,Q,'عبَدَ *الحجارةَ* من سَفاهةِ عقلِه','He worshipped stones in the folly of his mind,'],[167.18,171.3,Q,'وعبَدتُ *ربَّ محمّدٍ* بصوابي','and I, rightly guided, the Lord of Muhammad.']];
const ST={n:{bg:'#F8EED6',fg:'#17131A',hi:'#A5301A',ed:'#17131A',f:'Am',fs:104,en:'#3A2F2C'},a:{bg:'#15121A',fg:'#FBF1DA',hi:'#F6A02C',ed:'#F6A02C',f:'Lz',fs:128,en:'#F3DDB4'},l:{bg:'#FFFBEE',fg:'#17131A',hi:'#A66A06',ed:'#E3A02C',f:'Lz',fs:128,en:'#3A2F2C'},p:{bg:'#15121A',fg:'#FBF1DA',hi:'#F6A02C',f:'Am',fs:118,en:'#F3DDB4'},q:{bg:'#FFF8E6',fg:'#17131A',hi:'#9A5C04',f:'Am',fs:118,en:'#3A2F2C'}};
const cache={};
function lay(g,s,ff,fs,maxw){ let hi=0; g.font=`${fs}px ${ff}, Am`; const ws=s.split(' ').map(w=>{const a=w.startsWith('*');if(a)hi=1;const r={s:w.replace(/\*/g,''),hi};if(/\*/.test(w.slice(a?1:0)))hi=0;r.w=g.measureText(r.s).width;return r;}); const sp=fs*.24,sum=q=>q.reduce((a,w)=>a+w.w+sp,-sp); let lines=[ws]; if(sum(ws)>maxw){let bd=1e9;for(let c=1;c<ws.length;c++){if(ws[c].hi&&ws[c-1].hi&&bd<1e9)continue;const d=max(sum(ws.slice(0,c)),sum(ws.slice(c)))+(ws[c].hi&&ws[c-1].hi?500:0);if(d<bd){bd=d;lines=[ws.slice(0,c),ws.slice(c)];}}} return {lines,sp,sum,w:max(...lines.map(sum))}; }
function wrapEn(g,s,m){ if(g.measureText(s).width<=m)return [s]; const w=s.split(' ');let b=1,bd=1e9;for(let i=1;i<w.length;i++){const d=max(g.measureText(w.slice(0,i).join(' ')).width,g.measureText(w.slice(i).join(' ')).width);if(d<bd){bd=d;b=i;}}return [w.slice(0,b).join(' '),w.slice(b).join(' ')]; }
function dots(g,p,c){ g.save();g.clip(p);g.fillStyle=c;for(let y=-900;y<900;y+=9)for(let x=-700;x<700;x+=9){g.beginPath();g.arc(x+(y/9%2?4.5:0),y,2.5,0,7);g.fill();}g.restore(); }
function shape(ty,w,h,sd,tail){ const p=new Path2D(); const x=w/2,y=h/2,j=(i,a=6)=>(rnd(sd*13+i)-.5)*a;
 if(ty==='n'){p.moveTo(-x+j(1),-y+j(2));p.lineTo(x+j(3),-y+j(4,12));p.lineTo(x+j(5),y+j(6));p.lineTo(-x+j(7),y+j(8,12));p.closePath();}
 else if(ty==='p'||ty==='q'){ const n=9; p.moveTo(-x+14,-y+j(1));p.lineTo(x-14,-y+j(2)); for(let i=0;i<=n;i++)p.lineTo(x+(i%2?24:0)*(ty==='p'?1:.0)+(ty==='p'?rnd(sd+i)*20:0),-y+h*i/n); for(let i=0;i<=n;i++)p.lineTo(-x-(i%2?24:0)*(ty==='p'?1:.0)-(ty==='p'?rnd(sd+i+30)*20:0),y-h*i/n); p.closePath(); }
 else if(ty==='a'){ const n=44; for(let i=0;i<n;i++){const a=i/n*2*PI,c=cos(a),s=sin(a);const e=5; const r=1/((abs(c)**e+abs(s)**e)**(1/e)); const k=i%2?1:1+.05+.07*rnd(sd+i); let X=c*r*x*k,Y=s*r*y*(i%2?1:1.04+.16*rnd(sd+i+60)); if(tail&&i===floor(n*(.25+(.5-tail[0])*.28))){X=(tail[0]-.5)*w*1.0;Y=y+120;} i?p.lineTo(X,Y):p.moveTo(X,Y);} p.closePath(); }
 else { const r=min(y,110); p.moveTo(-x+r,-y);p.lineTo(x-r,-y);p.quadraticCurveTo(x,-y,x,-y+r);p.lineTo(x,y-r);p.quadraticCurveTo(x,y,x-r,y);const tx=(tail?.[0]??.5)*w-x;p.lineTo(tx+46,y);p.quadraticCurveTo(tx+20,y+50,tx+4,y+112);p.quadraticCurveTo(tx-20,y+50,tx-22,y);p.lineTo(-x+r,y);p.quadraticCurveTo(-x,y,-x,y-r);p.lineTo(-x,-y+r);p.quadraticCurveTo(-x,-y,-x+r,-y);p.closePath(); } return p; }
export function words(g,t){ const i=T.findIndex(q=>t>=q[0]-.034&&t<q[1]); if(i<0)return; const [a,b,ty,ar,en,o={}]=T[i],s=ST[ty]; let fs=o.fs||s.fs; g.save(); g.textBaseline='middle'; g.textAlign='center'; g.lineJoin='round';
 const L1=cache[i]||(cache[i]=(()=>{g.direction='rtl';const mw=ty==='a'?770:(ty==='p'||ty==='q')?800:860; let l=lay(g,ar,s.f,fs,mw); if(l.lines.length>1){g.font=`${fs}px ${s.f}, Am`;const one=lay(g,ar,s.f,fs,1e9).w;if(one<mw*1.27){const z=mw/one;l=lay(g,ar,s.f,fs*z,mw+40);l.z=z;}}g.direction='ltr';const ef=ty==='a'?50:52;g.font=`${ef}px Br, Am`;const e=wrapEn(g,en,mw-40);return {l,e,ef,ew:max(...e.map(x=>g.measureText(x).width))};})());
 fs*=L1.l.z||1; const lh=fs*(s.f==='Am'?1.34:1.12),nh=L1.l.lines.length*lh+(s.f==='Am'?22:8),eh=L1.e.length*60; const verse=ty==='p'||ty==='q'; const w=max(L1.l.w,L1.ew)+(ty==='a'?150:ty==='l'?130:100),h=nh+eh+(ty==='n'||verse?70:92); const y=(o.y||(ty==='a'?195:180)); const first=i===0; const k=first?1:pr(t,a-.034,a+.13),pop=first?1:(k<1?.72+.36*eo(k):1.08-.08*eo(pr(t,a+.13,a+.24))); const cy=y+h/2;
 g.translate(540,cy); if(o.pre){} g.rotate(((i%2?1:-1)*(ty==='n'?.012:ty==='a'?.016:verse?.006:.0))); g.scale(pop,pop); g.globalAlpha=min(1,k*3);
 const shp=shape(ty,w,h,i+1,o.tail||(ty==='a'?[.4,1]:ty==='l'?[.52,1]:null));
 g.save();g.translate(13,15);g.fillStyle='rgba(12,9,14,.32)';g.fill(shp);dots(g,shp,'rgba(12,9,14,.75)');g.restore();
 g.fillStyle=s.bg;g.fill(shp); g.strokeStyle=ty==='a'||ty==='l'?s.ed:'#17131A';g.lineWidth=ty==='a'?6:ty==='l'?9:5;g.stroke(shp); if(ty==='l'){g.strokeStyle='#17131A';g.lineWidth=3;g.save();g.scale(1+12/w,1+12/h);g.stroke(shp);g.restore();}
 if(verse){g.save();g.clip(shp);g.fillStyle=ty==='q'?'#E3A02C':'#D9481C';g.fillRect(w/2-20,-h/2-20,60,h+40);g.fillRect(-w/2-40,-h/2-20,60,h+40);g.restore();}
 let yy=-h/2+(ty==='n'||verse?40:42)+lh/2; let n=0; const tot=L1.l.lines.flat().length,st=min(.34,(b-a)*.5/tot); g.direction='rtl';
 L1.l.lines.forEach(l=>{ let x=L1.l.sum(l)/2; l.forEach(wd=>{ const ta=a+.04+n++*st,q=first?1:eo(pr(t,ta,ta+.16)); if(q>0){ g.save(); g.globalAlpha*=q; g.translate(x-wd.w/2,yy+(s.f==='Am'?fs*.04:fs*.06)+(1-q)*18); g.font=`${fs}px ${s.f}, Am`; g.fillStyle=wd.hi?s.hi:s.fg; g.fillText(wd.s,0,0); g.restore(); } x-=wd.w+L1.l.sp; }); yy+=lh; });
 g.direction='ltr'; g.font=`${L1.ef}px Br, Am`; g.fillStyle=s.en; yy+=-lh/2+(s.f==='Am'?48:42); L1.e.forEach(e=>{g.fillText(e,0,yy);yy+=60;});
 g.restore();
 if(o.pre){ g.save(); g.textAlign='center';g.textBaseline='middle'; const kk=pr(t,a-.03,a+.1); g.translate(540,y-62); g.rotate(-.012); g.globalAlpha=kk; const pw=620,ph=92; g.fillStyle='#F8EED6';g.strokeStyle='#17131A';g.lineWidth=5;g.fillRect(-pw/2,-ph/2,pw,ph);g.strokeRect(-pw/2,-ph/2,pw,ph); g.fillStyle='#17131A';g.direction='rtl';g.font='58px Am';g.fillText(o.pre[0],160,2);g.direction='ltr';g.font='38px Br';g.fillText(o.pre[1],-140,4);g.restore(); } }
export const fonts=Promise.all(['100px Rq','100px Lz','100px Am','50px Br'].map(f=>document.fonts.load(f,f.includes('Br')?'abc':'علي')));
