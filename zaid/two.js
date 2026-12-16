// two-part cut: keep only the shots/subtitles inside [OFF, END]
function cutTo(off, end, badge, audio) {
  OFF = off; END = end; window.BADGE = badge; window.AUDIO = audio;
  const keep = SHOTS.filter(S => S.e > off + .01 && S.s < end - .01); SHOTS.length = 0; keep.forEach(S => SHOTS.push(S));
  SHOTS[0].tin = 'black'; SHOTS[0].s = Math.min(SHOTS[0].s, off); SHOTS[SHOTS.length - 1].e = Math.max(SHOTS[SHOTS.length - 1].e, end);
  SUBS = SUBS.filter(s => s[0] >= off - .05 && s[0] < end);
}
