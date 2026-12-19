// usage: node render.js [--stills] ; env T=comma times, OUT=file, FROM/TO seconds
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path');
const FPS = 30, STILLS = process.argv.includes('--stills');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.png': 'image/png', '.json': 'application/json' };
const srv = http.createServer((q, s) => { const f = path.join(__dirname, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); s.end(d); }); });
srv.listen(0, async () => {
  const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 540, height: 960 } });
  page.on('pageerror', e => console.log('PAGEERR', e.message)); page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('console', m.text()); });
  await page.goto(`http://localhost:${port}/index.html?render`);
  await page.waitForFunction(() => window.ready, null, { timeout: 120000 });
  await page.evaluate(() => window.ready);
  const duration = await page.evaluate(() => window.DURATION);
  if (STILLS) {
    fs.mkdirSync(path.join(__dirname, 'prev'), { recursive: true });
    for (const t of (process.env.T || '3').split(',').map(Number)) {
      const t0 = Date.now();
      const data = await page.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .9); }, t);
      fs.writeFileSync(path.join(__dirname, 'prev', `${t}.jpg`), Buffer.from(data.split(',')[1], 'base64'));
      console.log('still', t, Date.now() - t0, 'ms');
    }
    await browser.close(); srv.close(); return;
  }
  const from = Number(process.env.FROM || 0), to = Math.min(duration, Number(process.env.TO || duration));
  const outf = path.join(__dirname, process.env.OUT || 'canvas.mp4');
  const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', outf], { stdio: ['pipe', 'ignore', 'inherit'] });
  const i0 = Math.round(from * FPS), i1 = Math.round(to * FPS);
  for (let i = i0; i < i1; i++) {
    const data = await page.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .93); }, i / FPS);
    if (!ff.stdin.write(Buffer.from(data.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 90 === 0) console.log(`frame ${i}/${i1}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await browser.close(); srv.close(); console.log('done', outf);
});
