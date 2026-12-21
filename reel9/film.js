const HOOKI = 4, HOOKX = -36, HOOKY = -797;
/* رجلٌ قام في ليلة باردة — winter night: frost blue outside, candle amber inside. */
const NIGHT = '#0E1320', NAVY = '#1A2438', FROST = '#9FB4CC', ICE = '#D7E3EF', AMBER = '#F0A955', CANDLE = '#FFD08A', WOOD = '#5A3E2E', RUG = '#7A2F35', THOBE = '#5B6C80', KUFI = '#EEE6D8';
const man = (x, y, h, o = {}) => figure(x, y, h, Object.assign({ robe: THOBE, cap: KUFI, beard: '#2A2226', rimCol: CANDLE }, o));
// prayer & life poses (robe mode; `seated` keeps the hem short so bends read cleanly)
const POSE = {
  stand: { aF: [.06, .1], aB: [-.06, .1] },
  takbir: { aF: [.35, 2.75], aB: [.3, 2.8], head: -.05 },
  qiyam: { aF: [.45, 2.05], aB: [.4, 2.15], head: .18 },
  ruku: { lean: 1.42, aF: [-1.12, 0], aB: [-1.17, 0], head: .05, seated: 1 },
  shiver: { aF: [.95, 1.85], aB: [.85, 1.95], head: .2, lean: .06 },
};
const sujood = (x, y, h) => ({ hip: [x, y - h * .27], lF: [.15, -1.72], lB: [.1, -1.68], lean: 2.0, aF: [-2.0, 1.57], aB: [-2.05, 1.6], head: .4, seated: 1 });
const jalsa = (x, y, h, dua = 0) => ({ hip: [x, y - h * .12], lF: [1.35, -2.92], lB: [1.3, -2.9], lean: .04, aF: dua ? [1.1, 1.35] : [.55, -.25], aB: dua ? [1.0, 1.4] : [.5, -.2], head: dua ? -.15 : .2, seated: 1 });

/* ---------- winter pieces ---------- */
function snow(t, n, a, area = [0, 0, W, H], wind = .4, spd = 120, size = 1) { ctx.fillStyle = rgba(ICE, a); for (let i = 0; i < n; i++) { const r = (1 + h1(i * 9) * 3) * size, sp = spd * (.6 + h1(i * 5) * .8); const x = area[0] + ((h1(i) * area[2] + t * sp * wind + Math.sin(t * 1.3 + i) * 18) % area[2] + area[2]) % area[2], y = area[1] + ((h1(i * 3) * area[3] + t * sp) % area[3]); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); } }
function breath(x, y, t, t0, f = 1) { for (let k = 0; k < 3; k++) { const q = ((t - t0) * .7 + k / 3) % 1; if (t < t0) return; const r = 14 + q * 50; ctx.fillStyle = rgba(ICE, .22 * (1 - q) * Math.min(1, (t - t0) * 2)); ctx.beginPath(); ctx.arc(x + f * (20 + q * 90), y - q * 40, r, 0, 7); ctx.fill(); } }
function clock(x, y, r, t) { circ(x, y, r + 8, '#3A2A22'); circ(x, y, r, '#EDE3D0'); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; ctx.fillStyle = '#3A2A22'; ctx.fillRect(x + Math.cos(a) * r * .8 - 2, y + Math.sin(a) * r * .8 - 2, 4, 4); }
  const hand = (a, L, w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.sin(a) * L, y - Math.cos(a) * L); ctx.stroke(); };
  const sec = Math.floor(t) % 60; hand((3 + 47 / 60) / 12 * Math.PI * 2, r * .5, 6, '#2A1E18'); hand(47 / 60 * Math.PI * 2 + sec / 3600 * Math.PI * 2, r * .75, 4, '#2A1E18'); hand(sec / 60 * Math.PI * 2, r * .82, 1.5, RUG); circ(x, y, 5, '#2A1E18'); }
function candle(x, y, t, s = 1, power = 1) { ctx.fillStyle = '#EFE6D6'; ctx.fillRect(x - 9 * s, y - 60 * s, 18 * s, 60 * s); const fl = 1 + .08 * Math.sin(t * 17) + .05 * Math.sin(t * 29);
  glow(x, y - 75 * s, 260 * s * power * fl, AMBER, .55 * power); ctx.fillStyle = CANDLE; ctx.beginPath(); ctx.ellipse(x + Math.sin(t * 9) * 1.5, y - 72 * s, 7 * s, 16 * s * fl * power, 0, 0, 7); ctx.fill(); circ(x, y - 68 * s, 3 * s, '#FFF6E0'); }
function lowTable(x, y) { ctx.fillStyle = '#4A3225'; ctx.fillRect(x - 70, y - 70, 140, 14); ctx.fillRect(x - 60, y - 56, 12, 56); ctx.fillRect(x + 48, y - 56, 12, 56); }
function rug(cx, y0, y1, w0, w1, a = 1) { ctx.save(); ctx.globalAlpha = a; P([[cx - w0, y0], [cx + w0, y0], [cx + w1, y1], [cx - w1, y1]], RUG); ctx.strokeStyle = rgba(CANDLE, .45); ctx.lineWidth = 4; const i = (u, v) => [cx + lerp(-lerp(w0, w1, v), lerp(w0, w1, v), u), lerp(y0, y1, v)];
  ctx.beginPath(); [[.06, .12], [.94, .12], [.94, .88], [.06, .88]].forEach(([u, v], k) => k ? ctx.lineTo(...i(u, v)) : ctx.moveTo(...i(u, v))); ctx.closePath(); ctx.stroke(); P([i(.5, .22), i(.72, .5), i(.5, .78), i(.28, .5)], rgba('#C08A4A', .55)); ctx.restore(); }
function windowPane(x, y, w, h, t, o = {}) { // night window, snow, frost creeping in from the corners
  ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
  const dawn = o.dawn || 0, hope = o.hope || 0; ctx.fillStyle = vg(y, y + h, [[0, mix(mix('#0F1830', '#1D3A4A', hope), '#E8A86E', dawn)], [1, mix(mix('#24365A', '#3B5A4A', hope), '#F6D29A', dawn)]]); ctx.fillRect(x, y, w, h);
  if (hope > 0) glow(x + w / 2, y + h * .6, w, '#CDE6B0', .35 * hope);
  ctx.fillStyle = mix('#0B1222', '#6A5060', dawn); for (let i = 0; i < 6; i++) { const bx = x + i * w / 5 - 20, bh = 60 + h1(i + 3) * 120; ctx.fillRect(bx, y + h - bh, w / 5 - 6, bh); ctx.fillStyle = rgba(ICE, .8); ctx.fillRect(bx, y + h - bh, w / 5 - 6, 8); ctx.fillStyle = mix('#0B1222', '#6A5060', dawn); }
  snow(t, 60 * (o.snow ?? 1), .85, [x, y, w, h], .35, 90, .9);
  const fr = o.frost || .4; [[x, y], [x + w, y], [x, y + h], [x + w, y + h]].forEach(([cx, cy]) => { const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, w * .55 * fr + 20); g.addColorStop(0, rgba(ICE, .75)); g.addColorStop(1, rgba(ICE, 0)); ctx.fillStyle = g; ctx.fillRect(x, y, w, h); });
  ctx.restore(); ctx.strokeStyle = '#3A281E'; ctx.lineWidth = 22; ctx.strokeRect(x, y, w, h); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(x + w / 2, y); ctx.lineTo(x + w / 2, y + h); ctx.moveTo(x, y + h / 2); ctx.lineTo(x + w, y + h / 2); ctx.stroke();
  ctx.fillStyle = rgba(ICE, .9); ctx.fillRect(x - 16, y + h + 8, w + 32, 14); }
function room(t, o = {}) { // the bedroom, staged for a wide shot (floor at 1500)
  const warm = o.warm ?? 1;
  ctx.fillStyle = vg(0, 1500, [[0, '#1C1518'], [1, mix('#2C2023', '#3E2C26', warm)]]); ctx.fillRect(-300, -300, W + 600, 1800);
  for (let i = 0; i < 14; i++) { ctx.fillStyle = rgba('#000000', .06 + (i % 2) * .04); ctx.fillRect(-60 + i * 90, 0, 3, 1500); }
  windowPane(110, 560, 330, 430, t, o);
  if (o.clock !== false) clock(780, 640, 62, t);
  ctx.fillStyle = '#3A281E'; ctx.fillRect(620, 820, 330, 14); ctx.fillStyle = '#6B4B3A'; ctx.fillRect(650, 770, 34, 50); ctx.fillStyle = '#8A5A40'; ctx.fillRect(690, 780, 26, 40); ctx.fillStyle = '#4E6A5A'; ctx.fillRect(722, 776, 30, 44);
  ground(1500, mix('#2A1F1C', '#3D2A22', warm), '#120E0E'); for (let i = 0; i < 8; i++) { ctx.fillStyle = rgba('#000000', .12); ctx.fillRect(-300, 1520 + i * 52 + i * i * 4, W + 600, 2); }
}
function bed(t, o = {}) { // side view, foot at left; o.sleeper 0..1; o.breathe; o.blanketOff 0..1
  const x0 = 520, x1 = 1060, top = 1330;
  ctx.fillStyle = '#4A3225'; ctx.fillRect(x0 - 20, top + 60, x1 - x0 + 40, 90); ctx.fillRect(x1 + 10, top - 130, 30, 280); ctx.fillRect(x0 - 30, top - 20, 26, 170);
  ctx.fillStyle = '#E8DDCB'; ctx.fillRect(x0, top, x1 - x0, 62); ell(x1 - 90, top - 14, 80, 30, '#F1E8DA');
  const off = eio(o.blanketOff || 0), br = (o.breathe ? Math.sin(t * 1.6) * 6 : 0);
  if (o.sleeper) { const hx = x1 - 110, hy = top - 46; circ(hx, hy, 32, SKIN); ctx.fillStyle = '#1C181B'; ctx.beginPath(); ctx.ellipse(hx + 8, hy - 8, 30, 24, .3, Math.PI, 0); ctx.fill(); }
  // blanket: draped mound, folds back toward the foot as it is thrown off
  const bx1 = lerp(x1 - 150, x0 + 120, off), mound = o.sleeper ? 90 + br : 30;
  const g = ctx.createLinearGradient(0, top - mound, 0, top + 70); g.addColorStop(0, '#9A3A42'); g.addColorStop(1, '#5E2129'); ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(x0 - 10, top + 70); ctx.lineTo(x0 - 10, top - 10); ctx.quadraticCurveTo((x0 + bx1) / 2, top - mound - 20, bx1, top - mound * .7); ctx.quadraticCurveTo(bx1 + 40, top - 10, bx1 + 30, top + 70); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = rgba(CANDLE, .5); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x0, top + 40); ctx.quadraticCurveTo((x0 + bx1) / 2, top - mound * .5 + 20, bx1 + 10, top + 20); ctx.stroke();
  if (o.warmth) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < 6; i++) { const q = (t * .4 + i / 6) % 1; ctx.fillStyle = rgba(AMBER, .12 * (1 - q) * o.warmth); ctx.beginPath(); ctx.arc(x0 + 100 + i * 60, top - 60 - q * 160, 30 + q * 30, 0, 7); ctx.fill(); } ctx.restore(); }
}
function city(t, o = {}) { // an old town in snow, seen head-on: three rows of flat-roofed houses
  const lit = o.lit || [];
  sky([[0, '#070B16'], [.55, '#121C33'], [1, '#22324F']]); for (let i = 0; i < 60; i++) circ(h1(i) * W, h1(i * 3) * 900, 1 + h1(i * 5), rgba(ICE, .35 + .3 * Math.sin(t + i)));
  if (o.moon) { glow(o.moon[0], o.moon[1], 360, ICE, .35); circ(o.moon[0], o.moon[1], 50, '#EEF2F8'); circ(o.moon[0] + 14, o.moon[1] - 10, 8, rgba('#C9D3E2', .6)); }
  [[0, 1180, .5, '#1D2A45', '#AFC0D6'], [1, 1430, .75, '#162037', '#C6D3E4'], [2, 1760, 1.0, '#0F1729', '#DCE6F1']].forEach(([r, base, s, col, sn]) => {
    let x = -80 - h1(r * 7) * 120;
    for (let i = 0; x < W + 100; i++) { const id = r * 40 + i, w = (170 + h1(id) * 110) * s, hh = (240 + h1(id * 3) * 260) * s;
      ctx.fillStyle = col; ctx.fillRect(x, base - hh, w, hh + 600);
      ctx.fillStyle = sn; ctx.beginPath(); ctx.roundRect(x - 6 * s, base - hh - 16 * s, w + 12 * s, 22 * s, 10 * s); ctx.fill(); // snow on the roof
      ctx.fillStyle = rgba('#000000', .18); ctx.fillRect(x + w - 10 * s, base - hh, 10 * s, hh);
      const nw = w > 220 * s ? 2 : 1; for (let k = 0; k < nw; k++) { const wx = x + w * (nw === 1 ? .5 : (k ? .7 : .3)) - 22 * s, wy = base - hh * .62;
        const L = lit.find(l => l[0] === r && l[1] === i && (l[3] ?? 0) === k), on = L ? L[2] : 0;
        ctx.fillStyle = on > 0 ? mix('#0A0F1C', CANDLE, on) : '#0A0F1C'; ctx.beginPath(); ctx.moveTo(wx, wy + 70 * s); ctx.lineTo(wx, wy + 20 * s); ctx.arc(wx + 22 * s, wy + 20 * s, 22 * s, Math.PI, 0); ctx.lineTo(wx + 44 * s, wy + 70 * s); ctx.fill();
        ctx.fillStyle = sn; ctx.fillRect(wx - 6 * s, wy + 70 * s, 56 * s, 7 * s);
        if (on > 0) { glow(wx + 22 * s, wy + 40 * s, 170 * s, AMBER, .65 * on); if (o.beam && L[4]) lightCone(wx + 22 * s, -300, 40, 150 * s, base - hh + 300, ICE, .14 * o.beam); } }
      if (h1(id * 5) > .55) { ctx.fillStyle = '#0A0F1C'; ctx.fillRect(x + w * .5 - 20 * s, base - 80 * s, 40 * s, 80 * s); }
      x += w + (4 + h1(id * 9) * 30) * s; }
    ctx.fillStyle = vg(base - 10, base + 200, [[0, sn], [1, mix(sn, '#8FA2BE', .4)]]); ctx.fillRect(-300, base - 4, W + 600, 300);
  });
  snow(t, 200, .8, [0, 0, W, H], o.wind ?? .6, 220, 1);
}
/* ===================== shots ===================== */
// 0 · HOOK — a snowstorm over a sleeping city; one window still lit; the camera rushes to it
shot(0, 2.5, [1.0, 0, 0, 2.4, HOOKX, HOOKY], (t) => { city(t, { lit: [[1, HOOKI, .75 + .25 * Math.sin(t * 6), 0]], moon: [800, 380], wind: 1.2 }); snow(t * 1.6, 70, .9, [0, 0, W, H], 1.3, 600, 2.2); });
// 1 · "Allah laughs at two men" — from above: two windows answer the dark
shot(2.5, 6.42, [1.12, 0, 0, 1.0, 0, 0], (t) => { const a = eo(prog(t, 4.9, 5.4)), b = eo(prog(t, 5.3, 5.8)); city(t, { lit: [[0, 2, a, 0, 1], [2, 3, b, 0, 1]], beam: Math.max(a, b) * .8, moon: [800, 380], wind: .4 }); });
// 2 · "in another narration: He marvels at two men" — inside one of them: he sleeps; candle, clock, snow at the glass
shot(6.42, 10.05, [1.0, 0, 0, 1.06, -30, 0], (t) => { room(t); bed(t, { sleeper: 1, breathe: 1 }); lowTable(430, 1500); candle(430, 1430, t); rug(470, 1560, 1760, 280, 380); });
// 3 · "among what makes Allah marvel… laugh" — top-down over the bed, the blanket rising and falling
shot(10.05, 13.9, [1.0, 0, 0, 1.08, 0, 0], (t) => {
  ctx.fillStyle = vg(0, H, [[0, '#2A1F1C'], [1, '#1A1414']]); ctx.fillRect(-300, -300, W + 600, H + 600); for (let i = 0; i < 12; i++) { ctx.fillStyle = rgba('#000000', .14); ctx.fillRect(-60 + i * 100, -300, 3, H + 600); }
  ctx.save(); ctx.translate(540, 1050); ctx.rotate(-.12 + (t - 10) * .015);
  ctx.fillStyle = '#4A3225'; ctx.fillRect(-300, -560, 600, 1120); ctx.fillStyle = '#E8DDCB'; ctx.fillRect(-270, -530, 540, 1060); ell(0, -420, 170, 70, '#F1E8DA');
  circ(10, -410, 58, SKIN); ctx.fillStyle = '#1C181B'; ctx.beginPath(); ctx.arc(10, -430, 56, Math.PI, 0); ctx.fill();
  const br = 1 + .025 * Math.sin(t * 1.6); ctx.save(); ctx.scale(br, 1); const g = ctx.createLinearGradient(-280, 0, 280, 0); g.addColorStop(0, '#5E2129'); g.addColorStop(.5, '#A0424A'); g.addColorStop(1, '#5E2129'); ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(-280, -330, 560, 860, 40); ctx.fill();
  ctx.strokeStyle = rgba(CANDLE, .45); ctx.lineWidth = 4; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.roundRect(-240 + i * 30, -290 + i * 30, 480 - i * 60, 780 - i * 60, 30); ctx.stroke(); } P([[0, -120], [90, 100], [0, 320], [-90, 100]], rgba('#C08A4A', .5)); ctx.restore(); ctx.restore();
  // window light falling across the floor — cold blue squares
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(FROST, .08); ctx.beginPath(); ctx.moveTo(-100, 300); ctx.lineTo(300, 200); ctx.lineTo(560, 1100); ctx.lineTo(80, 1300); ctx.fill(); ctx.restore();
  glow(900, 1500, 300, AMBER, .35);
});
// 4 · "a man… a man" — the light closes in; he stirs
shot(13.9, 17.05, [1.0, 0, 0, 1.18, 160, 40], (t) => { room(t); const stir = Math.sin(t * 7) * prog(t, 15.6, 16.2) * (1 - prog(t, 16.6, 17)); bed(t, { sleeper: 1, breathe: 1 }); ctx.save(); ctx.translate(stir * 6, 0); ctx.restore(); lowTable(430, 1500); candle(430, 1430, t); rug(470, 1560, 1760, 280, 380);
  const v = prog(t, 14, 16.5); ctx.fillStyle = (() => { const g = ctx.createRadialGradient(860, 1290, 200, 860, 1290, 900); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${.6 * v})`); return g; })(); ctx.fillRect(-300, -300, W + 600, H + 600); });
// 5 · "rose from his bed and his covers on a cold night" — he sits, stands; his breath fogs; he hugs himself; frost creeps
shot(17.05, 22.62, [1.1, 120, 0, 1.0, 0, 0], (t) => {
  const fr = .4 + .8 * prog(t, 18, 22.5); room(t, { frost: fr, warm: 1 - .5 * prog(t, 18, 22) }); const off = prog(t, 17.05, 17.7); bed(t, { blanketOff: off });
  lowTable(430, 1500); candle(430, 1430, t, 1, 1 - .25 * prog(t, 18, 22)); rug(470, 1560, 1760, 280, 380);
  const up = eio(prog(t, 18.0, 18.9));
  if (up <= 0) man(700, 1500, 500, { f: -1, hip: [700, 1330], lF: [1.45, -1.45], lB: [1.4, -1.4], aF: [.4, .2], aB: [.3, .2], head: .1, seated: 1, cap: null, hair: '#1C181B' });
  else { const sh = t > 19.6 ? Math.sin(t * 40) * 2 * prog(t, 19.6, 20) : 0; const P2 = t < 19.6 ? POSE.stand : POSE.shiver;
    const pose = Object.assign({}, P2, up < 1 ? { hip: [lerp(700, 640, up), lerp(1330, 1500 - 500 * .49, up)], lF: [lerp(1.45, .05, up), lerp(-1.45, 0, up)], lB: [lerp(1.4, -.05, up), lerp(-1.4, 0, up)], seated: 1 } : {});
    const fg = man(640 + sh, 1500, 500, Object.assign({ f: -1, cap: null, hair: '#1C181B' }, pose)); breath(fg.Cx - 30, fg.Cy + 10, t, 19.0, -1); }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(FROST, .05 * prog(t, 18, 22)); ctx.fillRect(-300, -300, W + 600, H + 600); ctx.restore();
});
// 6 · "he left a pleasure / his warmth / his bed / his rest" — four close beats
shot(22.62, 24.5, [1.0, 0, 0, 1.08, 0, 0], (t) => { // the pillow: its warmth rising away
  ctx.fillStyle = vg(0, H, [[0, '#1E1618'], [1, '#2E2220']]); ctx.fillRect(-300, -300, W + 600, H + 600); ctx.fillStyle = '#E8DDCB'; ctx.fillRect(-100, 1250, 1300, 700);
  const dent = 1 - prog(t, 22.8, 24.4); ell(560, 1180, 360, 130, '#F1E8DA'); ell(560, 1170, 220 * (.6 + .4 * dent), 50 * dent + 5, rgba('#CDBFA8', .8 * dent));
  ctx.fillStyle = vg(1240, 1700, [[0, '#9A3A42'], [1, '#5E2129']]); ctx.beginPath(); ctx.moveTo(-100, 1700); ctx.quadraticCurveTo(300, 1300, 700, 1420); ctx.quadraticCurveTo(1000, 1520, 1200, 1460); ctx.lineTo(1200, 2100); ctx.lineTo(-100, 2100); ctx.fill();
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < 9; i++) { const q = ((t - 22.6) * .55 + i / 9) % 1; ctx.fillStyle = rgba(AMBER, .16 * (1 - q) * (1 - prog(t, 23.6, 24.4))); ctx.beginPath(); ctx.arc(380 + i * 45 + Math.sin(q * 6 + i) * 30, 1150 - q * 600, 30 + q * 40, 0, 7); ctx.fill(); } ctx.restore();
});
shot(24.5, 26.0, [1.12, 0, 0, 1.0, 0, 0], (t) => { // the brazier: coals dimming as he walks past
  ctx.fillStyle = vg(0, H, [[0, '#1A1416'], [1, '#2A1E1C']]); ctx.fillRect(-300, -300, W + 600, H + 600); ground(1500, '#2E221E', '#140F0E');
  const dim = 1 - .6 * prog(t, 24.8, 25.9); glow(540, 1260, 520 * dim, AMBER, .55 * dim);
  ctx.fillStyle = '#7A5A3A'; ctx.beginPath(); ctx.moveTo(330, 1300); ctx.lineTo(750, 1300); ctx.lineTo(690, 1470); ctx.lineTo(390, 1470); ctx.fill(); ctx.fillStyle = '#5A3E28'; ctx.fillRect(400, 1470, 30, 40); ctx.fillRect(650, 1470, 30, 40); ctx.fillStyle = '#8F6A44'; ctx.fillRect(310, 1290, 460, 20);
  for (let i = 0; i < 14; i++) { const x = 380 + (i % 7) * 52, y = 1268 - Math.floor(i / 7) * 22, c = .5 + .5 * Math.sin(t * 4 + i * 2); circ(x, y, 22, mix('#3A1A10', mix('#D0502A', CANDLE, c * .4), dim * (.5 + .5 * c))); }
  for (let i = 0; i < 8; i++) { const q = ((t * .8 + h1(i)) % 1); circ(400 + h1(i * 3) * 280, 1240 - q * 400, 2.5, rgba(CANDLE, (1 - q) * dim)); }
  const wx = lerp(1250, -250, prog(t, 24.5, 26)); man(wx, 1560, 820, Object.assign({ f: -1, cap: null, hair: '#1C181B' }, WALK((t - 24.5) * 5)));
});
shot(26.0, 27.55, [1.0, 0, 0, 1.08, 0, 30], (t) => { room(t, { frost: 1, warm: .5, clock: true }); bed(t, { blanketOff: 1 }); lowTable(430, 1500); candle(430, 1430, t, 1, .7); rug(470, 1560, 1760, 280, 380);
  ctx.fillStyle = rgba(FROST, .06); ctx.fillRect(-300, -300, W + 600, H + 600); });
shot(27.55, 29.25, [1.0, 0, 0, 1.12, 0, -40], (t) => { // the door opens onto a cold blue hallway; he steps out
  ctx.fillStyle = vg(0, H, [[0, '#1B1517'], [1, '#2A201E']]); ctx.fillRect(-300, -300, W + 600, H + 600); ground(1560, '#2A201E', '#120E0E');
  const op = eio(prog(t, 27.6, 28.3)); ctx.fillStyle = vg(500, 1560, [[0, '#2E4466'], [1, '#5D7FA6']]); ctx.fillRect(330, 520, 420, 1040); snow(t, 30, .3, [330, 520, 420, 1040], .2, 40, .7);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(FROST, .22 * op); ctx.beginPath(); ctx.moveTo(330, 1560); ctx.lineTo(750, 1560); ctx.lineTo(980, 1950); ctx.lineTo(100, 1950); ctx.fill(); ctx.restore();
  ctx.save(); ctx.translate(330, 520); ctx.scale(1 - op * .82, 1); ctx.fillStyle = '#5A3A28'; ctx.fillRect(0, 0, 420, 1040); ctx.strokeStyle = '#3E281C'; ctx.lineWidth = 10; ctx.strokeRect(30, 40, 360, 420); ctx.strokeRect(30, 520, 360, 460); ctx.restore(); circ(330 + 420 * (1 - op * .82) - 40, 1060, 12, '#C9A86A');
  ctx.strokeStyle = '#3A281E'; ctx.lineWidth = 26; ctx.strokeRect(318, 508, 444, 1064);
  const go = eio(prog(t, 28.2, 29.25)); man(lerp(560, 545, go), lerp(1820, 1560, go), lerp(860, 560, go), Object.assign({ f: -1, cap: null, hair: '#1C181B', rimCol: FROST }, WALK((t - 28) * 4.5)));
});
// 7 · "so he rose, made wudu, then prayed" — copper ewer, cold water over the hands; then the takbir
shot(29.25, 31.0, [1.1, 0, 0, 1.0, 0, 0], (t) => {
  ctx.fillStyle = vg(0, H, [[0, '#141B2A'], [1, '#22304A']]); ctx.fillRect(-300, -300, W + 600, H + 600); glow(540, 1000, 600, FROST, .18);
  ctx.save(); ctx.translate(760, 820); ctx.rotate(-.55); ctx.fillStyle = vg(-160, 160, [[0, '#D99A5A'], [1, '#8A4E24']]); ctx.beginPath(); ctx.ellipse(0, 0, 120, 150, 0, 0, 7); ctx.fill(); ctx.fillRect(-40, -200, 80, 70); ctx.strokeStyle = '#A8642E'; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(-110, -40); ctx.quadraticCurveTo(-230, -60, -270, -150); ctx.stroke(); ctx.beginPath(); ctx.arc(110, 0, 70, -1.2, 1.2); ctx.stroke(); ctx.restore();
  const sx = 520, sy = 640; for (let i = 0; i < 40; i++) { const q = ((t * 1.8 + i / 40) % 1); circ(sx - 20 + Math.sin(i) * 6, sy + q * 520, 5 - q * 2, rgba(ICE, .85)); }
  const hy = 1180; [[-1, 0], [1, 0]].forEach(([d]) => { ctx.fillStyle = SKIN; ctx.beginPath(); ctx.ellipse(sx + d * 70, hy, 110, 52, d * -.35, 0, 7); ctx.fill(); ctx.fillStyle = THOBE; ctx.beginPath(); ctx.moveTo(sx + d * 170, hy - 50); ctx.lineTo(sx + d * 700, hy + 40); ctx.lineTo(sx + d * 700, hy + 260); ctx.lineTo(sx + d * 150, hy + 60); ctx.fill(); });
  for (let i = 0; i < 26; i++) { const q = ((t * 1.4 + h1(i)) % 1), a = h1(i * 3) * Math.PI - Math.PI; circ(sx + Math.cos(a) * q * 220, hy - 30 + Math.sin(a) * q * 120 + q * q * 260, 4 * (1 - q) + 1, rgba(ICE, .8 * (1 - q))); }
  ctx.fillStyle = '#7A6A5A'; ctx.beginPath(); ctx.ellipse(sx, 1520, 300, 70, 0, 0, Math.PI); ctx.fill(); ell(sx, 1520, 300, 40, '#55687E');
  breath(620, 980, t, 29.3, 1);
});
const prayRoom = (t, o = {}) => { room(t, Object.assign({ frost: 1, warm: .8 }, o)); lowTable(870, 1500); candle(870, 1430, t, 1, o.flame ?? 1); rug(470, 1520, 1700, 210, 300); };
shot(31.0, 32.47, [1.05, 0, 0, 1.0, 0, 0], (t) => { prayRoom(t); const k = prog(t, 31.1, 31.5); man(470, 1600, 560, Object.assign({ f: 1 }, k < 1 ? { aF: [lerp(.06, .35, k), lerp(.1, 2.75, k)], aB: [lerp(-.06, .3, k), lerp(.1, 2.8, k)] } : t < 31.9 ? POSE.takbir : POSE.qiyam)); });
// 8 · "Allah says — and He knows him best — what does this man want?" — the camera lifts over the sleeping city; moonlight falls on one house
shot(32.47, 38.15, [1.6, 0, 300, 1.0, 0, 0], (t) => { const m = eo(prog(t, 33.5, 35.5)); city(t, { lit: [[1, HOOKI, 1, 0, 1]], beam: m, moon: [540, 300], wind: .25 });
  ctx.save(); ctx.globalAlpha = 1 - m * .7; for (let i = 0; i < 4; i++) { const x = 540 + (i - 1.5) * 260 + (i < 2 ? -1 : 1) * m * 260, y = 270 + (i % 2) * 40; ctx.fillStyle = (() => { const g = ctx.createRadialGradient(x, y, 0, x, y, 260); g.addColorStop(0, 'rgba(40,52,80,.95)'); g.addColorStop(1, 'rgba(40,52,80,0)'); return g; })(); ctx.fillRect(x - 260, y - 260, 520, 520); } ctx.restore(); });
// 9 · "the angels say: O Lord, he hopes for what You have of Paradise" — qiyam → ruku; light motes descend; the window warms with hope
const descend = (t, a) => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < 40; i++) { const q = ((t * .12 + h1(i)) % 1); circ(150 + h1(i * 3) * 780 + Math.sin(t + i) * 20, 200 + q * 1300, 2 + h1(i * 7) * 3, rgba(CANDLE, a * (.4 + .6 * Math.sin(q * Math.PI)))); } ctx.restore(); };
shot(38.15, 43.75, [1.0, 0, 0, 1.08, 40, 0], (t) => { const hope = eio(prog(t, 40.2, 42.5)); prayRoom(t, { hope }); lightCone(470, -100, 60, 280, 1700, CANDLE, .1 * prog(t, 38.3, 39.5)); descend(t, prog(t, 38.3, 39.3));
  const rk = eio(prog(t, 41.4, 41.9)); man(470, 1600, 560, Object.assign({ f: 1 }, rk <= 0 ? POSE.qiyam : rk < 1 ? { lean: 1.42 * rk, aF: [lerp(.45, -1.12, rk), lerp(2.05, 0, rk)], aB: [lerp(.4, -1.17, rk), lerp(2.15, 0, rk)], head: .1, seated: 1 } : POSE.ruku)); });
// 10 · "he hopes… and he fears what is with You" — sujood; the candle trembles; then sitting
shot(43.75, 48.65, [1.15, -60, -60, 1.05, -20, -20], (t) => { const fear = prog(t, 46.0, 46.4) * (1 - prog(t, 47.8, 48.4)); prayRoom(t, { hope: .6, flame: 1 - .35 * fear * (.5 + .5 * Math.sin(t * 23)) }); descend(t, 1);
  const s = eio(prog(t, 43.8, 44.6)), up = eio(prog(t, 46.9, 47.5));
  if (s < 1) man(470, 1600, 560, Object.assign({ f: 1 }, s <= 0 ? POSE.ruku : sujood(470, 1600, 560)));
  else man(470, 1600, 560, Object.assign({ f: 1 }, up <= 0 ? sujood(470, 1600, 560) : jalsa(470, 1600, 560)));
  if (fear > 0) { ctx.fillStyle = rgba('#000000', .25 * fear); ctx.fillRect(-300, -300, W + 600, H + 600); } });
// 11 · "then the Most Merciful says: I call you to witness…" — dua; the room fills with light from above
shot(48.65, 54.05, [1.0, 0, 0, 1.12, 0, 60], (t) => { const L = eio(prog(t, 49, 52)); prayRoom(t, { hope: .6 + .4 * L, snow: 1 - L });
  lightCone(470, -200, 120, 520, 1900, CANDLE, .12 + .16 * L); glow(470, 1100, 700, CANDLE, .25 * L); descend(t, 1); motes(t, 50, CANDLE, .6 * L, [100, 300, 880, 1300]);
  man(470, 1600, 560, Object.assign({ f: 1, rimCol: CANDLE }, jalsa(470, 1600, 560, 1))); });
// 12 · "I have given him what he hopes for" — dawn pours in
shot(54.05, 56.5, [1.08, 0, 0, 1.0, 0, 0], (t) => { const d = eio(prog(t, 54.1, 56)); prayRoom(t, { dawn: d, snow: 0, frost: 1 - d }); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba('#F6C27A', .18 * d); ctx.beginPath(); ctx.moveTo(110, 560); ctx.lineTo(440, 560); ctx.lineTo(1100, 1700); ctx.lineTo(300, 1900); ctx.fill(); ctx.restore(); glow(275, 775, 500, '#F6C27A', .5 * d);
  man(470, 1600, 560, Object.assign({ f: 1, rimCol: '#F6C27A' }, jalsa(470, 1600, 560, 1))); });
// 13 · "and made him safe from what he fears" — the house at dawn; the snow lies still; the close
shot(56.5, END + 1, [1.0, 0, 0, 1.06, 0, 40], (t) => { const d = eio(prog(t, 56.5, 58.5));
  sky([[0, mix('#14203A', '#5B6E9A', d)], [.5, mix('#1E2D4A', '#E7B38A', d)], [.62, mix('#1E2D4A', '#F6D29A', d)], [1, '#DDE6F0']]); glow(540, 1150, 700, '#F6C27A', .55 * d);
  ctx.fillStyle = '#E6EDF5'; ctx.beginPath(); ctx.moveTo(-300, 1300); ctx.quadraticCurveTo(540, 1220, W + 300, 1320); ctx.lineTo(W + 300, H + 300); ctx.lineTo(-300, H + 300); ctx.fill();
  ctx.fillStyle = '#3A3346'; ctx.fillRect(330, 1000, 420, 330); P([[300, 1010], [540, 850], [780, 1010]], '#4A3F55'); P([[290, 1012], [540, 840], [790, 1012], [790, 990], [540, 818], [290, 990]], '#EEF3F8'); ctx.fillStyle = '#EEF3F8'; ctx.fillRect(310, 1318, 460, 20);
  ctx.fillStyle = mix('#2A2030', CANDLE, .9); ctx.fillRect(400, 1090, 90, 110); ctx.fillRect(590, 1090, 90, 110); glow(445, 1145, 160, AMBER, .5); glow(635, 1145, 160, AMBER, .5); ctx.fillStyle = '#2A2030'; ctx.fillRect(500, 1180, 80, 150);
  ctx.fillStyle = '#3A3346'; ctx.fillRect(640, 860, 40, 100); for (let i = 0; i < 5; i++) { const q = ((t * .3 + i / 5) % 1); circ(660 + q * 60 + Math.sin(q * 6) * 10, 850 - q * 260, 18 + q * 30, rgba('#F4ECE0', .3 * (1 - q))); }
  snow(t, 40 * (1 - d), .6, [0, 0, W, H], .1, 40, .8); for (let i = 0; i < 30; i++) { const x = h1(i) * W, y = 1300 + h1(i * 3) * 500, tw = Math.max(0, Math.sin(t * 3 + i * 7)); circ(x, y, 2.5 * tw, rgba('#FFFFFF', .9 * tw * d)); } });

/* ===================== words ===================== */
const SUBS = [
  [2.6, 6.3, 'إنّ الله *يضحكُ* من رجلين', 'Allah laughs at two men —'],
  [6.48, 9.9, 'وفي روايةٍ: *يَعجَبُ* اللهُ من رجلين', 'in another narration: He marvels at two men.'],
  [10.16, 11.45, 'ممّا *يُعجِبُ* الله', 'Among what makes Allah marvel,'],
  [11.64, 13.75, 'ممّا يُضحِكُ الله *جلّ جلاله*', 'what makes Allah, Exalted is He, laugh:'],
  [13.96, 16.7, 'قال: *رجلٌ*..', 'He said: a man…'],
  [17.04, 18.8, 'قامَ من *فراشه*', 'who rose from his bed'],
  [19.08, 22.6, 'ووطائه في *ليلةٍ باردة*', 'and his covers, on a cold night.'],
  [23.04, 24.4, 'تركَ *لذّته*', 'He left his pleasure,'],
  [24.6, 25.95, 'تركَ *دفأه*', 'he left his warmth,'],
  [26.08, 27.5, 'تركَ *فراشه*', 'he left his bed,'],
  [27.6, 29.15, 'تركَ *راحته*', 'he left his rest,'],
  [29.32, 32.1, 'فقامَ فتوضّأ ثمّ *صلّى*', 'and he rose, made wudu, then prayed.'],
  [32.52, 34.8, 'يقولُ الله وهو *أعلمُ* به', 'Allah says — and He knows him best:'],
  [35.12, 37.9, 'ماذا يريدُ هذا الرجلُ *أن يصنع*؟', '“What does this man want by this?”'],
  [38.2, 39.85, 'فتقولُ *الملائكة*', 'The angels say:'],
  [39.96, 43.75, 'يا ربّ، يرجو ما عندك *من الجنّة*', '“O Lord, he hopes for what You have of Paradise,'],
  [44.16, 48.1, 'يرجو ما عندك، *ويخافُ* ممّا عندك', 'he hopes for what is with You, and fears what is with You.”'],
  [48.72, 51.7, 'فيقولُ *الرحمنُ الرحيم*', 'Then the Most Merciful, the Most Compassionate says:'],
  [51.92, 53.85, '', '“I call you to witness that I'],
  [54.08, 56.2, '*أعطيتُه* ما يرجو', 'have given him what he hopes for,'],
  [56.56, 58.75, 'وأمّنتُه ممّا *يحذر*', 'and made him safe from what he fears.”'],
];
function words(t) {
  const s = SUBS.find(S => t >= S[0] - .05 && t < S[1] + .4); if (!s) return;
  const out = prog(t, s[1], s[1] + .35);
  if (s[2]) { ctx.save(); ctx.textBaseline = 'middle'; ctx.direction = 'rtl'; ctx.font = '700 84px Ar2';
    const ws = s[2].split(' ').map(w => ({ s: w.replace(/\*/g, ''), hi: w.includes('*') })); ws.forEach(w => w.w = ctx.measureText(w.s).width);
    const sp = 24, tot = ws.reduce((a, w) => a + w.w, 0) + sp * (ws.length - 1), sc = Math.min(1, 960 / tot); let x = 540 + tot * sc / 2;
    ws.forEach((w, i) => { const k = eo(prog(t, s[0] + i * .09, s[0] + i * .09 + .5)); if (k > 0) { ctx.save(); ctx.globalAlpha = k * (1 - out); const bl = (1 - k) * 10 + out * 8; if (bl > .3) ctx.filter = `blur(${bl.toFixed(1)}px)`;
      ctx.translate(x - w.w * sc / 2, 290 + (1 - k) * 26 - out * 16); ctx.scale(sc, sc); ctx.textAlign = 'center'; ctx.shadowColor = rgba(NIGHT, .8); ctx.shadowBlur = 28; ctx.fillStyle = w.hi ? AMBER : CREAM; ctx.fillText(w.s, 0, 0); ctx.restore(); }
      x -= (w.w + sp) * sc; });
    ctx.restore();
    const o = eo(prog(t, s[0] + .25, s[0] + .8)) * (1 - out); if (o > 0) { ctx.save(); ctx.globalAlpha = o; ctx.fillStyle = rgba(AMBER, .75); const L = 120 * o; ctx.fillRect(540 - 22 - L, 379, L, 2); ctx.fillRect(540 + 22, 379, L, 2); ctx.translate(540, 380); ctx.rotate(Math.PI / 4); ctx.fillRect(-7, -7, 14, 14); ctx.restore(); } }
  const e = eo(prog(t, s[0] + .35, s[0] + .9)) * (1 - out); if (e > 0) { ctx.save(); ctx.globalAlpha = e; ctx.font = 'italic 500 54px En'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'ltr'; ctx.letterSpacing = '1.5px';
    const w = ctx.measureText(s[3]).width, k = Math.min(1, 980 / w); ctx.translate(540, (s[2] ? 462 : 925) + (1 - e) * 12); ctx.scale(k, k); ctx.fillStyle = rgba(CREAM, .9); ctx.shadowColor = rgba(NIGHT, .85); ctx.shadowBlur = 18; ctx.fillText(s[3], 0, 0); ctx.restore(); }
}
function verse(t) { // the big moments: the hook chip, «أُشهِدُكم», and the closing card
  ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  // the opening title — plain and clear: what this hadith is about
  const ho = 1 - prog(t, 2.25, 2.55); if (t < 2.6 && ho > 0) { ctx.direction = 'rtl'; ctx.globalAlpha = ho; ctx.fillStyle = vg(0, 820, [[0, rgba(NIGHT, .75)], [.75, rgba(NIGHT, .55)], [1, rgba(NIGHT, 0)]]); ctx.fillRect(0, 0, W, 820);
    const l0 = eo(prog(t, .1, .5)); ctx.globalAlpha = l0 * ho; ctx.font = '600 40px Ar2'; ctx.fillStyle = rgba(ICE, .85); ctx.fillText('حديثٌ نبويّ', 540, 250); ctx.fillStyle = rgba(AMBER, .6); ctx.fillRect(360, 249, 70, 2); ctx.fillRect(650, 249, 70, 2);
    const l1 = eo(prog(t, .25, .8)); ctx.save(); ctx.globalAlpha = l1 * ho; if (l1 < .98) ctx.filter = `blur(${((1 - l1) * 10).toFixed(1)}px)`; ctx.font = '700 120px Ar2'; ctx.fillStyle = CREAM; ctx.shadowColor = rgba(NIGHT, .85); ctx.shadowBlur = 30; ctx.fillText('يَعجَبُ اللهُ', 540, 380 + (1 - l1) * 24); ctx.restore();
    const l2 = prog(t, .75, 1.0); if (l2 > 0) { ctx.save(); ctx.globalAlpha = Math.min(1, l2 * 2) * ho; ctx.translate(540, 530); const sc = lerp(1.35, 1, eo(l2)); ctx.scale(sc, sc); ctx.font = '700 140px Ar2'; ctx.fillStyle = AMBER; ctx.shadowColor = rgba(AMBER, .7); ctx.shadowBlur = 40; ctx.fillText('من رجلَين', 0, 0); ctx.restore(); }
    const l3 = eo(prog(t, 1.2, 1.7)); ctx.globalAlpha = l3 * ho; ctx.font = 'italic 500 52px En'; ctx.direction = 'ltr'; ctx.fillStyle = rgba(CREAM, .9); ctx.fillText('Allah marvels at two men', 540, 660); ctx.globalAlpha = 1; }
  const a = eo(prog(t, 51.92, 52.5)) * (1 - prog(t, 53.85, 54.2)); if (a > 0) { ctx.globalAlpha = a; ctx.save(); ctx.translate(540, 640); const s = lerp(1.25, 1, eo(prog(t, 51.92, 52.7))); ctx.scale(s, s); if (a < .98) ctx.filter = `blur(${((1 - a) * 12).toFixed(1)}px)`;
    ctx.font = '700 190px Amiri'; ctx.direction = 'rtl'; ctx.fillStyle = CANDLE; ctx.shadowColor = rgba(AMBER, .9); ctx.shadowBlur = 60; ctx.fillText('أُشهِدُكم', 0, 0); ctx.restore();
    ctx.font = '700 64px Ar2'; ctx.fillStyle = CREAM; ctx.direction = 'rtl'; ctx.shadowColor = rgba(NIGHT, .8); ctx.shadowBlur = 20; ctx.fillText('أنّي..', 540, 830); ctx.shadowBlur = 0; }
  const c = eo(prog(t, 58.9, 59.7)) * (1 - prog(t, END - .6, END)); if (c > 0) { ctx.globalAlpha = c; ctx.direction = 'rtl';
    ctx.fillStyle = rgba(NIGHT, .45); ctx.beginPath(); ctx.roundRect(120, 210, 840, 520, 30); ctx.fill(); ctx.strokeStyle = rgba(CANDLE, .5); ctx.lineWidth = 2; ctx.stroke();
    ctx.font = '700 76px Ar2'; ctx.fillStyle = CANDLE; ctx.shadowColor = rgba(AMBER, .6); ctx.shadowBlur = 30; ctx.fillText('قُم الليلة.. ولو بركعتين', 540, 340); ctx.shadowBlur = 0;
    ctx.fillStyle = rgba(AMBER, .75); ctx.fillRect(398, 429, 120, 2); ctx.fillRect(562, 429, 120, 2); ctx.save(); ctx.translate(540, 430); ctx.rotate(Math.PI / 4); ctx.fillRect(-7, -7, 14, 14); ctx.restore();
    ctx.font = 'italic 500 50px En'; ctx.direction = 'ltr'; ctx.fillStyle = rgba(CREAM, .9); ctx.fillText('Rise tonight — even for two rak‘ahs.', 540, 515);
    ctx.font = '500 34px Ar2'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(CANDLE, .85); ctx.fillText('[ رواه أحمد وابن حبان — بمعناه ]', 540, 630); }
  ctx.restore();
}
SHOTS.forEach(S => S.cut = [22.62, 24.5, 26.0, 27.55, 29.25].includes(S.s));
