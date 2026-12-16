{
/* زيد بن حارثة — الجزء ١ : الخطف والبحث (0 → 64.2 من الصوت الأصلي) */
OFF = 0; END = 64.2;
window.AUDIO = 'part1_audio.m4a';
window.BADGE = ['زيد بن حارثة · الجزء الأول', 'ZAYD IBN ḤĀRITHAH · PART 1 OF 3'];
SHAKES.push([8.1, .9], [17.45, .5], [52.0, .25], [58.4, .35], [62.4, .3]);

const DESERT_NIGHT = [[0, CH], [.55, mix(G, CH, .45)], [1, mix(G, BR, .25)]];
const DUSK = [[0, mix(CH, G, .5)], [.5, mix(G, BR, .45)], [.8, mix(BR, GOLD, .5)], [1, mix(GOLD, IV, .3)]];

// 1 · "the only Companion named in the Qur'an" — a mushaf in the dark, one word lights up
shot(0, 2.95, [0, 40, 1.0, 0, -30, 1.14], 'black', (t) => {
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .4)]]); stars(t, .5, 900); });
  layer(1, () => {
    mushaf(540, 1180, 1.5, t);
    const k = eo(prog(t, 1.3, 2.3));
    glow(705, 930, 260, GOLD, .7 * k); ctx.fillStyle = mix(BR, GOLD, k); ctx.fillRect(650, 925, 110, 9);
  });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 6, 2, 18));
});
// 2 · "Zayd ibn Harithah" — the man revealed at dawn, medallion
shot(2.95, 5.45, [0, 60, 1.08, 0, 0, 1.0], 'flash', (t) => {
  layer(.1, () => { sky(DUSK); glow(540, 1180, 900, GOLD, .45); });
  layer(.4, () => dune(1260, 60, mix(G, CH, .35), 2));
  layer(1, () => { dune(1420, 40, mix(CH, G, .2), 5); zaidAdult(540, 1420, 640, { sway: t, rim: 1 });
    medallion(540, 560, 145, 'زيد بن حارثة', 'رضي الله عنه', eo(prog(t, 3.15, 3.7))); });
  layer(1.4, () => motes(t, 40, IV, .5, [-200, 300, W + 400, 1300], 14, 3, 6));
});
// 3 · "what is his story?" — rewind: a tiny boy under an enormous sky
shot(5.45, 6.45, [0, 0, 1.25, 0, 0, 1.0], 'cut', (t) => {
  layer(.1, () => { sky(DESERT_NIGHT); stars(t, 1, 1100); moon(800, 420, 60); });
  layer(.6, () => dune(1330, 70, mix(G, CH, .6), 4));
  layer(1, () => { dune(1480, 30, CH, 8); child(540, 1470, 170, { rim: 1 }); });
});
// 4 · mother and son travelling at dusk
shot(6.45, 8.05, [-40, 0, 1.0, 40, -20, 1.06], 'black', (t) => {
  layer(.1, () => { sky(DUSK); glow(780, 1160, 700, GOLD, .5); });
  layer(.35, () => dune(1250, 70, mix(BR, CH, .35), 3));
  layer(1, () => {
    dune(1450, 50, mix(CH, BR, .25), 6);
    const x = 380 + (t - 6.45) * 60;
    woman(x, 1450, 520, { col: mix(G, CH, .35), sway: t * 3, rim: 1 });
    child(x + 150, 1450, 260, { walk: t * 7, rim: 1 });
    ctx.strokeStyle = mix(CH, BR, .3); ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(x + 70, 1450 - 250); ctx.lineTo(x + 120, 1450 - 130); ctx.stroke();
    // dust rising on the horizon
    dust(-200, 1000, 500, 300, t, prog(t, 7.0, 8.0), BR, 25, 9, .3);
  });
  layer(1.3, () => motes(t, 30, GOLD, .45, [-200, 300, W + 400, 1300], 22, 2, 4));
});
// 5 · raiders burst through the dust
shot(8.05, 11.2, [0, 0, 1.15, 0, 0, 1.0], 'cut', (t, p, lt) => {
  layer(.1, () => { sky([[0, mix(BR, CH, .4)], [1, mix(GOLD, BR, .4)]]); glow(540, 1100, 900, GOLD, .3); });
  layer(.4, () => { dune(1250, 60, mix(BR, CH, .5), 3); dust(-300, 700, W + 600, 700, t, 1, BR, 50, 3, .25); });
  layer(1, () => {
    dune(1480, 30, mix(CH, BR, .2), 6);
    [[0, 0, 1], [260, 60, .8], [-280, -40, .85]].forEach(([dx, dy, s], i) => horse(1500 - lt * 760 + dx - i * 60, 1480 + dy * .2, 1.1 * s, t, mix(CH, BR, .1 * i), i * 1.7));
  });
  layer(1.5, () => { dust(-300, 1100, W + 600, 900, t, 1.3, mix(BR, GOLD, .2), 40, 11, .35); motes(t, 70, GOLD, .7, [-200, 600, W + 400, 1300], -260, 5, 2); });
});
// 6 · "he was about eight" — a small sandal left in the sand, eight steps that stop
shot(11.2, 14.95, [0, 30, 1.12, 0, 0, 1.0], 'fade', (t) => {
  layer(.1, () => { sky([[0, mix(G, CH, .5)], [.7, mix(BR, G, .5)], [1, mix(GOLD, BR, .5)]]); });
  layer(.4, () => { dune(1150, 60, mix(BR, CH, .5), 2); woman(820, 1140, 150, { col: mix(CH, G, .3), rim: -1 }); });
  layer(1, () => {
    dune(1300, 30, mix(BR, CH, .3), 7);
    for (let i = 0; i < 8; i++) { const a = eo(prog(t, 12.2 + i * .18, 12.5 + i * .18)); const k = i / 7; ell(lerp(840, 420, k) + (i % 2 ? 16 : -16), lerp(1360, 1600, k), lerp(14, 28, k), lerp(6, 11, k), rgba(GOLD, .85 * a)); }
    sandal(330, 1640, 1.3, BR, -.35);
    glow(330, 1640, 260, GOLD, .25);
  });
  layer(1.3, () => motes(t, 60, IV, .4, [-200, 900, W + 400, 900], -90, 4, 3));
});
// 7 · Souq 'Ukaz — the boy weighed against coins
shot(14.95, 19.45, [0, -40, 1.0, 0, 40, 1.08], 'cut', (t) => {
  layer(.1, () => { sky([[0, mix(G, CH, .3)], [1, mix(GOLD, BR, .45)]]); glow(540, 900, 900, GOLD, .3); });
  layer(.35, () => { [[120, 1150, .9], [520, 1110, 1.1], [930, 1150, .9]].forEach(([x, y, s]) => tent(x, y, s, mix(BR, CH, .35))); tent(320, 1180, .6, mix(BR, CH, .5)); tent(760, 1185, .55, mix(BR, CH, .5)); });
  layer(.6, () => { ground(1140, mix(BR, CH, .5)); crowd(1150, 1400, 90, t, mix(CH, BR, .25), 4); });
  layer(1, () => {
    const settle = prog(t, 16.2, 17.45), ang = (1 - eo(settle)) * .22 * Math.sin(t * 3.2) + (1 - settle) * -.08;
    balance(540, 760, .95, ang, eo(prog(t, 17.4, 18.2)));
    const lx = 540 - Math.cos(ang) * 399, ly = 760 - Math.sin(ang) * 399 + 313, rx = 540 + Math.cos(ang) * 399, ry = 760 + Math.sin(ang) * 399 + 313;
    coins(lx, ly - 4, 24, .8, t);
    child(rx, ry - 4, 230, { rim: -1 });
  });
  layer(1.3, () => motes(t, 50, GOLD, .5, [-200, 300, W + 400, 1300], 10, 6, 12));
});
// 8 · Hakim ibn Hizam buys him
shot(19.45, 23.35, [30, 0, 1.08, -30, 0, 1.0], 'cut', (t) => {
  layer(.1, () => { sky([[0, mix(CH, G, .4)], [1, mix(BR, GOLD, .4)]]); glow(820, 1100, 800, GOLD, .35); });
  layer(.35, () => townRow(1180, .8, t));
  layer(1, () => {
    ground(1500, mix(BR, CH, .55));
    person(330, 1500, 700, { robe: IV, cloak: mix(BR, CH, .35), face: 'band', rim: 1, sway: t });
    medallion(330, 520, 125, 'حكيم بن حزام', 'رضي الله عنه', eo(prog(t, 20.2, 20.8)));
    bag(560, 1500, .9);
    child(780, 1500, 330, { rim: -1 });
  });
  layer(1.3, () => motes(t, 40, GOLD, .45, [-200, 300, W + 400, 1300], 12, 7, 10));
});
// 9 · Khadijah — a lamp-lit house; then a doorway of light (the Prophet ﷺ — light only)
shot(23.35, 29.5, [0, 0, 1.0, -60, -30, 1.12], 'fade', (t) => {
  const nl = eo(prog(t, 27.0, 28.2));
  layer(.1, () => { ctx.fillStyle = mix(BR, CH, .62); ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(.4, () => { houseDoor(900, 1380, 1.0, t, nl, nl, mix(BR, CH, .5)); });
  layer(1, () => {
    ground(1500, mix(BR, CH, .7));
    lamp(160, 1500, 1.2, t);
    woman(470, 1500, 640, { col: mix(G, CH, .25), rim: 1, sway: t * .7 });
    medallion(470, 560, 150, 'خديجة بنت خويلد', 'رضي الله عنها', eo(prog(t, 24.5, 25.1)));
    child(680, 1500, 300, { rim: 1 });
  });
  layer(1.3, () => motes(t, 40, GOLD, .5, [-200, 300, W + 400, 1300], 8, 8, 16));
});
// 10 · he is given to the Prophet ﷺ — the boy walks into the light
shot(29.5, 35.0, [0, 40, 1.0, 0, 120, 1.35], 'flash', (t) => {
  const inn = eio(prog(t, 30.0, 33.0));
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .5)]]); stars(t, .7, 900); });
  layer(.3, () => townRow(1320, .9, t));
  layer(1, () => {
    houseDoor(540, 1400, 1.1, t, 1, 1);
    nur(540, 1250, 70, t, .8, false);
    child(lerp(540, 540, inn), lerp(1700, 1410, inn), lerp(360, 250, inn), { rim: 1, walk: inn < 1 ? t * 6 : null, robe: mix(CH, BR, .4) });
  });
  layer(1.3, () => motes(t, 60, GOLD, .55, [-200, 300, W + 400, 1300], 6, 9, 20));
});
// 11 · the father and the family search by torchlight
shot(35.0, 38.3, [60, 0, 1.0, -60, 0, 1.06], 'black', (t) => {
  layer(.1, () => { sky(DESERT_NIGHT); stars(t, .9, 1000); moon(200, 380, 50, .7); });
  layer(.4, () => dune(1200, 80, mix(G, CH, .55), 1));
  layer(1, () => {
    dune(1450, 40, mix(CH, G, .25), 4);
    [[300, 560, 0], [520, 480, 1], [720, 500, 2], [900, 440, 3]].forEach(([x, h, i]) => {
      const xx = x + (t - 35) * 30;
      tribesman(xx, 1450 - i * 6, h, { walk: t * 5 + i, arms: 'lamp', rim: 1, sway: t + i });
      const tx = xx + h * .19 * 1.25, ty = 1450 - h * .5 - 20;
      glow(tx, ty - 40, 260, GOLD, .55); circ(tx, ty - 30, 14, IV);
      ctx.strokeStyle = BR; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(tx, ty); ctx.lineTo(tx, ty + 60); ctx.stroke();
    });
  });
  layer(1.3, () => motes(t, 30, GOLD, .5, [-200, 300, W + 400, 1300], 10, 10, 40));
});
// 12 · the map: routes go out in every direction — and find nothing
shot(38.3, 41.1, [0, 260, 1.25, 0, 200, 1.1], 'cut', (t) => {
  layer(1, () => mapBase(t));
  layer(1, () => {
    mapPin('kalb', 1, t, 1, 1.1);
    const ends = [[700, 120], [880, 520], [760, 800], [560, 1000], [300, 560], [180, 80], [620, 300]];
    ends.forEach((e, i) => { const p = eo(prog(t, 38.4 + i * .15, 39.9 + i * .1)); const fade = 1 - prog(t, 40.4, 41.0); route('kalb', e, p, (i % 2 ? 80 : -80), GOLD, fade);
      if (p >= 1) { ctx.strokeStyle = rgba(IV, .7 * fade); ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(e[0], e[1], 22, 0, Math.PI * 2); ctx.stroke(); } });
  });
});
// 13 · no news but poetry — a voice rings out over the desert, rings reach far tents
shot(41.1, 47.4, [0, 0, 1.0, 0, 40, 1.1], 'fade', (t) => {
  layer(.1, () => { sky(DESERT_NIGHT); stars(t, 1, 1000); moon(820, 360, 55); });
  layer(.3, () => { dune(1150, 70, mix(G, CH, .55), 3); [[100, 1130, .35], [950, 1120, .3], [700, 1135, .25]].forEach(([x, y, s]) => tent(x, y, s, mix(CH, G, .3))); caravan(-100 + (t - 41) * 20, 1150, .35, t, 4, mix(CH, G, .3)); });
  layer(1, () => {
    dune(1480, 50, mix(CH, G, .2), 6);
    P([[320, 1480], [380, 1360], [520, 1340], [620, 1380], [700, 1480]], mix(CH, BR, .25));
    tribesman(500, 1350, 480, { arms: 'up', rim: 1, sway: t });
    rings(500, 900, t, 46.4, 1, 5, GOLD, 1200, .32);
  });
  layer(1.3, () => motes(t, 30, GOLD, .4, [-200, 300, W + 400, 1300], 8, 11, 10));
});
// 14 · Harithah alone by the fire
shot(47.4, 51.6, [40, 40, 1.0, 0, 0, 1.1], 'cut', (t) => {
  layer(.1, () => { sky([[0, CH], [1, mix(G, CH, .55)]]); stars(t, .6, 900); });
  layer(.4, () => dune(1200, 60, mix(G, CH, .65), 2));
  layer(1, () => { ground(1500, mix(CH, G, .3)); campfire(640, 1500, 1.1, t); tribesman(380, 1500, 600, { rim: 1, sway: t * .5 }); sandal(560, 1540, .7, BR, .2); });
  layer(1.3, () => motes(t, 20, GOLD, .5, [-200, 300, W + 400, 1300], 6, 12, 30));
});
// 15 · "I wept for Zayd…" — the sandal in the firelight
shot(51.6, 55.0, [0, 0, 1.0, 0, -20, 1.18], 'cut', (t) => {
  layer(.1, () => { ctx.fillStyle = CH; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(1, () => { glow(700, 1080, 900, GOLD, .45 + .05 * noise1(t * 6)); ground(1200, mix(CH, BR, .2)); sandal(540, 1150, 3.4, BR, -.25); });
  layer(1.3, () => motes(t, 60, GOLD, .8, [100, 300, 900, 1100], 6, 13, 90));
});
// 16 · "alive and hoped for — or has death come?" — a lamp flares, then falters
shot(55.0, 58.1, [0, 0, 1.05, 0, 0, 1.0], 'cut', (t) => {
  const on = .25 + .75 * eo(prog(t, 55.3, 55.9)) - .65 * eo(prog(t, 56.9, 57.6)) + .05 * noise1(t * 10);
  layer(.1, () => { ctx.fillStyle = CH; ctx.fillRect(-600, -1200, W + 1200, H + 2400); });
  layer(1, () => { ground(1260, mix(CH, BR, .25)); lamp(500, 1260, 2.4, t, Math.max(.05, on)); });
});
// 17 · "By Allah I do not know…" — the father calls into the night
shot(58.1, 60.7, [0, 0, 1.1, 0, 0, 1.0], 'flash', (t) => {
  layer(.1, () => { sky(DESERT_NIGHT); stars(t, 1, 1000); moon(800, 420, 60); });
  layer(.5, () => dune(1250, 90, mix(G, CH, .6), 5));
  layer(1, () => { dune(1500, 70, CH, 2); tribesman(540, 1440, 520, { arms: 'up', rim: 1 }); rings(540, 950, t, 58.3, .9, 4, IV, 1100, .3); });
  layer(1.4, () => motes(t, 70, IV, .4, [-200, 300, W + 400, 1300], -60, 14, 4));
});
// 18 · "the plains, or the mountains?" — the camera sweeps out… and far away, one small light (the hook)
shot(60.7, 64.2, [360, 0, 1.15, -360, 60, 1.0], 'cut', (t) => {
  const hook = eo(prog(t, 62.6, 63.6));
  layer(.1, () => { sky(DESERT_NIGHT); stars(t, 1, 1100); });
  layer(.3, () => { mountains(1150, 1.2, mix(G, CH, .7), 2, 1.2); glow(860, 1070, 220, GOLD, .95 * hook); circ(860, 1070, 8, rgba(IV, hook)); });
  layer(.6, () => mountains(1350, .9, mix(G, CH, .5), 5, .9));
  layer(1, () => { dune(1560, 40, CH, 3); });
  layer(1.4, () => motes(t, 50, IV, .35, [-400, 300, W + 800, 1300], -40, 15, 3));
});

SUBS = SUBS.concat([
  [0.1, 2.85, 'الصحابيُّ *الوحيد* الذي ذُكر اسمُه في *القرآن*', 'The only Companion named in the Qurʾan:', [0.6, 2.2]],
  [3.0, 5.3, '*زيدُ* بنُ *حارثة* رضي الله عنه', 'Zayd ibn Ḥārithah, may Allah be pleased with him.', [3.15, 3.7]],
  [5.5, 6.35, 'ما هي *قصّته*؟', 'What is his story?', [5.8]],
  [6.45, 8.4, '*خُطف* زيدٌ من أمّه', 'Zayd was snatched from his mother', [6.7]],
  [8.6, 10.95, 'وهي في طريقها لزيارة *أهلها*', 'as she was travelling to visit her family.', [10.0]],
  [11.4, 14.75, 'وكان عمرُه آنذاك ما يقارب *الثمانَ* سنوات', 'He was about eight years old.', [12.9]],
  [15.3, 17.1, 'اللصوصُ الذين خطفوه', 'The thieves who took him', []],
  [17.3, 19.2, '*باعوه* في سوقِ *عكاظ*', 'sold him in the market of ʿUkāẓ.', [17.4, 18.5]],
  [19.8, 23.2, 'واشتراه *حكيمُ* بنُ حزامِ بنِ خويلد', 'Ḥakīm ibn Ḥizām ibn Khuwaylid bought him', [20.2]],
  [23.7, 26.3, 'وأهداه لعمّته *خديجةَ* بنتِ خويلد', 'and gave him to his aunt, Khadījah bint Khuwaylid,', [24.6]],
  [26.7, 29.3, 'بعد زواجها من *النبي* صلى الله عليه وسلم', 'after her marriage to the Prophet ﷺ.', [27.6]],
  [29.6, 30.75, 'فوهبته *للنبي*', 'She gave him to the Prophet ﷺ,', [29.9]],
  [31.1, 33.4, 'وعاش مع النبي في *بيته*', 'and he lived with him in his home —', [32.4]],
  [33.7, 34.8, 'وهذا قبل *الإسلام*', 'this was before Islam.', [34.0]],
  [35.3, 37.7, 'أبوه *حارثة* وأبناؤه وأعمامُ زيد', 'His father Ḥārithah, his sons and Zayd’s uncles', [35.6]],
  [38.0, 40.0, 'كانوا يبحثون عنه في *كلِّ* مكان', 'searched for him everywhere,', [39.0]],
  [40.3, 41.1, 'فما *وجدوه*', 'but never found him.', [40.5]],
  [41.7, 46.0, 'ولم يكن هناك *قنواتُ* تواصلٍ للنشر والدعاية والإعلان', 'There were no channels to spread news or make announcements', [42.4]],
  [46.3, 47.3, 'غيرَ *الشِّعر*', '— except poetry.', [46.5]],
  [47.5, 51.3, 'فكان حارثةُ يقول *متحسّرًا* على فقدِ ولده:', 'So Ḥārithah would say, grieving for his lost son:', [49.0]],
  [51.7, 54.8, 'بكيتُ على *زيدٍ* ولم أدرِ ما فعل', 'I wept for Zayd, not knowing what became of him —', [52.6], true],
  [55.0, 58.1, 'أحيٌّ *يُرجّى* أم أتى دونه *الأجل*؟', 'is he alive, still to be hoped for, or has death come before him?', [55.4, 57.0], true],
  [58.4, 60.6, 'فوالله ما أدري وإني *لسائلٌ*', 'By Allah, I do not know — and I keep asking:', [59.8], true],
  [60.8, 63.4, 'أغالكَ سهلُ الأرضِ أم غالكَ *الجبل*؟', 'did the plains take you, or the mountains?', [62.4], true],
]);

}
