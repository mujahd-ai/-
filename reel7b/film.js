/* مليار حسنة — v2. A new look: midnight, pearl and turquoise; kinetic type centre-stage; sacred-geometry line art. */
const cv = document.getElementById('c'), ctx = cv.getContext('2d'), W = 1080, H = 1920, END = 69.75;
window.DURATION = END;
const BG0 = '#03050A', BG1 = '#0B1424', PE = '#EEF1F7', TE = '#3EE6D2', TE2 = '#A8F7EE', SL = '#6E7B98';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), prog = (t, s, e) => clamp((t - s) / (e - s)), lerp = (a, b, x) => a + (b - a) * x;
const eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, back = x => 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2);
const h1 = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
const AR = s => String(s).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
const bigAR = v => AR(Math.floor(v).toLocaleString('en-US')).replace(/,/g, '٬');
const circ = (x, y, r, c) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, 7); ctx.fill(); };
const ring = (x, y, r, c, lw, a0 = 0, a1 = Math.PI * 2) => { ctx.strokeStyle = c; ctx.lineWidth = lw; ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), a0, a1); ctx.stroke(); };
function glow(x, y, r, col, a) { if (a <= 0 || r <= 0) return; const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, a)); g.addColorStop(.4, rgba(col, a * .35)); g.addColorStop(1, rgba(col, 0)); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); ctx.restore(); }

/* ---------- film grain (pre-baked) ---------- */
const grain = document.createElement('canvas'); grain.width = grain.height = 512; { const g = grain.getContext('2d'), id = g.createImageData(512, 512); for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }

/* ---------- kinetic type ---------- */
// words reveal one by one (rise + un-blur); *word* = turquoise accent. Leaves with a lift + blur at t1.
function kline(t, t0, t1, str, y, size, o = {}) {
  if (t < t0 - .01 || t > t1 + .4) return;
  const font = o.font || 'Disp', wt = o.wt || 800, st = o.st ?? .07, sp = size * .26;
  ctx.font = `${wt} ${size}px ${font}`;
  const ws = str.split(' ').map(w => { const hi = w.includes('*'), s = w.replace(/\*/g, ''); return { s, hi, w: ctx.measureText(s).width }; });
  const tot = ws.reduce((a, b) => a + b.w, 0) + sp * (ws.length - 1), sc = Math.min(1, (o.maxW || 940) / tot), out = eo(prog(t, t1, t1 + .35));
  ctx.save(); ctx.translate(540, y); ctx.scale(sc, sc); let x = tot / 2;
  ws.forEach((w, i) => {
    const k = eo(prog(t, t0 + i * st, t0 + i * st + .42));
    if (k > 0) {
      ctx.save(); ctx.globalAlpha = k * (1 - out); const bl = (1 - k) * 16 + out * 12; if (bl > .4) ctx.filter = `blur(${bl.toFixed(1)}px)`;
      ctx.translate(x - w.w / 2, (1 - k) * size * .5 - out * size * .35); const s = lerp(1.15, 1, k); ctx.scale(s, s);
      ctx.textAlign = 'center'; ctx.direction = 'rtl'; ctx.textBaseline = 'middle';
      if (w.hi) { ctx.shadowColor = rgba(TE, .85); ctx.shadowBlur = 34; ctx.fillStyle = TE; } else ctx.fillStyle = o.col || PE;
      ctx.fillText(w.s, 0, 0);
      if (w.hi && o.underline !== false) { const u = eo(prog(t, t0 + i * st + .25, t0 + i * st + .65)); ctx.shadowBlur = 0; ctx.fillStyle = TE; ctx.fillRect(w.w / 2 - w.w * u, size * .62, w.w * u, 5); }
      ctx.restore();
      if (o.strike && o.strike[0] === i) { const q = eo(prog(t, o.strike[1], o.strike[1] + .35)); ctx.save(); ctx.globalAlpha = 1 - out; ctx.fillStyle = TE; ctx.shadowColor = TE; ctx.shadowBlur = 20; ctx.fillRect(x - w.w * q - 10, -size * .14, w.w * q + 20, 10); ctx.restore(); }
    }
    x -= w.w + sp;
  });
  ctx.restore();
}
function eline(t, t0, t1, str, y, size = 44) {
  const a = eo(prog(t, t0 + .15, t0 + .6)) * (1 - prog(t, t1, t1 + .3)); if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.font = `italic 500 ${size}px En`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'ltr'; ctx.fillStyle = rgba(PE, .62); ctx.letterSpacing = '1px'; ctx.fillText(str, 540, y + (1 - a) * 12); ctx.restore();
}
// a slam: scale-in with chromatic split + shockwave
function slam(t, t0, str, x, y, size, col, o = {}) {
  const k = prog(t, t0, t0 + .2); if (k <= 0) return; const out = o.t1 ? prog(t, o.t1, o.t1 + .25) : 0;
  const s = lerp(o.from || 2.6, 1, back(k)), sp = (1 - eo(k)) * 26 + 3 * Math.exp(-(t - t0) * 4) + (o.jit || 0);
  ctx.save(); ctx.translate(x, y); ctx.scale(s * (1 + .3 * out), s * (1 + .3 * out)); ctx.globalAlpha = Math.min(1, k * 3) * (1 - out);
  ctx.font = `${o.wt || 900} ${size}px ${o.font || 'Disp'}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'rtl';
  ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(TE, .55); ctx.fillText(str, sp, 0); ctx.fillStyle = rgba('#5A6CFF', .45); ctx.fillText(str, -sp, 0);
  ctx.globalCompositeOperation = 'source-over'; ctx.shadowColor = rgba(col === PE ? TE : col, .7); ctx.shadowBlur = 40; ctx.fillStyle = col; ctx.fillText(str, 0, 0); ctx.restore();
  const w = prog(t, t0, t0 + .7); if (w > 0 && w < 1 && !o.noWave) ring(x, y, 80 + 700 * eo(w), rgba(TE, .5 * (1 - w)), 4 * (1 - w) + 1);
}
function chip(t, t0, str, y, o = {}) {
  const a = eo(prog(t, t0, t0 + .4)) * (o.t1 ? 1 - prog(t, o.t1, o.t1 + .3) : 1); if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.font = `600 ${o.size || 36}px Disp`; ctx.direction = 'rtl'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const w = ctx.measureText(str).width + 56, h = (o.size || 36) * 1.7; ctx.strokeStyle = rgba(TE, .7); ctx.lineWidth = 2; ctx.beginPath(); ctx.roundRect(540 - w / 2, y - h / 2, w, h, h / 2); ctx.stroke(); ctx.fillStyle = rgba(TE, .08); ctx.fill();
  ctx.fillStyle = TE2; ctx.fillText(str, 540, y + 2); ctx.restore();
}

/* ---------- geometry ---------- */
function starPoly(cx, cy, r, n, m, rot, p, col, lw) {
  if (p <= 0) return; const pt = i => { const a = rot + i * m * Math.PI * 2 / n - Math.PI / 2; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; };
  const tot = n * clamp(p); ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(...pt(0));
  for (let i = 1; i <= Math.floor(tot); i++) ctx.lineTo(...pt(i));
  const f = tot - Math.floor(tot); if (f > 0) { const [x0, y0] = pt(Math.floor(tot)), [x1, y1] = pt(Math.floor(tot) + 1); ctx.lineTo(lerp(x0, x1, f), lerp(y0, y1, f)); } ctx.stroke();
}
function petals(cx, cy, r, n, rot, p, col, lw) { // overlapping circles rosette
  for (let i = 0; i < n; i++) { const q = prog(p, i / n * .6, i / n * .6 + .4); if (q <= 0) continue; const a = rot + i / n * Math.PI * 2; ring(cx + Math.cos(a) * r * .5, cy + Math.sin(a) * r * .5, r * .5, col, lw, a + Math.PI, a + Math.PI + Math.PI * 2 * q); }
}
function bgRosette(t, a) { ctx.save(); ctx.globalAlpha = a; const R = 900; starPoly(540, 960, R, 16, 7, t * .01, 1, rgba(TE, .05), 2); starPoly(540, 960, R * .62, 16, 5, -t * .015, 1, rgba(TE, .04), 2); ring(540, 960, R, rgba(TE, .04), 2); ctx.restore(); }
function dust(t, n, a, seed = 0) { for (let i = 0; i < n; i++) { const x = (h1(i + seed) * W + t * (8 + h1(i * 3) * 14)) % W, y = (h1(i * 7 + seed) * H - t * (10 + h1(i * 5) * 20) % H + H) % H, tw = .5 + .5 * Math.sin(t * 2 + i); circ(x, y, 1 + h1(i * 9) * 2, rgba(i % 4 ? PE : TE, a * tw)); } }

/* ---------- camera / shake / transitions ---------- */
const SHK = [[.24, 1], [.85, 1], [1.94, .8], [3.5, .5]];
const CUTS = [3.5, 7.6, 12.4, 15.7, 18.5, 22.05, 54.6, 59.75, 63.7];
const RND = [[23.9, 26.18, 27.68, 29.14, 30.74], [34.46, 36.76, 38.28, 39.86, 41.48], [45.78, 48.1, 49.68, 51.24, 52.92]];
RND.forEach(R => SHK.push([R[3] + .55, .9]));
const CALL = [[22.05, 23.85, 'يلا قول معايا', 'Say it with me'], [32.7, 34.4, 'يلا كمان مرة', 'Once more'], [43.4, 45.7, 'يلا آخر مرة', 'One last time']];

/* ===================== scenes ===================== */
function sHook(t) {
  // the counter, huge and soft behind everything, racing to a billion
  const v = 1e9 * Math.pow(eo(prog(t, .24, 2.95)), 2.6), done = prog(t, 2.95, 3.1);
  ctx.save(); ctx.font = '900 128px Disp'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'ltr';
  if (t > .24) { const a = lerp(.22, 1, done); for (let k = 2; k >= 0; k--) { ctx.globalAlpha = (k ? .12 : a) * (1 - done * (k ? 1 : 0)); ctx.fillStyle = k ? TE : PE; ctx.fillText(bigAR(v), 540, 430 + k * 14 * (1 - done)); }
    if (done > 0) { ctx.globalAlpha = 1; ctx.shadowColor = TE; ctx.shadowBlur = 50 * done; ctx.fillStyle = TE2; ctx.fillText(bigAR(1e9), 540, 430); } }
  ctx.restore();
  // a billion — good deed
  slam(t, .24, 'مليار', 540, 800, 300, PE);
  slam(t, .85, 'حسنة', 540, 1080, 300, TE);
  // thirty-second dial
  const d = prog(t, 1.94, 3.3); if (d > 0) {
    for (let i = 0; i < 30; i++) { const a = -Math.PI / 2 + i / 30 * Math.PI * 2, on = i / 30 < d; ctx.strokeStyle = on ? TE : rgba(PE, .18); ctx.lineWidth = on ? 6 : 3; ctx.beginPath(); ctx.moveTo(540 + Math.cos(a) * 455, 940 + Math.sin(a) * 455); ctx.lineTo(540 + Math.cos(a) * (on ? 500 : 485), 940 + Math.sin(a) * (on ? 500 : 485)); ctx.stroke(); }
    ctx.save(); ctx.shadowColor = TE; ctx.shadowBlur = 25; ring(540, 940, 520, TE, 5, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * eo(d)); ctx.restore();
    const a = -Math.PI / 2 + Math.PI * 2 * eo(d); glow(540 + Math.cos(a) * 520, 940 + Math.sin(a) * 520, 90, TE, .9); circ(540 + Math.cos(a) * 520, 940 + Math.sin(a) * 520, 9, PE);
  }
  // the stamp
  const k = prog(t, 1.94, 2.12); if (k > 0) { ctx.save(); ctx.translate(540, 1560); const s = lerp(2.2, 1, back(k)); ctx.scale(s, s); ctx.globalAlpha = Math.min(1, k * 3);
    ctx.font = '900 92px Disp'; ctx.direction = 'rtl'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; const w = ctx.measureText('في ٣٠ ثانية').width + 90;
    ctx.fillStyle = TE; ctx.shadowColor = TE; ctx.shadowBlur = 40; ctx.beginPath(); ctx.roundRect(-w / 2, -72, w, 144, 72); ctx.fill(); ctx.shadowBlur = 0; ctx.fillStyle = BG0; ctx.fillText('في ٣٠ ثانية', 0, 4); ctx.restore(); }
  // sparks
  [.24, .85, 1.94].forEach((s0, j) => { const q = prog(t, s0, s0 + .8); if (q <= 0 || q >= 1) return; for (let i = 0; i < 36; i++) { const a = h1(i + j * 50) * Math.PI * 2, r = 60 + eo(q) * (300 + h1(i * 3 + j) * 500); circ(540 + Math.cos(a) * r, [800, 1080, 1560][j] + Math.sin(a) * r * .7, 3 * (1 - q) + 1, rgba(i % 3 ? TE2 : PE, 1 - q)); } });
}
function sNotMine(t) { // these aren't my words — they're the Prophet's ﷺ (light only)
  const beam = eo(prog(t, 5.1, 6.0));
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(340, 0, 740, 0); g.addColorStop(0, rgba(TE, 0)); g.addColorStop(.5, rgba(TE2, .16 * beam)); g.addColorStop(1, rgba(TE, 0)); ctx.fillStyle = g; ctx.fillRect(340, 0, 400, 1300); ctx.restore();
  glow(540, 980, 520, TE, .35 * beam); starPoly(540, 980, 300 * eo(prog(t, 5.3, 6.5)), 8, 3, t * .05, prog(t, 5.3, 6.8), rgba(TE2, .6), 3); ring(540, 980, 330, rgba(TE, .4 * beam), 2);
  kline(t, 3.66, 4.95, 'ده مش *كلامي*', 600, 130, { underline: false, strike: [2, 4.4] });
  kline(t, 5.1, 7.4, 'ده كلام', 640, 96, { col: rgba(PE, .8) });
  slam(t, 5.5, 'النبي ﷺ', 540, 980, 190, PE, { from: 1.6, noWave: false, t1: 7.35 });
  eline(t, 3.66, 7.4, 'Not my words — the words of the Prophet ﷺ', 1420);
}
function sNetwork(t) { // someone watches because of you → mountains
  const c = [540, 1000], f = [540 + 300, 760], lk = eo(prog(t, 8.6, 9.3));
  ctx.save(); ctx.globalAlpha = 1 - prog(t, 10.2, 10.6);
  glow(...c, 200, TE, .5); circ(...c, 34, TE); ring(...c, 60 + 10 * Math.sin(t * 4), rgba(TE, .5), 3);
  ctx.font = '700 40px Disp'; ctx.textAlign = 'center'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(PE, .8); ctx.fillText('أنت', c[0], c[1] + 120);
  if (lk > 0) { ctx.strokeStyle = rgba(TE2, .8); ctx.lineWidth = 3; ctx.setLineDash([14, 10]); ctx.lineDashOffset = -t * 60; ctx.beginPath(); ctx.moveTo(...c); ctx.lineTo(lerp(c[0], f[0], lk), lerp(c[1], f[1], lk)); ctx.stroke(); ctx.setLineDash([]);
    const k2 = prog(t, 9.2, 9.6); if (k2 > 0) { glow(...f, 160, TE, .5 * k2); circ(...f, 26 * eo(k2), PE); ctx.globalAlpha *= k2; ctx.fillStyle = rgba(PE, .8); ctx.fillText('شخص شاف الفيديو', f[0], f[1] - 70); } }
  ctx.restore();
  // mountains of dots
  const m = eo(prog(t, 10.2, 11.6)); if (m > 0) {
    for (let x = 40; x <= 1040; x += 26) { const hgt = (Math.max(0, Math.sin(x * .0062 + .4)) * .6 + Math.max(0, Math.sin(x * .013 + 2.1)) * .35 + .15) * 820 * m * (1 + .03 * Math.sin(t * 3 + x));
      for (let y = 0; y < hgt; y += 26) { const q = y / 820; circ(x, 1260 - y, 5.5, rgba(q > .55 ? PE : TE, .35 + .6 * q)); } }
    glow(540, 700, 600, TE, .25 * m);
  }
  kline(t, 7.8, 10.0, 'والله لو حدّ شاف الفيديو ده *بسببك*', 420, 84);
  kline(t, 10.24, 12.3, 'لتاخد *جبال* من الحسنات', 1420, 108);
  eline(t, 7.8, 10.0, 'If someone watches this because of you…', 520);
  eline(t, 10.24, 12.3, '…you earn mountains of good deeds', 1510);
}
function sHourglass(t) { // until the Hour — even after you die
  const cx = 540, cy = 880, hw = 220, hh = 330, top = Math.max(0, 1 - prog(t, 12.4, 14.3)), after = prog(t, 14.22, 14.6);
  ctx.save(); ctx.strokeStyle = rgba(PE, .85); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(cx - hw, cy - hh); ctx.lineTo(cx + hw, cy - hh); ctx.lineTo(cx + 14, cy); ctx.lineTo(cx + hw, cy + hh); ctx.lineTo(cx - hw, cy + hh); ctx.lineTo(cx - 14, cy); ctx.closePath(); ctx.stroke();
  ctx.fillStyle = rgba(PE, .85); ctx.fillRect(cx - hw - 40, cy - hh - 26, (hw + 40) * 2, 14); ctx.fillRect(cx - hw - 40, cy + hh + 12, (hw + 40) * 2, 14);
  // top sand (light)
  if (top > 0) { const yy = cy - 20 - (hh - 20) * top; const ww = 14 + (hw - 14) * ((cy - yy) / hh); ctx.fillStyle = rgba(TE, .85); ctx.beginPath(); ctx.moveTo(cx - ww, yy); ctx.lineTo(cx + ww, yy); ctx.lineTo(cx + 10, cy - 4); ctx.lineTo(cx - 10, cy - 4); ctx.fill(); }
  // the stream never stops, even with the top empty
  for (let i = 0; i < 26; i++) { const q = ((t * 1.6 + i / 26) % 1); circ(cx + Math.sin(i * 3 + t * 5) * 3, cy + q * (hh - 30), 3.5, rgba(TE2, .9)); }
  glow(cx, cy, 120, TE, .5 + .3 * after);
  const pile = .25 + .7 * prog(t, 12.4, 15.6); ctx.fillStyle = rgba(TE, .85); ctx.beginPath(); ctx.moveTo(cx - hw + 6, cy + hh - 4); ctx.quadraticCurveTo(cx, cy + hh - 4 - 260 * pile, cx + hw - 6, cy + hh - 4); ctx.fill(); ctx.restore();
  // years racing
  const yr = 2026 + Math.floor(Math.pow(prog(t, 12.5, 15.6), 2.2) * 974); ctx.save(); ctx.font = '800 64px Disp'; ctx.textAlign = 'center'; ctx.direction = 'ltr'; ctx.fillStyle = rgba(TE2, .9);
  ctx.fillText(after > .5 ? '∞' : AR(yr), 540, 410); ctx.font = '500 32px Disp'; ctx.fillStyle = rgba(PE, .5); ctx.direction = 'rtl'; ctx.fillText(after > .5 ? 'ما يتوقف' : 'السنة', 540, 470); ctx.restore();
  kline(t, 12.6, 14.0, 'لحدّ ما تقوم *الساعة*', 1420, 112);
  kline(t, 14.22, 15.6, 'حتى بعد ما *تموت*', 1420, 112);
  eline(t, 12.6, 14.0, 'until the Final Hour', 1510); eline(t, 14.22, 15.6, 'even after you die', 1510);
}
function sEquation(t) { // the one who guides = the one who does
  const L = [800, 900], Rr = [280, 900], k1 = eo(prog(t, 15.8, 16.4)), k2 = eo(prog(t, 16.3, 16.9)), eq = eo(prog(t, 17.1, 17.5)), fill = eo(prog(t, 17.3, 18.1));
  [[L, k1, 'الدالّ'], [Rr, k2, 'الفاعل']].forEach(([p, k, s]) => { if (k <= 0) return; ring(...p, 170, rgba(PE, .85), 3, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k); glow(...p, 260, TE, .45 * fill); if (fill > 0) circ(...p, 165 * fill, rgba(TE, .18));
    ctx.save(); ctx.globalAlpha = k; ctx.font = '800 64px Disp'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'rtl'; ctx.fillStyle = PE; ctx.fillText(s, p[0], p[1]); ctx.restore(); });
  if (eq > 0) { ctx.save(); ctx.fillStyle = TE; ctx.shadowColor = TE; ctx.shadowBlur = 24; ctx.fillRect(540 - 50 * eq, 875, 100 * eq, 12); ctx.fillRect(540 - 50 * eq, 913, 100 * eq, 12); ctx.restore(); }
  kline(t, 15.82, 18.3, 'الدالّ على الخير *كفاعله*', 1420, 112);
  eline(t, 15.82, 18.3, 'Whoever guides to good is like the one who does it', 1510, 40);
  chip(t, 16.4, 'رواه الترمذي', 560, { t1: 18.2 });
}
function sTimes3(t) {
  const d = prog(t, 18.7, 20.6), f = eo(prog(t, 20.5, 21.0));
  for (let i = 0; i < 3; i++) { const r = 300 + i * 60, q = prog(t, 18.7 + i * .35, 19.8 + i * .35); ring(540, 940, r, rgba(i <= Math.floor(prog(t, 20.4, 21.4) * 3 - .01) ? TE : PE, .25 + .4 * q), 3, -Math.PI / 2 + t * (.3 + i * .1), -Math.PI / 2 + t * (.3 + i * .1) + Math.PI * 2 * eo(q)); }
  ctx.save(); ctx.font = '900 440px Disp'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'ltr';
  ctx.setLineDash([2400 * d, 3000]); ctx.strokeStyle = PE; ctx.lineWidth = 5; ctx.strokeText('×٣', 540, 960); ctx.setLineDash([]);
  if (f > 0) { ctx.globalAlpha = f; ctx.fillStyle = TE; ctx.shadowColor = TE; ctx.shadowBlur = 60; ctx.fillText('×٣', 540, 960); } ctx.restore();
  kline(t, 18.66, 21.9, 'قال النبي ﷺ', 430, 84, { col: rgba(PE, .85) });
  kline(t, 19.8, 21.9, 'من قالها *ثلاث* مرات', 1420, 108);
  eline(t, 19.8, 21.9, 'The Prophet ﷺ taught words to say three times', 1510, 40);
}
const D = [['سُبْحَانَ اللَّهِ *وَبِحَمْدِهِ*', 'Glory be to Allah, and praise be to Him'], ['عَدَدَ *خَلْقِهِ*', 'as many as His creation'], ['وَرِضَا *نَفْسِهِ*', 'as much as pleases Him'], ['وَزِنَةَ *عَرْشِهِ*', 'as heavy as His Throne'], ['وَمِدَادَ *كَلِمَاتِهِ*', 'as endless as the ink of His words']];
function sDhikr(t) {
  let r = -1; RND.forEach((R, i) => { if (t >= R[0] - .05) r = i; });
  const call = CALL.find(c => t >= c[0] && t < c[1]), dim = call ? .25 : 1, cx = 540, cy = 860, R0 = 300;
  ctx.save(); ctx.globalAlpha = dim;
  // accumulated geometry — every round adds a layer, every phrase a gesture
  const STAR = [[8, 3, .62], [12, 5, .86], [16, 7, 1.08]];
  let creation = 0, bloom = 0;
  RND.forEach((P, i) => {
    if (t < P[0] - .05) return; const rot = t * (.04 + i * .02) * (i % 2 ? -1 : 1);
    const [n, m, s] = STAR[i]; starPoly(cx, cy, R0 * s, n, m, rot, eo(prog(t, P[0], P[0] + 1.6)), rgba(i === 2 ? TE2 : TE, .85), 3);
    petals(cx, cy, R0 * s * .55, n, rot, prog(t, P[0] + .4, P[0] + 2), rgba(PE, .35), 2);
    creation += prog(t, P[1], P[1] + 1.4); bloom += Math.exp(-Math.max(0, t - P[2]) * .7) * (t >= P[2] ? 1 : 0);
    const th = prog(t, P[3], P[3] + .55); if (th > 0) { ring(cx, cy, R0 * (1.2 + i * .12), rgba(PE, .8), 3 + 6 * Math.exp(-(t - P[3] - .55) * 3) * (th >= 1 ? 1 : 0)); if (th < 1) { const y = lerp(-200, cy, th * th); circ(cx, y, 22, PE); glow(cx, y, 120, TE, .9); } const sw = prog(t, P[3] + .55, P[3] + 1.4); if (sw > 0 && sw < 1) ring(cx, cy, R0 * 1.2 + 600 * eo(sw), rgba(TE, .6 * (1 - sw)), 6 * (1 - sw) + 1); }
    const ink = prog(t, P[4], P[4] + 2.2); if (ink > 0) { ctx.strokeStyle = rgba(TE2, .55); ctx.lineWidth = 2; ctx.beginPath(); for (let a = 0; a < ink * 26; a += .05) { const rr = 20 + a * (14 + i * 2), aa = a + rot * 3 + i * 2.1; ctx.lineTo(cx + Math.cos(aa) * rr, cy + Math.sin(aa) * rr); } ctx.stroke(); }
  });
  if (r >= 0) { glow(cx, cy, 300 + 120 * r, TE, .25 + .15 * r); glow(cx, cy, 500, PE, .22 * Math.min(1.4, bloom)); circ(cx, cy, 10 + 4 * r, PE); }
  const N = Math.floor(creation * 260); for (let i = 0; i < N; i++) { const a = h1(i) * Math.PI * 2 + t * (.1 + h1(i * 2) * .2), rr = R0 * (.4 + h1(i * 3) * 1.9); circ(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr * .98, 1 + h1(i * 5) * 2.4, rgba(i % 5 ? PE : TE, .4 + .5 * Math.sin(t * 3 + i))); }
  ctx.restore();
  // round counter
  const ca = eo(prog(t, 22.2, 22.6)) * (1 - prog(t, 54.2, 54.6)); if (ca > 0) { ctx.save(); ctx.globalAlpha = ca;
    for (let i = 0; i < 3; i++) { const on = i <= r, x = 540 + (1 - i) * 90, pop = on ? Math.exp(-Math.max(0, t - RND[i][0]) * 4) : 0; ctx.strokeStyle = on ? TE : rgba(PE, .3); ctx.lineWidth = 4; ctx.beginPath(); ctx.roundRect(x - 34, 300 - 8 - 6 * pop, 68, 16 + 12 * pop, 10); on ? (ctx.fillStyle = TE, ctx.fill()) : ctx.stroke(); }
    ctx.font = '600 34px Disp'; ctx.direction = 'rtl'; ctx.textAlign = 'center'; ctx.fillStyle = rgba(PE, .7); ctx.fillText(r < 0 ? 'ثلاث مرات' : 'المرة ' + ['الأولى', 'الثانية', 'الثالثة'][r], 540, 370); ctx.restore(); }
  if (call) { slam(t, call[0], call[2], 540, 860, 140, PE, { from: 1.8, t1: call[1] - .25 }); eline(t, call[0], call[1] - .25, call[3], 980, 46); }
  // the words
  if (r >= 0) RND[r].forEach((s, j) => { const e = j < 4 ? RND[r][j + 1] - .12 : s + 1.6; kline(t, s, e, D[j][0], 1420, j ? 112 : 104, { font: 'Quran', wt: 700, st: .1 }); eline(t, s, e, D[j][1], 1525); });
}
function sTree(t) { // imagine someone learned this because of you — the chain multiplies
  const cx = 540, cy = 900, t0 = 55.2, gMax = 9; let shown = 1;
  for (let g = 1; g <= gMax; g++) { const k = eo(prog(t, t0 + g * .42, t0 + g * .42 + .5)); if (k <= 0) break; const n = 1 << g, r0 = (g - 1) * 52, r1 = g * 52;
    for (let i = 0; i < n; i++) { const a = (i + .5) / n * Math.PI * 2 - Math.PI / 2, pa = (Math.floor(i / 2) + .5) / (n / 2) * Math.PI * 2 - Math.PI / 2; const x0 = cx + Math.cos(pa) * r0, y0 = cy + Math.sin(pa) * r0, x1 = cx + Math.cos(a) * r1, y1 = cy + Math.sin(a) * r1;
      ctx.strokeStyle = rgba(TE, .45); ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(lerp(x0, x1, k), lerp(y0, y1, k)); ctx.stroke(); if (k > .9) circ(x1, y1, g < 6 ? 5 : 3, g % 2 ? TE2 : PE); }
    shown += Math.floor(n * k); }
  glow(cx, cy, 160, TE, .7); circ(cx, cy, 16, PE); glow(cx, cy, 460, TE, .18 * prog(t, 56, 59));
  ctx.save(); ctx.font = '900 110px Disp'; ctx.textAlign = 'center'; ctx.direction = 'ltr'; ctx.fillStyle = TE2; ctx.shadowColor = TE; ctx.shadowBlur = 30; ctx.fillText(bigAR(shown), 540, 370); ctx.shadowBlur = 0; ctx.font = '500 34px Disp'; ctx.direction = 'rtl'; ctx.fillStyle = rgba(PE, .55); ctx.fillText('شخص.. وكلهم بسببك', 540, 430); ctx.restore();
  kline(t, 55.1, 57.3, 'تخيّل بقى حدّ عرف *المعلومة* دي', 1420, 96);
  kline(t, 57.35, 59.6, 'أو قال الكلام ده *بسببك*', 1420, 108);
  eline(t, 55.1, 57.3, 'Now imagine someone learned this', 1510); eline(t, 57.35, 59.6, 'or said these words because of you', 1510);
}
function sDays(t) { // every single day, until the Hour
  const cols = 18, rows = 24, cs = 40, gx = 540 - cols * cs / 2, gy = 880 - rows * cs / 2, tot = cols * rows, z = eio(prog(t, 62.3, 63.6));
  const lit = Math.floor(tot * Math.pow(prog(t, 59.9, 62.3), 1.6)); const days = Math.floor(lerp(lit, 99999, Math.pow(z, 3)));
  ctx.save(); ctx.translate(540, 880); ctx.scale(lerp(1, .28, z), lerp(1, .28, z)); ctx.translate(-540, -880);
  const reps = z > 0 ? 4 : 0;
  for (let ox = -reps; ox <= reps; ox++) for (let oy = -reps; oy <= reps; oy++) { const dx = ox * cols * cs, dy = oy * rows * cs; const far = ox || oy;
    for (let i = 0; i < tot; i++) { const c = cols - 1 - i % cols, rr = Math.floor(i / cols), x = gx + c * cs + dx, y = gy + rr * cs + dy, on = far ? z > .1 : i < lit;
      ctx.fillStyle = on ? rgba(i === lit - 1 && !far ? PE : TE, far ? .55 * z : .85) : rgba(PE, .08); ctx.beginPath(); ctx.roundRect(x + 5, y + 5, cs - 10, cs - 10, 5); ctx.fill(); } }
  ctx.restore(); glow(540, 880, 500, TE, .2 + .2 * z);
  ctx.save(); ctx.fillStyle = rgba(BG0, .7); ctx.fillRect(300, 300, 480, 150); ctx.font = '900 96px Disp'; ctx.textAlign = 'center'; ctx.direction = 'rtl'; ctx.fillStyle = TE2; ctx.shadowColor = TE; ctx.shadowBlur = 30;
  ctx.fillText(z > .85 ? '∞' : 'يوم ' + bigAR(Math.max(1, days)), 540, 400); ctx.restore();
  kline(t, 59.84, 62.2, 'والله لتفضل تاخد *حسنات* كل يوم', 1420, 96);
  kline(t, 62.42, 63.65, 'لحدّ ما تقوم *الساعة*', 1420, 112);
  eline(t, 59.84, 62.2, 'you keep earning, every single day', 1510); eline(t, 62.42, 63.65, 'until the Final Hour', 1510);
}
function sCard(t) {
  const a = eo(prog(t, 63.8, 64.5)); ctx.save(); ctx.globalAlpha = a;
  starPoly(540, 960, 700, 16, 7, t * .02, 1, rgba(TE, .12), 2); ring(540, 960, 700, rgba(TE, .1), 2);
  ctx.textAlign = 'center'; ctx.direction = 'rtl'; ctx.textBaseline = 'middle';
  ctx.font = '900 150px Disp'; ctx.fillStyle = TE; ctx.shadowColor = TE; ctx.shadowBlur = 40; ctx.fillText('٣ مرات', 540, 480); ctx.shadowBlur = 0;
  ctx.fillStyle = TE; ctx.fillRect(490, 590, 100, 4);
  ctx.font = '600 40px Disp'; ctx.fillStyle = rgba(PE, .7); ctx.fillText('قال رسول الله ﷺ:', 540, 670);
  ['«لقد قلتُ بعدكِ أربعَ كلماتٍ ثلاثَ مرّاتٍ،', 'لو وُزِنت بما قلتِ منذ اليوم لوزنَتْهنّ:'].forEach((l, i) => { ctx.font = '700 46px Quran'; ctx.fillStyle = rgba(PE, .9); ctx.fillText(l, 540, 750 + i * 66); });
  ['سُبْحَانَ اللَّهِ وَبِحَمْدِهِ،', 'عَدَدَ خَلْقِهِ، وَرِضَا نَفْسِهِ،', 'وَزِنَةَ عَرْشِهِ، وَمِدَادَ كَلِمَاتِهِ»'].forEach((l, i) => { const k = eo(prog(t, 64.3 + i * .35, 64.9 + i * .35)); ctx.globalAlpha = a * k; ctx.font = '700 68px Quran'; ctx.fillStyle = PE; ctx.shadowColor = rgba(TE, .5); ctx.shadowBlur = 20; ctx.fillText(l, 540, 940 + i * 104 + (1 - k) * 20); ctx.shadowBlur = 0; });
  ctx.globalAlpha = a; ctx.font = '600 34px Disp'; ctx.fillStyle = rgba(TE2, .85); ctx.fillText('[ رواه مسلم ٢٧٢٦ ]', 540, 1300);
  ctx.restore(); chip(t, 65.4, 'قُلها الآن.. وأرسلها لغيرك', 1430, { size: 40 });
}

/* ===================== frame ===================== */
const SCENES = [[0, 3.5, sHook], [3.5, 7.6, sNotMine], [7.6, 12.4, sNetwork], [12.4, 15.7, sHourglass], [15.7, 18.5, sEquation], [18.5, 22.05, sTimes3], [22.05, 54.6, sDhikr], [54.6, 59.75, sTree], [59.75, 63.7, sDays], [63.7, END, sCard]];
function render(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
  const g = ctx.createRadialGradient(540, 860, 0, 540, 900, 1300); g.addColorStop(0, BG1); g.addColorStop(1, BG0); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  bgRosette(t, t < 3.5 ? .5 : 1); dust(t, 70, .35);
  // camera: slow push + shake + punch at cuts
  let sx = 0, sy = 0; SHK.forEach(([s, a]) => { if (t >= s) { const e = Math.exp(-(t - s) * 9) * a; sx += Math.sin((t - s) * 70) * 18 * e; sy += Math.cos((t - s) * 55) * 14 * e; } });
  const sc = SCENES.find(S => t >= S[0] && t < S[1]) || SCENES[SCENES.length - 1], lt = t - sc[0];
  let z = 1 + .025 * prog(t, sc[0], sc[1]) + .06 * Math.exp(-lt * 8);
  if (t < 3.5) z = lerp(1.08, 1, eo(prog(t, 0, .5))) + 1.6 * Math.pow(prog(t, 3.2, 3.5), 2);
  ctx.save(); ctx.translate(540 + sx, 960 + sy); ctx.scale(z, z); ctx.translate(-540, -960);
  sc[2](t); ctx.restore();
  // pre-hook spark: a line of light before the first word
  if (t < .3) { const k = prog(t, 0, .22); ctx.fillStyle = rgba(TE2, 1 - k); ctx.fillRect(540 - 500 * eo(k), 798, 1000 * eo(k), 4); glow(540, 800, 300, TE, .6 * (1 - k)); }
  // cut flashes
  CUTS.forEach(c => { const k = (t - c) / .22; if (k >= -.4 && k < 1) { const a = k < 0 ? (1 + k / .4) * .15 : (1 - k) * (c === 3.5 ? .7 : .3); ctx.fillStyle = rgba(c === 3.5 ? PE : TE2, Math.max(0, a)); ctx.fillRect(0, 0, W, H); } });
  // vignette + grain + fade out
  const v = ctx.createRadialGradient(540, 960, 500, 540, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.6)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.globalAlpha = .055; ctx.globalCompositeOperation = 'overlay'; const ox = Math.floor(h1(Math.floor(t * 30)) * 512), oy = Math.floor(h1(Math.floor(t * 30) + 9) * 512); ctx.translate(-ox, -oy); ctx.fillStyle = ctx.createPattern(grain, 'repeat'); ctx.fillRect(0, 0, W + 512, H + 512); ctx.restore();
  const fo = prog(t, END - .6, END); if (fo > 0) { ctx.fillStyle = rgba(BG0, fo); ctx.fillRect(0, 0, W, H); }
}
window.render = render;
window.ready = document.fonts.ready.then(() => Promise.all(['900 40px Disp', '700 40px Quran', 'italic 500 40px En', 'italic 600 40px En'].map(f => document.fonts.load(f, 'abc سبحان ﷺ')))).then(() => render(0));
if (!location.search.includes('render')) { const a = new Audio('final_audio.m4a'); let t0 = null; document.body.onclick = () => { a.currentTime = 0; a.play(); t0 = performance.now(); }; (function loop() { render(t0 ? (performance.now() - t0) / 1000 % END : 0); requestAnimationFrame(loop); })(); }
