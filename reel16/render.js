// node render.js            → RANGE=a,b OUT=x.mp4   |   T=1,2,3 node render.js --stills
const { chromium } = require('playwright'), { spawn } = require('child_process'), http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..'), MIME = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
  await new Promise(r => srv.on('listening', r));
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 540, height: 960 } });
  p.on('pageerror', e => { console.log('ERROR', e.stack || e); process.exit(1); }); p.on('console', m => m.type() === 'error' && !/404/.test(m.text()) && console.log('ERROR', m.text().slice(0, 400)));
  await p.goto(`http://127.0.0.1:${srv.address().port}/${path.basename(__dirname)}/index.html?render&n=${process.env.N || 8}`); await p.waitForFunction('window.OK', null, { timeout: 110000 });
  const grab = async t => Buffer.from((await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .95); }, t)).split(',')[1], 'base64');
  if (process.argv.includes('--stills')) { for (const t of process.env.T.split(',').map(Number)) fs.writeFileSync(path.join(__dirname, `preview_${t}s.jpg`), await grab(t)); }
  else { const [A, B] = process.env.RANGE.split(',').map(Number), ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', process.env.OUT], { stdio: ['pipe', 'ignore', 'ignore'] });
    for (let i = A; i < B; i++) { if (!ff.stdin.write(await grab(i / 30))) await new Promise(r => ff.stdin.once('drain', r)); if (i % 20 === 0) console.log(i - A, '/', B - A); } ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log('done'); }
  await b.close(); srv.close();
})();
