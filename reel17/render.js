// Renders index.html frame-by-frame to video.mp4 (1080x1920, 30fps)
// usage: node render.js [fps] [--stills]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

const FPS = Number(process.argv[2]) || 30;
const STILLS = process.argv.includes('--stills');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, process.env.HTML || 'index.html') + '?render');
  await page.evaluate(() => window.ready);
  const duration = await page.evaluate(() => window.DURATION);

  if (STILLS) {
    for (const t of (process.env.T||'1.5,4.5,8.2,10.5,14,17,21,25.5,28,32.5,35,39.2,42.5,46,49.5,52.4,54.2,56.5,59.5,63,66.5,69.5,76,80.8,84').split(',').map(Number)) {
      await page.evaluate(t => render(t), t);
      await page.locator('canvas').screenshot({ path: path.join(__dirname, `preview_${process.env.PFX||''}${t}s.png`) });
    }
    await browser.close();
    return;
  }

  const out = path.join(__dirname, process.env.OUT || 'canvas.mp4');
  const ff = spawn('ffmpeg', [
    '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    
    '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-maxrate', '14M', '-bufsize', '24M',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out
  ], { stdio: ['pipe', 'ignore', 'inherit'] });

  const total = Math.round(duration * FPS);
  const [A, B] = (process.env.RANGE || `0,${total}`).split(',').map(Number); // frame range, so segments can render in parallel
  for (let i = A; i < Math.min(B, total); i++) {
    const data = await page.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95); }, i / FPS);
    const buf = Buffer.from(data.split(',')[1], 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) process.stdout.write(`frame ${i}/${total}\n`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('done ->', out);
})();
