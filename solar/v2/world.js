/* 3D world: Iraqi street with a solar house, studio for products */
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const W = 1080, H = 1920;
export const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
export const camera = new THREE.PerspectiveCamera(56, W / H, 0.05, 3000);

/* ---------- utils ---------- */
export function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function ctex(w, h, draw, rep, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); }
  t.userData.canvas = c; return t;
}
function noise(g, w, h, n, cols, r = 1.5, seed = 1) {
  const R = rng(seed);
  for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(R() * cols.length)]; g.globalAlpha = .08 + R() * .18; g.fillRect(R() * w, R() * h, r * (.5 + R()), r * (.5 + R())); }
  g.globalAlpha = 1;
}
const std = (o) => new THREE.MeshStandardMaterial(o);
const phys = (o) => new THREE.MeshPhysicalMaterial(o);
function box(w, h, d, mat, x = 0, y = 0, z = 0, cast = true) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z);
  m.castShadow = cast; m.receiveShadow = true; return m;
}

/* ---------- textures ---------- */
const TX = {};
TX.stone = ctex(512, 512, (g, w, h) => {
  g.fillStyle = '#d6bf98'; g.fillRect(0, 0, w, h);
  const R = rng(4); const rows = 8, rh = h / rows;
  for (let r = 0; r < rows; r++) {
    let x = (r % 2) * -64; while (x < w) {
      const bw = 110 + R() * 40;
      g.fillStyle = `hsl(${36 + R() * 6},${34 + R() * 10}%,${70 + R() * 8}%)`; g.fillRect(x + 2, r * rh + 2, bw - 4, rh - 4);
      x += bw;
    }
    g.fillStyle = 'rgba(120,95,60,.55)'; g.fillRect(0, r * rh, w, 3);
  }
  noise(g, w, h, 9000, ['#8d7550', '#fff3dc', '#b39a72'], 2, 5);
}, [3, 2]);
TX.plaster = ctex(512, 512, (g, w, h) => { g.fillStyle = '#e2d2b3'; g.fillRect(0, 0, w, h); noise(g, w, h, 12000, ['#b9a47e', '#f7ecd6', '#cdb892'], 2, 7); }, [3, 3]);
TX.sand = ctex(512, 512, (g, w, h) => { g.fillStyle = '#c4ab84'; g.fillRect(0, 0, w, h); noise(g, w, h, 30000, ['#9c835d', '#e0cba5', '#b09670', '#7d6a4f'], 2.5, 9); }, [60, 60]);
TX.asphalt = ctex(512, 512, (g, w, h) => { g.fillStyle = '#3b3b3d'; g.fillRect(0, 0, w, h); noise(g, w, h, 30000, ['#222', '#5a5a5c', '#4a4644'], 2, 11); }, [30, 2]);
TX.tiles = ctex(512, 512, (g, w, h) => {
  g.fillStyle = '#cfc6b8'; g.fillRect(0, 0, w, h); const R = rng(3);
  for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = `hsl(35,12%,${74 + R() * 8}%)`; g.fillRect(i * 64 + 2, j * 64 + 2, 60, 60); }
}, [8, 8]);
TX.panel = ctex(600, 1000, (g, w, h) => {
  g.fillStyle = '#c9ced8'; g.fillRect(0, 0, w, h);
  const cols = 6, rows = 10, cw = w / cols, ch = h / rows, R = rng(21);
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) {
    const x = i * cw + 3, y = j * ch + 3, gr = g.createLinearGradient(x, y, x + cw, y + ch);
    const l = 13 + R() * 3; gr.addColorStop(0, `hsl(222,58%,${l + 4}%)`); gr.addColorStop(1, `hsl(225,62%,${l - 3}%)`);
    g.fillStyle = gr; g.fillRect(x, y, cw - 6, ch - 6);
    g.fillStyle = 'rgba(200,210,230,.55)'; for (let b = 1; b < 4; b++) g.fillRect(x + (cw - 6) * b / 4 - 1, y, 2, ch - 6);
    g.fillStyle = 'rgba(200,210,230,.18)'; for (let b = 1; b < 12; b++) g.fillRect(x, y + (ch - 6) * b / 12, cw - 6, 1);
    // chamfered corners like mono cells
    g.fillStyle = '#c9ced8'; const c = 7;
    for (const [cx, cy, sx, sy] of [[x, y, 1, 1], [x + cw - 6, y, -1, 1], [x, y + ch - 6, 1, -1], [x + cw - 6, y + ch - 6, -1, -1]]) { g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + c * sx, cy); g.lineTo(cx, cy + c * sy); g.fill(); }
  }
});
TX.leaf = ctex(128, 512, (g, w, h) => {
  g.clearRect(0, 0, w, h); g.strokeStyle = '#5d7a2e'; g.lineCap = 'round';
  g.lineWidth = 5; g.beginPath(); g.moveTo(w / 2, h); g.lineTo(w / 2, 0); g.stroke();
  for (let i = 0; i < 46; i++) {
    const y = h - i * h / 46, L = (w / 2 - 4) * Math.sin(Math.PI * (i + 3) / 52);
    for (const s of [-1, 1]) { g.strokeStyle = i % 3 ? '#6f8f35' : '#58752a'; g.lineWidth = 4; g.beginPath(); g.moveTo(w / 2, y); g.quadraticCurveTo(w / 2 + s * L * .6, y - 10, w / 2 + s * L, y - 26); g.stroke(); }
  }
});
TX.bark = ctex(128, 512, (g, w, h) => {
  g.fillStyle = '#7a6448'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 16) { g.fillStyle = '#5b4a35'; g.fillRect(0, y, w, 5); g.fillStyle = '#9a8262'; g.fillRect(0, y + 6, w, 3); }
  noise(g, w, h, 3000, ['#3e3122', '#a88f6a'], 2, 13);
}, [2, 4]);
TX.grille = ctex(256, 256, (g, w, h) => { g.fillStyle = '#e9ecef'; g.fillRect(0, 0, w, h); g.fillStyle = '#9aa1a8'; g.beginPath(); g.arc(150, 128, 95, 0, 7); g.fill(); g.strokeStyle = '#e9ecef'; g.lineWidth = 6; for (let r = 20; r < 95; r += 16) { g.beginPath(); g.arc(150, 128, r, 0, 7); g.stroke(); } g.fillStyle = '#c3c8ce'; g.fillRect(10, 20, 30, 216); });
TX.louver = ctex(256, 256, (g, w, h) => { g.fillStyle = '#4a5d43'; g.fillRect(0, 0, w, h); for (let y = 20; y < h - 20; y += 18) { g.fillStyle = '#2b3727'; g.fillRect(20, y, w - 40, 9); g.fillStyle = '#6b8061'; g.fillRect(20, y + 9, w - 40, 3); } g.fillStyle = '#f2c230'; g.fillRect(w - 70, 20, 50, 40); noise(g, w, h, 2000, ['#222', '#8a9a80'], 2, 3); });
export const LOGO_IMG = new Image(); LOGO_IMG.src = window.LOGO_SRC;
function softDot() { return ctex(128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.5, 'rgba(255,255,255,.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }); }
TX.dot = softDot();

/* ---------- sky ---------- */
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, bot: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3(0, 1, 0) }, sunCol: { value: new THREE.Color() }, stars: { value: 0 } },
  vertexShader: `varying vec3 vP; void main(){ vP = position; vec4 p = projectionMatrix * modelViewMatrix * vec4(position,1.); gl_Position = p.xyww; }`,
  fragmentShader: `uniform vec3 top,hor,bot,sunDir,sunCol; uniform float stars; varying vec3 vP;
    float h21(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
    void main(){ vec3 d = normalize(vP); float y = d.y;
      vec3 c = y > 0. ? mix(hor, top, pow(clamp(y,0.,1.), .5)) : mix(hor, bot, pow(clamp(-y,0.,1.), .35));
      float s = max(dot(d, normalize(sunDir)), 0.);
      c += sunCol * (pow(s, 5.) * .35 + pow(s, 64.) * .6) + sunCol * smoothstep(.99955, .99975, s) * 6.;
      if (stars > 0.) { vec2 uv = vec2(atan(d.z, d.x), asin(y)) * 160.; vec2 ip = floor(uv); float r = h21(ip);
        if (r > .995 && y > .04) c += vec3(stars * (r - .995) * 300.) * smoothstep(.3, 0., length(fract(uv) - .5)); }
      gl_FragColor = vec4(c, 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 48, 24), skyMat); sky.frustumCulled = false;

export const PRESETS = {
  night: { top: '#03081a', hor: '#1b2747', bot: '#0b0d14', sun: '#000000', stars: 1, exp: 1.0, sunI: 0.0, hemi: [.10, '#6f83c9', '#1c1a1a'], env: .12 },
  dawn: { top: '#1f3563', hor: '#ff8f45', bot: '#3a2a24', sun: '#ffb262', stars: .25, exp: 1.0, sunI: 1.6, hemi: [.35, '#7d8fc0', '#5a3a28'], env: .5 },
  day: { top: '#2a6cc4', hor: '#d4e6f6', bot: '#c9b48f', sun: '#fff1cf', stars: 0, exp: .95, sunI: 3.2, hemi: [.9, '#bcd6f5', '#b49a74'], env: 1.0 },
  gold: { top: '#33578f', hor: '#ffbf72', bot: '#8a6a4a', sun: '#ffbe6a', stars: 0, exp: 1.0, sunI: 2.6, hemi: [.55, '#9fb5dd', '#9a6c44'], env: .8 },
};
export function setSky(p, sunDir, k = 1) {
  const P = PRESETS[p];
  skyMat.uniforms.top.value.set(P.top); skyMat.uniforms.hor.value.set(P.hor); skyMat.uniforms.bot.value.set(P.bot);
  skyMat.uniforms.sunCol.value.set(P.sun).multiplyScalar(k); skyMat.uniforms.stars.value = P.stars; skyMat.uniforms.sunDir.value.copy(sunDir);
}

/* ---------- outdoor scene ---------- */
export const out = new THREE.Scene();
out.add(sky);
out.fog = new THREE.Fog('#d4e6f6', 60, 420);
export const sun = new THREE.DirectionalLight('#fff1cf', 3);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 200 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
out.add(sun, sun.target);
export const hemi = new THREE.HemisphereLight('#bcd6f5', '#b49a74', .9); out.add(hemi);

const mStone = std({ map: TX.stone, roughness: .92 });
const mPlaster = std({ map: TX.plaster, roughness: .95 });
const mPlaster2 = std({ map: TX.plaster, roughness: .95, color: '#efe6d6' });
const mTrim = std({ color: '#b89e76', roughness: .8 });
const mFrame = std({ color: '#3b2b22', roughness: .45, metalness: .6 });
const mAlu = std({ color: '#c9ccd1', roughness: .3, metalness: .9 });
const mSteel = std({ color: '#8d9399', roughness: .45, metalness: .8 });
const mDark = std({ color: '#222', roughness: .6 });
const mWhite = std({ color: '#eef0f2', roughness: .4 });
const mGlass = () => phys({ color: '#1a2230', roughness: .06, metalness: .2, emissive: '#ffbf6e', emissiveIntensity: 0 });

// ground
const ground = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), std({ map: TX.sand, roughness: 1 }));
ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; out.add(ground);
const street = new THREE.Mesh(new THREE.PlaneGeometry(400, 8), std({ map: TX.asphalt, roughness: .9 }));
street.rotation.x = -Math.PI / 2; street.position.set(0, .02, 14); street.receiveShadow = true; out.add(street);
for (let x = -200; x < 200; x += 6) { const d = new THREE.Mesh(new THREE.PlaneGeometry(2.6, .14), std({ color: '#e8e2d0', roughness: .8 })); d.rotation.x = -Math.PI / 2; d.position.set(x, .03, 14); out.add(d); }
for (const z of [9.15, 18.85]) { const sw = box(400, .16, 2.3, std({ color: '#b8b0a2', roughness: .9 }), 0, .08, z, false); out.add(sw); const curb = box(400, .2, .18, std({ color: '#d8d2c6', roughness: .8 }), 0, .1, z < 14 ? 10.25 : 17.75, false); out.add(curb); }

/* house builder */
export const litMats = [];
function windowUnit(w, h, lit = true) {
  const g = new THREE.Group();
  const gm = mGlass(); if (lit) litMats.push(gm);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(w, h), gm); glass.position.z = .01; g.add(glass);
  const t = .09;
  g.add(box(w + t * 2, t, .14, mFrame, 0, h / 2 + t / 2, .04), box(w + t * 2, t, .14, mFrame, 0, -h / 2 - t / 2, .04));
  g.add(box(t, h, .14, mFrame, -w / 2 - t / 2, 0, .04), box(t, h, .14, mFrame, w / 2 + t / 2, 0, .04));
  g.add(box(t * .7, h, .1, mFrame, 0, 0, .04));
  g.add(box(w + .5, .1, .3, mTrim, 0, -h / 2 - .14, .12)); // sill
  g.add(box(w + .5, .16, .22, mTrim, 0, h / 2 + .2, .08)); // lintel
  return g;
}
function acUnit() { const g = new THREE.Group(); const b = new THREE.Mesh(new RoundedBoxGeometry(.85, .58, .3, 2, .03), [mWhite, mWhite, mWhite, mWhite, std({ map: TX.grille, roughness: .5 }), mWhite]); b.castShadow = true; g.add(b); g.add(box(.9, .04, .35, mSteel, 0, -.32, 0)); return g; }

export function makePanel() {
  const g = new THREE.Group();
  const glass = new THREE.Mesh(new THREE.BoxGeometry(1.04, 1.74, .035), [mAlu, mAlu, mAlu, mAlu, phys({ map: TX.panel, roughness: .12, metalness: .15, clearcoat: 1, clearcoatRoughness: .05 }), std({ color: '#e8e8e8' })]);
  glass.castShadow = true; glass.receiveShadow = true; g.add(glass);
  const f = .035; g.add(box(1.1, f, .05, mAlu, 0, .885, 0), box(1.1, f, .05, mAlu, 0, -.885, 0), box(f, 1.77, .05, mAlu, .535, 0, 0), box(f, 1.77, .05, mAlu, -.535, 0, 0));
  return g;
}

export const house = new THREE.Group(); out.add(house);
{
  const HW = 12, HD = 10, HH = 6.6;
  const body = new THREE.Mesh(new THREE.BoxGeometry(HW, HH, HD), [mPlaster, mPlaster, mPlaster, mPlaster, mStone, mPlaster]);
  body.position.y = HH / 2; body.castShadow = body.receiveShadow = true; house.add(body);
  house.add(box(HW + .3, .28, HD + .3, mTrim, 0, 3.4, 0));                       // cornice
  house.add(box(HW + .2, .35, .3, mTrim, 0, HH - .1, HD / 2 + .05));            // top band
  for (const [w, d, x, z] of [[HW, .25, 0, HD / 2 - .125], [HW, .25, 0, -HD / 2 + .125], [.25, HD, HW / 2 - .125, 0], [.25, HD, -HW / 2 + .125, 0]]) house.add(box(w, .9, d, mPlaster2, x, HH + .45, z));
  for (const [w, d, x, z] of [[HW + .1, .35, 0, HD / 2 - .125], [HW + .1, .35, 0, -HD / 2 + .125], [.35, HD, HW / 2 - .125, 0], [.35, HD, -HW / 2 + .125, 0]]) house.add(box(w, .08, d, mTrim, x, HH + .94, z));
  const roof = new THREE.Mesh(new THREE.PlaneGeometry(HW - .5, HD - .5), std({ color: '#cdbf9f', roughness: 1 })); roof.rotation.x = -Math.PI / 2; roof.position.y = HH + .01; roof.receiveShadow = true; house.add(roof);
  const fz = HD / 2 + .01;
  for (const x of [-3.8, 3.8]) { const w = windowUnit(1.7, 1.5); w.position.set(x, 1.75, fz); house.add(w); const w2 = windowUnit(1.7, 1.5); w2.position.set(x, 5.05, fz); house.add(w2); }
  // door
  const door = new THREE.Group(); door.add(box(1.5, 2.55, .12, std({ color: '#5a3a26', roughness: .55, metalness: .2 }), 0, 1.275, .05));
  for (let i = 0; i < 3; i++) door.add(box(1.2, .55, .03, std({ color: '#6d4a32', roughness: .5 }), 0, .55 + i * .75, .12));
  door.add(box(1.9, .2, .5, mTrim, 0, 2.7, .25)); door.add(box(.06, .25, .06, std({ color: '#d4af37', metalness: 1, roughness: .3 }), .55, 1.2, .14));
  door.position.z = fz; house.add(door);
  // balcony
  const bal = windowUnit(2.6, 2.2); bal.position.set(0, 4.75, fz); house.add(bal);
  house.add(box(3.6, .18, 1.3, mTrim, 0, 3.55, fz + .62));
  house.add(box(3.6, .07, .07, mFrame, 0, 4.6, fz + 1.22));
  for (let i = 0; i <= 18; i++) house.add(box(.035, .95, .035, mFrame, -1.75 + i * 3.5 / 18, 4.12, fz + 1.22, false));
  for (const s of [-1, 1]) house.add(box(.07, .07, 1.25, mFrame, s * 1.77, 4.6, fz + .62));
  // side windows
  for (const z of [-2, 2]) for (const y of [1.75, 5.05]) { const w = windowUnit(1.3, 1.3, false); w.rotation.y = Math.PI / 2; w.position.set(HW / 2 + .01, y, z); house.add(w); const w3 = windowUnit(1.3, 1.3, false); w3.rotation.y = -Math.PI / 2; w3.position.set(-HW / 2 - .01, y, z); house.add(w3); }
  // AC units
  for (const [x, y] of [[-5.3, 2.9], [5.2, 6.1], [-5.2, 6.1]]) { const a = acUnit(); a.position.set(x, y, fz + .2); house.add(a); }
  // water tank
  const tank = new THREE.Group(); tank.add(box(1.4, .08, 1.4, mSteel, 0, .9, 0));
  for (const [x, z] of [[-.6, -.6], [.6, -.6], [-.6, .6], [.6, .6]]) tank.add(box(.06, .9, .06, mSteel, x, .45, z));
  const cyl = new THREE.Mesh(new THREE.CylinderGeometry(.68, .68, 1.35, 28), std({ color: '#d9dde2', roughness: .5 })); cyl.position.y = 1.62; cyl.castShadow = true; tank.add(cyl);
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(.3, .35, .12, 20), std({ color: '#2d6fb8', roughness: .5 })); lid.position.y = 2.35; tank.add(lid);
  tank.position.set(-4.4, HH, -3.3); house.add(tank);
  // stair room on roof
  house.add(box(2.6, 2.4, 2.4, mPlaster, 4.2, HH + 1.2, -3.2));
  house.add(box(2.8, .15, 2.6, mTrim, 4.2, HH + 2.45, -3.2));
  const sd = box(.9, 1.9, .05, std({ color: '#5a3a26', roughness: .6 }), 4.2, HH + .95, -1.98); house.add(sd);
}
// boundary wall + gate + yard
{
  const wm = mPlaster, cap = mTrim, z = 8;
  for (const [x0, x1] of [[-7.6, -1.7], [1.7, 7.6]]) { const w = x1 - x0; out.add(box(w, 1.9, .3, wm, (x0 + x1) / 2, .95, z)); out.add(box(w + .1, .1, .42, cap, (x0 + x1) / 2, 1.95, z)); }
  for (const x of [-7.6, 7.6]) { out.add(box(.3, 1.9, 13.6, wm, x, .95, z - 6.8)); out.add(box(.42, .1, 13.7, cap, x, 1.95, z - 6.8)); }
  for (const x of [-1.85, 1.85]) out.add(box(.5, 2.3, .5, mTrim, x, 1.15, z));
  const gate = new THREE.Group();
  gate.add(box(3.2, .08, .06, mDark, 0, 2.0, 0), box(3.2, .08, .06, mDark, 0, .12, 0), box(3.2, .06, .06, mDark, 0, 1.1, 0));
  for (let i = 0; i <= 24; i++) gate.add(box(.035, 1.9, .035, mDark, -1.6 + i * 3.2 / 24, 1.05, 0, false));
  gate.position.set(0, 0, z); out.add(gate);
  const yard = new THREE.Mesh(new THREE.PlaneGeometry(15, 13.4), std({ map: TX.tiles, roughness: .7 })); yard.rotation.x = -Math.PI / 2; yard.position.set(0, .015, 1.3); yard.receiveShadow = true; out.add(yard);
}

/* palm tree */
const leafMat = std({ map: TX.leaf, alphaTest: .45, side: THREE.DoubleSide, roughness: .8 });
const leafGeo = (() => {
  const L = 3.4, g = new THREE.PlaneGeometry(1, L, 1, 14); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const s = Math.min(1, Math.max(0, (p.getY(i) + L / 2) / L)), x = p.getX(i);
    const width = .95 * Math.sin(Math.PI * Math.min(1, s * 1.05 + .05)) + .05, along = s * L, curv = 1.3 * Math.pow(s, 1.5);
    p.setXYZ(i, x * width, along * Math.cos(curv), -along * Math.sin(curv) + Math.abs(x) * width * .25);
  }
  g.computeVertexNormals(); return g;
})();
export function makePalm(h, seed = 1) {
  const R = rng(seed), g = new THREE.Group();
  const tg = new THREE.CylinderGeometry(.2, .3, h, 12, 10, true); const p = tg.attributes.position;
  const lean = (R() - .5) * .5;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) + h / 2; p.setX(i, p.getX(i) + lean * (y / h) ** 2); }
  tg.computeVertexNormals();
  const trunk = new THREE.Mesh(tg, std({ map: TX.bark, roughness: 1 })); trunk.position.y = h / 2; trunk.castShadow = true; g.add(trunk);
  const crown = new THREE.Group(); crown.position.set(lean, h, 0); g.add(crown);
  const n = 18;
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(leafGeo, leafMat); m.castShadow = true;
    const up = i < 5;
    m.rotation.order = 'YXZ'; m.rotation.y = i / n * Math.PI * 2 + R() * .3; m.rotation.x = up ? -.15 - R() * .2 : -.55 - R() * .55;
    m.scale.setScalar(.85 + R() * .3); crown.add(m);
  }
  for (let k = 0; k < 3; k++) { const d = new THREE.Mesh(new THREE.SphereGeometry(.22, 8, 6), std({ color: '#c0782a', roughness: .7 })); d.position.set(Math.cos(k * 2.1) * .3, -.35, Math.sin(k * 2.1) * .3); d.scale.y = 1.5; crown.add(d); }
  return g;
}
for (const [x, z, h, s] of [[-5.4, 6.0, 6.2, 2], [9.6, 9.3, 7.4, 3], [-15, 9.3, 6.8, 4], [21, 9.3, 7, 5], [-26, 19, 7.5, 6], [14, 19.2, 6.4, 7], [5.6, -6.5, 7.8, 8], [-30, -12, 8, 9], [33, -8, 7, 10]]) { const p = makePalm(h, s); p.position.set(x, 0, z); out.add(p); }

/* neighbourhood */
const neighMats = ['#d9c4a2', '#cdb791', '#e8dcc4', '#c9b08a', '#ddd0b8', '#bfa584'].map(c => std({ map: TX.plaster, color: c, roughness: .95 }));
const winDark = std({ color: '#2a2f38', roughness: .2, metalness: .3 });
function neighbour(x, z, w, d, floors, R, face = 1) {
  const g = new THREE.Group(), h = floors * 3.3, m = neighMats[Math.floor(R() * neighMats.length)];
  g.add(box(w, h, d, m, 0, h / 2, 0));
  for (const [ww, dd, xx, zz] of [[w, .22, 0, d / 2 - .11], [w, .22, 0, -d / 2 + .11], [.22, d, w / 2 - .11, 0], [.22, d, -w / 2 + .11, 0]]) g.add(box(ww, .8, dd, m, xx, h + .4, zz, false));
  g.add(box(w + .2, .2, d + .2, mTrim, 0, 3.3, 0, false));
  for (let f = 0; f < floors; f++) for (let k = 0; k < Math.floor(w / 3.2); k++) { const win = box(1.3, 1.3, .06, winDark, -w / 2 + 1.8 + k * 3.2, 1.7 + f * 3.3, face * (d / 2 + .02), false); g.add(win); }
  if (R() > .4) { const t = new THREE.Mesh(new THREE.CylinderGeometry(.55, .55, 1.1, 16), std({ color: R() > .5 ? '#d9dde2' : '#2d6fb8', roughness: .5 })); t.position.set((R() - .5) * w * .6, h + 1.3, (R() - .5) * d * .5); t.castShadow = true; g.add(t); }
  if (R() > .6) { for (let k = 0; k < 4; k++) { const p = makePanel(); p.rotation.x = -1.1; p.position.set(-1.6 + k * 1.1, h + 1, -d / 4); p.scale.setScalar(.95); g.add(p); } }
  g.position.set(x, 0, z); return g;
}
{
  const R = rng(77);
  for (let x = -70; x <= 70; x += 14) for (let z = -62; z <= 44; z += 13) {
    if (Math.abs(x) < 9 && z > -10 && z < 10) continue;
    if (z > 5 && z < 22) { if (Math.abs(x) < 9) continue; }
    if (z > 9 && z < 21) continue;
    const face = z > 20 ? -1 : 1;
    out.add(neighbour(x + (R() - .5) * 2, z + (z > 20 ? 4 : 0), 10 + R() * 2, 9 + R() * 2, R() > .45 ? 2 : 1, R, face));
  }
  for (const x of [-14, 14]) { const n = neighbour(x, 0, 11, 10, x < 0 ? 2 : 1, R, 1); out.add(n); }
}

/* electricity poles + generator + wire tangle */
function pole(x, z) {
  const g = new THREE.Group();
  const p = new THREE.Mesh(new THREE.CylinderGeometry(.12, .18, 9, 10), std({ color: '#9a9690', roughness: .9 })); p.position.y = 4.5; p.castShadow = true; g.add(p);
  g.add(box(1.8, .12, .12, mSteel, 0, 8.4, 0));
  g.position.set(x, 0, z); return g;
}
out.add(pole(8.3, 9.6), pole(-10.5, 9.6));
const lampArm = box(1.6, .08, .08, mSteel, 8.3, 7.6, 10.3); lampArm.rotation.y = Math.PI / 2; out.add(lampArm);
export const lampMat = std({ color: '#ddd', emissive: '#ffcf8a', emissiveIntensity: 0 });
const lampHead = box(.5, .14, .3, lampMat, 8.3, 7.5, 11.1); out.add(lampHead);
export const lampLight = new THREE.PointLight('#ffc77d', 0, 22, 1.6); lampLight.position.set(8.3, 7.2, 11.2); out.add(lampLight);
export const generator = new THREE.Group();
{
  const body = new THREE.Mesh(new RoundedBoxGeometry(3.2, 2.2, 1.5, 3, .08), [std({ map: TX.louver, roughness: .7 }), std({ map: TX.louver, roughness: .7 }), std({ color: '#4a5d43', roughness: .7 }), std({ color: '#4a5d43', roughness: .7 }), std({ map: TX.louver, roughness: .7 }), std({ map: TX.louver, roughness: .7 })]);
  body.position.y = 1.35; body.castShadow = true; generator.add(body);
  generator.add(box(3.4, .25, 1.7, std({ color: '#2b2b2b' }), 0, .12, 0));
  const ex = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, 1.1, 10), std({ color: '#333', metalness: .6, roughness: .4 })); ex.position.set(1.1, 2.9, 0); generator.add(ex);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.12, 12, 8), std({ color: '#fff', emissive: '#ffd9a0', emissiveIntensity: 4 })); bulb.position.set(-.6, 2.75, .9); generator.add(bulb);
  const gl = new THREE.PointLight('#ffcf8a', 14, 14, 1.6); gl.position.set(-.6, 2.6, 1.6); generator.add(gl);
  generator.position.set(-13, 0, 9.4); out.add(generator);
}
export const smoke = [];
for (let i = 0; i < 16; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.dot, color: '#8a8a8a', transparent: true, depthWrite: false, opacity: 0 })); out.add(s); smoke.push(s); }
function wire(a, b, sag, r = .016) {
  const pts = []; for (let i = 0; i <= 20; i++) { const s = i / 20; const p = a.clone().lerp(b, s); p.y -= Math.sin(Math.PI * s) * sag; pts.push(p); }
  const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, r, 5), std({ color: '#151515', roughness: .6 })); m.castShadow = true; return m;
}
{
  const R = rng(5); const V = (x, y, z) => new THREE.Vector3(x, y, z);
  for (let i = 0; i < 9; i++) {
    const o = () => (R() - .5) * .5;
    out.add(wire(V(-11.9 + o(), 2.6, 9.4 + o()), V(-10.5 + o(), 8.3, 9.6), .4 + R() * .3));
    out.add(wire(V(-10.5 + o(), 8.3 + o() * .3, 9.6 + o()), V(8.3 + o(), 8.3 + o() * .3, 9.6 + o()), 1.0 + R() * .9));
    if (i < 5) out.add(wire(V(8.3 + o(), 8.3, 9.6 + o()), V(4.5 + o() * 2, 6.2 + o(), 5.05), .5 + R() * .4));
    if (i < 4) out.add(wire(V(-10.5, 8.3, 9.6), V(-14 - R() * 3, 6.5, 6), .6));
  }
}
// window glow lights for the night shot
export const glowLights = [];
for (const [x, y] of [[-3.8, 1.9], [3.8, 1.9], [0, 4.9], [-3.8, 5.1], [3.8, 5.1]]) { const l = new THREE.PointLight('#ffb764', 0, 7, 2); l.position.set(x, y, 6.2); out.add(l); glowLights.push(l); }

// parked car
function car(col) {
  const g = new THREE.Group(), paint = phys({ color: col, roughness: .25, metalness: .6, clearcoat: 1 });
  const b = new THREE.Mesh(new RoundedBoxGeometry(4.4, .75, 1.8, 3, .2), paint); b.position.y = .75; b.castShadow = true; g.add(b);
  const c = new THREE.Mesh(new RoundedBoxGeometry(2.3, .65, 1.6, 3, .2), phys({ color: '#1b222b', roughness: .05, metalness: .3 })); c.position.set(-.2, 1.35, 0); c.castShadow = true; g.add(c);
  for (const [x, z] of [[1.4, .85], [-1.4, .85], [1.4, -.85], [-1.4, -.85]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(.36, .36, .26, 18), std({ color: '#151515', roughness: .8 })); w.rotation.x = Math.PI / 2; w.position.set(x, .36, z); g.add(w); }
  return g;
}
const car1 = car('#e9e9ea'); car1.position.set(3.5, 0, 11.6); out.add(car1);
const car2 = car('#8c1d1d'); car2.position.set(30, 0, 16.4); car2.rotation.y = Math.PI; out.add(car2);

/* roof solar array (animated install) */
export const roofPanels = [];
{
  const HH = 6.6;
  for (let r = 0; r < 2; r++) for (let k = 0; k < 5; k++) {
    const rack = new THREE.Group();
    rack.add(box(.05, .45, .05, mSteel, -.45, .22, .65), box(.05, .45, .05, mSteel, .45, .22, .65), box(.05, 1.15, .05, mSteel, -.45, .57, -.75), box(.05, 1.15, .05, mSteel, .45, .57, -.75));
    rack.position.set(-2.4 + k * 1.2, HH, 1.3 - r * 2.7); house.add(rack);
    const p = makePanel(); p.rotation.x = -Math.PI / 2 + .45; const base = new THREE.Vector3(-2.4 + k * 1.2, HH + .9, 1.3 - r * 2.7);
    p.position.copy(base); house.add(p); roofPanels.push({ p, base });
  }
}

/* branch pins (aerial) */
export const pins = [];
for (const [x, z] of [[-14, -34], [15, -22], [-17, -8], [16, 2]]) {
  const g = new THREE.Group();
  const head = new THREE.Mesh(new THREE.SphereGeometry(1.5, 24, 16), std({ color: '#fccd5a', emissive: '#f39a1e', emissiveIntensity: .6, roughness: .3 })); head.position.y = 3.2; g.add(head);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(1.1, 2.6, 20), std({ color: '#f39a1e', emissive: '#a8412a', emissiveIntensity: .4 })); cone.rotation.x = Math.PI; cone.position.y = 1.3; g.add(cone);
  const dot = new THREE.Mesh(new THREE.SphereGeometry(.6, 16, 10), std({ color: '#a8412a' })); dot.position.set(0, 3.2, 1.2); g.add(dot);
  const ring = new THREE.Mesh(new THREE.RingGeometry(1.5, 2.2, 40), new THREE.MeshBasicMaterial({ color: '#fccd5a', transparent: true, side: THREE.DoubleSide })); ring.rotation.x = -Math.PI / 2; ring.position.y = .3; g.add(ring);
  g.userData.ring = ring; g.position.set(x, 12, z); g.visible = false; out.add(g); pins.push(g);
}

/* van with branding */
export function decalTex(w = 1600, h = 600) {
  return ctex(w, h, (g) => {
    g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h);
    const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, '#f39a1e'); gr.addColorStop(1, '#fccd5a');
    g.fillStyle = gr; g.beginPath(); g.moveTo(0, h * .72); g.bezierCurveTo(w * .4, h * .55, w * .6, h * .95, w, h * .7); g.lineTo(w, h); g.lineTo(0, h); g.fill();
    g.fillStyle = '#a8412a'; g.beginPath(); g.moveTo(0, h * .8); g.bezierCurveTo(w * .4, h * .65, w * .6, h * 1.02, w, h * .8); g.lineTo(w, h); g.lineTo(0, h); g.fill();
    if (LOGO_IMG.complete) g.drawImage(LOGO_IMG, w - 470, 40, 400, 395);
    g.direction = 'rtl'; g.textAlign = 'right'; g.fillStyle = '#a8412a'; g.font = '900 150px Cairo'; g.fillText('البيت السعيد', w - 520, 190);
    g.fillStyle = '#3a2a20'; g.font = '700 82px Cairo'; g.fillText('للطاقة الشمسية', w - 520, 310);
    g.direction = 'ltr'; g.textAlign = 'left'; g.fillStyle = '#ffffff'; g.font = '900 92px Cairo'; g.fillText('07735906888', 60, h - 45);
  });
}
export const van = new THREE.Group();
export let vanDecal;
export function buildVan() {
  const paint = phys({ color: '#f4f4f2', roughness: .3, metalness: .3, clearcoat: 1 });
  vanDecal = decalTex();
  const dm = phys({ map: vanDecal, roughness: .3, clearcoat: 1 });
  const cargo = new THREE.Mesh(new RoundedBoxGeometry(3.6, 2.1, 2.0, 3, .12), paint); cargo.position.set(-.7, 1.45, 0); cargo.castShadow = true; van.add(cargo);
  for (const s of [-1, 1]) { const d = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 1.28), dm); d.position.set(-.7, 1.4, s * 1.011); if (s < 0) { d.rotation.y = Math.PI; } van.add(d); }
  const cab = new THREE.Mesh(new RoundedBoxGeometry(1.6, 1.7, 1.95, 3, .2), paint); cab.position.set(1.85, 1.25, 0); cab.castShadow = true; van.add(cab);
  const ws = new THREE.Mesh(new THREE.PlaneGeometry(1.7, .8), phys({ color: '#1b2430', roughness: .05, metalness: .4 })); ws.rotation.y = Math.PI / 2; ws.rotation.x = 0; ws.position.set(2.66, 1.62, 0); van.add(ws);
  for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.PlaneGeometry(1.1, .65), phys({ color: '#1b2430', roughness: .05, metalness: .4 })); sw.position.set(1.95, 1.65, s * .985); if (s < 0) sw.rotation.y = Math.PI; van.add(sw); }
  van.add(box(.08, .25, 1.7, mDark, 2.66, .65, 0));
  for (const s of [-1, 1]) van.add(box(.05, .18, .35, std({ color: '#fff', emissive: '#fff6d0', emissiveIntensity: .6 }), 2.66, .95, s * .68));
  van.wheels = [];
  for (const [x, z] of [[1.75, .92], [-1.6, .92], [1.75, -.92], [-1.6, -.92]]) {
    const w = new THREE.Group(); const t = new THREE.Mesh(new THREE.CylinderGeometry(.42, .42, .3, 22), std({ color: '#111', roughness: .85 })); t.rotation.x = Math.PI / 2; w.add(t);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(.22, .22, .32, 6), mAlu); hub.rotation.x = Math.PI / 2; w.add(hub);
    w.position.set(x, .42, z); van.add(w); van.wheels.push(w);
  }
  for (let k = 0; k < 3; k++) { const p = makePanel(); p.rotation.x = -Math.PI / 2; p.rotation.z = Math.PI / 2; p.position.set(-1.9 + k * 1.2, 2.62, 0); p.scale.setScalar(.95); van.add(p); }
  van.add(box(3.6, .05, .05, mSteel, -.7, 2.55, .85), box(3.6, .05, .05, mSteel, -.7, 2.55, -.85));
  van.position.set(-30, 0, 12.6); out.add(van);
}

/* ---------- studio scene ---------- */
export const studio = new THREE.Scene();
studio.background = new THREE.Color('#1a0c06');
{
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), std({ color: '#2a160d', roughness: .35, metalness: .1 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; studio.add(floor);
  const cyc = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 14, 64, 1, true, Math.PI * .5, Math.PI), std({ map: ctex(64, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#120804'); gr.addColorStop(.6, '#3a1a0a'); gr.addColorStop(1, '#7a3612'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }), side: THREE.BackSide, roughness: 1 }));
  cyc.position.set(0, 7, 2); studio.add(cyc);
  const key = new THREE.SpotLight('#fff3e0', 60, 30, .55, .6, 1.4); key.position.set(3, 6, 5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0003; studio.add(key, key.target);
  const rim = new THREE.PointLight('#ff9a3c', 25, 15, 1.6); rim.position.set(-3, 3, -2.5); studio.add(rim);
  const rim2 = new THREE.PointLight('#fccd5a', 15, 12, 1.6); rim2.position.set(3.5, 2, -2); studio.add(rim2);
  studio.add(new THREE.HemisphereLight('#ffe7c4', '#2a160d', .6));
}
export const S = {};
function screenTex(w, h, draw) { const t = ctex(w, h, draw); return t; }
{
  // wall partition with inverter + battery
  const wall = new THREE.Group();
  wall.add(box(2.4, 2.6, .12, std({ color: '#d8d4cc', roughness: .85, map: TX.plaster }), 0, 1.3, -.7));
  const invTex = screenTex(400, 560, (g, w, h) => {
    g.fillStyle = '#f2f3f4'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1d232b'; g.beginPath(); g.roundRect(70, 110, 260, 150, 14); g.fill();
    g.fillStyle = '#6fe08a'; g.font = '700 44px Cairo'; g.textAlign = 'center'; g.fillText('5.2 kW', 200, 175);
    g.strokeStyle = '#fccd5a'; g.lineWidth = 4; g.beginPath(); for (let i = 0; i < 20; i++) g.lineTo(90 + i * 11, 240 - Math.sin(i / 19 * Math.PI) * 40); g.stroke();
    for (let i = 0; i < 4; i++) { g.fillStyle = ['#3ec46d', '#3ec46d', '#f2b134', '#ddd'][i]; g.beginPath(); g.arc(130 + i * 46, 310, 9, 0, 7); g.fill(); }
    if (LOGO_IMG.complete) g.drawImage(LOGO_IMG, 160, 370, 80, 79);
    g.fillStyle = '#5a6470'; g.font = '700 26px Cairo'; g.fillText('HYBRID INVERTER', 200, 500);
  });
  const inv = new THREE.Mesh(new RoundedBoxGeometry(.6, .82, .22, 3, .04), [mWhite, mWhite, mWhite, mWhite, std({ map: invTex, roughness: .35 }), mWhite]);
  inv.position.set(.5, 1.55, -.52); inv.castShadow = true; wall.add(inv);
  const batTex = screenTex(400, 640, (g, w, h) => {
    g.fillStyle = '#e8eaec'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b3138'; g.fillRect(0, 0, w, 90);
    g.fillStyle = '#fccd5a'; g.font = '800 40px Cairo'; g.textAlign = 'center'; g.fillText('LiFePO4', 200, 60);
    g.fillStyle = '#2b3138'; g.font = '800 64px Cairo'; g.fillText('10 kWh', 200, 220);
    for (let i = 0; i < 5; i++) { g.fillStyle = i < 4 ? '#3ec46d' : '#cfd3d6'; g.fillRect(90 + i * 46, 280, 36, 18); }
    g.fillStyle = '#8b939b'; g.font = '700 24px Cairo'; g.fillText('51.2V  200Ah', 200, 360);
    for (let i = 0; i < 8; i++) { g.fillStyle = '#cdd1d5'; g.fillRect(40, 420 + i * 22, 320, 8); }
  });
  const bat = new THREE.Mesh(new RoundedBoxGeometry(.62, 1.05, .3, 3, .04), [mWhite, mWhite, mWhite, mWhite, std({ map: batTex, roughness: .4 }), mWhite]);
  bat.position.set(-.45, .53, -.45); bat.castShadow = true; wall.add(bat);
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  for (const [c, dx] of [['#111', 0], ['#a01818', .07]]) { const pts = [V(.4 + dx, 1.14, -.5), V(.4 + dx, .9, -.5), V(-.1 + dx * 2, .75, -.55), V(-.3 + dx, 1.08, -.45)]; const tb = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, .018, 6), std({ color: c, roughness: .5 })); wall.add(tb); }
  studio.add(wall); S.wall = wall;
  const sp = makePanel(); sp.position.set(0, 1.05, 0); sp.rotation.x = -.25; studio.add(sp); S.panel = sp;
  const stand = new THREE.Group(); stand.add(box(.05, .9, .05, mSteel, -.4, .45, -.25), box(.05, .9, .05, mSteel, .4, .45, -.25), box(.9, .05, .05, mSteel, 0, .2, -.25)); studio.add(stand); S.stand = stand;
  // phone
  S.screen = ctex(540, 1140, () => { });
  const ph = new THREE.Group();
  ph.add(new THREE.Mesh(new RoundedBoxGeometry(.078, .162, .009, 4, .008), phys({ color: '#0c0c0e', roughness: .2, metalness: .6, clearcoat: 1 })));
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(.072, .152), new THREE.MeshBasicMaterial({ map: S.screen, toneMapped: false })); scr.position.z = .0047; ph.add(scr);
  ph.traverse(o => o.castShadow = true); studio.add(ph); S.phone = ph;
}

/* environments */
export const ENV = {};
export function buildEnvs() {
  const pm = new THREE.PMREMGenerator(renderer);
  const es = new THREE.Scene(); const sk = new THREE.Mesh(new THREE.SphereGeometry(100, 32, 16), skyMat); es.add(sk);
  for (const [k, dir] of [['night', new THREE.Vector3(0, -1, 0)], ['dawn', new THREE.Vector3(0, .1, -1)], ['day', new THREE.Vector3(.4, .8, .6)], ['gold', new THREE.Vector3(-.8, .25, .5)]]) {
    setSky(k, dir.normalize()); ENV[k] = pm.fromScene(es, .02).texture;
  }
  ENV.studio = pm.fromScene(new RoomEnvironment(), .04).texture;
  studio.environment = ENV.studio; studio.environmentIntensity = .35;
}
export { THREE };
