/* مفاتيح — istighfar as the key. Layered cut-paper diorama, dusk palette. */
const W = 1080, H = 1920, END = 32.66;
const INK = '#1E1226', PLUM = '#3A1F3D', WINE = '#6B2A45', TERRA = '#C2603F', APRI = '#EFA05E', SAND = '#F2D8AE', CREAM = '#FFF3DF', BRASS = '#D9A441', DUSK = '#8A3F52';
const main = document.getElementById('c'); let ctx = main.getContext('2d');
const buf = document.createElement('canvas'); buf.width = W; buf.height = H; const bctx = buf.getContext('2d');

const RGB = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
function mix(a, b, t = 0, al = 1) { const A = RGB(a), B = RGB(b); return `rgba(${A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(',')},${al})`; }
const rgba = (c, a) => mix(c, c, 0, a);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, s, e) => clamp((t - s) / (e - s));
const eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const back = x => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
function h1(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function noise1(x) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(h1(i), h1(i + 1), u) * 2 - 1; }

/* ---------- paper texture ---------- */
const tex = document.createElement('canvas'); tex.width = tex.height = 256; { const c = tex.getContext('2d'), d = c.createImageData(256, 256);
  for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (Math.random() - .5) * 90 + Math.sin(i * .0007) * 10; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } c.putImageData(d, 0, 0); }
let PAT = null;
// fill a shape like a sheet of cut paper: soft drop shadow, grain, a faint lit edge
function paper(path, fill, o = {}) {
  const { sh = 1, grain = .07, edge = .18, rule = 'nonzero' } = o;
  ctx.save(); ctx.beginPath(); path();
  if (sh > 0) { ctx.shadowColor = `rgba(18,6,18,${.42 * sh})`; ctx.shadowBlur = 30 * sh; ctx.shadowOffsetY = 12 * sh; ctx.shadowOffsetX = 4 * sh; }
  ctx.fillStyle = fill; ctx.fill(rule); ctx.shadowColor = 'transparent';
  if (grain > 0) { if (!PAT) PAT = ctx.createPattern(tex, 'repeat'); ctx.globalAlpha = grain; ctx.globalCompositeOperation = 'overlay'; ctx.fillStyle = PAT; ctx.fill(rule); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
  if (edge > 0) { ctx.strokeStyle = `rgba(255,236,210,${edge})`; ctx.lineWidth = 1.6; ctx.stroke(); }
  ctx.restore();
}
function glow(x, y, r, col, a = 1) { if (a <= 0) return; const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, a)); g.addColorStop(.35, rgba(col, a * .35)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); }
function vg(y0, y1, stops) { const g = ctx.createLinearGradient(0, y0, 0, y1); stops.forEach(([o, c]) => g.addColorStop(o, c)); return g; }
function bg(stops) { ctx.fillStyle = vg(-300, H + 300, stops); ctx.fillRect(-800, -800, W + 1600, H + 1600); }
function circ(x, y, r, f) { ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, 7); ctx.fillStyle = f; ctx.fill(); }

/* ---------- camera ---------- */
const CAM = { x: 0, y: 0, z: 1, sx: 0, sy: 0, r: 0 }; const SHAKES = [[8.95, .7], [31.55, 1], [14.25, .3]];
function shake(t) { let a = 0; for (const [s, k] of SHAKES) if (t >= s && t - s < 1.2) a += k * Math.exp(-(t - s) * 6); CAM.sx = noise1(t * 30) * 20 * a; CAM.sy = noise1(t * 33 + 9) * 20 * a; CAM.r = noise1(t * 21 + 3) * .01 * a; }
function layer(d, fn) { ctx.save(); const z = 1 + (CAM.z - 1) * d; ctx.translate(W / 2, H / 2); ctx.rotate(CAM.r * d); ctx.scale(z, z); ctx.translate(-W / 2 + (CAM.x + CAM.sx) * d, -H / 2 + (CAM.y + CAM.sy) * d); fn(); ctx.restore(); }

/* ---------- shapes ---------- */
// scalloped cut-paper ring (mandala band)
function ringPath(cx, cy, r, w, n, rot) { const R = r + w / 2;
  for (let i = 0; i <= n * 8; i++) { const a = rot + i / (n * 8) * Math.PI * 2, k = Math.abs(Math.sin(a * n / 2)), rr = R + Math.pow(k, .6) * w * .35; i ? ctx.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr) : ctx.moveTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); }
  ctx.closePath(); const r2 = r - w / 2; ctx.moveTo(cx + r2, cy); ctx.arc(cx, cy, r2, 0, Math.PI * 2, true);
  for (let i = 0; i < n; i++) { const a = rot + (i + .5) / n * Math.PI * 2, px = cx + Math.cos(a) * r, py = cy + Math.sin(a) * r, pr = w * .16; ctx.moveTo(px + pr, py); ctx.arc(px, py, pr, 0, Math.PI * 2, true); } }
function star8(cx, cy, r, rot = 0) { for (let i = 0; i < 16; i++) { const a = rot + i / 16 * Math.PI * 2, rr = i % 2 ? r * .62 : r; i ? ctx.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr) : ctx.moveTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } ctx.closePath(); }
// the brass key: bow with an 8-point star window, shaft, bit with teeth. (x,y) = centre of bow.
function key(x, y, s, rot = 0, g = 0, col = BRASS) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  glow(0, 160, 420, APRI, .25 + .6 * g);
  const grad = ctx.createLinearGradient(-90, 0, 90, 0); grad.addColorStop(0, mix(col, WINE, .45)); grad.addColorStop(.45, mix(col, CREAM, .25)); grad.addColorStop(.6, col); grad.addColorStop(1, mix(col, WINE, .35));
  paper(() => { ctx.arc(0, 0, 92, 0, Math.PI * 2); ctx.moveTo(48, 0); star8(0, 0, 48, Math.PI / 8);
    ctx.moveTo(-17, 86); ctx.rect(-17, 86, 34, 330); ctx.rect(-28, 96, 56, 18); ctx.rect(-26, 150, 52, 12);
    ctx.rect(17, 330, 62, 26); ctx.rect(17, 372, 46, 22); ctx.rect(55, 330, 24, 64); ctx.rect(-17, 404, 34, 20); }, grad, { rule: 'evenodd', edge: .35, grain: .1 });
  ctx.restore();
}
function archPath(x, yb, w, h) { const r = w / 2; ctx.moveTo(x - r, yb); ctx.lineTo(x - r, yb - h + r); ctx.quadraticCurveTo(x - r, yb - h - r * .15, x, yb - h - r * .45); ctx.quadraticCurveTo(x + r, yb - h - r * .15, x + r, yb - h + r); ctx.lineTo(x + r, yb); ctx.closePath(); }
function torn(x0, y0, x1, y1, seed, amp = 10) { const n = 40; for (let i = 0; i <= n; i++) { const k = i / n, j = (h1(seed + i) - .5) * amp; ctx.lineTo(lerp(x0, x1, k) + (y0 === y1 ? 0 : j), lerp(y0, y1, k) + (y0 === y1 ? j : 0)); } }
function hills(base, amp, seed, freq = .004) { ctx.moveTo(-800, H + 900); for (let x = -800; x <= W + 800; x += 18) ctx.lineTo(x, base - amp * (.6 * Math.sin(x * freq + seed) + .4 * Math.sin(x * freq * 2.7 + seed * 3))); ctx.lineTo(W + 800, H + 900); ctx.closePath(); }
function palm(x, yb, s, t, sway = 1, col = INK) {
  const b = Math.sin(t * 1.3 + x) * 10 * sway; const tx = x + 40 * s + b, ty = yb - 420 * s;
  paper(() => { ctx.moveTo(x - 14 * s, yb); ctx.quadraticCurveTo(x + 10 * s, yb - 230 * s, tx - 7 * s, ty); ctx.lineTo(tx + 7 * s, ty); ctx.quadraticCurveTo(x + 30 * s, yb - 230 * s, x + 14 * s, yb); ctx.closePath();
    for (let i = 0; i < 8; i++) { const a = -Math.PI / 2 + (i - 3.5) * .42 + Math.sin(t * 1.7 + i) * .05 * sway, L = 200 * s * (1 - Math.abs(i - 3.5) * .06), ex = tx + Math.cos(a) * L, ey = ty + Math.sin(a) * L + Math.abs(i - 3.5) * 30 * s;
      ctx.moveTo(tx, ty); ctx.quadraticCurveTo(tx + Math.cos(a - .35) * L * .6, ty + Math.sin(a - .35) * L * .6 - 30 * s, ex, ey); ctx.quadraticCurveTo(tx + Math.cos(a + .25) * L * .5, ty + Math.sin(a + .25) * L * .5, tx, ty); } }, col, { sh: .8 });
  return [tx, ty];
}
function figure(x, yb, h, col = INK) { paper(() => { ctx.arc(x, yb - h * .9, h * .08, 0, 7); ctx.moveTo(x - h * .13, yb); ctx.quadraticCurveTo(x - h * .16, yb - h * .55, x - h * .1, yb - h * .78); ctx.quadraticCurveTo(x, yb - h * .84, x + h * .1, yb - h * .78); ctx.quadraticCurveTo(x + h * .16, yb - h * .55, x + h * .13, yb); ctx.closePath(); }, col, { sh: .6 }); }
function cloud(cx, cy, s, col, seed) { paper(() => { for (let i = 0; i < 6; i++) { const r = (90 + h1(seed + i) * 80) * s, x = cx + (i - 2.5) * 95 * s, y = cy - Math.sin(i / 5 * Math.PI) * 60 * s; ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, Math.PI * 2); } ctx.rect(cx - 330 * s, cy, 660 * s, 120 * s); }, col, { edge: 0 }); }
function stars(t, a = 1) { for (let i = 0; i < 90; i++) { const x = h1(i * 3.3) * W, y = h1(i * 7.1) * 1100; circ(x, y, 1 + h1(i) * 2, `rgba(255,236,210,${a * (.3 + .7 * (.5 + .5 * Math.sin(t * 2 + i)))})`); } }
function motes(t, n, a, seed = 1) { for (let i = 0; i < n; i++) { const s = seed * 50 + i, x = (h1(s) * W + t * 12 * (.5 + h1(s + 1))) % W, y = ((h1(s + 2) * H - t * 25 * (.5 + h1(s + 3))) % H + H) % H; circ(x, y, 1.2 + h1(s + 4) * 2.6, rgba(APRI, a * (.4 + .6 * Math.abs(Math.sin(t * 1.4 + s))))); } }
function lantern(x, y, s, t, a = 1) { ctx.save(); ctx.globalAlpha = a; glow(x, y, 120 * s, APRI, .55); paper(() => { ctx.moveTo(x, y - 46 * s); ctx.quadraticCurveTo(x + 34 * s, y - 20 * s, x + 26 * s, y + 30 * s); ctx.lineTo(x - 26 * s, y + 30 * s); ctx.quadraticCurveTo(x - 34 * s, y - 20 * s, x, y - 46 * s); }, mix(APRI, CREAM, .3), { sh: .3, edge: .4 }); ctx.fillStyle = rgba(TERRA, .8); ctx.fillRect(x - 16 * s, y + 30 * s, 32 * s, 7 * s); ctx.restore(); }
function flower(x, yb, s, k, col) { if (k <= 0) return; const h = 120 * s * eo(k); paper(() => { ctx.rect(x - 3 * s, yb - h, 6 * s, h); }, mix(WINE, INK, .3), { sh: .3 }); const r = 34 * s * back(clamp(k * 1.4 - .4)); if (r > 0) paper(() => { for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; ctx.moveTo(x, yb - h); ctx.ellipse(x + Math.cos(a) * r * .6, yb - h + Math.sin(a) * r * .6, r * .55, r * .3, a, 0, 7); } }, col, { sh: .4 }); if (r > 0) circ(x, yb - h, r * .25, CREAM); }

/* ---------- shots ---------- */
const SHOTS = []; const shot = (s, e, cam, tin, draw) => SHOTS.push({ s, e, cam, tin, draw });
const DUSK_BG = [[0, INK], [.55, PLUM], [1, WINE]];
const BEATS = [0.15, 0.6, 1.05, 1.5, 1.95, 2.4, 3.05];
function mandala(t, cx, cy, k = 1, spin = 0) {
  const cols = [WINE, DUSK, TERRA, mix(TERRA, APRI, .5), APRI, mix(APRI, SAND, .5), SAND];
  for (let i = 6; i >= 0; i--) { const b = BEATS[i], sc = back(prog(t, b, b + .45)) * k; if (sc <= 0) continue; const r = (130 + i * 62) * sc;
    paper(() => ringPath(cx, cy, r, 40 * sc, 10 + i * 2, spin * (i % 2 ? 1 : -1) * (1 + i * .1) + i), cols[i], { rule: 'evenodd', sh: .9 }); }
}
// 1 · astaghfirullah ×7 — each one sets down a ring of cut paper; the key arrives
shot(0, 4.05, [0, 0, 1.12, 0, 0, 1.0], 'black', (t) => {
  layer(.2, () => { bg(DUSK_BG); glow(540, 900, 900, TERRA, .25); });
  layer(.6, () => mandala(t, 540, 900, 1, t * .15));
  layer(1, () => { const k = eo(prog(t, 2.9, 3.9)); if (k > 0) key(540, lerp(-500, 700, k), .9, lerp(-1.2, 0, k), prog(t, 3.5, 4)); });
  layer(1.2, () => motes(t, 30, .5, 1));
  // tasbih counter
  const n = BEATS.filter(b => t >= b).length; if (n) { ctx.save(); ctx.textAlign = 'center'; ctx.font = '700 46px Messiri'; ctx.fillStyle = rgba(SAND, .85 * (1 - prog(t, 3.4, 3.9))); ctx.fillText('٠١٢٣٤٥٦٧'[n], 540, 1330 - 14 * (1 - eo(prog(t, BEATS[n - 1], BEATS[n - 1] + .2)))); ctx.restore(); }
});
// 2 · "what are the benefits?" — behind the key, a corridor of closed doors
function corridor(t, open = 0, n = 8, fly = 0) {
  for (let i = n - 1; i >= 0; i--) { const d = i - fly * 2.2; if (d < -.9) continue; const s = 1 / (1 + Math.max(-.85, d) * .45), w = 760 * s, h = 1250 * s, yb = 960 + 640 * s, col = i % 2 ? DUSK : WINE;
    paper(() => { ctx.rect(-600, -600, W + 1200, H + 1200); archPath(540, yb, w, h); }, mix(col, INK, i * .07), { rule: 'evenodd', sh: 1.1 });
    const o = clamp(open * 3 - (i - fly * 2.2) * .9); // door leaves
    if (i < n - 1 || true) { const lw = w / 2 * .92 * (1 - eo(o)); ctx.save(); ctx.beginPath(); archPath(540, yb, w, h); ctx.clip();
      glow(540, yb - h * .5, h * .8, APRI, .7 * o);
      paper(() => { ctx.rect(540 - w / 2, yb - h * 1.3, lw, h * 1.3); ctx.rect(540 + w / 2 - lw, yb - h * 1.3, lw, h * 1.3); }, mix(TERRA, INK, .35 + i * .05), { sh: .5 }); ctx.restore(); }
  }
}
shot(4.05, 5.55, [0, 0, 1.0, 0, 0, 1.12], 'cut', (t) => {
  layer(.2, () => bg(DUSK_BG));
  layer(.7, () => corridor(t, 0));
  layer(1, () => key(540, 700, .9, Math.sin(t * 2) * .05, .4));
});
// 3 · "Ibn Kathir said" — a cut-paper book opens, its pages fanning
shot(5.55, 7.55, [0, 40, 1.05, 0, -20, 1.0], 'wipe', (t) => {
  const o = eo(prog(t, 5.6, 6.6));
  layer(.2, () => { bg([[0, INK], [.6, PLUM], [1, DUSK]]); glow(540, 1000, 800, APRI, .3 * o); });
  layer(.5, () => { paper(() => hills(1450, 60, 2), mix(WINE, INK, .3)); });
  layer(1, () => { const cx = 540, cy = 1150;
    for (let i = 0; i < 9; i++) { const side = i < 5 ? -1 : 1, a = side * lerp(.05, 1.25 - Math.abs(i - 4.5) * .12, o) ;
      ctx.save(); ctx.translate(cx, cy); ctx.scale(1, .55); ctx.rotate(a * .0 ); ctx.restore();
      paper(() => { const ex = cx + Math.sin(a) * 380, ey = cy - Math.cos(a) * 380 * .55 - 20; ctx.moveTo(cx, cy); ctx.quadraticCurveTo(lerp(cx, ex, .5), lerp(cy, ey, .5) - 60, ex, ey); ctx.lineTo(ex, ey + 230); ctx.quadraticCurveTo(lerp(cx, ex, .5), cy + 230 - 30, cx, cy + 230); ctx.closePath(); }, i % 2 ? CREAM : SAND, { sh: .5 }); }
    paper(() => { ctx.moveTo(cx - 430, cy + 230); ctx.lineTo(cx + 430, cy + 230); ctx.lineTo(cx + 410, cy + 270); ctx.lineTo(cx - 410, cy + 270); ctx.closePath(); }, TERRA);
    for (let i = 0; i < 14; i++) { const k = prog(t, 6 + i * .06, 7.2 + i * .06); if (k > 0) circ(cx + (h1(i) - .5) * 700, cy - 80 - k * 600 - h1(i + 3) * 100, 3 + h1(i) * 3, rgba(APRI, 1 - k)); } });
  layer(1.2, () => motes(t, 20, .4, 2));
});
// 4 · "whoever holds fast to istighfar" — the key enters the lock and turns
function door(cx, yb, w, h, open = 0, lock = 1) {
  paper(() => { ctx.rect(-600, -600, W + 1200, H + 1200); archPath(cx, yb, w + 80, h + 50); }, mix(PLUM, INK, .3), { rule: 'evenodd', sh: 1.2 });
  ctx.save(); ctx.beginPath(); archPath(cx, yb, w, h); ctx.clip();
  glow(cx, yb - h * .45, h, APRI, .9 * eo(open)); ctx.fillStyle = rgba(CREAM, .5 * eo(open)); ctx.fillRect(0, 0, W, H);
  const lw = w / 2 * (1 - eo(open) * .93);
  [[cx - w / 2, 1], [cx + w / 2 - lw, -1]].forEach(([x0], j) => { paper(() => { ctx.rect(x0, yb - h * 1.5, lw, h * 1.5); }, j ? mix(TERRA, WINE, .45) : mix(TERRA, WINE, .3), { sh: .6 });
    for (let r = 0; r < 4; r++) for (let c = 0; c < 2; c++) paper(() => { ctx.rect(x0 + lw * (.15 + c * .45), yb - h * (.9 - r * .22), lw * .3, h * .16); }, rgba(INK, .18), { sh: 0, edge: .12, grain: 0 }); });
  ctx.restore();
  if (lock > 0 && open < .05) { paper(() => { ctx.ellipse(cx, yb - h * .45, 46, 80, 0, 0, 7); }, BRASS, { edge: .4 }); paper(() => { ctx.arc(cx, yb - h * .45 - 18, 13, 0, 7); ctx.moveTo(cx - 7, yb - h * .45 - 10); ctx.lineTo(cx + 7, yb - h * .45 - 10); ctx.lineTo(cx + 10, yb - h * .45 + 30); ctx.lineTo(cx - 10, yb - h * .45 + 30); ctx.closePath(); }, INK, { sh: 0, edge: 0 }); }
}
shot(7.55, 9.3, [0, 0, 1.0, 0, -60, 1.25], 'cut', (t) => {
  const ins = eio(prog(t, 7.7, 8.6)), turn = eo(prog(t, 8.75, 9.1));
  layer(.2, () => bg(DUSK_BG));
  layer(1, () => { door(540, 1700, 620, 1150, 0);
    ctx.save(); ctx.translate(540, 1700 - 1150 * .45); ctx.scale(lerp(1, Math.cos(turn * Math.PI / 2) * .85 + .15, 1), 1);
    key(lerp(560, 0, ins) , lerp(-120, -470, ins) * 1, .75, 0, turn); ctx.restore();
    if (turn > 0) glow(540, 1700 - 1150 * .45, 300, APRI, .8 * Math.sin(turn * Math.PI)); });
});
// 5 · "Allah eases his provision" — the doors open on a valley of palms and dates
shot(9.3, 11.25, [0, 0, 1.25, 0, -40, 1.55], 'cut', (t) => {
  const o = prog(t, 9.3, 10.3);
  layer(.05, () => { bg([[0, mix(APRI, CREAM, .3)], [.5, APRI], [1, TERRA]]); glow(540, 820, 700, CREAM, .9); });
  layer(.3, () => { paper(() => hills(1180, 80, 1), mix(TERRA, APRI, .4)); });
  layer(.5, () => { paper(() => hills(1300, 90, 4), TERRA); [[150, .7], [860, .8], [420, .55]].forEach(([x, s]) => { const [tx, ty] = palm(x, 1330, s, t, 1, mix(WINE, TERRA, .3)); for (let i = 0; i < 6; i++) circ(tx - 14 * s + (i % 3) * 14 * s, ty + 26 * s + Math.floor(i / 3) * 14 * s, 9 * s, BRASS); }); });
  layer(.8, () => { paper(() => hills(1520, 70, 7), WINE); for (let i = 0; i < 5; i++) { const x = ((t * 60 + i * 230) % 1300) - 100, y = 700 + Math.sin(t * 3 + i) * 30 + i * 40; paper(() => { ctx.moveTo(x - 22, y); ctx.quadraticCurveTo(x - 10, y - 12 - Math.sin(t * 9 + i) * 10, x, y); ctx.quadraticCurveTo(x + 10, y - 12 - Math.sin(t * 9 + i) * 10, x + 22, y); ctx.lineTo(x, y + 5); ctx.closePath(); }, PLUM, { sh: .3 }); } });
  layer(1, () => door(540, 1700, 620, 1150, o + .0001, 0));
});
// 6 · "makes his affairs easy" — a tangled road straightens; a small traveller walks it
shot(11.25, 13.35, [0, 0, 1.0, 0, 30, 1.08], 'wipe', (t) => {
  const s = eio(prog(t, 11.6, 12.6));
  layer(.1, () => { bg([[0, PLUM], [.5, DUSK], [1, TERRA]]); glow(540, 760, 500, APRI, .6); circ(540, 760, 70, mix(APRI, CREAM, .4)); });
  layer(.3, () => paper(() => hills(880, 120, 3, .006), mix(DUSK, PLUM, .3)));
  layer(.5, () => paper(() => hills(1000, 140, 8, .005), mix(WINE, PLUM, .2)));
  layer(.8, () => { paper(() => hills(1150, 60, 11), WINE);
    const pts = []; for (let i = 0; i <= 60; i++) { const k = i / 60, y = lerp(H + 60, 880, Math.pow(k, .7)), wv = (1 - s) * Math.sin(k * 15) * 300 * (1 - k * .7); pts.push([540 + wv, y, lerp(260, 10, k)]); }
    paper(() => { pts.forEach(([x, y, w], i) => i ? ctx.lineTo(x - w, y) : ctx.moveTo(x - w, y)); for (let i = pts.length - 1; i >= 0; i--) ctx.lineTo(pts[i][0] + pts[i][2], pts[i][1]); ctx.closePath(); }, SAND, { sh: .6 });
    ctx.setLineDash([24, 26]); ctx.strokeStyle = rgba(TERRA, .7); ctx.lineWidth = 5; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke(); ctx.setLineDash([]);
    const k = lerp(.14, .32, prog(t, 11.3, 13.3)), i = Math.floor(k * 60); figure(pts[i][0], pts[i][1], lerp(240, 120, k)); });
  layer(1.2, () => motes(t, 20, .5, 3));
});
// 7 · "preserves his strength and standing" — a palm in a storm; a dome of light shelters it
shot(13.35, 16.0, [0, 0, 1.05, 0, 0, 1.0], 'cut', (t) => {
  const sh = eo(prog(t, 14.1, 14.7)), storm = 1 - .6 * sh;
  layer(.1, () => { bg([[0, INK], [.6, mix(PLUM, INK, .4)], [1, PLUM]]); });
  layer(.3, () => { cloud(300 + noise1(t) * 20, 380, 1.2, mix(PLUM, INK, .2), 1); cloud(820 - noise1(t + 4) * 20, 460, 1.0, mix(DUSK, INK, .4), 7); });
  layer(.7, () => { ctx.strokeStyle = rgba(SAND, .28 * storm); ctx.lineWidth = 3; ctx.beginPath(); for (let i = 0; i < 80; i++) { const x = (h1(i) * 1400 + t * 600) % 1400 - 200, y = (h1(i + 9) * 2000 + t * 1700) % 2000 - 100; ctx.moveTo(x, y); ctx.lineTo(x - 40, y + 90); } ctx.stroke(); });
  layer(1, () => { paper(() => hills(1500, 40, 5), mix(WINE, INK, .25));
    glow(540, 1350, 600, APRI, .55 * sh);
    if (sh > 0) paper(() => { ctx.moveTo(150, 1500); ctx.arc(540, 1500, 390 * sh, Math.PI, 0); ctx.closePath(); }, rgba(APRI, .22), { sh: 0, edge: .7, grain: 0 });
    palm(520, 1500, 1.25, t * (1 + 3 * storm), storm * 3, INK); });
});
// 8 · "and the Messenger ﷺ said" — an arcade, light only, pouring through the arches
shot(16.0, 17.95, [0, 0, 1.0, 0, 0, 1.1], 'fade', (t) => {
  layer(.1, () => { bg([[0, mix(APRI, CREAM, .5)], [.6, APRI], [1, TERRA]]); glow(540, 900, 900, CREAM, 1); });
  layer(.4, () => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * .16 + Math.sin(t * .6 + i) * .02; ctx.fillStyle = rgba(CREAM, .1); ctx.beginPath(); ctx.moveTo(540, 700); ctx.lineTo(540 + Math.cos(a - .03) * 2400, 700 - Math.sin(a - .03) * -2400); ctx.lineTo(540 + Math.cos(a + .03) * 2400, 700 - Math.sin(a + .03) * -2400); ctx.fill(); } ctx.restore(); });
  [[.5, 3, mix(TERRA, WINE, .2)], [.75, 2, WINE], [1, 1, mix(WINE, INK, .3)]].forEach(([d, sc, col], li) => layer(d, () => {
    const n = 2 * sc + 1, w = W / (n - 1) * 1.05; paper(() => { ctx.rect(-600, -600, W + 1200, H + 1200); for (let i = 0; i < n; i++) archPath(540 + (i - (n - 1) / 2) * w, 1500 + li * 140, w * .72, 900 / sc + 300); }, col, { rule: 'evenodd', sh: 1 }); }));
});
// 9 · "whoever holds fast to istighfar" — the key again, ringed by the seven bands
shot(17.95, 19.55, [0, 0, 1.15, 0, 0, 1.0], 'flash', (t) => {
  layer(.2, () => { bg(DUSK_BG); glow(540, 900, 900, TERRA, .3); });
  layer(.6, () => mandala(t - 17.95 + 3.2, 540, 900, 1, t * .2));
  layer(1, () => key(540, 700, .9, Math.sin(t * 1.5) * .04, .8));
});
// 10 · "relief from every worry" — heavy clouds pull apart to a clear dawn
shot(19.55, 22.12, [0, 0, 1.0, 0, -30, 1.1], 'cut', (t) => {
  const o = eio(prog(t, 20.4, 21.8));
  layer(.05, () => { bg([[0, mix(PLUM, APRI, o * .6)], [.6, mix(WINE, APRI, o)], [1, mix(WINE, CREAM, o * .7)]]); glow(540, 1150, 300 + 700 * o, CREAM, .3 + .7 * o); circ(540, 1150 + 120 * (1 - o), 110, rgba(CREAM, .3 + .7 * o)); });
  layer(.5, () => paper(() => hills(1500, 90, 2), mix(WINE, INK, .2)));
  for (let r = 0; r < 4; r++) layer(.6 + r * .2, () => { const y = 300 + r * 330, dir = r % 2 ? 1 : -1;
    cloud(540 - 420 - o * 900 * (1 + r * .3) + dir * 30, y, 1.3 - r * .05, mix(INK, PLUM, r * .2), r * 5 + 1); cloud(540 + 420 + o * 900 * (1 + r * .3) - dir * 30, y + 90, 1.3 - r * .05, mix(INK, PLUM, r * .2 + .1), r * 5 + 3); });
  layer(1.2, () => motes(t, 25, o * .6, 4));
});
// 11 · "a way out of every hardship" — narrow canyon walls part; light at the end
shot(22.12, 23.9, [0, 0, 1.0, 0, -80, 1.2], 'cut', (t) => {
  const o = eio(prog(t, 22.5, 23.5));
  layer(.05, () => { bg([[0, APRI], [1, CREAM]]); glow(540, 950, 300 + 600 * o, CREAM, 1); });
  for (let r = 0; r < 4; r++) layer(.4 + r * .25, () => { const gap = lerp(40, 260 + r * 120, o) + r * 30, col = mix(TERRA, INK, .25 + r * .2);
    paper(() => { ctx.moveTo(-500, -400); torn(540 - gap, -400, 540 - gap - 60, H + 400, r * 31, 80); ctx.lineTo(-500, H + 400); ctx.closePath(); }, col, { sh: 1.2 });
    paper(() => { ctx.moveTo(W + 500, -400); torn(540 + gap, -400, 540 + gap + 60, H + 400, r * 47, 80); ctx.lineTo(W + 500, H + 400); ctx.closePath(); }, col, { sh: 1.2 }); });
  layer(1, () => figure(540, 1560, 300, INK));
});
// 12 · "provides for him from where he never expected" — rain on dry sand; flowers rise
shot(23.9, 26.28, [0, 0, 1.05, 0, 40, 1.12], 'wipe', (t) => {
  const r = prog(t, 24.2, 25.6);
  layer(.05, () => { bg([[0, mix(DUSK, APRI, .3)], [.6, APRI], [1, SAND]]); glow(800, 500, 500, CREAM, .6); });
  layer(.3, () => { cloud(420, 420, 1.1, mix(PLUM, DUSK, .3), 3); });
  layer(.6, () => { paper(() => hills(1250, 50, 6), mix(SAND, TERRA, .35)); ctx.fillStyle = rgba(CREAM, .7); for (let i = 0; i < 60; i++) { const k = (h1(i) + t * 1.4) % 1; if (t < 24.1 + h1(i * 3)) continue; ctx.fillRect(160 + h1(i + 7) * 560, 520 + k * 760, 3, 26); } });
  layer(1, () => { paper(() => hills(1500, 30, 9), mix(SAND, TERRA, .15));
    const cols = [TERRA, WINE, APRI, DUSK, BRASS]; for (let i = 0; i < 14; i++) flower(80 + i * 70 + h1(i) * 30, 1490 - h1(i + 2) * 40, .8 + h1(i + 5) * .7, prog(t, 24.6 + h1(i + 1) * 1.2, 25.4 + h1(i + 1) * 1.2), cols[i % 5]); });
});
// 13 · "let us seek forgiveness, and often" — lanterns rise, multiplying
shot(26.28, 28.32, [0, 0, 1.0, 0, -100, 1.06], 'fade', (t) => {
  layer(.1, () => { bg([[0, INK], [.7, PLUM], [1, WINE]]); stars(t, .8); });
  layer(.4, () => paper(() => hills(1600, 90, 12), mix(PLUM, INK, .5)));
  for (let d = 0; d < 3; d++) layer(.5 + d * .3, () => { for (let i = 0; i < 12; i++) { const s = i * 3 + d * 50, st = 26.3 + h1(s) * 1.4, k = t - st; if (k < 0) continue; lantern(80 + h1(s + 1) * 920 + Math.sin(t + s) * 20, 1650 - k * (180 + d * 90) - h1(s + 2) * 100, .5 + d * .35, t, Math.min(1, k * 2)); } });
});
// 14 · "I ask Allah to ease our affairs" — the corridor's doors open one after another
shot(28.32, 29.62, [0, 0, 1.0, 0, 0, 1.4], 'cut', (t) => {
  layer(.2, () => { bg(DUSK_BG); glow(540, 1100, 800, APRI, .5); });
  layer(1, () => corridor(t, prog(t, 28.35, 29.6) * 1.6, 8, eio(prog(t, 28.6, 29.62)) * .5));
});
// 15 · "make us keys to goodness" — keys everywhere, each sparking light
shot(29.62, 31.42, [0, 0, 1.0, 0, 0, 1.1], 'flash', (t) => {
  layer(.1, () => { bg([[0, PLUM], [.6, WINE], [1, TERRA]]); glow(540, 900, 900, APRI, .5); });
  layer(.5, () => { for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2 + t * .35, R = 420 + (i % 2) * 120, k = eo(prog(t, 29.7 + i * .05, 30.3 + i * .05)); key(540 + Math.cos(a) * R * k, 900 + Math.sin(a) * R * .9 * k, .28, a + Math.PI / 2, .5, i % 3 ? BRASS : '#EBCB86'); } });
  layer(1, () => key(540, 640, .85, 0, 1));
});
// 16 · "and locks against evil" — a dark door swings shut and locks; only the key remains
shot(31.42, 32.66, [0, 0, 1.15, 0, 0, 1.0], 'cut', (t) => {
  const c = eo(prog(t, 31.42, 31.58));
  layer(.2, () => bg([[0, INK], [1, PLUM]]));
  layer(1, () => { door(540, 1700, 620, 1150, 1 - c, 1); if (c >= 1) glow(540, 1700 - 1150 * .45, 260, APRI, .7 * (1 - prog(t, 31.6, 32.3))); });
});

/* ---------- words: a torn cream paper strip near the bottom ---------- */
const CUES = [
  [0.0, 2.28, 'أستغفرُ الله', 'I seek Allah’s forgiveness'],
  [2.28, 4.0, 'أستغفرُ الله *وأتوبُ* *إليه*', 'I seek Allah’s forgiveness, and turn to Him'],
  [4.04, 5.5, 'ما *فوائدُ* الاستغفار؟', 'What are the benefits of istighfār?'],
  [5.64, 7.45, 'يقول *ابنُ* *كثير* رحمه الله:', 'Ibn Kathīr, may Allah have mercy on him, said:'],
  [7.64, 9.2, '«من *لزِمَ* الاستغفار', '“Whoever holds fast to istighfār,'],
  [9.36, 11.1, 'يسّر الله عليه *رزقَه*', 'Allah eases his provision,'],
  [11.32, 13.2, 'وسهّل الله عليه *أمرَه*', 'makes his affairs easy,'],
  [13.44, 16.0, 'وحفِظ الله له *قوّتَه* وشأنَه»', 'and preserves his strength and his standing.”'],
  [16.04, 17.92, 'ويقول الرسول ﷺ:', 'And the Messenger ﷺ said:'],
  [17.96, 19.45, '«من *لزِمَ* الاستغفار', '“Whoever holds fast to istighfār,'],
  [19.6, 22.1, 'جعل الله له من كلِّ همٍّ *فرجًا*', 'Allah grants him relief from every worry,'],
  [22.16, 23.85, 'ومن كلِّ ضيقٍ *مخرجًا*', 'a way out of every hardship,'],
  [23.92, 26.2, 'ورزقه من حيثُ *لا* *يحتسب*»', 'and provides for him from where he never expected.”'],
  [26.32, 28.25, 'نستغفر *ونُكثر* من الاستغفار', 'So let us seek forgiveness, and do it often.'],
  [28.36, 29.6, 'أسأل الله أن *ييسّر* أمورنا', 'I ask Allah to ease our affairs,'],
  [29.62, 31.3, 'وأن يجعلنا وإياكم *مفاتيحَ* للخير', 'and to make us and you keys to goodness,'],
  [31.42, 32.66, '*مغاليقَ* للشر', 'and locks against evil.'],
];
function words(t) {
  const C = CUES.find(c => t >= c[0] && t < c[1] + .12); if (!C) return;
  const [s, e, ar, en] = C, a = eo(prog(t, s, s + .25)) * (1 - prog(t, e, e + .12)), sl = (1 - eo(prog(t, s, s + .35)));
  // paper strip (persistent, slightly tilted), re-cut each cue
  const y0 = 1495, y1 = 1700, seed = Math.floor(s * 10);
  const sa = eo(prog(t, 0, .5)) * (1 - prog(t, END - .5, END));
  ctx.save(); ctx.translate(540, 1600); ctx.rotate(-.012); ctx.translate(-540, -1600); ctx.globalAlpha = sa;
  paper(() => { ctx.moveTo(40, y0); torn(40, y0, 1040, y0, seed, 9); torn(1040, y0, 1040, y1, seed + 5, 9); torn(1040, y1, 40, y1, seed + 9, 9); ctx.closePath(); }, CREAM, { sh: 1.2, grain: .12, edge: 0 });
  ctx.globalAlpha = sa * a; ctx.direction = 'rtl'; ctx.textAlign = 'right'; ctx.textBaseline = 'alphabetic';
  const ws = ar.split(' '); let size = 72, wd, tot;
  for (;;) { ctx.font = `700 ${size}px Messiri`; wd = ws.map(w => ctx.measureText(w.replace(/\*/g, '')).width); tot = wd.reduce((x, y) => x + y, 0) + size * .26 * (ws.length - 1); if (tot < 900 || size <= 44) break; size -= 2; }
  let x = 540 + tot / 2; const ya = 1600 + sl * 16, kk = eo(prog(t, s + .2, s + .6));
  ws.forEach((w, i) => { const k = w.includes('*'); ctx.fillStyle = k ? mix(INK, TERRA, kk) : INK; ctx.fillText(w.replace(/\*/g, ''), x, ya); if (k && kk > 0) { ctx.fillStyle = rgba(TERRA, .9 * kk); ctx.fillRect(x - wd[i], ya + 12, wd[i] * kk, 5); } x -= wd[i] + size * .26; });
  ctx.direction = 'ltr'; ctx.textAlign = 'center'; let es = 40; ctx.font = `italic 500 ${es}px Cormorant`; while (ctx.measureText(en).width > 900 && es > 30) { es -= 2; ctx.font = `italic 500 ${es}px Cormorant`; }
  ctx.fillStyle = rgba(WINE, .85); ctx.fillText(en, 540, 1665 + sl * 10);
  ctx.restore();
}

/* ---------- frame ---------- */
function drawShot(S, t) { const p = eio(prog(t, S.s, S.e)), c = S.cam; CAM.x = lerp(c[0], c[3], p); CAM.y = lerp(c[1], c[4], p); CAM.z = lerp(c[2], c[5], p); S.draw(t); }
function render(t) {
  ctx = main.getContext('2d'); shake(t);
  const i = Math.max(0, SHOTS.findIndex(S => t >= S.s && t < S.e)), S = SHOTS[t >= END ? SHOTS.length - 1 : i], lt = t - S.s;
  ctx.save(); drawShot(S, t); ctx.restore();
  if (i > 0 && (S.tin === 'fade' || S.tin === 'wipe') && lt < .6) { const prev = SHOTS[i - 1]; ctx = bctx; ctx.save(); drawShot(prev, Math.min(t, prev.e - .001)); ctx.restore(); ctx = main.getContext('2d');
    if (S.tin === 'fade') { ctx.save(); ctx.globalAlpha = 1 - eio(prog(lt, 0, .6)); ctx.drawImage(buf, 0, 0); ctx.restore(); }
    else { const ex = lerp(-200, W + 200, eio(prog(lt, 0, .6))); ctx.save(); ctx.beginPath(); ctx.moveTo(W + 400, -100); torn(ex + 120, -100, ex - 120, H + 100, 77, 50); ctx.lineTo(W + 400, H + 100); ctx.closePath();
      ctx.shadowColor = 'rgba(18,6,18,.6)'; ctx.shadowBlur = 40; ctx.shadowOffsetX = -14; ctx.fillStyle = CREAM; ctx.fill(); ctx.shadowColor = 'transparent'; ctx.clip(); ctx.drawImage(buf, 0, 0); ctx.restore(); } }
  if (S.tin === 'flash') { const k = 1 - eo(prog(lt, 0, .4)); if (k > 0) { ctx.fillStyle = rgba(CREAM, k * .9); ctx.fillRect(0, 0, W, H); } }
  if (S.tin === 'black') { const k = 1 - eio(prog(lt, 0, .6)); if (k > 0) { ctx.fillStyle = rgba(INK, k); ctx.fillRect(0, 0, W, H); } }
  // vignette + grain
  const v = ctx.createRadialGradient(W / 2, H * .45, H * .3, W / 2, H * .45, H * .85); v.addColorStop(0, 'rgba(20,8,20,0)'); v.addColorStop(1, 'rgba(20,8,20,.55)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  if (!PAT) PAT = ctx.createPattern(tex, 'repeat'); ctx.save(); ctx.globalAlpha = .05; ctx.globalCompositeOperation = 'overlay'; ctx.translate((t * 97) % 256, (t * 61) % 256); ctx.fillStyle = PAT; ctx.fillRect(-256, -256, W + 512, H + 512); ctx.restore();
  words(t);
  const out = eio(prog(t, END - .45, END)); if (out > 0) { ctx.fillStyle = `rgba(0,0,0,${out})`; ctx.fillRect(0, 0, W, H); }
}
window.render = render; window.DURATION = END;
window.ready = Promise.all(['700 60px Messiri', 'italic 500 40px Cormorant'].map(f => document.fonts.load(f))).then(() => document.fonts.ready);
if (!location.search.includes('render')) window.ready.then(() => { const a = new Audio('final_audio.m4a'); a.play().catch(() => {}); const t0 = performance.now(); (function loop() { render(((performance.now() - t0) / 1000) % END); requestAnimationFrame(loop); })(); });
else document.body.classList.add('render');
