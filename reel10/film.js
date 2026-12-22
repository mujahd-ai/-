/* فأرعِها سمعك — a night city that stops to listen. Same character, same type system; midnight indigo with warm window-gold. */
const NIGHT = '#0C1122', IND = '#1A2140', IND2 = '#273058', GOLD = '#E9B35F', GOLD2 = '#FFD89A', ICE = '#C9D4EA', CRIMSON = '#B5434F';
const PHONE = (on = 1) => (hx, hy) => { ctx.fillStyle = '#15151C'; ctx.fillRect(hx - 4, hy - 30, 22, 38); if (on) { ctx.fillStyle = rgba('#A9C8FF', .9 * on); ctx.fillRect(hx - 1, hy - 27, 16, 31); glow(hx + 7, hy - 12, 60, '#A9C8FF', .35 * on); } };

/* ---------- city pieces ---------- */
function skyline(t, o = {}) {
  sky([[0, '#070A16'], [.55, '#121935'], [1, mix('#232C55', '#6A4E6A', o.dawn || 0)]]); for (let i = 0; i < 70; i++) circ(h1(i) * W, h1(i * 3) * 900, .8 + h1(i * 5) * 1.4, rgba(ICE, (.3 + .3 * Math.sin(t + i)) * (1 - (o.dawn || 0))));
  if (o.moon) { glow(o.moon[0], o.moon[1], 380, ICE, .3); circ(o.moon[0], o.moon[1], 52, '#EEF1F8'); }
  if (o.dawn) glow(540, o.base || 1300, 900, '#F2B47A', .55 * o.dawn);
  [[o.base - 260 || 1040, .55, '#18203C', 1], [o.base - 120 || 1180, .8, '#131932', 2], [o.base || 1300, 1, '#0D1226', 3]].forEach(([base, s, col, r]) => {
    let x = -60 - h1(r) * 100;
    for (let i = 0; x < W + 80; i++) { const id = r * 50 + i, w = (110 + h1(id) * 120) * s, hh = (260 + h1(id * 3) * 520) * s;
      ctx.fillStyle = col; ctx.fillRect(x, base - hh, w, hh + 900);
      if (h1(id * 7) > .6) { ctx.fillRect(x + w * .45, base - hh - 50 * s, 4 * s, 50 * s); }
      for (let wy = base - hh + 24 * s; wy < base - 20; wy += 34 * s) for (let wx = x + 12 * s; wx < x + w - 18 * s; wx += 26 * s) { const k = h1(wx * .37 + wy * .91 + id); if (k > .72) { const dim = o.dim ? 1 - o.dim * (h1(k * 99) > .15 ? 1 : 0) : 1; ctx.fillStyle = rgba(GOLD2, (.35 + .45 * h1(k * 7)) * dim); ctx.fillRect(wx, wy, 10 * s, 14 * s); } }
      x += w + (6 + h1(id * 9) * 24) * s; } });
}
function street(t, y = 1500) { ctx.fillStyle = vg(y, H, [[0, '#1E2340'], [1, '#0B0E1C']]); ctx.fillRect(-300, y, W + 600, H - y + 300); ctx.fillStyle = rgba(GOLD2, .06); ctx.fillRect(-300, y, W + 600, 6); for (let i = 0; i < 10; i++) { ctx.fillStyle = rgba(ICE, .05); ctx.fillRect(((i * 160 - t * 0) % (W + 200)) - 100, y + 120, 90, 6); } }
function ripple(x, y, t, t0, n = 3, R = 420, col = GOLD) { for (let k = 0; k < n; k++) { const q = (t - t0 - k * .35); if (q <= 0) continue; const p = (q % 1.6) / 1.6; ctx.strokeStyle = rgba(col, .5 * (1 - p)); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(x, y, 30 + R * eo(p), 0, 7); ctx.stroke(); } }

/* ===================== shots ===================== */
// 0 · HOOK — a busy night street; at «يا أيها الذين آمنوا» the city freezes and he alone looks up
const FREEZE = 1.24;
shot(0, 3.45, [1.12, 0, 0, 1.0, 0, -40], (t) => {
  const fz = eo(prog(t, FREEZE, FREEZE + .35)), tt = t < FREEZE ? t : FREEZE + (t - FREEZE) * (1 - fz) * .3;
  skyline(t, { base: 1320, dim: fz * .6 }); street(t);
  // crowd: two lanes, phones glowing
  for (let i = 0; i < 9; i++) { const dir = i % 2 ? 1 : -1, x = ((h1(i) * (W + 400) + dir * tt * (90 + h1(i * 3) * 60)) % (W + 400) + W + 400) % (W + 400) - 200, y = 1520 + (i % 3) * 26, hh = 380 + h1(i * 5) * 60;
    ctx.save(); ctx.globalAlpha = 1 - .45 * fz; figure(x, y, hh, Object.assign({ f: dir, sil: '#2A3152', noShadow: 1, rim: 0, robe: i % 4 === 0 ? '#2A3152' : null, hijab: i % 4 === 2 ? '#2A3152' : null, hold: PHONE(1 - fz * .6) }, WALK(tt * 5 + i), { aF: [1.0, 1.0] })); ctx.restore(); }
  const ph = tt * 5; const hero = youth(540, 1600, 520, Object.assign({ f: 1 }, fz < 1 ? WALK(ph) : POSE0, { head: lerp(.05, -.38, fz), aF: [lerp(1.0, .1, fz), lerp(1.0, .1, fz)], hold: PHONE(1 - fz) }));
  if (t > FREEZE) { ripple(hero.Cx, hero.Cy, t, FREEZE, 2, 380); lightCone(hero.Cx, -100, 40, 220, 1700, GOLD2, .14 * fz); }
});
const POSE0 = { lF: [.05, 0], lB: [-.05, 0], aB: [-.06, .1] };
// 1 · "or «O mankind»" — the call spreads over the whole city
shot(3.45, 5.38, [1.0, 0, 0, 1.06, 0, 0], (t) => { skyline(t, { base: 1450, moon: [820, 760] }); street(t, 1600);
  for (let i = 0; i < 16; i++) figure(30 + i * 68, 1640 + (i % 2) * 20, 200, { f: i % 2 ? 1 : -1, sil: '#323A60', noShadow: 1, rim: 0, head: -.3, hijab: i % 5 === 2 ? '#323A60' : null });
  [[300, 1150], [780, 1050], [540, 1350]].forEach(([x, y], k) => ripple(x, y, t, 3.6 + k * .25, 1, 300)); });
// 2 · "lend it your hearing" — close: he takes out an earbud; the noise falls away
shot(5.38, 7.58, [1.0, 0, 0, 1.05, 0, 0], (t) => {
  skyline(t, { base: 1500 }); ctx.save(); ctx.filter = 'blur(10px)'; bokeh(t, 26, GOLD2, .12, [0, 400, W, 1200], 2); ctx.restore(); ctx.fillStyle = rgba(NIGHT, .45); ctx.fillRect(-300, -300, W + 600, H + 600);
  const k = eio(prog(t, 5.5, 6.2));
  const fg = youth(540, 2250, 1300, { f: -1, head: lerp(0, .14, k), rimCol: GOLD2 });
  ripple(fg.Cx, fg.Cy, t, 5.9, 3, 300, GOLD2);
});
// 3 · "it is a command you are given" — a lit doorway opens ahead; he walks toward it
shot(7.58, 9.72, [1.0, 0, 0, 1.06, 40, 0], (t) => {
  skyline(t, { base: 1250 }); ctx.fillStyle = '#10162C'; ctx.fillRect(-300, 520, W + 600, 1000); street(t, 1500);
  const op = eio(prog(t, 7.7, 8.4)); ctx.fillStyle = vg(700, 1500, [[0, mix('#10162C', '#FFD08A', op)], [1, mix('#10162C', '#F0A955', op)]]); ctx.beginPath(); ctx.moveTo(640, 1500); ctx.lineTo(640, 900); ctx.arc(780, 900, 140, Math.PI, 0); ctx.lineTo(920, 1500); ctx.fill();
  glow(780, 1150, 600, GOLD, .6 * op); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(GOLD2, .18 * op); ctx.beginPath(); ctx.moveTo(640, 1500); ctx.lineTo(920, 1500); ctx.lineTo(1200, 1950); ctx.lineTo(300, 1950); ctx.fill(); ctx.restore();
  ctx.strokeStyle = '#2A2A40'; ctx.lineWidth = 18; ctx.beginPath(); ctx.moveTo(630, 1500); ctx.lineTo(630, 900); ctx.arc(780, 900, 150, Math.PI, 0); ctx.lineTo(930, 1500); ctx.stroke();
  const w = prog(t, 8.0, 9.72); youth(lerp(260, 520, w), 1640, 560, Object.assign({ f: 1, rimCol: GOLD2 }, WALK(t * 4.5)));
});
// 4 · "or a prohibition you are forbidden" — a dark lane, a barrier comes down; he turns back
shot(9.72, 12.38, [1.0, 0, 0, 1.05, -30, 0], (t) => {
  ctx.fillStyle = vg(0, H, [[0, '#090C18'], [1, '#141A30']]); ctx.fillRect(-300, -300, W + 600, H + 600); ctx.fillStyle = '#0E1328'; ctx.fillRect(-300, 300, 420, 1300); ctx.fillRect(900, 260, 500, 1340);
  ctx.fillStyle = vg(700, 1500, [[0, '#06080F'], [1, '#0B0E1A']]); ctx.fillRect(420, 700, 480, 800); street(t, 1500);
  const dn = eio(prog(t, 10.0, 10.6)); glow(660, 1200, 420, CRIMSON, .35 * dn);
  ctx.fillStyle = '#3A3F55'; ctx.fillRect(380, 1180, 30, 330); ctx.save(); ctx.translate(395, 1200); ctx.rotate(lerp(-1.45, 0, dn)); for (let i = 0; i < 8; i++) { ctx.fillStyle = i % 2 ? '#EDE6DA' : CRIMSON; ctx.fillRect(i * 66, -16, 66, 32); } ctx.restore(); circ(395, 1200, 22, '#4A5068');
  const back = eio(prog(t, 10.9, 11.4)), w = prog(t, 11.3, 12.38);
  youth(lerp(330, 330, back) - w * 260 + (1 - back) * lerp(-60, 0, prog(t, 9.72, 10.6)), 1640, 560, Object.assign({ f: back > .5 ? -1 : 1, rimCol: ICE }, back > .5 && w > 0 ? WALK(t * 4.5) : POSE0, { head: back > .5 ? .15 : 0 }));
});
// 5 · «O you who have believed» — on a rooftop, the whole city below, he listens
const roof = (t, o = {}) => { skyline(t, Object.assign({ base: 1420, moon: [300, 800] }, o)); ctx.fillStyle = vg(1520, H, [[0, '#20263F'], [1, '#0C0F1C']]); ctx.fillRect(-300, 1520, W + 600, 800); ctx.fillStyle = '#2C3352'; ctx.fillRect(-300, 1500, W + 600, 26); for (let i = 0; i < 14; i++) ctx.fillRect(-20 + i * 82, 1400, 8, 110); ctx.fillRect(-300, 1396, W + 600, 10); };
shot(12.38, 18.0, [1.06, 0, 0, 1.0, 0, -30], (t) => { roof(t); youth(700, 1700, 600, { f: -1, head: -.1, flap: .05 * Math.sin(t * 3), rimCol: ICE }); });
// 6 · «fear Allah» — closer; hand on his chest, head lowered
shot(18.0, 23.03, [1.0, 0, 0, 1.12, -60, -40], (t) => { roof(t); const k = eio(prog(t, 18.6, 19.6)); youth(700, 1700, 600, { f: -1, head: lerp(-.1, .32, k), aF: [lerp(.06, .7, k), lerp(.1, 1.75, k)], flap: .06 * Math.sin(t * 3), rimCol: ICE }); });
// 7 · «let every soul look to what it has put forth for tomorrow» — he lights lamps along a road that runs to dawn
shot(23.03, 27.62, [1.0, 0, 0, 1.06, 0, -40], (t) => {
  const d = .6 + .4 * prog(t, 23, 27.6); sky([[0, '#0C1122'], [.5, mix('#1C2246', '#3A3060', d)], [.64, mix('#3A3060', '#F2B47A', d)], [.65, '#1A1E36'], [1, '#0A0D18']]); glow(540, 1240, 700, '#F2B47A', .55 * d); circ(540, 1250, 90, rgba('#FFE2B0', .85)); ctx.fillStyle = '#1A1E36'; ctx.fillRect(-300, 1250, W + 600, 900);
  ctx.fillStyle = '#2A2C48'; ctx.beginPath(); ctx.moveTo(510, 1250); ctx.lineTo(570, 1250); ctx.lineTo(1000, H + 100); ctx.lineTo(80, H + 100); ctx.fill();
  const N = 7; for (let i = 0; i < N; i++) { const k = i / (N - 1), y = lerp(1820, 1270, Math.pow(k, .55)), sp = lerp(380, 34, Math.pow(k, .55)), s = lerp(1, .18, Math.pow(k, .55)), on = prog(t, 23.4 + i * .55, 23.8 + i * .55);
    [-1, 1].forEach(sd => { const x = 540 + sd * sp; ctx.fillStyle = '#3A3550'; ctx.fillRect(x - 4 * s, y - 140 * s, 8 * s, 140 * s); circ(x, y - 150 * s, 16 * s, on > 0 ? mix('#3A3550', GOLD2, on) : '#3A3550'); if (on > 0) glow(x, y - 150 * s, 120 * s, GOLD, .7 * on); }); }
  const w = eo(prog(t, 23.1, 27.6)); youth(lerp(540, 540, w), lerp(1760, 1330, w), 520 * lerp(1, .3, w), Object.assign({ f: 1, rimCol: GOLD2 }, WALK(t * 4)));
});
// 8 · «fear Allah — Allah is fully aware of what you do» — a film strip of a day: every frame is seen
function miniScene(k, x, y, w, h, t) { ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip(); ctx.fillStyle = ['#2A2440', '#24304A', '#3A2E2A', '#1E2338', '#2C2A3C'][k]; ctx.fillRect(x, y, w, h); const fy = y + h - 30, cx = x + w / 2;
  ctx.fillStyle = rgba('#000000', .25); ctx.fillRect(x, fy, w, 30);
  if (k === 0) { ctx.fillStyle = '#7A2F35'; ctx.fillRect(cx - 90, fy - 8, 180, 12); youth(cx, fy, 230, Object.assign({ f: 1 }, { hip: [cx - 20, fy - 62], lF: [.15, -1.72], lB: [.1, -1.68], lean: 2.0, aF: [-2.0, 1.57], aB: [-2.05, 1.6], head: .4 })); }
  if (k === 1) { youth(cx, fy, 260, { f: 1, hip: [cx, fy - 36], lF: [1.35, -2.92], lB: [1.3, -2.9], aF: [1.2, -.6], aB: [1.1, -.5], head: .35, hold: (hx, hy) => { ctx.fillStyle = '#E9DFC8'; ctx.fillRect(hx - 10, hy - 30, 50, 34); } }); }
  if (k === 2) { elder(cx + 60, fy, 240, { f: -1 }); youth(cx - 50, fy, 250, { f: 1, aF: [1.4, .2] }); }
  if (k === 3) { youth(cx, fy, 250, { f: 1, aF: [1.0, 1.0], head: .3, hold: PHONE(1) }); }
  if (k === 4) { glow(cx, y + 60, 120, GOLD, .4); youth(cx, fy, 250, { f: 1, aF: [1.15, 1.3], aB: [1.05, 1.35], hip: [cx, fy - 30], lF: [1.35, -2.92], lB: [1.3, -2.9], head: -.15 }); }
  ctx.restore(); }
shot(27.62, 34.03, [1.0, 0, 0, 1.0, 0, 0], (t) => {
  ctx.fillStyle = vg(0, H, [[0, '#0A0D1A'], [1, '#151A30']]); ctx.fillRect(-300, -300, W + 600, H + 600); glow(540, 1000, 700, GOLD, .12);
  const fw = 420, fh = 560, gap = 40, y = 720, off = (t - 27.62) * 140;
  ctx.fillStyle = '#0B0B10'; ctx.fillRect(-300, y - 60, W + 600, fh + 120); for (let i = -2; i < 40; i++) { const x = ((i * 46 - off) % (W + 600)); ctx.fillStyle = '#2A2A33'; ctx.beginPath(); ctx.roundRect(x - 300, y - 44, 26, 26, 5); ctx.roundRect(x - 300, y + fh + 18, 26, 26, 5); ctx.fill(); }
  for (let i = 0; i < 5; i++) { const x = W - 120 - off + i * (fw + gap) * -1 + 3 * (fw + gap) - 600; miniScene(i, x, y, fw, fh, t); ctx.strokeStyle = rgba(GOLD2, .25); ctx.lineWidth = 2; ctx.strokeRect(x, y, fw, fh); }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const sx = 540 + Math.sin(t * .8) * 40; const g = ctx.createLinearGradient(sx - 200, 0, sx + 200, 0); g.addColorStop(0, rgba(GOLD2, 0)); g.addColorStop(.5, rgba(GOLD2, .12)); g.addColorStop(1, rgba(GOLD2, 0)); ctx.fillStyle = g; ctx.fillRect(sx - 200, y - 60, 400, fh + 120); ctx.restore();
});
// 9 · «and do not be like those who forgot Allah, so He made them forget themselves» — hours of scrolling; the man fades to nothing
shot(34.03, 40.22, [1.0, 0, 0, 1.08, 0, 30], (t) => {
  ctx.fillStyle = vg(0, H, [[0, '#08090F'], [1, '#12141F']]); ctx.fillRect(-300, -300, W + 600, H + 600);
  // clock spinning through the hours
  const hr = (t - 34) * 2.2; circ(820, 940, 70, '#1E2030'); ctx.strokeStyle = rgba(ICE, .5); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(820, 940, 70, 0, 7); ctx.stroke(); ctx.lineCap = 'round'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(820, 940); ctx.lineTo(820 + Math.sin(hr) * 40, 940 - Math.cos(hr) * 40); ctx.stroke(); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(820, 940); ctx.lineTo(820 + Math.sin(hr * 12) * 58, 940 - Math.cos(hr * 12) * 58); ctx.stroke();
  ctx.fillStyle = '#2A2C40'; ctx.beginPath(); ctx.roundRect(200, 1240, 680, 150, 30); ctx.fill(); ctx.beginPath(); ctx.roundRect(170, 1340, 740, 160, 30); ctx.fill(); ctx.fillStyle = '#20222F'; ctx.fillRect(210, 1500, 30, 60); ctx.fillRect(840, 1500, 30, 60); street(t, 1560);
  const fade = eio(prog(t, 37.4, 40.0));
  ctx.save(); ctx.globalAlpha = 1 - fade * .92; const fg = youth(520, 1560, 520, { f: 1, hip: [470, 1350], lF: [1.45, -1.45], lB: [1.4, -1.4], lean: .12, head: .38, aF: [.9, 1.1], aB: [.85, 1.15], rim: 0, hold: PHONE(1) }); ctx.restore();
  glow(fg.AF[2] + 6, fg.AF[3] - 14, 260, '#A9C8FF', .4); glow(fg.Cx, fg.Cy, 160, '#A9C8FF', .25 * (1 - fade));
  for (let i = 0; i < 40 * fade; i++) { const q = ((t * .5 + h1(i)) % 1); circ(470 + (h1(i * 3) - .5) * 260 + q * 80, 1300 - h1(i * 5) * 300 - q * 300, 2.5, rgba(ICE, .5 * (1 - q) * fade)); }
});
// 10 · «those are the defiantly disobedient» — only the phone is left glowing on an empty seat
shot(40.22, 43.65, [1.0, 0, 0, 1.15, 0, 120], (t) => { ctx.fillStyle = vg(0, H, [[0, '#06070C'], [1, '#0E1018']]); ctx.fillRect(-300, -300, W + 600, H + 600);
  ctx.fillStyle = '#23252F'; ctx.beginPath(); ctx.roundRect(200, 1240, 680, 150, 30); ctx.fill(); ctx.beginPath(); ctx.roundRect(170, 1340, 740, 160, 30); ctx.fill(); street(t, 1560);
  ctx.save(); ctx.translate(560, 1330); ctx.rotate(-.1); ctx.fillStyle = '#15151C'; ctx.fillRect(-30, -12, 60, 22); ctx.fillStyle = rgba('#A9C8FF', .85 * (.7 + .3 * Math.sin(t * 2))); ctx.fillRect(-26, -9, 52, 16); ctx.restore(); glow(560, 1330, 220, '#A9C8FF', .35); });
// 11 · close — dawn over the rooftop; he turns toward the light
shot(43.65, END + 1, [1.0, 0, 0, 1.05, 0, 0], (t) => { const d = eio(prog(t, 43.7, 45.5)); roof(t, { dawn: d, moon: null, dim: d * .8 }); glow(540, 1300, 500, '#FFD08A', .4 * d); youth(540, 1700, 600, { f: 1, head: -.2, rimCol: '#FFD08A', flap: .04 * Math.sin(t * 3) }); });

/* ===================== words ===================== */
// [start, end, arabic, english, quran?, ref]
const SUBS = [
  [5.4, 7.45, 'فأرعِها *سمعَك*', 'lend it your full hearing —'],
  [7.6, 9.55, 'فإنّما هو *أمرٌ* تؤمَرُ به', 'for it is either a command you are given,'],
  [9.8, 12.3, 'أو *نهيٌ* تُنهى عنه', 'or something you are forbidden.'],
  [12.45, 17.95, 'يَا أَيُّهَا الَّذِينَ *آمَنُوا*', 'O you who have believed,', 1, 'الحشر: ١٨'],
  [18.05, 22.95, '*اتَّقُوا* *اللَّهَ*', 'fear Allah,', 1, 'الحشر: ١٨'],
  [23.08, 27.55, 'وَلْتَنظُرْ نَفْسٌ مَّا قَدَّمَتْ *لِغَدٍ*', 'and let every soul look to what it has put forth for tomorrow.', 1, 'الحشر: ١٨'],
  [27.68, 33.95, 'وَاتَّقُوا اللَّهَ إِنَّ اللَّهَ *خَبِيرٌ* بِمَا تَعْمَلُونَ', 'And fear Allah — Allah is fully aware of what you do.', 1, 'الحشر: ١٨'],
  [34.08, 40.15, 'وَلَا تَكُونُوا كَالَّذِينَ نَسُوا اللَّهَ *فَأَنسَاهُمْ* *أَنفُسَهُمْ*', 'And do not be like those who forgot Allah, so He made them forget themselves.', 1, 'الحشر: ١٩'],
  [40.28, 43.55, 'أُولَٰئِكَ هُمُ *الْفَاسِقُونَ*', 'Those are the defiantly disobedient.', 1, 'الحشر: ١٩'],
];
function words(t) {
  const s = SUBS.find(S => t >= S[0] - .05 && t < S[1] + .4); if (!s) return;
  const out = prog(t, s[1], s[1] + .35), Q = !!s[4], fs = Q ? 82 : 84, font = Q ? `700 ${fs}px Amiri` : `700 ${fs}px Ar2`;
  ctx.save(); ctx.textBaseline = 'middle'; ctx.direction = 'rtl'; ctx.font = font;
  const ws = s[2].split(' ').map(w => ({ s: w.replace(/\*/g, ''), hi: w.includes('*') })); ws.forEach(w => w.w = ctx.measureText(w.s).width);
  const sp = Q ? 26 : 24, tot = ws.reduce((a, w) => a + w.w, 0) + sp * (ws.length - 1);
  // wrap long verses into two balanced lines
  let lines = [ws]; if (tot > 940) { let acc = 0, cut = 0; for (let i = 0; i < ws.length; i++) { acc += ws[i].w + sp; if (acc > tot / 2) { cut = i + 1; break; } } lines = [ws.slice(0, cut), ws.slice(cut)]; }
  const LH = Q ? 118 : 100, y0 = 270 - (lines.length - 1) * LH / 2; let wi = 0;
  lines.forEach((ln, li) => { const lt = ln.reduce((a, w) => a + w.w, 0) + sp * (ln.length - 1), sc = Math.min(1, 960 / lt); let x = 540 + lt * sc / 2;
    ln.forEach(w => { const st = s[0] + wi * (Q ? .14 : .09); wi++; const k = eo(prog(t, st, st + .55)); if (k > 0) { ctx.save(); ctx.globalAlpha = k * (1 - out); const bl = (1 - k) * 10 + out * 8; if (bl > .3) ctx.filter = `blur(${bl.toFixed(1)}px)`;
      ctx.translate(x - w.w * sc / 2, y0 + li * LH + (1 - k) * 24 - out * 16); ctx.scale(sc, sc); ctx.textAlign = 'center'; ctx.shadowColor = rgba(NIGHT, .85); ctx.shadowBlur = 28; ctx.fillStyle = w.hi ? GOLD : CREAM; ctx.fillText(w.s, 0, 0); ctx.restore(); }
      x -= (w.w + sp) * sc; }); });
  ctx.restore();
  const yb = y0 + (lines.length - 1) * LH + (Q ? 96 : 90);
  const o = eo(prog(t, s[0] + .25, s[0] + .8)) * (1 - out); if (o > 0) { ctx.save(); ctx.globalAlpha = o; ctx.fillStyle = rgba(GOLD, .75); const L = 120 * o; ctx.fillRect(540 - 22 - L, yb - 1, L, 2); ctx.fillRect(540 + 22, yb - 1, L, 2); ctx.translate(540, yb); ctx.rotate(Math.PI / 4); ctx.fillRect(-7, -7, 14, 14); ctx.restore(); }
  const e = eo(prog(t, s[0] + .35, s[0] + .9)) * (1 - out); if (e > 0) { ctx.save(); ctx.globalAlpha = e; ctx.font = 'italic 500 52px En'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'ltr';
    const w = ctx.measureText(s[3]).width; let L2 = [s[3]]; if (w > 960) { const p = s[3].split(' '); let a = '', i = 0; while (i < p.length && ctx.measureText(a + p[i]).width < w / 2) a += p[i++] + ' '; L2 = [a.trim(), p.slice(i).join(' ')]; }
    ctx.fillStyle = rgba(CREAM, .9); ctx.shadowColor = rgba(NIGHT, .85); ctx.shadowBlur = 18; L2.forEach((l, i) => ctx.fillText(l, 540, yb + 72 + i * 62 + (1 - e) * 12));
    if (s[5]) { ctx.shadowBlur = 0; ctx.font = '600 32px Ar2'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(GOLD, .85); ctx.fillText('[ ' + s[5] + ' ]', 540, yb + 72 + L2.length * 62 + 6); } ctx.restore(); }
}
function verse(t) { // the hook calls + the closing card
  ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'rtl';
  if (t < 5.45) { const o = 1 - prog(t, 5.15, 5.45);
    const a = eo(prog(t, .1, .5)) * o * (1 - prog(t, 3.35, 3.55)); ctx.globalAlpha = a; ctx.font = '700 76px Ar2'; ctx.fillStyle = CREAM; ctx.shadowColor = rgba(NIGHT, .85); ctx.shadowBlur = 24; ctx.fillText('إذا سمعتَ', 540, 240);
    const c1 = prog(t, 1.24, 1.5), c1o = 1 - prog(t, 3.3, 3.5); if (c1 > 0 && c1o > 0) { ctx.save(); ctx.globalAlpha = Math.min(1, c1 * 2) * c1o * o; ctx.translate(540, 410); const s = lerp(1.4, 1, eo(c1)); ctx.scale(s, s); ctx.font = '700 118px Amiri'; ctx.fillStyle = GOLD2; ctx.shadowColor = rgba(GOLD, .9); ctx.shadowBlur = 50; ctx.fillText('﴿ يَا أَيُّهَا الَّذِينَ آمَنُوا ﴾', 0, 0); ctx.restore(); }
    const c2 = prog(t, 3.5, 3.75); if (c2 > 0) { ctx.save(); ctx.globalAlpha = Math.min(1, c2 * 2) * o; ctx.translate(540, 410); const s = lerp(1.4, 1, eo(c2)); ctx.scale(s, s); ctx.font = '700 70px Ar2'; ctx.fillStyle = CREAM; ctx.fillText('أو', 0, -170); ctx.font = '700 118px Amiri'; ctx.fillStyle = GOLD2; ctx.shadowColor = rgba(GOLD, .9); ctx.shadowBlur = 50; ctx.fillText('﴿ يَا أَيُّهَا النَّاسُ ﴾', 0, 0); ctx.restore(); }
    const e = eo(prog(t, 1.6, 2.1)) * o; ctx.globalAlpha = e; ctx.shadowBlur = 16; ctx.font = 'italic 500 52px En'; ctx.direction = 'ltr'; ctx.fillStyle = rgba(CREAM, .9); ctx.fillText(t < 3.45 ? 'When you hear: “O you who have believed”' : 'or: “O mankind”', 540, 560); }
  const c = eo(prog(t, 43.9, 44.6)) * (1 - prog(t, END - .6, END)); if (c > 0) { ctx.globalAlpha = c; ctx.direction = 'rtl'; ctx.shadowColor = rgba(NIGHT, .8); ctx.shadowBlur = 24;
    ctx.font = '600 36px Ar2'; ctx.fillStyle = rgba(GOLD, .9); ctx.fillText('— عن ابن مسعود رضي الله عنه —', 540, 210);
    ctx.font = '700 70px Ar2'; ctx.fillStyle = CREAM; ctx.fillText('إذا سمعتَ ﴿يَا أَيُّهَا الَّذِينَ آمَنُوا﴾', 540, 320); ctx.fillStyle = GOLD2; ctx.fillText('فأرعِها سمعَك', 540, 420);
    ctx.shadowBlur = 0; ctx.fillStyle = rgba(GOLD, .75); ctx.fillRect(398, 499, 120, 2); ctx.fillRect(562, 499, 120, 2); ctx.save(); ctx.translate(540, 500); ctx.rotate(Math.PI / 4); ctx.fillRect(-7, -7, 14, 14); ctx.restore();
    ctx.font = 'italic 500 50px En'; ctx.direction = 'ltr'; ctx.fillStyle = rgba(CREAM, .9); ctx.fillText('Lend it your hearing — it is a command', 540, 580); ctx.fillText('you are given, or something you are forbidden.', 540, 642);
    ctx.font = '600 32px Ar2'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(GOLD, .85); ctx.fillText('الآيتان: سورة الحشر ١٨–١٩', 540, 730); }
  ctx.restore();
}
SHOTS.forEach(S => S.cut = [1.24].includes(S.s));
