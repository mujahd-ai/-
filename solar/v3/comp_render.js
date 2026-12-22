// node comp_render.js stills 30,230 DIR   |  node comp_render.js film DIR out.mp4 [from to]
const {chromium}=require('playwright'),{spawn}=require('child_process'),http=require('http'),fs=require('fs'),path=require('path');
const [,,mode,a,b,c,d]=process.argv,root=path.join(__dirname,'..');const DIR=mode=='stills'?b:a;
const pad=n=>String(n).padStart(5,'0');
const srv=http.createServer((q,s)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/F/')?path.join(DIR,u.slice(3)):path.join(root,u);fs.readFile(f,(e,x)=>{s.writeHead(e?404:200);s.end(e?'':x)})});
srv.listen(0,async()=>{const B=await chromium.launch(),P=await B.newPage();P.on('pageerror',e=>console.log('ERR',e.message));const o=`http://localhost:${srv.address().port}`;
 await P.goto(o+'/v3/comp.html');const T=await P.evaluate(()=>init().then(t=>({n:Math.round(t.total*t.fps),fps:t.fps})));
 const shot=async n=>{const has=fs.existsSync(path.join(DIR,pad(n)+'.jpg'));return Buffer.from((await P.evaluate(([n,s])=>frame(n,s),[n,has?`/F/${pad(n)}.jpg`:null])).split(',')[1],'base64')};
 if(mode=='stills'){for(const n of a.split(',').map(Number))fs.writeFileSync(path.join(DIR,`c${pad(n)}.jpg`),await shot(n))}
 else{const f0=+(c||0),f1=+(d||T.n);const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',''+T.fps,'-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',b],{stdio:['pipe','inherit','inherit']});
  for(let n=f0;n<f1;n++)if(!ff.stdin.write(await shot(n)))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('done',f1-f0)}
 await B.close();srv.close()});
