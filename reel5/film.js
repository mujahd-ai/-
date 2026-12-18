/* بين نارين — walls of fire close in; every «أستغفر الله» pushes them back. 33 times, until they die out. */
const W = 1080, H = 1920, N = 33, END = 34.6;
const main = document.getElementById('c'); const ctx = main.getContext('2d');
const RGB = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const hex = a => '#' + a.map(v => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('');
const mixh = (a, b, t) => { const A = RGB(a), B = RGB(b); return hex(A.map((v, i) => v + (B[i] - v) * t)); };
const rgba = (c, a) => { const A = RGB(c); return `rgba(${A[0]},${A[1]},${A[2]},${a})`; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, s, e) => clamp((t - s) / (e - s));
const eo = x => 1 - Math.pow(1 - x, 3), ei = x => x * x * x, eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const lerp = (a, b, x) => a + (b - a) * x;
function h1(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function noise1(x) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(h1(i), h1(i + 1), u) * 2 - 1; }
function circ(x, y, r, f) { ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, 7); ctx.fillStyle = f; ctx.fill(); }
function ell(x, y, rx, ry, f) { ctx.beginPath(); ctx.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), 0, 0, 7); ctx.fillStyle = f; ctx.fill(); }
function glow(x, y, r, col, a = 1) { if (a <= 0 || r <= 0) return; const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, a)); g.addColorStop(.35, rgba(col, a * .35)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); }
const GOLD = '#F2C46B', IV = '#FFF6E6', ASH = '#0B0807';

/* ---------- flame sprites (pre-baked radial blobs, drawn additively) ---------- */
function sprite(stops, flame = true) { const c = document.createElement('canvas'); c.width = 128; c.height = flame ? 256 : 128; const x = c.getContext('2d');
  if (!flame) { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return c; }
  x.filter = 'blur(14px)'; const g = x.createRadialGradient(64, 200, 4, 64, 170, 150); stops.forEach(([o, col]) => g.addColorStop(o, col)); x.fillStyle = g;
  x.beginPath(); x.moveTo(64, 8); x.bezierCurveTo(78, 70, 118, 120, 112, 180); x.bezierCurveTo(108, 236, 20, 236, 16, 180); x.bezierCurveTo(10, 120, 50, 70, 64, 8); x.fill(); return c; }
const SP = [
  sprite([[0, 'rgba(255,250,220,1)'], [.25, 'rgba(255,220,120,.9)'], [.6, 'rgba(255,140,30,.35)'], [1, 'rgba(255,90,0,0)']]),
  sprite([[0, 'rgba(255,190,80,.95)'], [.4, 'rgba(255,110,20,.55)'], [1, 'rgba(200,40,0,0)']]),
  sprite([[0, 'rgba(230,70,10,.8)'], [.5, 'rgba(150,20,0,.35)'], [1, 'rgba(80,0,0,0)']]),
];
const SMOKE = sprite([[0, 'rgba(20,12,10,.55)'], [1, 'rgba(20,12,10,0)']], false);

/* ---------- the beat: utterance k starts at k+0.53 ---------- */
const ON = k => k + .53;
const cnt = t => clamp(Math.floor(t - .53) + 1, 0, N);
// distance from centre to the inner edge of each fire wall
const NEAR = k => lerp(150, 470, Math.pow(k / (N - 1), 1.7)), FAR = k => NEAR(k) + 210;
function gap(t) {
  if (t < .53) return lerp(900, NEAR(0), eo(prog(t, 0, .53)));
  const k = Math.min(N - 1, Math.floor(t - .53)), lt = t - ON(k);
  if (k === N - 1 && lt > .3) return lerp(FAR(k), 1100, eio(prog(lt, .3, 1.1)));
  if (lt < .4) return lerp(NEAR(k), FAR(k), eo(lt / .4));                       // pushed back
  return lerp(FAR(k), NEAR(k + 1), ei(prog(lt, .4, 1)) * .55 + prog(lt, .4, 1) * .45); // creeping in again
}
const power = t => lerp(1, .4, Math.pow(prog(t, 4, 32.6), 1.4)) * (1 - prog(t, 32.9, 33.8)); // the fire weakens with every word

/* ---------- fire wall ---------- */
function wall(t, side, D, P) {
  const xe = 540 + side * D;
  // glowing body behind the flames
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createLinearGradient(xe, 0, xe + side * 520, 0); g.addColorStop(0, `rgba(255,120,30,${.4 * P})`); g.addColorStop(.25, `rgba(170,40,8,${.4 * P})`); g.addColorStop(1, `rgba(60,6,0,${.35 * P})`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(xe, -50);
  for (let y = -50; y <= H + 50; y += 40) ctx.lineTo(xe + side * (noise1(y * .01 + t * 3 + side * 9) * 40 - 30), y);
  ctx.lineTo(540 + side * 1400, H + 50); ctx.lineTo(540 + side * 1400, -50); ctx.closePath(); ctx.fill();
  // rising tongues
  const M = Math.round(320 * (.5 + .5 * P));
  for (let i = 0; i < M; i++) { const s = i * 13.7 + (side > 0 ? 500 : 0), life = .7 + h1(s) * .7, age = ((t / life + h1(s + 1)) % 1),
      depth = Math.pow(h1(s + 2), 2.4), x = xe + side * (depth * 480 + 10 + noise1(t * 2 + s) * 18) - side * age * 25, y0 = h1(s + 3) * (H + 500) - 100, y = y0 - age * (300 + 220 * P),
      sz = (120 + 150 * h1(s + 4)) * (.8 + .4 * noise1(t * 6 + s)) * (1 - age * .55) * (.6 + .4 * P), spr = depth < .08 ? SP[0] : depth < .35 ? SP[1] : SP[2];
    ctx.globalAlpha = Math.sin(age * Math.PI) * (.5 - depth * .22) * Math.min(1, P * 1.4); ctx.drawImage(spr, x - sz / 2, y - sz * 1.6, sz, sz * 2); }
  ctx.globalAlpha = 1;
  // embers thrown toward the centre
  for (let i = 0; i < 40; i++) { const s = i * 7.3 + side * 100, age = ((t * .6 + h1(s)) % 1), x = xe - side * age * 220 * h1(s + 1) + Math.sin(t * 4 + s) * 15, y = h1(s + 2) * H - age * 400;
    circ(x, y, 1.5 + h1(s + 3) * 2.5, `rgba(255,${180 + 60 * h1(s)},90,${(1 - age) * P})`); }
  ctx.restore();
}
/* ---------- the man, seen from behind, kneeling with hands raised ---------- */
function man(x, y, t, lift, warmL, warmR) {
  const s = 1.25, b = Math.sin(t * 1.2) * 2;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ell(0, 6, 150, 22, 'rgba(0,0,0,.6)');
  // prayer rug
  ctx.fillStyle = '#4A1620'; ctx.beginPath(); ctx.moveTo(-120, 20); ctx.lineTo(120, 20); ctx.lineTo(90, -60); ctx.lineTo(-90, -60); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = rgba(GOLD, .5); ctx.lineWidth = 2; ctx.stroke();
  const robe = '#E9E2D6', g = ctx.createLinearGradient(-90, 0, 90, 0);
  g.addColorStop(0, mixh(robe, '#FF7A2A', .35 * warmL)); g.addColorStop(.3, mixh(robe, '#2A1E1A', .45)); g.addColorStop(.7, mixh(robe, '#2A1E1A', .45)); g.addColorStop(1, mixh(robe, '#FF7A2A', .35 * warmR));
  ctx.fillStyle = g;
  // seated body (back view): shoulders, tapering back, wide kneeling hips
  ctx.beginPath(); ctx.moveTo(-100, 0); ctx.quadraticCurveTo(-104, -40, -72, -70); ctx.quadraticCurveTo(-58, -110, -70, -150 + b); ctx.quadraticCurveTo(-66, -170 + b, -30, -176 + b); ctx.lineTo(30, -176 + b); ctx.quadraticCurveTo(66, -170 + b, 70, -150 + b); ctx.quadraticCurveTo(58, -110, 72, -70); ctx.quadraticCurveTo(104, -40, 100, 0); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(40,28,24,.35)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, -170 + b); ctx.lineTo(0, -10); ctx.moveTo(-40, -80); ctx.quadraticCurveTo(-20, -60, -30, -20); ctx.moveTo(40, -80); ctx.quadraticCurveTo(20, -60, 30, -20); ctx.stroke();
  // arms raised in dua: upper arm out, forearm up, open palms
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  [-1, 1].forEach(d => { const ex = d * 108, ey = -190 + b - 10 * lift, hx = d * lerp(92, 80, lift), hy = lerp(-262, -292, lift) + b;
    ctx.strokeStyle = mixh(robe, '#2A1E1A', .32); ctx.lineWidth = 30; ctx.beginPath(); ctx.moveTo(d * 58, -160 + b); ctx.lineTo(ex, ey); ctx.lineTo(hx, hy + 22); ctx.stroke();
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(-d * .15); ell(0, 0, 15, 26, '#3A2A24'); ctx.restore(); });
  // head and white cap
  ctx.fillStyle = '#2B201C'; ctx.fillRect(-14, -192 + b, 28, 22); circ(0, -215 + b, 36, '#2B201C'); ctx.beginPath(); ctx.ellipse(0, -226 + b, 37, 22, 0, Math.PI, 0); ctx.fillStyle = IV; ctx.fill(); ctx.fillRect(-37, -227 + b, 74, 6);
  // rim light from both fires
  ctx.lineWidth = 3; [[-1, warmL], [1, warmR]].forEach(([d, w]) => { ctx.strokeStyle = `rgba(255,150,60,${.8 * w})`; ctx.beginPath(); ctx.moveTo(d * 95, 0); ctx.quadraticCurveTo(d * 104, -40, d * 72, -70); ctx.quadraticCurveTo(d * 58, -110, d * 70, -150 + b); ctx.stroke(); ctx.beginPath(); ctx.arc(0, -215 + b, 37, d < 0 ? Math.PI * .7 : -Math.PI * .3, d < 0 ? Math.PI * 1.3 : Math.PI * .3); ctx.stroke(); });
  ctx.restore();
}
/* ---------- frame ---------- */
function render(t) {
  const D = gap(t), P = power(t), n = cnt(t), calm = eio(prog(t, 32.9, 34.0));
  const k = Math.min(N - 1, Math.max(0, Math.floor(t - .53))), lt = t - ON(k), word = t >= .53 ? Math.exp(-Math.max(0, lt) * 3.5) : 0;
  const close = clamp(1 - (D - 150) / 260) * P; // how near the fire is: drives shake and heat
  const sx = noise1(t * 25) * 10 * close, sy = noise1(t * 29 + 5) * 10 * close;
  ctx.save(); ctx.translate(sx, sy);
  // sky: smoke-black, turning to a cool dawn when the fire dies
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, mixh('#0A0605', '#0E2338', calm)); g.addColorStop(.55, mixh('#1A0B07', '#2D5A78', calm)); g.addColorStop(1, mixh('#2A0F08', '#8FB3C4', calm)); ctx.fillStyle = g; ctx.fillRect(-40, -40, W + 80, H + 80);
  glow(540, 900, 1100, '#FF5A1A', .25 * P * (1 - calm));
  if (calm > 0) { for (let i = 0; i < 80; i++) circ(h1(i * 3.3) * W, h1(i * 7.1) * 900, 1 + h1(i) * 2, `rgba(255,246,230,${calm * (.3 + .7 * (.5 + .5 * Math.sin(t * 2 + i)))})`); glow(540, 1250, 900, '#BFE3F0', .35 * calm); }
  // ground: scorched floor with glowing cracks that cool as the fire recedes
  ctx.fillStyle = mixh('#120806', '#1B2B33', calm); ctx.fillRect(-40, 1300, W + 80, 700);
  const gg = ctx.createLinearGradient(0, 1300, 0, H); gg.addColorStop(0, `rgba(255,90,20,${.25 * P})`); gg.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = gg; ctx.fillRect(-40, 1300, W + 80, 700);
  ctx.lineWidth = 3; for (let i = 0; i < 14; i++) { const a = (i / 13 - .5) * 2.6, len = 300 + h1(i) * 500; ctx.strokeStyle = `rgba(255,${90 + 60 * h1(i)},30,${.55 * P * (1 - calm)})`; ctx.beginPath(); let x = 540, y = 1560; ctx.moveTo(x, y); for (let j = 1; j < 8; j++) { x += Math.sin(a) * len / 7 + (h1(i * 9 + j) - .5) * 40; y += Math.cos(a) * len / 7 * .35 * (y > 1300 ? 1 : 0) + (h1(i + j) - .5) * 20; ctx.lineTo(x, Math.max(1305, y)); } ctx.stroke(); }
  // smoke drifting overhead
  for (let i = 0; i < 14; i++) { const x = (h1(i) * 1400 + t * 30 * (.5 + h1(i + 1))) % 1400 - 160, y = 120 + h1(i + 2) * 500, s = 400 + h1(i + 3) * 300; ctx.globalAlpha = .9 * P * (1 - calm); ctx.drawImage(SMOKE, x - s / 2, y - s / 2, s, s * .7); } ctx.globalAlpha = 1;
  // the walls
  wall(t, -1, D, P); wall(t, 1, D, P);
  // light pushed out by each word
  if (t >= .53 && n > 0) { const r = lerp(80, 900, eo(prog(lt, 0, .7))), a = (1 - prog(lt, 0, .8)) * (1 - calm * .5);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(255,236,190,${.6 * a})`; ctx.lineWidth = 10 * (1 - prog(lt, 0, .8)) + 2; ctx.beginPath(); ctx.ellipse(540, 1380, r, r * .55, 0, 0, 7); ctx.stroke();
    glow(540, 1280, 520, '#FFE2A0', .35 * word); ctx.restore(); }
  glow(540, 1150, 260, '#FFE9B0', .35 + .4 * word); // his own light
  man(540, 1560, t, word, clamp(1 - (D - 150) / 500) * P, clamp(1 - (D - 150) / 500) * P);
  // the end: drops of light falling instead of embers
  if (calm > 0) for (let i = 0; i < 50; i++) { const age = ((t * .25 + h1(i)) % 1); circ(h1(i + 3) * W, age * H, 2 + h1(i) * 2, `rgba(200,235,255,${calm * .6 * (1 - age)})`); }
  ctx.restore();
  // heat vignette
  const v = ctx.createRadialGradient(W / 2, H * .55, H * .25, W / 2, H * .55, H * .8); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(${Math.round(30 * (1 - calm))},5,0,${.6 - .3 * calm})`); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  hud(t, n, word, calm);
  const o = prog(t, END - .5, END); if (o > 0) { ctx.fillStyle = `rgba(0,0,0,${o})`; ctx.fillRect(0, 0, W, H); }
}
const AR = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
function hud(t, n, word, calm) {
  const g = ctx.createLinearGradient(0, 0, 0, 620); g.addColorStop(0, 'rgba(0,0,0,.65)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, 620);
  ctx.save(); ctx.globalAlpha = eo(prog(t, 0, .4)); ctx.textAlign = 'center'; ctx.direction = 'rtl';
  ctx.font = `700 ${96 + 6 * word}px Amiri`; ctx.fillStyle = mixh(IV, GOLD, word * .6); ctx.shadowColor = rgba(GOLD, .8 * word); ctx.shadowBlur = 36 * word; ctx.fillText('أَسْتَغْفِرُ اللَّهَ', 540, 275); ctx.shadowBlur = 0;
  ctx.direction = 'ltr'; ctx.font = 'italic 500 38px Cormorant'; ctx.fillStyle = rgba(IV, .8); ctx.fillText('Astaghfirullāh · I seek Allah’s forgiveness', 540, 335);
  // a misbaha of 33 beads in an arc; each word lights one
  for (let i = 0; i < N; i++) { const a = Math.PI * (1.12 + .76 * i / (N - 1)), x = 540 + Math.cos(a) * 520, y = 900 + Math.sin(a) * 300, on = i < n, j = on ? Math.exp(-(t - ON(i)) * 4) : 0;
    if (on) glow(x, y, 30 + 40 * j, GOLD, .5 + .5 * j); circ(x, y, 10 + 4 * j, on ? mixh(GOLD, IV, j) : 'rgba(255,246,230,.18)'); }
  ctx.font = `700 ${58 + 12 * word}px Messiri`; ctx.fillStyle = mixh(IV, GOLD, .7); ctx.textBaseline = 'middle'; ctx.fillText(AR(n), 540, 470);
  ctx.font = '500 24px Messiri'; ctx.fillStyle = rgba(IV, .55); ctx.fillText('/ ٣٣', 540, 520);
  ctx.restore();
}
window.render = render; window.DURATION = END;
window.ready = Promise.all(['700 60px Messiri', '700 60px Amiri', 'italic 500 40px Cormorant'].map(f => document.fonts.load(f))).then(() => document.fonts.ready);
if (!location.search.includes('render')) window.ready.then(() => { const a = new Audio('final_audio.m4a'); a.play().catch(() => {}); const t0 = performance.now(); (function loop() { render(((performance.now() - t0) / 1000) % END); requestAnimationFrame(loop); })(); });
else document.body.classList.add('render');
