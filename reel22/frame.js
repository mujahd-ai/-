const BL = document.createElement('canvas'); BL.width = 270; BL.height = 480; const bctx = BL.getContext('2d');
/* ===================== frame ===================== */
const grain = document.createElement('canvas'); grain.width = grain.height = 512; { const g = grain.getContext('2d'), id = g.createImageData(512, 512); for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }
const XF = .28; // crossfade
function drawShot(S, t, c) {
  ctx = c; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.filter = 'none'; c.fillStyle = INK; c.fillRect(0, 0, W, H);
  const p = eio(prog(t, S.s, S.e)), [z0, x0, y0, z1, x1, y1] = S.cam, z = lerp(z0, z1, p);
  c.save(); c.translate(540 + lerp(x0, x1, p), 960 + lerp(y0, y1, p)); c.scale(z, z); c.translate(-540, -960); S.draw(t); c.restore(); ctx = mctx;
}
function render(t) {
  const i = SHOTS.findIndex(S => t >= S.s && t < S.e), cur = SHOTS[i < 0 ? SHOTS.length - 1 : i];
  drawShot(cur, t, mctx);
  const nx = SHOTS[(i < 0 ? SHOTS.length - 1 : i) + 1];
  if (nx && t > nx.s - XF && !nx.cut) { drawShot(nx, t, octx); mctx.save(); mctx.globalAlpha = ss(prog(t, nx.s - XF, nx.s)); mctx.drawImage(OFF, 0, 0); mctx.restore(); }
  ctx = mctx; ctx.setTransform(1, 0, 0, 1, 0, 0);
  bctx.drawImage(MAIN, 0, 0, 270, 480); bctx.filter = 'brightness(.9) contrast(2) blur(7px)'; bctx.drawImage(MAIN, 0, 0, 270, 480); bctx.filter = 'none'; ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = .2; ctx.imageSmoothingQuality = 'high'; ctx.drawImage(BL, 0, 0, W, H); ctx.restore();
  // top shade for the words
  ctx.fillStyle = vg(0, 820, [[0, rgba(INK, .62)], [.6, rgba(INK, .34)], [1, rgba(INK, 0)]]); ctx.fillRect(0, 0, W, 820);
  words(t);
  const v = ctx.createRadialGradient(540, 960, 520, 540, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(2,10,8,.5)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.globalAlpha = .035; ctx.globalCompositeOperation = 'overlay'; const ox = Math.floor(h1(Math.floor(t * 24)) * 512), oy = Math.floor(h1(Math.floor(t * 24) + 9) * 512); ctx.translate(-ox, -oy); ctx.fillStyle = ctx.createPattern(grain, 'repeat'); ctx.fillRect(0, 0, W + 512, H + 512); ctx.restore();
  const fi = 0, fo = prog(t, END - .6, END); if (fi > 0 || fo > 0) { ctx.fillStyle = rgba(INK, Math.max(fi, fo)); ctx.fillRect(0, 0, W, H); }
}
window.render = render;
window.ready = document.fonts.ready.then(() => Promise.all(['700 40px Amiri', 'italic 500 40px En', "500 40px Ar2", "40px Q"].map(f => document.fonts.load(f, 'abc سبحان')))).then(() => render(0));
if (!location.search.includes('render')) { const a = new Audio('final_audio.m4a'); let t0 = null; document.body.onclick = () => { a.currentTime = 0; a.play(); t0 = performance.now(); }; (function loop() { render(t0 ? (performance.now() - t0) / 1000 % END : 0); requestAnimationFrame(loop); })(); }
