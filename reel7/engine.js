/* =====================================================================
   IDENTITY — five colours only (mixes between them allowed)
   ===================================================================== */
const G = '#1F3B34', GOLD = '#D4B892', IV = '#F5EFE6', BR = '#8C7861', CH = '#171C1B';
const W = 1080, H = 1920; let OFF = 0, END = 60;
const main = document.getElementById('c');
let ctx = main.getContext('2d');
const buf = document.createElement('canvas'); buf.width = W; buf.height = H;
const bctx = buf.getContext('2d');

const RGB = c => c[0] === '#' ? [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)) : c.match(/[\d.]+/g).slice(0, 3).map(Number);
function mix(a, b, t = 0, al = 1) { const A = RGB(a), B = RGB(b); return `rgba(${A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(',')},${al})`; }
const rgba = (c, al) => mix(c, c, 0, al);

/* ===================== math ===================== */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, s, e) => clamp((t - s) / (e - s));
const eo = x => 1 - Math.pow(1 - x, 3);
const ei = x => x * x * x;
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const ss = x => x * x * (3 - 2 * x);
const lerp = (a, b, x) => a + (b - a) * x;
function h1(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function noise1(x) { const i = Math.floor(x), f = x - i; return lerp(h1(i), h1(i + 1), ss(f)) * 2 - 1; }

/* ===================== camera & shake ===================== */
const CAM = { x: 0, y: 0, z: 1, sx: 0, sy: 0, r: 0 };
const SHAKES = [];
function shake(t) {
  let a = 0; for (const [s, k] of SHAKES) if (t >= s) a += k * Math.exp(-(t - s) * 5) * (t - s < 1.2 ? 1 : 0);
  CAM.sx = noise1(t * 28) * 22 * a; CAM.sy = noise1(t * 31 + 9) * 22 * a; CAM.r = noise1(t * 19 + 3) * .012 * a;
}
// depth: 0 = fixed to screen, 1 = full camera move; >1 = foreground
function layer(d, fn) {
  ctx.save();
  const z = 1 + (CAM.z - 1) * d;
  ctx.translate(W / 2, H / 2); ctx.rotate(CAM.r * d); ctx.scale(z, z);
  ctx.translate(-W / 2 + (CAM.x + CAM.sx) * d, -H / 2 + (CAM.y + CAM.sy) * d);
  fn(); ctx.restore();
}

/* ===================== primitives ===================== */
function P(pts, fill, stroke, lw = 3) { ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); } }
function circ(x, y, r, fill) { ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, Math.PI * 2); ctx.fillStyle = fill; ctx.fill(); }
function ell(x, y, rx, ry, fill, rot = 0) { ctx.beginPath(); ctx.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), rot, 0, Math.PI * 2); ctx.fillStyle = fill; ctx.fill(); }
function glow(x, y, r, col, a = 1) { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, a)); g.addColorStop(.35, rgba(col, a * .35)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); }
function vgrad(y0, y1, stops) { const g = ctx.createLinearGradient(0, y0, 0, y1); stops.forEach(([o, c]) => g.addColorStop(o, c)); return g; }
function sky(stops, y0 = -400, y1 = H + 400) { ctx.fillStyle = vgrad(y0, y1, stops); ctx.fillRect(-600, -1200, W + 1200, H + 2400); }

const STARS = Array.from({ length: 220 }, (_, i) => [h1(i * 3.1) * (W + 600) - 300, h1(i * 7.7) * 1300 - 300, .6 + h1(i * 1.3) * 2.2, h1(i * 9.9) * 6]);
function stars(t, a = 1, maxY = 1100) { for (const [x, y, r, ph] of STARS) if (y < maxY) circ(x, y, r, rgba(IV, a * (.35 + .65 * (.5 + .5 * Math.sin(t * 2 + ph))))); }
function moon(x, y, r, a = 1) { glow(x, y, r * 5, GOLD, .22 * a); glow(x, y, r * 2.2, IV, .25 * a); circ(x, y, r, rgba(IV, a)); circ(x + r * .25, y - r * .15, r * .18, rgba(GOLD, .25 * a)); circ(x - r * .3, y + r * .3, r * .12, rgba(GOLD, .2 * a)); }

function dune(base, amp, col, seed, x0 = -700, x1 = W + 700, bottom = H + 1400) {
  ctx.beginPath(); ctx.moveTo(x0, bottom);
  for (let x = x0; x <= x1; x += 20) { const y = base - amp * (.55 * Math.sin(x * .0042 + seed) + .3 * Math.sin(x * .011 + seed * 2.3) + .15 * Math.sin(x * .023 + seed * 5)); ctx.lineTo(x, y); }
  ctx.lineTo(x1, bottom); ctx.closePath(); ctx.fillStyle = col; ctx.fill();
}
function duneY(x, base, amp, seed) { return base - amp * (.55 * Math.sin(x * .0042 + seed) + .3 * Math.sin(x * .011 + seed * 2.3) + .15 * Math.sin(x * .023 + seed * 5)); }

// dust / embers / motes
function motes(t, n, col, a, area, speed = 20, seed = 1, rise = 0) {
  const [x0, y0, w, h] = area;
  for (let i = 0; i < n; i++) {
    const s = seed * 100 + i;
    const x = x0 + ((h1(s) * w + t * speed * (.5 + h1(s + 1))) % w);
    const y = y0 + ((h1(s + 2) * h - t * rise * (.5 + h1(s + 3))) % h + h) % h;
    circ(x, y, 1 + h1(s + 4) * 2.5, rgba(col, a * (.4 + .6 * Math.abs(Math.sin(t * 1.5 + s)))));
  }
}

/* ===================== characters ===================== */
// faceless figure. y = feet. face: 'shadow' | 'band' (gold band, for named people)
function person(x, y, h, o = {}) {
  const { robe = IV, cloak = null, turban = IV, face = 'shadow', rim = 0, rimCol = GOLD, walk = null, crown = false, arms = 'down', sway = 0, patch = false, run = false } = o;
  const lit = rim || 1;
  const hr = h * .072, hy = y - h * .905, sh = y - h * .79, shw = h * .12, hem = y - (run ? h * .2 : h * .03), hw = h * .19;
  const sw = Math.sin(sway) * h * .015, step = walk !== null ? Math.sin(walk) : 0, lean = run ? -h * .07 : 0;
  const robeFill = (c, x0, x1) => { const g = ctx.createLinearGradient(x0, 0, x1, 0); g.addColorStop(lit > 0 ? 0 : 1, mix(c, CH, .42)); g.addColorStop(.55, c); g.addColorStop(lit > 0 ? 1 : 0, mix(c, IV, .12)); return g; };
  // legs (visible when running) / feet
  ctx.lineCap = 'round';
  if (run) { ctx.strokeStyle = mix(CH, BR, .2); ctx.lineWidth = h * .045;
    [[1, step], [-1, -step]].forEach(([d, k]) => { ctx.beginPath(); ctx.moveTo(x + lean * .3 + d * h * .03, hem - h * .05); ctx.lineTo(x + k * h * .14, y - h * .1 + Math.max(0, -k) * h * .05); ctx.lineTo(x + k * h * .2 - h * .03, y - Math.max(0, k) * h * .06); ctx.stroke(); }); }
  else if (walk !== null) { ell(x - h * .05 + step * h * .04, y, h * .045, h * .014, CH); ell(x + h * .05 - step * h * .04, y, h * .045, h * .014, CH); }
  // back panels of the cloak
  if (cloak) { ctx.fillStyle = robeFill(cloak, x - hw * 1.3, x + hw * 1.3);
    ctx.beginPath(); ctx.moveTo(x - shw * 1.05 + lean, sh); ctx.quadraticCurveTo(x - hw * 1.25, y - h * .4, x - hw * 1.2 + sw, hem); ctx.lineTo(x + hw * 1.2 + sw, hem); ctx.quadraticCurveTo(x + hw * 1.25, y - h * .4, x + shw * 1.05 + lean, sh); ctx.closePath(); ctx.fill(); }
  // arms behind for running
  const sleeve = (sx, sy, ex, ey) => { ctx.strokeStyle = cloak || robe; ctx.lineWidth = h * .055; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.stroke(); circ(ex, ey + h * .01, h * .022, mix(CH, BR, .3)); };
  if (run) { sleeve(x + lean - shw * .6, sh + h * .05, x + lean - shw - step * h * .12, sh + h * .28); }
  // robe body
  ctx.fillStyle = robeFill(robe, x - hw, x + hw);
  ctx.beginPath(); ctx.moveTo(x - shw + lean, sh + h * .02); ctx.quadraticCurveTo(x - shw * .9 + lean, sh - h * .03, x + lean, sh - h * .035); ctx.quadraticCurveTo(x + shw * .9 + lean, sh - h * .03, x + shw + lean, sh + h * .02);
  ctx.quadraticCurveTo(x + hw * .95, y - h * .45, x + hw + sw + step * h * .02, hem); ctx.quadraticCurveTo(x + sw, hem + h * .012, x - hw + sw - step * h * .02, hem); ctx.quadraticCurveTo(x - hw * .95, y - h * .45, x - shw + lean, sh + h * .02); ctx.fill();
  if (patch) { ctx.fillStyle = mix(robe, CH, .3); ctx.fillRect(x + hw * .2, y - h * .32, hw * .35, h * .08); ctx.fillRect(x - hw * .55, y - h * .56, hw * .3, h * .07); }
  // belt / sash
  ctx.fillStyle = mix(robe, CH, .4); ctx.fillRect(x - hw * .72 + lean * .6, y - h * .5, hw * 1.44, h * .022);
  // front panels of the cloak (open)
  if (cloak) { ctx.fillStyle = robeFill(cloak, x - hw * 1.3, x + hw * 1.3);
    [-1, 1].forEach(d => { ctx.beginPath(); ctx.moveTo(x + d * shw * 1.05 + lean, sh); ctx.quadraticCurveTo(x + d * hw * 1.25, y - h * .4, x + d * hw * 1.2 + sw, hem); ctx.lineTo(x + d * hw * .55 + sw, hem); ctx.quadraticCurveTo(x + d * hw * .45, y - h * .5, x + d * shw * .45 + lean, sh - h * .01); ctx.closePath(); ctx.fill(); }); }
  // arms
  if (arms === 'down' && !run) { sleeve(x - shw * .95 + lean, sh + h * .03, x - hw * .95, y - h * .46); sleeve(x + shw * .95 + lean, sh + h * .03, x + hw * .95, y - h * .46); }
  if (arms === 'up') { sleeve(x - shw * .9, sh + h * .03, x - shw * 1.6, sh - h * .18); sleeve(x + shw * .9, sh + h * .03, x + shw * 1.6, sh - h * .18); }
  if (arms === 'lamp') { sleeve(x - shw * .95, sh + h * .03, x - hw * .95, y - h * .46); sleeve(x + shw * .9, sh + h * .03, x + hw * 1.25, y - h * .5); }
  if (run) sleeve(x + lean + shw * .6, sh + h * .05, x + lean + shw + step * h * .12, sh + h * .26);
  // neck & head
  ctx.fillStyle = mix(CH, BR, .2); ctx.fillRect(x + lean - hr * .45, hy + hr * .6, hr * .9, h * .05);
  circ(x + lean, hy, hr, mix(CH, BR, .28));
  if (face === 'band') { ctx.fillStyle = GOLD; ctx.fillRect(x + lean - hr * 1.02, hy - hr * .2, hr * 2.04, hr * .55); }
  if (turban) { ell(x + lean, hy - hr * .5, hr * 1.12, hr * .66, turban); ctx.strokeStyle = mix(turban, CH, .2); ctx.lineWidth = Math.max(1, h * .004); ctx.beginPath(); ctx.ellipse(x + lean, hy - hr * .45, hr * 1.05, hr * .4, -.15, Math.PI * .1, Math.PI * .9); ctx.stroke(); }
  if (crown) drawCrown(x + lean, hy - hr * .95, hr * 1.7);
  // rim light on the side facing the light
  if (rim) {
    ctx.save(); ctx.strokeStyle = rgba(rimCol, .9); ctx.lineWidth = Math.max(2, h * .007);
    const ex = cloak ? hw * 1.2 : hw, sx2 = cloak ? shw * 1.05 : shw;
    ctx.beginPath(); ctx.moveTo(x + rim * sx2 + lean, sh + h * .02); ctx.quadraticCurveTo(x + rim * ex * 1.04, y - h * .42, x + rim * ex + sw, hem); ctx.stroke();
    ctx.beginPath(); ctx.arc(x + lean, hy, hr * 1.03, rim > 0 ? -1.3 : Math.PI - 1.3, rim > 0 ? 1.3 : Math.PI + 1.3); ctx.stroke();
    ctx.restore();
  }
}
function drawCrown(x, by, w) {
  const h = w * .6;
  P([[x - w / 2, by], [x - w / 2, by - h], [x - w / 4, by - h * .45], [x, by - h * 1.1], [x + w / 4, by - h * .45], [x + w / 2, by - h], [x + w / 2, by]], GOLD);
  circ(x, by - h * .3, w * .07, CH);
}
function baby(x, y, s, light = GOLD) {
  ell(x, y, 90 * s, 46 * s, IV); ell(x - 20 * s, y + 8 * s, 70 * s, 26 * s, mix(IV, BR, .15));
  circ(x + 72 * s, y - 10 * s, 34 * s, mix(CH, BR, .25)); ell(x + 72 * s, y - 24 * s, 36 * s, 22 * s, IV);
  ctx.strokeStyle = rgba(light, .7); ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(x, y, 90 * s, 46 * s, 0, Math.PI * 1.05, Math.PI * 1.95); ctx.stroke();
}
function cradle(x, y, s, col = BR) {
  ctx.strokeStyle = col; ctx.lineWidth = 12 * s; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.arc(x, y - 260 * s, 300 * s, Math.PI * .32, Math.PI * .68); ctx.stroke();
  P([[x - 150 * s, y - 120 * s], [x + 150 * s, y - 120 * s], [x + 130 * s, y - 30 * s], [x - 130 * s, y - 30 * s]], col);
}
function medallion(x, y, r, name, sub, a = 1) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha *= a;
  glow(x, y, r * 3, GOLD, .45);
  circ(x, y, r, GOLD); circ(x, y, r * .86, mix(GOLD, BR, .25));
  ctx.strokeStyle = IV; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, r * .8, 0, Math.PI * 2); ctx.stroke();
  ctx.fillStyle = IV; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'rtl';
  let fs = r * .3; ctx.font = `700 ${fs}px Amiri`; while (ctx.measureText(name).width > r * 1.45 && fs > 10) { fs -= 1; ctx.font = `700 ${fs}px Amiri`; } ctx.fillText(name, x, y - r * .1);
  ctx.font = `700 ${r * .22}px Amiri`; ctx.fillText(sub, x, y + r * .36);
  ctx.restore();
}

/* ===================== props ===================== */
function lamp(x, y, s, t, on = 1) {
  // oil lamp (sirāj)
  P([[x - 70 * s, y], [x + 50 * s, y], [x + 95 * s, y - 28 * s], [x + 40 * s, y - 40 * s], [x - 60 * s, y - 38 * s]], GOLD);
  ell(x - 10 * s, y - 40 * s, 52 * s, 12 * s, mix(GOLD, BR, .4));
  ctx.strokeStyle = GOLD; ctx.lineWidth = 8 * s; ctx.beginPath(); ctx.arc(x - 85 * s, y - 22 * s, 20 * s, Math.PI * .5, Math.PI * 1.5); ctx.stroke();
  if (on > 0) {
    const f = 1 + .08 * noise1(t * 9) + .05 * Math.sin(t * 23);
    glow(x + 88 * s, y - 70 * s, 520 * s * on, GOLD, .5 * on);
    ctx.save(); ctx.globalAlpha *= on;
    P([[x + 74 * s, y - 32 * s], [x + 88 * s + noise1(t * 6) * 6 * s, y - (32 + 80 * f) * s], [x + 102 * s, y - 32 * s]], GOLD);
    P([[x + 81 * s, y - 32 * s], [x + 88 * s, y - (32 + 45 * f) * s], [x + 95 * s, y - 32 * s]], IV);
    ctx.restore();
  }
}
function hourglass(x, y, s, sand, t, falling = true) {
  // sand: 0..1 moved to bottom
  const w = 210 * s, h = 330 * s;
  ctx.fillStyle = BR; ctx.fillRect(x - w - 30 * s, y - h - 40 * s, (w + 30 * s) * 2, 40 * s); ctx.fillRect(x - w - 30 * s, y + h, (w + 30 * s) * 2, 40 * s);
  [[-1], [1]].forEach(([d]) => { ctx.fillStyle = BR; ctx.fillRect(x + d * (w + 8 * s) - 12 * s, y - h, 24 * s, h * 2); });
  // glass
  const glass = [[x - w, y - h], [x + w, y - h], [x + 14 * s, y], [x + w, y + h], [x - w, y + h], [x - 14 * s, y]];
  P(glass, rgba(IV, .08), rgba(IV, .55), 4 * s);
  // top sand
  const top = (1 - sand) * (h - 30 * s);
  if (top > 2) { const k = top / h; P([[x - w * k * .95, y - top], [x + w * k * .95, y - top], [x + 6 * s, y - 6 * s], [x - 6 * s, y - 6 * s]], GOLD); }
  // bottom pile
  const bh = sand * (h * .62);
  if (bh > 1) P([[x - w + 8 * s, y + h - 2], [x + w - 8 * s, y + h - 2], [x + w * .2, y + h - bh], [x - w * .2, y + h - bh]], GOLD);
  if (falling && sand < 1) { ctx.fillStyle = GOLD; ctx.fillRect(x - 3 * s, y, 6 * s, h - bh); for (let i = 0; i < 6; i++) circ(x + noise1(t * 7 + i) * 4 * s, y + ((t * 900 + i * 60) % (h - bh)), 3 * s, IV); }
  // glass highlight
  ctx.strokeStyle = rgba(IV, .35); ctx.lineWidth = 6 * s; ctx.beginPath(); ctx.moveTo(x - w * .7, y - h * .85); ctx.lineTo(x - w * .25, y - h * .3); ctx.stroke();
}
function balance(x, y, s, ang, glowA = 0) {
  if (glowA > 0) glow(x, y, 700 * s, GOLD, .35 * glowA);
  ctx.fillStyle = BR; ctx.fillRect(x - 14 * s, y, 28 * s, 820 * s);
  P([[x - 170 * s, y + 860 * s], [x + 170 * s, y + 860 * s], [x + 70 * s, y + 800 * s], [x - 70 * s, y + 800 * s]], BR);
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
  ctx.fillStyle = GOLD; ctx.fillRect(-430 * s, -10 * s, 860 * s, 20 * s);
  ctx.restore();
  circ(x, y, 30 * s, GOLD); circ(x, y, 14 * s, CH);
  [-1, 1].forEach(d => {
    const px = x + Math.cos(ang) * 420 * s * d, py = y + Math.sin(ang) * 420 * s * d;
    ctx.strokeStyle = rgba(GOLD, .85); ctx.lineWidth = 3 * s;
    ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px - 120 * s, py + 330 * s); ctx.moveTo(px, py); ctx.lineTo(px + 120 * s, py + 330 * s); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(px, py + 330 * s, 150 * s, 46 * s, 0, 0, Math.PI); ctx.fillStyle = GOLD; ctx.fill();
    ell(px, py + 330 * s, 150 * s, 14 * s, mix(GOLD, BR, .4));
  });
}
function palace(x, y, s, col, domeCol) {
  const w = 300 * s, h = 320 * s;
  ctx.fillStyle = col; ctx.fillRect(x - w, y - h, w * 2, h);
  ctx.beginPath(); ctx.ellipse(x, y - h, 170 * s, 210 * s, 0, Math.PI, 0); ctx.fillStyle = domeCol; ctx.fill();
  ctx.fillStyle = domeCol; ctx.fillRect(x - 5 * s, y - h - 290 * s, 10 * s, 90 * s); circ(x, y - h - 300 * s, 12 * s, domeCol);
  [-1, 1].forEach(d => { const tx = x + d * (w + 40 * s); ctx.fillStyle = col; ctx.fillRect(tx - 34 * s, y - h - 260 * s, 68 * s, h + 260 * s); ctx.beginPath(); ctx.ellipse(tx, y - h - 260 * s, 34 * s, 70 * s, 0, Math.PI, 0); ctx.fillStyle = domeCol; ctx.fill(); });
  for (let i = -2; i <= 2; i++) { const ax = x + i * 105 * s; ctx.fillStyle = mix(col, CH, .45); ctx.beginPath(); ctx.moveTo(ax - 34 * s, y); ctx.lineTo(ax - 34 * s, y - 150 * s); ctx.ellipse(ax, y - 150 * s, 34 * s, 44 * s, 0, Math.PI, 0); ctx.lineTo(ax + 34 * s, y); ctx.fill(); }
}
function palm(x, y, s, col, t) {
  ctx.strokeStyle = col; ctx.lineWidth = 22 * s; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + 40 * s, y - 250 * s, x + 20 * s, y - 480 * s); ctx.stroke();
  const tx = x + 20 * s, ty = y - 480 * s;
  for (let i = 0; i < 7; i++) {
    const a = -Math.PI / 2 + (i - 3) * .48 + Math.sin(t * 1.3 + i) * .05;
    const ex = tx + Math.cos(a) * 230 * s, ey = ty + Math.sin(a) * 120 * s + 90 * s;
    ctx.lineWidth = 16 * s; ctx.beginPath(); ctx.moveTo(tx, ty); ctx.quadraticCurveTo(tx + Math.cos(a) * 150 * s, ty + Math.sin(a) * 170 * s - 40 * s, ex, ey); ctx.stroke();
  }
}
function tent(x, y, s, col) {
  P([[x - 300 * s, y], [x, y - 300 * s], [x + 300 * s, y]], col);
  P([[x - 330 * s, y], [x - 300 * s, y], [x - 120 * s, y - 180 * s]], mix(col, CH, .3));
  P([[x - 50 * s, y], [x, y - 170 * s], [x + 50 * s, y]], CH);
  ctx.strokeStyle = mix(col, CH, .3); ctx.lineWidth = 6 * s; ctx.beginPath(); ctx.moveTo(x, y - 300 * s); ctx.lineTo(x, y - 360 * s); ctx.stroke();
}
function campfire(x, y, s, t, k = 1) {
  if (k <= 0) { ell(x, y, 60 * s, 14 * s, mix(CH, BR, .4)); return; }
  glow(x, y - 40 * s, 700 * s * k, GOLD, .5 * k);
  ctx.strokeStyle = BR; ctx.lineWidth = 14 * s; ctx.beginPath(); ctx.moveTo(x - 60 * s, y); ctx.lineTo(x + 50 * s, y - 20 * s); ctx.moveTo(x + 60 * s, y); ctx.lineTo(x - 50 * s, y - 20 * s); ctx.stroke();
  for (let i = 0; i < 3; i++) { const f = (1 + .2 * noise1(t * 8 + i * 3)) * k; P([[x - (40 - i * 10) * s, y - 10 * s], [x + noise1(t * 5 + i) * 15 * s, y - (150 - i * 35) * f * s], [x + (40 - i * 10) * s, y - 10 * s]], i === 2 ? IV : i ? GOLD : mix(GOLD, BR, .4)); }
  motes(t, 16, GOLD, .9 * k, [x - 80 * s, y - 520 * s, 160 * s, 500 * s], 6, 7, 110);
}
function flameSea(t, y, k = 1) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.filter = 'blur(5px)';
  const rows = [[44, 1.25, mix(BR, GOLD, .35, .55), 0], [34, 1.0, mix(GOLD, BR, .2, .6), 40], [26, .7, rgba(GOLD, .7), 80], [20, .42, rgba(IV, .55), 120]];
  rows.forEach(([n, hk, col, dy], r) => {
    for (let i = 0; i < n; i++) {
      const x = -150 + (i + .5 * (r % 2)) * (W + 300) / n, w = (W + 300) / n * 1.6;
      const hh = (260 + 140 * noise1(i * .9 + t * (2.4 + r * .4) + r * 7)) * hk * k * (.6 + .5 * h1(i + r * 50));
      const swy = noise1(t * 3.1 + i * 1.7 + r) * 40;
      const by = y + dy;
      ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x - w, by + 60);
      ctx.bezierCurveTo(x - w * .9, by - hh * .5, x - w * .15 + swy * .6, by - hh * .7, x + swy, by - hh);
      ctx.bezierCurveTo(x + w * .15 + swy * .6, by - hh * .7, x + w * .9, by - hh * .5, x + w, by + 60); ctx.fill();
    }
  });
  ctx.restore();
  ctx.fillStyle = vgrad(y + 60, y + 700, [[0, rgba(GOLD, .9)], [1, mix(GOLD, IV, .5)]]); ctx.fillRect(-300, y + 60, W + 600, 1400);
}
function grave(x, y, s, col, stone) {
  ell(x, y, 220 * s, 46 * s, col);
  ctx.beginPath(); ctx.ellipse(x, y, 210 * s, 70 * s, 0, Math.PI, 0); ctx.fillStyle = col; ctx.fill();
  ctx.fillStyle = stone; ctx.beginPath(); ctx.moveTo(x - 200 * s, y); ctx.lineTo(x - 200 * s, y - 120 * s); ctx.ellipse(x - 170 * s, y - 120 * s, 30 * s, 26 * s, 0, Math.PI, 0); ctx.lineTo(x - 140 * s, y); ctx.fill();
}
function gate(x, y, s, close, col, dark) {
  const w = 260 * s, h = 640 * s;
  // opening light
  ctx.fillStyle = dark; ctx.fillRect(x - w, y - h, w * 2, h);
  // doors
  const dw = w * close;
  ctx.fillStyle = mix(BR, CH, .3); ctx.fillRect(x - w, y - h, dw, h); ctx.fillRect(x + w - dw, y - h, dw, h);
  ctx.strokeStyle = rgba(GOLD, .5); ctx.lineWidth = 4 * s; for (let i = 1; i < 5; i++) { ctx.beginPath(); ctx.moveTo(x - w, y - h * i / 5); ctx.lineTo(x - w + dw, y - h * i / 5); ctx.moveTo(x + w, y - h * i / 5); ctx.lineTo(x + w - dw, y - h * i / 5); ctx.stroke(); }
  // arch frame
  ctx.fillStyle = col;
  ctx.beginPath(); ctx.moveTo(x - w - 120 * s, y); ctx.lineTo(x - w - 120 * s, y - h - 40 * s); ctx.ellipse(x, y - h - 40 * s, w + 120 * s, 300 * s, 0, Math.PI, 0); ctx.lineTo(x + w + 120 * s, y);
  ctx.lineTo(x + w, y); ctx.lineTo(x + w, y - h); ctx.ellipse(x, y - h, w, 220 * s, 0, 0, Math.PI, true); ctx.lineTo(x - w, y); ctx.closePath(); ctx.fill();
  // top of the opening (inside arch) — dark/light
  ctx.beginPath(); ctx.ellipse(x, y - h, w, 220 * s, 0, Math.PI, 0); ctx.fillStyle = dark; ctx.fill();
  if (close > 0) { ctx.save(); ctx.beginPath(); ctx.ellipse(x, y - h, w, 220 * s, 0, Math.PI, 0); ctx.clip(); ctx.fillStyle = mix(BR, CH, .3); ctx.fillRect(x - w, y - h - 230 * s, dw, 230 * s); ctx.fillRect(x + w - dw, y - h - 230 * s, dw, 230 * s); ctx.restore(); }
}
function crowd(y0, y1, n, t, col, seed = 3) {
  for (let i = 0; i < n; i++) {
    const k = h1(i * 1.7 + seed), y = lerp(y0, y1, Math.pow(h1(i * 3.3 + seed), 1.6)), sc = lerp(.25, 1, (y - y0) / (y1 - y0));
    const x = h1(i * 5.1 + seed) * (W + 400) - 200;
    const hh = 70 * sc;
    P([[x - hh * .15, y - hh * .8], [x + hh * .15, y - hh * .8], [x + hh * .2, y], [x - hh * .2, y]], col);
    circ(x, y - hh * .9, hh * .09, col);
  }
}
function lightRays(x, y, n, len, col, a, t, spread = 1.2, base = Math.PI / 2) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const ang = base + (i / (n - 1) - .5) * spread + Math.sin(t * .4 + i) * .02;
    const w = .025 + .02 * h1(i);
    const g = ctx.createLinearGradient(x, y, x + Math.cos(ang) * len, y + Math.sin(ang) * len);
    g.addColorStop(0, rgba(col, a * (.5 + .5 * h1(i + 4)))); g.addColorStop(1, rgba(col, 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x, y);
    ctx.lineTo(x + Math.cos(ang - w) * len, y + Math.sin(ang - w) * len); ctx.lineTo(x + Math.cos(ang + w) * len, y + Math.sin(ang + w) * len); ctx.fill();
  }
  ctx.restore();
}
function footprints(x0, y0, x1, y1, n, col, a = 1) {
  for (let i = 0; i < n; i++) { const k = i / (n - 1); const sc = lerp(1, .3, k); const x = lerp(x0, x1, k) + (i % 2 ? 14 : -14) * sc, y = lerp(y0, y1, Math.pow(k, .7)); ell(x, y, 14 * sc, 6 * sc, rgba(col, a)); }
}
function caravan(x, y, s, t, n = 5, col = CH) {
  for (let i = 0; i < n; i++) {
    const cx = x + i * 150 * s, b = Math.sin(t * 4 + i) * 3 * s;
    // camel silhouette
    ctx.fillStyle = col;
    ell(cx, y - 70 * s + b, 55 * s, 28 * s, col); ell(cx - 10 * s, y - 95 * s + b, 22 * s, 20 * s, col);
    ctx.strokeStyle = col; ctx.lineWidth = 9 * s; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(cx + 45 * s, y - 80 * s + b); ctx.quadraticCurveTo(cx + 80 * s, y - 110 * s + b, cx + 82 * s, y - 135 * s + b); ctx.stroke();
    ell(cx + 90 * s, y - 138 * s + b, 16 * s, 9 * s, col);
    ctx.lineWidth = 7 * s; const l = Math.sin(t * 4 + i) * 10 * s;
    [-30, -15, 25, 40].forEach((d, j) => { ctx.beginPath(); ctx.moveTo(cx + d * s, y - 60 * s + b); ctx.lineTo(cx + d * s + (j % 2 ? l : -l), y); ctx.stroke(); });
    // rider
    if (i % 2 === 0) { ell(cx - 5 * s, y - 120 * s + b, 13 * s, 24 * s, col); circ(cx - 5 * s, y - 150 * s + b, 10 * s, col); }
  }
}

/* ===================== new props for this film ===================== */
// fully covered woman — face is a dark shadow inside the covering
function woman(x, y, h, o = {}) {
  const { col = mix(CH, G, .35), rim = 1, rimCol = GOLD, sway = 0 } = o;
  const hr = h * .085, hy = y - h * .88, sw = Math.sin(sway) * h * .012;
  const g = ctx.createLinearGradient(x - h * .25, 0, x + h * .25, 0);
  g.addColorStop(rim > 0 ? 0 : 1, mix(col, CH, .45)); g.addColorStop(.55, col); g.addColorStop(rim > 0 ? 1 : 0, mix(col, IV, .1));
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.moveTo(x, hy - hr * 1.25);
  ctx.bezierCurveTo(x + hr * 1.5, hy - hr * 1.25, x + hr * 1.6, hy + hr * .8, x + h * .13, y - h * .7);
  ctx.quadraticCurveTo(x + h * .24, y - h * .3, x + h * .23 + sw, y);
  ctx.quadraticCurveTo(x + sw, y + h * .015, x - h * .23 + sw, y);
  ctx.quadraticCurveTo(x - h * .24, y - h * .3, x - h * .13, y - h * .7);
  ctx.bezierCurveTo(x - hr * 1.6, hy + hr * .8, x - hr * 1.5, hy - hr * 1.25, x, hy - hr * 1.25);
  ctx.fill();
  ell(x, hy + hr * .1, hr * .62, hr * .8, mix(CH, CH, 0, .92));
  // folds
  ctx.strokeStyle = rgba(CH, .35); ctx.lineWidth = h * .006;
  [-.08, .02, .1].forEach(d => { ctx.beginPath(); ctx.moveTo(x + d * h * .6, y - h * .62); ctx.quadraticCurveTo(x + d * h * 1.1, y - h * .3, x + d * h * 1.4 + sw, y - h * .02); ctx.stroke(); });
  if (rim) { ctx.strokeStyle = rgba(rimCol, .9); ctx.lineWidth = Math.max(2, h * .007);
    ctx.beginPath(); ctx.moveTo(x + rim * hr * .2, hy - hr * 1.25); ctx.bezierCurveTo(x + rim * hr * 1.5, hy - hr * 1.25, x + rim * hr * 1.6, hy + hr * .8, x + rim * h * .13, y - h * .7); ctx.quadraticCurveTo(x + rim * h * .24, y - h * .3, x + rim * h * .23 + sw, y); ctx.stroke(); }
}
// Madinah skyline: flat-roofed mud houses, palms, lit windows
function madinah(base, s, t, lit = [], warm = 1, col = mix(CH, G, .3)) {
  const houses = [[-260, 260, 210], [-40, 200, 300], [140, 240, 230], [360, 190, 330], [520, 260, 250], [760, 220, 290], [960, 240, 220], [1160, 220, 260]];
  houses.forEach(([x, w, hh], i) => {
    const X = x * s + (1 - s) * 540, Wd = w * s, Hh = hh * s;
    ctx.fillStyle = mix(col, CH, (i % 3) * .12); ctx.fillRect(X, base - Hh, Wd, Hh + 800);
    ctx.fillRect(X + Wd * .1, base - Hh - 16 * s, Wd * .8, 16 * s);
    const L = lit.includes(i);
    const wx = X + Wd * .35, wy = base - Hh * .62, ww = Wd * .22, wh = Hh * .26;
    if (L) { glow(wx + ww / 2, wy + wh / 2, 320 * s * warm, GOLD, .55 * warm); ctx.fillStyle = mix(GOLD, IV, .3 * warm); }
    else ctx.fillStyle = mix(CH, col, .3);
    ctx.beginPath(); ctx.moveTo(wx, wy + wh); ctx.lineTo(wx, wy + ww / 2); ctx.arc(wx + ww / 2, wy + ww / 2, ww / 2, Math.PI, 0); ctx.lineTo(wx + ww, wy + wh); ctx.fill();
    if (i % 2 === 0) { ctx.fillStyle = mix(CH, col, .5); ctx.fillRect(X + Wd * .7, base - Hh * .38, Wd * .16, Hh * .38); }
  });
  palm(80 * s + (1 - s) * 540, base + 10, .8 * s, mix(CH, G, .15), t); palm(700 * s + (1 - s) * 540, base + 10, .9 * s, mix(CH, G, .15), t + 2);
}
function smoke(x0, y0, w, h, t, a = 1, n = 70, seed = 1) {
  for (let i = 0; i < n; i++) {
    const k = h1(i * 2.3 + seed), ph = (t * .12 + k) % 1;
    const x = x0 + h1(i * 5.1 + seed) * w + noise1(t * .6 + i) * 80;
    const y = y0 + h - ph * h;
    const r = 40 + 90 * h1(i * 7.7 + seed) + ph * 60;
    const al = a * .22 * Math.sin(ph * Math.PI);
    const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(CH, al)); g.addColorStop(1, rgba(CH, 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
}
function mushaf(x, y, s, t, a = 1) {
  glow(x, y - 120 * s, 700 * s, GOLD, .5 * a); glow(x, y - 120 * s, 260 * s, IV, .35 * a);
  // rahl (X stand)
  ctx.fillStyle = BR;
  P([[x - 190 * s, y + 160 * s], [x - 150 * s, y + 160 * s], [x + 170 * s, y - 60 * s], [x + 130 * s, y - 60 * s]], BR);
  P([[x + 190 * s, y + 160 * s], [x + 150 * s, y + 160 * s], [x - 170 * s, y - 60 * s], [x - 130 * s, y - 60 * s]], mix(BR, CH, .25));
  // pages
  [-1, 1].forEach(d => {
    P([[x, y - 40 * s], [x + d * 230 * s, y - 110 * s], [x + d * 240 * s, y - 330 * s], [x, y - 270 * s]], d > 0 ? IV : mix(IV, GOLD, .25));
    ctx.fillStyle = rgba(BR, .55);
    for (let i = 0; i < 7; i++) { const yy = lerp(y - 255 * s, y - 75 * s, i / 6); ctx.fillRect(Math.min(x + d * 30 * s, x + d * 200 * s), yy - (d > 0 ? i * 3 * s : 0) + lerp(0, -60 * s, 0), 170 * s, 4 * s); }
    ctx.strokeStyle = GOLD; ctx.lineWidth = 4 * s; ctx.beginPath(); ctx.moveTo(x + d * 18 * s, y - 50 * s); ctx.lineTo(x + d * 220 * s, y - 112 * s); ctx.lineTo(x + d * 228 * s, y - 318 * s); ctx.lineTo(x + d * 18 * s, y - 262 * s); ctx.closePath(); ctx.stroke();
  });
  ctx.fillStyle = mix(BR, CH, .3); ctx.fillRect(x - 4 * s, y - 270 * s, 8 * s, 230 * s);
}
function pearlShell(x, y, s, t, open = 1) {
  glow(x, y - 40 * s, 600 * s * open, IV, .5 * open);
  const scallop = (sy, dir, col) => { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x - 260 * s, y); for (let i = 0; i <= 12; i++) { const a = Math.PI * i / 12; ctx.lineTo(x - Math.cos(a) * 260 * s, y + dir * Math.sin(a) * sy * (i % 2 ? .92 : 1)); } ctx.closePath(); ctx.fill();
    ctx.strokeStyle = rgba(CH, .25); ctx.lineWidth = 3 * s; for (let i = 1; i < 12; i++) { const a = Math.PI * i / 12; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - Math.cos(a) * 250 * s, y + dir * Math.sin(a) * sy * .95); ctx.stroke(); } };
  scallop(150 * s, 1, mix(GOLD, BR, .3));
  ctx.save(); ctx.translate(x, y); ctx.scale(1, lerp(.1, 1, open)); ctx.translate(-x, -y); scallop(170 * s, -1, mix(GOLD, IV, .25)); ctx.restore();
  if (open > .15) { const r = 62 * s; glow(x, y - 10 * s, 260 * s, IV, .6 * open); circ(x, y - 10 * s, r, mix(IV, GOLD, .12)); circ(x - r * .3, y - 10 * s - r * .35, r * .25, rgba(IV, .9)); }
}
function pool(x, y, w, t, drops = []) {
  ctx.fillStyle = mix(G, CH, .35); ctx.beginPath(); ctx.ellipse(x, y, w, w * .22, 0, 0, Math.PI * 2); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.ellipse(x, y, w, w * .22, 0, 0, Math.PI * 2); ctx.clip();
  moon(x + 40, y - 10, 46, .65);
  drops.forEach(dt => { if (dt <= 0) return; for (let k = 0; k < 3; k++) { const r = (dt * 260 - k * 70); if (r > 0) { ctx.strokeStyle = rgba(IV, Math.max(0, .7 - dt * .35)); ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(x, y, r, r * .22, 0, 0, Math.PI * 2); ctx.stroke(); } } });
  ctx.restore();
  ctx.strokeStyle = rgba(GOLD, .5); ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(x, y, w, w * .22, 0, 0, Math.PI * 2); ctx.stroke();
}
function lightWall(x, y, w, h, t, a = 1) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 26; i++) { const xx = x - w / 2 + w * i / 25; const g = ctx.createLinearGradient(0, y, 0, y - h); g.addColorStop(0, rgba(GOLD, .5 * a)); g.addColorStop(1, rgba(GOLD, 0)); ctx.fillStyle = g; ctx.fillRect(xx - 3, y - h * (.7 + .3 * Math.sin(t * 2 + i)), 6, h); }
  ctx.restore();
  ctx.fillStyle = rgba(GOLD, .8 * a); ctx.fillRect(x - w / 2, y - 4, w, 8);
}
function thread(x0, y0, x1, y1, p, a = 1) {
  ctx.strokeStyle = rgba(GOLD, .9 * a); ctx.lineWidth = 4; ctx.setLineDash([]);
  ctx.beginPath(); ctx.moveTo(x0, y0); const mx = (x0 + x1) / 2, my = Math.max(y0, y1) + 120;
  const steps = 30; for (let i = 1; i <= steps * p; i++) { const k = i / steps; const xx = (1 - k) * (1 - k) * x0 + 2 * (1 - k) * k * mx + k * k * x1, yy = (1 - k) * (1 - k) * y0 + 2 * (1 - k) * k * my + k * k * y1; ctx.lineTo(xx, yy); } ctx.stroke();
}

/* ===================== shots ===================== */
const SHOTS = [];
const shot = (s, e, cam, tin, draw) => SHOTS.push({ s, e, cam, tin, draw });
let SUBS = [];
function subtitles(t) {
  // bottom gradient for legibility
  ctx.fillStyle = vgrad(1380, H, [[0, rgba(CH, 0)], [.4, rgba(CH, .7)], [1, rgba(CH, .92)]]); ctx.fillRect(0, 1380, W, H - 1380);
  const S = SUBS.find(s => t >= s[0] && t < s[1]); if (!S) return;
  const [s, e, ar, en, keys, quran] = S;
  const a = eo(prog(t, s, s + .3)) * (1 - prog(t, e - .15, e));
  const rise = (1 - eo(prog(t, s, s + .35))) * 24;
  ctx.save(); ctx.globalAlpha = a; ctx.direction = 'rtl'; ctx.textAlign = 'right'; ctx.textBaseline = 'alphabetic';
  let size = quran ? 66 : 58; const font = quran ? 'Amiri' : 'PlexAr';
  const words = ar.split(' ');
  let ws, tot;
  for (;;) { ctx.font = `700 ${size}px ${font}`; ws = words.map(w => ctx.measureText(w.replace(/\*/g, '')).width); tot = ws.reduce((x, y) => x + y, 0) + size * .28 * (words.length - 1); if (tot < 960 || size < 40) break; size -= 2; }
  let x = W / 2 + tot / 2, ki = 0; const yA = 1555 + rise;
  words.forEach((w, i) => {
    const key = w.includes('*'), clean = w.replace(/\*/g, '');
    let col = IV;
    if (key) { const kt = keys[Math.min(ki, keys.length - 1)]; ki++; const k = eo(prog(t, kt, kt + .25)); col = mix(IV, GOLD, k); if (k > 0) { ctx.shadowColor = rgba(GOLD, .6 * k); ctx.shadowBlur = 24 * k; } }
    ctx.fillStyle = col; ctx.fillText(clean, x, yA); ctx.shadowBlur = 0;
    x -= ws[i] + size * .28;
  });
  ctx.direction = 'ltr'; ctx.textAlign = 'center'; ctx.font = `500 46px PlexEn`; ctx.fillStyle = rgba(IV, .82);
  let enSize = 46; while (ctx.measureText(en).width > 980 && enSize > 38) { enSize -= 2; ctx.font = `500 ${enSize}px PlexEn`; }
  if (ctx.measureText(en).width > 980) {
    const wds = en.split(' '); let best = 1, bd = 1e9;
    for (let k = 1; k < wds.length; k++) { const d = Math.abs(ctx.measureText(wds.slice(0, k).join(' ')).width - ctx.measureText(wds.slice(k).join(' ')).width); if (d < bd) { bd = d; best = k; } }
    ctx.fillText(wds.slice(0, best).join(' '), W / 2, 1632 + rise); ctx.fillText(wds.slice(best).join(' '), W / 2, 1632 + enSize * 1.25 + rise);
  } else ctx.fillText(en, W / 2, 1625 + rise);
  ctx.restore();
}

/* ===================== frame ===================== */
function renderShot(S, t) {
  const p = prog(t, S.s, S.e), lt = t - S.s, c = S.cam, e = eio(p);
  CAM.x = lerp(c[0], c[3], e); CAM.y = lerp(c[1], c[4], e); CAM.z = lerp(c[2], c[5], e);
  S.draw(t, p, lt);
}
function grainVignette(t) {
  const v = ctx.createRadialGradient(W / 2, H * .45, H * .25, W / 2, H * .45, H * .8);
  v.addColorStop(0, rgba(CH, 0)); v.addColorStop(1, rgba(CH, .6)); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  const f = Math.floor(t * 24); ctx.fillStyle = rgba(IV, .035);
  for (let i = 0; i < 260; i++) { ctx.fillRect(h1(i + f * 300) * W, h1(i * 2 + f * 300 + 1) * H, 2, 2); }
}
function renderG(t) {
  ctx = main.getContext('2d');
  shake(t);
  const i = SHOTS.findIndex(S => t >= S.s && t < S.e);
  const S = SHOTS[i < 0 ? SHOTS.length - 1 : i];
  ctx.save(); renderShot(S, t); ctx.restore();
  // transitions in
  const lt = t - S.s;
  if (S.tin === 'flash') { const k = 1 - eo(prog(lt, 0, .45)); if (k > 0) { ctx.fillStyle = rgba(IV, k * .95); ctx.fillRect(0, 0, W, H); } }
  if (S.tin === 'fade' && lt < .7 && i > 0) {
    // cross-dissolve from the previous shot
    const prev = SHOTS[i - 1]; ctx = bctx; ctx.save(); renderShot(prev, Math.min(t, prev.e - .001)); ctx.restore(); ctx = main.getContext('2d');
    ctx.save(); ctx.globalAlpha = 1 - eio(prog(lt, 0, .7)); ctx.drawImage(buf, 0, 0); ctx.restore();
  }
  if (S.tin === 'black') { const k = 1 - eio(prog(lt, 0, .7)); if (k > 0) { ctx.fillStyle = rgba(CH, k); ctx.fillRect(0, 0, W, H); } }
  grainVignette(t);
  subtitles(t);
  if (window.overlay) window.overlay(t);
  // final fade to black
  const out = eio(prog(t, END - .6, END)); if (out > 0) { ctx.fillStyle = `rgba(0,0,0,${out})`; ctx.fillRect(0, 0, W, H); }
  if (window.BADGE) badge(t - OFF);
}
// small series marker at the very start of each part (top, not centre)
function badge(t) {
  const a = eo(prog(t, .25, .8)) * (1 - eo(prog(t, 3.2, 3.8))); if (a <= 0) return;
  const [ar, en] = window.BADGE;
  ctx.save(); ctx.globalAlpha = a; ctx.textAlign = 'center'; ctx.direction = 'rtl';
  ctx.font = '700 40px Amiri'; ctx.fillStyle = GOLD; ctx.fillText(ar, W / 2, 205);
  ctx.strokeStyle = rgba(GOLD, .6); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(W / 2 - 150, 232); ctx.lineTo(W / 2 + 150, 232); ctx.stroke();
  ctx.direction = 'ltr'; ctx.font = '500 26px PlexEn'; ctx.fillStyle = rgba(IV, .75); ctx.fillText(en, W / 2, 272);
  ctx.restore();
}
function boot() {
  const DURATION = END - OFF; window.render = t => renderG(t + OFF); window.DURATION = DURATION;
  window.ready = Promise.all(['700 60px PlexAr', '500 46px PlexEn', '700 60px Amiri'].map(f => document.fonts.load(f))).then(() => document.fonts.ready);
  if (!location.search.includes('render')) {
    window.ready.then(() => { const a = new Audio(window.AUDIO); a.play().catch(() => {}); const t0 = performance.now();
      (function loop() { window.render(((performance.now() - t0) / 1000) % DURATION); requestAnimationFrame(loop); })(); });
  } else document.body.classList.add('render');
}

/* ===================== Zaid film props ===================== */
// the Prophet ﷺ is never drawn — only light
function nur(x, y, r, t, a = 1, rays = true) {
  if (a <= 0) return;
  const pulse = 1 + .04 * Math.sin(t * 2.1) + .02 * noise1(t * 3);
  glow(x, y, r * 4 * pulse, GOLD, .35 * a); glow(x, y, r * 1.8 * pulse, IV, .45 * a); glow(x, y, r * .7, IV, .8 * a);
  if (rays) lightRays(x, y, 14, r * 5, GOLD, .12 * a, t, Math.PI * 2, t * .05);
  motes(t, 24, IV, .7 * a, [x - r * 2, y - r * 2, r * 4, r * 4], 4, 31, 30);
}
function dust(x0, y0, w, h, t, a = 1, col = BR, n = 60, seed = 1, speed = .12) {
  for (let i = 0; i < n; i++) {
    const k = h1(i * 2.3 + seed), ph = (t * speed + k) % 1;
    const x = x0 + h1(i * 5.1 + seed) * w + noise1(t * .6 + i) * 80, y = y0 + h - ph * h;
    const r = 50 + 110 * h1(i * 7.7 + seed) + ph * 70, al = a * .25 * Math.sin(ph * Math.PI);
    const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, al)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
}
function kaaba(x, y, s, t, rimA = 1) {
  const w = 300 * s, h = 330 * s, d = 120 * s;
  P([[x + w / 2, y], [x + w / 2 + d, y - d * .4], [x + w / 2 + d, y - h - d * .4], [x + w / 2, y - h]], mix(CH, G, .18));
  P([[x - w / 2, y - h], [x + w / 2, y - h], [x + w / 2 + d, y - h - d * .4], [x - w / 2 + d, y - h - d * .4]], mix(CH, BR, .25));
  ctx.fillStyle = vgrad(y - h, y, [[0, mix(CH, BR, .08)], [1, CH]]); ctx.fillRect(x - w / 2, y - h, w, h);
  ctx.fillStyle = GOLD; ctx.fillRect(x - w / 2, y - h * .8, w, h * .075);
  P([[x + w / 2, y - h * .8], [x + w / 2 + d, y - h * .8 - d * .4], [x + w / 2 + d, y - h * .725 - d * .4], [x + w / 2, y - h * .725]], mix(GOLD, BR, .45));
  ctx.fillStyle = mix(GOLD, BR, .35); ctx.fillRect(x + w * .14, y - h * .58, w * .16, h * .42);
  ctx.strokeStyle = rgba(GOLD, .55 * rimA); ctx.lineWidth = 3 * s; ctx.strokeRect(x - w / 2, y - h, w, h);
}
// circumambulation: tiny figures moving round an ellipse; pass front=false before the Kaaba, true after
function tawaf(x, y, rx, ry, n, t, col, front, speed = .12) {
  for (let i = 0; i < n; i++) {
    const ring = 1 + (i % 4) * .13, a = i / n * Math.PI * 2 * 7.13 - t * speed * (1.4 - ring * .3);
    const sa = Math.sin(a); if ((sa > 0) !== front) continue;
    const px = x + Math.cos(a) * rx * ring, py = y + sa * ry * ring, sc = .75 + .25 * sa;
    const hh = 64 * sc; P([[px - hh * .16, py - hh * .8], [px + hh * .16, py - hh * .8], [px + hh * .21, py], [px - hh * .21, py]], mix(col, IV, .1 * (1 - sc))); circ(px, py - hh * .9, hh * .1, col);
  }
}
// Arabian peninsula map (open to the north). coordinates in frame space.
const LAND = [[150, -300], [190, 240], [250, 330], [300, 450], [360, 600], [420, 760], [480, 900], [560, 1060], [620, 1200], [650, 1300], [760, 1285], [880, 1225], [985, 1150], [1045, 1000], [1000, 900], [950, 860], [900, 760], [840, 640], [800, 560], [880, 430], [930, 300], [960, -300]];
const PLACES = { mecca: [470, 880, 'مكة'], ukaz: [545, 905, 'عكاظ'], kalb: [430, 360, 'ديار بني كلب'], madinah: [420, 700, 'المدينة'], badr: [365, 770, 'بدر'], uhud: [432, 676, 'أُحد'], khandaq: [405, 716, 'الخندق'], hudaybiyah: [440, 875, 'الحديبية'], khaybar: [455, 600, 'خيبر'], mutah: [235, 225, 'مؤتة'] };
function mapBase(t, a = 1) {
  ctx.save(); ctx.globalAlpha *= a;
  ctx.fillStyle = mix(G, CH, .55); ctx.fillRect(-700, -900, W + 1400, H + 1800);
  // faint graticule
  ctx.strokeStyle = rgba(GOLD, .07); ctx.lineWidth = 2; for (let i = -6; i < 18; i++) { ctx.beginPath(); ctx.moveTo(i * 120, -900); ctx.lineTo(i * 120, H + 900); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-700, i * 140); ctx.lineTo(W + 700, i * 140); ctx.stroke(); }
  ctx.beginPath(); LAND.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath();
  ctx.fillStyle = vgrad(0, 1400, [[0, mix(BR, CH, .45)], [1, mix(BR, CH, .62)]]); ctx.fill();
  ctx.strokeStyle = rgba(GOLD, .55); ctx.lineWidth = 4; ctx.stroke();
  // dune hatching on land
  ctx.save(); ctx.clip(); ctx.strokeStyle = rgba(GOLD, .08); ctx.lineWidth = 2;
  for (let i = 0; i < 60; i++) { const x = h1(i * 3.3) * 900 + 150, y = h1(i * 5.7) * 1200; ctx.beginPath(); ctx.arc(x, y, 30 + h1(i) * 40, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); }
  ctx.restore(); ctx.restore();
}
function mapPin(key, a, t, side = 1, big = 1) {
  if (a <= 0) return; const [x, y, name] = PLACES[key];
  ctx.save(); ctx.globalAlpha *= a;
  glow(x, y, 90 * big, GOLD, .6); circ(x, y, 11 * big, GOLD); circ(x, y, 5 * big, IV);
  ctx.strokeStyle = rgba(GOLD, .6 * (1 - (t * .8 % 1))); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, 11 * big + (t * .8 % 1) * 40, 0, Math.PI * 2); ctx.stroke();
  ctx.font = `700 ${40 * big}px Amiri`; ctx.direction = 'rtl'; ctx.textAlign = side > 0 ? 'left' : 'right'; ctx.textBaseline = 'middle';
  ctx.fillStyle = IV; ctx.fillText(name, x + side * 26 * big, y);
  ctx.restore();
}
function route(a, b, p, bend = 0, col = GOLD, al = 1) {
  if (p <= 0) return; const [x0, y0] = Array.isArray(a) ? a : PLACES[a], [x1, y1] = Array.isArray(b) ? b : PLACES[b];
  const mx = (x0 + x1) / 2 + bend, my = (y0 + y1) / 2;
  const pt = k => [(1 - k) * (1 - k) * x0 + 2 * (1 - k) * k * mx + k * k * x1, (1 - k) * (1 - k) * y0 + 2 * (1 - k) * k * my + k * k * y1];
  ctx.strokeStyle = rgba(col, .9 * al); ctx.lineWidth = 6; ctx.setLineDash([16, 14]); ctx.lineCap = 'round';
  ctx.beginPath(); for (let i = 0; i <= 60 * p; i++) { const [x, y] = pt(i / 60); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.setLineDash([]);
  const [hx, hy] = pt(p); if (p < 1) { glow(hx, hy, 70, col, .8 * al); circ(hx, hy, 8, rgba(IV, al)); }
}
function horse(x, y, s, t, col = CH, ph = 0, rider = true) {
  const g = t * 9 + ph, b = Math.sin(g * 2) * 6 * s;
  ctx.fillStyle = col; ctx.strokeStyle = col; ctx.lineCap = 'round';
  ell(x, y - 120 * s + b, 105 * s, 42 * s, col);
  ctx.lineWidth = 34 * s; ctx.beginPath(); ctx.moveTo(x + 80 * s, y - 135 * s + b); ctx.lineTo(x + 140 * s, y - 210 * s + b); ctx.stroke();
  ell(x + 165 * s, y - 205 * s + b, 42 * s, 20 * s, col, .5);
  P([[x + 135 * s, y - 240 * s + b], [x + 150 * s, y - 262 * s + b], [x + 155 * s, y - 232 * s + b]], col);
  ctx.lineWidth = 9 * s; ctx.beginPath(); ctx.moveTo(x - 100 * s, y - 135 * s + b); ctx.quadraticCurveTo(x - 160 * s, y - 120 * s + b + Math.sin(g) * 15 * s, x - 175 * s, y - 60 * s + b); ctx.stroke();
  ctx.lineWidth = 15 * s;
  [[-70, 0], [-45, 1.7], [60, 3.1], [85, 4.6]].forEach(([d, o]) => { const k = Math.sin(g + o); ctx.beginPath(); ctx.moveTo(x + d * s, y - 100 * s + b); ctx.lineTo(x + d * s + k * 40 * s, y - 50 * s); ctx.lineTo(x + d * s + k * 55 * s - 10 * s, y - Math.max(0, k) * 20 * s); ctx.stroke(); });
  if (rider) { ell(x + 5 * s, y - 200 * s + b, 34 * s, 58 * s, col, -.25); circ(x + 22 * s, y - 268 * s + b, 24 * s, col);
    ctx.lineWidth = 6 * s; ctx.beginPath(); ctx.moveTo(x + 10 * s, y - 230 * s + b); ctx.lineTo(x - 70 * s, y - 330 * s + b); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x + 15 * s, y - 240 * s + b); ctx.quadraticCurveTo(x - 60 * s, y - 250 * s + b, x - 110 * s + Math.sin(g) * 10 * s, y - 220 * s + b); ctx.lineWidth = 10 * s; ctx.stroke(); }
}
function sandal(x, y, s, col = BR, rot = -.2) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  const sole = () => { ctx.beginPath(); ctx.moveTo(-70, 0); ctx.bezierCurveTo(-72, -20, -40, -24, -10, -20); ctx.bezierCurveTo(30, -30, 78, -34, 82, 0); ctx.bezierCurveTo(78, 34, 30, 30, -10, 20); ctx.bezierCurveTo(-40, 24, -72, 20, -70, 0); ctx.closePath(); };
  ctx.translate(0, 8); sole(); ctx.fillStyle = mix(col, CH, .55); ctx.fill(); ctx.translate(0, -8);
  sole(); ctx.fillStyle = col; ctx.fill(); ctx.strokeStyle = mix(col, IV, .25); ctx.lineWidth = 3; ctx.stroke();
  ctx.strokeStyle = mix(col, CH, .35); ctx.lineWidth = 9; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(52, 0); ctx.quadraticCurveTo(20, -10, -8, -21); ctx.moveTo(52, 0); ctx.quadraticCurveTo(20, 10, -8, 21); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-40, -20); ctx.quadraticCurveTo(-36, 0, -40, 20); ctx.stroke();
  ctx.restore();
}
function bag(x, y, s, col = BR) {
  ell(x, y - 70 * s, 85 * s, 78 * s, col); ell(x - 25 * s, y - 85 * s, 30 * s, 40 * s, mix(col, IV, .12));
  P([[x - 30 * s, y - 140 * s], [x + 30 * s, y - 140 * s], [x + 50 * s, y - 175 * s], [x - 50 * s, y - 175 * s]], mix(col, CH, .2));
  ctx.fillStyle = GOLD; ctx.fillRect(x - 36 * s, y - 148 * s, 72 * s, 10 * s);
}
function coins(x, y, n, s, t = 0, spill = 0) {
  for (let i = 0; i < n; i++) { const cx = x + (h1(i * 3.1) - .5) * 160 * s * (1 + spill), cy = y - (i % 6) * 9 * s - Math.floor(i / 6) * 4 * s; ell(cx, cy, 22 * s, 8 * s, mix(GOLD, BR, .3)); ell(cx, cy - 3 * s, 22 * s, 8 * s, GOLD); }
}
function chain(x0, y0, x1, y1, n, s, broken = 0, t = 0, col = BR) {
  for (let i = 0; i < n; i++) {
    const k = i / (n - 1), mid = Math.abs(k - .5) < .5 / n * 1.2;
    let x = lerp(x0, x1, k), y = lerp(y0, y1, k) + Math.sin(k * Math.PI) * 40 * s;
    const away = broken * (k < .5 ? -1 : 1) * (1 - Math.abs(k - .5) * 1.2);
    x += away * 90 * s; y += broken * broken * 140 * s * (1 - Math.abs(k - .5));
    ctx.strokeStyle = mid && broken > 0 ? rgba(GOLD, 1 - broken) : col; ctx.lineWidth = 12 * s;
    ctx.beginPath(); ctx.ellipse(x, y, 34 * s, 20 * s, Math.atan2(y1 - y0, x1 - x0) + (i % 2 ? Math.PI / 2 * .9 : 0), 0, Math.PI * 2); ctx.stroke();
  }
  if (broken > 0 && broken < 1) { const mx = (x0 + x1) / 2, my = (y0 + y1) / 2 + 40 * s; glow(mx, my, 400 * s, GOLD, .7 * (1 - broken)); motes(t, 40, GOLD, 1 - broken, [mx - 300 * s, my - 300 * s, 600 * s, 600 * s], 30, 41, 60); }
}
function banner(x, y, s, t, fall = 0, col = IV) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-fall * 1.25);
  ctx.strokeStyle = BR; ctx.lineWidth = 12 * s; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -620 * s); ctx.stroke();
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0, -610 * s);
  for (let i = 0; i <= 10; i++) { const k = i / 10; ctx.lineTo(k * 300 * s, -610 * s + Math.sin(t * 5 - k * 4) * 22 * s * k); }
  for (let i = 10; i >= 0; i--) { const k = i / 10; ctx.lineTo(k * 290 * s, -420 * s + Math.sin(t * 5 - k * 4 + .6) * 22 * s * k); }
  ctx.fill(); ctx.restore();
}
function mountains(base, s, col, seed = 1, peak = 1) {
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-700, base + 1600);
  for (let x = -700; x <= W + 700; x += 30) { const y = base - peak * s * (260 + 230 * Math.abs(Math.sin(x * .004 + seed)) + 90 * Math.sin(x * .013 + seed * 3) + 40 * Math.sin(x * .031 + seed)); ctx.lineTo(x, y); }
  ctx.lineTo(W + 700, base + 1600); ctx.closePath(); ctx.fill();
}
function rings(x, y, t, t0, a = 1, n = 4, col = GOLD, max = 900, flat = .35) {
  for (let i = 0; i < n; i++) { const k = ((t - t0) * .45 + i / n) % 1; if (t < t0) return; ctx.strokeStyle = rgba(col, a * (1 - k) * .8); ctx.lineWidth = 5; ctx.beginPath(); ctx.ellipse(x, y, k * max, k * max * flat, 0, Math.PI * 1.02, Math.PI * 1.98); ctx.stroke(); }
}
// Makkah houses with one doorway full of light (the house of the Prophet ﷺ)
function houseDoor(x, y, s, t, open = 1, a = 1, col = mix(BR, CH, .5)) {
  const w = 520 * s, h = 640 * s, dw = 150 * s, dh = 320 * s;
  ctx.fillStyle = col; ctx.fillRect(x - w / 2, y - h, w, h + 900); ctx.fillRect(x - w / 2 - 10 * s, y - h - 18 * s, w + 20 * s, 22 * s);
  glow(x, y - dh * .5, 900 * s * a, GOLD, .5 * a * open);
  ctx.fillStyle = mix(GOLD, IV, .45); ctx.beginPath(); ctx.moveTo(x - dw / 2, y); ctx.lineTo(x - dw / 2, y - dh + dw / 2); ctx.arc(x, y - dh + dw / 2, dw / 2, Math.PI, 0); ctx.lineTo(x + dw / 2, y); ctx.fill();
  const leaf = dw / 2 * (1 - open);
  ctx.fillStyle = mix(BR, CH, .25); ctx.fillRect(x - dw / 2, y - dh + dw * .4, leaf, dh - dw * .4); ctx.fillRect(x + dw / 2 - leaf, y - dh + dw * .4, leaf, dh - dw * .4);
  // light spill on the ground
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(GOLD, .25 * open * a);
  ctx.beginPath(); ctx.moveTo(x - dw / 2, y); ctx.lineTo(x + dw / 2, y); ctx.lineTo(x + dw * 2.2, y + 600 * s); ctx.lineTo(x - dw * 2.2, y + 600 * s); ctx.fill(); ctx.restore();
}
function townRow(base, s, t, col = mix(BR, CH, .6)) {
  const hs = [[-300, 260, 230], [-60, 220, 300], [140, 260, 250], [380, 200, 330], [560, 280, 240], [820, 220, 300], [1020, 260, 230], [1240, 240, 280]];
  hs.forEach(([x, w, hh], i) => { ctx.fillStyle = mix(col, CH, (i % 3) * .14); ctx.fillRect(x * s + (1 - s) * 540, base - hh * s, w * s, hh * s + 1200); ctx.fillStyle = mix(CH, col, .3); ctx.fillRect(x * s + (1 - s) * 540 + w * s * .4, base - hh * s * .45, w * s * .18, hh * s * .45); });
}
function child(x, y, h, o = {}) { person(x, y, h, Object.assign({ robe: mix(IV, BR, .35), turban: null, face: 'shadow' }, o)); }
function zaidAdult(x, y, h, o = {}) { person(x, y, h, Object.assign({ robe: IV, cloak: mix(G, CH, .2), turban: IV, face: 'band', rim: 1 }, o)); }
function tribesman(x, y, h, o = {}) { person(x, y, h, Object.assign({ robe: mix(BR, CH, .45), cloak: mix(CH, BR, .2), turban: mix(BR, CH, .3), face: 'shadow', rim: 1 }, o)); }
function ground(y, col) { ctx.fillStyle = col; ctx.fillRect(-700, y, W + 1400, H + 1400); }
