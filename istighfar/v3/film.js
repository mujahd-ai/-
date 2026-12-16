/* الاستغفار — v3 : a story told by one golden thread of light (the misbaha's istighfar) */
OFF = 0; END = 56.1;
window.AUDIO = '../final_audio.m4a';
SHAKES.push([8.42, .6], [20.4, .3], [31.1, .35], [40.7, .25]);

const N1 = '#0E1530', N2 = '#18234A', N3 = '#26366A', N4 = '#3A4C86', LT = '#F4C56A', LT2 = '#FFE7AE', RUG = '#5A1E2B', RUG2 = '#7C2E3A', WALL = '#1F2B55';
const NIGHT = [[0, N1], [.6, N2], [1, N3]];

/* ---------- the thread of light ---------- */
function curve(ctrl, n = 220) { // Catmull-Rom through control points
  const out = []; const P = [ctrl[0], ...ctrl, ctrl[ctrl.length - 1]];
  for (let i = 1; i < P.length - 2; i++) for (let k = 0; k < n / (P.length - 3); k++) { const u = k / (n / (P.length - 3)), u2 = u * u, u3 = u2 * u;
    const f = (a, b, c, d) => .5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3);
    out.push([f(P[i - 1][0], P[i][0], P[i + 1][0], P[i + 2][0]), f(P[i - 1][1], P[i][1], P[i + 1][1], P[i + 2][1])]); }
  out.push(ctrl[ctrl.length - 1]); return out;
}
function trail(pts, p, t, sz = 1, a = 1, from = 0) {
  if (p <= from || a <= 0) return;
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const tot = L[L.length - 1], step = 15 * sz, d0 = from * tot, d1 = p * tot; let j = 0;
  const at = d => { while (j < L.length - 2 && L[j + 1] < d) j++; const k = (d - L[j]) / Math.max(1e-6, L[j + 1] - L[j]); return [lerp(pts[j][0], pts[j + 1][0], k), lerp(pts[j][1], pts[j + 1][1], k)]; };
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  ctx.strokeStyle = rgba(LT, .22 * a); ctx.lineWidth = 16 * sz; ctx.lineCap = 'round'; ctx.filter = 'blur(10px)'; ctx.beginPath();
  let first = true; for (let i = 0; i < pts.length; i++) { if (L[i] < d0 || L[i] > d1) continue; first ? ctx.moveTo(...pts[i]) : ctx.lineTo(...pts[i]); first = false; } ctx.stroke(); ctx.filter = 'none';
  j = 0; for (let d = d0; d <= d1; d += step) { const [x, y] = at(d), sh = .55 + .45 * Math.sin(t * 7 - d * .06), head = Math.max(0, 1 - (d1 - d) / 90);
    circ(x, y, (3.4 + 2 * head) * sz, rgba(LT2, a * (.6 + .4 * sh))); glow(x, y, (14 + 30 * head) * sz, LT, a * (.25 + .35 * sh + .4 * head)); }
  ctx.restore();
}
/* ---------- characters ---------- */
// kneeling man, side view facing right; faceless (shadow head, white cap) like our identity
function kneel(x, y, s, t, o = {}) {
  const { robe = mix(IV, N4, .25), rim = 1, bow = 0 } = o, b = Math.sin(t * 1.4) * 2 * s;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ell(0, 4, 120, 14, rgba(CH, .45));
  const g = ctx.createLinearGradient(-100, 0, 100, 0); g.addColorStop(0, mix(robe, CH, .55)); g.addColorStop(.6, robe); g.addColorStop(1, mix(robe, IV, .2));
  ctx.fillStyle = g;
  // folded legs
  ctx.beginPath(); ctx.moveTo(-95, 0); ctx.quadraticCurveTo(-100, -70, -60, -92); ctx.lineTo(40, -70); ctx.quadraticCurveTo(80, -55, 78, 0); ctx.closePath(); ctx.fill();
  // torso (slight bow)
  ctx.save(); ctx.translate(-40, -80); ctx.rotate(bow * .25);
  ctx.beginPath(); ctx.moveTo(-34, 0); ctx.quadraticCurveTo(-44, -90, -22, -158 + b); ctx.quadraticCurveTo(10, -172 + b, 36, -150 + b); ctx.quadraticCurveTo(52, -80, 40, 0); ctx.closePath(); ctx.fill();
  // arm to the hands in the lap
  ctx.strokeStyle = mix(robe, CH, .2); ctx.lineWidth = 26; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(18, -140 + b); ctx.quadraticCurveTo(48, -80, 92, -52); ctx.stroke();
  circ(96, -50, 13, mix(CH, BR, .35));
  // misbaha in the hand
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + t * .8; circ(106 + Math.cos(a) * 16, -30 + Math.sin(a) * 22, 4, i === 0 ? LT2 : LT); }
  glow(106, -30, 60, LT, .5);
  // head
  ctx.fillStyle = mix(CH, BR, .2); ctx.fillRect(-4, -180 + b, 18, 24);
  circ(6, -208 + b, 34, mix(CH, BR, .3)); ctx.beginPath(); ctx.ellipse(4, -222 + b, 35, 20, 0, Math.PI, 0); ctx.fillStyle = IV; ctx.fill();
  ell(42, -192 + b, 9, 18, mix(CH, BR, .3)); // beard tip
  if (rim) { ctx.strokeStyle = rgba(LT, .85); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(6, -208 + b, 35, -1.1, 1.1); ctx.stroke(); ctx.beginPath(); ctx.moveTo(36, -150 + b); ctx.quadraticCurveTo(52, -80, 40, 0); ctx.stroke(); }
  ctx.restore();
  ctx.restore();
}
function rugPersp(t, y0 = 1250) { ctx.fillStyle = vgrad(y0, H, [[0, RUG], [1, RUG2]]); ctx.beginPath(); ctx.moveTo(200, y0); ctx.lineTo(880, y0); ctx.lineTo(1250, H + 50); ctx.lineTo(-170, H + 50); ctx.fill();
  ctx.strokeStyle = rgba(LT, .35); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(235, y0 + 25); ctx.lineTo(845, y0 + 25); ctx.lineTo(1180, H + 50); ctx.moveTo(235, y0 + 25); ctx.lineTo(-100, H + 50); ctx.stroke(); }
function room(t, win = 1) {
  ctx.fillStyle = vgrad(0, 1300, [[0, N1], [1, WALL]]); ctx.fillRect(-400, -400, W + 800, 1700);
  ctx.fillStyle = mix(N1, CH, .3); ctx.fillRect(-400, 1250, W + 800, 900);
  // arched window with the city at night
  const wx = 170, wy = 520, ww = 280, wh = 470;
  ctx.save(); ctx.beginPath(); ctx.moveTo(wx, wy + wh); ctx.lineTo(wx, wy + 140); ctx.arc(wx + ww / 2, wy + 140, ww / 2, Math.PI, 0); ctx.lineTo(wx + ww, wy + wh); ctx.closePath(); ctx.clip();
  ctx.fillStyle = vgrad(wy, wy + wh, [[0, N2], [1, N4]]); ctx.fillRect(wx, wy, ww, wh); stars(t, .8, 900);
  for (let i = 0; i < 9; i++) { const hx = wx + i * 34 - 10, hh = 80 + h1(i) * 120; ctx.fillStyle = N1; ctx.fillRect(hx, wy + wh - hh, 32, hh); for (let k = 0; k < 4; k++) if (h1(i * 7 + k) > .4) { ctx.fillStyle = rgba(LT, .9); ctx.fillRect(hx + 8 + (k % 2) * 12, wy + wh - hh + 14 + Math.floor(k / 2) * 22, 5, 7); } }
  ctx.restore(); ctx.strokeStyle = mix(N4, LT, .2); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(wx, wy + wh); ctx.lineTo(wx, wy + 140); ctx.arc(wx + ww / 2, wy + 140, ww / 2, Math.PI, 0); ctx.lineTo(wx + ww, wy + wh); ctx.stroke();
  ctx.fillStyle = mix(N4, CH, .2); ctx.fillRect(wx - 20, wy + wh, ww + 40, 16);
  // shelf with books, a lantern glow
  ctx.fillStyle = mix(N1, CH, .2); ctx.fillRect(620, 700, 300, 14); [[640, 60, N4], [670, 75, RUG2], [700, 55, mix(LT, BR, .5)], [728, 70, N3]].forEach(([x, h, c]) => { ctx.fillStyle = c; ctx.fillRect(x, 700 - h, 24, h); });
}
function skyline(base, t, col = N1, lit = .9, seed = 1) {
  for (let i = 0; i < 16; i++) { const x = -60 + i * 76, w = 70, hh = 120 + h1(i + seed) * 260; ctx.fillStyle = col; ctx.fillRect(x, base - hh, w, hh + 900);
    for (let k = 0; k < 10; k++) if (h1(i * 13 + k + seed) > .55) { ctx.fillStyle = rgba(LT, lit * (.6 + .4 * h1(k + i))); ctx.fillRect(x + 12 + (k % 3) * 18, base - hh + 18 + Math.floor(k / 3) * 30, 8, 12); } }
}
function rooftop(t, base = 1350) {
  sky(NIGHT); stars(t, 1, 1100); moon(820, 360, 34, .9);
  skyline(1250, t, mix(N1, N2, .4), .8, 3); skyline(1300, t, N1, .9, 7);
  ctx.fillStyle = mix(N2, CH, .3); ctx.fillRect(-400, base, W + 800, 900); ctx.fillStyle = mix(N3, CH, .2); ctx.fillRect(-400, base - 30, W + 800, 30);
}
function lantern(x, y, s, t) { glow(x, y - 40 * s, 260 * s, LT, .5 + .05 * noise1(t * 7)); ctx.fillStyle = mix(BR, CH, .4); ctx.fillRect(x - 22 * s, y - 80 * s, 44 * s, 8 * s); ctx.fillRect(x - 22 * s, y, 44 * s, 8 * s);
  ctx.fillStyle = rgba(LT2, .9); ctx.fillRect(x - 16 * s, y - 72 * s, 32 * s, 72 * s); ctx.strokeStyle = mix(BR, CH, .4); ctx.lineWidth = 3 * s; ctx.strokeRect(x - 16 * s, y - 72 * s, 32 * s, 72 * s); }
function knotCurve(cx, cy, s, u, t) { const pts = []; for (let i = 0; i <= 260; i++) { const k = i / 260; let x, y;
    if (k < .2) { x = lerp(-s * 2.2, -s * .8, k / .2); y = lerp(s * .9, 0, k / .2); } else if (k > .8) { x = lerp(s * .8, s * 2.2, (k - .8) / .2); y = lerp(0, -s * .9, (k - .8) / .2); }
    else { const v = (k - .2) / .6 * Math.PI * 2; x = (Math.sin(v) + 2 * Math.sin(2 * v)) * s * .36; y = (Math.cos(v) - 2 * Math.cos(2 * v)) * s * .36 + s * .36; const e = Math.min(1, Math.min(v, Math.PI * 2 - v) * 2); x = lerp(v < Math.PI ? -s * .8 : s * .8, x, e); y = lerp(0, y, e); }
    const sx = lerp(-s * 2.2, s * 2.2, k), sy = lerp(s * .9, -s * .9, k) + Math.sin(k * 8 + t * 3) * 10 * u;
    pts.push([cx + lerp(x, sx, eio(u)), cy + lerp(y, sy, eio(u)) + Math.sin(k * 10 + t * 2) * 4]); } return pts; }
// maze: grid path solved by the light
const MZ = { x0: 120, y0: 560, c: 120, cols: 7, rows: 9 };
const MAZE_PATH = [[0, 8], [0, 6], [2, 6], [2, 4], [1, 4], [1, 1], [3, 1], [3, 3], [5, 3], [5, 6], [6, 6], [6, 4], [7, 4]];
function mazeScene(t, p, open) {
  ctx.fillStyle = mix(N3, N4, .3); ctx.fillRect(-400, -400, W + 800, H + 800);
  const { x0, y0, c, cols, rows } = MZ;
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) { ctx.fillStyle = (i + j) % 2 ? mix(N3, N4, .45) : mix(N3, N4, .6); ctx.fillRect(x0 + i * c + 3, y0 + j * c + 3, c - 6, c - 6); }
  ctx.strokeStyle = N1; ctx.lineWidth = 26; ctx.lineCap = 'square';
  const walls = [[0, 0, 7, 0], [0, 0, 0, 8.6], [7, 0, 7, 3.6], [7, 4.4, 7, 9], [0, 9, 7, 9], [1, 2, 1, 3], [1, 5, 3, 5], [2, 2, 4, 2], [4, 0, 4, 2], [0, 7, 2, 7], [3, 4, 3, 8], [4, 4, 4, 9], [5, 1, 6, 1], [6, 1, 6, 3], [5, 7, 7, 7], [5, 5, 6, 5], [2, 3, 2, 4]];
  walls.forEach(([a, b, c2, d]) => { ctx.beginPath(); ctx.moveTo(x0 + a * c, y0 + b * c); ctx.lineTo(x0 + c2 * c, y0 + d * c); ctx.stroke(); });
  const pts = MAZE_PATH.map(([i, j]) => [x0 + (i + .5) * c - (i === 7 ? c * .5 : 0), y0 + (j + .5) * c + (j === 8 ? c * .5 : 0)]);
  const dense = []; for (let k = 0; k < pts.length - 1; k++) for (let q = 0; q < 12; q++) dense.push([lerp(pts[k][0], pts[k + 1][0], q / 12), lerp(pts[k][1], pts[k + 1][1], q / 12)]); dense.push(pts[pts.length - 1]);
  trail(dense, p, t, 1.1);
  const ex = x0 + 7 * c, ey = y0 + 4 * c; glow(ex, ey, 120 + 600 * open, LT2, .5 + .5 * open); ctx.fillStyle = rgba(LT2, .6 + .4 * open); ctx.fillRect(ex - 6, ey - 44, 22, 88);
}
function sack(x, y, r, a = 1) { ctx.save(); ctx.globalAlpha *= a; ell(x, y, r, r * .85, mix(CH, N1, .3)); ell(x - r * .3, y - r * .3, r * .3, r * .22, rgba(N3, .5)); P([[x - r * .2, y - r * .8], [x + r * .25, y - r * .82], [x + r * .1, y - r * 1.1]], mix(CH, N1, .3)); ctx.restore(); }
function bed(x, y, s) { ctx.fillStyle = mix(N3, CH, .3); ctx.fillRect(x, y - 140 * s, 560 * s, 140 * s); ctx.fillStyle = mix(IV, N4, .4); ctx.fillRect(x + 10 * s, y - 190 * s, 540 * s, 60 * s); ell(x + 90 * s, y - 200 * s, 80 * s, 34 * s, mix(IV, N4, .25)); ctx.fillStyle = mix(N2, CH, .3); ctx.fillRect(x - 20 * s, y - 330 * s, 34 * s, 330 * s); }
function icon(kind, x, y, s, a) { ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.rotate(Math.sin(x) * .3);
  if (kind === 0) { ctx.fillStyle = CH; ctx.fillRect(-30 * s, -55 * s, 60 * s, 110 * s); ctx.fillStyle = rgba(N4, .9); ctx.fillRect(-24 * s, -45 * s, 48 * s, 86 * s); }
  else if (kind === 1) { ctx.fillStyle = mix(IV, N4, .55); ctx.fillRect(-40 * s, -50 * s, 80 * s, 100 * s); for (let i = 0; i < 5; i++) { ctx.fillStyle = rgba(CH, .5); ctx.fillRect(-28 * s, (-34 + i * 16) * s, 56 * s, 4 * s); } }
  else { circ(0, 0, 44 * s, mix(N4, CH, .3)); ctx.strokeStyle = IV; ctx.lineWidth = 4 * s; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -28 * s); ctx.moveTo(0, 0); ctx.lineTo(20 * s, 8 * s); ctx.stroke(); }
  ctx.restore(); }
function mosque(x, base, s, t, beam = 1) {
  ctx.fillStyle = mix(N1, N2, .3); ctx.fillRect(x - 260 * s, base - 200 * s, 520 * s, 800); ctx.beginPath(); ctx.ellipse(x, base - 200 * s, 170 * s, 190 * s, 0, Math.PI, 0); ctx.fill();
  const mx = x + 330 * s; ctx.fillRect(mx - 30 * s, base - 720 * s, 60 * s, 900); ctx.fillRect(mx - 44 * s, base - 560 * s, 88 * s, 16 * s);
  ctx.beginPath(); ctx.moveTo(mx - 30 * s, base - 720 * s); ctx.lineTo(mx, base - 800 * s); ctx.lineTo(mx + 30 * s, base - 720 * s); ctx.fill();
  ctx.fillStyle = rgba(LT, .9); for (let i = 0; i < 4; i++) ctx.fillRect(mx - 22 * s + i * 13 * s, base - 690 * s, 8 * s, 14 * s);
  if (beam > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, base - 800 * s, 0, -400); g.addColorStop(0, rgba(LT2, .5 * beam)); g.addColorStop(1, rgba(LT, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(mx - 10 * s, base - 800 * s); ctx.lineTo(mx + 10 * s, base - 800 * s); ctx.lineTo(mx + 180, -400); ctx.lineTo(mx - 120, -400); ctx.fill(); ctx.restore(); glow(mx, base - 800 * s, 200 * s, LT2, .7 * beam); }
}

/* ---------- shots ---------- */
// 1 · a man on his prayer rug; a thread of light runs out from his misbaha
shot(0, 1.95, [0, 20, 1.0, 0, -20, 1.06], 'black', (t) => {
  layer(.3, () => room(t));
  layer(1, () => { rugPersp(t); kneel(420, 1360, 1.7, t); trail(curve([[600, 1310], [800, 1420], [620, 1560], [300, 1640], [420, 1800], [900, 1820]]), eo(prog(t, .3, 1.9)), t, 1.2); });
  layer(1.3, () => motes(t, 30, LT, .35, [-200, 300, W + 400, 1500], 4, 1, 10));
});
// 2 · "how swiftly prayers are answered" — on the roof, the thread rises straight to a star
shot(1.95, 4.45, [0, 60, 1.0, 0, -60, 1.05], 'cut', (t) => {
  const st = eo(prog(t, 3.4, 4.0));
  layer(.3, () => rooftop(t));
  layer(1, () => { lantern(170, 1350, 1, t); kneel(380, 1350, 1.05, t);
    trail(curve([[500, 1318], [560, 1150], [470, 950], [640, 760], [740, 520]]), eio(prog(t, 2.0, 3.5)), t, 1.1);
    glow(740, 500, 120 + 260 * st, LT2, .4 + .6 * st); lightRays(740, 500, 16, 300 * st, LT, .25 * st, t, Math.PI * 2, 0); circ(740, 500, 8 + 6 * st, LT2); });
  layer(1.3, () => motes(t, 30, LT, .35, [-200, 300, W + 400, 1500], 4, 2, 10));
});
// 3 · "and the relief" — the star blooms into dawn
shot(4.45, 5.6, [0, 0, 1.05, 0, 0, 1.0], 'flash', (t) => {
  const d = eo(prog(t, 4.5, 5.5));
  layer(.3, () => { sky([[0, mix(N2, N3, d)], [.6, mix(N3, BR, d * .7)], [1, mix(N4, LT, d * .8)]]); stars(t, 1 - d, 1100); glow(540, 1250, 900, LT2, .3 + .5 * d); skyline(1250, t, mix(N1, N2, .4), .8 - .5 * d, 3); skyline(1300, t, N1, .9 - .6 * d, 7); });
  layer(1, () => { ctx.fillStyle = mix(N2, CH, .3); ctx.fillRect(-400, 1350, W + 800, 900); kneel(380, 1350, 1.05, t); });
});
// 4 · "there is no knot…" — the thread hangs before him, tied in a knot
shot(5.6, 8.35, [0, 0, 1.0, -30, -20, 1.1], 'cut', (t) => {
  layer(.3, () => room(t));
  layer(1, () => { rugPersp(t); kneel(250, 1400, 1.9, t, { bow: .3 }); trail(knotCurve(700, 950, 230, 0, t), 1, t, 1.15); });
  layer(1.3, () => motes(t, 30, LT, .35, [-200, 300, W + 400, 1500], 4, 3, 10));
});
// 5 · "…that istighfar does not untie" — it springs loose
shot(8.35, 9.25, [-30, -20, 1.1, 0, 0, 1.04], 'cut', (t) => {
  const u = eio(prog(t, 8.38, 9.15));
  layer(.3, () => room(t));
  layer(1, () => { rugPersp(t); kneel(250, 1400, 1.9, t, { bow: .3 * (1 - u) }); glow(700, 950, 500, LT2, .5 * Math.sin(u * Math.PI)); trail(knotCurve(700, 950, 230, u, t), 1, t, 1.15); });
});
// 6 · "big knots or small" — a lantern-lit market; knots above the people, large and small
shot(9.25, 11.7, [0, 0, 1.0, 0, 40, 1.08], 'fade', (t) => {
  layer(.2, () => { sky(NIGHT); stars(t, .7, 800); });
  layer(.6, () => { for (let i = 0; i < 6; i++) { const k = i / 6, xl = lerp(-80, 420, k), xr = lerp(1160, 660, k), y0 = lerp(300, 820, k), y1 = lerp(1900, 1080, k); ctx.fillStyle = mix(N2, N1, k * .5);
      [[xl, -1], [xr, 1]].forEach(([x, d]) => { ctx.beginPath(); ctx.moveTo(x, y1); ctx.lineTo(x, y0 + 120 * (1 - k)); ctx.lineTo(x + d * 400, y0 - 200); ctx.lineTo(x + d * 400, y1 + 400); ctx.fill(); ctx.fillStyle = rgba(LT, .75); ctx.fillRect(x - d * 4 - 10 * (1 - k), lerp(y0, y1, .45), 20 * (1 - k * .6), 60 * (1 - k * .6)); ctx.fillStyle = mix(N2, N1, k * .5); }); }
    for (let i = 0; i < 22; i++) { const k = i / 21; circ(lerp(60, 520, k), lerp(380, 850, Math.pow(k, .8)) + Math.sin(k * 18) * 20, 6, rgba(LT2, .9)); glow(lerp(60, 520, k), lerp(380, 850, Math.pow(k, .8)), 30, LT, .4); circ(lerp(1020, 560, k), lerp(380, 850, Math.pow(k, .8)) + Math.sin(k * 18) * 20, 6, rgba(LT2, .9)); }
    ctx.fillStyle = mix(N3, CH, .2); ctx.beginPath(); ctx.moveTo(420, 1080); ctx.lineTo(660, 1080); ctx.lineTo(1300, H + 200); ctx.lineTo(-220, H + 200); ctx.fill(); });
  layer(1, () => { [[540, 1120, 160, 0, 40], [440, 1180, 220, 1, 26], [660, 1200, 230, 2, 60], [300, 1400, 380, 3, 34], [820, 1450, 400, 4, 80]].forEach(([x, y, h, i, ks]) => {
    person(x, y, h, { robe: [N4, RUG2, mix(IV, N4, .4), mix(BR, N3, .4), N3][i], turban: null, walk: t * 4 + i, rim: 1, rimCol: LT });
    trail(knotCurve(x, y - h - ks * 1.2, ks, 0, t + i), 1, t, .45 + ks / 160, .9); }); });
});
// 7 · "seek forgiveness often" — he walks through the street; the thread follows behind him
shot(11.7, 14.85, [0, 0, 1.0, 0, 60, 1.1], 'cut', (t) => {
  const w = prog(t, 11.7, 14.85);
  layer(.2, () => { sky(NIGHT); stars(t, .8, 800); moon(760, 380, 30); });
  layer(.6, () => { skyline(1060, t, mix(N1, N2, .5), .8, 11); ctx.fillStyle = mix(N3, CH, .25); ctx.beginPath(); ctx.moveTo(470, 1060); ctx.lineTo(610, 1060); ctx.lineTo(1300, H + 200); ctx.lineTo(-220, H + 200); ctx.fill(); });
  layer(1, () => { const y = lerp(1250, 1560, w), h = lerp(330, 520, w);
    trail(curve([[540, 1070], [600, 1140], [480, 1220], [560, 1320], [540, y - 10]]), 1, t, lerp(.6, 1, w));
    person(540, y, h, { robe: mix(IV, N4, .25), turban: IV, walk: t * 4.5, rim: 1, rimCol: LT, sway: t }); glow(540 + h * .19 * .95, y - h * .46, 60, LT, .7); });
  layer(1.3, () => motes(t, 30, LT, .35, [-200, 300, W + 400, 1500], 4, 4, 10));
});
// 8 · "the Messenger ﷺ said: whoever holds fast to istighfar" — a minaret's light over the city
shot(14.85, 18.15, [0, -40, 1.0, 0, 40, 1.08], 'fade', (t) => {
  layer(.2, () => { sky(NIGHT); stars(t, 1, 1100); moon(200, 380, 30); });
  layer(.5, () => { skyline(1300, t, mix(N1, N2, .4), .7, 15); mosque(420, 1300, 1.0, t, eo(prog(t, 15.2, 16.4))); });
  layer(1, () => { ctx.fillStyle = mix(N2, CH, .35); ctx.fillRect(-400, 1480, W + 800, 900); kneel(760, 1480, .9, t); trail(curve([[860, 1455], [930, 1350], [820, 1200], [760, 1000]]), eo(prog(t, 15.0, 17.5)), t, .8); });
});
// 9 · "a way out of every hardship" — a maze seen from above; the thread finds the exit
shot(18.15, 21.0, [0, 0, 1.0, 0, 0, 1.06], 'cut', (t) => {
  layer(1, () => mazeScene(t, eio(prog(t, 18.2, 20.35)), eo(prog(t, 20.3, 20.9))));
});
// 10 · "relief from every worry" — a heavy sack on his back; the thread wraps it and lifts it away
shot(21.0, 23.05, [0, 0, 1.0, 0, -30, 1.06], 'cut', (t) => {
  const wrap = prog(t, 21.2, 22.0), lift = eio(prog(t, 22.0, 22.95));
  layer(.3, () => { sky(NIGHT); stars(t, .8, 900); skyline(1200, t, mix(N1, N2, .4), .8, 21); });
  layer(1, () => { ctx.fillStyle = mix(N2, CH, .35); ctx.fillRect(-400, 1560, W + 800, 900);
    const sx = lerp(620, 660, lift), sy = lerp(1150, 520, lift), r = 150 * (1 - lift * .5);
    sack(sx, sy, r, 1 - lift);
    person(480, 1560, lerp(580, 640, lift), { robe: N4, turban: IV, rim: 1, rimCol: LT, sway: t });
    for (let k = 0; k < 3; k++) { const pts = []; for (let i = 0; i <= 80; i++) { const a = i / 80 * Math.PI * 2 + k; pts.push([sx + Math.cos(a) * (r + 30 + k * 18), sy + Math.sin(a) * (r * .6 + 20) * (k % 2 ? 1 : .8)]); } trail(pts, clamp(wrap * 1.3 - k * .15), t, .9, 1 - lift * .6); } });
});
// 11 · "provision from where he never expected" — bread on the table, lit as if from nowhere
shot(23.05, 25.0, [0, 0, 1.0, 20, -20, 1.08], 'fade', (t) => {
  const k = eo(prog(t, 23.3, 24.4));
  layer(.3, () => room(t));
  layer(1, () => { rugPersp(t); ctx.fillStyle = mix(BR, CH, .4); ctx.fillRect(560, 1130, 360, 24); ctx.fillRect(590, 1150, 18, 120); ctx.fillRect(870, 1150, 18, 120);
    glow(740, 1080, 360, LT2, .6 * k); ell(740, 1110, 120, 30, mix(BR, LT, .3)); for (let i = 0; i < 5; i++) ell(670 + i * 34, 1090 - (i % 2) * 10, 30, 18, mix(LT, BR, .35)); kneel(330, 1460, 1.5, t);
    trail(curve([[490, 1420], [600, 1380], [700, 1300], [740, 1170]]), eo(prog(t, 23.1, 24.0)), t, 1.1); });
});
// 12 · "make for yourself one hour with Allah — just one hour!" — the thread draws a clock around him
shot(25.0, 32.85, [0, 0, 1.0, 0, 40, 1.12], 'fade', (t) => {
  layer(.3, () => room(t));
  layer(1, () => { rugPersp(t); kneel(470, 1480, 1.4, t);
    const cx = 540, cy = 1180, R = 420, pts = []; for (let i = 0; i <= 240; i++) { const a = -Math.PI / 2 + i / 240 * Math.PI * 2; pts.push([cx + Math.cos(a) * R, cy + Math.sin(a) * R * .9]); }
    trail(pts, eo(prog(t, 25.3, 27.6)), t, .7, .55);
    for (let i = 0; i < 12; i++) { const a = -Math.PI / 2 + i / 12 * Math.PI * 2; circ(cx + Math.cos(a) * (R - 34), cy + Math.sin(a) * (R - 34) * .9, 6, rgba(LT2, .7 * prog(t, 26 + i * .1, 26.4 + i * .1))); }
    trail(pts, 1 / 12, t, 1.6, eo(prog(t, 28.8, 29.5)) + .4 * Math.exp(-Math.pow((t - 31.2) * 2, 2))); });
  layer(1.3, () => motes(t, 30, LT, .4, [-200, 300, W + 400, 1500], 4, 5, 10));
});
// 13 · "how stingy we are…" — the city hurries past; he alone keeps his hour
shot(32.85, 38.65, [0, 0, 1.05, 0, 0, 1.0], 'cut', (t) => {
  const m = eo(prog(t, 37.4, 38.3));
  layer(.3, () => { sky(NIGHT); skyline(1150, t, mix(N1, N2, .4), .8, 31); ctx.fillStyle = mix(N1, CH, .2); ctx.fillRect(330, 420, 420, 740); circ(540, 600, 120, IV); circ(540, 600, 106, mix(IV, N4, .2)); ctx.strokeStyle = CH; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(540, 600); ctx.lineTo(540 + Math.cos(t * 2) * 80, 600 + Math.sin(t * 2) * 80); ctx.moveTo(540, 600); ctx.lineTo(540 + Math.cos(t * .17) * 55, 600 + Math.sin(t * .17) * 55); ctx.stroke(); });
  layer(1, () => { ctx.fillStyle = mix(N3, CH, .25); ctx.fillRect(-400, 1160, W + 800, 900);
    for (let i = 0; i < 12; i++) { const dir = i % 2 ? 1 : -1, sp = 260 + h1(i) * 200, y = 1250 + (i % 4) * 90, h = 260 + (i % 4) * 70, x = ((h1(i + 4) * 1600 + dir * (t - 32.85) * sp) % 1600 + 1600) % 1600 - 260;
      if (Math.abs(x - 540) < 90 && (i % 4) === 2) continue; person(x, y, h, { robe: [N4, RUG2, mix(BR, N3, .4), N3][i % 4], turban: null, walk: t * 9 + i, rim: 1, rimCol: mix(LT, N4, .4) }); circ(x + h * .17, y - h * .5, h * .02, rgba(IV, .9)); }
    glow(540, 1300, 300, LT2, .25 + .5 * m); person(540, 1430, 420, { robe: mix(IV, N4, .2), turban: IV, rim: 1, rimCol: LT }); glow(540 + 420 * .18, 1430 - 420 * .46, 50, LT, .8); });
});
// 14 · "a day has 24 hours — free up one" — twenty-four windows; one turns gold
shot(38.65, 42.25, [0, 0, 1.0, 0, -40, 1.1], 'fade', (t) => {
  const k = eo(prog(t, 40.7, 41.3));
  layer(.2, () => { sky(NIGHT); stars(t, .8, 800); });
  layer(1, () => { ctx.fillStyle = mix(N2, CH, .2); ctx.fillRect(170, 380, 740, 1100);
    for (let i = 0; i < 24; i++) { const c = i % 4, r = Math.floor(i / 4), x = 220 + c * 175, y = 430 + r * 170, a = eo(prog(t, 38.7 + i * .05, 39.0 + i * .05)), one = i === 13;
      ctx.fillStyle = one ? mix(mix(N4, LT, .35), LT2, k) : mix(N4, LT, .35 * (1 - .6 * k)); ctx.globalAlpha = a; ctx.fillRect(x, y, 120, 120); ctx.globalAlpha = 1;
      if (one && k > 0) { glow(x + 60, y + 60, 300, LT2, .6 * k); ctx.save(); ctx.beginPath(); ctx.rect(x, y, 120, 120); ctx.clip(); kneel(x + 40, y + 118, .4, t); ctx.restore(); } } });
});
// 15 · "forty-five minutes before sleep" — his room at night; the thread draws three quarters of the moon's circle
shot(42.25, 45.45, [0, 0, 1.0, 0, 30, 1.08], 'fade', (t) => {
  layer(.3, () => room(t));
  layer(1, () => { bed(560, 1300, 1); rugPersp(t, 1300); kneel(360, 1500, 1.25, t);
    const cx = 310, cy = 700, pts = []; for (let i = 0; i <= 200; i++) { const a = -Math.PI / 2 + i / 200 * Math.PI * 1.5; pts.push([cx + Math.cos(a) * 190, cy + Math.sin(a) * 190]); } trail(pts, eo(prog(t, 42.6, 44.8)), t, .9); moon(310, 700, 40, .9); });
});
// 16 · "a clear mind, free of distractions and the weight of life" — phone, papers and the clock drift away
shot(45.45, 51.65, [0, 0, 1.06, 0, 0, 1.0], 'cut', (t) => {
  const calm = eio(prog(t, 48.4, 51.2));
  layer(.3, () => room(t));
  layer(1, () => { rugPersp(t); glow(540, 1200, 600, LT, .15 + .3 * calm);
    [[0, 260, 760], [1, 820, 700], [2, 760, 1050], [1, 200, 1080], [0, 900, 960], [2, 420, 560]].forEach(([k, x, y], i) => { const go = eio(prog(t, 48.4 + i * .3, 50.2 + i * .3)), ang = Math.atan2(y - 1100, x - 540);
      icon(k, x + Math.cos(ang) * 700 * go + noise1(t + i) * 10, y + Math.sin(ang) * 700 * go + noise1(t * 1.2 + i) * 10, 1.1, (1 - go) * .95); });
    kneel(470, 1480, 1.4, t); });
  layer(1.3, () => motes(t, 30, LT, .3 + .3 * calm, [-200, 300, W + 400, 1500], 4, 6, 10));
});
// 17 · "astaghfirullah…" — each word sends a bead of light up the thread, out of the window, to the moon
const CLICKS = [52.0, 53.65, 54.6, 55.45];
shot(51.65, 56.1, [0, 40, 1.08, 0, -40, 1.0], 'fade', (t) => {
  layer(.3, () => room(t));
  layer(1, () => { rugPersp(t); kneel(560, 1480, 1.6, t, { bow: .15 });
    const path = curve([[740, 1420], [820, 1250], [600, 1080], [380, 960], [300, 760], [310, 560]]);
    trail(path, eo(prog(t, 51.7, 52.6)), t, 1);
    CLICKS.forEach(c => { const k = prog(t, c, c + 1.4); if (k > 0 && k < 1) { const i = Math.floor(k * (path.length - 1)); glow(path[i][0], path[i][1], 90, LT2, .9 * (1 - k * .5)); circ(path[i][0], path[i][1], 9, LT2); } });
    glow(310, 560, 200, LT2, .3 + .4 * prog(t, 52, 55.5)); });
  layer(1.3, () => motes(t, 40, LT, .4, [-200, 300, W + 400, 1500], 4, 7, 14));
});

/* ---------- titles at the top (like the reference): Arabic with gold key words, English beneath ---------- */
const CUES = [
  [0.16, 1.9, 'أنا ما رأيتُ مثلَ *الاستغفار*', 'I have never seen anything like istighfār'],
  [1.96, 4.4, 'سبحان الله! في سرعةِ *إجابةِ* الدعاء', 'subḥān Allāh — how swiftly prayers are answered'],
  [4.52, 5.5, 'وفي *الفَرَج*', 'and how relief comes.'],
  [5.64, 9.2, 'ما فيه *عُقدةٌ* إلا ويحلّها *الاستغفار*', 'There is no knot that istighfār cannot untie,'],
  [9.28, 11.65, 'كبُرت *العُقَد* أو صغُرت', 'whether the knots are big or small.'],
  [11.76, 14.8, 'أكثِرْ من *الاستغفار*، كما في الحديث', 'Seek forgiveness often. As in the ḥadīth,'],
  [14.88, 18.0, 'عن الرسول ﷺ: «من *لَزِمَ* الاستغفار', 'the Messenger ﷺ said: “Whoever holds fast to istighfār,'],
  [18.2, 21.0, 'جعل الله له من كلِّ ضيقٍ *مخرجًا*', 'Allah makes for him a way out of every hardship,'],
  [21.0, 22.85, 'ومن كلِّ همٍّ *فرجًا*', 'relief from every worry,'],
  [23.08, 25.0, 'ورزقه من حيثُ *لا يحتسب*»', 'and provides for him from where he never expected.”'],
  [25.04, 27.75, 'أنا أقول دائمًا: اجعل لك', 'I always say: set aside for yourself'],
  [28.72, 30.6, '*ساعةً* مع الله', 'one hour with Allah.'],
  [31.04, 32.75, 'ساعة… *يا الله*', 'Just one hour!'],
  [32.88, 35.7, 'أقول: كم نحن *بُخلاء* يا شيخ', 'And I say: how stingy we are, O Shaykh.'],
  [36.4, 38.55, 'والله إننا بخلاء، إلا من *رحم* الله', 'By Allah, we are — except those Allah has mercy on.'],
  [38.72, 40.35, 'اليوم *٢٤* ساعة', 'A day has twenty-four hours.'],
  [40.6, 41.85, 'فرِّغ يا أخي *ساعة*', 'Free up one hour, my brother —'],
  [42.28, 45.15, '٤٥ *دقيقة* قبل النوم، أو في وقتٍ', 'forty-five minutes before sleep, or at a time'],
  [45.48, 49.15, 'تعرف أنك فيه *صافي* الذهن وفارغ', 'when you know your mind is clear and free'],
  [49.36, 51.45, 'من المشاغل وأعباءِ *الحياة*', 'of distractions and the weight of life.'],
  [51.92, 53.55, '*أستغفرُ* الله سبحانه وتعالى', 'Astaghfirullāh — Glorified and Exalted is He.'],
  [53.56, 56.1, 'أستغفرُ\u00A0الله… أستغفرُ\u00A0الله… أستغفرُ\u00A0الله', 'Astaghfirullāh… astaghfirullāh… astaghfirullāh.'],
];
function subtitles(t) {
  ctx.fillStyle = vgrad(0, 700, [[0, rgba(N1, .92)], [.6, rgba(N1, .55)], [1, rgba(N1, 0)]]); ctx.fillRect(0, 0, W, 700);
  const C = CUES.find(c => t >= c[0] && t < c[1] + .1); if (!C) return;
  const [s, e, ar, en] = C, a = eo(prog(t, s, s + .3)) * (1 - prog(t, e - .05, e + .1)), rise = (1 - eo(prog(t, s, s + .35))) * 18;
  ctx.save(); ctx.globalAlpha = a; ctx.direction = 'rtl'; ctx.textAlign = 'right'; ctx.textBaseline = 'alphabetic';
  const words = ar.split(' '); let size = 70, ws, tot;
  for (;;) { ctx.font = `700 ${size}px PlexAr`; ws = words.map(w => ctx.measureText(w.replace(/\*/g, '')).width); tot = ws.reduce((x, y) => x + y, 0) + size * .28 * (words.length - 1); if (tot < 1800 || size <= 48) break; size -= 2; }
  let lines = [[0, words.length]]; if (tot > 920) { let cut = 1, bd = 1e9; for (let c = 1; c < words.length; c++) { const l = ws.slice(0, c).reduce((x, y) => x + y, 0), d = Math.abs(2 * l - tot); if (d < bd) { bd = d; cut = c; } } lines = [[0, cut], [cut, words.length]]; }
  const key = eo(prog(t, s + .25, s + .7));
  lines.forEach(([a0, b0], li) => { const lw = ws.slice(a0, b0).reduce((x, y) => x + y, 0) + size * .28 * (b0 - a0 - 1); let x = W / 2 + lw / 2; const y = 320 + li * size * 1.25 + rise;
    for (let i = a0; i < b0; i++) { const w = words[i], k = w.includes('*'); ctx.fillStyle = k ? mix(IV, LT, key) : IV; if (k) { ctx.shadowColor = rgba(LT, .6 * key); ctx.shadowBlur = 24 * key; } ctx.fillText(w.replace(/\*/g, ''), x, y); ctx.shadowBlur = 0; x -= ws[i] + size * .28; } });
  ctx.direction = 'ltr'; ctx.textAlign = 'center'; ctx.font = '500 36px PlexEn'; ctx.fillStyle = rgba(IV, .8);
  ctx.fillText(en, W / 2, 320 + (lines.length - 1) * size * 1.25 + 62 + rise);
  ctx.restore();
}
