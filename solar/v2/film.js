import * as Wd from './world.js';
const { THREE, renderer, camera, out, studio, sun, hemi, S } = Wd;
const W = 1080, H = 1920;
const YEL = '#FCCD5A', ORA = '#F39A1E', RUST = '#A8412A', CREAM = '#FFF4DC', DARK = '#1C0C06', WHITE = '#FFFFFF';
const TL = window.TL, SEGS = TL.segs;
window.DURATION = TL.total;
const cv = document.getElementById('c'), ctx = cv.getContext('2d');

/* ---------- math ---------- */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, s, e) => clamp((t - s) / (e - s));
const eo = x => 1 - Math.pow(1 - clamp(x), 3);
const eio = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const eb = x => { const c = 1.7; x = clamp(x); return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
const pop = (t, at, d = .45) => eb(prog(t, at, at + d));
const WT = (i, j) => SEGS[i].words[Math.min(j, SEGS[i].words.length - 1)][0];
const SC = SEGS.map((s, i) => i === 0 ? 0 : s.start - .35); SC.push(TL.total);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

/* ---------- 2D helpers ---------- */
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function circ(x, y, r, fill) { ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, 7); ctx.fillStyle = fill; ctx.fill(); }
function txt(s, x, y, size, col = WHITE, weight = 800, align = 'center', dir = 'rtl', shadow = 0) {
  ctx.font = `${weight} ${size}px Cairo`; ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.direction = dir;
  if (shadow) { ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = shadow; ctx.shadowOffsetY = shadow / 4; }
  ctx.fillStyle = col; ctx.fillText(s, x, y); ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
}
function tw(s, size, weight = 800) { ctx.font = `${weight} ${size}px Cairo`; return ctx.measureText(s).width; }
function at(x, y, s, a, fn, rot = 0) { if (a <= 0 || s <= 0) return; ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.globalAlpha *= clamp(a); fn(); ctx.restore(); }
function shadowed(fn, blur = 30) { ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.45)'; ctx.shadowBlur = blur; ctx.shadowOffsetY = 10; fn(); ctx.restore(); }
function glass(x, y, w, h, r, a = .62) {
  shadowed(() => { rr(x, y, w, h, r); ctx.fillStyle = `rgba(22,10,4,${a})`; ctx.fill(); });
  rr(x, y, w, h, r); ctx.strokeStyle = 'rgba(255,230,180,.22)'; ctx.lineWidth = 2; ctx.stroke();
}
function scrims(k) {
  let g = ctx.createLinearGradient(0, 0, 0, 560); g.addColorStop(0, 'rgba(10,4,2,.72)'); g.addColorStop(1, 'rgba(10,4,2,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, 560);
  g = ctx.createLinearGradient(0, 1250, 0, H); g.addColorStop(0, 'rgba(10,4,2,0)'); g.addColorStop(1, 'rgba(10,4,2,.8)'); ctx.fillStyle = g; ctx.fillRect(0, 1250, W, H - 1250);
}
const LOGO = Wd.LOGO_IMG;
function logo(x, y, size, a = 1) { if (!LOGO.naturalWidth) return; at(x, y, 1, a, () => ctx.drawImage(LOGO, -size / 2, -size / 2 * LOGO.naturalHeight / LOGO.naturalWidth, size, size * LOGO.naturalHeight / LOGO.naturalWidth)); }
function logoBadge(x, y, r, a, t) {
  if (r < 1) return;
  at(x, y, 1, a, () => {
    const g = ctx.createRadialGradient(0, 0, r * .8, 0, 0, r * 2.1); g.addColorStop(0, 'rgba(252,205,90,.55)'); g.addColorStop(1, 'rgba(252,205,90,0)'); ctx.fillStyle = g; ctx.fillRect(-r * 2.2, -r * 2.2, r * 4.4, r * 4.4);
    ctx.save(); ctx.rotate(t * .25);
    for (let i = 0; i < 28; i++) { ctx.rotate(Math.PI * 2 / 28); ctx.beginPath(); ctx.moveTo(-r * .06, -r * 1.06); ctx.lineTo(0, -r * (i % 2 ? 1.22 : 1.32)); ctx.lineTo(r * .06, -r * 1.06); ctx.closePath(); ctx.fillStyle = i % 2 ? ORA : YEL; ctx.fill(); }
    ctx.restore();
    shadowed(() => circ(0, 0, r, WHITE), 40);
    logo(0, r * .03, r * 1.55);
  });
}
/* headline: kicker + big title with animated underline */
function headline(t, t0, title, kicker = null, y = 300) {
  const p = eo(prog(t, t0, t0 + .55)), a = prog(t, t0, t0 + .3);
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  if (kicker) {
    const kw = tw(kicker, 40, 800) + 56;
    at(W / 2, y - 92 + (1 - p) * 30, 1, 1, () => { rr(-kw / 2, -32, kw, 64, 32); ctx.fillStyle = YEL; ctx.fill(); txt(kicker, 0, 3, 40, DARK, 800); });
  }
  at(W / 2, y + (1 - p) * 40, 1, 1, () => txt(title, 0, 0, 86, WHITE, 900, 'center', 'rtl', 24));
  const uw = tw(title, 86, 900) * eo(prog(t, t0 + .25, t0 + .8));
  rr(W / 2 - uw / 2, y + 62, uw, 10, 5); ctx.fillStyle = ORA; ctx.fill();
  ctx.restore();
}

/* ---------- subtitles ---------- */
const SUB_Y = 1600, SUB_SIZE = 54, SUB_MAX = 880;
const NUM = '07735906888', NUMJ = 5;
let LAY = null;
function buildLay() {
  return SEGS.map((s, i) => {
    let toks = window.LINES[i].split(/\s+/);
    if (i === 8) toks = ['اتصل', 'بنا', 'الآن', 'على', 'الرقم:', NUM];
    const rows = [[]]; let wsum = 0; const sp = 16;
    toks.forEach((tk, j) => {
      const w = tw(tk, SUB_SIZE, 800);
      if (wsum + w > SUB_MAX && rows[rows.length - 1].length) { rows.push([]); wsum = 0; }
      rows[rows.length - 1].push({ tk, w, j }); wsum += w + sp;
    });
    const outw = [];
    rows.forEach((r, ri) => { const total = r.reduce((a, b) => a + b.w, 0) + sp * (r.length - 1); let x = W / 2 + total / 2; r.forEach(o => { outw.push({ ...o, x: x - o.w / 2, row: ri }); x -= o.w + sp; }); });
    return { words: outw, rows: rows.length };
  });
}
function subtitles(t) {
  if (!LAY) LAY = buildLay();
  const i = SEGS.findIndex((s, k) => t >= s.start - .05 && t < (k < 9 ? SEGS[k + 1].start - .05 : TL.total));
  if (i < 0) return;
  const seg = SEGS[i], L = LAY[i], end = seg.start + seg.dur;
  const fade = (1 - prog(t, end + .1, end + .3) * (i < 9 ? 1 : 0)) * prog(t, seg.start - .05, seg.start + .1);
  if (fade <= 0) return;
  const lh = SUB_SIZE * 1.5, top = SUB_Y - (L.rows - 1) * lh / 2, ph = L.rows * lh + 36;
  ctx.save(); ctx.globalAlpha = fade;
  glass(64, top - lh / 2 - 18, W - 128, ph, 30, .7);
  rr(W - 64 - 10, top - lh / 2 - 18 + 20, 10, ph - 40, 5); ctx.fillStyle = YEL; ctx.fill();
  const digits = i === 8 ? seg.words.slice(NUMJ).filter(w => t >= w[0]).length : 0;
  L.words.forEach(o => {
    const w = seg.words[o.j]; if (!w) return;
    const st = w[0]; const en = (seg.words[o.j + 1] || [end])[0];
    if (t < st - .04) return;
    if (i === 8 && o.j === NUMJ) { txt(NUM.slice(0, digits), o.x + o.w / 2, top + o.row * lh + 3, SUB_SIZE, t < end ? YEL : WHITE, 900, 'right', 'ltr'); return; }
    const s = eb(prog(t, st - .04, st + .18));
    at(o.x, top + o.row * lh, lerp(.7, 1, s), prog(t, st - .04, st + .08), () => txt(o.tk, 0, 3, SUB_SIZE, t < en ? YEL : WHITE, 800));
  });
  ctx.restore();
}

/* ---------- camera ---------- */
function cam(p0, p1, t0, t1, u, fov = 56) {
  const e = eio(u);
  camera.position.lerpVectors(p0, p1, e); camera.lookAt(V3().lerpVectors(t0, t1, e));
  if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
}
function sunFrom(el, az) { return V3(Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)); }
function setLight(preset, dir, center = V3(0, 0, 0), k = 1) {
  const P = Wd.PRESETS[preset];
  Wd.setSky(preset, dir, k);
  sun.color.set(P.sun); sun.intensity = P.sunI * k * clamp(dir.y * 6 + .2);
  sun.position.copy(center).addScaledVector(dir, 80); sun.target.position.copy(center); sun.target.updateMatrixWorld();
  hemi.intensity = P.hemi[0]; hemi.color.set(P.hemi[1]); hemi.groundColor.set(P.hemi[2]);
  out.environment = Wd.ENV[preset]; out.environmentIntensity = P.env;
  out.fog.color.set(P.hor);
  renderer.toneMappingExposure = P.exp;
}
function lights(on) {
  Wd.litMats.forEach(m => m.emissiveIntensity = on * 2.2);
  Wd.glowLights.forEach(l => l.intensity = on * 6);
}
function panelsInstalled(f, t) {
  Wd.roofPanels.forEach(({ p, base }, i) => {
    const q = clamp(f * 10 - i);
    p.visible = q > 0;
    p.position.set(base.x, base.y + (1 - eo(q)) * 7, base.z);
  });
}
function resetOut() {
  lights(0); Wd.lampMat.emissiveIntensity = 0; Wd.lampLight.intensity = 0;
  Wd.smoke.forEach(s => s.material.opacity = 0); Wd.pins.forEach(p => p.visible = false);
  panelsInstalled(1); Wd.generator.position.x = -13; Wd.van.visible = false;
}

/* ---------- scenes: 3D setup + 2D overlay ---------- */
const SCN = [];

// 1 — night, power cut, generator
SCN[0] = {
  set(t, u) {
    resetOut(); panelsInstalled(0);
    setLight('night', V3(-.3, .6, .5).normalize(), V3(0, 0, 0));
    sun.intensity = .35; sun.color.set('#8fa6ff');
    const cut = WT(0, 2) + .2, gen = WT(0, 4) - .2;
    const on = t < cut ? 1 : (t < cut + .45 ? (Math.sin(t * 70) > 0 ? 1 : .15) : 0);
    lights(on); Wd.lampMat.emissiveIntensity = on * 3; Wd.lampLight.intensity = on * 18;
    const shake = t > gen ? Math.sin(t * 50) * .012 : 0;
    Wd.generator.position.x = -13 + shake;
    Wd.smoke.forEach((s, i) => {
      const k = ((t * .45 + i / 16) % 1), go = t > gen ? 1 : .25;
      s.position.set(-11.9 + k * 1.6 + Math.sin(k * 5 + i) * .3, 3.5 + k * 5, 9.4 + Math.cos(i) * .3 * k);
      s.scale.setScalar(.5 + k * 3.2); s.material.opacity = (1 - k) * .45 * go;
    });
    if (t < gen) cam(V3(7, 1.7, 26), V3(4, 2.2, 21), V3(-1, 3.6, 3), V3(-1, 3.8, 3), prog(t, 0, gen));
    else cam(V3(-6, 1.6, 17), V3(-8.5, 1.9, 15.2), V3(-12.5, 2.4, 9.4), V3(-12, 2.8, 9.4), prog(t, gen, SC[1]));
    return Wd.out;
  },
  draw(t) {
    const cut = WT(0, 2) + .2, gen = WT(0, 4) - .2;
    if (t < gen) headline(t, .3, 'انقطاع الكهرباء؟', 'كل صيف نفس القصة');
    else {
      headline(t, gen, 'فواتير المولّدة؟', 'كل شهر تزيد');
      const p = pop(t, gen + .35, .55), amt = Math.round(lerp(40, 165, eo(prog(t, gen + .6, gen + 2.6))) / 5) * 5;
      at(W / 2 + 150, 930, p, p, () => {
        shadowed(() => { rr(-250, -230, 500, 460, 26); ctx.fillStyle = '#fbfaf6'; ctx.fill(); });
        rr(-250, -230, 500, 92, [26, 26, 0, 0]); ctx.fillStyle = '#2b2f36'; ctx.fill();
        txt('فاتورة المولّدة', 0, -184, 44, WHITE, 800);
        const rows = [['الاشتراك', '10 أمبير'], ['الشهر', 'تموز'], ['سعر الأمبير', `${(amt / 10).toFixed(1)} ألف`]];
        rows.forEach(([a, b], k) => { txt(a, 210, -90 + k * 62, 34, '#555', 700, 'right'); txt(b, -210, -90 + k * 62, 34, '#222', 800, 'left'); ctx.fillStyle = '#e3e0d8'; ctx.fillRect(-210, -60 + k * 62, 420, 2); });
        txt('المجموع', 210, 150, 38, '#222', 800, 'right');
        txt(`${amt},000 د.ع`, -210, 150, 52, '#d7261e', 900, 'left');
      }, -.04);
    }
  }
};

// 2 — dawn: the solution, brand reveal
SCN[1] = {
  set(t, u) {
    resetOut(); panelsInstalled(0);
    const el = lerp(-.04, .16, eo(prog(t, SC[1], SC[1] + 4)));
    setLight('dawn', sunFrom(el, Math.PI + .25), V3(0, 0, 0));
    cam(V3(-3, 8.5, 34), V3(-2, 10.5, 30), V3(0, 8, -60), V3(0, 9.5, -60), u);
    return Wd.out;
  },
  draw(t) {
    const brand = WT(1, 4) - .15;
    if (t < brand) headline(t, SC[1] + .2, 'الحل صار قريب منك', 'مع شروق الشمس');
    const p = pop(t, brand, .7), a = prog(t, brand, brand + .25);
    logoBadge(W / 2, 760, 230 * p, a, t);
    at(W / 2, 1120, lerp(.7, 1, pop(t, brand + .35)), prog(t, brand + .35, brand + .55), () => txt('البيت السعيد', 0, 0, 132, YEL, 1000, 'center', 'rtl', 30));
    at(W / 2, 1255, 1, prog(t, brand + .7, brand + 1), () => { const w = tw('للطاقة الشمسية', 62, 800) + 90; shadowed(() => { rr(-w / 2, -50, w, 100, 50); ctx.fillStyle = ORA; ctx.fill(); }); txt('للطاقة الشمسية', 0, 4, 62, WHITE, 800); });
  }
};

// 3 — install on the roof
SCN[2] = {
  set(t, u) {
    resetOut();
    panelsInstalled(prog(t, SC[2] + .5, WT(2, 4) + .3));
    setLight('day', sunFrom(.85, .45), V3(0, 0, 0));
    lights(prog(t, WT(2, 4) + .3, WT(2, 4) + .6) * .5);
    const a0 = .25, a1 = -.55, r = 19, ang = lerp(a0, a1, eio(u));
    camera.position.set(Math.sin(ang) * r, 15.5 - u * 2, Math.cos(ang) * r + 2); camera.lookAt(0, 6.2, -.5);
    if (camera.fov !== 56) { camera.fov = 56; camera.updateProjectionMatrix(); }
    return Wd.out;
  },
  draw(t) {
    headline(t, SC[2] + .15, 'نصمّم ونركّب منظومتك', 'حسب احتياجك');
    const items = [['بيوت', 'home', WT(2, 5)], ['محلّات', 'shop', WT(2, 6)], ['مشاريع', 'factory', WT(2, 7)]];
    items.forEach(([lab, k, tt], j) => {
      const x = W - 200 - j * 340, p = pop(t, tt - .12);
      at(x, 1335, p, p, () => {
        glass(-150, -62, 300, 124, 62, .72);
        circ(85, 0, 44, YEL); icon(k, 85, 0);
        txt(lab, -30, 3, 46, WHITE, 800);
      });
    });
  }
};
function icon(k, x, y) {
  ctx.save(); ctx.translate(x, y); ctx.fillStyle = RUST; ctx.strokeStyle = RUST; ctx.lineWidth = 7; ctx.lineJoin = 'round';
  if (k === 'home') { ctx.beginPath(); ctx.moveTo(-24, -2); ctx.lineTo(0, -24); ctx.lineTo(24, -2); ctx.stroke(); ctx.fillRect(-16, -4, 32, 26); }
  if (k === 'shop') { ctx.fillRect(-24, -22, 48, 12); ctx.fillRect(-19, -6, 38, 28); ctx.fillStyle = YEL; ctx.fillRect(-6, 5, 12, 17); }
  if (k === 'factory') { ctx.beginPath(); ctx.moveTo(-24, 22); ctx.lineTo(-24, -4); ctx.lineTo(-10, 4); ctx.lineTo(-10, -4); ctx.lineTo(4, 4); ctx.lineTo(4, -22); ctx.lineTo(14, -22); ctx.lineTo(14, 4); ctx.lineTo(24, 4); ctx.lineTo(24, 22); ctx.closePath(); ctx.fill(); }
  ctx.restore();
}

// 4 — brands (studio, panel close-up)
function studioSet(mode) {
  S.wall.visible = mode !== 'panel' && mode !== 'phone';
  S.panel.visible = S.stand.visible = mode !== 'phone';
  S.phone.visible = mode === 'phone';
  if (mode === 'panel') { S.panel.position.set(0, 1.05, 0); S.stand.position.set(0, 0, 0); }
  else { S.panel.position.set(-1.25, 1.05, -.1); S.stand.position.set(-1.25, 0, -.1); }
}
SCN[3] = {
  set(t, u) {
    studioSet('panel');
    cam(V3(-1.3, 1.6, 1.5), V3(1.1, 1.25, 1.6), V3(0, 1.0, 0), V3(0, 1.1, 0), u, 50);
    return studio;
  },
  draw(t) {
    headline(t, SC[3] + .15, 'أفضل الماركات', 'ألواح • إنفرترات • بطاريات');
    const brands = [['JINKO', 'جينكو', 4], ['Felicity', 'فلستي', 5], ['Growatt', 'كروات', 6], ['Deye', 'ديا', 7]];
    brands.forEach(([en, ar, wi], j) => {
      const col = j % 2, row = Math.floor(j / 2), x = W / 2 + (col ? -228 : 228), y = 1000 + row * 200, p = pop(t, WT(3, wi) - .12);
      at(x, y, p, p, () => {
        shadowed(() => { rr(-208, -84, 416, 168, 26); ctx.fillStyle = WHITE; ctx.fill(); });
        rr(-208, 50, 416, 34, [0, 0, 26, 26]); ctx.fillStyle = YEL; ctx.fill();
        txt(en, 0, -14, 66, RUST, 900, 'center', 'ltr'); txt(ar, 0, 68, 28, DARK, 800);
      });
    });
    const p = pop(t, WT(3, 8) - .1);
    at(W / 2, 1400, p, p, () => { const s = '+ وكل الماركات المعروفة'; const w = tw(s, 52, 800) + 80; shadowed(() => { rr(-w / 2, -48, w, 96, 48); ctx.fillStyle = ORA; ctx.fill(); }); txt(s, 0, 4, 52, WHITE, 800); });
  }
};

// 5 — warranty & maintenance (inverter + battery)
SCN[4] = {
  set(t, u) {
    studioSet('wall');
    cam(V3(1.8, 1.5, 2.6), V3(.6, 1.4, 2.3), V3(.05, 1.3, -.5), V3(.1, 1.3, -.5), u, 50);
    return studio;
  },
  draw(t) {
    const t0 = SC[4];
    const p = pop(t, t0 + .1, .6);
    at(W / 2, 330, p, p, () => shieldIcon(t, prog(t, t0 + .4, t0 + 1.1)));
    at(W / 2, 560, lerp(.7, 1, pop(t, WT(4, 1) - .2)), prog(t, WT(4, 1) - .2, WT(4, 1)), () => txt('ضمان حقيقي', 0, 0, 96, WHITE, 1000, 'center', 'rtl', 26));
    const q = pop(t, WT(4, 2) - .1);
    at(W / 2, 1330, q, q, () => {
      glass(-380, -72, 760, 144, 72, .72);
      gear(270, 0, 40, t * 1.5, YEL); gear(215, 30, 22, -t * 2.7, ORA);
      txt('صيانة مستمرة بعد التركيب', -40, 3, 48, WHITE, 800);
    });
  }
};
function shieldIcon(t, k) {
  ctx.save();
  const g = ctx.createRadialGradient(0, 0, 40, 0, 0, 220); g.addColorStop(0, 'rgba(252,205,90,.5)'); g.addColorStop(1, 'rgba(252,205,90,0)'); ctx.fillStyle = g; ctx.fillRect(-220, -220, 440, 440);
  ctx.scale(.62, .62);
  ctx.beginPath(); ctx.moveTo(0, -200); ctx.bezierCurveTo(90, -150, 140, -160, 170, -165); ctx.bezierCurveTo(175, 40, 120, 150, 0, 215); ctx.bezierCurveTo(-120, 150, -175, 40, -170, -165); ctx.bezierCurveTo(-140, -160, -90, -150, 0, -200); ctx.closePath();
  const sg = ctx.createLinearGradient(0, -200, 0, 215); sg.addColorStop(0, '#FFE08A'); sg.addColorStop(1, ORA);
  ctx.shadowColor = 'rgba(0,0,0,.4)'; ctx.shadowBlur = 30; ctx.fillStyle = sg; ctx.fill(); ctx.shadowBlur = 0;
  ctx.lineWidth = 14; ctx.strokeStyle = '#fff5d8'; ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-75, 5);
  if (k < .4) ctx.lineTo(lerp(-75, -20, k / .4), lerp(5, 65, k / .4)); else { ctx.lineTo(-20, 65); ctx.lineTo(lerp(-20, 90, (k - .4) / .6), lerp(65, -70, (k - .4) / .6)); }
  if (k > 0) { ctx.strokeStyle = RUST; ctx.lineWidth = 34; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); }
  ctx.restore();
}
function gear(x, y, r, a, col) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.beginPath();
  for (let i = 0; i < 20; i++) { const an = i * Math.PI / 10, R = i % 2 ? r : r * 1.25; ctx.lineTo(Math.cos(an - .13) * R, Math.sin(an - .13) * R); ctx.lineTo(Math.cos(an + .13) * R, Math.sin(an + .13) * R); }
  ctx.closePath(); ctx.fillStyle = col; ctx.fill(); circ(0, 0, r * .42, '#2a140a'); ctx.restore();
}

// 6 — payment (studio wide)
SCN[5] = {
  set(t, u) {
    studioSet('wide');
    cam(V3(-.2, 1.7, 4.3), V3(.3, 1.5, 3.7), V3(-.4, 1.0, -.4), V3(-.3, 1.0, -.4), u, 52);
    return studio;
  },
  draw(t) {
    headline(t, SC[5] + .15, 'الدفع على راحتك', 'بدون تعقيد');
    const cards = [['كاش', 'نقداً', 'cash', WT(5, 3), W / 2 + 225], ['أقساط', 'دفعات شهرية', 'cal', WT(5, 5), W / 2 - 225]];
    cards.forEach(([lab, sub, k, tt, x], j) => {
      const p = eo(prog(t, tt - .25, tt + .25)), y = 1060 + (1 - p) * 700;
      at(x, y, 1, p, () => {
        shadowed(() => { rr(-200, -240, 400, 480, 38); const g = ctx.createLinearGradient(0, -240, 0, 240); g.addColorStop(0, j ? '#ffb347' : '#ffe08a'); g.addColorStop(1, j ? ORA : YEL); ctx.fillStyle = g; ctx.fill(); });
        if (k === 'cash') for (let n = 0; n < 3; n++) at(0, -70 - n * 18, 1, 1, () => { rr(-125, -58, 250, 116, 12); ctx.fillStyle = n === 2 ? '#2f8f5b' : '#257248'; ctx.fill(); rr(-110, -44, 220, 88, 8); ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.lineWidth = 3; ctx.stroke(); circ(0, 0, 30, 'rgba(255,255,255,.4)'); }, (n - 1) * .07);
        else { rr(-115, -175, 230, 205, 18); ctx.fillStyle = WHITE; ctx.fill(); rr(-115, -175, 230, 56, [18, 18, 0, 0]); ctx.fillStyle = RUST; ctx.fill(); for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { rr(-95 + c * 50, -103 + r * 42, 36, 30, 5); ctx.fillStyle = (r * 4 + c) < Math.floor((t - tt + 1) * 7) % 13 ? ORA : '#eee'; ctx.fill(); } }
        txt(lab, 0, 120, 100, j ? WHITE : DARK, 1000); txt(sub, 0, 195, 34, j ? '#fff3dc' : '#5a3a1a', 700);
      });
    });
    const p = pop(t, WT(5, 4));
    at(W / 2, 1060, p, p, () => { shadowed(() => circ(0, 0, 58, DARK)); txt('أو', 0, 4, 50, YEL, 900); });
  }
};

// 7 — branches (aerial drone over town)
SCN[6] = {
  set(t, u) {
    resetOut();
    setLight('day', sunFrom(.8, .6), V3(0, 0, 0));
    const tms = [6, 7, 8, 9].map(j => WT(6, j) - .15);
    Wd.pins.forEach((p, k) => {
      p.visible = t > tms[k];
      const q = eb(prog(t, tms[k], tms[k] + .6));
      p.scale.setScalar(Math.max(.001, q * 2.1)); p.position.y = 12 + Math.sin(t * 2.4 + k) * .6;
      const rk = (t * .8 + k * .3) % 1; p.userData.ring.scale.setScalar(1 + rk * 2.5); p.userData.ring.material.opacity = 1 - rk;
    });
    cam(V3(8, 70, 52), V3(-5, 66, 44), V3(0, 0, -16), V3(0, 0, -16), u);
    return Wd.out;
  },
  draw(t) {
    headline(t, SC[6] + .15, 'مقرّنا في صلاح الدين', 'فروعنا قريبة منك');
    const names = ['الضلوعية', 'سامرّاء', 'المعتصم', 'الإسحاقي'], tms = [6, 7, 8, 9].map(j => WT(6, j) - .15);
    camera.updateMatrixWorld();
    Wd.pins.forEach((p, k) => {
      if (!p.visible) return;
      const v = p.position.clone(); v.y += 4.6 * p.scale.y; v.project(camera);
      const lw = tw(names[k], 50, 900) + 70, x = clamp((v.x * .5 + .5) * W, lw / 2 + 30, W - lw / 2 - 30), y = Math.max(470, (-v.y * .5 + .5) * H - 40), a = pop(t, tms[k] + .15, .5);
      at(x, y, a, a, () => { const w = lw; glass(-w / 2, -42, w, 84, 42, .78); txt(names[k], 0, 3, 50, WHITE, 900); ctx.beginPath(); ctx.moveTo(-14, 41); ctx.lineTo(0, 60); ctx.lineTo(14, 41); ctx.fillStyle = 'rgba(22,10,4,.78)'; ctx.fill(); });
    });
  }
};

// 8 — van drives: all provinces
SCN[7] = {
  set(t, u) {
    resetOut(); Wd.van.visible = true;
    const vx = lerp(-34, -2, u);
    Wd.van.position.x = vx; Wd.van.wheels.forEach(w => w.rotation.z = -vx / .42);
    setLight('gold', sunFrom(.32, -1.2), V3(vx, 0, 12));
    camera.position.set(vx + 4 - u * 2, 1.7, 26); camera.lookAt(vx + .3, 2.2, 12.6);
    if (camera.fov !== 50) { camera.fov = 50; camera.updateProjectionMatrix(); }
    return Wd.out;
  },
  draw(t) {
    headline(t, SC[7] + .15, 'نركّب بكل محافظات العراق', 'من الشمال للجنوب');
    const gov = ['بغداد', 'البصرة', 'نينوى', 'أربيل', 'النجف', 'كربلاء', 'بابل', 'ديالى', 'الأنبار', 'كركوك', 'واسط', 'ميسان', 'ذي قار', 'المثنى', 'الديوانية', 'دهوك', 'السليمانية', 'صلاح الدين'];
    for (let r = 0; r < 2; r++) {
      const y = 480 + r * 92, dir = r ? 1 : -1, sp = 110 + r * 30, list = gov.slice(r * 9, r * 9 + 9);
      const ws = list.map(g => tw(g, 42, 800) + 56), rowW = ws.reduce((a, b) => a + b + 18, 0);
      const off = ((t * sp * dir) % rowW + rowW) % rowW;
      ctx.save(); ctx.globalAlpha = prog(t, SC[7] + .3 + r * .15, SC[7] + .7 + r * .15);
      for (let rep = -1; rep < 3; rep++) { let cx = off + rep * rowW - rowW; list.forEach((g, k) => { if (cx > -300 && cx < W + 50) { glass(cx, y - 36, ws[k], 72, 36, r ? .55 : .75); if (r) { rr(cx, y - 36, ws[k], 72, 36); ctx.fillStyle = 'rgba(243,154,30,.85)'; ctx.fill(); } txt(g, cx + ws[k] / 2, y + 2, 42, WHITE, 800); } cx += ws[k] + 18; }); }
      ctx.restore();
    }
  }
};

// 9 — call: phone close-up
function drawScreen(t) {
  const c = S.screen.userData.canvas, g = c.getContext('2d'), w = c.width, h = c.height;
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2a1208'); gr.addColorStop(1, '#0d0603'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = '#fff'; g.font = '600 30px Cairo'; g.textAlign = 'left'; g.direction = 'ltr'; g.fillText('9:41', 40, 54); g.textAlign = 'right'; g.fillText('▮▮▮ 100%', w - 36, 54);
  g.save(); g.translate(w / 2, 300); const pr = 1 + Math.sin(t * 5) * .03;
  for (let k = 0; k < 3; k++) { const q = (t * .9 + k / 3) % 1; g.beginPath(); g.arc(0, 0, 130 + q * 90, 0, 7); g.strokeStyle = `rgba(252,205,90,${(1 - q) * .6})`; g.lineWidth = 6; g.stroke(); }
  g.beginPath(); g.arc(0, 0, 125 * pr, 0, 7); g.fillStyle = '#fff'; g.fill();
  if (LOGO.naturalWidth) g.drawImage(LOGO, -95, -94, 190, 187);
  g.restore();
  g.textAlign = 'center'; g.direction = 'rtl'; g.fillStyle = '#FCCD5A'; g.font = '900 56px Cairo'; g.fillText('البيت السعيد', w / 2, 520);
  g.fillStyle = '#e8dccb'; g.font = '600 32px Cairo'; g.fillText('للطاقة الشمسية', w / 2, 570);
  const n = SEGS[8].words.slice(NUMJ).filter(x => t >= x[0]).length;
  g.direction = 'ltr'; g.fillStyle = '#fff'; g.font = '800 62px Cairo'; g.fillText(NUM.slice(0, n) + (n < 11 ? '_' : ''), w / 2, 690);
  g.direction = 'rtl'; g.fillStyle = '#b9a58c'; g.font = '600 32px Cairo'; g.fillText(n >= 11 ? 'جاري الاتصال...' : 'إدخال الرقم', w / 2, 750);
  for (const [x, col, ic] of [[w / 2 - 150, '#e5483b', 'end'], [w / 2 + 150, '#34c759', 'call']]) { g.beginPath(); g.arc(x, 980, 62, 0, 7); g.fillStyle = col; g.fill(); g.save(); g.translate(x, 980); g.rotate(ic === 'end' ? 2.4 : .3); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-30, -12, 60, 24, 12); g.fill(); g.restore(); }
  S.screen.needsUpdate = true;
}
SCN[8] = {
  set(t, u) {
    studioSet('phone');
    drawScreen(t);
    S.phone.position.set(0, 1.3, 0); S.phone.rotation.set(-.08 + Math.sin(t * .8) * .03, lerp(.35, -.2, eio(u)), lerp(-.06, .04, u));
    cam(V3(.02, 1.322, .37), V3(-.01, 1.318, .33), V3(0, 1.318, 0), V3(0, 1.318, 0), u, 45);
    return studio;
  },
  draw(t) {
    headline(t, SC[8] + .15, 'اتصل بنا الآن', 'للحجز والاستفسار', 310);
  }
};

// 10 — outro: golden-hour house with panels
SCN[9] = {
  set(t, u) {
    resetOut(); lights(.6); Wd.lampMat.emissiveIntensity = 1.5; Wd.lampLight.intensity = 6;
    setLight('gold', sunFrom(.28, .9), V3(0, 0, 0));
    cam(V3(-9, 2.2, 27), V3(-4, 7, 24), V3(0, 5, 0), V3(0, 6.5, 0), u);
    return Wd.out;
  },
  draw(t) {
    const t0 = SC[9];
    ctx.fillStyle = `rgba(15,6,2,${.35 * prog(t, t0 + .2, t0 + 1)})`; ctx.fillRect(0, 0, W, H);
    logoBadge(W / 2, 560, 200 * pop(t, t0 + .15, .7), 1, t);
    at(W / 2, 880, lerp(.7, 1, pop(t, t0 + .45)), prog(t, t0 + .45, t0 + .65), () => txt('البيت السعيد', 0, 0, 128, YEL, 1000, 'center', 'rtl', 30));
    at(W / 2, 995, 1, prog(t, t0 + .75, t0 + 1.05), () => txt('للطاقة الشمسية', 0, 0, 58, WHITE, 800, 'center', 'rtl', 16));
    const s = WT(9, 2) - .1, p = pop(t, s);
    at(W / 2, 1110, p, p, () => { const m = 'خلّي بيتك سعيد بطاقة الشمس'; const w = tw(m, 50, 800) + 90; shadowed(() => { rr(-w / 2, -46, w, 92, 46); ctx.fillStyle = ORA; ctx.fill(); }); txt(m, 0, 4, 50, WHITE, 800); });
    const q = pop(t, s + .7);
    at(W / 2, 1240, q, q, () => { shadowed(() => { rr(-330, -56, 660, 112, 56); ctx.fillStyle = WHITE; ctx.fill(); }); circ(-262, 0, 40, YEL); ctx.save(); ctx.translate(-262, 0); ctx.rotate(-.6); ctx.fillStyle = RUST; ctx.beginPath(); ctx.roundRect(-8, -24, 16, 48, 8); ctx.fill(); ctx.fillRect(-14, -26, 22, 12); ctx.fillRect(-14, 14, 22, 12); ctx.restore(); txt('07735906888', 30, 6, 68, RUST, 900, 'center', 'ltr'); });
    const r = prog(t, s + 1.3, s + 1.8);
    at(W / 2, 1370, 1, r, () => txt('الضلوعية • سامرّاء • المعتصم • الإسحاقي', 0, 0, 38, CREAM, 700, 'center', 'rtl', 12));
  }
};

/* ---------- transitions: warm light-leak flash ---------- */
function flash(t) {
  for (let k = 1; k < 10; k++) {
    const B = SC[k], p = prog(t, B - .3, B + .3);
    if (p <= 0 || p >= 1) continue;
    const a = Math.sin(p * Math.PI);
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const x = lerp(-200, W + 200, p);
    const g = ctx.createRadialGradient(x, H * .45, 0, x, H * .45, 1100); g.addColorStop(0, `rgba(255,200,110,${a})`); g.addColorStop(.5, `rgba(243,120,30,${a * .6})`); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    ctx.fillStyle = `rgba(255,236,200,${Math.max(0, a - .55) * 1.6})`; ctx.fillRect(0, 0, W, H);
  }
}

/* ---------- main ---------- */
function render(t) {
  let k = 0; while (k < 9 && t >= SC[k + 1]) k++;
  const u = prog(t, SC[k], SC[k + 1]);
  const scene = SCN[k].set(t, u);
  renderer.render(scene, camera);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  ctx.drawImage(renderer.domElement, 0, 0, W, H);
  // subtle vignette
  const vg = ctx.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * .75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.35)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  scrims(k);
  SCN[k].draw(t);
  if (k !== 1 && k !== 9) { logo(96, 120, 104); txt('البيت السعيد', 162, 120, 38, CREAM, 800, 'left', 'rtl', 10); }
  subtitles(t);
  flash(t);
  const f = Math.max(1 - prog(t, 0, .4), prog(t, TL.total - .6, TL.total));
  if (f > 0) { ctx.fillStyle = `rgba(0,0,0,${f})`; ctx.fillRect(0, 0, W, H); }
}
window.render = render;
window.ready = (async () => {
  await Promise.all([document.fonts.load('800 60px Cairo'), document.fonts.load('900 60px Cairo'), document.fonts.load('1000 60px Cairo'), new Promise(r => LOGO.complete ? r() : (LOGO.onload = r))]);
  Wd.buildVan(); Wd.buildEnvs(); LAY = null;
  return true;
})();
if (!location.search.includes('render')) window.ready.then(() => { const st = performance.now(); (function loop() { render(((performance.now() - st) / 1000) % TL.total); requestAnimationFrame(loop); })(); });
