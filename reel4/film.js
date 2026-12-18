/* الصعود — 100 istighfar, 100 stones up from a stormy sea to the light above the clouds. */
const W = 1080, H = 1920, END = 101.0, N = 100;
const main = document.getElementById('c'); const ctx = main.getContext('2d');
const RGB = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const hex = a => '#' + a.map(v => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, '0')).join('');
const mixh = (a, b, t) => { const A = RGB(a), B = RGB(b); return hex(A.map((v, i) => v + (B[i] - v) * t)); };
const rgba = (c, a) => { const A = RGB(c); return `rgba(${A[0]},${A[1]},${A[2]},${a})`; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, s, e) => clamp((t - s) / (e - s));
const eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const lerp = (a, b, x) => a + (b - a) * x;
function h1(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function noise1(x) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(h1(i), h1(i + 1), u) * 2 - 1; }
function circ(x, y, r, f) { ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, 7); ctx.fillStyle = f; ctx.fill(); }
function ell(x, y, rx, ry, f) { ctx.beginPath(); ctx.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), 0, 0, 7); ctx.fillStyle = f; ctx.fill(); }
function glow(x, y, r, col, a = 1) { if (a <= 0 || r <= 0) return; const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, a)); g.addColorStop(.35, rgba(col, a * .35)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); }
// palette keyframes over the climb (p = 0..1)
function pal(p, keys) { for (let i = 0; i < keys.length - 1; i++) { const [a, ca] = keys[i], [b, cb] = keys[i + 1]; if (p <= b) return mixh(ca, cb, eio(prog(p, a, b))); } return keys[keys.length - 1][1]; }
const SKY_T = [[0, '#07090F'], [.25, '#0E1426'], [.45, '#0A1033'], [.62, '#1F2B6B'], [.78, '#4C86D0'], [1, '#7FC6F5']];
const SKY_B = [[0, '#18202C'], [.25, '#253049'], [.45, '#1A2560'], [.62, '#E58E5A'], [.78, '#FFD49A'], [1, '#FFF4D8']];
const STONE = [[0, '#2A2D33'], [.35, '#3A3F4E'], [.55, '#4A4F72'], [.7, '#B98E7A'], [.85, '#E8D8C0'], [1, '#F6EEDD']];
const GOLD = '#F2C46B', IV = '#FFF6E6', NAVY = '#16203E';

/* ---------- timing: utterance k (0..99) starts ≈ k+0.53; jump k carries him from stone k to k+1 ---------- */
const JS = k => k + .42, JE = k => k + .86;
function climb(t) { const k = clamp(Math.floor(t - .42), 0, N - 1); if (t < .42) return { from: 0, to: 0, u: 0 }; const u = prog(t, JS(k), JE(k)); return { from: k, to: k + 1, u }; }
const count = t => clamp(Math.floor(t - .86) + 1, 0, N); // landed jumps
/* ---------- the stones ---------- */
const STEP = 165;
const SX = i => i === N ? 540 : 540 + 250 * Math.sin(i * 1.15 + .4) * (i === 0 ? 0 : 1) + (h1(i * 3) - .5) * 60;
const SY = i => -i * STEP;
function stone(x, y, i, p, lit, a = 1, rot = 0) {
  if (a <= 0) return; const big = i === N ? 1.7 : 1, rx = 118 * big, ry = 34 * big, col = pal(p, STONE);
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(rot);
  glow(0, 10, 260 * big, GOLD, .25 * lit);
  // hanging rock underneath
  ctx.beginPath(); ctx.moveTo(-rx, 0); ctx.lineTo(rx, 0); for (let j = 0; j <= 8; j++) { const k = j / 8; ctx.lineTo(lerp(rx, -rx, k) * (.9 - .4 * Math.sin(k * Math.PI)), 46 * big + Math.sin(k * Math.PI) * (70 + h1(i + j) * 50) * big); } ctx.closePath();
  const g = ctx.createLinearGradient(0, 0, 0, 160 * big); g.addColorStop(0, mixh(col, '#000000', .35)); g.addColorStop(1, mixh(col, '#000000', .7)); ctx.fillStyle = g; ctx.fill();
  // side band + top
  ctx.fillStyle = mixh(col, '#000000', .25); ctx.fillRect(-rx, 0, rx * 2, 40 * big); ell(0, 40 * big, rx, ry, mixh(col, '#000000', .25));
  ell(0, 0, rx, ry, mixh(col, IV, .12));
  if (lit > 0) { ctx.strokeStyle = rgba(GOLD, .9 * lit); ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(0, 0, rx - 3, ry - 2, 0, 0, 7); ctx.stroke();
    // engraved eight-point star lights up
    ctx.save(); ctx.scale(1, ry / rx); ctx.beginPath(); for (let j = 0; j < 16; j++) { const an = j / 16 * Math.PI * 2, r = (j % 2 ? 26 : 44) * big; j ? ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r) : ctx.moveTo(Math.cos(an) * r, Math.sin(an) * r); } ctx.closePath(); ctx.fillStyle = rgba(GOLD, .85 * lit); ctx.fill(); ctx.restore(); }
  ctx.restore();
}
/* ---------- the climber: faceless figure in a white robe ---------- */
function climber(x, y, pose, t, p) { // pose: -1 crouch .. 0 stand .. 1 airborne stretch
  const h = 210, sq = pose < 0 ? 1 + pose * .14 : 1 + pose * .05, lean = pose > 0 ? pose * .1 : 0;
  ctx.save(); ctx.translate(x, y); ctx.rotate(lean); ctx.scale(1 / Math.sqrt(sq), sq);
  const robe = '#F3EEE6', shade = mixh(robe, NAVY, .35), rim = mixh(GOLD, IV, .3);
  ell(0, 0, 50, 12, 'rgba(0,0,0,.35)');
  const g = ctx.createLinearGradient(-40, 0, 40, 0); g.addColorStop(0, shade); g.addColorStop(.6, robe); g.addColorStop(1, mixh(robe, GOLD, .15)); ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(-34, 0); ctx.quadraticCurveTo(-40, -h * .5, -24, -h * .78); ctx.quadraticCurveTo(0, -h * .84, 24, -h * .78); ctx.quadraticCurveTo(40, -h * .5, 34, 0); ctx.closePath(); ctx.fill();
  // arms: up when airborne
  const ar = pose > 0 ? -1.9 + pose * .2 : -.25; ctx.strokeStyle = mixh(robe, NAVY, .12); ctx.lineWidth = 15; ctx.lineCap = 'round';
  [[-1], [1]].forEach(([s]) => { ctx.beginPath(); ctx.moveTo(s * 20, -h * .74); ctx.lineTo(s * 20 + Math.sin(-ar * s) * 0 + s * Math.cos(ar) * 10 + s * (pose > 0 ? 34 : 8), -h * .74 - Math.sin(ar) * -1 * (pose > 0 ? -55 : 52)); ctx.stroke(); });
  circ(0, -h * .9, 22, mixh('#2A2230', NAVY, .2)); ctx.beginPath(); ctx.ellipse(0, -h * .92, 23, 12, 0, Math.PI, 0); ctx.fillStyle = robe; ctx.fill();
  ctx.strokeStyle = rgba(rim, .8); ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(34, 0); ctx.quadraticCurveTo(40, -h * .5, 24, -h * .78); ctx.stroke(); ctx.beginPath(); ctx.arc(0, -h * .9, 23, -1.2, 1); ctx.stroke();
  ctx.restore();
}
/* ---------- the world ---------- */
const STARS = Array.from({ length: 160 }, (_, i) => [h1(i * 3.1) * W, h1(i * 7.7) * H, .6 + h1(i * 1.3) * 2, h1(i * 9.9) * 6]);
function cloudBlob(x, y, s, col, a, seed) { ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = col; ctx.beginPath(); for (let j = 0; j < 7; j++) { const r = (70 + h1(seed + j) * 70) * s; ctx.moveTo(x + (j - 3) * 80 * s + r, y - Math.sin(j / 6 * Math.PI) * 50 * s); ctx.arc(x + (j - 3) * 80 * s, y - Math.sin(j / 6 * Math.PI) * 50 * s, r, 0, 7); } ctx.rect(x - 280 * s, y, 560 * s, 70 * s); ctx.fill(); ctx.restore(); }
function island(x, y, s, t, seed) { // floating green isle with a waterfall and a palm
  ctx.save(); ctx.translate(x, y + Math.sin(t * .8 + seed) * 10); ctx.scale(s, s);
  ctx.beginPath(); ctx.moveTo(-160, 0); ctx.quadraticCurveTo(0, 260, 160, 0); ctx.closePath(); ctx.fillStyle = '#8A6A55'; ctx.fill();
  ell(0, 0, 165, 38, '#5FAE6E'); ell(-20, -6, 120, 24, '#7CC47E');
  const wf = ctx.createLinearGradient(0, 0, 0, 380); wf.addColorStop(0, 'rgba(220,245,255,.9)'); wf.addColorStop(1, 'rgba(220,245,255,0)'); ctx.fillStyle = wf; ctx.fillRect(60, 10, 26, 380);
  for (let j = 0; j < 5; j++) circ(-90 + j * 40, -14, 12, ['#F28AA0', '#FFD36E', '#FFFFFF', '#F7A35C', '#C99CF0'][(j + seed) % 5]);
  ctx.strokeStyle = '#6B4E3A'; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(-40, -10); ctx.quadraticCurveTo(-30, -90, -10, -150); ctx.stroke();
  ctx.fillStyle = '#3F9A5A'; for (let j = 0; j < 6; j++) { const an = -Math.PI / 2 + (j - 2.5) * .55 + Math.sin(t + j) * .05; ctx.beginPath(); ctx.ellipse(-10 + Math.cos(an) * 45, -150 + Math.sin(an) * 30 + 12, 52, 12, an, 0, 7); ctx.fill(); }
  ctx.restore();
}
function birds(t, a) { ctx.strokeStyle = rgba(NAVY, .55 * a); ctx.lineWidth = 3; for (let i = 0; i < 6; i++) { const x = ((t * (40 + i * 6) + i * 260) % 1400) - 160, y = 520 + i * 70 + Math.sin(t + i) * 20, f = Math.sin(t * 8 + i) * 10; ctx.beginPath(); ctx.moveTo(x - 18, y - f); ctx.quadraticCurveTo(x - 8, y - 8, x, y); ctx.quadraticCurveTo(x + 8, y - 8, x + 18, y - f); ctx.stroke(); } }
const FLASH = [2.6, 7.8, 13.3, 19.9, 26.4];
function scene(t, camY, p) {
  // sky
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, pal(p, SKY_T)); g.addColorStop(1, pal(p, SKY_B)); ctx.fillStyle = g; ctx.fillRect(-100, -100, W + 200, H + 200);
  const night = clamp(1 - Math.abs(p - .5) / .16), day = prog(p, .62, .9);
  for (const [x, y, r, ph] of STARS) circ(x, y, r, rgba(IV, night * (.3 + .7 * (.5 + .5 * Math.sin(t * 2 + ph)))));
  if (night > 0) { glow(820, 470, 260, '#CFE0FF', .25 * night); circ(820, 470, 52, rgba('#F4F1E6', night)); circ(838, 458, 46, rgba(pal(p, SKY_T), night)); }
  // sun rising from below as he climbs
  const sunY = lerp(2100, 620, prog(p, .58, 1)); if (p > .55) { glow(540, sunY, 900, '#FFE2A0', .55 * prog(p, .58, .75)); circ(540, sunY, 120, rgba('#FFF6DE', prog(p, .58, .7))); }
  if (day > 0) birds(t, day);
  // distant mountains (slow parallax)
  const my = 1500 - camY * .05; ctx.fillStyle = mixh(pal(p, SKY_B), NAVY, .35); ctx.beginPath(); ctx.moveTo(-50, H + 400); for (let x = -50; x <= W + 50; x += 30) ctx.lineTo(x, my - 140 * (.6 + .4 * Math.sin(x * .007 + 2)) - 80 * Math.sin(x * .017)); ctx.lineTo(W + 50, H + 400); ctx.fill();
  // storm: sea far below, rain, lightning
  const seaY = 1250 + 260 - camY * .9; if (seaY < H + 300) { ctx.fillStyle = '#0D141C'; ctx.fillRect(-100, seaY, W + 200, H); ctx.strokeStyle = 'rgba(160,180,200,.25)'; ctx.lineWidth = 3;
    for (let r = 0; r < 8; r++) { ctx.beginPath(); for (let x = -50; x <= W + 50; x += 20) ctx.lineTo(x, seaY + r * 45 + Math.sin(x * .02 + t * 2 + r) * 8); ctx.stroke(); } }
  const storm = 1 - prog(p, .2, .36);
  if (storm > 0) { ctx.strokeStyle = `rgba(190,205,225,${.32 * storm})`; ctx.lineWidth = 2; ctx.beginPath(); for (let i = 0; i < 120; i++) { const x = (h1(i) * 1400 + t * 300) % 1400 - 200, y = (h1(i + 9) * 2100 + t * 2100) % 2100 - 100; ctx.moveTo(x, y); ctx.lineTo(x - 22, y + 70); } ctx.stroke();
    for (const f of FLASH) { const k = Math.exp(-(t - f) * 7) * (t >= f ? 1 : 0); if (k > .01) { ctx.fillStyle = `rgba(210,220,255,${.35 * k * storm})`; ctx.fillRect(0, 0, W, H); ctx.strokeStyle = `rgba(235,240,255,${k * storm})`; ctx.lineWidth = 4; ctx.beginPath(); let x = 200 + h1(f) * 700, y = 0; ctx.moveTo(x, y); while (y < 900) { x += (h1(x + y) - .5) * 120; y += 70; ctx.lineTo(x, y); } ctx.stroke(); } } }
}
function cloudLayer(t, camY, p, fg) { // cloud bank around stones 22–40; he climbs through it
  for (let i = 0; i < 26; i++) { const wy = -(20 + i * .8) * STEP + (h1(i) - .5) * 200, d = fg ? 1.25 : .8, sy = (wy - camY) * d + 1250, x = h1(i * 5) * 1300 - 100 + Math.sin(t * .1 + i) * 30;
    if (sy < -300 || sy > H + 300) continue; if (fg && i % 3) continue;
    const c = mixh('#6B7690', '#FFFFFF', prog(p, .25, .55)); cloudBlob(x, sy, fg ? 1.3 : .9 + h1(i) * .4, c, fg ? .5 : .85, i); }
  if (!fg) for (let i = 0; i < 8; i++) { const wy = -(58 + i * 5.5) * STEP, sy = (wy - camY) * .7 + 1250; if (sy < -400 || sy > H + 400) continue; island(i % 2 ? 160 : 920, sy, .6 + h1(i) * .3, t, i); }
}
/* ---------- frame ---------- */
function render(t) {
  const c = climb(t), n = count(t), p = clamp((t - .4) / (N - .2));
  // figure world position
  const x0 = SX(c.from), x1 = SX(c.to), y0 = SY(c.from), y1 = SY(c.to), u = eio(c.u);
  const fx = lerp(x0, x1, u), fy = lerp(y0, y1, u) - Math.sin(c.u * Math.PI) * 150;
  // camera eases up behind him (screen anchor y=1250)
  const camY = lerp(y0, y1, eio(prog(t, JS(c.from) + .1, JE(c.from) + .25))) - (t > 99.9 ? eio(prog(t, 99.9, 101)) * 250 : 0);
  let sx = 0, sy = 0; for (const f of FLASH) if (t >= f && t - f < .8) { const k = Math.exp(-(t - f) * 6) * (1 - prog(t, 25, 32)); sx += noise1(t * 30) * 12 * k; sy += noise1(t * 33 + 4) * 12 * k; }
  ctx.save(); ctx.translate(sx, sy);
  scene(t, camY, p);
  cloudLayer(t, camY, p, false);
  const toS = wy => wy - camY + 1250;
  // the final gate of light at stone 100
  const gy = toS(SY(N)); if (gy > -600) { const k = prog(t, 99.85, 100.6); glow(540, gy - 260, 600 + 600 * k, '#FFF1C8', .5 + .5 * k);
    ctx.save(); ctx.strokeStyle = rgba(GOLD, .9); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(400, gy); ctx.lineTo(400, gy - 330); ctx.quadraticCurveTo(400, gy - 470, 540, gy - 520); ctx.quadraticCurveTo(680, gy - 470, 680, gy - 330); ctx.lineTo(680, gy); ctx.stroke();
    ctx.fillStyle = rgba('#FFF6DE', .55 + .45 * k); ctx.fill(); ctx.restore();
    if (k > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let j = 0; j < 24; j++) { const an = j / 24 * Math.PI * 2 + t * .2; ctx.fillStyle = rgba(GOLD, .12 * k); ctx.beginPath(); ctx.moveTo(540, gy - 260); ctx.lineTo(540 + Math.cos(an - .04) * 1800, gy - 260 + Math.sin(an - .04) * 1800); ctx.lineTo(540 + Math.cos(an + .04) * 1800, gy - 260 + Math.sin(an + .04) * 1800); ctx.fill(); } ctx.restore(); } }
  // stones: ahead (dim, waiting) and behind (falling away as light)
  for (let i = Math.max(0, n - 3); i <= Math.min(N, n + 8); i++) {
    const y = toS(SY(i)); if (y < -300 || y > H + 400) continue;
    const landed = i <= n && i > 0 ? prog(t, JE(i - 1), JE(i - 1) + .25) : 0;
    let a = 1, dy = 0, rot = 0; const behind = i < (c.u > .5 ? c.to : c.from) ;
    if (behind) { const lt = t - JE(i) + .05; const k = prog(lt, 0, 1.3); a = 1 - k; dy = k * k * 500; rot = (h1(i) - .5) * k * 1.2;
      for (let j = 0; j < 10; j++) circ(SX(i) + (h1(i * 9 + j) - .5) * 240, y + dy * .6 + j * 18 * k, 3 + h1(j) * 3, rgba(GOLD, (1 - k) * .8)); }
    const ahead = (i > n ? clamp(1 - (i - n - 1) * .15) : 1) * (.35 + .65 * prog(y, 450, 800));
    stone(SX(i) + noise1(t * .7 + i) * 6 * (i > n ? 1 : 0), y + dy + Math.sin(t * 1.3 + i) * 5, i, p, i === 0 ? 0 : Math.max(landed, i <= n ? 1 : 0), a * ahead, rot);
  }
  // climber
  let pose = 0; if (c.u <= 0) pose = -prog(t, JS(c.from) - .18, JS(c.from)); else if (c.u < 1) pose = Math.sin(c.u * Math.PI); else pose = -Math.exp(-(t - JE(c.from)) * 9) * .8;
  if (t < .42) pose = -prog(t, .24, .42);
  const land = c.u >= 1 ? Math.exp(-(t - JE(c.from)) * 5) : 0; if (land > .02) glow(fx, toS(fy), 180, GOLD, .6 * land);
  climber(fx, toS(fy), pose, t, p);
  cloudLayer(t, camY, p, true);
  ctx.restore();
  hud(t, n, p);
  // vignette
  const v = ctx.createRadialGradient(W / 2, H * .5, H * .3, W / 2, H * .5, H * .85); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${lerp(.55, .2, p)})`); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  const fin = prog(t, 100.3, 100.9); if (fin > 0) { ctx.fillStyle = rgba('#FFF8E8', fin * .85); ctx.fillRect(0, 0, W, H); hud(t, n, p, true); }
  const out = prog(t, END - .12, END); if (out > 0) { ctx.fillStyle = rgba('#FFF8E8', out); ctx.fillRect(0, 0, W, H); }
}
const AR = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
function hud(t, n, p, final = false) {
  const bright = prog(p, .64, .76), txt = final ? NAVY : mixh(IV, NAVY, bright), k = t % 1, pulse = t > .5 ? Math.exp(-Math.max(0, k - .53) * 6) * (k > .53 ? 1 : 0) : 0;
  if (!final) { const g = ctx.createLinearGradient(0, 0, 0, 640); g.addColorStop(0, `rgba(5,8,16,${.6 * (1 - bright)})`); g.addColorStop(1, 'rgba(5,8,16,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, 640); }
  ctx.save(); ctx.textAlign = 'center'; ctx.direction = 'rtl'; const intro = eo(prog(t, 0, .5));
  ctx.globalAlpha = intro; ctx.font = '700 92px Amiri'; ctx.fillStyle = txt; ctx.shadowColor = rgba(GOLD, .7 * pulse); ctx.shadowBlur = 30 * pulse;
  ctx.fillText('أَسْتَغْفِرُ اللَّهَ', 540, 270); ctx.shadowBlur = 0;
  ctx.direction = 'ltr'; ctx.font = 'italic 500 38px Cormorant'; ctx.fillStyle = rgba(txt, .85); ctx.fillText('Astaghfirullāh · I seek Allah’s forgiveness', 540, 330);
  // counter ring
  const cx = 540, cy = 470, R = 76, f = n / N;
  ctx.lineWidth = 7; ctx.strokeStyle = rgba(txt, .2); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 7); ctx.stroke();
  ctx.strokeStyle = GOLD; ctx.lineCap = 'round'; ctx.beginPath(); ctx.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(.001, f)); ctx.stroke();
  const land = n > 0 ? Math.exp(-(t - JE(n - 1)) * 7) : 0; if ([25, 50, 75, 100].includes(n)) glow(cx, cy, 200, GOLD, .5 * Math.exp(-(t - JE(n - 1)) * 2));
  ctx.font = `700 ${66 + 10 * land}px Messiri`; ctx.fillStyle = mixh(txt, GOLD, land * .8); ctx.textBaseline = 'middle'; ctx.fillText(AR(n), cx, cy - 4);
  ctx.font = '500 24px Messiri'; ctx.fillStyle = rgba(txt, .6); ctx.fillText('/ ١٠٠', cx, cy + 44);
  ctx.restore();
}
window.render = render; window.DURATION = END;
window.ready = Promise.all(['700 60px Messiri', '700 60px Amiri', 'italic 500 40px Cormorant'].map(f => document.fonts.load(f))).then(() => document.fonts.ready);
if (!location.search.includes('render')) window.ready.then(() => { const a = new Audio('final_audio.m4a'); a.play().catch(() => {}); const t0 = performance.now(); (function loop() { render(((performance.now() - t0) / 1000) % END); requestAnimationFrame(loop); })(); });
else document.body.classList.add('render');
