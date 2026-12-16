{
/* زيد بن حارثة — الجزء ٢ : الفداء والتخيير (64.2 → 184.9 من الصوت الأصلي) */
OFF = 64.2; END = 184.9;
window.AUDIO = 'part2_audio.m4a';
window.BADGE = ['زيد بن حارثة · الجزء الثاني', 'ZAYD IBN ḤĀRITHAH · PART 2 OF 3'];
SHAKES.push([72.6, .35], [92.4, .3], [104.9, .25], [105.35, .25], [105.8, .25], [123.4, .4], [141.9, .3], [157.8, .45], [163.5, .3]);

const NIGHT = [[0, CH], [.55, mix(G, CH, .45)], [1, mix(G, BR, .25)]];
const DUSK = [[0, mix(CH, G, .5)], [.5, mix(G, BR, .45)], [.8, mix(BR, GOLD, .5)], [1, mix(GOLD, IV, .3)]];
const ROOM = mix(BR, CH, .62);

function pot(x, y, s, t) {
  campfire(x, y + 30 * s, s * .9, t, .8);
  ell(x, y - 60 * s, 150 * s, 110 * s, mix(CH, BR, .25)); ell(x, y - 150 * s, 150 * s, 28 * s, mix(BR, CH, .4));
  ctx.strokeStyle = GOLD; ctx.lineWidth = 6 * s; ctx.beginPath(); ctx.ellipse(x, y - 150 * s, 150 * s, 28 * s, 0, 0, Math.PI * 2); ctx.stroke();
  dust(x - 160 * s, y - 900 * s, 320 * s, 750 * s, t, 1.2, IV, 14, x, .18);
}
// the crossroads of the choice: left road → family's camp, right road → the doorway of light
function fork(t, la, ra) {
  sky([[0, CH], [.5, mix(G, CH, .4)], [1, mix(BR, G, .4)]]); stars(t, .8, 700);
  ground(900, mix(BR, CH, .55));
  // left destination: tents & campfire
  tent(170, 900, .45, mix(CH, BR, .3)); tent(320, 905, .32, mix(CH, BR, .3)); campfire(250, 910, .5, t, .35 + .65 * la);
  // right destination: doorway of light
  ctx.save(); houseDoor(900, 905, .42, t, 1, .4 + .6 * ra, mix(BR, CH, .5)); ctx.restore(); glow(900, 840, 300, GOLD, .35 * ra);
  const road = (x1, y1, a) => {
    ctx.fillStyle = mix(BR, IV, .12 + .1 * a); ctx.beginPath(); ctx.moveTo(440, 1560); ctx.lineTo(640, 1560); ctx.quadraticCurveTo(560, 1150, x1 + 22, y1); ctx.lineTo(x1 - 22, y1); ctx.quadraticCurveTo(520, 1150, 440, 1560); ctx.fill();
    ctx.strokeStyle = rgba(GOLD, .15 + .8 * a); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(540, 1560); ctx.quadraticCurveTo(540, 1150, x1, y1); ctx.stroke();
    if (a > .05) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = rgba(GOLD, .35 * a); ctx.lineWidth = 30; ctx.beginPath(); ctx.moveTo(540, 1560); ctx.quadraticCurveTo(540, 1150, x1, y1); ctx.stroke(); ctx.restore(); }
  };
  road(250, 920, la); road(900, 920, ra);
}

// A · the Kaaba, people circling it
shot(64.2, 68.1, [0, -60, 1.0, 0, 40, 1.1], 'black', (t) => {
  layer(.1, () => { sky(DUSK); glow(540, 1000, 900, GOLD, .35); });
  layer(.35, () => townRow(1150, .7, t));
  layer(1, () => { ground(1350, mix(BR, CH, .45)); tawaf(540, 1380, 430, 120, 70, t, mix(CH, BR, .2), false); kaaba(540, 1380, 1.25, t); tawaf(540, 1380, 430, 120, 70, t, mix(CH, BR, .2), true); });
  layer(1.3, () => motes(t, 40, GOLD, .45, [-200, 300, W + 400, 1300], 10, 1, 12));
});
// B · travellers from Kalb notice a young man by the Kaaba
shot(68.1, 70.45, [-80, 0, 1.0, 40, 0, 1.12], 'cut', (t) => {
  layer(.1, () => { sky(DUSK); });
  layer(.4, () => { ground(1250, mix(BR, CH, .45)); kaaba(780, 1260, .9, t); tawaf(780, 1260, 330, 90, 50, t, mix(CH, BR, .25), true); });
  layer(1, () => { ground(1520, mix(BR, CH, .55)); [[130, 600], [300, 640], [450, 580]].forEach(([x, h], i) => tribesman(x, 1520, h, { rim: 1, sway: t + i }));
    child(860, 1520, 470, { rim: -1, robe: mix(IV, BR, .25) }); glow(860, 1200, 300, GOLD, .2 * eo(prog(t, 68.4, 69.4))); });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1300], 10, 2, 10));
});
// C · "Are you Zayd?" — "Yes, I am Zayd."
shot(70.45, 73.6, [0, 0, 1.08, 0, 0, 1.0], 'cut', (t) => {
  const yes = eo(prog(t, 72.4, 72.9));
  layer(.1, () => { sky([[0, mix(CH, G, .3)], [1, mix(BR, GOLD, .4)]]); });
  layer(.5, () => { ground(1250, mix(BR, CH, .5)); kaaba(300, 1250, .7, t); });
  layer(1, () => { ground(1650, mix(BR, CH, .62)); tribesman(200, 1720, 1050, { rim: 1 }); child(760, 1620, 640, { rim: -1, robe: mix(IV, BR, .25), rimCol: mix(GOLD, IV, yes) }); glow(760, 1200, 500, GOLD, .35 * yes); });
  layer(1.3, () => motes(t, 30, GOLD, .4 + .4 * yes, [-200, 300, W + 400, 1300], 8, 3, 18));
});
// D · "your father has worn out his feet searching for you" — an endless trail of footprints
shot(73.6, 77.8, [0, -260, 1.0, 0, 120, 1.05], 'cut', (t) => {
  layer(.1, () => { sky(NIGHT); stars(t, .8, 900); moon(250, 300, 45); });
  layer(1, () => {
    ground(900, mix(BR, CH, .55)); dune(1000, 40, mix(BR, CH, .5), 3);
    for (let i = 0; i < 70; i++) { const k = i / 69; const x = 540 + Math.sin(k * 9) * lerp(30, 320, k), y = lerp(950, 2300, Math.pow(k, 1.2)), sc = lerp(.35, 1.7, k);
      ell(x + (i % 2 ? 16 : -16) * sc, y, 15 * sc, 7 * sc, rgba(GOLD, .3 + .5 * eo(prog(t, 73.8 + (1 - k) * 2.6, 74.3 + (1 - k) * 2.6)))); }
  });
  layer(1.4, () => motes(t, 60, IV, .35, [-200, 400, W + 400, 1300], -80, 4, 3));
});
// E · "I live in the house of a man named Muhammad ibn 'Abdillah…"
shot(77.8, 84.0, [0, 30, 1.0, 0, 0, 1.15], 'fade', (t) => {
  layer(.1, () => { sky(NIGHT); stars(t, .9, 900); });
  layer(.35, () => townRow(1220, .8, t));
  layer(.7, () => { houseDoor(700, 1380, .9, t, 1, eo(prog(t, 79.4, 80.6))); });
  layer(1, () => { ground(1560, mix(BR, CH, .6)); child(300, 1580, 560, { rim: 1, arms: 'lamp', robe: mix(IV, BR, .25) }); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 6, 5, 20));
});
// F · "tell my family I am well" — the travellers leave, carrying a small light north
shot(84.0, 87.2, [60, 0, 1.0, -60, 0, 1.05], 'cut', (t) => {
  const x = -200 + (t - 84) * 160;
  layer(.1, () => { sky(DUSK); glow(820, 1150, 700, GOLD, .45); });
  layer(.4, () => dune(1260, 60, mix(BR, CH, .45), 2));
  layer(1, () => { dune(1430, 40, mix(CH, BR, .25), 5); caravan(x, 1430, 1.0, t, 4, mix(CH, BR, .15)); glow(x + 470, 1290, 160, GOLD, .9); circ(x + 470, 1290, 9, IV); });
  layer(1.3, () => motes(t, 40, GOLD, .45, [-200, 300, W + 400, 1300], 18, 6, 6));
});
// G · map: the news travels Makkah → Banu Kalb
shot(87.2, 89.8, [0, -40, 1.05, 0, 80, 1.15], 'cut', (t) => {
  layer(1, () => mapBase(t));
  layer(1, () => { mapPin('mecca', 1, t, 1); route('mecca', 'kalb', eio(prog(t, 87.4, 89.3)), -140); mapPin('kalb', eo(prog(t, 89.0, 89.5)), t, 1); });
});
// H · the father rises; the family gather money
shot(89.8, 94.0, [0, 40, 1.1, 0, 0, 1.0], 'flash', (t) => {
  const k = eo(prog(t, 90.0, 91.2));
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .5)]]); stars(t, .7, 900); });
  layer(.5, () => { dune(1220, 60, mix(G, CH, .6), 3); tent(840, 1220, .6, mix(CH, G, .3)); });
  layer(1, () => { ground(1520, mix(CH, BR, .25)); campfire(540, 1520, 1.2, t, .6 + .4 * k);
    tribesman(330, 1520, lerp(420, 640, k), { rim: 1 }); tribesman(760, 1520, 600, { rim: -1, sway: t }); tribesman(900, 1525, 560, { rim: -1, sway: t + 1 });
    [[470, 1590], [620, 1600], [560, 1640]].forEach(([x, y], i) => { const a = eo(prog(t, 91.6 + i * .4, 92.1 + i * .4)); if (a > 0) { ctx.save(); ctx.globalAlpha = a; bag(x, y, .55); ctx.restore(); } }); });
  layer(1.3, () => motes(t, 30, GOLD, .6, [-200, 300, W + 400, 1300], 6, 7, 40));
});
// I · the caravan heads south to Makkah at sunrise
shot(94.0, 98.1, [-60, 0, 1.0, 60, -20, 1.06], 'cut', (t) => {
  layer(.1, () => { sky([[0, mix(G, CH, .3)], [.6, mix(BR, GOLD, .45)], [1, mix(GOLD, IV, .4)]]); glow(250, 1180, 700, IV, .4); });
  layer(.35, () => dune(1220, 70, mix(BR, CH, .35), 4));
  layer(1, () => { dune(1440, 40, mix(CH, BR, .3), 6); caravan(1150 - (t - 94) * 130, 1440, 1.1, t, 5, mix(CH, BR, .1)); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], -20, 8, 6));
});
// J · Makkah by night — they search the lanes, until one door glows
shot(98.1, 104.5, [120, 0, 1.0, -80, 40, 1.12], 'fade', (t) => {
  const found = eo(prog(t, 103.5, 104.4));
  layer(.1, () => { sky(NIGHT); stars(t, 1, 900); moon(900, 330, 45); });
  layer(.35, () => townRow(1150, .7, t));
  layer(.7, () => { townRow(1300, 1.0, t, mix(BR, CH, .5)); houseDoor(820, 1420, .75, t, 1, .15 + .85 * found); });
  layer(1, () => { ground(1560, mix(BR, CH, .62)); [[180, 560], [320, 600], [450, 540]].forEach(([x, h], i) => tribesman(x + (t - 98) * 25, 1570, h, { rim: 1, walk: t * 4 + i })); });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1300], 6, 9, 15));
});
// K · they knock, ask permission, and enter — the door opens onto light
shot(104.5, 108.2, [0, 0, 1.0, 0, 60, 1.2], 'cut', (t) => {
  const open = eio(prog(t, 106.2, 107.4));
  layer(.1, () => { ctx.fillStyle = mix(BR, CH, .55); ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(1, () => { houseDoor(540, 1500, 1.9, t, open, .2 + .8 * open); tribesman(190, 1800, 900, { rim: 1 }); });
  layer(1.3, () => motes(t, 40, GOLD, .3 + .5 * open, [-200, 300, W + 400, 1300], 6, 10, 20));
});
// L · they meet the Prophet ﷺ — light only — and begin with praise
shot(108.2, 115.0, [0, 40, 1.0, 0, -20, 1.1], 'flash', (t) => {
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(.5, () => { nur(540, 820, 95, t, 1); });
  layer(1, () => { ground(1500, mix(BR, CH, .72)); [[230, 700, 0], [540, 760, 1], [850, 690, 2]].forEach(([x, h, i]) => tribesman(x, 1700, h, { rim: i === 0 ? -1 : 1, sway: t + i, arms: i === 1 && t > 110 ? 'up' : 'down' })); });
  layer(1.3, () => motes(t, 40, GOLD, .55, [-200, 300, W + 400, 1300], 5, 11, 20));
});
// M · "you are the people of generosity, of the rifadah" — feeding the pilgrims by the Kaaba
shot(115.0, 120.3, [0, 0, 1.12, 0, 30, 1.0], 'fade', (t) => {
  layer(.1, () => { sky(NIGHT); stars(t, .8, 900); });
  layer(.4, () => { ground(1180, mix(BR, CH, .5)); kaaba(540, 1190, .8, t); tawaf(540, 1190, 280, 70, 40, t, mix(CH, BR, .2), true); });
  layer(1, () => { ground(1500, mix(BR, CH, .6)); crowd(1260, 1420, 40, t, mix(CH, BR, .1), 9); pot(250, 1400, 1.1, t); pot(830, 1420, 1.2, t + 2); });
  layer(1.3, () => motes(t, 30, GOLD, .5, [-200, 300, W + 400, 1300], 6, 12, 30));
});
// N · "we have brought this money to ransom him" — coins spill before the light
shot(120.3, 125.0, [0, -40, 1.15, 0, 0, 1.0], 'cut', (t) => {
  const spill = eo(prog(t, 123.0, 124.0));
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); glow(540, 600, 900, GOLD, .35); });
  layer(1, () => { ground(1350, mix(BR, CH, .72)); bag(330, 1420, 1.6); bag(760, 1440, 1.4); coins(540, 1470, 30 + Math.floor(spill * 30), 1.3, t, spill * 1.6); });
  layer(1.3, () => motes(t, 50, GOLD, .6, [-200, 300, W + 400, 1300], 6, 13, 20));
});
// O · "whom do you mean?" — "Zayd ibn Harithah."
shot(125.0, 130.6, [0, 0, 1.0, 0, 0, 1.12], 'cut', (t) => {
  const ask = Math.exp(-Math.pow((t - 127.6) * 1.8, 2));
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(.6, () => nur(540, 860, 90 + 25 * ask, t, 1));
  layer(1, () => { ground(1500, mix(BR, CH, .72)); medallion(540, 1250, 140, 'زيد بن حارثة', 'رضي الله عنه', eo(prog(t, 129.0, 129.6))); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 5, 14, 20));
});
// P · "I am his father Harithah, and these are his uncles and brothers"
shot(130.6, 138.5, [-60, 0, 1.0, 40, 0, 1.08], 'cut', (t) => {
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(.4, () => { glow(1050, 800, 900, GOLD, .55); nur(1080, 820, 70, t, .8, false); });
  layer(1, () => { ground(1560, mix(BR, CH, .72)); tribesman(120, 1560, 560, { rim: 1, sway: t }); tribesman(260, 1565, 590, { rim: 1, sway: t + 1 }); tribesman(560, 1600, 840, { rim: 1 }); bag(800, 1640, .7); bag(900, 1650, .6); });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 5, 15, 20));
});
// Q · "shall I show you something better than that?"
shot(138.5, 144.4, [0, 0, 1.0, 0, -30, 1.18], 'flash', (t) => {
  const k = eo(prog(t, 141.2, 142.2));
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(.6, () => { nur(540, 820, 90 + 40 * k, t, 1); lightRays(540, 820, 24, 1500, GOLD, .12 * k, t, Math.PI * 2, 0); });
  layer(1, () => { ground(1560, mix(BR, CH, .72)); [[200, 700], [880, 690]].forEach(([x, h], i) => tribesman(x, 1760, h, { rim: i ? -1 : 1 })); });
  layer(1.3, () => motes(t, 50, GOLD, .6, [-200, 300, W + 400, 1300], 5, 16, 20));
});
// R · "we bring Zayd and let him choose"
shot(144.4, 147.3, [0, 0, 1.0, 0, 0, 1.06], 'cut', (t) => {
  const w = eo(prog(t, 144.5, 146.6));
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(.5, () => nur(900, 800, 70, t, .9, false));
  layer(1, () => { ground(1560, mix(BR, CH, .72)); tribesman(170, 1600, 640, { rim: 1 }); child(lerp(1180, 600, w), 1580, 520, { rim: 1, walk: w < 1 ? t * 5 : null, robe: mix(IV, BR, .25) }); });
});
// S · the crossroads: one road to the family, one to the light
shot(147.3, 157.4, [0, 60, 1.0, 0, 120, 1.1], 'fade', (t) => {
  const la = eo(prog(t, 148.2, 149.0)) * (1 - .6 * eo(prog(t, 151.3, 152.2))), ra = eo(prog(t, 152.3, 153.1));
  layer(.6, () => fork(t, la, ra));
  layer(.6, () => child(540, 1530, 330, { rim: 1, robe: mix(IV, BR, .25) }));
  layer(1.3, () => motes(t, 40, GOLD, .45, [-200, 300, W + 400, 1300], 6, 17, 10));
});
// T · "you have been fair" — the balance comes to rest, level
shot(157.4, 158.9, [0, 0, 1.12, 0, 0, 1.0], 'flash', (t) => {
  const ang = .2 * Math.exp(-(t - 157.4) * 3) * Math.cos((t - 157.4) * 9);
  layer(.1, () => { ctx.fillStyle = CH; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(1, () => balance(540, 650, 1.0, ang, eo(prog(t, 157.7, 158.3))));
});
// U · they bring Zayd; he sees his father, uncles and brothers
shot(158.9, 163.3, [0, 0, 1.0, 0, 40, 1.12], 'fade', (t) => {
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(.5, () => { [[300, 600], [450, 640], [620, 680], [780, 620]].forEach(([x, h], i) => tribesman(x, 1250, h * .75, { rim: 1, sway: t + i })); });
  layer(1, () => { ground(1550, mix(BR, CH, .72)); glow(540, 1200, 700, GOLD, .25); child(540, 1800, 820, { rim: 1, robe: mix(IV, BR, .25) }); });
  layer(1.3, () => motes(t, 30, GOLD, .45, [-200, 300, W + 400, 1300], 5, 18, 20));
});
// V · he weeps; his father embraces him
shot(163.3, 168.5, [0, 0, 1.0, 0, -40, 1.15], 'cut', (t) => {
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); glow(540, 1000, 900, GOLD, .4); });
  layer(1, () => { ground(1560, mix(BR, CH, .72));
    tribesman(470, 1560, 760, { rim: 1 });
    child(620, 1560, 540, { rim: 1, robe: mix(IV, BR, .25) });
    ctx.strokeStyle = mix(CH, BR, .25); ctx.lineWidth = 46; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(540, 1560 - 600); ctx.quadraticCurveTo(650, 1560 - 560, 680, 1560 - 440); ctx.stroke();
    ctx.strokeStyle = rgba(GOLD, .8); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(560, 1560 - 618); ctx.quadraticCurveTo(675, 1560 - 575, 705, 1560 - 440); ctx.stroke(); });
  layer(1.3, () => motes(t, 50, GOLD, .55, [-200, 300, W + 400, 1300], 4, 19, 25));
});
// W · "my son, we brought this money to ransom you; here are your brothers and uncles"
shot(168.5, 176.2, [40, 0, 1.0, -40, 0, 1.06], 'cut', (t) => {
  layer(.1, () => { ctx.fillStyle = ROOM; ctx.fillRect(-600, -1200, W + 1200, H + 2400); glow(200, 800, 800, GOLD, .3); });
  layer(.5, () => { [[160, 560], [300, 600], [420, 570]].forEach(([x, h], i) => tribesman(x, 1300, h * .8, { rim: -1, sway: t + i })); });
  layer(1, () => { ground(1560, mix(BR, CH, .72)); bag(330, 1600, .9); coins(470, 1610, 20, .8); tribesman(820, 1720, 900, { rim: -1, arms: t > 173.9 ? 'lamp' : 'down' }); });
  layer(1.3, () => motes(t, 40, GOLD, .45, [-200, 300, W + 400, 1300], 5, 20, 20));
});
// X · "the choice is in your hands" — alone in a pool of light
shot(176.2, 179.5, [0, 0, 1.15, 0, 0, 1.0], 'flash', (t) => {
  layer(.1, () => { ctx.fillStyle = CH; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(1, () => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = vgrad(0, 1500, [[0, rgba(GOLD, .0)], [1, rgba(GOLD, .3)]]); ctx.beginPath(); ctx.moveTo(470, -200); ctx.lineTo(610, -200); ctx.lineTo(820, 1500); ctx.lineTo(260, 1500); ctx.fill(); ctx.restore();
    ell(540, 1500, 290, 60, rgba(GOLD, .35)); child(540, 1500, 620, { rim: 1, robe: mix(IV, BR, .25) }); });
  layer(1.3, () => motes(t, 50, GOLD, .6, [300, 0, 480, 1500], 2, 21, 30));
});
// Y · the crossroads again — the camera rises… which road? (cliffhanger)
shot(179.5, 184.9, [0, 160, 1.15, 0, -60, .95], 'cut', (t) => {
  const la = eo(prog(t, 180.4, 181.0)) * (1 - .7 * eo(prog(t, 182.4, 183.0))), ra = eo(prog(t, 183.5, 184.1));
  layer(.6, () => fork(t, la, ra));
  layer(.6, () => child(540, 1530, 330, { rim: 1, robe: mix(IV, BR, .25) }));
  layer(1.3, () => motes(t, 40, GOLD, .45, [-200, 300, W + 400, 1300], 6, 22, 10));
});

SUBS = SUBS.concat([
  [64.5, 67.9, 'وفي يومٍ من الأيام كان قومٌ يطوفون حول *الكعبة*', 'One day, some people circling the Kaʿbah', [67.0]],
  [68.2, 70.3, 'فرأوا *زيدًا* فسألوه:', 'saw Zayd, and asked him:', [68.6]],
  [70.6, 71.3, 'أنت *زيد*؟', '“Are you Zayd?”', [70.8]],
  [71.5, 73.3, 'قال: نعم، أنا *زيد*', 'He said: “Yes, I am Zayd.”', [72.6]],
  [74.4, 77.5, 'قالوا: أبوك *حفيت* أقدامُه بحثًا عنك', 'They said: “Your father has worn his feet out searching for you.”', [76.2]],
  [78.0, 81.8, 'قال: أنا أعيش في بيت رجلٍ اسمُه *محمدُ* بنُ عبد الله', 'He said: “I live in the house of a man named Muḥammad ibn ʿAbdillāh,', [80.0]],
  [82.2, 83.7, 'من بني *هاشم* من قريش', 'of Banū Hāshim, of Quraysh.', [82.6]],
  [84.2, 86.7, 'أبلغوا أهلي أني *بخير* وفي سلام', 'Tell my family I am well and at peace.”', [85.4]],
  [87.5, 89.5, 'رجعوا إلى حارثة فأخبروه *الخبر*', 'They went back to Ḥārithah with the news.', [88.8]],
  [90.0, 93.8, 'فجمع أعمامَ زيدٍ وإخوانَه وجمعوا *مالًا* واتجهوا', 'He gathered Zayd’s uncles and brothers; they collected money and set out', [92.4]],
  [94.1, 98.0, 'إلى *مكة* يريدون أن يفتدوا زيدًا بهذا المال', 'for Makkah, to ransom Zayd with it.', [94.4]],
  [98.2, 101.9, 'بحثوا عن *بيت* النبي صلى الله عليه وسلم', 'They looked for the house of the Prophet ﷺ —', [99.0]],
  [102.4, 103.6, 'طبعًا قبل *البعثة*', 'before his prophethood —', [102.8]],
  [103.6, 104.4, 'حتى *وجدوه*', 'until they found it.', [103.8]],
  [104.6, 107.7, 'وقرعوا *الباب* واستأذنوا بالدخول فدخلوا', 'They knocked, asked permission, and went in.', [104.9]],
  [108.4, 109.9, 'فلما التقوا بالنبي صلى الله عليه وسلم', 'When they met the Prophet ﷺ,', []],
  [110.0, 112.6, 'بدأوا *يُثنون* على بني هاشمٍ وعبد المطلب', 'they began praising Banū Hāshim and ʿAbd al-Muṭṭalib,', [111.0]],
  [112.7, 114.7, 'يقدّمون *الثناءَ* حتى يقدّموا *الطلب*', 'offering praise before making their request:', [113.2, 114.2]],
  [115.2, 117.4, 'وأنت جدُّك *عبدُ* *المطلب*', '“And you — your grandfather is ʿAbd al-Muṭṭalib;', [115.8, 116.2]],
  [117.8, 119.9, 'أنتم أصحابُ *الكرم*، أنتم أصحابُ *الرِّفادة*', 'you are the people of generosity, who feed the pilgrims.', [118.4, 119.4]],
  [120.4, 122.1, 'وإنّ لنا عندك *غلامًا*', 'We have a boy with you,', [121.3]],
  [122.4, 124.9, 'وقد أتينا بهذا *المال* لنفتديه', 'and we have brought this money to ransom him.”', [123.4]],
  [125.2, 128.4, 'قال صلى الله عليه وسلم: من *تقصدون*؟', 'He ﷺ said: “Whom do you mean?”', [127.6]],
  [128.9, 130.4, 'قالوا: *زيدُ* بنُ حارثة', 'They said: “Zayd ibn Ḥārithah.', [129.2]],
  [131.0, 135.6, 'أنا أبوه *حارثة*، وهؤلاء أعمامُه وإخوانُه', 'I am his father, Ḥārithah, and these are his uncles and brothers,', [131.9]],
  [136.1, 138.4, 'وقد أتينا بهذا المال *لنفتديه*', 'and we have brought this money to ransom him.”', [137.2]],
  [138.8, 140.8, 'فقال النبي صلى الله عليه وسلم:', 'The Prophet ﷺ said:', []],
  [141.1, 143.0, 'ألا أدلُّكم على *خيرٍ* من ذلك؟', '“Shall I show you something better than that?”', [141.9]],
  [143.4, 144.3, 'قالوا: وما *ذاك*؟', 'They said: “What is it?”', [143.7]],
  [144.5, 147.1, 'قال: نأتي بزيدٍ *ونخيّره*', 'He said: “We bring Zayd and let him choose.', [146.2]],
  [147.4, 151.2, 'فإن أراد أن يذهب *معكم*، يذهب ولكم المال', 'If he wants to go with you, he goes — and the money is yours.', [148.4]],
  [151.6, 153.2, 'وإن أراد أن يبقى *معي*', 'And if he wants to stay with me,', [152.6]],
  [153.6, 157.0, 'يبقى معي، ولستُ *بتاركٍ* رجلًا يريدني', 'he stays — I will not turn away a man who wants me.”', [155.2]],
  [157.5, 158.9, 'قالوا: *أنصفت*', 'They said: “You have been fair.”', [157.8]],
  [159.0, 163.1, 'فأتوا *بزيد*، فلما رأى أباه وأعمامَه وإخوانَه', 'They brought Zayd. When he saw his father, his uncles and his brothers,', [159.3]],
  [163.4, 165.0, '*بكى*، واحتضنه أبوه', 'he wept, and his father embraced him.', [163.5]],
  [165.1, 168.3, 'وكان موقفًا *مؤثّرًا* من أروع المواقف', 'It was one of the most moving of moments.', [166.4]],
  [168.8, 170.3, 'فقال حارثة: يا *بُنيّ*', 'Ḥārithah said: “My son,', [169.6]],
  [170.7, 173.6, 'إنّا أتينا بهذا المال لكي *نفتديك*', 'we have brought this money to ransom you,', [172.2]],
  [173.9, 175.9, 'وهؤلاء *إخوانُك* وأعمامُك', 'and here are your brothers and your uncles.', [174.4]],
  [176.3, 179.3, 'وقد أخبرنا محمدٌ بأن الأمر *بيدك*', 'Muḥammad has told us the choice is yours:', [178.6]],
  [179.6, 182.3, 'فإن أردتَ أن تذهب *معنا*، تذهب ولنا المال', 'if you want to come with us, you come — and we keep the money;', [180.8]],
  [182.7, 184.7, 'وإن أردتَ أن تبقى *معه*، تبقى', 'if you want to stay with him, you stay.”', [183.8]],
]);

}
