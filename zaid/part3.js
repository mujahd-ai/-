{
/* زيد بن حارثة — الجزء ٣ : الاختيار والوفاء (184.9 → 300.5 من الصوت الأصلي + خاتمة الآية) */
OFF = 184.9; END = 305.6;
window.AUDIO = 'part3_audio.m4a';
window.BADGE = ['زيد بن حارثة · الجزء الثالث', 'ZAYD IBN ḤĀRITHAH · PART 3 OF 3'];
SHAKES.push([185.7, .5], [188.2, .5], [190.8, .3], [202.6, .35], [228.8, .45], [232.8, .6], [263.3, .6], [281.6, .25]);

const NIGHT = [[0, CH], [.55, mix(G, CH, .45)], [1, mix(G, BR, .25)]];
const DUSK = [[0, mix(CH, G, .5)], [.5, mix(G, BR, .45)], [.8, mix(BR, GOLD, .5)], [1, mix(GOLD, IV, .3)]];
const DAWN = [[0, mix(G, CH, .3)], [.6, mix(BR, GOLD, .45)], [1, mix(GOLD, IV, .4)]];
const ROOM = mix(BR, CH, .62);
const YOUTH = { robe: mix(IV, BR, .25) };

function fork(t, la, ra) {
  sky([[0, CH], [.5, mix(G, CH, .4)], [1, mix(BR, G, .4)]]); stars(t, .8, 700);
  ground(900, mix(BR, CH, .55));
  tent(170, 900, .45, mix(CH, BR, .3)); tent(320, 905, .32, mix(CH, BR, .3)); campfire(250, 910, .5, t, .35 + .65 * la);
  houseDoor(900, 905, .42, t, 1, .4 + .6 * ra, mix(BR, CH, .5)); glow(900, 840, 300, GOLD, .35 * ra);
  const road = (x1, y1, a) => {
    ctx.fillStyle = mix(BR, IV, .12 + .1 * a); ctx.beginPath(); ctx.moveTo(440, 1560); ctx.lineTo(640, 1560); ctx.quadraticCurveTo(560, 1150, x1 + 22, y1); ctx.lineTo(x1 - 22, y1); ctx.quadraticCurveTo(520, 1150, 440, 1560); ctx.fill();
    ctx.strokeStyle = rgba(GOLD, .15 + .8 * a); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(540, 1560); ctx.quadraticCurveTo(540, 1150, x1, y1); ctx.stroke();
    if (a > .05) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = rgba(GOLD, .35 * a); ctx.lineWidth = 30; ctx.beginPath(); ctx.moveTo(540, 1560); ctx.quadraticCurveTo(540, 1150, x1, y1); ctx.stroke(); ctx.restore(); }
  };
  road(250, 920, la); road(900, 920, ra);
}
const qpt = (k, x0, y0, mx, my, x1, y1) => [(1 - k) * (1 - k) * x0 + 2 * (1 - k) * k * mx + k * k * x1, (1 - k) * (1 - k) * y0 + 2 * (1 - k) * k * my + k * k * y1];
function medalSwap(x, y, r, a, b, k, sub, al = 1) { medallion(x, y, r, a, sub, al * (1 - k)); medallion(x, y, r, b, sub, al * k); }

// a · "No — I will stay with Muhammad." — he takes the road to the light
shot(184.9, 188.0, [0, 60, 1.0, 0, 120, 1.12], 'black', (t) => {
  const k = eio(prog(t, 185.7, 188.0));
  layer(.6, () => { fork(t, .3 * (1 - k), .3 + .7 * eo(prog(t, 185.6, 186.2))); const [x, y] = qpt(k * .7, 540, 1560, 540, 1150, 900, 920); child(x, y - 30, lerp(330, 220, k), Object.assign({ rim: 1, walk: t * 5 }, YOUTH)); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 6, 1, 10));
});
// b · the father, stunned and angry
shot(188.0, 191.8, [0, 0, 1.15, 0, 0, 1.0], 'flash', (t) => {
  layer(.1, () => { ctx.fillStyle = CH; ctx.fillRect(-600, -1200, W + 1200, H + 2400); glow(540, 1700, 1200, GOLD, .45 + .1 * noise1(t * 7)); });
  layer(1, () => { tribesman(540, 2050, 1500, { rim: 1, arms: t > 190.6 ? 'up' : 'down' }); });
  layer(1.3, () => motes(t, 50, GOLD, .7, [-200, 600, W + 400, 1300], 6, 2, 60));
});
// c · "a stranger and slavery — or your father and freedom?" — a chain, then an open horizon
shot(191.8, 197.0, [0, -260, 1.1, 0, 220, 1.0], 'cut', (t) => {
  const free = eo(prog(t, 195.2, 196.4));
  layer(.1, () => { sky([[0, mix(CH, G, .3)], [.55, mix(G, BR, .4 + .2 * free)], [1, mix(GOLD, IV, .2 + .4 * free)]]); glow(540, 1350, 900, IV, .2 + .35 * free); });
  layer(.5, () => { dune(1380, 50, mix(BR, CH, .45), 2); });
  layer(1, () => { glow(540, 520, 500, GOLD, .3 * eo(prog(t, 193.3, 193.9))); chain(-60, 420, 1140, 480, 15, 1.4, 0, t, mix(BR, CH, .2)); });
  layer(1.3, () => motes(t, 40, IV, .4, [-200, 300, W + 400, 1500], 10, 3, 8));
});
// d · "I will never find anyone more merciful to me — not my father, not my mother"
shot(197.0, 203.6, [-40, 0, 1.0, 40, 0, 1.1], 'fade', (t) => {
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); glow(860, 900, 900, GOLD, .4); });
  layer(.6, () => nur(860, 900, 90, t, 1));
  layer(1, () => { ground(1560, mix(BR, CH, .72)); child(300, 1560, 600, Object.assign({ rim: 1 }, YOUTH)); thread(330, 1560 - 430, 800, 950, eo(prog(t, 198.2, 202.6)), 1); });
  layer(1.3, () => motes(t, 50, GOLD, .55, [-200, 300, W + 400, 1300], 5, 4, 20));
});
// e · "…preferring him over every other person" — a crowd in shadow; only he and the light
shot(203.6, 210.2, [0, 0, 1.0, 0, 30, 1.12], 'cut', (t) => {
  layer(.1, () => { sky(NIGHT); stars(t, .8, 900); });
  layer(.5, () => { ground(1100, mix(CH, BR, .2)); crowd(1100, 1500, 260, t, mix(CH, BR, .12), 11); });
  layer(1, () => { glow(540, 1200, 600, GOLD, .3); nur(760, 1060, 60, t, .9, false); child(500, 1520, 420, Object.assign({ rim: 1 }, YOUTH)); });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1300], 5, 5, 20));
});
// f · "he took him by the hand"
shot(210.2, 214.0, [0, 0, 1.12, 0, 0, 1.0], 'cut', (t) => {
  const touch = eo(prog(t, 212.6, 213.3));
  layer(.1, () => { ctx.fillStyle = CH; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(1, () => {
    nur(lerp(1000, 720, eo(prog(t, 210.4, 213.0))), 900, 110, t, 1);
    ctx.strokeStyle = mix(IV, BR, .3); ctx.lineWidth = 110; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-100, 1150); ctx.quadraticCurveTo(250, 1000, 470, 950); ctx.stroke();
    ell(560, 930, 78, 56, mix(CH, BR, .35), -.2); ctx.strokeStyle = rgba(GOLD, .9); ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(560, 930, 80, 58, -.2, -1.2, 1.2); ctx.stroke();
    glow(600, 930, 420, IV, .7 * touch); glow(600, 930, 160, IV, .6 * touch);
  });
  layer(1.3, () => motes(t, 50, IV, .6, [200, 500, 900, 900], 5, 6, 20));
});
// g · "Follow me." — the light goes out through the door; Zayd and his family follow
shot(214.0, 219.6, [80, 0, 1.0, -120, 0, 1.06], 'fade', (t) => {
  const go = (t - 214.0) / 5.6;
  layer(.1, () => { sky(DUSK); });
  layer(.4, () => townRow(1200, .8, t));
  layer(1, () => { ground(1560, mix(BR, CH, .55)); houseDoor(150, 1560, .9, t, 1, .5);
    nur(380 + go * 520, 1150, 55, t, .9, false);
    child(280 + go * 420, 1565, 440, Object.assign({ rim: 1, walk: t * 4 }, YOUTH));
    [0, 1, 2].forEach(i => tribesman(60 + go * 330 - i * 120, 1570, 560 - i * 20, { rim: 1, walk: t * 4 + i })); });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1300], 8, 7, 10));
});
// h · to the Kaaba; he gathers the people
shot(219.6, 223.4, [0, -40, 1.0, 0, 40, 1.08], 'cut', (t) => {
  layer(.1, () => { sky(DUSK); glow(540, 1000, 900, GOLD, .3); });
  layer(.4, () => townRow(1100, .7, t));
  layer(1, () => { ground(1300, mix(BR, CH, .45)); kaaba(540, 1330, 1.1, t); nur(300, 1150, 50, t, .9, false);
    crowd(1360, 1560, Math.floor(40 + 160 * eo(prog(t, 221.8, 223.3))), t, mix(CH, BR, .15), 13); });
  layer(1.3, () => motes(t, 40, GOLD, .45, [-200, 300, W + 400, 1300], 8, 8, 12));
});
// i · "O people, know that Zayd ibn Harithah…"
shot(223.4, 227.4, [0, 0, 1.0, 0, -40, 1.12], 'cut', (t) => {
  layer(.1, () => { sky(DUSK); });
  layer(.5, () => { ground(1250, mix(BR, CH, .45)); kaaba(700, 1260, .85, t); });
  layer(1, () => { nur(330, 1000, 70, t, 1, false); child(470, 1500, 500, Object.assign({ rim: -1 }, YOUTH)); crowd(1500, 1720, 60, t, mix(CH, BR, .1), 14);
    medallion(470, 640, 140, 'زيد بن حارثة', 'رضي الله عنه', eo(prog(t, 225.8, 226.4))); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 8, 9, 12));
});
// j · "…from today is Zayd ibn Muhammad; he inherits from me and I from him"
shot(227.4, 231.6, [0, 0, 1.08, 0, 0, 1.0], 'flash', (t) => {
  const k = eo(prog(t, 228.6, 229.2));
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .4)]]); });
  layer(.6, () => { lightRays(540, 820, 26, 1500, GOLD, .14 * k, t, Math.PI * 2, 0); glow(540, 820, 700, GOLD, .3 + .2 * k); });
  layer(1, () => medalSwap(540, 820, 190, 'زيد بن حارثة', 'زيد بن محمد', k, 'رضي الله عنه'));
  layer(1.3, () => motes(t, 60, GOLD, .6, [-200, 300, W + 400, 1300], 5, 10, 25));
});
// k · "from slavery to a master of Quraysh in a single moment" — the chain breaks into gold
shot(231.6, 236.1, [0, 0, 1.12, 0, 0, 1.0], 'cut', (t) => {
  const br = eio(prog(t, 232.7, 234.6)), up = eo(prog(t, 233.6, 234.8));
  layer(.1, () => { sky(DUSK); glow(540, 1200, 800, GOLD, .25 + .3 * up); });
  layer(.6, () => { ground(1500, mix(BR, CH, .45)); person(540, 1500, lerp(560, 640, up), { robe: IV, cloak: up > .02 ? mix(G, CH, .2 * (1 - up) + .1) : null, turban: up > .5 ? IV : null, rim: 1, face: 'shadow' }); });
  layer(1.2, () => chain(-80, 1050, 1160, 1090, 15, 1.3, br, t, mix(BR, CH, .2)));
  layer(1.4, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 6, 11, 20));
});
// l1 · the father watches his son's love for the Prophet ﷺ
shot(236.1, 242.8, [60, 0, 1.0, -40, 0, 1.08], 'fade', (t) => {
  layer(.1, () => { sky(DUSK); glow(800, 1050, 900, GOLD, .35); });
  layer(.4, () => { ground(1250, mix(BR, CH, .45)); kaaba(820, 1260, .6, t); nur(640, 1080, 45, t, .8, false); child(720, 1262, 210, Object.assign({ rim: -1 }, YOUTH)); });
  layer(1, () => { ground(1600, mix(BR, CH, .62)); tribesman(260, 1720, 1000, { rim: 1 }); });
  layer(1.3, () => motes(t, 30, GOLD, .45, [-200, 300, W + 400, 1300], 6, 12, 15));
});
// l2 · "…and become a master"
shot(242.8, 246.0, [0, 30, 1.0, 0, -20, 1.1], 'cut', (t) => {
  layer(.1, () => { sky(DUSK); glow(540, 1000, 900, GOLD, .4); });
  layer(.5, () => { ground(1250, mix(BR, CH, .5)); crowd(1250, 1400, 70, t, mix(CH, BR, .15), 15); });
  layer(1, () => { ground(1560, mix(BR, CH, .6)); person(540, 1560, 680, { robe: IV, cloak: mix(G, CH, .1), turban: IV, rim: 1 }); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 6, 13, 15));
});
// m · "this was before adoption was prohibited" — the Book, and the name returns to Harithah
shot(246.0, 249.4, [0, 0, 1.0, 0, 30, 1.1], 'cut', (t) => {
  const k = eo(prog(t, 247.3, 248.0));
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .4)]]); stars(t, .5, 900); });
  layer(1, () => { mushaf(540, 1420, 1.1, t, .6 + .4 * k); medalSwap(540, 640, 160, 'زيد بن محمد', 'زيد بن حارثة', k, 'رضي الله عنه'); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 5, 14, 18));
});
// n · the father's heart is at peace; the family rides home at dawn
shot(249.4, 256.4, [-40, 0, 1.0, 60, -30, 1.08], 'fade', (t) => {
  layer(.1, () => { sky(DAWN); glow(780, 1180, 800, IV, .4); });
  layer(.35, () => dune(1230, 70, mix(BR, CH, .35), 4));
  layer(1, () => { dune(1440, 40, mix(CH, BR, .3), 6); caravan(380 - (t - 249.4) * 70, 1440, 1.0, t, 4, mix(CH, BR, .1));
    P([[700, 1440], [780, 1330], [900, 1320], [1000, 1360], [1100, 1440]], mix(CH, BR, .3)); nur(830, 1180, 40, t, .8, false); child(900, 1330, 230, Object.assign({ rim: -1 }, YOUTH)); });
  layer(1.3, () => motes(t, 40, GOLD, .45, [-200, 300, W + 400, 1300], -14, 15, 6));
});
// o1 · Badr, Uhud, the Trench, al-Hudaybiyah, Khaybar
shot(256.4, 261.7, [110, 200, 2.0, 110, 200, 2.2], 'cut', (t) => {
  layer(1, () => { mapBase(t);
    [['badr', 257.3, -1], ['uhud', 258.0, 1], ['khandaq', 258.8, -1], ['hudaybiyah', 259.7, 1], ['khaybar', 260.6, 1]].forEach(([k, at, side]) => mapPin(k, eo(prog(t, at, at + .35)), t, side, .9)); });
});
// o2 · north to Mu'tah
shot(261.7, 263.2, [210, 420, 1.15, 210, 480, 1.05], 'cut', (t) => {
  layer(1, () => { mapBase(t); mapPin('madinah', 1, t, 1, .9); route('madinah', 'mutah', eio(prog(t, 261.8, 263.0)), 90); mapPin('mutah', eo(prog(t, 262.8, 263.2)), t, 1, 1.1); });
});
// p · Mu'tah — Zayd carries the banner; it sinks slowly, and light rises
shot(263.2, 264.7, [0, 0, 1.1, 0, -30, 1.0], 'flash', (t) => {
  const f = eio(prog(t, 263.6, 264.6));
  layer(.1, () => { sky([[0, mix(BR, CH, .5)], [1, mix(GOLD, BR, .4)]]); });
  layer(.4, () => dust(-300, 600, W + 600, 900, t, 1.2, BR, 50, 16, .25));
  layer(1, () => { dune(1500, 30, mix(CH, BR, .25), 3); zaidAdult(470, 1500, 680, { arms: 'lamp' }); banner(600, 1160, 1.1, t, f, mix(G, CH, .05));  glow(540, 700, 600, IV, .5 * f); lightRays(540, 1300, 10, 1300, GOLD, .2 * f, t, .7, -Math.PI / 2); });
  layer(1.4, () => dust(-300, 1000, W + 600, 900, t, 1, mix(BR, GOLD, .2), 30, 17, .3));
});
// q · the Messenger ﷺ goes to console his family — light moving through Madinah at night
shot(264.7, 268.7, [-60, 0, 1.0, 60, 30, 1.1], 'fade', (t) => {
  layer(.1, () => { sky(NIGHT); stars(t, 1, 900); moon(860, 380, 50); });
  layer(.5, () => madinah(1300, .9, t, [5], .8));
  layer(1, () => { ground(1500, mix(CH, G, .3)); nur(200 + (t - 264.7) * 110, 1330, 45, t, .9, false); });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1300], 6, 18, 10));
});
// r · he arrives at Zayd's house
shot(268.7, 272.0, [0, 0, 1.0, 0, 40, 1.12], 'cut', (t) => {
  layer(.1, () => { sky(NIGHT); stars(t, .8, 900); });
  layer(1, () => { houseDoor(540, 1460, 1.2, t, eo(prog(t, 269.2, 270.6)), .5); nur(800 - eo(prog(t, 268.7, 271.5)) * 220, 1240, 60, t, 1, false); });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1300], 6, 19, 10));
});
// s · Zayd's little daughter runs and clings to him, sobbing
shot(272.0, 276.6, [0, 0, 1.0, 0, 30, 1.15], 'cut', (t) => {
  const run = eo(prog(t, 272.2, 273.8));
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(.7, () => nur(640, 1060, 90, t, 1));
  layer(1, () => { ground(1560, mix(BR, CH, .72)); woman(lerp(180, 560, run), 1560, 300, { col: mix(CH, G, .35), rim: 1, sway: t * 8 * (1 - run) + Math.sin(t * 9) * .4 * run }); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 4, 20, 20));
});
// t · "the only time he wept… until he sobbed aloud" — drops of light fall into still water
shot(276.6, 284.6, [0, -60, 1.0, 0, 60, 1.1], 'fade', (t) => {
  const sob = .5 + .5 * Math.sin((t - 281.4) * 6) * (t > 281.4 && t < 283.8 ? 1 : 0);
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .5)]]); stars(t, .5, 900); });
  layer(.6, () => nur(540, 700, 80 + 20 * sob, t, .9));
  layer(1, () => { pool(540, 1380, 440, t, [t - 277.6, t - 279.2, t - 280.6, t - 281.8, t - 282.7, t - 283.5].map(x => x % 3.2));
    [277.0, 278.6, 280.0, 281.2, 282.1, 282.9, 283.9].forEach((d0, i) => { const k = prog(t, d0, d0 + .6); if (k > 0 && k < 1) { const y = lerp(760, 1380, ei(k)); ell(540 + (i % 3 - 1) * 14, y, 7, 11, IV); glow(540, y, 50, GOLD, .6); } }); });
  layer(1.3, () => motes(t, 30, IV, .3, [-200, 300, W + 400, 1300], 4, 21, 6));
});
// u · "the weeping of a beloved for his beloved" — a golden thread from the light to a star
shot(284.6, 289.6, [0, 60, 1.0, 0, -40, 1.08], 'cut', (t) => {
  layer(.1, () => { sky(NIGHT); stars(t, 1, 1100); });
  layer(.5, () => { madinah(1450, .8, t, [3], .6); });
  layer(1, () => { nur(320, 1260, 55, t, .9, false); const s = eo(prog(t, 286.6, 287.4)); glow(800, 520, 220, IV, .7 * s); circ(800, 520, 12 * s, IV); thread(320, 1260, 800, 520, eo(prog(t, 287.0, 288.6)), 1); });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1300], 4, 22, 10));
});
// v · "among the dearest of people to his heart ﷺ" — Zayd's medallion rises among the stars
shot(289.6, 295.4, [0, 0, 1.0, 0, -80, 1.1], 'cut', (t) => {
  const r = eio(prog(t, 290.0, 294.8));
  layer(.1, () => { sky(NIGHT); stars(t, 1, 1200); moon(800, 360, 55); });
  layer(.4, () => { dune(1400, 60, mix(G, CH, .6), 5); });
  layer(1, () => medallion(540, lerp(1150, 650, r), lerp(170, 120, r), 'زيد بن حارثة', 'رضي الله عنه', 1));
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 4, 23, 25));
});
// w · echo of the beginning — the boy at the doorway of light becomes the man ("before Islam, and after")
shot(295.4, 300.5, [0, 80, 1.0, 0, 120, 1.25], 'fade', (t) => {
  const k = eo(prog(t, 298.2, 299.2));
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .5)]]); stars(t, .7, 900); });
  layer(.3, () => townRow(1320, .9, t));
  layer(1, () => { houseDoor(540, 1400, 1.1, t, 1, 1); nur(540, 1250, 70, t, .8, false);
    ctx.save(); ctx.globalAlpha = 1 - k; child(540, 1410, 260, Object.assign({ rim: 1 }, YOUTH)); ctx.restore();
    ctx.save(); ctx.globalAlpha = k; zaidAdult(540, 1410, 440, {}); ctx.restore(); });
  layer(1.3, () => motes(t, 60, GOLD, .55, [-200, 300, W + 400, 1300], 6, 24, 20));
});
// x · the hook returns: the one Companion named in the Qur'an — his name lights on the page
shot(300.5, 305.6, [0, 40, 1.0, 0, -30, 1.14], 'black', (t) => {
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .4)]]); stars(t, .5, 900); });
  layer(1, () => { mushaf(540, 1180, 1.5, t); const k = eo(prog(t, 301.2, 302.2)); glow(705, 930, 260, GOLD, .75 * k); ctx.fillStyle = mix(BR, GOLD, k); ctx.fillRect(650, 925, 110, 9); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 6, 25, 18));
});

SUBS = SUBS.concat([
  [185.6, 187.9, 'قال: بل أبقى مع *محمد*', 'He said: “No — I will stay with Muḥammad.”', [186.9]],
  [188.1, 189.1, '*تفاجأ* الأب', 'His father was stunned,', [188.2]],
  [189.8, 191.6, 'وغضب، وقال: يا *بُنيّ*', 'and angry. He said: “My son,', [190.8]],
  [191.9, 196.4, 'أتبقى مع رجلٍ غريبٍ *والعبودية*، وتترك أباك *والحرية*؟', 'will you stay with a stranger, and slavery, and leave your father — and freedom?”', [193.6, 195.6]],
  [197.1, 201.5, 'قال: لن أجد *أرحمَ* بي وألطفَ من محمد بن عبد الله', 'He said: “I will never find anyone more merciful or kinder to me than Muḥammad ibn ʿAbdillāh —', [198.4]],
  [201.9, 203.4, 'لا أبي ولا *أمي*', 'not my father, and not my mother.”', [202.6]],
  [203.9, 207.1, 'فلما رأى النبي صلى الله عليه وسلم هذا *الوفاء*', 'When the Prophet ﷺ saw this loyalty,', [206.2]],
  [207.5, 209.9, 'وتفضيلَ زيدٍ له على *كلِّ* البشر', 'and Zayd preferring him over every other person —', [208.6]],
  [210.4, 211.6, 'وذلك *لخُلُقه* وتعامله', 'because of his character and his kindness —', [210.6]],
  [212.0, 213.7, 'أمسك *بيده*', 'he took him by the hand.', [212.9]],
  [214.1, 215.3, 'لما رأى ذلك قال: *اتبعوني*', 'Seeing that, he said: “Follow me.”', [214.6]],
  [215.9, 216.8, 'قالوا: وما ذاك؟', 'They said: “What is it?”', []],
  [217.3, 218.3, 'قال: *اتبعوني*', 'He said: “Follow me.”', [217.5]],
  [219.7, 221.9, 'ومشى به حتى وصل إلى *الكعبة*', 'He walked with him to the Kaʿbah,', [221.0]],
  [222.2, 223.1, 'وجمع *الناس*، وقال:', 'gathered the people, and said:', [222.4]],
  [223.5, 224.7, 'أيها *الناس*', '“O people,', [223.7]],
  [225.0, 227.3, 'اعلموا أنّ *زيدَ* بنَ حارثة', 'know that Zayd ibn Ḥārithah', [226.0]],
  [227.5, 229.7, 'اليوم هو زيدُ بنُ *محمد*', 'from today is Zayd ibn Muḥammad;', [228.8]],
  [230.0, 231.2, 'يرثني *وأرثه*', 'he inherits from me, and I from him.”', [230.6]],
  [231.7, 235.9, 'نقله من *العبودية* إلى *سيدٍ* من سادات قريش في لحظةٍ واحدة', 'In a single moment he raised him from slavery to one of the masters of Quraysh.', [232.7, 233.8]],
  [236.2, 242.5, 'الأبُ لما رأى *حبَّ* هذا الطفل للنبي صلى الله عليه وسلم ورأى أنه', 'When the father saw this boy’s love for the Prophet ﷺ, and saw that he', [237.5]],
  [243.0, 245.7, 'انتقل من العبودية وأنه أصبح *سيدًا*', 'had passed from slavery to become a master —', [244.8]],
  [246.0, 249.2, 'طبعًا هذا الكلام قبل *تحريم* التبنّي', '(this was, of course, before adoption was prohibited) —', [247.4]],
  [249.5, 255.2, 'لما رأى الأب ذلك *اطمأنّت* نفسُه وسكت ورضي بهذا الأمر', 'seeing this, the father’s heart was at peace; he fell silent and accepted it.', [251.4]],
  [256.5, 261.6, 'شهد زيدُ بنُ حارثة *بدرًا* وأُحدًا والخندقَ والحديبيةَ وخيبر', 'Zayd ibn Ḥārithah was present at Badr, Uḥud, the Trench, al-Ḥudaybiyah and Khaybar,', [257.3]],
  [261.8, 264.2, 'واستُشهد في غزوة *مؤتة*', 'and was martyred at the Battle of Muʾtah.', [263.2]],
  [264.8, 268.6, 'ذهب رسولُ الله صلى الله عليه وسلم إلى أهله *ليعزّيهم*', 'The Messenger of Allah ﷺ went to his family to console them.', [267.2]],
  [268.9, 271.7, 'فعندما قدم إلى *بيته* رضي الله عنه', 'When he arrived at Zayd’s house,', [270.0]],
  [272.0, 276.5, '*تعلّقت* به ابنةُ زيدٍ وهي مجهشةٌ بالبكاء', 'Zayd’s daughter clung to him, sobbing.', [272.2]],
  [276.6, 280.4, 'وكانت المرةَ *الوحيدة* التي بكى فيها صلى الله عليه وسلم', 'It was the only time he ﷺ wept', [277.6]],
  [280.7, 284.2, 'حتى *انتحب*، أي ارتفع صوته بالبكاء', 'until he sobbed — his voice rising with weeping,', [281.6]],
  [284.8, 288.6, 'وهو ما وصفه النبي ببكاء *الحبيب* على *حبيبه*', 'which the Prophet described as “the weeping of a beloved for his beloved.”', [286.8, 287.8]],
  [289.8, 295.1, 'فقد كان زيدُ بنُ حارثة من *أحبّ* الناس إلى قلبه صلى الله عليه وسلم', 'For Zayd ibn Ḥārithah was among the dearest of people to his heart ﷺ', [291.6]],
  [295.5, 300.2, 'وأعزِّهم مكانةً عنده قبل الإسلام *وبعده*', 'and the most honoured by him — before Islam, and after.', [298.6]],
  [300.8, 305.2, '﴿فَلَمَّا قَضَىٰ *زَيۡدٞ* مِّنۡهَا وَطَرٗا﴾', '“So when Zayd had no further need of her…” — Al-Aḥzāb 33:37', [301.4], true],
]);

}
