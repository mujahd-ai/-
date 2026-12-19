/* مليار حسنة في ٣٠ ثانية — same house style as «١٣ شيئًا»: our hero, our five colours, bottom subtitles, a hook up top. */
const sh = (s, e, cam, tin, draw) => shot(s, e, cam, tin, (t, p, lt) => { ctx.save(); ctx.translate(0, -200); draw(t, p, lt); ctx.restore(); });
const GOLD2 = mix(GOLD, IV, .45);
const AR = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);

/* ---------- the balance ---------- */
// (x, y) = foot of the post. tilt > 0 → right pan heavier. pile = gold in the right pan (0..1+)
function balance2(x, y, s, tilt, pile, t, glowA = 0) {
  const top = y - 520 * s, arm = 300 * s, a = tilt * .32;
  glow(x, top, 500 * s, GOLD, .25 + .5 * glowA);
  // base and post
  P([[x - 120 * s, y], [x + 120 * s, y], [x + 70 * s, y - 40 * s], [x - 70 * s, y - 40 * s]], mix(BR, CH, .2));
  const pg = ctx.createLinearGradient(x - 16 * s, 0, x + 16 * s, 0); pg.addColorStop(0, mix(GOLD, BR, .5)); pg.addColorStop(.5, GOLD); pg.addColorStop(1, mix(GOLD, BR, .4)); ctx.fillStyle = pg; ctx.fillRect(x - 14 * s, top, 28 * s, 480 * s);
  circ(x, top - 10 * s, 26 * s, GOLD); circ(x, top - 10 * s, 12 * s, mix(GOLD, CH, .3));
  P([[x - 18 * s, top - 30 * s], [x + 18 * s, top - 30 * s], [x, top - 80 * s]], GOLD);
  // beam
  const ex = Math.cos(a) * arm, ey = Math.sin(a) * arm;
  ctx.strokeStyle = GOLD; ctx.lineWidth = 14 * s; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x - ex, top - ey); ctx.lineTo(x + ex, top + ey); ctx.stroke();
  // pans on chains
  [[-1, x - ex, top - ey, 0], [1, x + ex, top + ey, pile]].forEach(([d, px, py, fill]) => {
    const drop = 230 * s, cy = py + drop;
    ctx.strokeStyle = rgba(GOLD, .8); ctx.lineWidth = 2.5 * s; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px - 95 * s, cy); ctx.moveTo(px, py); ctx.lineTo(px + 95 * s, cy); ctx.moveTo(px, py); ctx.lineTo(px, cy); ctx.stroke();
    if (d < 0) { ctx.fillStyle = mix(CH, BR, .35); ctx.fillRect(px - 34 * s, cy - 46 * s, 68 * s, 46 * s); ctx.fillStyle = mix(CH, BR, .2); ctx.fillRect(px - 22 * s, cy - 60 * s, 44 * s, 14 * s); }
    if (fill > 0) { const hgt = Math.min(1.6, fill) * 110 * s; glow(px, cy - hgt * .5, 160 * s + 120 * s * fill, GOLD, .5); ctx.fillStyle = vgrad(cy - hgt, cy, [[0, IV], [.3, GOLD], [1, mix(GOLD, BR, .4)]]);
      ctx.beginPath(); ctx.moveTo(px - 110 * s, cy); ctx.quadraticCurveTo(px - 70 * s, cy - hgt * .9, px, cy - hgt); ctx.quadraticCurveTo(px + 70 * s, cy - hgt * .9, px + 110 * s, cy); ctx.fill();
      for (let i = 0; i < 14; i++) circ(px + (h1(i) - .5) * 170 * s, cy - h1(i + 3) * hgt * .8, 3 * s, rgba(IV, .6 + .4 * Math.sin(t * 5 + i))); }
    ctx.beginPath(); ctx.ellipse(px, cy, 120 * s, 26 * s, 0, 0, Math.PI); ctx.fillStyle = mix(GOLD, BR, .25); ctx.fill(); ctx.beginPath(); ctx.ellipse(px, cy, 120 * s, 12 * s, 0, 0, 7); ctx.strokeStyle = GOLD; ctx.lineWidth = 3 * s; ctx.stroke();
  });
  return [x + ex, top + ey + 230 * s];
}
const misbaha = (hx, hy, t, adv = 0) => { for (let i = 0; i < 11; i++) { const a = i / 11 * Math.PI * 2 + adv; circ(hx + 8 + Math.cos(a) * 14, hy + 24 + Math.sin(a) * 20, 4.5, i === 0 ? IV : GOLD); } };

/* ===================== shots ===================== */
// 0 · HOOK — "a billion good deeds… in thirty seconds": the counter races, gold pours into the scale
const HK = [[.24, 'مليار'], [.85, 'حسنة']];
shot(0, 3.5, [0, 0, 1.0, 0, 0, 1.0], 'cut', (t) => {
  CAM.z = 1.3 - .3 * eo(prog(t, 0, 1.2)) + .05 * Math.exp(-Math.max(0, t - 1.94) * 7); CAM.y = 60;
  layer(.2, () => { sky(NIGHT); stars(t, .9, 1000); });
  layer(1, () => { ctx.save(); ctx.translate(0, -120); glow(540, 1150, 800, GOLD, .35 + .3 * prog(t, 1.9, 3.2)); lightRays(540, 860, 20, 900, GOLD, .12 + .1 * prog(t, 1.9, 3.2), t, Math.PI * 2, 0);
    floor(1500, mix(BR, CH, .6)); const pile = eo(prog(t, .3, 3.3)) * 1.4, [px, py] = balance2(600, 1500, 1.05, Math.min(1, pile), pile, t, prog(t, 1.9, 3.3));
    for (let i = 0; i < 40; i++) { const age = ((t * 1.3 + h1(i)) % 1); if (t < .3) break; circ(px + (h1(i + 2) - .5) * 160, lerp(-100, py - 80, age), 3 + h1(i) * 3, rgba(GOLD2, .9 * (1 - age * .3))); }
    hero(250, 1500, 380, { f: 1, look: -.3, aF: [.6, .9], hold: (hx, hy) => misbaha(hx, hy, t, t * 2) }); ctx.restore(); });
});
// 1 · "these aren't my words — they're the Prophet's ﷺ" — he lifts his hand away; an open book lights the room
sh(3.5, 7.6, [0, 0, 1.0, 20, -30, 1.1], 'fade', (t) => {
  const lit = eo(prog(t, 5.1, 6.2));
  layer(.3, () => { wall(); win(620, 560, 320, 400, [[0, mix(CH, G, .3)], [1, mix(G, CH, .2)]], () => { stars(t, .8, 1200); moon(820, 650, 24, .9); }, t); });
  layer(1, () => { floor(1320); P([[140, 1600], [940, 1600], [880, 1470], [200, 1470]], mix(G, CH, .15), rgba(GOLD, .5), 3);
    // reading stand (rahl) with an open book
    ctx.fillStyle = mix(BR, CH, .2); P([[600, 1400], [700, 1300], [800, 1400], [770, 1400], [700, 1330], [630, 1400]], mix(BR, CH, .2));
    ctx.save(); ctx.translate(700, 1290); glow(0, -20, 380, GOLD, .25 + .55 * lit); ctx.fillStyle = IV; ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(-60, -30, -120, -10); ctx.lineTo(-120, 20); ctx.quadraticCurveTo(-60, 0, 0, 30); ctx.quadraticCurveTo(60, 0, 120, 20); ctx.lineTo(120, -10); ctx.quadraticCurveTo(60, -30, 0, 0); ctx.fill();
    for (let i = 0; i < 4; i++) { ctx.fillStyle = rgba(GOLD, .7); ctx.fillRect(-100, -6 + i * 7, 80, 2); ctx.fillRect(20, -6 + i * 7, 80, 2); } ctx.restore();
    if (lit > 0) lightRays(700, 1280, 14, 500, GOLD, .14 * lit, t, Math.PI * .9, -Math.PI / 2);
    hero(380, 1560, 440, { f: 1, pose: 'kneel', aF: [lerp(.9, 1.4, prog(t, 3.7, 4.4)) - .7 * prog(t, 5.0, 5.6), lerp(1.6, .2, prog(t, 5.0, 5.6))], aB: [.5, .9], look: lerp(0, .2, lit) }); });
  layer(1.3, () => motes(t, 25, GOLD, .35, [-200, 300, W + 400, 1500], 4, 2, 10));
});
// 2 · "if someone watched this because of you — mountains of good deeds"
sh(7.6, 12.4, [0, 0, 1.0, 0, 40, 1.08], 'fade', (t) => {
  const send = prog(t, 8.2, 9.6), mtn = eo(prog(t, 10.3, 11.6));
  layer(.15, () => { sky(NIGHT); stars(t, .8, 900); });
  layer(.35, () => { [[0, 1.0, mix(GOLD, BR, .35)], [1, .8, mix(GOLD, BR, .15)], [2, .6, GOLD]].forEach(([i, s, c]) => { const base = 1300 + 600 * (1 - mtn) + i * 30; ctx.fillStyle = vgrad(base - 700 * s, base, [[0, mix(c, IV, .4)], [1, mix(c, BR, .3)]]); ctx.beginPath(); ctx.moveTo(-100, base + 400);
      for (let x = -100; x <= W + 100; x += 30) ctx.lineTo(x, base - (650 * s) * Math.max(0, .55 + .45 * Math.sin(x * .006 + i * 2) - .25 * Math.sin(x * .017 + i))); ctx.lineTo(W + 100, base + 400); ctx.fill(); glow(540, base - 500 * s, 700, GOLD, .25 * mtn); }); });
  layer(1, () => { floor(1460, mix(BR, CH, .55)); ctx.fillStyle = mix(BR, CH, .35); ctx.fillRect(330, 1350, 420, 22); ctx.fillRect(345, 1370, 14, 100); ctx.fillRect(720, 1370, 14, 100);
    const phone = (hx, hy, on) => { ctx.fillStyle = CH; ctx.fillRect(hx - 2, hy - 46, 34, 58); ctx.fillStyle = rgba(GOLD, .3 + .6 * on); ctx.fillRect(hx + 2, hy - 42, 26, 50); glow(hx + 15, hy - 18, 70, GOLD, .4 * on); };
    hero(330, 1560, 430, { f: 1, aF: [1.2, .7], hold: (hx, hy) => phone(hx, hy, 1) });
    person(780, 1560, 410, { robe: mix(BR, IV, .35), turban: IV, rim: 1, rimCol: WARM, arms: 'lamp' }); const fx = 780 + 410 * .19 * 1.25, fy = 1560 - 410 * .5; phone(fx - 14, fy, prog(t, 9.5, 9.9));
    for (let i = 0; i < 10; i++) { const k = prog(send, i / 14, i / 14 + .3); if (k <= 0 || k >= 1) continue; const x = lerp(500, fx, eo(k)), y = lerp(1300, fy - 18, eo(k)) - Math.sin(k * Math.PI) * 120; glow(x, y, 30, GOLD, .9); circ(x, y, 4, IV); }
    // the reward rising from it
    for (let i = 0; i < 30; i++) { const k = prog(t, 10.3 + h1(i) * .8, 11.8 + h1(i) * .8); if (k <= 0) continue; circ(330 + (h1(i + 1) - .5) * 500, 1300 - k * 700, 3 + h1(i) * 3, rgba(GOLD2, 1 - k)); } });
});
// 3 · "until the Final Hour — even after you die": days race over a lantern road; his lantern never goes out
sh(12.4, 15.7, [0, 0, 1.05, 0, 0, 1.0], 'fade', (t) => {
  const cyc = (t - 12.4) / .55, dl = .5 + .5 * Math.sin(cyc * Math.PI * 2 - Math.PI / 2), alone = eo(prog(t, 14.2, 14.8));
  layer(.1, () => { sky([[0, mix(mix(CH, G, .2), mix(G, IV, .35), dl)], [.6, mix(mix(G, CH, .4), mix(GOLD, IV, .3), dl)], [1, mix(mix(G, BR, .25), mix(GOLD, IV, .6), dl)]]); stars(t, 1 - dl, 1000);
    const a = cyc * Math.PI * 2; circ(540 + Math.cos(a - Math.PI / 2) * 420, 1100 + Math.sin(a - Math.PI / 2) * 600, 50, rgba(IV, .9)); });
  layer(.5, () => { ctx.fillStyle = mix(G, CH, .5); ctx.beginPath(); ctx.moveTo(-100, 1200); for (let x = -100; x <= W + 100; x += 30) ctx.lineTo(x, 1120 - 70 * Math.sin(x * .007 + 2)); ctx.lineTo(W + 100, 1200); ctx.lineTo(W + 100, 2200); ctx.lineTo(-100, 2200); ctx.fill(); });
  layer(1, () => { ctx.fillStyle = mix(BR, CH, .5); ctx.fillRect(-200, 1180, W + 400, 900); ctx.fillStyle = mix(BR, GOLD, .25); ctx.beginPath(); ctx.moveTo(510, 1190); ctx.lineTo(570, 1190); ctx.lineTo(980, H + 100); ctx.lineTo(100, H + 100); ctx.fill();
    for (let i = 0; i < 7; i++) { const k = i / 6, y = lerp(1820, 1210, Math.pow(k, .6)), sp = lerp(440, 40, Math.pow(k, .6)); lantern(540 - sp, y, lerp(1, .25, k), t, .3 + .7 * (1 - dl)); lantern(540 + sp, y, lerp(1, .25, k), t, .3 + .7 * (1 - dl)); }
    // he walks away down the road; his own lantern stays, burning
    const hx = lerp(560, 560, alone), hy = lerp(1600, 1250, alone), hh = lerp(400, 140, alone);
    ctx.save(); ctx.globalAlpha = 1 - alone; hero(hx, hy, hh, { f: 1, pose: alone > .02 ? 'walk' : 'stand', ph: t * 5, rim: 0 }); ctx.restore();
    lantern(470, 1600, 1.4, t); glow(470, 1600, 260, GOLD, .4 + .2 * alone); });
});
// 4 · "whoever guides to good is like the one who does it" — he points a traveller down the lit road
sh(15.7, 18.5, [0, 0, 1.0, 0, -40, 1.08], 'fade', (t) => {
  const go = prog(t, 16.6, 18.5);
  layer(.2, () => { sky(NIGHT); stars(t, .9, 1000); moon(260, 420, 34, .9); });
  layer(.5, () => { mosque(540, 1150, .7, .8); });
  layer(1, () => { ctx.fillStyle = mix(BR, CH, .55); ctx.fillRect(-200, 1150, W + 400, 900); ctx.fillStyle = mix(BR, GOLD, .25); ctx.beginPath(); ctx.moveTo(500, 1160); ctx.lineTo(580, 1160); ctx.lineTo(1000, H + 100); ctx.lineTo(80, H + 100); ctx.fill();
    for (let i = 0; i < 6; i++) { const k = i / 5, y = lerp(1820, 1190, Math.pow(k, .6)), sp = lerp(460, 60, Math.pow(k, .6)); lantern(540 - sp, y, lerp(1, .25, k), t); lantern(540 + sp, y, lerp(1, .25, k), t); }
    const ty = lerp(1600, 1360, eo(go)), th = lerp(380, 250, eo(go)); person(lerp(620, 560, go), ty, th, { robe: mix(BR, IV, .35), turban: IV, walk: go > 0 ? t * 5 : null, rim: 1, rimCol: WARM });
    hero(300, 1640, 440, { f: 1, aF: [1.9, .1], look: -.1 }); });
});
// 5 · "the Prophet ﷺ said:" — a lamp-lit circle in the mosque; light only
sh(18.5, 22.05, [0, 30, 1.0, 0, -30, 1.1], 'fade', (t) => {
  layer(.3, () => { wall(mix(G, CH, .3), mix(G, CH, .7), 1350); for (let i = 0; i < 4; i++) { const x = 140 + i * 270; ctx.fillStyle = mix(G, CH, .55); ctx.beginPath(); ctx.moveTo(x - 90, 1350); ctx.lineTo(x - 90, 700); ctx.quadraticCurveTo(x, 560, x + 90, 700); ctx.lineTo(x + 90, 1350); ctx.fill(); ctx.strokeStyle = rgba(GOLD, .25); ctx.lineWidth = 3; ctx.stroke(); }
    lightRays(540, 300, 12, 1300, GOLD, .1, t, .8, Math.PI / 2); glow(540, 500, 600, GOLD, .3); });
  layer(1, () => { floor(1350, mix(G, CH, .4)); for (let i = 0; i < 5; i++) lantern(160 + i * 190, 520 + (i % 2) * 40, .7, t);
    P([[220, 1600], [860, 1600], [800, 1480], [280, 1480]], mix(BR, CH, .2), rgba(GOLD, .5), 3);
    hero(430, 1590, 430, { f: 1, pose: 'kneel', aF: [.6, .9], aB: [.5, .9], look: -.2, hold: (hx, hy) => misbaha(hx, hy, t) }); });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1500], 4, 4, 10));
});
// 6 · the dhikr, three rounds on one balance — every phrase adds its own weight
const RND = [
  { s: 23.9, p: [23.9, 26.18, 27.68, 29.14, 30.74] },
  { s: 34.46, p: [34.46, 36.76, 38.28, 39.86, 41.48] },
  { s: 45.78, p: [45.78, 48.1, 49.68, 51.24, 52.92] },
];
const CALL = [[22.05, 23.85, 'يلا قول معايا'], [32.7, 34.4, 'يلا كمان مرة'], [43.4, 45.7, 'يلا آخر مرة']];
function dhikrState(t) { let r = -1, ph = -1; RND.forEach((R, i) => { if (t >= R.s - .05) r = i; }); if (r >= 0) RND[r].p.forEach((s, j) => { if (t >= s - .05) ph = j; }); return [r, ph]; }
const PHASE_CAM = [[0, 0, 1.0], [0, -40, 1.08], [0, 0, 1.03], [-40, 0, 1.1], [0, -30, 1.06]]; // wide, sky, warm, weight, ink
shot(22.05, 54.6, [0, 0, 1, 0, 0, 1], 'flash', (t) => {
  const [r, ph] = dhikrState(t), inCall = CALL.find(c => t >= c[0] && t < c[1]);
  // camera: settle on each phrase's framing
  let target = inCall || r < 0 ? [0, 0, 1.04] : PHASE_CAM[ph]; const since = r >= 0 && ph >= 0 ? t - RND[r].p[ph] : 1;
  CAM.x = target[0] * eo(clamp(since / .8)); CAM.y = target[1] * eo(clamp(since / .8)); CAM.z = lerp(1, target[2], eo(clamp(since / .8)));
  if (inCall) { CAM.x = 0; CAM.y = 0; CAM.z = 1.04 + .04 * prog(t, inCall[0], inCall[1]); }
  // accumulated weight: each completed phrase adds
  let total = 0; RND.forEach((R, i) => R.p.forEach((s, j) => { total += prog(t, s, s + .8) * (j === 3 ? .3 : .12); }));
  const tilt = Math.min(1, total * 1.1), stars2 = RND.reduce((a, R) => a + prog(t, R.p[1], R.p[1] + 1.2), 0), ink = RND.reduce((a, R) => a + prog(t, R.p[4], R.p[4] + 1.8), 0), warm = RND.reduce((a, R) => a + Math.exp(-Math.max(0, t - R.p[2]) * .6) * (t >= R.p[2] ? 1 : 0), 0);
  layer(.15, () => { sky([[0, mix(CH, G, .2)], [.6, mix(G, CH, .3)], [1, mix(mix(G, BR, .3), GOLD, .15 * Math.min(2, warm))]]); stars(t, .6, 1000);
    // "as many as His creation": the sky fills with countless lights
    const n = Math.round(stars2 * 220); for (let i = 0; i < n; i++) { const x = h1(i * 1.7) * W, y = h1(i * 2.9) * 1200 - 100; circ(x, y, 1 + h1(i) * 2, rgba(i % 5 ? IV : GOLD2, .5 + .5 * Math.sin(t * 3 + i))); }
    // "the ink of His words": gold lines unfurling without end
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let L = 0; L < Math.ceil(ink * 3); L++) { const k = clamp(ink * 3 - L); ctx.strokeStyle = rgba(GOLD, .35); ctx.lineWidth = 2.5; ctx.beginPath();
      for (let x = -50; x <= -50 + 1200 * k; x += 12) ctx.lineTo(x, 200 + L * 120 + Math.sin(x * .012 + L * 1.7 + t * .8) * 40 + Math.sin(x * .031 + L) * 14); ctx.stroke(); } ctx.restore(); });
  layer(1, () => { ctx.save(); ctx.translate(0, -250); glow(540, 1100, 800, GOLD, .15 + .25 * Math.min(1.5, warm));
    floor(1560, mix(BR, CH, .55)); const pile = Math.min(1.6, total * 1.2), [px, py] = balance2(580, 1560, 1.1, tilt, pile, t, Math.min(1, warm));
    // "as heavy as His Throne": a great gold weight descends into the pan
    RND.forEach((R) => { const k = prog(t, R.p[3], R.p[3] + .7); if (k > 0 && k < 1) { const y = lerp(-200, py - 60, eio(k)); ctx.fillStyle = GOLD; P([[px - 60, y], [px + 60, y], [px + 80, y + 90], [px - 80, y + 90]], GOLD, mix(GOLD, BR, .4), 4); glow(px, y + 40, 200, GOLD, .6); } });
    // each phrase drops a stream of light into the pan
    RND.forEach(R => R.p.forEach((s, j) => { if (j === 3) return; for (let i = 0; i < 16; i++) { const k = prog(t, s + i * .03, s + .7 + i * .03); if (k <= 0 || k >= 1) continue; circ(px + (h1(i + j * 20) - .5) * 160, lerp(200, py - 60, k * k), 4, rgba(GOLD2, 1 - k * .3)); } }));
    const adv = (r >= 0 ? r * 5 + Math.max(0, ph) : 0) * .57; hero(220, 1560, 420, { f: 1, pose: 'kneel', aF: [.6, .9], aB: [.4, .9], look: -.15, hold: (hx, hy) => misbaha(hx, hy, t, adv) }); ctx.restore(); });
  SHAKES.length = SHAKES.length; // (shake on the throne weight is added below)
  layer(1.3, () => motes(t, 35, GOLD, .45, [-200, 300, W + 400, 1500], 4, 6, 10));
});
RND.forEach(R => SHAKES.push([R.p[3] + .7, .45]));
// 7 · "imagine someone learned this — or said it — because of you": the light passes on, window to window
sh(54.6, 59.75, [0, 0, 1.0, 0, -40, 1.1], 'fade', (t) => {
  const pass = prog(t, 55.3, 59.3);
  layer(.15, () => { sky(NIGHT); stars(t, .8, 900); moon(830, 380, 30, .9); });
  layer(1, () => { ctx.fillStyle = mix(G, CH, .55); const B = [[40, 700, 300, 900], [380, 560, 320, 1040], [740, 760, 300, 840]]; B.forEach(([x, y, w, h]) => ctx.fillRect(x, y, w, h));
    const WIN = []; B.forEach(([x, y, w, h], b) => { for (let r = 0; r < 7; r++) for (let c = 0; c < 3; c++) WIN.push([x + 30 + c * (w - 60) / 3 + 10, y + 40 + r * 120, b * 100 + r * 3 + c]); });
    WIN.sort((a, b) => h1(a[2]) - h1(b[2])); WIN.forEach(([x, y], i) => { const on = prog(pass, i / WIN.length * .9, i / WIN.length * .9 + .06); ctx.fillStyle = on > 0 ? mix(mix(G, CH, .3), WARM, on) : mix(G, CH, .3); ctx.fillRect(x, y, 60, 76); if (on > 0) glow(x + 30, y + 38, 90, GOLD, .45 * on); });
    // a thread of light jumping between the lit windows
    for (let i = 1; i < WIN.length; i++) { const k = prog(pass, i / WIN.length * .9 - .05, i / WIN.length * .9); if (k <= 0 || k >= 1) continue; const [x0, y0] = WIN[i - 1], [x1, y1] = WIN[i]; const x = lerp(x0, x1, k) + 30, y = lerp(y0, y1, k) + 38 - Math.sin(k * Math.PI) * 80; glow(x, y, 40, GOLD, 1); circ(x, y, 5, IV); }
    floor(1600, mix(BR, CH, .6)); hero(540, 1720, 300, { f: 1, look: -.4, aF: [1.2, .6], hold: (hx, hy) => { ctx.fillStyle = CH; ctx.fillRect(hx - 2, hy - 40, 30, 52); ctx.fillStyle = GOLD; ctx.fillRect(hx + 2, hy - 36, 22, 44); } }); });
});
// 8 · "you'd keep earning every single day, until the Final Hour" — days pass; a drop of light lands in his scale each day
sh(59.75, 63.7, [0, 0, 1.0, 0, 30, 1.1], 'fade', (t) => {
  const cyc = (t - 59.75) / .7, dl = .5 + .5 * Math.sin(cyc * Math.PI * 2 - Math.PI / 2), days = Math.floor(cyc) + 1;
  layer(.1, () => { sky([[0, mix(mix(CH, G, .2), mix(G, IV, .35), dl)], [1, mix(mix(G, BR, .25), mix(GOLD, IV, .55), dl)]]); stars(t, 1 - dl, 1000); const a = cyc * Math.PI * 2; circ(540 + Math.cos(a - Math.PI / 2) * 420, 1150 + Math.sin(a - Math.PI / 2) * 650, 50, rgba(IV, .9)); });
  layer(.5, () => skyline(1300, mix(G, CH, .5), 29, .6 * (1 - dl)));
  layer(1, () => { floor(1500, mix(BR, CH, .5)); const [px, py] = balance2(600, 1560, .95, 1, .4 + days * .12, t, .5);
    for (let d = 0; d < days; d++) { const k = prog(t, 59.75 + d * .7 + .2, 59.75 + d * .7 + .7); if (k > 0 && k < 1) { const y = lerp(-100, py - 60, k * k); glow(px, y, 50, GOLD, 1); circ(px, y, 7, IV); } }
    hero(240, 1560, 400, { f: 1, look: -.3 });
    ctx.save(); ctx.translate(0, 200); ctx.font = '700 64px PlexAr'; ctx.textAlign = 'center'; ctx.font = '700 40px PlexAr'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(GOLD, .85); ctx.fillText('اليوم ' + AR(days), 540, 300); ctx.restore(); });
});
// 9 · the card — "three times", the hadith in full
sh(63.7, 69.75, [0, 0, 1.0, 0, 0, 1.04], 'fade', (t) => {
  layer(.2, () => { sky([[0, mix(CH, G, .3)], [1, mix(G, CH, .5)]]); stars(t, .5, 1000); lattice2(t); });
  layer(1, () => { floor(1700, mix(BR, CH, .6)); hero(540, 1820, 300, { f: 1, pose: 'kneel', aF: [.6, .9], aB: [.4, .9], hold: (hx, hy) => misbaha(hx, hy, t, t) }); });
});
function lattice2(t) { ctx.strokeStyle = rgba(GOLD, .06); ctx.lineWidth = 1.5; const s = 160; for (let y = -s; y < H + s; y += s) for (let x = -s; x < W + s; x += s) { ctx.beginPath(); for (let j = 0; j < 8; j++) { const a = j / 8 * Math.PI * 2 + Math.PI / 8, r = j % 2 ? s * .25 : s * .45; const px = x + Math.cos(a) * r, py = y + Math.sin(a) * r; j ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.closePath(); ctx.stroke(); } }

/* ===================== bottom subtitles ===================== */
const D1 = ['سُبْحَانَ اللَّهِ *وَبِحَمْدِهِ*', 'Glory be to Allah, and praise be to Him —'], D2 = ['عَدَدَ *خَلْقِهِ*', 'as many as His creation,'], D3 = ['وَرِضَا *نَفْسِهِ*', 'as much as pleases Him,'], D4 = ['وَزِنَةَ *عَرْشِهِ*', 'as heavy as His Throne,'], D5 = ['وَمِدَادَ *كَلِمَاتِهِ*', 'as endless as the ink of His words.'];
SUBS.push(
  [3.66, 4.95, 'ده مش *كلامي*..', 'These aren’t my words —', [3.9]],
  [5.1, 7.4, 'ده كلام *النبي* ﷺ', 'they are the words of the Prophet ﷺ.', [5.5]],
  [7.8, 10.0, 'والله لو حدّ شاف الفيديو ده *بسببك*', 'By Allah, if someone watches this because of you,', [9.2]],
  [10.24, 12.3, 'لتاخد *جبال* من الحسنات', 'you’ll earn mountains of good deeds —', [10.6]],
  [12.6, 14.0, 'لحدّ ما تقوم *الساعة*', 'until the Final Hour,', [13.2]],
  [14.22, 15.6, 'حتى بعد ما *تموت*', 'even after you die.', [14.8]],
  [15.82, 18.3, 'الدالّ على الخير *كفاعله*', '“Whoever guides to good is like the one who does it.”', [17.2]],
  [18.66, 21.8, 'قال النبي ﷺ: من قالها *ثلاثًا*..', 'The Prophet ﷺ taught words to say three times:', [20.6]],
  [22.18, 23.75, 'يلا قول *معايا*', 'Come on — say it with me:', [22.5]],
);
RND.forEach(R => { const p = R.p, ends = [p[1] - .1, p[2] - .08, p[3] - .08, p[4] - .08, p[4] + 1.6]; [D1, D2, D3, D4, D5].forEach((d, j) => SUBS.push([p[j], ends[j], d[0], d[1], [p[j] + .35], true])); });
SUBS.push([32.82, 34.3, 'يلا *كمان* مرة', 'Once more —', [33.1]], [43.52, 45.6, 'يلا *آخر* مرة', 'One last time —', [43.9]],
  [55.1, 57.3, 'تخيّل بقى حدّ عرف *المعلومة* دي', 'Now imagine someone learned this', [56.4]],
  [57.35, 59.6, 'أو قال الكلام ده *بسببك*', 'or said these words because of you —', [58.6]],
  [59.84, 62.2, 'والله لتفضل تاخد *حسنات* كل يوم', 'by Allah, you’d keep earning, every single day,', [60.9]],
  [62.42, 63.65, 'لحدّ ما تقوم *الساعة*', 'until the Final Hour.', [62.9]]);
SUBS.sort((a, b) => a[0] - b[0]);

/* ===================== top layer: hook, round dots, the "say it" calls, the final card ===================== */
window.overlay = t => {
  ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  if (t < 3.5) { // hook
    ctx.fillStyle = vgrad(0, 900, [[0, rgba(CH, .75)], [1, rgba(CH, 0)]]); ctx.fillRect(0, 0, W, 900); ctx.direction = 'rtl';
    HK.forEach(([at, w], i) => { const k = prog(t, at, at + .16); if (k <= 0) return; const sc = lerp(1.9, 1, eo(k)); ctx.save(); ctx.globalAlpha = Math.min(1, k * 2); ctx.translate(i ? 380 : 700, 300); ctx.scale(sc, sc); ctx.font = '700 150px Amiri'; ctx.fillStyle = i ? IV : GOLD; if (!i) { ctx.shadowColor = rgba(GOLD, .8); ctx.shadowBlur = 40; } ctx.fillText(w, 0, 0); ctx.restore(); });
    // racing counter to a billion
    const c = Math.floor(1e9 * Math.pow(eo(prog(t, .3, 3.2)), 3)); if (t > .3) { ctx.direction = 'ltr'; ctx.font = '700 76px PlexAr'; ctx.fillStyle = GOLD2; ctx.shadowColor = rgba(GOLD, .6); ctx.shadowBlur = 20; ctx.fillText('+' + AR(c.toLocaleString('en-US')).replace(/,/g, '٬'), 540, 450); ctx.shadowBlur = 0; }
    const d = prog(t, 1.94, 2.1); if (d > 0) { ctx.save(); ctx.translate(540, 575); ctx.scale(lerp(1.6, 1, eo(d)), lerp(1.6, 1, eo(d))); ctx.globalAlpha = d; ctx.direction = 'rtl'; ctx.font = '700 66px PlexAr'; const tw = ctx.measureText('في ٣٠ ثانية').width + 64; ctx.fillStyle = GOLD; ctx.fillRect(-tw / 2, -64, tw, 90); ctx.fillStyle = CH; ctx.fillText('في ٣٠ ثانية', 0, 0); ctx.restore();
      // a thirty-second ring
      ctx.strokeStyle = rgba(IV, .25); ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(540, 720, 50, 0, 7); ctx.stroke(); ctx.strokeStyle = GOLD; ctx.beginPath(); ctx.arc(540, 720, 50, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * prog(t, 1.94, 3.4)); ctx.stroke(); }
  }
  // round dots during the dhikr
  if (t >= 22.05 && t < 54.6) { const [r] = dhikrState(t), a = eo(prog(t, 22.1, 22.5)) * (1 - prog(t, 54.2, 54.6)); ctx.globalAlpha = a; ctx.fillStyle = vgrad(0, 420, [[0, rgba(CH, .6)], [1, rgba(CH, 0)]]); ctx.fillRect(0, 0, W, 420);
    for (let i = 0; i < 3; i++) { const on = i <= r, x = 540 + (i - 1) * 70, pop = on ? Math.exp(-Math.max(0, t - RND[i].s) * 4) : 0; if (on) glow(x, 220, 50 + 30 * pop, GOLD, .5); circ(x, 220, 16 + 6 * pop, on ? GOLD : rgba(IV, .25)); }
    ctx.font = '500 30px PlexAr'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(IV, .7); ctx.fillText(r < 0 ? 'ثلاث مرات' : `المرة ${['الأولى', 'الثانية', 'الثالثة'][r]}`, 540, 300);
    const C = CALL.find(c => t >= c[0] && t < c[1]); if (C) { const k = eo(prog(t, C[0], C[0] + .2)) * (1 - prog(t, C[1] - .15, C[1])); ctx.globalAlpha = a * k; ctx.save(); ctx.translate(540, 520); const sc = lerp(1.4, 1, eo(prog(t, C[0], C[0] + .25))); ctx.scale(sc, sc); ctx.font = '700 96px PlexAr'; ctx.fillStyle = IV; ctx.shadowColor = rgba(GOLD, .7); ctx.shadowBlur = 30; ctx.fillText(C[2], 0, 0); ctx.restore(); } }
  // the final card
  if (t >= 63.7) { const a = eo(prog(t, 63.8, 64.5)) * (1 - prog(t, END - .5, END)); ctx.globalAlpha = a; ctx.direction = 'rtl';
    ctx.fillStyle = rgba(CH, .55); ctx.fillRect(90, 330, 900, 1040); ctx.strokeStyle = rgba(GOLD, .7); ctx.lineWidth = 2; ctx.strokeRect(110, 350, 860, 1000); ctx.strokeStyle = rgba(GOLD, .3); ctx.strokeRect(122, 362, 836, 976);
    ctx.font = '700 120px PlexAr'; ctx.fillStyle = GOLD; ctx.shadowColor = rgba(GOLD, .5); ctx.shadowBlur = 24; ctx.fillText('٣ مرات', 540, 520); ctx.shadowBlur = 0;
    ctx.font = '500 38px PlexAr'; ctx.fillStyle = rgba(IV, .85); ctx.fillText('قال رسول الله ﷺ:', 540, 610);
    const L = ['«لقد قلتُ بعدكِ أربعَ كلماتٍ ثلاثَ مرّاتٍ،', 'لو وُزِنت بما قلتِ منذ اليوم لوزنَتْهنّ:'], G2 = ['سُبْحَانَ اللَّهِ وَبِحَمْدِهِ،', 'عَدَدَ خَلْقِهِ، وَرِضَا نَفْسِهِ،', 'وَزِنَةَ عَرْشِهِ، وَمِدَادَ كَلِمَاتِهِ»'];
    ctx.font = '700 44px Amiri'; ctx.fillStyle = IV; L.forEach((l, i) => ctx.fillText(l, 540, 690 + i * 64));
    G2.forEach((l, i) => { const k = eo(prog(t, 64.3 + i * .35, 64.9 + i * .35)); ctx.globalAlpha = a * k; ctx.font = '700 60px Amiri'; ctx.fillStyle = GOLD2; ctx.fillText(l, 540, 880 + i * 92); }); ctx.globalAlpha = a;
    ctx.font = '500 32px PlexAr'; ctx.fillStyle = rgba(GOLD, .8); ctx.fillText('[ رواه مسلم ٢٧٢٦ ]', 540, 1210); ctx.font = '700 40px PlexAr'; ctx.fillStyle = IV; ctx.fillText('احفظها.. وقُلها كل يوم', 540, 1295); }
  ctx.restore();
};
boot();
