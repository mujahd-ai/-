/* ١٣ شيئًا يحبها الله — our own character ("the brother in the green vest"), our five colours, scene by scene. */
OFF = 0; END = 69.75; window.AUDIO = 'final_audio.m4a';
const SK = mix(CH, BR, .38);            // hands / face shadow
const VEST = G, VEST2 = mix(G, GOLD, .12);
const WARM = mix(GOLD, IV, .35);

/* ===================== the character ===================== */
// side view; f = facing (1 right, -1 left). pose: stand | walk | kneel | sit | bend
// aF / aB = [shoulder, elbow] angles for the front / back arm (0 = hanging, + = swung forward)
function hero(x, y, h, o = {}) {
  const { f = 1, pose = 'stand', ph = 0, aF = [.1, .1], aB = [-.05, .05], lean = 0, hold = null, holdB = null, rim = 1, rimCol = GOLD, look = 0 } = o;
  const R = (px, py, a) => [px * Math.cos(a) - py * Math.sin(a), px * Math.sin(a) + py * Math.cos(a)];
  const hipY = pose === 'kneel' ? y - h * .25 : pose === 'sit' ? y - h * .42 : y - h * .47;
  const th = (pose === 'bend' ? .75 : pose === 'kneel' ? .05 : 0) + lean;
  const Hx = x, Hy = hipY, tl = h * .33;
  const [sx0, sy0] = R(0, -tl, th * f); const Sx = Hx + sx0, Sy = Hy + sy0;
  const [hx0, hy0] = R(f * h * .025, -h * .115, th * f * .8 + look * f); const Cx = Sx + hx0, Cy = Sy + hy0, hr = h * .068;
  const arm = ([a1, a2], side) => { const s1 = h * .155, s2 = h * .145; const ex = Sx + f * Math.sin(a1 + th) * s1, ey = Sy + Math.cos(a1 + th) * s1 + h * .015, wx = ex + f * Math.sin(a1 + a2 + th) * s2, wy = ey + Math.cos(a1 + a2 + th) * s2; return [ex, ey, wx, wy]; };
  const sleeve = (pts, col) => { const [ex, ey, wx, wy] = pts; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = col; ctx.lineWidth = h * .056; ctx.beginPath(); ctx.moveTo(Sx, Sy + h * .02); ctx.lineTo(ex, ey); ctx.lineTo(wx, wy); ctx.stroke(); circ(wx + f * h * .006, wy + h * .012, h * .024, SK); };
  const robeG = (x0, x1) => { const g = ctx.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, mix(IV, CH, .28)); g.addColorStop(.6, IV); g.addColorStop(1, mix(IV, GOLD, .12)); return g; };
  ell(x + (pose === 'kneel' ? f * h * .06 : 0), y, h * (pose === 'kneel' || pose === 'sit' ? .24 : .17), h * .022, rgba(CH, .45));
  // back arm
  const pB = arm(aB, -1); sleeve(pB, mix(IV, CH, .3)); if (holdB) holdB(pB[2], pB[3]);
  // legs / skirt of the thobe
  ctx.fillStyle = robeG(x - h * .2, x + h * .2);
  if (pose === 'stand' || pose === 'walk' || pose === 'bend') {
    const st = pose === 'walk' ? Math.sin(ph) : 0;
    ell(x - h * .05 + st * h * .06, y - h * .008, h * .045, h * .014, CH); ell(x + h * .05 - st * h * .06, y - h * .008, h * .045, h * .014, CH);
    ctx.beginPath(); ctx.moveTo(Hx - h * .1, Hy); ctx.quadraticCurveTo(x - h * .13 - st * h * .02, y - h * .2, x - h * .135 + st * h * .03, y - h * .025); ctx.lineTo(x + h * .135 + st * h * .03, y - h * .025); ctx.quadraticCurveTo(x + h * .13 + st * h * .02, y - h * .2, Hx + h * .1, Hy); ctx.closePath(); ctx.fill();
  } else if (pose === 'kneel') {
    ctx.beginPath(); ctx.moveTo(Hx - f * h * .1, Hy - h * .04); ctx.quadraticCurveTo(Hx - f * h * .15, y - h * .05, Hx - f * h * .12, y); ctx.lineTo(Hx + f * h * .27, y); ctx.quadraticCurveTo(Hx + f * h * .3, y - h * .1, Hx + f * h * .18, y - h * .13); ctx.quadraticCurveTo(Hx + f * h * .05, Hy - h * .02, Hx + f * h * .08, Hy - h * .06); ctx.closePath(); ctx.fill();
    ell(Hx - f * h * .1, y - h * .01, h * .04, h * .015, CH);
  } else if (pose === 'sit') {
    ctx.beginPath(); ctx.moveTo(Hx - f * h * .1, Hy - h * .05); ctx.lineTo(Hx + f * h * .24, Hy - h * .04); ctx.quadraticCurveTo(Hx + f * h * .29, Hy, Hx + f * h * .26, Hy + h * .05); ctx.lineTo(Hx + f * h * .27, y - h * .04); ctx.lineTo(Hx + f * h * .17, y - h * .04); ctx.lineTo(Hx + f * h * .16, Hy + h * .07); ctx.lineTo(Hx - f * h * .1, Hy + h * .06); ctx.closePath(); ctx.fill();
    ell(Hx + f * h * .25, y - h * .015, h * .05, h * .016, CH);
  }
  // torso (thobe) + vest
  const tw = h * .105, [ax, ay] = R(-f * tw, 0, th * f), [bx, by] = R(f * tw, 0, th * f), [cx1, cy1] = R(-f * tw * .9, -tl, th * f), [dx1, dy1] = R(f * tw * .9, -tl, th * f);
  ctx.fillStyle = robeG(x - h * .2, x + h * .2); ctx.beginPath(); ctx.moveTo(Hx + ax, Hy + ay); ctx.lineTo(Hx + bx, Hy + by); ctx.quadraticCurveTo(Hx + (bx + dx1) / 2 + f * h * .02, Hy + (by + dy1) / 2, Hx + dx1, Hy + dy1); ctx.quadraticCurveTo(Sx, Sy - h * .03, Hx + cx1, Hy + cy1); ctx.closePath(); ctx.fill();
  const v = (u, w) => { const [px, py] = R(f * w * tw, -u * tl, th * f); return [Hx + px, Hy + py]; };
  const vg = ctx.createLinearGradient(x - h * .15, 0, x + h * .15, 0); vg.addColorStop(0, mix(VEST, CH, .45)); vg.addColorStop(.6, VEST); vg.addColorStop(1, VEST2); ctx.fillStyle = vg;
  ctx.beginPath(); ctx.moveTo(...v(.05, -1.02)); ctx.lineTo(...v(.05, .35)); ctx.lineTo(...v(.9, .25)); ctx.lineTo(...v(.98, -.2)); ctx.lineTo(...v(.95, -.92)); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = rgba(GOLD, .9); ctx.lineWidth = Math.max(1.5, h * .006); ctx.beginPath(); ctx.moveTo(...v(.05, .35)); ctx.lineTo(...v(.9, .25)); ctx.stroke();
  // neck, head, kufi, beard shadow
  ctx.strokeStyle = SK; ctx.lineWidth = h * .045; ctx.beginPath(); ctx.moveTo(Sx, Sy); ctx.lineTo(Cx - f * h * .01, Cy + hr * .6); ctx.stroke();
  circ(Cx, Cy, hr, SK); ctx.beginPath(); ctx.ellipse(Cx + f * hr * .25, Cy + hr * .45, hr * .72, hr * .55, 0, 0, Math.PI); ctx.fillStyle = mix(CH, SK, .35); ctx.fill();
  ctx.beginPath(); ctx.ellipse(Cx - f * hr * .08, Cy - hr * .38, hr * 1.02, hr * .62, f * -.12, Math.PI, 0); ctx.fillStyle = IV; ctx.fill(); ctx.fillStyle = mix(IV, CH, .12); ctx.fillRect(Cx - f * hr * .08 - hr * 1.02, Cy - hr * .42, hr * 2.04, hr * .12);
  // front arm
  const pF = arm(aF, 1); sleeve(pF, IV); if (hold) hold(pF[2], pF[3]);
  if (rim) { ctx.save(); ctx.strokeStyle = rgba(rimCol, .85); ctx.lineWidth = Math.max(2, h * .006); const r = rim * f;
    ctx.beginPath(); ctx.arc(Cx, Cy, hr * 1.02, r > 0 ? -1.2 : Math.PI - 1.2 + 2.4 - 2.4, r > 0 ? 1.2 : Math.PI + 1.2); ctx.stroke(); ctx.restore(); }
}
// secondary people: engine person() (plain robes) so our hero always stands apart
const kid = (x, y, h, robe, t, o = {}) => person(x, y, h, Object.assign({ robe, turban: null, rim: 1, rimCol: WARM }, o));
const elder = (x, y, h, t, o = {}) => { person(x, y, h, Object.assign({ robe: mix(BR, IV, .3), cloak: mix(BR, CH, .25), turban: IV, rim: 1, rimCol: WARM }, o)); ctx.strokeStyle = mix(BR, CH, .4); ctx.lineWidth = h * .018; ctx.beginPath(); ctx.moveTo(x + h * .2, y - h * .5); ctx.lineTo(x + h * .22, y); ctx.stroke(); };

/* ===================== sets ===================== */
function wall(c0 = mix(G, CH, .35), c1 = mix(G, CH, .7), y1 = 1300) { ctx.fillStyle = vgrad(-200, y1, [[0, c1], [1, c0]]); ctx.fillRect(-500, -500, W + 1000, y1 + 500); }
function floor(y = 1300, c = mix(BR, CH, .55)) { ctx.fillStyle = vgrad(y, H + 300, [[0, c], [1, mix(c, CH, .6)]]); ctx.fillRect(-500, y, W + 1000, H); ctx.fillStyle = rgba(GOLD, .12); ctx.fillRect(-500, y, W + 1000, 3); }
function win(x, y, w, h, stops, inner, t) { ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip(); ctx.fillStyle = vgrad(y, y + h, stops); ctx.fillRect(x, y, w, h); if (inner) inner(); ctx.restore();
  ctx.strokeStyle = mix(BR, CH, .35); ctx.lineWidth = 14; ctx.strokeRect(x, y, w, h); ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(x + w / 2, y); ctx.lineTo(x + w / 2, y + h); ctx.moveTo(x, y + h / 2); ctx.lineTo(x + w, y + h / 2); ctx.stroke(); ctx.fillStyle = mix(BR, CH, .2); ctx.fillRect(x - 24, y + h, w + 48, 18); }
function skyline(base, col, seed = 1, lit = .8) { for (let i = 0; i < 16; i++) { const x = -60 + i * 78, hh = 90 + h1(i + seed) * 260; ctx.fillStyle = col; ctx.fillRect(x, base - hh, 72, hh + 1200); for (let k = 0; k < 8; k++) if (h1(i * 11 + k + seed) > .55) { ctx.fillStyle = rgba(GOLD, lit * (.5 + .5 * h1(k + i))); ctx.fillRect(x + 12 + (k % 3) * 18, base - hh + 18 + Math.floor(k / 3) * 30, 8, 12); } } }
function lantern(x, y, s, t, a = 1) { ctx.save(); ctx.globalAlpha = a; glow(x, y, 120 * s, GOLD, .5 + .05 * Math.sin(t * 6 + x)); ctx.strokeStyle = mix(BR, CH, .3); ctx.lineWidth = 3 * s; ctx.beginPath(); ctx.moveTo(x, y - 40 * s); ctx.lineTo(x, y - 90 * s); ctx.stroke();
  P([[x - 18 * s, y - 40 * s], [x + 18 * s, y - 40 * s], [x + 24 * s, y + 20 * s], [x - 24 * s, y + 20 * s]], rgba(WARM, .95), mix(BR, CH, .3), 3 * s); ctx.restore(); }
function plant(x, y, s, grow = 1, t = 0) { ctx.fillStyle = mix(BR, CH, .1); P([[x - 30 * s, y - 50 * s], [x + 30 * s, y - 50 * s], [x + 22 * s, y], [x - 22 * s, y]], mix(BR, GOLD, .15));
  const n = Math.round(1 + grow * 6); for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (i - (n - 1) / 2) * .35, L = (30 + 50 * grow) * s * (1 - Math.abs(i - (n - 1) / 2) * .08), sw = Math.sin(t * 1.5 + i) * .04;
    ctx.save(); ctx.translate(x, y - 50 * s); ctx.rotate(a + Math.PI / 2 + sw); ctx.fillStyle = i % 2 ? mix(G, GOLD, .25) : mix(G, IV, .1); ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(12 * s, -L * .5, 0, -L); ctx.quadraticCurveTo(-12 * s, -L * .5, 0, 0); ctx.fill(); ctx.restore(); } }
function rain(t, a = 1, n = 140) { ctx.strokeStyle = rgba(IV, .3 * a); ctx.lineWidth = 2; ctx.beginPath(); for (let i = 0; i < n; i++) { const x = (h1(i) * 1300 + t * 120) % 1300 - 100, y = (h1(i + 7) * 2100 + t * 1900) % 2100 - 100; ctx.moveTo(x, y); ctx.lineTo(x - 10, y + 46); } ctx.stroke(); }
function doorway(x, y, w, h, open, glowA) { ctx.fillStyle = mix(BR, CH, .45); ctx.fillRect(x - 20, y - h - 20, w + 40, h + 20); ctx.fillStyle = mix(WARM, GOLD, .3); ctx.fillRect(x, y - h, w, h); glow(x + w / 2, y - h * .5, h, GOLD, .5 * glowA);
  ctx.fillStyle = mix(BR, CH, .2); ctx.fillRect(x + (open ? w * .78 : 0), y - h, w * (open ? .22 : 1), h); circ(x + (open ? w * .82 : w * .85), y - h * .48, 7, GOLD); }
function box(x, y, s, col = mix(BR, GOLD, .3)) { ctx.fillStyle = col; ctx.fillRect(x - 40 * s, y - 34 * s, 80 * s, 56 * s); ctx.fillStyle = mix(col, CH, .25); ctx.fillRect(x - 40 * s, y - 34 * s, 80 * s, 10 * s); ctx.strokeStyle = rgba(IV, .7); ctx.lineWidth = 4 * s; ctx.beginPath(); ctx.moveTo(x, y - 34 * s); ctx.lineTo(x, y + 22 * s); ctx.stroke(); }
function mosque(x, base, s, lit) { ctx.fillStyle = mix(G, CH, .55); ctx.fillRect(x - 230 * s, base - 200 * s, 460 * s, 1000); ctx.beginPath(); ctx.ellipse(x, base - 200 * s, 150 * s, 170 * s, 0, Math.PI, 0); ctx.fill();
  [-1, 1].forEach(d => { const mx = x + d * 300 * s; ctx.fillRect(mx - 26 * s, base - 620 * s, 52 * s, 1000); ctx.beginPath(); ctx.moveTo(mx - 26 * s, base - 620 * s); ctx.lineTo(mx, base - 700 * s); ctx.lineTo(mx + 26 * s, base - 620 * s); ctx.fill(); ctx.fillStyle = rgba(GOLD, .9 * lit); ctx.fillRect(mx - 30 * s, base - 520 * s, 60 * s, 10 * s); ctx.fillStyle = mix(G, CH, .55); });
  ctx.fillStyle = rgba(GOLD, .85 * lit); for (let i = 0; i < 5; i++) { const ax = x - 180 * s + i * 90 * s; ctx.beginPath(); ctx.moveTo(ax - 22 * s, base - 30 * s); ctx.lineTo(ax - 22 * s, base - 110 * s); ctx.quadraticCurveTo(ax, base - 150 * s, ax + 22 * s, base - 110 * s); ctx.lineTo(ax + 22 * s, base - 30 * s); ctx.fill(); }
  glow(x, base - 200 * s, 500 * s, GOLD, .35 * lit); circ(x, base - 380 * s, 9 * s, GOLD); }
const NIGHT = [[0, mix(CH, G, .2)], [.65, mix(G, CH, .45)], [1, mix(G, BR, .25)]];
const DUSK = [[0, mix(G, CH, .3)], [.55, mix(BR, GOLD, .35)], [1, mix(GOLD, IV, .4)]];

