const MAIN = document.getElementById('c'), mctx = MAIN.getContext('2d'); let ctx = mctx;
const OFF = document.createElement('canvas'); OFF.width = 1080; OFF.height = 1920; const octx = OFF.getContext('2d');
const W = 1080, H = 1920, END = 51.5; window.DURATION = END;
const INK = '#0B2733', DUSK = '#262B40', SLATE = '#3A4058', MAUVE = '#5E4E66', ROSE = '#B48A8C', PEACH = '#F2C6A0', CREAM = '#F6EEE3', SAGE = '#8FA597', MIST = '#AEB4C8';
const COAT = '#6C93A6', TR = '#2C2A38', SHOE = '#E9E4DC', SKIN = '#7A4E3A', HAIR = '#2A1C1A';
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
  const flap = o.flap || 0, hem = robe ? (o.seated ? (Math.abs(th) > .8 ? -.02 : .08) : lerp(.44, .1, o.kn || 0)) : .14;
  const pts = [[-.075, -TL / h + .015], [.065, -TL / h + .015], [.078, -.2], [.068, -.06], [.092 + flap * .3, hem], [-.098 - flap, hem + flap * .1], [-.072, -.06], [-.085, -.2]].map(([px, py]) => R(px * h, py * h));
  const tg = ctx.createLinearGradient(Hx - h * .12 * f, 0, Hx + h * .12 * f, 0); tg.addColorStop(0, c(mix(robe || coat, INK, .35))); tg.addColorStop(.6, c(robe || coat)); tg.addColorStop(1, c(mix(robe || coat, PEACH, .2)));
  ctx.fillStyle = tg; ctx.beginPath(); if (robe && !o.seated && !(o.kn > .25)) { const a = f * LF[2] > f * LB[2] ? LF : LB, z = a === LF ? LB : LF, fy = Math.max(a[3] - h * .05, h * .36), by = Math.max(z[3] - h * .06, h * .33), fl = Math.sin((o.ph || 0) * 2) * h * .012; const A = [Hx + a[2] + f * h * .055, Hy + fy], Z = [Hx + z[2] - f * (h * .062) , Hy + by + fl]; ctx.moveTo(...pts[0]); ctx.quadraticCurveTo(...R(-.005 * h, -TL - .012 * h), ...pts[1]); ctx.quadraticCurveTo(...R(.092 * h, -.24 * h), ...R(.074 * h, -.1 * h)); ctx.quadraticCurveTo(Hx + Math.max(f * a[0], .03 * h) * f + f * h * .075, Hy + h * .16, ...A); ctx.quadraticCurveTo((A[0] + Z[0]) / 2, Math.max(A[1], Z[1]) + h * .012, ...Z); ctx.quadraticCurveTo(Hx + Math.min(f * z[0], -.02 * h) * f - f * h * .075, Hy + h * .12, ...R(-.078 * h, -.08 * h)); ctx.quadraticCurveTo(...R(-.098 * h, -.22 * h), ...pts[0]); }
  else pts.forEach(([px, py], i) => i ? ctx.lineTo(px, py) : ctx.moveTo(px, py)); ctx.closePath(); ctx.fill(); if (robe && !C) { ctx.strokeStyle = tg; ctx.lineWidth = h * .018; ctx.lineJoin = 'round'; ctx.stroke(); ctx.strokeStyle = rgba(INK, .13); ctx.lineWidth = h * .007; if (!o.seated && !(o.kn > .25)) [[.0, .3], [-.03, .7]].forEach(([q, m]) => { ctx.beginPath(); ctx.moveTo(...R(q * h, -.05 * h)); ctx.quadraticCurveTo(Hx + (LF[0] * (1 - m) + LB[0] * m) * .7, Hy + h * .16, Hx + LF[2] * (1 - m) + LB[2] * m, Hy + h * .38); ctx.stroke(); }); }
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

const SHOTS = [];
const shot = (s, e, cam, draw) => SHOTS.push({ s, e, cam, draw });
