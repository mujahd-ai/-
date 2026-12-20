/* أتأرجح بين ذنب واستقامة — a calm, cinematic look: dusk mauve, peach light, mist and soft rain. A new character: a young man in a camel coat. */
const MAIN = document.getElementById('c'), mctx = MAIN.getContext('2d'); let ctx = mctx;
const OFF = document.createElement('canvas'); OFF.width = 1080; OFF.height = 1920; const octx = OFF.getContext('2d');
const W = 1080, H = 1920, END = 32.5; window.DURATION = END;
const INK = '#12151F', DUSK = '#262B40', SLATE = '#3A4058', MAUVE = '#5E4E66', ROSE = '#B48A8C', PEACH = '#F2C6A0', CREAM = '#F6EEE3', SAGE = '#8FA597', MIST = '#AEB4C8';
const COAT = '#A8825F', TR = '#3A3F55', SHOE = '#E9E4DC', SKIN = '#3E3137', HAIR = '#1C181B';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), prog = (t, s, e) => clamp((t - s) / (e - s)), lerp = (a, b, x) => a + (b - a) * x;
const eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, ss = x => x * x * (3 - 2 * x);
const h1 = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const hex = c => { const n = parseInt(c.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
const rgba = (c, a) => { const [r, g, b] = hex(c); return `rgba(${r},${g},${b},${a})`; };
const mix = (a, b, t) => { const A = hex(a), B = hex(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], t)).toString(16).padStart(2, '0')).join(''); };
const circ = (x, y, r, c) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, 7); ctx.fill(); };
const ell = (x, y, rx, ry, c) => { ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), 0, 0, 7); ctx.fill(); };
const P = (pts, c) => { ctx.fillStyle = c; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); ctx.fill(); };
function glow(x, y, r, col, a) { if (a <= 0 || r <= 0) return; const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, a)); g.addColorStop(.45, rgba(col, a * .3)); g.addColorStop(1, rgba(col, 0)); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); ctx.restore(); }
function vg(y0, y1, stops) { const g = ctx.createLinearGradient(0, y0, 0, y1); stops.forEach(([o, c]) => g.addColorStop(o, c)); return g; }
function sky(stops) { ctx.fillStyle = vg(0, H, stops); ctx.fillRect(-300, -300, W + 600, H + 600); }
function fog(y, h, col, a, t, sp = 10) { for (let i = 0; i < 5; i++) { const x = ((i * 380 + t * sp * (1 + i * .2)) % (W + 800)) - 400; ctx.fillStyle = (() => { const g = ctx.createRadialGradient(x, y, 0, x, y, h * 2); g.addColorStop(0, rgba(col, a)); g.addColorStop(1, rgba(col, 0)); return g; })(); ctx.fillRect(x - h * 2, y - h * 2, h * 4, h * 4); } }
function bokeh(t, n, col, a, area = [0, 0, W, H], seed = 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < n; i++) { const x = area[0] + h1(i + seed) * area[2] + Math.sin(t * .3 + i) * 14, y = area[1] + h1(i * 3 + seed) * area[3] + Math.cos(t * .25 + i) * 10, r = 10 + h1(i * 7 + seed) * 34; ctx.fillStyle = rgba(col, a * (.4 + .6 * h1(i * 11 + seed)) * (.7 + .3 * Math.sin(t + i))); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); } ctx.restore(); }
function motes(t, n, col, a, area, seed = 0) { for (let i = 0; i < n; i++) { const x = area[0] + (h1(i + seed) * area[2] + t * 6 * (h1(i * 2) - .5)) , y = area[1] + ((h1(i * 5 + seed) * area[3] - t * (4 + h1(i) * 8)) % area[3] + area[3]) % area[3]; circ(x, y, 1.2 + h1(i * 9) * 2, rgba(col, a * (.5 + .5 * Math.sin(t * 2 + i)))); } }
function rain(t, a, n = 160, col = MIST, slant = .18) { ctx.strokeStyle = rgba(col, a); ctx.lineWidth = 2; ctx.beginPath(); for (let i = 0; i < n; i++) { const L = 40 + h1(i) * 50, x = (h1(i * 3) * (W + 300) + t * 200 * slant) % (W + 300) - 150, y = (h1(i * 7) * H + t * (1400 + h1(i * 5) * 500)) % (H + 200) - 100; ctx.moveTo(x, y); ctx.lineTo(x - L * slant, y - L); } ctx.stroke(); }
function ground(y, c0, c1) { ctx.fillStyle = vg(y, H, [[0, c0], [1, c1]]); ctx.fillRect(-300, y, W + 600, H - y + 300); }
function lightCone(x, y, w0, w1, len, col, a) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, y, 0, y + len); g.addColorStop(0, rgba(col, a)); g.addColorStop(1, rgba(col, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - w0, y); ctx.lineTo(x + w0, y); ctx.lineTo(x + w1, y + len); ctx.lineTo(x - w1, y + len); ctx.fill(); ctx.restore(); }

/* ===================== the character rig ===================== */
// angles: 0 = hanging down, + = toward facing direction f. Legs [hip, knee]; arms [shoulder, elbow].
const WALK = ph => { const s = Math.sin(ph); return { lF: [.42 * s, -.15 - .35 * (1 - s) / 2], lB: [-.42 * s, -.15 - .35 * (1 + s) / 2], aF: [-.32 * s, .25], aB: [.32 * s, .25] }; };
function figure(x, y, h, o = {}) {
  const f = o.f ?? 1, th = o.lean || 0, C = o.sil, robe = o.robe, coat = o.coat || COAT;
  const lF = o.lF || [.05, 0], lB = o.lB || [-.05, 0], aF = o.aF || [.06, .12], aB = o.aB || [-.06, .1];
  const TH = .25 * h, SH = .24 * h, UA = .16 * h, FA = .15 * h, TL = .30 * h;
  const leg = a => { const kx = f * Math.sin(a[0]) * TH, ky = Math.cos(a[0]) * TH; return [kx, ky, kx + f * Math.sin(a[0] + a[1]) * SH, ky + Math.cos(a[0] + a[1]) * SH]; };
  const LF = leg(lF), LB = leg(lB);
  const [Hx, Hy] = o.hip || [x, y - Math.max(LF[3], LB[3]) - h * .02];
  const R = (px, py) => [Hx + f * (px * Math.cos(th) - py * Math.sin(th)), Hy + px * Math.sin(th) + py * Math.cos(th)];
  const [Sx, Sy] = R(0, -TL), nk = th + (o.head || 0);
  const Cx = Sx + f * Math.sin(nk) * h * .1, Cy = Sy - Math.cos(nk) * h * .1, hr = h * .066;
  const arm = a => { const ex = Sx + f * Math.sin(a[0] + th) * UA, ey = Sy + h * .02 + Math.cos(a[0] + th) * UA; return [ex, ey, ex + f * Math.sin(a[0] + a[1] + th) * FA, ey + Math.cos(a[0] + a[1] + th) * FA]; };
  const AF = arm(aF), AB = arm(aB), c = k => C || k;
  if (!C && !o.noShadow) ell(x, y, h * .2, h * .022, rgba(INK, .35));
  const limb = (x0, y0, p, w, col, abs) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(x0, y0); abs ? (ctx.lineTo(p[0], p[1]), ctx.lineTo(p[2], p[3])) : (ctx.lineTo(x0 + p[0], y0 + p[1]), ctx.lineTo(x0 + p[2], y0 + p[3])); ctx.stroke(); };
  const shoe = (L, col) => { const px = Hx + L[2], py = Hy + L[3]; ctx.save(); ctx.translate(px, py); ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(f * h * .025, h * .006, h * .05, h * .019, 0, 0, 7); ctx.fill(); ctx.restore(); };
  const legCol = robe ? robe : TR, lw = robe ? h * .1 : h * .072;
  const sleeveCol = robe || coat;
  // back arm, back leg
  limb(Sx, Sy + h * .02, AB, h * .058, c(mix(sleeveCol, INK, .35)), true); circ(AB[2], AB[3], h * .024, c(mix(SKIN, INK, .3)));
  limb(Hx, Hy, LB, lw, c(mix(legCol, INK, .3))); shoe(LB, c(mix(robe ? SKIN : SHOE, INK, .35)));
  limb(Hx, Hy, LF, lw, c(legCol)); shoe(LF, c(robe ? SKIN : SHOE));
  if (o.holdB) o.holdB(AB[2], AB[3]);
  // torso: coat (or robe)
  const flap = o.flap || 0, hem = robe ? (o.seated ? .08 : .44) : .14;
  const pts = [[-.075, -TL / h + .015], [.065, -TL / h + .015], [.078, -.2], [.068, -.06], [.092 + flap * .3, hem], [-.098 - flap, hem + flap * .1], [-.072, -.06], [-.085, -.2]].map(([px, py]) => R(px * h, py * h));
  const tg = ctx.createLinearGradient(Hx - h * .12 * f, 0, Hx + h * .12 * f, 0); tg.addColorStop(0, c(mix(robe || coat, INK, .35))); tg.addColorStop(.6, c(robe || coat)); tg.addColorStop(1, c(mix(robe || coat, PEACH, .2)));
  ctx.fillStyle = tg; ctx.beginPath(); pts.forEach(([px, py], i) => i ? ctx.lineTo(px, py) : ctx.moveTo(px, py)); ctx.closePath(); ctx.fill();
  if (!robe && !C) { const [a1, b1] = R(.015 * h, -TL + .015 * h), [a2, b2] = R(.03 * h, -TL * .55); ctx.strokeStyle = rgba(INK, .25); ctx.lineWidth = h * .006; ctx.beginPath(); ctx.moveTo(a1, b1); ctx.lineTo(a2, b2); ctx.stroke(); ell(Sx + f * h * .012, Sy + h * .005, h * .045, h * .022, CREAM); }
  // neck + head
  ctx.strokeStyle = c(SKIN); ctx.lineWidth = h * .042; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(Sx, Sy); ctx.lineTo(Cx - f * h * .008, Cy + hr * .6); ctx.stroke();
  if (o.hijab) { ctx.fillStyle = c(o.hijab); ctx.beginPath(); ctx.ellipse(Cx, Cy + hr * .1, hr * 1.18, hr * 1.25, 0, 0, 7); ctx.fill(); ctx.beginPath(); ctx.moveTo(Cx - hr * 1.15, Cy + hr * .3); ctx.quadraticCurveTo(Sx, Sy + h * .14, Cx + hr * 1.2, Cy + hr * .3); ctx.lineTo(Sx + h * .1, Sy + h * .12); ctx.lineTo(Sx - h * .1, Sy + h * .12); ctx.closePath(); ctx.fill(); ell(Cx + f * hr * .28, Cy + hr * .1, hr * .62, hr * .78, c(mix(SKIN, INK, .25))); }
  else {
    circ(Cx, Cy, hr, c(SKIN));
    if (!C) { ctx.fillStyle = o.beard || mix(SKIN, HAIR, .55); ctx.beginPath(); ctx.ellipse(Cx + f * hr * .2, Cy + hr * .42, hr * .75, hr * .58, 0, 0, Math.PI); ctx.fill(); }
    ctx.fillStyle = c(o.cap || o.hair || HAIR); ctx.beginPath(); ctx.ellipse(Cx - f * hr * .1, Cy - hr * .3, hr * 1.04, hr * (o.cap ? .62 : .78), f * -.15, Math.PI, 0); ctx.fill();
    if (!o.cap) { ctx.beginPath(); ctx.ellipse(Cx - f * hr * .55, Cy - hr * .05, hr * .5, hr * .55, 0, 0, 7); ctx.fill(); }
  }
  // front arm
  limb(Sx, Sy + h * .02, AF, h * .06, c(sleeveCol), true); circ(AF[2], AF[3], h * .025, c(SKIN)); if (o.hold) o.hold(AF[2], AF[3]);
  if (!C && o.rim !== 0) { ctx.save(); ctx.strokeStyle = rgba(o.rimCol || PEACH, .8); ctx.lineWidth = Math.max(2, h * .007); ctx.beginPath(); const s = (o.rimSide ?? 1) * f; ctx.arc(Cx, Cy, hr * 1.02, s > 0 ? -1.3 : Math.PI - 1.0, s > 0 ? 1.0 : Math.PI + 1.3); ctx.stroke(); ctx.restore(); }
  return { Cx, Cy, Sx, Sy, Hx, Hy, AF, AB };
}
const youth = (x, y, h, o = {}) => figure(x, y, h, o);
const CROUCH = k => ({ f: -1, hip: [lerp(590, 560, k), lerp(1345, 1480 - 520 * .49, k)], lF: [lerp(1.45, .05, k), lerp(-1.5, 0, k)], lB: [lerp(1.35, -.05, k), lerp(-1.4, 0, k)], lean: lerp(.5, -.04, k), head: lerp(.5, -.25, k), aF: [lerp(1.1, .05, k), lerp(1.95, .1, k)], aB: [lerp(1.0, -.05, k), lerp(2.0, .1, k)] });
const elder = (x, y, h, o = {}) => figure(x, y, h, Object.assign({ robe: '#D9D2C6', cap: CREAM, beard: '#CFCAC2', lean: .18 }, o));
const crowd = (x, y, h, col, i, t, mode) => { const s = Math.sin(t * 2 + i * 1.7); const arms = mode === 'cheer' ? { aF: [2.6 + .2 * s, .2], aB: [2.4 - .2 * s, .2] } : mode === 'point' ? { aF: [1.55, 0] } : {}; figure(x, y, h * (.9 + h1(i) * .15), Object.assign({ f: (mode === 'point' ? 1 : (i % 2 ? 1 : -1)), sil: col, robe: i % 3 ? null : col, hijab: i % 4 === 1 ? col : null, noShadow: 1, rim: 0 }, arms)); };

/* ---------- props ---------- */
function tag(x, y, str, t, t0, o = {}) { // a paper label hung on a thread — the names people give us
  const k = prog(t, t0, t0 + .5); if (k <= 0) return; const drop = o.fall ? eio(prog(t, o.fall, o.fall + .9)) : 0;
  const sw = Math.sin((t - t0) * 3.2) * .14 * Math.exp(-(t - t0) * 1.2) + (o.fall ? Math.sin(t * 6) * .3 * drop : 0), ty = lerp(y - 500, y, eo(k)) + drop * 900;
  ctx.save(); ctx.globalAlpha = 1 - drop; ctx.strokeStyle = rgba(CREAM, .6); ctx.lineWidth = 2; if (!o.fall || drop < .02) { ctx.beginPath(); ctx.moveTo(x, -50); ctx.lineTo(x, ty - 60); ctx.stroke(); }
  ctx.translate(x, ty); ctx.rotate(sw); ctx.font = `700 ${o.size || 64}px Amiri`; ctx.direction = 'rtl'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const w = ctx.measureText(str).width + 70, hh = (o.size || 64) * 1.5;
  ctx.shadowColor = rgba(INK, .5); ctx.shadowBlur = 30; ctx.shadowOffsetY = 12; ctx.fillStyle = o.bg || CREAM; ctx.beginPath(); ctx.moveTo(-w / 2 + 24, -hh / 2); ctx.lineTo(w / 2, -hh / 2); ctx.lineTo(w / 2, hh / 2); ctx.lineTo(-w / 2 + 24, hh / 2); ctx.lineTo(-w / 2, 0); ctx.closePath(); ctx.fill();
  ctx.shadowColor = 'transparent'; circ(-w / 2 + 30, 0, 7, rgba(INK, .4)); ctx.strokeStyle = rgba(CREAM, .6); ctx.beginPath(); ctx.moveTo(-w / 2 + 30, 0); ctx.lineTo(0, -60); ctx.stroke();
  ctx.fillStyle = o.fg || INK; ctx.fillText(str, 12, 4); ctx.restore();
}
function mosque(x, base, s, col, lit = 0) { ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(x, base - 150 * s, 120 * s, 125 * s, 0, Math.PI, 0); ctx.fill(); ctx.fillRect(x - 170 * s, base - 150 * s, 340 * s, 150 * s); ctx.fillRect(x - 260 * s, base - 420 * s, 34 * s, 420 * s); ctx.fillRect(x + 226 * s, base - 420 * s, 34 * s, 420 * s);
  P([[x - 268 * s, base - 420 * s], [x - 218 * s, base - 420 * s], [x - 243 * s, base - 500 * s]], col); P([[x + 218 * s, base - 420 * s], [x + 268 * s, base - 420 * s], [x + 243 * s, base - 500 * s]], col); ctx.fillRect(x - 3 * s, base - 320 * s, 6 * s, 50 * s);
  if (lit > 0) for (let i = -2; i <= 2; i++) { ctx.fillStyle = rgba(PEACH, .8 * lit); ctx.beginPath(); ctx.roundRect(x + i * 56 * s - 14 * s, base - 110 * s, 28 * s, 60 * s, [14 * s, 14 * s, 0, 0]); ctx.fill(); } }
function streetlamp(x, base, s, on, t) { ctx.fillStyle = mix(INK, SLATE, .3); ctx.fillRect(x - 7 * s, base - 760 * s, 14 * s, 760 * s); ctx.fillRect(x - 7 * s, base - 760 * s, 120 * s, 12 * s); P([[x + 80 * s, base - 748 * s], [x + 150 * s, base - 748 * s], [x + 132 * s, base - 715 * s], [x + 98 * s, base - 715 * s]], mix(INK, SLATE, .4));
  if (on > 0) { glow(x + 115 * s, base - 715 * s, 220 * s, PEACH, .7 * on); lightCone(x + 115 * s, base - 715 * s, 20 * s, 300 * s, 715 * s, PEACH, .16 * on); ell(x + 115 * s, base, 300 * s, 40 * s, rgba(PEACH, .12 * on)); } }
function tree(x, base, s, col, bend = 0, t = 0, leaves = 1) { ctx.strokeStyle = col; ctx.lineCap = 'round';
  const br = (x0, y0, a, L, w, d) => { if (d > 6 || L < 8) return; const a2 = a + bend * (d * .06) + Math.sin(t * 2 + d + x0 * .01) * .03 * bend; const x1 = x0 + Math.sin(a2) * L, y1 = y0 - Math.cos(a2) * L; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    if (d > 3 && leaves) circ(x1, y1, 18 * s * leaves, rgba(col, .9)); br(x1, y1, a2 - .45, L * .74, w * .68, d + 1); br(x1, y1, a2 + .38, L * .7, w * .68, d + 1); };
  br(x, base, bend * .15, 230 * s, 26 * s, 0); }

/* ===================== shots ===================== */
const SHOTS = [];
const shot = (s, e, cam, draw) => SHOTS.push({ s, e, cam, draw });
// 0 · "some see me as devout" — he prays in soft dawn light; silhouettes watch; a label drops on a thread
const prayRoom = (t, k) => {
  sky([[0, mix(MAUVE, DUSK, .3)], [.7, mix(MAUVE, ROSE, .25)], [1, DUSK]]);
  for (let i = 0; i < 3; i++) { const x = 230 + i * 310; ctx.fillStyle = vg(500, 1250, [[0, mix(PEACH, CREAM, .5)], [1, mix(ROSE, PEACH, .5)]]); ctx.beginPath(); ctx.moveTo(x - 105, 1250); ctx.lineTo(x - 105, 680); ctx.quadraticCurveTo(x, 520, x + 105, 680); ctx.lineTo(x + 105, 1250); ctx.fill(); }
  lightCone(540, 600, 360, 620, 900, PEACH, .14); ground(1250, mix(MAUVE, INK, .35), INK);
  ctx.fillStyle = vg(1320, 1480, [[0, '#7B3B45'], [1, '#5A2A35']]); ctx.beginPath(); ctx.moveTo(380, 1330); ctx.lineTo(900, 1330); ctx.lineTo(960, 1470); ctx.lineTo(330, 1470); ctx.fill(); ctx.strokeStyle = rgba(PEACH, .4); ctx.lineWidth = 3; ctx.stroke();
  motes(t, 40, PEACH, .5, [300, 500, 600, 900]);
  youth(680, 1420, 520, { f: 1, lF: [1.25, -2.8], lB: [1.2, -2.75], aF: [.55, -.25], aB: [.5, -.2], head: .3, lean: .05 });
  for (let i = 0; i < 5; i++) crowd(40 + i * 62, 1330 + (i % 2) * 18, 300, mix(INK, DUSK, .25), i, t, i === 2 || i === 4 ? 'point' : '');
};
const rainBench = (t) => {
  sky([[0, '#1B2030'], [.6, '#2A3145'], [1, '#141824']]); fog(900, 300, MIST, .06, t, 6);
  for (let i = 0; i < 8; i++) { ctx.fillStyle = mix(INK, DUSK, .4); ctx.fillRect(i * 150 - 30, 700 + h1(i) * 200, 130, 800); for (let j = 0; j < 6; j++) if (h1(i * 9 + j) > .6) { ctx.fillStyle = rgba(PEACH, .35); ctx.fillRect(i * 150 + 10 + (j % 2) * 50, 760 + h1(i) * 200 + Math.floor(j / 2) * 110, 26, 40); } }
  ground(1300, '#1E2333', INK); streetlamp(160, 1340, 1, .8, t);
  ctx.fillStyle = mix(INK, SLATE, .35); ctx.fillRect(420, 1260, 420, 20); ctx.fillRect(440, 1280, 16, 70); ctx.fillRect(805, 1280, 16, 70); ctx.fillRect(420, 1150, 420, 14);
  youth(600, 1350, 500, { f: -1, hip: [620, 1250], lF: [1.45, -1.45], lB: [1.4, -1.35], lean: .22, head: .4, aF: [.7, .5], aB: [.6, .5], rimCol: MIST });
  rain(t, .22);
};
shot(0, 1.96, [1.08, 0, 0, 1.02, 0, 0], (t) => { prayRoom(t); tag(680, 900, 'مُلتزِم', t, .1); });
// 1 · "others see me as a sinner" — the frame splits: same man, a rainy night, another label
shot(1.96, 4.45, [1.0, 0, 0, 1.03, 0, 0], (t) => {
  const k = eio(prog(t, 1.96, 2.45)), sx = lerp(W + 200, 540, k), tilt = 160;
  ctx.save(); ctx.beginPath(); ctx.moveTo(-300, -300); ctx.lineTo(sx + tilt, -300); ctx.lineTo(sx - tilt, H + 300); ctx.lineTo(-300, H + 300); ctx.clip(); ctx.translate(-lerp(0, 230, k), 0); prayRoom(t); tag(680, 900, 'مُلتزِم', t, -2); ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.moveTo(sx + tilt, -300); ctx.lineTo(W + 300, -300); ctx.lineTo(W + 300, H + 300); ctx.lineTo(sx - tilt, H + 300); ctx.clip(); ctx.translate(lerp(500, 230, k), 0); rainBench(t); tag(600, 860, 'صاحب ذنب', t, 2.2, { bg: '#2A2F42', fg: CREAM }); ctx.restore();
  ctx.strokeStyle = rgba(CREAM, .7); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(sx + tilt, -300); ctx.lineTo(sx - tilt, H + 300); ctx.stroke(); glow(sx, 960, 260, PEACH, .35);
});
// 2 · "and I — by Allah —" : alone in one soft light; the labels fall away
shot(4.45, 5.75, [1.0, 0, 0, 1.06, 0, -30], (t) => {
  sky([[0, INK], [1, '#1A1E2C']]); lightCone(540, 0, 80, 330, 1450, PEACH, .2); ell(540, 1420, 300, 46, rgba(PEACH, .18)); motes(t, 30, PEACH, .45, [300, 200, 480, 1200]);
  youth(540, 1420, 560, { f: 1, aF: [.05, .08], aB: [-.05, .08], head: -.05 });
  tag(380, 820, 'مُلتزِم', t, 3, { fall: 4.75 }); tag(730, 760, 'صاحب ذنب', t, 3, { fall: 4.95, bg: '#2A2F42', fg: CREAM });
});
// 3 · "I swing between sin… and uprightness" — a swing over a split world: storm to the left, dawn and a mosque to the right
shot(5.75, 8.95, [1.0, 0, 0, 1.04, 0, 0], (t) => {
  const ang = Math.sin((t - 5.75) * 2.1) * .38;
  const L = ctx.createLinearGradient(0, 0, W, 0); L.addColorStop(0, '#1B1F2D'); L.addColorStop(.45, '#3A3550'); L.addColorStop(.6, '#B98A8C'); L.addColorStop(1, '#F2C6A0'); ctx.fillStyle = L; ctx.fillRect(-300, -300, W + 600, H + 600);
  glow(900, 1150, 500, PEACH, .55); circ(900, 1160, 80, rgba(CREAM, .9));
  ctx.save(); ctx.globalAlpha = .6; rain(t, .3, 70, MIST, .25); ctx.restore(); fog(700, 260, INK, .25, t, 5);
  ctx.save(); ctx.font = '700 150px Amiri'; ctx.textAlign = 'center'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(MIST, .22); ctx.fillText('ذنب', 210, 640); ctx.fillStyle = rgba(CREAM, .35); ctx.fillText('استقامة', 860, 640); ctx.restore();
  ctx.fillStyle = mix(INK, DUSK, .2); ctx.beginPath(); ctx.moveTo(-300, 1380); ctx.quadraticCurveTo(300, 1300, 600, 1390); ctx.quadraticCurveTo(900, 1460, W + 300, 1360); ctx.lineTo(W + 300, H + 300); ctx.lineTo(-300, H + 300); ctx.fill();
  tree(120, 1390, 1.1, mix(INK, DUSK, .1), -.2, t, 0); mosque(900, 1400, .55, mix(MAUVE, INK, .35), .7);
  ctx.strokeStyle = mix(INK, DUSK, .1); ctx.lineWidth = 34; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-100, 330); ctx.quadraticCurveTo(540, 260, W + 100, 360); ctx.stroke();
  ctx.save(); ctx.translate(540, 300); ctx.rotate(-ang); ctx.strokeStyle = rgba(CREAM, .75); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-70, 0); ctx.lineTo(-70, 760); ctx.moveTo(70, 0); ctx.lineTo(70, 760); ctx.stroke();
  ctx.fillStyle = mix(COAT, INK, .4); ctx.fillRect(-110, 758, 220, 18);
  youth(0, 1060, 460, { f: 1, hip: [-10, 752], lF: [1.4 + ang * .5, -1.3 - ang * .6], lB: [1.35 + ang * .4, -1.2 - ang * .5], aF: [2.75, .1], aB: [2.7, .1], lean: -.1 - ang * .2 });
  ctx.restore();
});
// 4 · "if you think me a role model — no, by my Lord, I'm not fit for it": a pedestal that cracks
shot(8.95, 12.48, [1.06, 0, 30, 1.0, 0, 0], (t) => {
  sky([[0, '#12151F'], [.7, '#232739'], [1, '#2B2F44']]); lightCone(540, -100, 70, 300, 1500, PEACH, .2 + .06 * Math.sin(t * 2)); motes(t, 30, PEACH, .4, [330, 300, 420, 1100]);
  ground(1500, '#262A3C', '#14161F'); ell(540, 1505, 330, 40, rgba(PEACH, .14));
  const up = eio(prog(t, 9.05, 10.0)), crack = prog(t, 10.85, 11.35), sink = eio(prog(t, 11.35, 12.4)), down = eio(prog(t, 11.45, 12.2));
  const colH = 470 * up * (1 - .12 * sink), top = 1440 - colH;
  // base steps
  ctx.fillStyle = '#5E5A6E'; ctx.fillRect(330, 1468, 420, 34); ctx.fillStyle = '#6E6A80'; ctx.fillRect(360, 1440, 360, 30); ctx.fillStyle = rgba(CREAM, .18); ctx.fillRect(330, 1468, 420, 3); ctx.fillRect(360, 1440, 360, 3);
  if (colH > 2) {
    ctx.save(); ctx.beginPath(); ctx.rect(390, top, 300, colH); ctx.clip();
    const g = ctx.createLinearGradient(390, 0, 690, 0); g.addColorStop(0, '#5C586C'); g.addColorStop(.35, '#A9A4B6'); g.addColorStop(.6, '#C9C3D2'); g.addColorStop(1, '#6A6579'); ctx.fillStyle = g; ctx.fillRect(390, top, 300, colH);
    for (let i = 0; i < 7; i++) { ctx.fillStyle = rgba(INK, .08); ctx.fillRect(408 + i * 40, top, 10, colH); }
    // engraved, gold
    const gl = prog(t, 9.6, 10.2) * (1 - crack * .7); ctx.font = '700 118px Ar2'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'rtl';
    ctx.fillStyle = rgba(INK, .35); ctx.fillText('قدوة', 543, top + colH * .5 + 4); ctx.fillStyle = mix('#8E7A5A', '#F2CF8C', gl); ctx.shadowColor = rgba('#F2CF8C', .7 * gl); ctx.shadowBlur = 30 * gl; ctx.fillText('قدوة', 540, top + colH * .5);
    ctx.restore();
    // capital
    ctx.fillStyle = '#B9B3C4'; ctx.fillRect(370, top - 34, 340, 36); ctx.fillStyle = '#D3CDDC'; ctx.fillRect(370, top - 34, 340, 5); ctx.fillStyle = '#8E8A9C'; ctx.fillRect(385, top - 4, 310, 8);
    if (crack > 0) { ctx.strokeStyle = rgba(INK, .95); ctx.lineWidth = 5; ctx.lineJoin = 'miter'; const pts = [[566, top - 34], [528, top + 40], [574, top + colH * .3], [512, top + colH * .5], [560, top + colH * .7], [518, top + colH]]; const n = crack * (pts.length - 1);
      ctx.beginPath(); ctx.moveTo(...pts[0]); for (let i = 1; i <= Math.ceil(n); i++) { const p0 = pts[i - 1], p1 = pts[i], q = Math.min(1, n - i + 1); ctx.lineTo(lerp(p0[0], p1[0], q), lerp(p0[1], p1[1], q)); } ctx.stroke();
      ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(574, top + colH * .3); ctx.lineTo(620, top + colH * .36); ctx.moveTo(512, top + colH * .5); ctx.lineTo(460, top + colH * .46); ctx.stroke();
      for (let i = 0; i < 10; i++) { const k = prog(t, 10.9 + i * .05, 11.7 + i * .05); if (k <= 0 || k >= 1) continue; ctx.fillStyle = '#9C97A6'; ctx.fillRect(520 + (h1(i) - .5) * 160 + (h1(i * 3) - .5) * 120 * k, top + colH * h1(i * 5) + k * k * 600, 9, 7); } }
  }
  // him: carried up, head bowing at the crack, then stepping down to the ground
  const hx = lerp(540, 800, down), hy = (down > 0 ? lerp(top - 34, 1500, down) - Math.sin(down * Math.PI) * 110 : top - 34);
  youth(hx, hy, 440, { f: 1, head: lerp(-.08, .35, prog(t, 10.8, 11.3)), aF: [.08, .1], noShadow: down < .95, ...(down > 0 && down < 1 ? { lF: [.55, -.7], lB: [-.25, -.35] } : {}) });
  // the crowd: two rows on each side, turned toward him
  const mode = t < 10.95 ? 'cheer' : '', cs = eo(prog(t, 8.95, 9.4));
  [[0, 1530, 330, mix(INK, DUSK, .45)], [1, 1640, 400, mix(INK, DUSK, .12)]].forEach(([row, y, hh, col]) => { for (let i = 0; i < 4; i++) { const xl = (row ? 40 : 30) + i * (row ? 78 : 70), xr = W - xl; const g = row * 10 + i;
    figure(xl - (1 - cs) * 200, y, hh * (.92 + h1(g) * .12), { f: 1, sil: col, noShadow: 1, rim: 0, hijab: g % 3 === 1 ? col : null, ...(mode ? { aF: [2.5 + .25 * Math.sin(t * 5 + g), .15], aB: [2.3 - .2 * Math.sin(t * 5 + g), .2] } : { aF: [.1, .1] }) });
    figure(xr + (1 - cs) * 200, y, hh * (.92 + h1(g + 7) * .12), { f: -1, sil: col, noShadow: 1, rim: 0, hijab: g % 3 === 2 ? col : null, ...(mode ? { aF: [2.5 + .25 * Math.sin(t * 5 + g + 1), .15], aB: [2.3 - .2 * Math.sin(t * 5 + g + 2), .2] } : { aF: [.1, .1] }) }); } });
});
// 5 · "I am human — I hit, and I miss": an archer at dusk; the first arrow finds the gold, the second flies wide
const TGT = [850, 1150];
function target(x, y, r, t, hitAt) { const sh = hitAt && t > hitAt ? Math.sin((t - hitAt) * 40) * 6 * Math.exp(-(t - hitAt) * 6) : 0;
  ctx.strokeStyle = '#5A4636'; ctx.lineWidth = 14; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x - 70, y + 40); ctx.lineTo(x - 110, 1480); ctx.moveTo(x + 70, y + 40); ctx.lineTo(x + 110, 1480); ctx.moveTo(x, y + 60); ctx.lineTo(x + 30, 1480); ctx.stroke();
  ctx.save(); ctx.translate(x + sh, y); ell(8, 10, r * .34, r, rgba(INK, .35)); ctx.scale(.34, 1);
  [['#F4EEE4', 1], ['#2E2F3A', .82], ['#3E7CB1', .64], ['#D94A3D', .46], ['#F2C14E', .28], ['#F7DC7A', .12]].forEach(([c, k]) => circ(0, 0, r * k, c));
  ctx.strokeStyle = rgba(INK, .25); ctx.lineWidth = 3; [1, .82, .64, .46, .28].forEach(k => { ctx.beginPath(); ctx.arc(0, 0, r * k, 0, 7); ctx.stroke(); }); ctx.restore(); }
function arrowAt(x, y, ang, len = 150, a = 1) { ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(ang); ctx.strokeStyle = '#E6DCCB'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-len, 0); ctx.lineTo(0, 0); ctx.stroke(); P([[6, 0], [-14, -8], [-14, 8]], '#BFC3CC'); P([[-len, 0], [-len - 22, -12], [-len + 6, 0], [-len - 22, 12]], PEACH); ctx.restore(); }
shot(12.48, 15.12, [1.04, 0, 0, 1.0, 0, 0], (t) => {
  sky([[0, '#2A2E46'], [.45, '#7C6680'], [.62, '#E3B49A'], [.66, '#6B6079'], [1, '#22263A']]); glow(540, 1060, 560, PEACH, .4);
  ctx.fillStyle = rgba(INK, .45); ctx.beginPath(); ctx.moveTo(-300, 1260); for (let x = -300; x <= W + 300; x += 60) ctx.lineTo(x, 1190 - 60 * Math.sin(x * .006 + 1) - 30 * Math.sin(x * .017)); ctx.lineTo(W + 300, 1260); ctx.fill();
  ground(1250, '#3D3A52', '#1B1D2B'); for (let i = 0; i < 60; i++) { const x = h1(i) * W, y = 1300 + h1(i * 3) * 400; ctx.strokeStyle = rgba(SAGE, .25); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.sin(t * 2 + i) * 4, y - 14 - h1(i * 5) * 16); ctx.stroke(); }
  const H1 = 13.72, H2 = 14.35; target(...TGT, 150, t, H1);
  // two draws: draw1 12.6→13.4, release 13.45; draw2 13.8→14.05, release 14.1
  const d1 = eio(prog(t, 12.6, 13.35)) * (t < 13.45 ? 1 : 0), d2 = eio(prog(t, 13.8, 14.05)) * (t < 14.1 ? 1 : 0), draw = Math.max(d1, d2);
  const fig = youth(290, 1480, 500, { f: 1, lF: [.28, -.05], lB: [-.3, -.05], aF: [1.57, 0], aB: [lerp(1.5, -1.45, draw), lerp(0, 2.75, draw)], head: .02, lean: -.03 });
  const [bx, by] = [fig.AF[2], fig.AF[3]], sx = lerp(bx - 18, fig.AB[2], draw);
  ctx.strokeStyle = '#6B4A34'; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(bx - 30, by - 170); ctx.quadraticCurveTo(bx + 70, by, bx - 30, by + 170); ctx.stroke();
  ctx.strokeStyle = rgba(CREAM, .7); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(bx - 30, by - 170); ctx.lineTo(sx, by); ctx.lineTo(bx - 30, by + 170); ctx.stroke();
  if (draw > .05) arrowAt(bx + 30, by, 0, bx + 30 - sx);
  // arrow 1 → the gold
  const k1 = prog(t, 13.45, H1); if (t >= 13.45) { if (k1 < 1) { const x = lerp(bx + 30, TGT[0] - 2, k1), y = lerp(by, TGT[1], k1) - Math.sin(k1 * Math.PI) * 30; arrowAt(x, y, Math.atan2(TGT[1] - by, TGT[0] - bx) - Math.cos(k1 * Math.PI) * .08); } else { arrowAt(TGT[0] - 2, TGT[1], .03); const f = prog(t, H1, H1 + .6); glow(TGT[0], TGT[1], 200, '#F7DC7A', .7 * (1 - f)); ctx.strokeStyle = rgba('#F7DC7A', .8 * (1 - f)); ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(TGT[0], TGT[1], 40 + 160 * eo(f), 40 + 160 * eo(f), 0, 0, 7); ctx.stroke(); } }
  // arrow 2 → wide, over the target and into the grass
  const k2 = prog(t, 14.1, H2 + .25); if (t >= 14.1) { const end = [1030, 1520]; if (k2 < 1) { const x = lerp(bx + 30, end[0], k2), y = lerp(by, end[1], k2 * k2) - Math.sin(k2 * Math.PI) * 330, dx = (end[0] - bx), dy = (end[1] - by) * 2 * k2 - Math.cos(k2 * Math.PI) * Math.PI * 330; arrowAt(x, y, Math.atan2(dy, dx)); } else arrowAt(end[0], end[1], 1.1, 110); }
  const m = prog(t, 14.55, 15.1); if (m > 0) { ctx.save(); ctx.globalAlpha = .6 * (1 - m); ctx.strokeStyle = CREAM; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(1030, 1520, 20 + 60 * m, 6 + 14 * m, 0, 0, 7); ctx.stroke(); ctx.restore(); }
});
// 6 · "I overcome Satan, and he overcomes me": a rope pulled toward the light; the other end lost in dark smoke
shot(15.12, 17.88, [1.0, 0, 0, 1.03, 0, 0], (t) => {
  const L = ctx.createLinearGradient(0, 0, W, 0); L.addColorStop(0, '#0E1018'); L.addColorStop(.5, '#2A2C40'); L.addColorStop(1, '#C59A8E'); ctx.fillStyle = L; ctx.fillRect(-300, -300, W + 600, H + 600);
  glow(1100, 900, 700, PEACH, .5); ground(1420, '#1E2030', INK);
  const win = eio(prog(t, 15.2, 16.3)), lose = eio(prog(t, 16.4, 17.4)), off = 140 * win - 260 * lose, x = 640 + off;
  for (let i = 0; i < 16; i++) { const a = t * .4 + i; const sx = 60 + Math.sin(a) * 50 + (i % 4) * 40 + off * .3, sy = 1100 + Math.cos(a * 1.3) * 160 + (i % 5) * 30 - 60; const g = ctx.createRadialGradient(sx, sy, 0, sx, sy, 220); g.addColorStop(0, rgba('#05060A', .55)); g.addColorStop(1, rgba('#05060A', 0)); ctx.fillStyle = g; ctx.fillRect(sx - 220, sy - 220, 440, 440); }
  const fig = youth(x, 1430, 480, { f: -1, lean: lose > .1 ? .25 * lose - .3 * (1 - lose) : -.32, lF: lose > .1 ? [.5, -.4] : [.42, -.05], lB: lose > .1 ? [-.2, -.5] : [-.4, -.1], aF: [1.5, -.05], aB: [1.4, 0], head: .05 });
  ctx.strokeStyle = '#8A7A68'; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(fig.AF[2], fig.AF[3]); ctx.quadraticCurveTo((fig.AF[2] + 0) / 2, fig.AF[3] + 30, -60, fig.AF[3] + 10 + Math.sin(t * 5) * 6); ctx.stroke();
  for (let i = 0; i < 9; i++) { const sx = 60 + Math.sin(t * .7 + i) * 40, sy = 1150 + Math.cos(t + i * 2) * 130; const g = ctx.createRadialGradient(sx, sy, 0, sx, sy, 180); g.addColorStop(0, rgba('#05060A', .7)); g.addColorStop(1, rgba('#05060A', 0)); ctx.fillStyle = g; ctx.fillRect(sx - 180, sy - 180, 360, 360); }
});
// 7 · "if you find good in me": he holds his umbrella over an old man in the rain
shot(17.88, 19.92, [1.05, 0, 0, 1.0, 0, 0], (t) => {
  rainBench.bg = 1; sky([[0, '#1B2030'], [1, '#2A3145']]); for (let i = 0; i < 7; i++) { bokeh(t, 14, i % 2 ? PEACH : ROSE, .06, [0, 300, W, 900], i); break; }
  ground(1350, '#22283A', INK); ell(540, 1420, 360, 30, rgba(PEACH, .08));
  elder(400, 1450, 470, { f: 1, aF: [.5, .2], hold: (hx, hy) => { ctx.strokeStyle = '#6B5A48'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(hx + 20, 1450); ctx.stroke(); }, rimCol: PEACH });
  const um = eo(prog(t, 18.0, 18.6));
  youth(680, 1450, 520, { f: -1, aF: [2.55, -.1], aB: [.1, .1], head: .12, hold: (hx, hy) => { const ux = lerp(hx, 520, um), uy = hy - 220; ctx.strokeStyle = '#2A2A2E'; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(hx, hy + 10); ctx.lineTo(ux, uy); ctx.stroke(); ctx.fillStyle = vg(uy - 80, uy + 40, [[0, '#4B5A6E'], [1, '#2C3646']]); ctx.beginPath(); ctx.moveTo(ux - 270, uy + 40); ctx.quadraticCurveTo(ux, uy - 160, ux + 270, uy + 40); ctx.quadraticCurveTo(ux + 200, uy + 20, ux + 135, uy + 40); ctx.quadraticCurveTo(ux + 70, uy + 20, ux, uy + 40); ctx.quadraticCurveTo(ux - 70, uy + 20, ux - 135, uy + 40); ctx.quadraticCurveTo(ux - 200, uy + 20, ux - 270, uy + 40); ctx.fill(); } });
  ctx.save(); ctx.beginPath(); ctx.rect(-300, -300, 1700, 2600); ctx.moveTo(260, 0); ctx.lineTo(260, 1450); ctx.lineTo(800, 1450); ctx.lineTo(800, 0); ctx.clip('evenodd'); rain(t, .25); ctx.restore(); ctx.save(); ctx.beginPath(); ctx.rect(260, 0, 540, 1140); ctx.clip(); rain(t, .25); ctx.restore();
});
// 8 · "pray for my father, and pray for my mother": a warm room at night, two parents with raised hands
shot(19.92, 21.25, [1.12, -120, 0, 1.12, 120, 0], (t) => {
  sky([[0, '#3A2E35'], [1, '#22202A']]); ctx.fillStyle = '#1B1D2B'; ctx.fillRect(390, 420, 300, 380); ctx.strokeStyle = '#5A4648'; ctx.lineWidth = 16; ctx.strokeRect(390, 420, 300, 380); ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(540, 420); ctx.lineTo(540, 800); ctx.moveTo(390, 610); ctx.lineTo(690, 610); ctx.stroke();
  circ(610, 500, 36, CREAM); circ(624, 490, 32, '#1B1D2B'); for (let i = 0; i < 12; i++) circ(400 + h1(i) * 280, 440 + h1(i * 3) * 340, 1.5, rgba(CREAM, .6));
  glow(140, 900, 420, PEACH, .45); ctx.fillStyle = '#6B4B45'; ctx.fillRect(180, 1180, 720, 160); ctx.fillRect(160, 1060, 760, 140); ctx.fillStyle = '#5A3D38'; ctx.fillRect(150, 1100, 50, 260); ctx.fillRect(880, 1100, 50, 260); ground(1380, '#2B2430', '#18161E');
  const dua = { aF: [1.15, 1.3], aB: [1.05, 1.35], head: .12 };
  figure(380, 1360, 470, { f: 1, robe: '#E4DDD2', cap: CREAM, beard: '#D6D0C8', hip: [380, 1200], lF: [1.5, -1.45], lB: [1.45, -1.4], seated: 1, ...dua, rimCol: PEACH });
  figure(700, 1360, 450, { f: -1, robe: '#3A3442', hijab: '#2E2936', hip: [700, 1205], lF: [1.5, -1.45], lB: [1.45, -1.4], seated: 1, ...dua, rimCol: PEACH });
  motes(t, 20, PEACH, .4, [150, 700, 800, 600]);
});
// 9 · "and pray that I stay firm": wind on a hilltop — the tree bends, he doesn't
shot(21.25, 22.9, [1.0, 0, 0, 1.05, 0, -20], (t) => {
  sky([[0, '#2C3048'], [.6, '#6E5E78'], [1, '#B48A8C']]); fog(900, 300, MIST, .1, t, 80);
  ctx.fillStyle = '#20243A'; ctx.beginPath(); ctx.moveTo(-300, 1460); ctx.quadraticCurveTo(540, 1260, W + 300, 1460); ctx.lineTo(W + 300, H + 300); ctx.lineTo(-300, H + 300); ctx.fill();
  const gust = .6 + .25 * Math.sin(t * 3.1); tree(860, 1360, 1.05, '#1A1D2E', -gust, t, .9);
  for (let i = 0; i < 26; i++) { const x = W - ((t * 700 + h1(i) * 1600) % 1600), y = 700 + h1(i * 3) * 700 + Math.sin(t * 4 + i) * 30; ctx.save(); ctx.translate(x, y); ctx.rotate(t * 5 + i); ell(0, 0, 9, 4, rgba(i % 2 ? '#1A1D2E' : ROSE, .8)); ctx.restore(); }
  ctx.strokeStyle = rgba(CREAM, .15); ctx.lineWidth = 2; for (let i = 0; i < 8; i++) { const x = W - ((t * 1200 + h1(i * 7) * 1600) % 1600), y = 600 + h1(i * 5) * 800; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 140, y); ctx.stroke(); }
  youth(470, 1310, 560, { f: 1, lean: .12, flap: .12 + .06 * Math.sin(t * 9), lF: [.18, -.05], lB: [-.2, -.05], aF: [.05, .15], head: -.08 });
});
// 10 · "and if you find otherwise in me": the curb, the streetlight, the rain
shot(22.9, 25.65, [1.06, 0, 0, 1.0, 0, 0], (t) => {
  sky([[0, '#151925'], [1, '#232839']]); fog(1100, 300, MIST, .05, t, 6); bokeh(t, 16, PEACH, .05, [0, 400, W, 700], 3);
  ground(1480, '#1D2131', INK); streetlamp(820, 1480, 1.15, .9, t); ctx.fillStyle = vg(1350, 1480, [[0, '#3A3F55'], [1, '#262A3B']]); ctx.fillRect(-300, 1350, W + 600, 130); ctx.fillStyle = '#454A62'; ctx.fillRect(-300, 1346, W + 600, 8);
  youth(560, 1480, 520, CROUCH(0));
  rain(t, .28); for (let i = 0; i < 10; i++) { const r = ((t * 1.3 + h1(i)) % 1); ctx.strokeStyle = rgba(MIST, .3 * (1 - r)); ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(h1(i * 3) * W, 1450 + h1(i * 5) * 300, 10 + 40 * r, 3 + 10 * r, 0, 0, 7); ctx.stroke(); }
});
// 11 · "pray that I am guided": the light finds him; he rises; the path lights up toward a mosque at dawn
shot(25.65, END + 1, [1.0, 0, 0, 1.06, 0, 40], (t) => {
  const dawn = eio(prog(t, 26.2, 28.5)), rise = eio(prog(t, 25.9, 26.8)), walk = eio(prog(t, 27.2, 30.6)), close = eio(prog(t, 30.2, 31.6));
  sky([[0, mix('#151925', '#3B3A58', dawn)], [.55, mix('#232839', '#C99A92', dawn)], [.7, mix('#232839', '#F2C6A0', dawn)], [1, mix(INK, '#2A2638', dawn)]]);
  glow(540, 1080, 600 + 200 * close, PEACH, .5 * dawn + .25 * close); mosque(540, 1100, .5, mix(INK, '#4B3E55', dawn * .5), dawn + close * .4);
  ground(1100, mix('#1D2131', '#4A3E52', dawn), INK); ctx.save(); ctx.globalAlpha = 1 - prog(t, 26.6, 27.2); ctx.fillStyle = '#2C3044'; ctx.fillRect(-300, 1350, W + 600, 130); ctx.restore();
  for (let i = 0; i < 9; i++) { const k = i / 8, y = lerp(1700, 1110, Math.pow(k, .55)), sw = lerp(150, 14, Math.pow(k, .55)), on = prog(t, 26.0 + i * .14, 26.4 + i * .14); ell(540, y, sw, sw * .22, on > 0 ? rgba(PEACH, .25 + .6 * on) : rgba(INK, .4)); if (on > 0) glow(540, y, sw * 2, PEACH, .3 * on); }
  lightCone(540, 0, 50, 220, 1400, CREAM, .18 * (1 - dawn * .6) * prog(t, 25.7, 26.1));
  ctx.save(); ctx.globalAlpha = 1 - dawn; rain(t, .25 * (1 - prog(t, 25.8, 26.6))); ctx.restore();
  motes(t, 30, PEACH, .45 * dawn, [200, 700, 680, 900]);
  if (t < 27.2) youth(560, 1480, 520, CROUCH(rise));
  else { // the same man, walking up the lit path — smaller with distance, fading into the mosque's light at the very end
    const s = lerp(1, .2, walk), y = lerp(1480, 1135, walk), x = lerp(560, 540, walk);
    ctx.save(); ctx.globalAlpha = 1 - prog(t, 30.4, 31.2); youth(x, y, 520 * s, { f: -1, ...(walk < .995 ? WALK((t - 27.2) * 4.2) : {}), head: -.05, rimCol: PEACH }); ctx.restore(); }
});
/* ===================== words (top, quiet) ===================== */
const SUBS = [
  [0.05, 1.75, 'ويراني البعضُ *ملتزمًا*', 'Some see me as devout,'],
  [1.96, 4.1, 'ويراني الآخرُ *صاحبَ ذنب*', 'others, as a sinner.'],
  [4.48, 6.95, 'وأنا واللهِ *أتأرجحُ* بين ذنبٍ', 'And I — by Allah — swing between sin'],
  [7.3, 8.8, '*واستقامة*', 'and uprightness.'],
  [8.96, 10.65, 'فإن ظننتم أنّي *قدوة*', 'So if you take me for a role model —'],
  [10.76, 12.3, 'فلا وربّي *لا أصلح*', 'no, by my Lord, I am not fit for it.'],
  [12.52, 13.42, 'فإنّي *بشر*', 'I am only human:'],
  [13.48, 14.95, '*أصيبُ* وأخطئ', 'I hit the mark, and I miss.'],
  [15.2, 17.6, 'وأغلبُ الشيطانَ *ويغلبني*', 'I overcome Satan, and he overcomes me.'],
  [17.96, 19.06, 'فإن وجدتم منّي *خيرًا*', 'So if you find good in me,'],
  [19.08, 21.2, 'فادعوا *لأبي* وادعوا *لأمّي*', 'pray for my father, pray for my mother,'],
  [21.24, 22.7, 'وادعوا لي *بالثبات*', 'and pray that I stay firm.'],
  [22.92, 25.3, 'وإن وجدتم منّي *غيرَ ذلك*', 'And if you find otherwise in me,'],
  [25.72, 27.3, 'فادعوا لي *بالهداية*', 'pray that I am guided.'],
];
function words(t) {
  const s = SUBS.find(S => t >= S[0] - .05 && t < S[1] + .4); if (!s) return;
  const out = prog(t, s[1], s[1] + .35);
  // Arabic: word-by-word, rising out of a soft blur
  ctx.save(); ctx.textBaseline = 'middle'; ctx.direction = 'rtl'; ctx.font = '700 84px Ar2';
  const ws = s[2].split(' ').map(w => ({ s: w.replace(/\*/g, ''), hi: w.includes('*') })); ws.forEach(w => w.w = ctx.measureText(w.s).width);
  const sp = 24, tot = ws.reduce((a, w) => a + w.w, 0) + sp * (ws.length - 1), sc = Math.min(1, 960 / tot); let x = 540 + tot * sc / 2;
  ws.forEach((w, i) => { const k = eo(prog(t, s[0] + i * .09, s[0] + i * .09 + .5)); if (k > 0) { ctx.save(); ctx.globalAlpha = k * (1 - out); const bl = (1 - k) * 10 + out * 8; if (bl > .3) ctx.filter = `blur(${bl.toFixed(1)}px)`;
    ctx.translate(x - w.w * sc / 2, 290 + (1 - k) * 26 - out * 16); ctx.scale(sc, sc); ctx.textAlign = 'center'; ctx.shadowColor = rgba(INK, .75); ctx.shadowBlur = 28; ctx.fillStyle = w.hi ? PEACH : CREAM; ctx.fillText(w.s, 0, 0); ctx.restore(); }
    x -= (w.w + sp) * sc; });
  ctx.restore();
  // ornament: thin lines with a small diamond
  const o = eo(prog(t, s[0] + .25, s[0] + .8)) * (1 - out); if (o > 0) { ctx.save(); ctx.globalAlpha = o; ctx.fillStyle = rgba(PEACH, .75); const L = 120 * o; ctx.fillRect(540 - 22 - L, 379, L, 2); ctx.fillRect(540 + 22, 379, L, 2); ctx.translate(540, 380); ctx.rotate(Math.PI / 4); ctx.fillRect(-7, -7, 14, 14); ctx.restore(); }
  // English: larger, airy
  const e = eo(prog(t, s[0] + .35, s[0] + .9)) * (1 - out); if (e > 0) { ctx.save(); ctx.globalAlpha = e; ctx.font = 'italic 500 54px En'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'ltr'; ctx.letterSpacing = '1.5px';
    const w = ctx.measureText(s[3]).width, k = Math.min(1, 980 / w); ctx.translate(540, 462 + (1 - e) * 12); ctx.scale(k, k); ctx.fillStyle = rgba(CREAM, .88); ctx.shadowColor = rgba(INK, .8); ctx.shadowBlur = 18; ctx.fillText(s[3], 0, 0); ctx.restore(); }
}
function verse(t) {
  const t0 = 27.55, out = prog(t, END - .8, END); if (t < t0) return;
  const fade = (s0, d = .6) => eo(prog(t, t0 + s0, t0 + s0 + d)) * (1 - out);
  ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  // label
  ctx.globalAlpha = fade(0); ctx.direction = 'rtl'; ctx.font = '500 36px Ar2'; ctx.fillStyle = rgba(PEACH, .9); ctx.fillText('قال الله تعالى', 540, 200);
  ctx.fillStyle = rgba(PEACH, .5); ctx.fillRect(330, 199, 90, 2); ctx.fillRect(660, 199, 90, 2);
  // the verse, word by word
  const L = [['رَبَّنَا', 'لَا', 'تُزِغْ', 'قُلُوبَنَا'], ['بَعْدَ', 'إِذْ', 'هَدَيْتَنَا']]; let wi = 0;
  ctx.font = '700 98px Amiri';
  L.forEach((line, li) => { const ws = line.map(w => ctx.measureText(w).width), sp = 34, tot = ws.reduce((a, b) => a + b, 0) + sp * (ws.length - 1); let x = 540 + tot / 2; const y = 330 + li * 140;
    line.forEach((w, i) => { const k = fade(.3 + wi * .16, .7); wi++; if (k > 0) { ctx.save(); ctx.globalAlpha = k; if (k < .98) ctx.filter = `blur(${((1 - k) * 10).toFixed(1)}px)`; ctx.direction = 'rtl'; ctx.textAlign = 'center'; ctx.fillStyle = CREAM; ctx.shadowColor = rgba(INK, .7); ctx.shadowBlur = 26; ctx.fillText(w, x - ws[i] / 2, y + (1 - k) * 20); ctx.restore(); } x -= ws[i] + sp; }); });
  // brackets
  const kb = fade(.2, .8); ctx.globalAlpha = kb; ctx.font = '700 100px Amiri'; ctx.fillStyle = rgba(PEACH, .8); ctx.direction = 'ltr'; ctx.fillText('﴿', 945, 395); ctx.fillText('﴾', 135, 395);
  // divider + translation + reference
  ctx.globalAlpha = fade(1.6); ctx.fillStyle = rgba(PEACH, .75); const dl = 130 * eo(prog(t, t0 + 1.6, t0 + 2.3)); ctx.fillRect(518 - dl, 559, dl, 2); ctx.fillRect(562, 559, dl, 2); ctx.save(); ctx.translate(540, 560); ctx.rotate(Math.PI / 4); ctx.fillRect(-7, -7, 14, 14); ctx.restore();
  ctx.globalAlpha = fade(1.9, .8); ctx.font = 'italic 500 52px En'; ctx.direction = 'ltr'; ctx.fillStyle = rgba(CREAM, .9); ctx.shadowColor = rgba(INK, .7); ctx.shadowBlur = 16; ctx.fillText('“Our Lord, let not our hearts swerve', 540, 645); ctx.fillText('after You have guided us.”', 540, 712); ctx.shadowBlur = 0;
  ctx.globalAlpha = fade(2.4); ctx.font = '600 34px Ar2'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(PEACH, .9); ctx.fillText('سورة آل عمران · الآية ٨', 540, 785);
  ctx.restore();
}
/* ===================== frame ===================== */
const grain = document.createElement('canvas'); grain.width = grain.height = 512; { const g = grain.getContext('2d'), id = g.createImageData(512, 512); for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }
const XF = .4; // crossfade
function drawShot(S, t, c) {
  ctx = c; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.filter = 'none'; c.fillStyle = INK; c.fillRect(0, 0, W, H);
  const p = eio(prog(t, S.s, S.e)), [z0, x0, y0, z1, x1, y1] = S.cam, z = lerp(z0, z1, p);
  c.save(); c.translate(540 + lerp(x0, x1, p), 960 + lerp(y0, y1, p)); c.scale(z, z); c.translate(-540, -960); S.draw(t); c.restore(); ctx = mctx;
}
function render(t) {
  const i = SHOTS.findIndex(S => t >= S.s && t < S.e), cur = SHOTS[i < 0 ? SHOTS.length - 1 : i];
  drawShot(cur, t, mctx);
  const nx = SHOTS[(i < 0 ? SHOTS.length - 1 : i) + 1];
  if (nx && t > nx.s - XF && nx.s > 1.96 && nx.s !== 1.96) { drawShot(nx, t, octx); mctx.save(); mctx.globalAlpha = ss(prog(t, nx.s - XF, nx.s)); mctx.drawImage(OFF, 0, 0); mctx.restore(); }
  ctx = mctx; ctx.setTransform(1, 0, 0, 1, 0, 0);
  // top shade for the words
  ctx.fillStyle = vg(0, 820, [[0, rgba(INK, .7)], [.6, rgba(INK, .35)], [1, rgba(INK, 0)]]); ctx.fillRect(0, 0, W, 820);
  words(t); verse(t);
  const v = ctx.createRadialGradient(540, 960, 520, 540, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.55)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.globalAlpha = .05; ctx.globalCompositeOperation = 'overlay'; const ox = Math.floor(h1(Math.floor(t * 24)) * 512), oy = Math.floor(h1(Math.floor(t * 24) + 9) * 512); ctx.translate(-ox, -oy); ctx.fillStyle = ctx.createPattern(grain, 'repeat'); ctx.fillRect(0, 0, W + 512, H + 512); ctx.restore();
  const fi = 1 - prog(t, 0, .35), fo = prog(t, END - .6, END); if (fi > 0 || fo > 0) { ctx.fillStyle = rgba(INK, Math.max(fi, fo)); ctx.fillRect(0, 0, W, H); }
}
window.render = render;
window.ready = document.fonts.ready.then(() => Promise.all(['700 40px Amiri', 'italic 500 40px En', '500 40px Ar2'].map(f => document.fonts.load(f, 'abc سبحان')))).then(() => render(0));
if (!location.search.includes('render')) { const a = new Audio('final_audio.m4a'); let t0 = null; document.body.onclick = () => { a.currentTime = 0; a.play(); t0 = performance.now(); }; (function loop() { render(t0 ? (performance.now() - t0) / 1000 % END : 0); requestAnimationFrame(loop); })(); }
