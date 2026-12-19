/* البيت السعيد للطاقة الشمسية — reel 1080x1920 */
const W = 1080, H = 1920;
const YEL = '#FCCD5A', ORA = '#F39A1E', RUST = '#A8412A', CREAM = '#FFF4DC', DARK = '#1C0C06', NAVY = '#16233B', WHITE = '#FFFFFF';
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const TL = window.TL, SEGS = TL.segs;
window.DURATION = TL.total;

/* ---------- math ---------- */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, s, e) => clamp((t - s) / (e - s));
const eo = x => 1 - Math.pow(1 - x, 3);
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const eb = x => { const c = 1.9; x = clamp(x); return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const pop = (t, at, d = .45) => eb(prog(t, at, at + d));

/* word time helper: start of word j of segment i */
const WT = (i, j) => SEGS[i].words[Math.min(j, SEGS[i].words.length - 1)][0];
const SC = SEGS.map((s, i) => i === 0 ? 0 : s.start - .3);   // scene starts
SC.push(TL.total);

/* ---------- primitives ---------- */
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function circ(x, y, r, fill) { ctx.beginPath(); ctx.arc(x, y, Math.max(0, r), 0, 7); ctx.fillStyle = fill; ctx.fill(); }
function glow(x, y, r, col, a = 1) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); ctx.restore();
}
function txt(s, x, y, size, col = WHITE, weight = 800, align = 'center', dir = 'rtl') {
  ctx.font = `${weight} ${size}px Cairo`; ctx.textAlign = align; ctx.textBaseline = 'middle';
  ctx.direction = dir; ctx.fillStyle = col; ctx.fillText(s, x, y);
}
function tw(s, size, weight = 800) { ctx.font = `${weight} ${size}px Cairo`; return ctx.measureText(s).width; }
function at(x, y, s, a, fn, rot = 0) {
  if (a <= 0 || s <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.globalAlpha *= clamp(a); fn(); ctx.restore();
}
function stroke(col, lw) { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); }

/* headline: yellow word pill + white text, pops in */
function headline(t, t0, a, b = null, y = 330) {
  const p = pop(t, t0, .5);
  at(W / 2, y, lerp(.6, 1, p), prog(t, t0, t0 + .2), () => {
    const w = tw(a, 84, 900) + 90;
    rr(-w / 2, -62, w, 124, 62); ctx.fillStyle = YEL; ctx.fill();
    txt(a, 0, 4, 84, DARK, 900);
  });
  if (b) {
    const q = pop(t, t0 + .2, .5);
    at(W / 2, y + 120, lerp(.6, 1, q), prog(t, t0 + .2, t0 + .4), () => txt(b, 0, 0, 62, WHITE, 800));
  }
}

/* ---------- background ---------- */
function bg(t, night = 0) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, night ? '#0E1424' : '#5A1F0C');
  g.addColorStop(.55, night ? '#151018' : '#2A0F06');
  g.addColorStop(1, night ? '#08070A' : '#140603');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // drifting sun dust
  for (let i = 0; i < 46; i++) {
    const x = (hash(i) * W + t * (12 + hash(i + 9) * 25)) % W;
    const y = (hash(i + 3) * H - t * (20 + hash(i + 5) * 40)) % H;
    const yy = y < 0 ? y + H : y;
    circ(x, yy, 2 + hash(i + 7) * 4, night ? 'rgba(150,170,220,.18)' : `rgba(252,205,90,${.12 + hash(i + 2) * .25})`);
  }
  // soft rays from top corner
  if (!night) {
    ctx.save(); ctx.translate(W * .85, -80); ctx.rotate(t * .05);
    for (let i = 0; i < 12; i++) {
      ctx.rotate(Math.PI / 6); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-90, 2400); ctx.lineTo(90, 2400); ctx.closePath();
      ctx.fillStyle = 'rgba(252,205,90,.035)'; ctx.fill();
    }
    ctx.restore();
    glow(W * .85, -80, 900, 'rgba(243,154,30,.35)');
  }
}

/* ---------- illustrations ---------- */
function sun(x, y, r, t, a = 1) {
  ctx.save(); ctx.globalAlpha *= a;
  glow(x, y, r * 3.2, 'rgba(252,205,90,.55)');
  ctx.translate(x, y); ctx.rotate(t * .4);
  for (let i = 0; i < 16; i++) {
    ctx.rotate(Math.PI / 8); ctx.beginPath(); ctx.moveTo(-r * .16, -r * 1.12); ctx.lineTo(0, -r * (1.55 + .12 * Math.sin(t * 4 + i))); ctx.lineTo(r * .16, -r * 1.12); ctx.closePath();
    ctx.fillStyle = ORA; ctx.fill();
  }
  circ(0, 0, r, YEL); circ(0, 0, r * .78, '#FFDC7A');
  ctx.restore();
}

function house(x, y, s, lit, t, panels = 0) {
  at(x, y, s, 1, () => {
    // shadow
    ctx.beginPath(); ctx.ellipse(0, 250, 330, 30, 0, 0, 7); ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fill();
    // body
    rr(-250, -40, 500, 290, 18); ctx.fillStyle = CREAM; ctx.fill();
    // door
    rr(-55, 100, 110, 150, 14); ctx.fillStyle = RUST; ctx.fill(); circ(30, 180, 8, YEL);
    // windows
    for (const wx of [-170, 110]) {
      rr(wx, 30, 80, 80, 10); ctx.fillStyle = lit > .5 ? YEL : '#2B2E3A'; ctx.fill();
      if (lit > .5) glow(wx + 40, 70, 120, 'rgba(252,205,90,.6)', lit);
      ctx.fillStyle = CREAM; ctx.fillRect(wx + 37, 30, 6, 80); ctx.fillRect(wx, 67, 80, 6);
    }
    // roof
    ctx.beginPath(); ctx.moveTo(-320, -20); ctx.lineTo(0, -250); ctx.lineTo(320, -20);
    stroke(RUST, 60);
    // solar panels on right slope
    for (let i = 0; i < 6; i++) {
      const p = clamp(panels * 6 - i);
      if (p <= 0) continue;
      const side = i < 3 ? 1 : -1, k = i % 3, d = 95 + k * 95;
      const px = side * (.812 * d + .584 * 40), py = -250 + .584 * d - .812 * 40;
      const drop = (1 - eo(p)) * -260;
      at(px, py + drop, 1, p, () => panel(0, 0, 88, 48), side * .62);
    }
  });
}
function panel(x, y, w, h) {
  rr(x - w / 2, y - h / 2, w, h, 4); ctx.fillStyle = NAVY; ctx.fill();
  ctx.strokeStyle = '#6E8DC4'; ctx.lineWidth = 2;
  for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.moveTo(x - w / 2 + w * i / 4, y - h / 2); ctx.lineTo(x - w / 2 + w * i / 4, y + h / 2); ctx.stroke(); }
  ctx.beginPath(); ctx.moveTo(x - w / 2, y); ctx.lineTo(x + w / 2, y); ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,.22)'; ctx.beginPath(); ctx.moveTo(x - w / 2, y - h / 2); ctx.lineTo(x - w / 2 + w * .35, y - h / 2); ctx.lineTo(x - w / 2, y + h * .1); ctx.closePath(); ctx.fill();
}
function bigPanel(x, y, s, t) {
  at(x, y, s, 1, () => {
    rr(-260, -170, 520, 340, 18); ctx.fillStyle = '#C9D3E6'; ctx.fill();
    rr(-245, -155, 490, 310, 10); ctx.fillStyle = NAVY; ctx.fill();
    ctx.strokeStyle = '#4C6BA6'; ctx.lineWidth = 4;
    for (let i = 1; i < 6; i++) { ctx.beginPath(); ctx.moveTo(-245 + 490 * i / 6, -155); ctx.lineTo(-245 + 490 * i / 6, 155); ctx.stroke(); }
    for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.moveTo(-245, -155 + 310 * i / 4); ctx.lineTo(245, -155 + 310 * i / 4); ctx.stroke(); }
    const sx = ((t * 260) % 1100) - 550;
    ctx.save(); rr(-245, -155, 490, 310, 10); ctx.clip();
    ctx.fillStyle = 'rgba(255,255,255,.25)'; ctx.beginPath(); ctx.moveTo(sx, -160); ctx.lineTo(sx + 90, -160); ctx.lineTo(sx - 60, 160); ctx.lineTo(sx - 150, 160); ctx.closePath(); ctx.fill();
    ctx.restore();
  });
}

function bulb(x, y, s, on, t) {
  at(x, y, s, 1, () => {
    ctx.beginPath(); ctx.moveTo(0, -400); ctx.lineTo(0, -95); stroke('#555', 5);
    if (on > 0) glow(0, 0, 260, 'rgba(252,205,90,.7)', on);
    circ(0, 0, 85, on > .5 ? YEL : '#3A3C46');
    rr(-38, -112, 76, 40, 8); ctx.fillStyle = '#888'; ctx.fill();
    ctx.beginPath(); ctx.moveTo(-25, 10); ctx.lineTo(-10, -25); ctx.lineTo(10, 10); ctx.lineTo(25, -25); stroke(on > .5 ? ORA : '#666', 6);
  });
}

function generator(x, y, s, t, shake) {
  const jx = Math.sin(t * 60) * 4 * shake, jy = Math.cos(t * 53) * 3 * shake;
  at(x + jx, y + jy, s, 1, () => {
    rr(-170, -110, 340, 220, 20); ctx.fillStyle = '#5B6470'; ctx.fill();
    rr(-150, -90, 300, 180, 12); ctx.fillStyle = '#3B424C'; ctx.fill();
    for (let i = 0; i < 5; i++) { rr(-120 + i * 50, -60, 30, 120, 6); ctx.fillStyle = '#2A2F36'; ctx.fill(); }
    rr(-190, 110, 80, 26, 8); ctx.fillStyle = '#222'; ctx.fill(); rr(110, 110, 80, 26, 8); ctx.fill();
    rr(100, -160, 30, 60, 6); ctx.fillStyle = '#444'; ctx.fill();
    // smoke
    for (let i = 0; i < 6; i++) {
      const k = ((t * .8 + i / 6) % 1);
      circ(115 + k * 60 + Math.sin(k * 6 + i) * 15, -170 - k * 260, 22 + k * 55, `rgba(120,120,120,${.45 * (1 - k)})`);
    }
  });
}

function bill(x, y, s, t, a, amount) {
  at(x, y, s, a, () => {
    rr(-150, -190, 300, 380, 18); ctx.fillStyle = WHITE; ctx.fill();
    txt('فاتورة المولدة', 0, -135, 38, DARK, 800);
    for (let i = 0; i < 4; i++) { rr(-110, -80 + i * 42, 220 - (i % 2) * 70, 14, 7); ctx.fillStyle = '#DDD'; ctx.fill(); }
    txt(amount, 0, 120, 54, '#D7261E', 900, 'center', 'ltr');
  }, -.08);
}

function icon(kind, x, y, s, a = 1, t = 0) {
  at(x, y, s, a, () => {
    circ(0, 0, 90, YEL);
    ctx.fillStyle = RUST; ctx.strokeStyle = RUST;
    if (kind === 'home') { ctx.beginPath(); ctx.moveTo(-50, -5); ctx.lineTo(0, -48); ctx.lineTo(50, -5); stroke(RUST, 12); rr(-34, -10, 68, 55, 6); ctx.fill(); }
    if (kind === 'shop') { rr(-48, -40, 96, 26, 6); ctx.fill(); rr(-40, -10, 80, 55, 6); ctx.fill(); rr(-12, 10, 24, 35, 3); ctx.fillStyle = YEL; ctx.fill(); }
    if (kind === 'factory') { ctx.beginPath(); ctx.moveTo(-50, 45); ctx.lineTo(-50, -10); ctx.lineTo(-20, 5); ctx.lineTo(-20, -10); ctx.lineTo(10, 5); ctx.lineTo(10, -45); ctx.lineTo(30, -45); ctx.lineTo(30, 5); ctx.lineTo(50, 5); ctx.lineTo(50, 45); ctx.closePath(); ctx.fill(); }
  });
}

function shield(x, y, s, t, p) {
  at(x, y, s, 1, () => {
    glow(0, 0, 330, 'rgba(252,205,90,.35)');
    ctx.beginPath(); ctx.moveTo(0, -200); ctx.bezierCurveTo(90, -150, 140, -160, 170, -165); ctx.bezierCurveTo(175, 40, 120, 150, 0, 215); ctx.bezierCurveTo(-120, 150, -175, 40, -170, -165); ctx.bezierCurveTo(-140, -160, -90, -150, 0, -200); ctx.closePath();
    ctx.fillStyle = YEL; ctx.fill(); ctx.lineWidth = 16; ctx.strokeStyle = ORA; ctx.stroke();
    const k = clamp(p);
    ctx.beginPath(); ctx.moveTo(-75, 5);
    if (k < .4) ctx.lineTo(lerp(-75, -20, k / .4), lerp(5, 65, k / .4));
    else { ctx.lineTo(-20, 65); ctx.lineTo(lerp(-20, 90, (k - .4) / .6), lerp(65, -70, (k - .4) / .6)); }
    if (k > 0) stroke(RUST, 34);
  });
}
function gear(x, y, r, t, col) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(t);
  ctx.beginPath();
  for (let i = 0; i < 20; i++) { const a = i * Math.PI / 10, rr2 = i % 2 ? r : r * 1.22; ctx.lineTo(Math.cos(a - .12) * rr2, Math.sin(a - .12) * rr2); ctx.lineTo(Math.cos(a + .12) * rr2, Math.sin(a + .12) * rr2); }
  ctx.closePath(); ctx.fillStyle = col; ctx.fill(); circ(0, 0, r * .45, DARK);
  ctx.restore();
}

function pin(x, y, s, col = YEL) {
  at(x, y, s, 1, () => {
    ctx.beginPath(); ctx.arc(0, -40, 34, Math.PI * .85, Math.PI * .15); ctx.lineTo(0, 10); ctx.closePath(); ctx.fillStyle = col; ctx.fill(); circ(0, -40, 13, RUST);
  });
}

function van(x, y, s, t) {
  at(x, y, s, 1, () => {
    const b = Math.sin(t * 20) * 2;
    ctx.translate(0, b);
    rr(-230, -120, 330, 170, 22); ctx.fillStyle = CREAM; ctx.fill();
    ctx.beginPath(); ctx.moveTo(100, -100); ctx.lineTo(180, -100); ctx.lineTo(240, -20); ctx.lineTo(240, 50); ctx.lineTo(100, 50); ctx.closePath(); ctx.fillStyle = CREAM; ctx.fill();
    ctx.beginPath(); ctx.moveTo(115, -85); ctx.lineTo(170, -85); ctx.lineTo(215, -25); ctx.lineTo(115, -25); ctx.closePath(); ctx.fillStyle = '#7FB3E0'; ctx.fill();
    rr(-230, 10, 470, 28, 0); ctx.fillStyle = ORA; ctx.fill();
    if (LOGO.complete) ctx.drawImage(LOGO, 0, -105, 90, 89);
    txt('البيت السعيد', -15, -45, 36, RUST, 900, 'right');
    // panels on roof
    for (let i = 0; i < 3; i++) panel(-180 + i * 95, -145, 86, 40);
    ctx.translate(0, -b);
    for (const wx of [-140, 150]) { circ(wx, 60, 44, '#222'); circ(wx, 60, 20, '#AAA'); ctx.save(); ctx.translate(wx, 60); ctx.rotate(-t * 12); ctx.fillStyle = '#666'; ctx.fillRect(-3, -20, 6, 40); ctx.restore(); }
  });
}

function phone(x, y, s, t, ring) {
  const wob = Math.sin(t * 40) * .12 * ring;
  at(x, y, s, 1, () => {
    for (let i = 0; i < 3; i++) {
      const k = (t * 1.2 + i / 3) % 1;
      ctx.beginPath(); ctx.arc(0, 0, 150 + k * 170, -.8, .8); stroke(`rgba(252,205,90,${(1 - k) * ring})`, 12);
      ctx.beginPath(); ctx.arc(0, 0, 150 + k * 170, Math.PI - .8, Math.PI + .8); stroke(`rgba(252,205,90,${(1 - k) * ring})`, 12);
    }
    ctx.rotate(wob);
    circ(0, 0, 135, YEL);
    ctx.save(); ctx.rotate(-.6);
    ctx.beginPath(); ctx.moveTo(-28, -70); ctx.quadraticCurveTo(-60, 0, -28, 70);
    stroke(RUST, 44);
    rr(-60, -95, 55, 50, 14); ctx.fillStyle = RUST; ctx.fill(); rr(-60, 45, 55, 50, 14); ctx.fill();
    ctx.restore();
  });
}

const LOGO = new Image(); LOGO.src = window.LOGO_SRC;
function logo(x, y, size, a = 1, rot = 0) {
  if (!LOGO.complete || !LOGO.naturalWidth) return;
  at(x, y, 1, a, () => ctx.drawImage(LOGO, -size / 2, -size / 2 * LOGO.naturalHeight / LOGO.naturalWidth, size, size * LOGO.naturalHeight / LOGO.naturalWidth), rot);
}
function logoBadge(x, y, r, a = 1, t = 0) {
  at(x, y, 1, a, () => {
    glow(0, 0, r * 2.2, 'rgba(252,205,90,.55)');
    ctx.save(); ctx.rotate(t * .3);
    for (let i = 0; i < 24; i++) { ctx.rotate(Math.PI / 12); ctx.beginPath(); ctx.moveTo(-14, -r * 1.05); ctx.lineTo(0, -r * 1.32); ctx.lineTo(14, -r * 1.05); ctx.closePath(); ctx.fillStyle = YEL; ctx.fill(); }
    ctx.restore();
    circ(0, 0, r, WHITE);
    logo(0, 6, r * 1.55);
  });
}

/* ---------- scenes ---------- */
const S = [];

// 1 — problem: power cut + generator bills
S[0] = t => {
  const i = 0, cut = WT(i, 2) + .15, gen = WT(i, 4) - .1;
  bg(t, 1);
  const flick = t < cut ? 1 : (t < cut + .5 ? (Math.sin(t * 70) > 0 ? 1 : 0) : 0);
  if (t < gen) {
    headline(t, .2, 'انقطاع الكهرباء؟', null, 330);
    bulb(W / 2, 760, 1.25, flick, t);
    house(W / 2, 1130, .95, flick, t, 0);
    if (t > cut + .5) at(W / 2, 760, pop(t, cut + .5), 1, () => { ctx.beginPath(); ctx.moveTo(-120, -120); ctx.lineTo(120, 120); ctx.moveTo(120, -120); ctx.lineTo(-120, 120); stroke('#E0392B', 26); });
  } else {
    const lt = t - gen;
    headline(t, gen, 'فواتير المولدة؟', null, 330);
    generator(W / 2 + 140, 900, 1.25 * pop(t, gen), t, 1);
    const amt = Math.round(lerp(25, 150, eo(prog(t, gen + .4, gen + 2.4))) / 5) * 5;
    bill(W / 2 - 200, 1060, 1, t, prog(t, gen + .3, gen + .6), `${amt},000 IQD`);
    at(W / 2 - 200, 820, pop(t, gen + 1.6), 1, () => { txt('⬆', 0, 0, 90, '#E0392B', 900); });
  }
};

// 2 — sunrise + brand reveal
S[1] = t => {
  const i = 1, t0 = SC[1], brand = WT(i, 4) - .1;
  bg(t);
  const rise = eo(prog(t, t0, t0 + 1.4));
  if (t < brand) {
    headline(t, t0 + .1, 'الحل صار قريب منك', null, 330);
    sun(W / 2, lerp(1500, 860, rise), 150, t);
    // horizon
    ctx.fillStyle = '#1A0904'; ctx.fillRect(0, 1160, W, 760);
    ctx.fillStyle = ORA; ctx.fillRect(0, 1156, W, 8);
  } else {
    const p = pop(t, brand, .7);
    logoBadge(W / 2, 760, 250 * p, prog(t, brand, brand + .2), t);
    at(W / 2, 1250, lerp(.5, 1, pop(t, brand + .35)), prog(t, brand + .35, brand + .55), () => {
      txt('البيت السعيد', 0, 0, 138, YEL, 1000);
    });
    at(W / 2, 1390, 1, prog(t, brand + .7, brand + 1), () => {
      const w = tw('للطاقة الشمسية', 66, 800) + 80;
      rr(-w / 2, -50, w, 100, 50); ctx.fillStyle = ORA; ctx.fill();
      txt('للطاقة الشمسية', 0, 4, 66, WHITE, 800);
    });
    // burst rings
    const k = prog(t, brand, brand + .9);
    if (k > 0 && k < 1) { ctx.beginPath(); ctx.arc(W / 2, 760, 250 + k * 500, 0, 7); stroke(`rgba(252,205,90,${1 - k})`, 18 * (1 - k)); }
  }
};

// 3 — design & install for homes / shops / projects
S[2] = t => {
  const i = 2, t0 = SC[2];
  bg(t);
  headline(t, t0 + .1, 'نصمم وننصب منظومتك', 'حسب احتياجك', 300);
  const inst = prog(t, t0 + .4, WT(i, 4));
  sun(170, 560, 70, t, 1);
  const lit = inst >= 1 ? 1 : 0;
  // energy beams sun -> panels
  if (inst > .3) {
    ctx.setLineDash([18, 18]); ctx.lineDashOffset = -t * 120;
    ctx.beginPath(); ctx.moveTo(220, 600); ctx.lineTo(640, 720); stroke(`rgba(252,205,90,${prog(inst, .3, .6)})`, 8);
    ctx.setLineDash([]);
  }
  house(W / 2 + 40, 930, 1, lit, t, inst);
  if (lit) glow(W / 2 + 40, 930, 500, 'rgba(252,205,90,.18)');
  const kinds = [['home', 'بيوت', WT(i, 5)], ['shop', 'محلات', WT(i, 6)], ['factory', 'مشاريع', WT(i, 7)]];
  kinds.forEach(([k, label, tt], j) => {
    const x = W - 220 - j * 320, p = pop(t, tt - .1);
    icon(k, x, 1250, .85 * p, p, t);
    at(x, 1365, p, p, () => txt(label, 0, 0, 52, WHITE, 800));
  });
};

// 4 — brands
S[3] = t => {
  const i = 3, t0 = SC[3];
  bg(t);
  headline(t, t0 + .1, 'أفضل الماركات', null, 300);
  bigPanel(W / 2, 600, .75 * pop(t, t0 + .2, .6), t);
  const brands = [['JINKO', 'جينكو', 3], ['Felicity', 'فلستي', 4], ['Growatt', 'كرواط', 5], ['Deye', 'ديا', 6]];
  brands.forEach(([en, ar, wi], j) => {
    const col = j % 2, row = Math.floor(j / 2);
    const x = W / 2 + (col ? -230 : 230), y = 930 + row * 230, p = pop(t, WT(i, wi) - .1);
    at(x, y, p, p, () => {
      rr(-205, -95, 410, 190, 28); ctx.fillStyle = WHITE; ctx.fill();
      rr(-205, 60, 410, 35, [0, 0, 28, 28]); ctx.fillStyle = YEL; ctx.fill();
      txt(en, 0, -20, 72, RUST, 900, 'center', 'ltr');
      txt(ar, 0, 72, 30, DARK, 800);
    });
  });
  const p = pop(t, WT(i, 7) - .1);
  at(W / 2, 1420, p, p, () => {
    const w = tw('+ وجميع الماركات', 62, 900) + 90;
    rr(-w / 2, -55, w, 110, 55); ctx.fillStyle = ORA; ctx.fill();
    txt('+ وجميع الماركات', 0, 4, 62, WHITE, 900);
  });
};

// 5 — warranty & maintenance
S[4] = t => {
  const i = 4, t0 = SC[4];
  bg(t);
  const p1 = pop(t, t0 + .1, .6);
  shield(W / 2, 640, .95 * p1, t, prog(t, t0 + .4, t0 + 1.1));
  at(W / 2, 950, pop(t, WT(i, 1) - .2), 1, () => {
    const w = tw('ضمان حقيقي', 92, 1000) + 100;
    rr(-w / 2, -70, w, 140, 70); ctx.fillStyle = YEL; ctx.fill();
    txt('ضمان حقيقي', 0, 5, 92, DARK, 1000);
  });
  const p2 = pop(t, WT(i, 2) - .1);
  at(W / 2, 1250, p2, p2, () => {
    gear(-200, 0, 80, t * 1.5, ORA); gear(-90, 60, 48, -t * 2.5, YEL);
    txt('صيانة مستمرة', 110, -10, 76, WHITE, 900);
    txt('بعد النصب', 110, 70, 50, YEL, 700);
  });
};

// 6 — cash or installments
S[5] = t => {
  const i = 5, t0 = SC[5];
  bg(t);
  headline(t, t0 + .1, 'الدفع على راحتك', null, 330);
  const cards = [['نقد', 'cash', WT(i, 3), W / 2 + 230], ['أقساط', 'cal', WT(i, 5), W / 2 - 230]];
  cards.forEach(([label, kind, tt, x], j) => {
    const p = eo(prog(t, tt - .25, tt + .2));
    const y = 880 + (1 - p) * 900;
    at(x, y, 1, p, () => {
      rr(-200, -260, 400, 520, 40); ctx.fillStyle = j ? ORA : YEL; ctx.fill();
      if (kind === 'cash') {
        for (let k = 0; k < 3; k++) at(0, -70 - k * 22, 1, 1, () => { rr(-120, -55, 240, 110, 12); ctx.fillStyle = k === 2 ? '#2E8B57' : '#256F46'; ctx.fill(); circ(0, 0, 34, '#9FD8B3'); }, (k - 1) * .08);
      } else {
        rr(-115, -170, 230, 200, 18); ctx.fillStyle = WHITE; ctx.fill(); rr(-115, -170, 230, 55, [18, 18, 0, 0]); ctx.fillStyle = RUST; ctx.fill();
        for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { rr(-95 + c * 50, -100 + r * 42, 36, 30, 5); ctx.fillStyle = (r * 4 + c) < Math.floor(t * 6) % 13 ? ORA : '#EEE'; ctx.fill(); }
      }
      txt(label, 0, 150, 110, j ? WHITE : DARK, 1000);
    });
  });
  const p = pop(t, WT(i, 4));
  at(W / 2, 880, p, p, () => { circ(0, 0, 62, DARK); txt('أو', 0, 4, 54, YEL, 900); });
};

// 7 — branches in Salah al-Din
S[6] = t => {
  const i = 6, t0 = SC[6];
  bg(t);
  headline(t, t0 + .1, 'فروعنا في صلاح الدين', null, 300);
  const br = [['الضلوعية', 4], ['سامراء', 5], ['المعتصم', 6], ['الإسحاقي', 7]];
  // dashed route behind the cards
  const shown = br.filter(([, wi]) => t > WT(i, wi) - .1).length;
  if (shown > 1) {
    ctx.setLineDash([14, 16]); ctx.lineDashOffset = -t * 60;
    ctx.beginPath(); ctx.moveTo(W - 190, 560); ctx.lineTo(W - 190, 560 + (shown - 1) * 230); stroke('rgba(252,205,90,.7)', 8); ctx.setLineDash([]);
  }
  br.forEach(([name, wi], j) => {
    const tt = WT(i, wi) - .1, p = eo(prog(t, tt, tt + .45));
    const y = 560 + j * 230, x = W / 2 + (1 - p) * -700;
    at(x, y, 1, p, () => {
      rr(-400, -85, 800, 170, 85); ctx.fillStyle = 'rgba(255,244,220,.1)'; ctx.fill();
      ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(252,205,90,.6)'; ctx.stroke();
      circ(350, 0, 70, YEL); pin(350, 30, 1.05, RUST);
      txt(name, 220, 4, 76, WHITE, 900, 'right');
      txt('فرع', -330, 4, 44, YEL, 700, 'left');
    });
  });
};

// 8 — all Iraqi provinces
S[7] = t => {
  const i = 7, t0 = SC[7];
  bg(t);
  headline(t, t0 + .1, 'نشد بكل محافظات العراق', null, 330);
  const gov = ['بغداد', 'البصرة', 'نينوى', 'أربيل', 'النجف', 'كربلاء', 'بابل', 'ديالى', 'الأنبار', 'كركوك', 'واسط', 'ميسان', 'ذي قار', 'المثنى', 'القادسية', 'دهوك', 'السليمانية', 'صلاح الدين'];
  for (let r = 0; r < 3; r++) {
    const y = 560 + r * 120, dir = r % 2 ? 1 : -1, sp = 120 + r * 30;
    const list = gov.slice(r * 6, r * 6 + 6);
    const ws = list.map(g => tw(g, 50, 800) + 70), rowW = ws.reduce((a, b) => a + b + 24, 0);
    let off = ((t * sp * dir) % rowW + rowW) % rowW;
    ctx.globalAlpha = prog(t, t0 + .2 + r * .15, t0 + .6 + r * .15);
    for (let rep = -1; rep < 3; rep++) {
      let cx = off + rep * rowW - rowW;
      list.forEach((g, k) => {
        if (cx > -400 && cx < W + 50) {
          rr(cx, y - 42, ws[k], 84, 42); ctx.fillStyle = r === 1 ? 'rgba(243,154,30,.9)' : 'rgba(255,244,220,.13)'; ctx.fill();
          txt(g, cx + ws[k] / 2, y + 3, 50, r === 1 ? WHITE : CREAM, 800);
        }
        cx += ws[k] + 24;
      });
    }
    ctx.globalAlpha = 1;
  }
  // road + van
  ctx.fillStyle = '#2B201C'; ctx.fillRect(0, 1250, W, 120);
  ctx.setLineDash([60, 50]); ctx.lineDashOffset = t * 500; ctx.beginPath(); ctx.moveTo(0, 1310); ctx.lineTo(W, 1310); stroke(YEL, 8); ctx.setLineDash([]);
  const vx = lerp(-300, W / 2, eo(prog(t, t0, t0 + 1.2)));
  van(vx, 1170, 1.05, t);
};

// 9 — call now
S[8] = t => {
  const i = 8, t0 = SC[8];
  bg(t);
  headline(t, t0 + .1, 'اتصل هسه', 'للحجز والاستفسار', 300);
  phone(W / 2, 760, pop(t, t0 + .2, .6), t, 1);
  const num = '07735906888';
  const n = SEGS[i].words.slice(3).filter(w => t >= w[0]).length;
  at(W / 2, 1120, pop(t, WT(i, 3) - .2), 1, () => {
    rr(-440, -95, 880, 190, 95); ctx.fillStyle = WHITE; ctx.fill();
    ctx.lineWidth = 10; ctx.strokeStyle = YEL; ctx.stroke();
    ctx.font = `900 108px Cairo`; ctx.direction = 'ltr'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    const full = ctx.measureText(num).width; let x = -full / 2;
    for (let k = 0; k < num.length; k++) {
      const ch = num[k], cw = ctx.measureText(ch).width;
      if (k < n) { const kt = SEGS[i].words[3 + k][0]; const s = eb(prog(t, kt, kt + .3)); at(x + cw / 2, 8, s, 1, () => { ctx.font = `900 108px Cairo`; ctx.textAlign = 'center'; ctx.direction = 'ltr'; ctx.fillStyle = RUST; ctx.fillText(ch, 0, 0); }); }
      else { ctx.fillStyle = '#E6DCCB'; ctx.fillText('•', x + cw * .25, 8); }
      x += cw;
    }
  });
};

// 10 — outro
S[9] = t => {
  const i = 9, t0 = SC[9];
  bg(t);
  logoBadge(W / 2, 600, 220 * pop(t, t0 + .1, .7), 1, t);
  at(W / 2, 1010, lerp(.6, 1, pop(t, t0 + .4)), prog(t, t0 + .4, t0 + .6), () => txt('البيت السعيد', 0, 0, 130, YEL, 1000));
  at(W / 2, 1125, 1, prog(t, t0 + .7, t0 + 1), () => txt('للطاقة الشمسية', 0, 0, 62, WHITE, 800));
  const s = WT(i, 2) - .1, p = pop(t, s);
  at(W / 2, 1235, p, p, () => {
    const msg = 'خلّي بيتك سعيد بطاقة الشمس ☀';
    const w = tw(msg, 54, 800) + 80; rr(-w / 2, -48, w, 96, 48); ctx.fillStyle = ORA; ctx.fill(); txt(msg, 0, 4, 54, WHITE, 800);
  });
  const q = pop(t, s + .8);
  at(W / 2, 1365, q, q, () => {
    rr(-330, -55, 660, 110, 55); ctx.fillStyle = WHITE; ctx.fill();
    txt('07735906888', 40, 6, 70, RUST, 900, 'center', 'ltr');
    at(-250, 0, .38, 1, () => phone(0, 0, 1, t, 0));
  });
};

/* ---------- subtitles (word-by-word, synced to the voice) ---------- */
const SUB_Y = 1640, SUB_SIZE = 58, SUB_MAX = 900;
let LAY = null;
const buildLay = () => SEGS.map((s, i) => {
  let toks = window.LINES[i].split(/\s+/);
  if (i === 8) toks = ['اتصل', 'هسه', 'على:', '07735906888'];
  // lay out RTL, wrap
  const rows = [[]]; let wsum = 0; const sp = 18;
  toks.forEach((tk, j) => {
    const w = tw(tk, SUB_SIZE, 800);
    if (wsum + w > SUB_MAX && rows[rows.length - 1].length) { rows.push([]); wsum = 0; }
    rows[rows.length - 1].push({ tk, w, j }); wsum += w + sp;
  });
  const out = [];
  rows.forEach((r, ri) => {
    const total = r.reduce((a, b) => a + b.w, 0) + sp * (r.length - 1);
    let x = W / 2 + total / 2;
    r.forEach(o => { out.push({ ...o, x: x - o.w / 2, row: ri }); x -= o.w + sp; });
  });
  return { words: out, rows: rows.length };
});
function subtitles(t) {
  const i = SEGS.findIndex((s, k) => t >= s.start - .05 && t < (k < 9 ? SEGS[k + 1].start - .05 : TL.total));
  if (i < 0) return;
  if (!LAY) LAY = buildLay();
  const seg = SEGS[i], L = LAY[i], end = seg.start + seg.dur;
  const fade = 1 - prog(t, end + .15, end + .35) * (i < 9 ? 1 : 0);
  if (fade <= 0) return;
  const lh = SUB_SIZE * 1.45, top = SUB_Y - (L.rows - 1) * lh / 2;
  ctx.save(); ctx.globalAlpha = fade;
  // backing plate
  const ph = L.rows * lh + 40;
  rr(70, top - lh / 2 - 20, W - 140, ph, 34); ctx.fillStyle = 'rgba(20,8,3,.72)'; ctx.fill();
  ctx.fillStyle = ORA; rr(70, top - lh / 2 - 20, 12, ph, 6); ctx.fill();
  let digits = 0;
  if (i === 8) digits = seg.words.slice(3).filter(w => t >= w[0]).length;
  L.words.forEach(o => {
    const w = seg.words[o.j]; if (!w) return;
    const st = w[0];
    let en = (seg.words[o.j + 1] || [end])[0];
    if (t < st - .04) return;
    if (i === 8 && o.j === 3) {
      const sn = '07735906888'.slice(0, digits);
      txt(sn, o.x + o.w / 2, top + o.row * lh + 4, SUB_SIZE, t < end ? YEL : WHITE, 900, 'right', 'ltr');
      return;
    }
    const s = eb(prog(t, st - .04, st + .2));
    const active = t < en;
    at(o.x, top + o.row * lh, lerp(.6, 1, s), prog(t, st - .04, st + .08), () => txt(o.tk, 0, 4, SUB_SIZE, active ? YEL : WHITE, 800));
  });
  ctx.restore();
}

/* ---------- transitions ---------- */
function wipe(t) {
  for (let k = 1; k < 10; k++) {
    const B = SC[k], p = prog(t, B - .28, B + .28);
    if (p <= 0 || p >= 1) continue;
    const x = lerp(W + 300, -W - 1400, eio(p));
    ctx.save(); ctx.translate(x, 0);
    for (const [off, col] of [[0, ORA], [120, YEL]]) {
      ctx.beginPath(); ctx.moveTo(off, 0); ctx.lineTo(off + 1300, 0); ctx.lineTo(off + 900, H); ctx.lineTo(off - 400, H); ctx.closePath(); ctx.fillStyle = col; ctx.fill();
    }
    ctx.restore();
  }
}

/* ---------- main ---------- */
function render(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.setLineDash([]);
  let k = 0; while (k < 9 && t >= SC[k + 1]) k++;
  S[k](t);
  // small brand tag top
  if (k !== 1 && k !== 9) { logo(110, 150, 120, .95); txt('البيت السعيد', 190, 150, 40, CREAM, 800, 'left'); }
  subtitles(t);
  wipe(t);
  // fade in/out
  const f = Math.max(1 - prog(t, 0, .35), prog(t, TL.total - .5, TL.total));
  if (f > 0) { ctx.fillStyle = `rgba(0,0,0,${f})`; ctx.fillRect(0, 0, W, H); }
}
window.render = render;
window.ready = Promise.all([document.fonts.load('800 60px Cairo'), document.fonts.load('1000 60px Cairo'), new Promise(r => LOGO.complete ? r() : (LOGO.onload = r))])
  .then(() => { LAY = null; });

if (!location.search.includes('render')) {
  const st = performance.now(); (function loop() { render(((performance.now() - st) / 1000) % TL.total); requestAnimationFrame(loop); })();
}
