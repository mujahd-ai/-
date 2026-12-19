/* ١٣ شيئًا يحبها الله — our own character ("the brother in the green vest"), our five colours, scene by scene. */
OFF = 0; END = 48.75; window.AUDIO = 'final_audio.m4a';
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

/* ===================== shots ===================== */
// every set is staged 200px higher so the subtitles never sit on the character
const sh = (s, e, cam, tin, draw) => shot(s, e, cam, tin, (t, p, lt) => { ctx.save(); ctx.translate(0, -200); draw(t, p, lt); ctx.restore(); });
// 0 · HOOK — the question lands word by word on a punch-in, "listen" snaps the room silent,
//     then thirteen scenes flash past while the count races to ١٣.
const HOOK_W = [[.06, 'تبي'], [.32, 'الله'], [.56, 'يحبّك؟']];
const MONT = 1.84, MSTEP = .12;
shot(0, 3.5, [0, 0, 1.0, 0, 0, 1.0], 'cut', (t) => {
  if (t < MONT) {
    const punch = 1.35 - .35 * eo(prog(t, 0, .9)) + .04 * Math.exp(-Math.max(0, t - .56) * 8), quiet = eo(prog(t, 1.15, 1.35));
    CAM.z = punch; CAM.y = 120;
    layer(.2, () => { sky(NIGHT); stars(t, .9, 1000); });
    layer(1, () => { ctx.save(); ctx.translate(0, -200); glow(540, 1150, 700, GOLD, .55 - .25 * quiet); lightRays(540, 1080, 18, 900, GOLD, .16 * (1 - quiet), t, Math.PI * 2, 0);
      floor(1380, mix(BR, CH, .6)); hero(540, 1560, 430, { f: 1, look: -.35, rim: 1 }); ctx.restore(); });
    if (quiet > 0) { ctx.fillStyle = rgba(CH, .55 * quiet); ctx.fillRect(0, 0, W, H); }
  } else {
    // montage: one frame of each scene, a beat apart
    const j = Math.min(12, Math.floor((t - MONT) / MSTEP)), S = SHOTS[1 + j];
    renderShot(S, lerp(S.s, S.e, .55));
    ctx.fillStyle = rgba(CH, .35); ctx.fillRect(0, 0, W, H);
    const f = 1 - prog(t - MONT - j * MSTEP, 0, .07); if (f > 0) { ctx.fillStyle = rgba(IV, .25 * f); ctx.fillRect(0, 0, W, H); }
  }
});
// 1 · be excellent — he brings a box to an elderly neighbour's lit door
sh(3.5, 6.7, [-40, 0, 1.0, 30, -20, 1.08], 'fade', (t) => {
  const give = eo(prog(t, 4.6, 5.4));
  layer(.3, () => { sky(NIGHT); stars(t, .6); wall(mix(BR, CH, .55), mix(BR, CH, .75), 1400); for (let r = 0; r < 14; r++) for (let c = 0; c < 8; c++) { ctx.fillStyle = rgba(CH, .12); ctx.fillRect(c * 140 + (r % 2) * 70, r * 100, 136, 4); } });
  layer(1, () => { floor(1450, mix(BR, CH, .6)); ctx.fillStyle = mix(BR, IV, .15); ctx.fillRect(560, 1420, 420, 30);
    doorway(640, 1420, 260, 520, 1, 1); win(170, 820, 250, 280, [[0, WARM], [1, GOLD]], null, t); plant(130, 1450, 1.2, 1, t);
    elder(760, 1420, 400, t, {});
    hero(lerp(380, 470, give), 1530, 430, { f: 1, aF: [lerp(.3, 1.35, give), lerp(.5, .15, give)], aB: [lerp(.1, 1.2, give), lerp(.3, .25, give)], hold: (hx, hy) => box(hx + 20, hy - 10, 1.05) }); });
});
// 2 · repent — on his prayer rug, the window going gold
sh(6.7, 10.13, [0, 0, 1.0, -20, -40, 1.1], 'fade', (t) => {
  const d = prog(t, 6.7, 10);
  layer(.3, () => { wall(); win(560, 560, 380, 470, [[0, mix(G, GOLD, .2 + .4 * d)], [1, mix(GOLD, IV, .2 + .4 * d)]], () => { circ(750, 1000 - 160 * d, 60, rgba(IV, .9)); skyline(1030, mix(G, CH, .4), 5, .2); }, t);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(GOLD, .1 + .12 * d); ctx.beginPath(); ctx.moveTo(560, 560); ctx.lineTo(940, 560); ctx.lineTo(760, 1500); ctx.lineTo(80, 1500); ctx.fill(); ctx.restore(); });
  layer(1, () => { floor(1300); P([[180, 1480], [760, 1480], [700, 1330], [240, 1330]], mix(G, CH, .1), rgba(GOLD, .6), 3); for (let i = 0; i < 6; i++) { ctx.fillStyle = rgba(GOLD, .35); ctx.fillRect(250 + i * 80, 1395, 40, 6); }
    hero(400, 1450, 430, { f: 1, pose: 'kneel', aF: [1.15, 1.05], aB: [1.05, 1.1], look: -.15 });
    for (let i = 0; i < 12; i++) { const k = prog(t, 8.7 + i * .1, 10 + i * .1); if (k > 0) circ(560 + (h1(i) - .5) * 200, 1020 - k * 380, 3 + h1(i) * 3, rgba(GOLD, 1 - k)); } });
  layer(1.3, () => motes(t, 25, GOLD, .35, [-200, 300, W + 400, 1500], 4, 2, 10));
});
// 3 · stay pure — wudu at a stone basin, water catching the light
sh(10.13, 13.13, [0, 0, 1.08, 20, -30, 1.0], 'fade', (t) => {
  layer(.3, () => { wall(mix(G, IV, .08), mix(G, CH, .45)); for (let i = 0; i < 9; i++) { ctx.fillStyle = rgba(IV, .05); ctx.fillRect(i * 130, 0, 3, 1300); } win(110, 520, 300, 360, [[0, mix(G, IV, .25)], [1, mix(GOLD, IV, .5)]], null, t); });
  layer(1, () => { floor(1300, mix(G, CH, .5));
    ctx.fillStyle = mix(IV, BR, .3); ctx.fillRect(560, 1180, 420, 120); ctx.fillStyle = mix(IV, BR, .5); ctx.fillRect(560, 1180, 420, 18); ctx.fillStyle = mix(G, CH, .2); ctx.fillRect(590, 1198, 360, 40);
    ctx.fillStyle = mix(BR, GOLD, .4); ctx.fillRect(760, 940, 16, 120); ctx.fillRect(740, 1040, 70, 16); ctx.fillRect(800, 1040, 14, 34);
    const sx = 807, sy = 1074; ctx.strokeStyle = rgba(mix(IV, G, .15), .8); ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + 4, 1170); ctx.stroke();
    for (let i = 0; i < 26; i++) { const age = ((t * 1.4 + h1(i)) % 1), an = -Math.PI / 2 + (h1(i + 3) - .5) * 2.2; circ(sx + Math.cos(an) * age * 110, 1150 + Math.sin(an) * age * 80 + age * age * 120, 3, rgba(IV, (1 - age) * .9)); glow(sx + Math.cos(an) * age * 110, 1150 + Math.sin(an) * age * 80 + age * age * 120, 14, GOLD, (1 - age) * .4 * prog(t, 11.5, 12)); }
    hero(560, 1500, 430, { f: 1, pose: 'bend', aF: [.55, .55], aB: [.45, .7], lean: -.25 }); });
});
// 4 · fear Allah in private — alone at night he returns the extra change to the till
sh(13.13, 16.6, [0, 0, 1.0, 0, -30, 1.1], 'fade', (t) => {
  const put = eo(prog(t, 14.2, 15.0));
  layer(.3, () => { wall(mix(G, CH, .6), CH); win(140, 600, 260, 340, [[0, mix(CH, G, .3)], [1, mix(G, CH, .3)]], () => { stars(t, .7, 1200); moon(330, 680, 22, .8); }, t); });
  layer(1, () => { floor(1320, mix(BR, CH, .7));
    // single lamp over a table, his long shadow on the wall
    ctx.strokeStyle = mix(BR, CH, .5); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(700, -100); ctx.lineTo(700, 720); ctx.stroke(); P([[640, 760], [760, 760], [730, 720], [670, 720]], mix(BR, GOLD, .3)); glow(700, 800, 650, GOLD, .45);
        ctx.fillStyle = mix(BR, CH, .35); ctx.fillRect(560, 1110, 360, 22); ctx.fillRect(580, 1130, 16, 190); ctx.fillRect(884, 1130, 16, 190);
    ctx.fillStyle = mix(BR, CH, .1); ctx.fillRect(760, 1070, 120, 40); ctx.fillStyle = rgba(GOLD, .9); ctx.fillRect(775, 1080, 90, 6);
    hero(470, 1520, 440, { f: 1, aF: [lerp(.3, 1.35, put), lerp(.4, .05, put)], hold: (hx, hy) => { for (let i = 0; i < 3; i++) circ(hx + 12, hy - 6 + i * 6, 12, mix(GOLD, BR, .2 * i)); } }); });
});
// 5 · be patient — rain at the bus stop, he waits under an umbrella
sh(16.6, 20.33, [30, 0, 1.06, -20, 0, 1.0], 'fade', (t) => {
  layer(.2, () => { sky([[0, mix(CH, G, .3)], [1, mix(G, CH, .3)]]); });
  layer(.5, () => { skyline(1250, mix(G, CH, .55), 9, .9); });
  layer(1, () => { floor(1380, mix(CH, G, .35)); for (let i = 0; i < 6; i++) { const x = 100 + i * 180; ctx.fillStyle = rgba(GOLD, .12); ctx.fillRect(x, 1400, 120, 220); }
    for (let i = 0; i < 5; i++) { const x = 80 + i * 230, age = ((t * .8 + h1(i)) % 1); ctx.strokeStyle = rgba(IV, .4 * (1 - age)); ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(x, 1700, 20 + age * 70, (20 + age * 70) * .25, 0, 0, 7); ctx.stroke(); }
    // shelter
    ctx.fillStyle = mix(G, CH, .5); ctx.fillRect(590, 960, 18, 600); ctx.fillRect(560, 940, 460, 26); ctx.fillStyle = rgba(IV, .06); ctx.fillRect(608, 966, 400, 430); ctx.fillStyle = mix(BR, CH, .3); ctx.fillRect(640, 1330, 330, 18);
    hero(430, 1560, 430, { f: 1, aF: [.85, -.9], aB: [.1, .1], look: -.1, hold: (hx, hy) => { ctx.strokeStyle = CH; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(hx - 10, hy - 260); ctx.stroke(); ctx.beginPath(); ctx.moveTo(hx - 210, hy - 230); ctx.quadraticCurveTo(hx - 10, hy - 420, hx + 190, hy - 230); for (let i = 4; i >= 0; i--) ctx.quadraticCurveTo(hx - 210 + (i + .5) * 80, hy - 200, hx - 210 + i * 80, hy - 230); ctx.closePath(); ctx.fillStyle = mix(G, CH, .15); ctx.fill(); ctx.strokeStyle = rgba(GOLD, .7); ctx.lineWidth = 3; ctx.stroke(); } });
    rain(t, 1); });
  layer(1.3, () => { const k = prog(t, 18.9, 19.6); glow(540, 700, 600, GOLD, .25 * k); });
});
// 6 · do your part, then rely on Him — at his desk late, then the dawn comes in
sh(20.33, 23.7, [0, 0, 1.0, 30, -20, 1.08], 'fade', (t) => {
  const dawn = eo(prog(t, 22.1, 23.3));
  layer(.3, () => { wall(mix(G, CH, .5), mix(G, CH, .75)); win(560, 520, 380, 420, [[0, mix(mix(CH, G, .3), GOLD, dawn * .6)], [1, mix(mix(G, CH, .2), IV, dawn * .6)]], () => { skyline(940, mix(G, CH, .5), 13, .6 * (1 - dawn)); }, t);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(GOLD, .16 * dawn); ctx.beginPath(); ctx.moveTo(560, 520); ctx.lineTo(940, 520); ctx.lineTo(700, 1500); ctx.lineTo(0, 1500); ctx.fill(); ctx.restore(); });
  layer(1, () => { floor(1320); P([[160, 1600], [960, 1600], [900, 1480], [220, 1480]], mix(BR, CH, .25), rgba(GOLD, .4), 3);
    ctx.fillStyle = mix(BR, CH, .3); ctx.fillRect(470, 1160, 470, 22); ctx.fillRect(490, 1180, 18, 330); ctx.fillRect(900, 1180, 18, 330);
    ctx.fillStyle = mix(CH, G, .2); P([[600, 1160], [760, 1160], [740, 1060], [620, 1060]], mix(CH, G, .3)); glow(690, 1100, 120, IV, .25 * (1 - dawn));
    ctx.fillStyle = mix(G, GOLD, .1); ctx.fillRect(820, 1110, 44, 50); for (let i = 0; i < 3; i++) { ctx.strokeStyle = rgba(IV, .4); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(832 + i * 10, 1100); ctx.quadraticCurveTo(822 + i * 10 + Math.sin(t * 3 + i) * 10, 1060, 838 + i * 10, 1020 - ((t * 30) % 20)); ctx.stroke(); }
    ctx.fillStyle = mix(BR, CH, .5); ctx.fillRect(250, 1150, 18, 360); ctx.fillRect(250, 1300, 200, 20);
    hero(330, 1510, 430, { f: 1, pose: 'sit', aF: [1.25, -.1], aB: [1.15, -.05], lean: .1, look: dawn * -.25 }); });
});
// 7 · be just — he gives two children exactly equal shares
sh(23.7, 26.93, [0, 0, 1.06, 0, -20, 1.0], 'fade', (t) => {
  const k = eo(prog(t, 24.4, 25.2));
  layer(.2, () => { sky(DUSK); circ(820, 640, 70, rgba(IV, .9)); glow(820, 640, 400, GOLD, .4); });
  layer(.5, () => { ctx.fillStyle = mix(G, BR, .35); ctx.beginPath(); ctx.moveTo(-100, 1300); for (let x = -100; x <= W + 100; x += 30) ctx.lineTo(x, 1180 - 60 * Math.sin(x * .006 + 1)); ctx.lineTo(W + 100, 1300); ctx.fill(); [[140, .9], [940, 1]].forEach(([x, s]) => palm(x, 1260, s, mix(G, CH, .3), t)); });
  layer(1, () => { floor(1300, mix(BR, GOLD, .2));
    kid(230, 1560, 260, mix(G, IV, .3), t); kid(850, 1560, 270, mix(BR, IV, .25), t);
    hero(540, 1560, 440, { f: 1, aF: [1.45, 0], aB: [1.45, 0], hold: (hx, hy) => { circ(hx + 26, hy, 22, mix(GOLD, BR, .25)); }, holdB: (hx, hy) => { } });
    // the back arm reaches the other way: mirror a second hero arm for symmetry
    ctx.save(); ctx.translate(1080, 0); ctx.scale(-1, 1); ctx.strokeStyle = IV; ctx.lineWidth = 440 * .056; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(545, 1560 - 440 * .8 + 8); ctx.lineTo(545 + 140 * lerp(.8, 1, k), 1560 - 440 * .66); ctx.lineTo(545 + 270 * lerp(.8, 1, k), 1560 - 440 * .64); ctx.stroke(); circ(545 + 280 * lerp(.8, 1, k), 1560 - 440 * .64, 11, SK); circ(545 + 300 * lerp(.8, 1, k), 1560 - 440 * .64, 22, mix(GOLD, BR, .25)); ctx.restore();
    if (k > 0) { ctx.strokeStyle = rgba(GOLD, .8 * k); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(250, 1040); ctx.lineTo(830, 1040); ctx.moveTo(540, 1040); ctx.lineTo(540, 1000); ctx.stroke(); P([[250, 1040], [230, 1070], [270, 1070]], rgba(GOLD, .6 * k)); P([[830, 1040], [810, 1070], [850, 1070]], rgba(GOLD, .6 * k)); } });
});
// 8 · follow the Prophet ﷺ — a lantern path to the mosque; he walks it
sh(26.93, 30.3, [0, 0, 1.0, 0, -80, 1.18], 'fade', (t) => {
  const w = prog(t, 26.93, 30.3);
  layer(.2, () => { sky(NIGHT); stars(t, 1, 1000); moon(220, 420, 34, .9); });
  layer(.5, () => { mosque(540, 1150, .85, .4 + .6 * prog(t, 29.1, 29.8)); [[140, .8], [940, .85]].forEach(([x, s]) => palm(x, 1180, s, mix(G, CH, .6), t)); });
  layer(1, () => { ctx.fillStyle = mix(BR, CH, .55); ctx.fillRect(-200, 1150, W + 400, 900); ctx.fillStyle = mix(BR, GOLD, .25); ctx.beginPath(); ctx.moveTo(500, 1160); ctx.lineTo(580, 1160); ctx.lineTo(1000, H + 100); ctx.lineTo(80, H + 100); ctx.fill();
    for (let i = 0; i < 7; i++) { const k = i / 6, y = lerp(1820, 1190, Math.pow(k, .6)), sp = lerp(460, 50, Math.pow(k, .6)); lantern(540 - sp, y, lerp(1, .25, k), t); lantern(540 + sp, y, lerp(1, .25, k), t); }
    const y = lerp(1760, 1500, w), h = lerp(470, 330, w); hero(540, y, h, { f: 1, pose: 'walk', ph: t * 5, aF: [Math.sin(t * 5) * .3, .2], aB: [-Math.sin(t * 5) * .3, .2], rim: 0 }); });
});
// 9 · be gentle with people — he walks an old man slowly, arm in arm
sh(30.3, 33.4, [0, 0, 1.0, -30, -10, 1.06], 'fade', (t) => {
  const w = prog(t, 30.3, 33.4);
  layer(.2, () => { sky(DUSK); glow(800, 900, 600, GOLD, .4); });
  layer(.5, () => { ctx.fillStyle = mix(G, BR, .3); for (let i = 0; i < 6; i++) { const x = i * 220 - 60 + (t * 10) % 220 * 0; ctx.beginPath(); ctx.ellipse(x, 1080, 120, 150, 0, 0, 7); ctx.fill(); ctx.fillRect(x - 10, 1080, 20, 200); } });
  layer(1, () => { floor(1280, mix(BR, GOLD, .15)); ctx.fillStyle = mix(BR, CH, .3); ctx.fillRect(780, 1420, 220, 18); ctx.fillRect(790, 1436, 12, 80); ctx.fillRect(980, 1436, 12, 80);
    const x = lerp(260, 460, w); elder(x + 150, 1560, 380, t, { walk: t * 2.5 });
    hero(x, 1560, 440, { f: 1, pose: 'walk', ph: t * 2.5, aF: [.9, .5], aB: [.05, .1], look: .25, hold: (hx, hy) => box(hx + 10, hy + 30, .6, mix(G, GOLD, .2)) }); });
  layer(1.3, () => motes(t, 25, GOLD, .4, [-200, 300, W + 400, 1500], 4, 3, 10));
});
// 10 · keep at it, even if little — the window cycles day and night; each day he waters the same plant
sh(33.4, 36.86, [0, 0, 1.0, 0, -20, 1.12], 'fade', (t) => {
  const cyc = (t - 33.4) / 1.15, dl = .5 + .5 * Math.sin(cyc * Math.PI * 2 - Math.PI / 2), grow = prog(t, 33.6, 36.6);
  layer(.3, () => { wall(); win(480, 560, 440, 480, [[0, mix(mix(CH, G, .3), mix(G, IV, .45), dl)], [1, mix(mix(G, CH, .3), mix(GOLD, IV, .55), dl)]], () => { const a = cyc * Math.PI * 2; circ(700 + Math.cos(a - Math.PI / 2) * 160, 1000 + Math.sin(a - Math.PI / 2) * 300, 40, rgba(IV, .9)); stars(t, 1 - dl, 1100); }, t);
    ctx.font = '700 40px Messiri'; ctx.textAlign = 'center'; ctx.fillStyle = rgba(GOLD, .8); });
  layer(1, () => { floor(1320); ctx.fillStyle = mix(BR, CH, .2); ctx.fillRect(480, 1040, 440, 40); plant(790, 1040, 1.5, grow, t);
    const pour = .5 + .5 * Math.sin(cyc * Math.PI * 2); hero(420, 1520, 430, { f: 1, aF: [1.2, .1 * pour], hold: (hx, hy) => { ctx.fillStyle = mix(G, GOLD, .3); ctx.fillRect(hx - 10, hy - 30, 70, 50); ctx.strokeStyle = mix(G, GOLD, .3); ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(hx + 60, hy - 20); ctx.lineTo(hx + 130, hy - 60 + 30 * pour); ctx.stroke();
      for (let i = 0; i < 8; i++) { const a2 = ((t * 2 + i / 8) % 1); circ(hx + 130 + a2 * 70, hy - 60 + 30 * pour + a2 * a2 * 200, 3, rgba(IV, (1 - a2) * pour)); } } });
    // a tally of days on the sill
    const days = Math.floor(cyc) + 1; for (let i = 0; i < days; i++) { ctx.fillStyle = rgba(GOLD, .8); ctx.fillRect(520 + i * 22, 1060, 6, 14); } });
});
// 11 · do good in secret — at night he leaves a bag at a door, knocks, and slips away
sh(36.86, 39.7, [0, 0, 1.0, 0, 0, 1.06], 'fade', (t) => {
  const leave = prog(t, 37.8, 39.5);
  layer(.2, () => { sky(NIGHT); stars(t, .8, 900); moon(240, 380, 30, .9); });
  layer(1, () => { wall(mix(BR, CH, .55), mix(BR, CH, .8), 1450); floor(1450, mix(BR, CH, .65)); doorway(560, 1450, 240, 500, 0, .2); glow(680, 1400, 160, GOLD, .25);
    ctx.fillStyle = rgba(GOLD, .5 * prog(t, 39, 39.6)); ctx.fillRect(564, 1440, 232, 10);
    ctx.fillStyle = mix(BR, GOLD, .35); P([[620, 1450], [700, 1450], [690, 1360], [630, 1360]], mix(BR, GOLD, .35)); ctx.fillStyle = mix(G, IV, .2); ctx.fillRect(640, 1335, 10, 30); circ(672, 1345, 18, mix(GOLD, BR, .3));
    const x = lerp(470, 120, eio(leave)); hero(x, 1560, 430, { f: leave > .05 ? -1 : 1, pose: leave > .05 ? 'walk' : 'stand', ph: t * 6, aF: leave > .05 ? [Math.sin(t * 6) * .3, .2] : [1.5, .7], aB: [-.1, .1], rim: 0 });
    if (leave < .05) { const k = prog(t, 37.0, 37.7); if (k > 0 && k < 1) for (let i = 0; i < 2; i++) { ctx.strokeStyle = rgba(GOLD, 1 - k); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(560, 1200, 20 + k * 40 + i * 14, -.6, .6); ctx.stroke(); } } });
});
// 12 · say subhan Allah wa bihamdih — walking home at sunset, misbaha in hand, beads of light trailing
sh(39.7, 43.22, [0, 0, 1.0, 0, -20, 1.06], 'fade', (t) => {
  layer(.2, () => { sky(DUSK); circ(540, 1080, 120, rgba(IV, .9)); glow(540, 1080, 700, GOLD, .5); });
  layer(.5, () => skyline(1220, mix(G, BR, .3), 17, .3));
  layer(1, () => { floor(1260, mix(BR, GOLD, .2)); ctx.fillStyle = mix(G, CH, .4); [120, 960].forEach(x => { ctx.fillRect(x, 900, 14, 420); glow(x + 7, 900, 120, GOLD, .5); circ(x + 7, 900, 14, WARM); });
    hero(540, 1560, 440, { f: 1, pose: 'walk', ph: t * 3.5, aF: [.55, .9], aB: [-.15, .1], hold: (hx, hy) => { for (let i = 0; i < 11; i++) { const a = i / 11 * Math.PI * 2; circ(hx + 8 + Math.cos(a) * 14, hy + 22 + Math.sin(a) * 20, 4, GOLD); } } });
    for (let i = 0; i < 16; i++) { const age = ((t * .5 + i / 16) % 1); circ(540 + 120 - age * 500, 1250 - age * 420 + Math.sin(age * 9 + i) * 20, 5 * (1 - age), rgba(GOLD, (1 - age) * .9)); } });
});
// 13 · share this — his hand, the phone, and the light flying out to many windows
sh(43.22, 46.3, [0, 0, 1.0, 0, 0, 1.06], 'fade', (t) => {
  const send = prog(t, 44.3, 46.2);
  layer(.2, () => { sky(NIGHT); stars(t, .8, 900); });
  layer(.5, () => { skyline(1100, mix(G, CH, .55), 21, .4); for (let i = 0; i < 18; i++) { const k = prog(send, i / 22, i / 22 + .2); if (k <= 0) continue; const x = 40 + h1(i) * 1000, y = 820 + h1(i + 4) * 260; glow(x, y, 50, GOLD, k); circ(x, y, 6, rgba(IV, k)); } });
  layer(1, () => { // the hand and phone, close up
    ctx.save(); ctx.translate(560, 1380); ctx.rotate(-.12);
    ctx.fillStyle = IV; ctx.beginPath(); ctx.moveTo(-60, 600); ctx.lineTo(-90, 140); ctx.lineTo(110, 140); ctx.lineTo(120, 600); ctx.fill(); ctx.fillStyle = SK; ctx.beginPath(); ctx.ellipse(10, 120, 110, 80, 0, 0, 7); ctx.fill();
    ctx.fillStyle = CH; ctx.fillRect(-110, -280, 230, 420); ctx.fillStyle = mix(G, CH, .1); ctx.fillRect(-96, -262, 202, 384); glow(5, -70, 200, GOLD, .25);
    ctx.strokeStyle = GOLD; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(5, -70, 50, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-15, -60); ctx.lineTo(25, -85); ctx.moveTo(10, -95); ctx.lineTo(28, -86); ctx.lineTo(18, -68); ctx.stroke();
    for (let i = 0; i < 4; i++) { ctx.fillStyle = SK; ctx.beginPath(); ctx.ellipse(-110 + i * 6, -40 + i * 45, 26, 18, .3, 0, 7); ctx.fill(); } ctx.beginPath(); ctx.ellipse(118, 30, 22, 50, -.3, 0, 7); ctx.fill();
    ctx.restore();
    for (let i = 0; i < 18; i++) { const k = prog(send, i / 22 - .12, i / 22 + .1); if (k <= 0 || k >= 1) continue; const tx = 40 + h1(i) * 1000, ty = 820 + h1(i + 4) * 260, x = lerp(560, tx, eo(k)), y = lerp(1300, ty, eo(k)) - Math.sin(k * Math.PI) * 200; glow(x, y, 40, GOLD, .9); circ(x, y, 5, IV); } });
});
// outro · the alley again, every lantern lit; fade out
sh(46.3, 48.75, [0, 0, 1.0, 0, 80, 1.12], 'fade', (t) => {
  layer(.2, () => { sky(NIGHT); stars(t, 1, 1000); moon(820, 420, 40, .9); });
  layer(.5, () => skyline(1250, mix(G, CH, .6), 3, .9));
  layer(1, () => { floor(1380, mix(BR, CH, .6)); for (let i = 0; i < 9; i++) { const k = i / 8; lantern(lerp(120, 960, k), 1180 - Math.sin(k * Math.PI) * 90, .8, t); }
    hero(540, 1560, 430, { f: -1, pose: 'walk', ph: t * 4, aF: [Math.sin(t * 4) * .3, .2], aB: [-Math.sin(t * 4) * .3, .2] }); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1500], 4, 5, 14));
});

/* ===================== words: bottom subtitles (our identity) ===================== */
const IT = [
  [3.52, 5.08, 6.65, 'كن *مُحسنًا* في كلّ شيء', 'Be excellent in everything —', 'إِنَّ اللَّهَ يُحِبُّ *الْمُحْسِنِينَ*', 'Allah loves those who do good.', 'البقرة ١٩٥', 1],
  [6.72, 8.68, 10.1, 'كلّما أخطأت.. ارجع و*تُب*', 'Every time you slip, return and repent —', 'إِنَّ اللَّهَ يُحِبُّ *التَّوَّابِينَ*', 'Allah loves those who turn back to Him.', 'البقرة ٢٢٢', 1],
  [10.16, 11.52, 13.1, 'خلّك دائمًا *طاهر*', 'Stay always pure —', 'وَيُحِبُّ *الْمُتَطَهِّرِينَ*', 'and He loves those who purify themselves.', 'البقرة ٢٢٢', 1],
  [13.16, 15.12, 16.55, 'اتّقِ الله في *السرّ* والعلن', 'Fear Allah in private and in public —', 'إِنَّ اللَّهَ يُحِبُّ *الْمُتَّقِينَ*', 'Allah loves the God-conscious.', 'التوبة ٤', 1],
  [16.64, 18.84, 20.3, '*اصبر*.. ولا تشكُ إلا لله', 'Be patient, and complain to none but Allah —', 'وَاللَّهُ يُحِبُّ *الصَّابِرِينَ*', 'Allah loves the patient.', 'آل عمران ١٤٦', 1],
  [20.36, 22.16, 23.7, 'سوِّ اللي عليك.. و*توكّل*', 'Do your part, then rely on Him —', 'إِنَّ اللَّهَ يُحِبُّ *الْمُتَوَكِّلِينَ*', 'Allah loves those who rely on Him.', 'آل عمران ١٥٩', 1],
  [23.72, 25.5, 26.9, '*اعدل*.. حتى مع اللي تكرهه', 'Be just, even with those you dislike —', 'إِنَّ اللَّهَ يُحِبُّ *الْمُقْسِطِينَ*', 'Allah loves the just.', 'المائدة ٤٢', 1],
  [26.96, 29.2, 30.3, '*اتّبع* النبيّ ﷺ', 'Follow the Prophet ﷺ —', 'فَاتَّبِعُونِي *يُحْبِبْكُمُ* اللَّهُ', '“…follow me, and Allah will love you.”', 'آل عمران ٣١', 1],
  [30.32, 31.4, 33.38, '*ارفق* بالناس', 'Be gentle with people —', 'إنّ الله رفيقٌ يحبّ *الرِّفق*', 'Allah is Gentle and loves gentleness.', 'متفق عليه', 0],
  [33.44, 34.88, 36.85, '*داوم*.. ولو على القليل', 'Keep at it, even if it is little —', 'أحبّ الأعمال إلى الله *أدومُها*', 'the deeds Allah loves most are the most constant.', 'متفق عليه', 0],
  [36.88, 38.16, 39.7, 'اعمل الخير *بالسرّ*', 'Do good in secret —', 'إنّ الله يحبّ العبدَ *الخفيّ*', 'Allah loves the hidden servant.', 'رواه مسلم', 0],
  [39.72, 41.84, 43.2, 'قل: سبحان الله *وبحمده*', 'Say: Subḥān Allāh wa biḥamdih —', 'أحبّ *الكلام* إلى الله', 'the words most beloved to Allah.', 'رواه مسلم', 0],
  [43.24, 44.32, 46.3, '*انشر* هذا الفيديو', 'And share this video —', 'ولك *مثلُ* أجرِ من يعمل به', 'yours is the reward of whoever acts on it.', 'رواه مسلم', 0],
];
IT.forEach(([a, b, e, ar1, en1, ar2, en2, src, q]) => { SUBS.push([a, b - .06, ar1, en1, [a + .3]]); SUBS.push([b, e, ar2, en2, [b + .35], !!q]); });

// top: the count (a gold medallion and a 13-step rule), the source tag, and the opening title
window.overlay = t => {
  ctx.save(); ctx.textAlign = 'center';
  // hook text
  if (t < 3.5) {
    ctx.direction = 'rtl'; ctx.textBaseline = 'alphabetic';
    if (t < MONT) {
      const quiet = eo(prog(t, 1.15, 1.35));
      ctx.fillStyle = vgrad(0, 900, [[0, rgba(CH, .7)], [1, rgba(CH, 0)]]); ctx.fillRect(0, 0, W, 900);
      HOOK_W.forEach(([at, w], i) => { const k = prog(t, at, at + .16); if (k <= 0) return; const sc = lerp(1.9, 1, eo(k)), y = [330, 330, 520][i], x = i === 2 ? 540 : (i === 0 ? 700 : 400);
        ctx.save(); ctx.globalAlpha = Math.min(1, k * 2) * (1 - .75 * quiet); ctx.translate(x, y); ctx.scale(sc, sc); ctx.textAlign = 'center';
        ctx.font = `700 ${i === 2 ? 190 : 130}px Amiri`; ctx.fillStyle = i === 2 ? GOLD : IV; if (i === 2) { ctx.shadowColor = rgba(GOLD, .8); ctx.shadowBlur = 40; } ctx.fillText(w, 0, 0); ctx.restore(); });
      const q = prog(t, 1.18, 1.3); if (q > 0) { ctx.save(); ctx.textAlign = 'center'; ctx.globalAlpha = q; ctx.font = '700 64px PlexAr'; ctx.fillStyle = IV; ctx.fillText('اسمع..', 540, 760);
        for (let r = 0; r < 3; r++) { const k = prog(t, 1.2 + r * .12, 1.75 + r * .12); if (k > 0 && k < 1) { ctx.strokeStyle = rgba(GOLD, 1 - k); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(540, 740, 60 + k * 260, 0, 7); ctx.stroke(); } } ctx.restore(); }
    } else {
      const j = Math.min(12, Math.floor((t - MONT) / MSTEP)), pop = 1 - prog(t - MONT - j * MSTEP, 0, .1);
      ctx.fillStyle = vgrad(0, 1000, [[0, rgba(CH, .8)], [1, rgba(CH, 0)]]); ctx.fillRect(0, 0, W, 1000);
      ctx.save(); ctx.textAlign = 'center'; ctx.translate(540, 470); ctx.scale(1 + .12 * pop, 1 + .12 * pop);
      ctx.font = '700 300px PlexAr'; ctx.fillStyle = j === 12 ? GOLD : IV; ctx.shadowColor = rgba(GOLD, .7); ctx.shadowBlur = j === 12 ? 50 : 20; ctx.fillText(String(j + 1).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]), 0, 0); ctx.restore();
      ctx.textAlign = 'center'; ctx.font = '700 70px PlexAr'; ctx.fillStyle = IV; ctx.fillText('شيئًا يحبّها الله', 540, 620);
      const d = prog(t, 2.72, 2.86); if (d > 0) { ctx.save(); ctx.translate(540, 745); ctx.scale(lerp(1.6, 1, eo(d)), lerp(1.6, 1, eo(d))); ctx.globalAlpha = d; ctx.font = '700 64px PlexAr'; const tw = ctx.measureText('في دقيقة').width + 60; ctx.fillStyle = GOLD; ctx.fillRect(-tw / 2, -62, tw, 86); ctx.fillStyle = CH; ctx.fillText('في دقيقة', 0, 0); ctx.restore(); }
    }
  }
  // counter
  let k = -1; IT.forEach((it, i) => { if (t >= it[0] - .05 && t < 46.3) k = i; });
  if (k >= 0) { const it = IT[k], a = eo(prog(t, 3.4, 3.9)) * (1 - prog(t, 46.2, 46.6)), pop = Math.exp(-Math.max(0, t - it[0]) * 5);
    ctx.globalAlpha = a; ctx.fillStyle = vgrad(0, 380, [[0, rgba(CH, .6)], [1, rgba(CH, 0)]]); ctx.fillRect(0, 0, W, 380);
    for (let i = 0; i < 13; i++) { const x = 540 + (i - 6) * 56, on = i <= k; ctx.fillStyle = on ? GOLD : rgba(IV, .25); ctx.fillRect(x - 20, 300, 40, on && i === k ? 6 : 4); }
    ctx.strokeStyle = GOLD; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(540, 215, 52 + 6 * pop, 0, 7); ctx.stroke(); ctx.strokeStyle = rgba(GOLD, .4); ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(540, 215, 62 + 6 * pop, 0, 7); ctx.stroke();
    ctx.fillStyle = rgba(CH, .5); ctx.beginPath(); ctx.arc(540, 215, 50, 0, 7); ctx.fill();
    ctx.font = `700 ${54 + 10 * pop}px PlexAr`; ctx.fillStyle = IV; ctx.textBaseline = 'middle'; ctx.fillText(String(k + 1).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]), 540, 218); ctx.textBaseline = 'alphabetic';
    // source tag above the subtitle
    const sa = eo(prog(t, it[1] + .1, it[1] + .5)) * (1 - prog(t, it[2] - .1, it[2] + .1)); if (sa > 0) { ctx.globalAlpha = a * sa; ctx.direction = 'rtl'; ctx.font = '500 32px PlexAr'; const tw = ctx.measureText(it[7]).width + 50; ctx.fillStyle = rgba(CH, .6); ctx.fillRect(540 - tw / 2, 1392, tw, 50); ctx.strokeStyle = rgba(GOLD, .6); ctx.lineWidth = 1.5; ctx.strokeRect(540 - tw / 2, 1392, tw, 50); ctx.fillStyle = GOLD; ctx.fillText(it[7], 540, 1428); } }
  ctx.restore();
};
boot();
