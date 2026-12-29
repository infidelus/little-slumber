/* Looking in at the window. Everybody drawn is really in there, doing what they really are doing. */
"use strict";

const ROOM = { w: 372, h: 250, floor: 152 };
const SITTING = /crossword|paper|wireless|cup of tea|lunch|reading|quiet half|knitting|cribbage|dominoes|service|quiz|council|drawing|at school|circle/;
/* What somebody is holding, or has in front of them, by what they are up to. Drawn with their hands at 0, 0. */
const HOLDING = [
  [/crossword|paper|small print/, (c, r) => { r(-9, -7, 18, 13, "#f4f0e2"); c.fillStyle = "#8a8578"; for (let i = 0; i < 4; i++) c.fillRect(-7, -5 + i * 3, i % 2 ? 6 : 14, 1); }],
  [/cup of tea|visiting|rehearsal/, (c, r) => { r(-3, -4, 7, 6, "#f4f0e2"); c.beginPath(); c.arc(5, -1, 2.2, -1.5, 1.5); c.stroke(); steam(c, 0, -6); }],
  [/quiet half|quiz|darts|double top|puddings/, (c, r) => { r(-3, -7, 7, 10, "#d9a13a"); c.fillStyle = "#fff8e6"; c.fillRect(-2.6, -8, 6.2, 2.6); }],
  [/lunch|bun/, (c, r) => { c.fillStyle = "#f4f0e2"; c.beginPath(); c.ellipse(0, 1, 9, 3, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#c98a4a"; c.beginPath(); c.arc(0, 0, 5, Math.PI, 0); c.closePath(); c.fill(); c.stroke(); }],
  [/knitting/, (c, r) => { c.lineWidth = 1.6; c.beginPath(); c.moveTo(-7, -6); c.lineTo(5, 3); c.moveTo(7, -6); c.lineTo(-5, 3); c.stroke(); for (let i = 0; i < 7; i++) r(-4 + Math.sin(i) * 1.4, 2 + i * 4, 8, 4.4, i % 2 ? "#c4553f" : "#d9b54a"); }],
  [/sponge/, (c, r) => { c.fillStyle = "#c9d6d4"; c.beginPath(); c.moveTo(-10, -4); c.lineTo(10, -4); c.quadraticCurveTo(8, 7, 0, 7); c.quadraticCurveTo(-8, 7, -10, -4); c.fill(); c.stroke(); c.lineWidth = 2; c.beginPath(); c.moveTo(2, -4); c.lineTo(8, -15); c.stroke(); }],
  [/reading|cribbage|circle/, (c, r) => { r(-9, -6, 9, 11, "#a5533f"); r(0, -6, 9, 11, "#a5533f"); r(-7.6, -5, 7.6, 9, "#f4f0e2"); r(0, -5, 7.6, 9, "#f4f0e2"); }],
  [/dominoes/, (c, r) => { for (let i = 0; i < 4; i++) r(-9 + i * 4.8, -6, 4, 8, "#2b2622"); }],
  [/choir|service/, (c, r) => { r(-7, -6, 14, 10, "#3d6690"); }],
  [/post/, (c, r) => { r(-8, -5, 13, 9, "#f4f0e2"); c.beginPath(); c.moveTo(-8, -5); c.lineTo(-1.5, 0); c.lineTo(5, -5); c.stroke(); }],
  [/few bits/, (c, r) => { r(-7, 0, 14, 9, "#b98a4a"); c.beginPath(); c.arc(0, 0, 6, Math.PI, 0); c.stroke(); r(-4, -4, 4, 5, "#c4553f"); r(1, -6, 3, 7, "#4d7a45"); }],
  [/council/, (c, r) => { r(-6, -5, 11, 9, "#f4f0e2"); }],
  [/drawing/, (c, r) => { r(-8, -5, 16, 11, "#f4f0e2"); c.strokeStyle = "#c4553f"; c.beginPath(); c.arc(-1, 0, 3, 0, 7); c.stroke(); }],
  [/notebook|beat/, (c, r) => { r(-3, -5, 7, 9, "#26343a"); }],
  [/noisy/, (c, r) => { r(-8, 0, 16, 10, "#c4553f"); c.lineWidth = 2; c.beginPath(); c.moveTo(-9, -8); c.lineTo(-2, 0); c.moveTo(9, -10); c.lineTo(3, 0); c.stroke(); }],
  [/building something/, (c, r) => { r(-9, 22, 8, 8, "#d9b54a"); r(0, 22, 8, 8, "#3d6690"); r(-5, 14, 8, 8, "#c4553f"); }],
  [/other sock/, (c, r) => { c.fillStyle = "#c4553f"; c.beginPath(); c.moveTo(-3, -4); c.lineTo(3, -4); c.lineTo(3, 5); c.lineTo(9, 8); c.lineTo(8, 12); c.lineTo(-3, 10); c.closePath(); c.fill(); c.stroke(); }],
];
function steam(c, x, y) { c.save(); c.strokeStyle = "rgba(255,255,255,.6)"; c.lineWidth = 1.3; c.beginPath(); c.moveTo(x - 1, y); c.quadraticCurveTo(x - 4, y - 4, x - 1, y - 7); c.quadraticCurveTo(x + 2, y - 10, x, y - 13); c.stroke(); c.restore(); }

/* One room, ready to have people put in it. */
class Room {
  constructor(canvas, place) { this.canvas = canvas; this.c = canvas.getContext("2d"); this.place = place; this.spots = []; }
  flags(y, colours) { const c = this.c; c.lineWidth = 1; c.strokeStyle = INK; for (let i = 0; i < 18; i++) { const at = (t) => y + Math.sin(((t % 6) / 6) * Math.PI) * 12, x = 6 + i * 20; this.poly(colours[i % colours.length], [x, at(i + .1)], [x + 15, at(i + .75)], [x + 7, at(i + .4) + 14]); } c.lineWidth = 1.6; }
  box(x, y, w, h, colour, line = INK) { const c = this.c; c.fillStyle = colour; c.fillRect(x, y, w, h); if (line) { c.strokeStyle = line; c.strokeRect(x, y, w, h); } }
  poly(colour, ...points) { const c = this.c; c.fillStyle = colour; c.strokeStyle = INK; c.beginPath(); points.forEach(p => c.lineTo(...p)); c.closePath(); c.fill(); c.stroke(); }
  disc(x, y, r, colour, s = 1) { const c = this.c; c.fillStyle = colour; c.strokeStyle = INK; c.beginPath(); c.ellipse(x, y, r, r * s, 0, 0, 7); c.fill(); c.stroke(); }
  shell(wall, floor, boards = true) {
    const c = this.c, { w, h, floor: f } = ROOM; c.fillStyle = wall; c.fillRect(0, 0, w, f); c.fillStyle = floor; c.fillRect(0, f, w, h - f);
    if (boards) { c.strokeStyle = "rgba(50,35,20,.22)"; c.lineWidth = 1; c.beginPath(); for (let i = -6; i < 16; i++) { c.moveTo(w / 2 + (i - 5) * 26, f); c.lineTo(w / 2 + (i - 5) * 48, h); } c.stroke(); }
    c.lineWidth = 1.6; this.box(-2, f - 7, w + 4, 7, "#f1e8d2");
  }
  window(x, y, w = 58, h = 56) {
    const c = this.c, dark = darkness(), sky = { clear: "#a9d3e6", cloud: "#b8c6cc", drizzle: "#a3b1b8", rain: "#8e9ea8", storm: "#76848f", fog: "#ccd2d2", snow: "#dbe3e8", wind: "#b3ccd6" }[state.sky];
    c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.fillStyle = sky; c.fillRect(x, y, w, h); c.fillStyle = `rgba(24,32,70,${dark * .86})`; c.fillRect(x, y, w, h);
    if (dark > .7 && state.sky === "clear") { c.fillStyle = "#fff3c9"; c.beginPath(); c.arc(x + w * .72, y + 14, 5, 0, 7); c.fill(); for (let i = 0; i < 6; i++) c.fillRect(x + scatter(i, 2) * w, y + scatter(i, 3) * h * .6, 1.2, 1.2); }
    c.globalAlpha = 1 - dark * .7; c.fillStyle = state.snow > 2 ? "#eef3f6" : PALETTES[state.season].grass; c.beginPath(); c.ellipse(x + w / 2, y + h + 6, w * .9, 20, 0, 0, 7); c.fill(); c.globalAlpha = 1;
    const wet = { drizzle: 9, rain: 20, storm: 30, snow: 22 }[state.sky] || 0, t = calm || !state.speed ? 0 : performance.now() / (state.sky === "snow" ? 60 : 8);
    c.strokeStyle = "rgba(230,240,250,.8)"; c.fillStyle = "#fff"; c.lineWidth = 1; for (let i = 0; i < wet; i++) { const a = x + scatter(i, 11) * w, b = y + (scatter(i, 12) * h + t) % h; if (state.sky === "snow") { c.beginPath(); c.arc(a, b, 1.3, 0, 7); c.fill(); } else { c.beginPath(); c.moveTo(a, b); c.lineTo(a - 1.5, b + 5); c.stroke(); } }
    c.restore(); c.strokeStyle = "#f1e8d2"; c.lineWidth = 4; c.strokeRect(x, y, w, h); c.lineWidth = 2; c.beginPath(); c.moveTo(x + w / 2, y); c.lineTo(x + w / 2, y + h); c.moveTo(x, y + h / 2); c.lineTo(x + w, y + h / 2); c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.2; c.strokeRect(x - 2.6, y - 2.6, w + 5.2, h + 5.2); c.lineWidth = 1.6;
  }
  curtains(x, y, colour, w = 58, h = 56) { this.poly(colour, [x - 14, y - 8], [x + 9, y - 8], [x + 3, y + h * .6], [x - 6, y + h + 8], [x - 14, y + h + 8]); this.poly(colour, [x + w + 14, y - 8], [x + w - 9, y - 8], [x + w - 3, y + h * .6], [x + w + 6, y + h + 8], [x + w + 14, y + h + 8]); }
  picture(x, y, w, h, n) { this.box(x, y, w, h, "#7a5535"); const c = this.c; c.fillStyle = ["#a9d3e6", "#d9c795", "#b9c9b2"][n % 3]; c.fillRect(x + 3, y + 3, w - 6, h - 6); c.fillStyle = "#6d8a55"; c.beginPath(); c.ellipse(x + w / 2, y + h - 5, w * .36, h * .22, 0, 0, 7); c.fill(); if (n % 3 === 1) { c.fillStyle = "#79446b"; c.beginPath(); c.arc(x + w / 2, y + h / 2, h * .2, 0, 7); c.fill(); } }
  shelf(x, y, w, things) { this.box(x, y, w, 4, "#7a5535"); const n = Math.floor(w / 11); for (let i = 0; i < n; i++) things(x + 3 + i * 11, y, i); }
  fire(x, lit) {
    const c = this.c, f = ROOM.floor; this.box(x, f - 62, 66, 62, "#a7675a"); c.strokeStyle = "rgba(60,30,25,.35)"; c.lineWidth = 1; c.beginPath(); for (let i = 1; i < 7; i++) { c.moveTo(x, f - 62 + i * 9); c.lineTo(x + 66, f - 62 + i * 9); } c.stroke(); c.lineWidth = 1.6;
    this.box(x - 6, f - 68, 78, 7, "#7a5535"); this.poly("#2a2422", [x + 14, f], [x + 14, f - 30], [x + 20, f - 38], [x + 46, f - 38], [x + 52, f - 30], [x + 52, f]);
    if (lit) { const t = calm || !state.speed ? 0 : performance.now() / 160; for (let i = 0; i < 5; i++) { const s = 12 + Math.sin(t + i * 2) * 4; c.fillStyle = ["#d9532c", "#ef8b32", "#f6c945"][i % 3]; c.beginPath(); c.moveTo(x + 19 + i * 5, f - 3); c.quadraticCurveTo(x + 18 + i * 6, f - s, x + 24 + i * 5, f - s - 8); c.quadraticCurveTo(x + 29 + i * 5, f - s, x + 28 + i * 5, f - 3); c.fill(); } }
    c.strokeStyle = INK; this.box(x + 18, f - 5, 30, 5, "#5a4632");
    this.disc(x + 33, f - 78, 9, "#f4f0e2"); c.beginPath(); for (const [turn, len] of [[state.now / 720, 4], [state.now / 60, 7]]) { const a = turn * Math.PI * 2 - Math.PI / 2; c.moveTo(x + 33, f - 78); c.lineTo(x + 33 + Math.cos(a) * len, f - 78 + Math.sin(a) * len); } c.stroke();
  }
  tree(x, y) { const c = this.c; this.box(x - 6, y - 9, 12, 9, "#a5533f"); for (let i = 0; i < 4; i++) this.poly(["#2f5a3d", "#356444", "#3c6e4b", "#447853"][i], [x - 24 + i * 5, y - 9 - i * 14], [x, y - 34 - i * 14], [x + 24 - i * 5, y - 9 - i * 14]); for (let i = 0; i < 13; i++) { const h = scatter(i, 40); this.c.fillStyle = ["#f4c74f", "#e2604a", "#8fc4e0", "#fff3c9"][i % 4]; c.beginPath(); c.arc(x + (scatter(i, 41) - .5) * 38 * (1 - h), y - 13 - h * 52, 2.4, 0, 7); c.fill(); } }
  /* The same sort of wireless as yours. The dial lights up if anybody is listening to it. */
  wireless(x, y, on) {
    const c = this.c; c.fillStyle = "#8f5f38"; c.strokeStyle = INK; c.beginPath(); c.roundRect(x, y - 21, 32, 21, [8, 8, 1, 1]); c.fill(); c.stroke(); this.box(x + 4, y - 17.5, 24, 6.5, "#c9ad78", "#5a371f"); this.box(x + 4, y - 9, 24, 4, on ? "#ffe9ae" : "#4a4030", "#5a371f"); if (!on) return;
    const g = c.createRadialGradient(x + 16, y - 8, 2, x + 16, y - 8, 34); g.addColorStop(0, "rgba(255,214,130,.5)"); g.addColorStop(1, "rgba(255,214,130,0)"); c.fillStyle = g; c.fillRect(x - 18, y - 42, 68, 68); c.fillStyle = c.strokeStyle = "#3a2317"; c.lineWidth = 1.2;
    for (let i = 0; i < 2; i++) { const k = calm || !state.speed ? .35 + i * .3 : (performance.now() / 2600 + i / 2) % 1, nx = x + 8 + i * 13 + Math.sin(k * 6 + i) * 4, ny = y - 23 - k * 22; c.globalAlpha = Math.min(1, (1 - k) * 2, k * 5); c.beginPath(); c.ellipse(nx, ny, 2.4, 1.8, -.4, 0, 7); c.fill(); c.beginPath(); c.moveTo(nx + 2.1, ny); c.lineTo(nx + 2.1, ny - 8); c.lineTo(nx + 5, ny - 6); c.stroke(); } c.globalAlpha = 1; c.lineWidth = 1.6;
  }
  cat(x, y, colour) { const c = this.c; this.disc(x, y - 7, 15, colour, .5); this.disc(x - 12, y - 10, 6.5, colour, .9); this.poly(colour, [x - 17, y - 14], [x - 17, y - 21], [x - 12, y - 16]); this.poly(colour, [x - 11, y - 16], [x - 8, y - 21], [x - 7, y - 14]); c.lineWidth = 3; c.beginPath(); c.moveTo(x + 13, y - 4); c.quadraticCurveTo(x + 2, y + 1, x - 7, y - 3); c.stroke(); c.lineWidth = 1.6; }

  person(f, x, y, seat, extra = {}) {
    const c = this.c, child = f.age < 16, k = (child ? .5 + f.age * .024 : { short: .9, middling: 1, tall: 1.09 }[f.height]) * 1.05, sit = seat && f.age >= 3, t = calm || !state.speed ? 0 : Math.sin(performance.now() / 700 + f.seed * 9), coat = world.coats[f.coat];
    c.save(); c.translate(x, y); c.lineWidth = 1.5; c.lineJoin = c.lineCap = "round";
    c.fillStyle = "rgba(30,25,20,.22)"; c.beginPath(); c.ellipse(0, 0, 15 * k, 4 * k, 0, 0, 7); c.fill(); c.scale(k, k);
    if (sit && !extra.back) { this.box(-13, -40, 26, 30, "#8a6240"); this.box(-14, -17, 28, 6, "#a87c50"); this.box(-13, -11, 4, 11, "#8a6240"); this.box(9, -11, 4, 11, "#8a6240"); }
    c.strokeStyle = INK; c.lineWidth = 4.5; c.beginPath(); if (sit) { c.moveTo(-4, -12); c.lineTo(-5, -1); c.moveTo(4, -12); c.lineTo(5, -1); } else { c.moveTo(-4, -14); c.lineTo(-4, -1); c.moveTo(4, -14); c.lineTo(4, -1); } c.stroke(); c.lineWidth = 1.5;
    this.poly(coat, [-10, -12], [-8, -35], [8, -35], [10, -12]);
    const hy = -44 + t * .5; this.disc(0, hy, 8.4, f.skin); const old = f.age > 62; c.fillStyle = f.age < 1 ? f.skin : old ? "#dcdad4" : f.hair; c.beginPath(); c.arc(0, hy - 1.6, 8.7, Math.PI * (f.seed % .2 + .96), Math.PI * 2.03); c.quadraticCurveTo(2, hy - 6, -8, hy - 1); c.fill(); c.stroke();
    if (extra.back) {          // seen from behind, looking at whatever is on
      this.disc(0, hy, 8.6, old ? "#dcdad4" : f.hair); c.strokeStyle = coat; c.lineWidth = 6; c.beginPath(); for (const s of [-1, 1]) { c.moveTo(s * 9, -31); c.lineTo(s * 11, -20); } c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.5;
      if (sit) { this.box(-13, -30, 26, 22, "#8a6240"); this.box(-13, -8, 4, 8, "#8a6240"); this.box(9, -8, 4, 8, "#8a6240"); }
      if (extra.hat) this.poly(extra.hat, [-6, hy - 6], [0, hy - 24], [6, hy - 6]);
      if (extra.paper) this.poly(extra.paper, [-8, hy - 4], [-9, hy - 14], [-5, hy - 9], [-2.5, hy - 15], [0, hy - 9], [2.5, hy - 15], [5, hy - 9], [9, hy - 14], [8, hy - 4]);
      c.restore(); this.spots.push([x, y - 26 * k, 17 * k, 30 * k, f.id]); return;
    }
    if (f.coat.length % 3 === 0 && !old) { this.disc(0, hy - 10, 3.8, f.hair); }
    c.fillStyle = INK; for (const s of [-3, 3]) { c.beginPath(); c.arc(s, hy + .5, 1.05, 0, 7); c.fill(); } c.lineWidth = 1.1; c.beginPath(); c.arc(0, hy + 2.6, 2.6, .3, Math.PI - .3); c.stroke(); c.lineWidth = 1.5;
    const held = HOLDING.find(([like]) => like.test(f.activity)), hand = -22 + t;
    c.strokeStyle = INK; c.lineWidth = 6; c.beginPath(); for (const s of [-1, 1]) { c.moveTo(s * 8, -31); if (held) { c.lineTo(s * 11, -23); c.lineTo(s * 6, hand); } else c.lineTo(s * 11, -17); } c.stroke(); c.strokeStyle = coat; c.lineWidth = 3.8; c.stroke(); c.lineWidth = 1.4; c.strokeStyle = INK;
    if (held) { c.save(); c.translate(0, hand); held[1](c, (a, b, w, h, colour) => { c.fillStyle = colour; c.fillRect(a, b, w, h); c.strokeStyle = INK; c.strokeRect(a, b, w, h); }); c.restore(); }
    if (extra.hat) this.poly(extra.hat, [-6, hy - 6], [0, hy - 24], [6, hy - 6]);
    if (extra.paper) this.poly(extra.paper, [-8, hy - 4], [-9, hy - 14], [-5, hy - 9], [-2.5, hy - 15], [0, hy - 9], [2.5, hy - 15], [5, hy - 9], [9, hy - 14], [8, hy - 4]);
    if (extra.dart) { c.lineWidth = 6; c.beginPath(); c.moveTo(8, -31); c.lineTo(17, -40); c.stroke(); c.strokeStyle = coat; c.lineWidth = 3.8; c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.6; c.beginPath(); c.moveTo(14, -43); c.lineTo(24, -45); c.stroke(); }
    if (extra.flowers) for (const [a, b, k] of [[-4, -24, "#f3b6c5"], [4, -24, "#fff"], [0, -28, "#e2475f"], [0, -21, "#f4d35e"]]) this.disc(a, b, 3.6, k);
    c.restore(); this.spots.push([x, y - 26 * k, 17 * k, 30 * k, f.id]);
  }
  bed(f, x, y, n) {
    const c = this.c, small = f.age < 12, w = small ? 54 : 68; this.box(x, y - 34, 6, 34, "#7a5535"); this.box(x + w, y - 24, 5, 24, "#7a5535"); this.box(x + 6, y - 17, w - 6, 11, "#f1e8d2"); this.box(x + 7, y - 24, 19, 8, "#fff");
    this.disc(x + 18, y - 26, 7, f.skin); c.fillStyle = f.age < 1 ? f.skin : f.age > 62 ? "#dcdad4" : f.hair; c.beginPath(); c.arc(x + 17, y - 27.4, 7, Math.PI * .8, Math.PI * 1.9); c.fill(); c.lineWidth = 1; c.beginPath(); c.arc(x + 19.5, y - 26, 2, .3, 2.6); c.stroke(); c.lineWidth = 1.6;
    const up = calm || !state.speed ? 0 : Math.sin(performance.now() / 900 + n) * 1.4; this.poly(["#79446b", "#3d6690", "#4d7a45", "#a5533f", "#c08a2d"][n % 5], [x + 27, y - 6], [x + 27, y - 19], [x + 38, y - 28 - up], [x + w - 12, y - 25 - up], [x + w, y - 17], [x + w, y - 6]);
    c.fillStyle = "#f4f0e2"; c.font = "italic 15px Fell, Georgia, serif"; const z = calm || !state.speed ? .5 : (performance.now() / 2600 + n * .37) % 1; c.globalAlpha = Math.sin(z * Math.PI); c.fillText("z", x + 28 + z * 9, y - 36 - z * 16); c.globalAlpha = 1; this.spots.push([x + w / 2, y - 17, w / 2, 19, f.id]);
  }
}

/* What each sort of building has in it. */
const ROOMS = {
  /* Christmas dinner, all of it. Crackers that have been pulled are no longer on the table. */
  feast(r, crackers) {
    const c = r.c; r.box(26, 196, 320, 26, "#f7f3e6"); r.poly("#fffdf4", [34, 184], [338, 184], [348, 200], [24, 200]); c.fillStyle = "#c4453a"; for (let i = 0; i < 16; i++) { c.beginPath(); c.arc(36 + i * 20, 215, 2.4, 0, 7); c.fill(); }
    r.disc(186, 193, 25, "#cfd8d6", .2); r.disc(186, 184, 16, "#b8743a", .62); for (const s of [-1, 1]) { r.disc(186 + s * 14, 188, 6, "#c98a4a", .7); r.box(186 + s * 20 - 2, 183, 4, 5, "#f7f3e6"); }
    r.disc(118, 193, 13, "#cfd8d6", .35); for (const [x, y] of [[111, 189], [118, 190], [125, 189], [114, 185], [122, 185], [118, 181]]) r.disc(x, y, 3.8, "#6f9a4a");
    r.disc(254, 194, 13, "#cfd8d6", .3); r.disc(254, 186, 9.5, "#4a2f24", .85); r.poly("#fff8e6", [246, 181], [262, 181], [259, 186], [255, 183], [250, 187]); r.disc(254, 176, 2.2, "#c4453a"); if (!calm) { c.globalAlpha = .5; const f = performance.now() / 160; r.poly("#6fb3e0", [246, 178], [250, 168 + Math.sin(f) * 3], [254, 174], [258, 166 + Math.cos(f) * 3], [262, 178]); c.globalAlpha = 1; }
    for (const x of [78, 292]) { r.box(x - 2.5, 172, 5, 20, "#c4453a"); r.disc(x, 167 + (calm ? 0 : Math.sin(performance.now() / 190 + x) * .8), 3, "#f4d35e", 1.6); }
    for (let i = 0; i < Math.min(6, crackers); i++) { const x = 48 + i * 54 + (i > 2 ? 8 : 0); r.box(x - 7, 194, 14, 6, HATS[(i * 2) % 5]); r.poly(HATS[(i * 2) % 5], [x - 7, 197], [x - 13, 193], [x - 13, 201]); r.poly(HATS[(i * 2) % 5], [x + 7, 197], [x + 13, 193], [x + 13, 201]); }
  },
  home(r, n, folk) {
    const c = r.c, mine = state.cottage && r.place.id === state.cottage.place; if (mine) yourWalls(r); else r.shell(["#d9c9a3", "#c9d0b8", "#dcb9a0", "#bfcad0", "#d6c3cf"][n % 5], ["#a87c50", "#94694a", "#b58c5e"][n % 3]);
    c.fillStyle = "rgba(255,255,255,.16)"; if (!mine) for (let i = 0; i < 90; i++) { c.beginPath(); c.arc((i % 15) * 26 + (Math.floor(i / 15) % 2) * 13, 12 + Math.floor(i / 15) * 24, n % 2 ? 3 : 1.8, 0, 7); c.fill(); }
    r.window(40, 38); if (!mine) { r.curtains(40, 38, ["#a5533f", "#4d7a6a", "#79446b", "#c08a2d"][n % 4]); const hung = madeFor(r.place.id, "quilt"); if (hung) hungUp(c, hung, 121, 34, 46); else r.picture(124, 40, 38, 30, n); } r.fire(180, state.temp < 13);
    r.shelf(272, 56, 80, (x, y, i) => i % 4 === 3 ? r.disc(x + 4, y - 5, 4.4, "#c4553f") : r.box(x, y - 14 - (i * n) % 5, 7, 14 + (i * n) % 5, ["#3d6690", "#c4553f", "#4d7a45", "#e0ae4d"][(i + n) % 4])); r.box(280, ROOM.floor - 44, 66, 44, "#8a6240"); for (const d of [0, 1]) { r.box(284 + d * 31, ROOM.floor - 40, 27, 36, "#9c7350"); r.disc(284 + d * 31 + (d ? 4 : 23), ROOM.floor - 22, 1.8, "#e0ae4d"); }
    { const hung = mine && madeFor(r.place.id, "quilt"), soft = madeFor(r.place.id, "cushion"); if (hung) draped(c, hung, 288, ROOM.floor - 44, 50, 31); if (soft) cushionOn(c, soft, 266, ROOM.floor - 1, 25); } c.strokeStyle = INK; c.lineWidth = 1.6;
    potsOnTheSill(c, r.place.id); r.wireless(298, ROOM.floor - 44, folk.some(f => /wireless/.test(f.activity)));
    if (mine) yourThings(r); else { c.fillStyle = ["#79446b", "#3d6690", "#a5533f"][n % 3]; c.globalAlpha = .55; c.beginPath(); c.ellipse(186, 214, 130, 24, 0, 0, 7); c.fill(); c.globalAlpha = 1; }
    if (state.month === 12) { r.tree(332, 172); c.strokeStyle = "#4d7a45"; c.lineWidth = 4; c.beginPath(); c.moveTo(176, 88); c.quadraticCurveTo(213, 102, 250, 88); c.stroke(); c.lineWidth = 1.6; }
    if (folk.some(f => /4\.15/.test(f.activity))) { c.strokeStyle = "#5a4632"; c.lineWidth = 5; c.setLineDash([2, 4]); c.beginPath(); c.ellipse(186, 236, 120, 10, 0, 0, 7); c.stroke(); c.setLineDash([]); c.lineWidth = 1.6; const a = calm || !state.speed ? 4 : performance.now() / 1500; for (let i = 0; i < 3; i++) { const b = a - i * .22; r.box(186 + Math.cos(b) * 120 - 10, 236 + Math.sin(b) * 10 - 13, 20, 12, i ? "#a5533f" : "#2f5a3d"); if (!i) { r.box(186 + Math.cos(b) * 120 - 7, 236 + Math.sin(b) * 10 - 19, 5, 6, INK); steam(c, 182 + Math.cos(b) * 120, 214 + Math.sin(b) * 10); } } }
  },
  pub(r) {
    const c = r.c; r.shell("#c99a5e", "#7d5638"); for (let x = 0; x < 380; x += 74) r.box(x - 4, 0, 9, ROOM.floor - 7, "#5a4030"); r.box(-2, 0, 380, 9, "#5a4030"); r.window(18, 40, 46, 48);
    for (const y of [48, 78]) r.shelf(92, y, 122, (x, y, i) => { r.box(x, y - 15, 6, 15, ["#4d7a45", "#c08a2d", "#7a3f34", "#8fb0b8"][(i + y) % 4]); r.box(x + 1.6, y - 20, 3, 5, "#4a3a2c"); });
    r.disc(258, 56, 21, "#26211d"); r.disc(258, 56, 16, "#f1e8d2"); c.fillStyle = "#a83026"; for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5; c.beginPath(); c.moveTo(258, 56); c.arc(258, 56, 16, a, a + Math.PI / 10); c.fill(); } r.disc(258, 56, 3, "#4d7a45"); r.fire(296, state.temp < 15);
  },
  bar(r) { r.box(84, 114, 142, 46, "#6b4630"); r.box(78, 108, 154, 8, "#94694a"); for (let i = 0; i < 4; i++) r.box(92 + i * 34, 122, 26, 32, "#7d5638"); for (const x of [120, 134, 148]) { r.box(x, 90, 5, 18, "#f1e8d2"); r.disc(x + 2.5, 89, 3.4, "#26211d"); } },
  shop(r) { r.shell("#cfd8c4", "#a08a6c"); for (const y of [46, 78, 110]) r.shelf(16, y, 214, (x, y, i) => i % 3 ? r.box(x, y - 16, 8, 16, ["#c4553f", "#3d6690", "#e0ae4d", "#79446b", "#f1e8d2"][(i * 3 + y) % 5]) : r.disc(x + 4, y - 6, 5, ["#d9792b", "#8fae55", "#c4453a"][(i + y) % 3])); r.window(268, 32, 74, 62); },
  counter(r, colour = "#7a8f6a") { r.box(18, 122, 160, 42, colour); r.box(12, 115, 172, 8, "#94694a"); r.box(34, 96, 26, 19, "#8b9698"); r.box(37, 89, 20, 8, "#dfe8e4"); },
  bakery(r) { const shown = state.wedding.window; r.shell("#ead9b8", "#a67c58"); r.box(20, 62, 104, 84, "#a7675a"); r.poly("#2a2422", [44, 128], [44, 100], [58, 88], [86, 88], [100, 100], [100, 128]); r.c.fillStyle = "#ef8b32"; r.c.beginPath(); r.c.ellipse(72, 122, 22, 7, 0, 0, 7); r.c.fill(); for (const y of [54, 88]) r.shelf(150, y, 118, (x, y, i) => i % 2 ? null : r.disc(x + 8, y - 6, 9, i % 4 ? "#c98a4a" : "#b06f36", .62)); r.window(296, 36); if (shown) { r.box(290, 88, 60, 5, "#7a5535"); drawCake(r.c, 320, 88, .5, shown, shown.tiers.length > 3 && shown.tiers[0] !== "fruit"); } },
  school(r, n) { const c = r.c; r.shell("#d3d9b4", "#b08a5c"); r.window(16, 34, 48, 54); r.box(94, 26, 182, 86, "#7a5535"); r.box(100, 32, 170, 74, "#2f4a40", null); c.fillStyle = "#eef0e2"; c.font = "19px Fell, Georgia, serif"; c.textAlign = "center"; const a = 3 + state.day % 7, b = 2 + state.month; c.fillText(`${a} ducks + ${b} ducks`, 185, 62); c.fillText("= too many ducks", 185, 88); c.textAlign = "left"; r.disc(320, 78, 20, "#7fa8ad"); c.fillStyle = "#8fae55"; c.beginPath(); c.ellipse(314, 72, 8, 5, .5, 0, 7); c.ellipse(327, 85, 6, 5, 0, 0, 7); c.fill(); r.box(317, 98, 6, 10, "#7a5535"); r.box(296, 108, 50, 38, "#94694a"); },
  surgery(r) { const c = r.c; r.shell("#cfe0dc", "#b9b3a0", false); r.window(20, 34); r.box(112, 24, 62, 88, "#fff"); c.fillStyle = INK; c.textAlign = "center"; ["D", "UC", "KSA", "REIN", "THEPO", "NDAGAIN"].forEach((t, i) => { c.font = `${22 - i * 3}px Georgia, serif`; c.fillText(t, 143, 44 + i * 13 - i * i * .4); }); c.textAlign = "left"; const x = 226; c.strokeStyle = "#7a5535"; c.lineWidth = 3; c.beginPath(); c.moveTo(x + 22, 146); c.lineTo(x + 22, 26); c.lineTo(x, 26); c.lineTo(x, 34); c.stroke(); c.lineWidth = 1.6; r.disc(x, 43, 9, "#f4f0e2"); c.fillStyle = INK; c.beginPath(); c.arc(x - 3, 43, 2, 0, 7); c.arc(x + 3, 43, 2, 0, 7); c.fill(); c.strokeStyle = "#8a8578"; c.lineWidth = 3; c.beginPath(); c.moveTo(x, 53); c.lineTo(x, 96); for (let i = 0; i < 4; i++) { c.moveTo(x - 9, 60 + i * 7); c.lineTo(x + 9, 60 + i * 7); } c.moveTo(x - 7, 96); c.lineTo(x + 7, 96); c.moveTo(x - 5, 96); c.lineTo(x - 5, 134); c.moveTo(x + 5, 96); c.lineTo(x + 5, 134); c.moveTo(x - 9, 60); c.lineTo(x - 15, 88); c.moveTo(x + 9, 60); c.lineTo(x + 15, 88); c.stroke(); c.lineWidth = 1.6; r.box(276, 104, 84, 14, "#f1e8d2"); r.box(280, 118, 6, 28, "#8b9698"); r.box(350, 118, 6, 28, "#8b9698"); r.box(280, 96, 22, 9, "#fff"); },
  hall(r) { const c = r.c; r.shell("#d6cfa9", "#b58c5e"); r.window(14, 36, 44, 52); r.window(314, 36, 44, 52); r.box(84, 18, 204, 108, "#3a2a26"); for (let i = 0; i < 4; i++) { r.poly("#a5383f", [84 + i * 13, 18], [97 + i * 13, 18], [95 + i * 10, 122], [84 + i * 9, 122]); r.poly("#a5383f", [288 - i * 13, 18], [275 - i * 13, 18], [277 - i * 10, 122], [288 - i * 9, 122]); } r.box(76, 122, 220, 24, "#8a6240"); c.fillStyle = "#e0ae4d"; for (let i = 0; i < 22; i++) { c.beginPath(); c.arc(88 + i * 9.4, 18, 5, 0, Math.PI); c.fill(); } r.box(322, 118, 30, 28, "#94694a"); r.box(328, 96, 18, 22, "#b9c2c2"); r.disc(337, 95, 5, "#8b9698"); steam(c, 337, 88); },
  table(r) { r.box(66, 196, 240, 9, "#94694a"); r.box(78, 205, 7, 36, "#7a5535"); r.box(287, 205, 7, 36, "#7a5535"); r.box(170, 188, 28, 8, "#f4f0e2"); r.disc(226, 192, 6, "#f4f0e2", .7); },
  church(r) { const c = r.c; r.shell("#c9c2ae", "#a39c8a", false); for (const x of [40, 270]) { c.fillStyle = "#6a7f94"; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(x, 118); c.lineTo(x, 52); c.quadraticCurveTo(x + 8, 24, x + 31, 14); c.quadraticCurveTo(x + 54, 24, x + 62, 52); c.lineTo(x + 62, 118); c.closePath(); c.save(); c.fill(); c.clip(); const glow = 1 - darkness() * .65; for (let i = 0; i < 28; i++) { c.globalAlpha = glow; c.fillStyle = ["#c4453a", "#e0ae4d", "#3d6690", "#4d7a45", "#79446b"][(i * 7 + (x > 99)) % 5]; c.fillRect(x + (i % 4) * 16, 12 + Math.floor(i / 4) * 16, 14, 14); } c.globalAlpha = 1; c.fillStyle = "#f4f0e2"; c.beginPath(); c.ellipse(x + 29, 80, 13, 8, 0, 0, 7); c.arc(x + 42, 70, 6, 0, 7); c.fill(); c.restore(); c.stroke(); } r.box(150, 92, 72, 50, "#f1e8d2"); r.box(144, 86, 84, 8, "#94694a"); for (const x of [158, 210]) { r.box(x, 66, 5, 20, "#f4f0e2"); c.fillStyle = "#f6c945"; c.beginPath(); c.ellipse(x + 2.5, 61, 2.4, 5, 0, 0, 7); c.fill(); } c.strokeStyle = "#e0ae4d"; c.lineWidth = 4; c.beginPath(); c.moveTo(186, 86); c.lineTo(186, 48); c.moveTo(174, 60); c.lineTo(198, 60); c.stroke(); c.lineWidth = 1.6; },
  farm(r) { const c = r.c; r.shell("#d8b98c", "#9a8263", false); r.window(26, 38); r.fire(140, state.temp < 13); r.shelf(238, 60, 116, (x, y, i) => i % 2 ? r.disc(x + 4, y - 7, 6, "#f1e8d2") : null); for (let i = 0; i < 3; i++) { const x = 254 + i * 38, y = 142 - (i % 2) * 2, peck = calm || !state.speed ? 0 : Math.max(0, Math.sin(performance.now() / 420 + i * 2)) * 5; r.disc(x, y - 9, 11, ["#f4f0e2", "#a5673f", "#f4f0e2"][i], .75); r.disc(x - 10, y - 18 + peck, 5, ["#f4f0e2", "#a5673f", "#f4f0e2"][i]); c.fillStyle = "#c4453a"; c.beginPath(); c.arc(x - 10, y - 24 + peck, 2.6, 0, 7); c.fill(); r.poly("#e0ae4d", [x - 15, y - 19 + peck], [x - 20, y - 17 + peck], [x - 14, y - 15 + peck]); } },
};

/* What makes tonight different: drawn behind everybody, and in front of the furniture. */
const HATS = ["#c4453a", "#e0ae4d", "#3d6690", "#4d7a45", "#79446b"];
const OCCASIONS = {
  halloween(r) { const c = r.c; for (const [x, y, k] of [[40, 128, 1.5], [186, 116, 2.3], [330, 116, 1.3]]) { c.save(); c.translate(x, y); c.scale(k, k); r.disc(0, 0, 9, "#d9792b", .82); c.fillStyle = "#ffe07a"; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 5.5, -1); c.lineTo(s * 3.2, -4.5); c.lineTo(s * 1.4, -1); c.fill(); } c.beginPath(); c.moveTo(-5, 1.5); c.lineTo(-2.5, 3); c.lineTo(0, 1.8); c.lineTo(2.5, 3); c.lineTo(5, 1.5); c.lineTo(0, 5.5); c.fill(); r.box(-1, -10.5, 2, 3.6, "#4d6b35"); c.restore(); } r.flags(26, ["#d9792b", "#33203c"]); },
  veg(r) { const c = r.c, kind = state.veg[0]; r.flags(26, HATS); r.box(94, 104, 184, 20, "#f1ead6"); for (let i = 0; i < 5; i++) { c.save(); c.translate(114 + i * 36, 105); VEG[kind](c, [17, 25, 32, 21, 14][i]); c.restore(); } r.disc(186, 114, 7, "#c4453a"); },
  harvest(r) { const c = r.c; r.flags(26, ["#d9a13a", "#a5533f", "#4d7a45"]); r.box(94, 106, 184, 18, "#f1ead6"); for (let i = 0; i < 6; i++) { const x = 110 + i * 30; if (i % 3 === 0) r.disc(x, 97, 11, "#c98a4a", .75); else if (i % 3 === 1) r.disc(x, 97, 11, "#d9792b", .8); else { r.box(x - 6, 90, 12, 16, "#8fb0b8"); r.disc(x, 87, 6, "#e0ae4d"); } } },
  nye(r) { r.flags(16, HATS); const c = r.c; for (let i = 0; i < 9; i++) { const x = 20 + i * 42, y = 30 + scatter(i, 5) * 16; c.strokeStyle = INK; c.lineWidth = .8; c.beginPath(); c.moveTo(x, y + 9); c.lineTo(x - 2, y + 28); c.stroke(); c.lineWidth = 1.6; r.disc(x, y, 8, HATS[i % 5], 1.15); } },
  bakeoff(r) { r.flags(26, HATS); r.box(70, 108, 232, 16, "#f1ead6"); Object.keys(BATTER).forEach((name, i) => drawBake(r.c, 98 + i * 44, 107, .22, { name, flavour: Object.keys(BITS)[i] })); },
  jumble(r) { r.flags(26, HATS); r.box(70, 106, 232, 18, "#f1ead6"); ["teapot", "scarf", "hat", "kite", "lid", "book", "vase"].forEach((name, i) => { r.c.save(); r.c.translate(88 + i * 33, 105); r.c.scale(.55, .55); r.c.strokeStyle = INK; r.c.lineWidth = 1.6; EXHIBITS[name](r.c); r.c.restore(); }); },
  candles(r) { const c = r.c; for (const [x, y] of [[60, 190], [186, 108], [310, 190]]) { r.box(x - 3, y - 16, 6, 16, "#fbf3dc"); c.fillStyle = "#f3a23c"; c.beginPath(); c.ellipse(x, y - 21, 2.6, 5, 0, 0, 7); c.fill(); } },
  wedding(r) { r.flags(14, ["#fff", "#f3b6c5"]); },
  breakfast(r) { r.flags(26, ["#fff", "#f3b6c5", "#f6e39a"]); },
};
let bill = null, billFor = "";         // who is in the pantomime, fetched once a day when it is wanted
function playbill() { const key = state.date; if (billFor !== key) { billFor = key; bill = null; get("panto").then(p => { bill = p; }).catch(() => {}); } return bill; }

/* Put everybody somewhere sensible: at the back and the front, evenly spaced. */
function drawRoom(r) {
  const c = r.c, p = r.place, folk = [...figures.values()].filter(f => f.inside === p.id).sort((a, b) => a.id.localeCompare(b.id, undefined, { numeric: true })), inBed = folk.filter(f => f.activity === "asleep" || f.activity === "heading home to bed"), up = folk.filter(f => !inBed.includes(f));
  c.setTransform(2, 0, 0, 2, 0, 0); c.lineWidth = 1.6; c.lineJoin = c.lineCap = "round"; r.spots = [];
  const kind = ROOMS[p.kind] ? p.kind : "home"; ROOMS[kind](r, p.style || 0, folk);
  const on = state.events.find(e => e.on && e.place === p.name), what = on ? on.key : "", party = ["nye", "halloween"].includes(what);
  const at = (list, y, from, to, seat, extra) => list.forEach((f, i) => r.person(f, from + (to - from) * (i + .5) / list.length, y, seat === undefined ? what === "harvest" || SITTING.test(f.activity) : seat, extra || (party && f.activity.startsWith("at the") ? { hat: what === "halloween" ? "#33203c" : HATS[i % 5] } : {})));
  if (kind === "hall") hungInTheHall(r);
  if (OCCASIONS[what]) OCCASIONS[what](r);
  if (kind === "church" && state.month === 12) r.tree(340, 172);
  if ((what === "panto" || what === "rehearsal") && playbill()) {
    // The cast are up on the stage, in costume, and the rest are looking at them.
    const show = playbill(), acting = new Set(show.cast.map(a => a.id)), time = calm || !state.speed ? 0 : performance.now(), slots = ["dame", "hero", "villain", "fairy", "front"];
    c.save(); c.beginPath(); c.rect(84, 18, 204, 106); c.clip(); c.translate(84, 14); c.scale(.2685, .2685); drawStage(c, show, { open: 1, speaker: slots[Math.floor(time / 2600) % 5], night: false, loud: false }, time); c.restore(); r.box(76, 122, 220, 24, "#8a6240");
    for (const a of show.cast) if (up.some(f => f.id === a.id)) r.spots.push([84 + (PLACES[a.slot] || 505) * .2685, 92, 11, 26, a.id]);
    const crowd = up.filter(f => !acting.has(f.id)), third = Math.ceil(crowd.length / 3); for (let i = 0; i < 3; i++) at(crowd.slice(i * third, (i + 1) * third), 186 + i * 29, 10 + (i % 2) * 14, 348 + (i % 2) * 14, true, { back: true });
    return;
  }
  if (what === "breakfast" && state.wedding.cake) {
    // The long table, with the couple in the middle of it, and the cake where the stage is.
    const seat = (f) => { const n = state.wedding.seats.indexOf(f.id); return n < 0 ? 5 : n; }, sat = [...up].sort((a, b) => seat(a) - seat(b)), far = sat.filter(f => seat(f) < 5 || on.pair.includes(f.id)), near = sat.filter(f => !far.includes(f)); while (far.length < 4 && near.length > 5) far.push(near.pop());
    drawCake(c, 186, 121, .8, state.wedding.cake, state.wedding.cake.tiers.length > 3 && state.wedding.cake.tiers[0] !== "fruit"); far.forEach((f, i) => r.person(f, 20 + 332 * (i + .5) / far.length, 190, true, on.pair.includes(f.id) ? { flowers: true } : {}));
    r.box(12, 190, 348, 12, "#fbf7ea"); r.poly("#fbf7ea", [12, 202], [360, 202], [366, 218], [6, 218]); for (let i = 0; i < 9; i++) { r.disc(34 + i * 38, 192, 8, "#fff", .4); r.box(50 + i * 38, 180, 4, 10, i % 3 ? "#e9b93a" : "#a8433a"); } at(near, 252, 24, 348, true, { back: true }); return dusk(c, up.length);
  }
  if (what === "wedding") {
    const pair = up.filter(f => on.pair.includes(f.id)), vicar = up.filter(f => f.id === state.vicar && !pair.includes(f)), guests = up.filter(f => !pair.includes(f) && !vicar.includes(f)), half = Math.min(10, Math.ceil(guests.length / 2));
    at(vicar, 150, 176, 196, false); at(pair, 176, 146, 226, false, { flowers: true }); at(guests.slice(0, half), 212, 10, 362, true, { back: true }); at(guests.slice(half, half + 10), 244, 22, 350, true, { back: true });
    for (let i = 0; i < 40; i++) { const t = calm || !state.speed ? 0 : performance.now() / 40; c.fillStyle = ["#fff", "#f3b6c5", "#f4d35e", "#bcd9e6"][i % 4]; c.fillRect(110 + scatter(i, 21) * 150, 20 + (scatter(i, 22) * 150 + t) % 150, 3, 2); }
    return;
  }
  if (kind === "home" && p.id in state.dinner && up.length) {
    const far = up.length > 5 ? Math.ceil(up.length / 2) : up.length, hat = (list, from) => list.forEach((f, i) => { const x = 34 + 304 * (i + .5) / list.length; r.person(f, x, from ? 252 : 206 - Math.max(0, 14 - f.age) * 1.3, true, { paper: HATS[(i + from) % 5], back: from > 0 }); });
    hat(up.slice(0, far), 0); ROOMS.feast(r, state.dinner[p.id]); hat(up.slice(far), far); return dusk(c, up.length);
  }
  const staff = ["pub", "shop", "bakery"].includes(kind) ? up.filter(f => f.activity === "at work").slice(0, 3) : [], rest = up.filter(f => !staff.includes(f));
  if (staff.length || ["pub", "shop"].includes(kind)) { const x0 = kind === "pub" ? 100 : kind === "bakery" ? 200 : 66; at(staff, kind === "pub" ? 134 : 145, x0, x0 + 130, false); if (kind === "pub") ROOMS.bar(r); else { if (kind === "bakery") { c.save(); c.translate(148, 0); } ROOMS.counter(r, kind === "bakery" ? "#c9a36a" : undefined); if (kind === "bakery") c.restore(); } }
  // The drawing class, with somebody sitting still on the stage, and everybody else behind an easel.
  const still = what === "drawing" && rest.find(f => f.id === state.drawing.sitter); if (still) { rest.splice(rest.indexOf(still), 1); r.box(172, 92, 28, 30, "#94694a"); r.person(still, 186, 118, true); at(rest, 236, 24, 348, false, { back: true }); rest.forEach((f, i) => { const x = 24 + 324 * (i + .5) / rest.length + 20; r.poly("#a9713f", [x, 172], [x + 3, 172], [x + 9, 226], [x + 6, 226]); r.poly("#a9713f", [x, 172], [x - 3, 172], [x - 9, 226], [x - 6, 226]); r.box(x - 11, 176, 22, 27, "#fffaf0"); }); return dusk(c, up.length); }
  const parson = kind === "church" && on && rest.find(f => f.id === state.vicar); if (parson) { rest.splice(rest.indexOf(parson), 1); r.person(parson, 186, 152, false); }
  const throwing = kind === "pub" && rest.find(f => /darts|double top/.test(f.activity)); if (throwing) { rest.splice(rest.indexOf(throwing), 1); r.person(throwing, 236, 172, false, { dart: true, ...(party ? { hat: HATS[0] } : {}) }); c.lineWidth = 1.4; c.beginPath(); for (const [a, b] of [[252, 50], [263, 60]]) { c.moveTo(a, b); c.lineTo(a - 7, b + 3); } c.stroke(); c.lineWidth = 1.6; }
  // Whoever is playing you at dominoes, with your chair on the other side of the table.
  const opposite = kind === "pub" && rest.find(f => f.activity === "playing dominoes"); if (opposite) {
    rest.splice(rest.indexOf(opposite), 1); r.person(opposite, 24, 190, true); for (const x of [47, 82]) r.box(x, 184, 4, 20, "#5a371f"); r.box(40, 178, 52, 7, "#875833"); for (let i = 0; i < 5; i++) r.box(48 + i * 7, 175.4, 6, 2.6, "#f8f1df");
    r.box(100, 158, 4, 46, "#7a5535"); r.box(100, 182, 20, 5, "#94694a"); r.box(115, 187, 4, 17, "#7a5535");
  }
  if (kind === "home") inBed.slice(0, 4).forEach((f, i) => r.bed(f, 14 + i * 92, 186 + (i % 2) * 6, i));
  const meeting = kind === "hall" && up.some(f => /council|circle/.test(f.activity)), front = 240, back = kind === "home" && inBed.length ? 236 : 188;
  if (kind === "school") { at(rest.filter(f => f.age >= 18), 178, 40, 332); at(rest.filter(f => f.age < 18), 236, 14, 358); }
  else if (rest.length <= 5) at(rest, rest.length && kind === "home" && inBed.length ? 240 : 222, opposite ? 112 : 20, 352);
  else { const half = Math.min(9, Math.floor(rest.length / 2)); at(rest.slice(0, half), back, opposite ? 124 : 34, 338); if (meeting) ROOMS.table(r); at(rest.slice(half, half + 10), front, 14, 358); }
  if (kind === "home") { const door = p.door, cat = state.cats.find(([, x, y]) => Math.hypot(x - door[0], y - door[1]) < 2.5); if (cat) r.cat(213, 178, cat[3]); }
  dusk(c, up.length);
}

/* Lamplight, or the dark if everybody has gone to bed. */
function dusk(c, awake) {
  const dark = darkness();
  if (dark > .1) { c.globalCompositeOperation = "multiply"; c.fillStyle = awake ? `rgba(255,214,150,${dark * .35})` : `rgba(38,48,98,${dark * .72})`; c.fillRect(0, 0, ROOM.w, ROOM.h); c.globalCompositeOperation = "source-over"; }
}

function lookInside(p) {
  const pic = el("canvas", { width: ROOM.w * 2, height: ROOM.h * 2, className: "bench room" }), room = new Room(pic, p), note = el("p", { className: "quiet room-note" }), list = el("div"); let said = "", began = performance.now();
  pic.setAttribute("role", "img"); pic.setAttribute("aria-label", `Inside ${p.name}. Everybody there is listed below.`);
  const find = (e) => { const b = pic.getBoundingClientRect(), k = ROOM.w / b.width, x = (e.clientX - b.left) * k, y = (e.clientY - b.top) * k; return room.spots.findLast(([a, d, w, h]) => Math.abs(x - a) < w && Math.abs(y - d) < h); };
  pic.onpointermove = (e) => { const s = find(e), f = s && figures.get(s[4]); pic.style.cursor = f ? "pointer" : ""; note.textContent = f ? `${f.full}, ${f.activity}` : "Point at anybody to see who it is."; };
  pic.onclick = (e) => { const s = find(e); if (s) showPerson(s[4]); };
  note.textContent = "Point at anybody to see who it is.";
  let last = 0;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    if (now - last > 40) {
      last = now; drawRoom(room);
      const inside = [...figures.values()].filter(f => f.inside === p.id), key = inside.map(f => f.id + f.activity).join();
      if (key !== said || !list.children.length) {
        said = key; note.hidden = !inside.length;
        list.replaceChildren(el("p", { className: "quiet" }, inside.length ? "Inside just now:" : "Nobody in at the moment."), ...inside.map(f => el("div", { className: "line" }, link({ id: f.id, name: f.full }), `, ${f.activity}`)),
          el("div", { className: "row gap" }, inside.filter(f => f.activity !== "asleep").length > 1 ? el("button", { className: "action plain", onclick: () => drawListening({ place: p.id }).catch(() => {}) }, "Listen at the door") : null,
            inside.some(f => /wireless/.test(f.activity)) ? el("button", { className: "action plain", onclick: () => { Object.assign(wireless, { at: 14, to: null, tape: null, since: wireless.on ? wireless.since : performance.now(), on: true }); drawWireless().catch(() => {}); } }, "Listen to the wireless as well") : null));
      }
    }
    requestAnimationFrame(paint);
  })(began);
  const joke = el("div", { "aria-live": "polite" }), snap = el("button", { className: "action", onclick: async () => {
    snap.disabled = true; const got = await post("cracker", { place: p.id }).catch(() => null); snap.disabled = false; if (!got) return;
    if (!got.ok) return joke.replaceChildren(el("p", {}, got.said));
    if (p.id in state.dinner) state.dinner[p.id] = got.left; sound.snap();
    const answer = el("button", { className: "link", onclick: () => answer.replaceWith(el("span", {}, el("b", {}, got.answer), " ", got.said)) }, "Go on, then");
    joke.replaceChildren(el("p", { className: "gap" }, `${got.how} Bang! ${got.first} gets the big end, and with it ${got.prize}.`), el("p", {}, got.ask, " ", answer));
  } }, "Pull a cracker"), party = el("div", {}, snap, joke), serve = () => { const left = state.dinner[p.id]; snap.hidden = !left; if (left) snap.textContent = `Pull a cracker (${left} left)`; };
  serve(); const timer = setInterval(() => { if (!pic.isConnected && performance.now() - began > 2000) return clearInterval(timer); serve(); }, 300);
  return [pic, note, party, list];
}
