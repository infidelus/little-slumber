/* Drawings of the wildlife. Each creature is drawn facing right, with its feet at 0,0. */
"use strict";

const NOCTURNAL = new Set(["fox", "owl", "badger", "hedgehog", "stag", "bat"]);
const FLYING = { swallow: 34, bat: 28, owl: 26, butterfly: 10, geese: 60 };

function blob(c, colour, x, y, rx, ry, turn = 0) { c.fillStyle = colour; c.beginPath(); c.ellipse(x, y, rx, ry, turn, 0, 7); c.fill(); }
function strokes(c, colour, width, ...lines) { c.strokeStyle = colour; c.lineWidth = width; c.beginPath(); for (const [x, y, ...rest] of lines) { c.moveTo(x, y); for (let i = 0; i < rest.length; i += 2) c.lineTo(rest[i], rest[i + 1]); } c.stroke(); }

/* A four-legged animal, which covers a surprising amount of the countryside. */
function beast(c, body, belly, step, legs = 4) {
  strokes(c, body, 1.5, [-4, -legs - 1, -4 + step, 0], [-2.6, -legs - 1, -2.6 - step, 0], [3, -legs - 1, 3 - step, 0], [4.4, -legs - 1, 4.4 + step, 0]);
  blob(c, body, 0, -legs - 2.4, 6, 2.9); if (belly) blob(c, belly, 0, -legs - 1, 4.4, 1.4);
}

const CREATURE_ART = {
  robin(c, t) { strokes(c, "#5b4736", .8, [-.6, -2, -.6, 0], [.8, -2, .8, 0]); blob(c, "#7d6449", 0, -4, 3.4, 2.7, -.3); blob(c, "#d4552f", 1.8, -4, 2, 2.3); blob(c, "#7d6449", 1.8, -6.6, 1.9, 1.7); blob(c, "#d4552f", 2.6, -6, 1.2, 1.2); blob(c, "#222", 2.4, -7, .45, .45); strokes(c, "#3b3028", .9, [3.6, -6.6, 5, -6.4], [-3, -4.6, -6, -3.6]); },
  squirrel(c, t, s) { blob(c, "#8a8378", -5, -7.5, 2.4, 5, .35); beast(c, "#8a8378", "#e9e4da", s, 1.6); blob(c, "#8a8378", 5.4, -6.4, 2.3, 2); strokes(c, "#8a8378", 1.4, [4.8, -8, 4.6, -10], [6, -8, 6.4, -9.8]); blob(c, "#222", 6.2, -6.8, .5, .5); },
  rabbit(c, t, s) { beast(c, "#9b8268", null, s, .8); blob(c, "#fff", -5.6, -4, 1.7, 1.6); blob(c, "#9b8268", 5, -6, 2.5, 2.2); blob(c, "#9b8268", 3.8, -10, 1, 3.3, -.25); blob(c, "#9b8268", 5.4, -10, 1, 3.3, .1); blob(c, "#222", 6, -6.4, .5, .5); },
  hare(c, t, s) { const box = c.boxing ? 1 : 0; beast(c, "#a87f52", "#e8d9bf", s * 1.4, 3); blob(c, "#a87f52", 5.6, -9, 2.3, 2); blob(c, "#a87f52", 4, -14, .95, 4.4, -.3); blob(c, "#a87f52", 5.4, -14.3, .95, 4.4, -.05); blob(c, "#222", 6.6, -9.4, .5, .5); },
  heron(c) { strokes(c, "#5f5747", 1.1, [-1, -9, -1, 0], [1.6, -9, 1.6, 0]); blob(c, "#8c9aa6", 0, -11.5, 6, 3.3, -.35); strokes(c, "#e8ebec", 2.2, [4, -13, 5.8, -18, 4.4, -21.5]); blob(c, "#e8ebec", 5, -22.4, 2.2, 1.7); strokes(c, "#d99a35", 1.4, [6.6, -22.2, 12, -21.2]); strokes(c, "#2d3338", 1.1, [5, -23.6, 0, -23]); },
  kingfisher(c) { strokes(c, "#6b5138", 1.4, [-7, 0, 7, -1]); blob(c, "#e0853a", .8, -3.6, 2.8, 3); blob(c, "#1f8fc0", -.8, -4.6, 2.8, 3.2, -.4); blob(c, "#1f8fc0", 1.6, -8, 2.4, 2); strokes(c, "#222", 1.2, [3.6, -8, 8, -7.4]); blob(c, "#fff", .6, -7.2, .9, .7); },
  fox(c, t, s) { c.save(); c.scale(1.25, 1.25); strokes(c, "#c8652b", 3.4, [-5, -6, -11, -4]); blob(c, "#f4ede2", -11.6, -3.8, 1.8, 1.4); beast(c, "#c8652b", "#f4ede2", s, 3); blob(c, "#c8652b", 6.8, -8, 2.7, 2.2); c.fillStyle = "#c8652b"; c.beginPath(); c.moveTo(8, -9); c.lineTo(11.4, -7); c.lineTo(8, -6.2); c.moveTo(4.8, -9.4); c.lineTo(5.2, -13); c.lineTo(7, -9.8); c.moveTo(7, -9.8); c.lineTo(8.4, -12.6); c.lineTo(8.8, -9); c.fill(); blob(c, "#f4ede2", 7.6, -6.8, 1.6, .9); blob(c, "#222", 11.2, -7, .7, .7); blob(c, "#222", 7.8, -8.6, .5, .5); c.restore(); },
  badger(c, t, s) { beast(c, "#6d6c6a", "#2e2c2b", s, 1.4); blob(c, "#77767a", -1, -4.8, 7, 3.6); blob(c, "#f3f0ea", 7, -4.4, 3.2, 2); strokes(c, "#26231f", 1.2, [4.8, -5.2, 9.6, -4.4]); blob(c, "#26231f", 10, -4, .8, .7); },
  hedgehog(c, t, s) { strokes(c, "#c9a57e", 1, [-2, -1, -2 + s, 0], [2.4, -1, 2.4 - s, 0]); blob(c, "#c9a57e", 4.4, -2.2, 2.6, 1.5); c.fillStyle = "#6d5138"; c.beginPath(); for (let i = 0; i <= 14; i++) { const a = Math.PI + i / 14 * Math.PI, r = i % 2 ? 6 : 4.8; c.lineTo(-.6 + Math.cos(a) * r, -.8 + Math.sin(a) * r); } c.fill(); blob(c, "#222", 7, -2.4, .7, .7); blob(c, "#222", 5, -3, .4, .4); },
  deer(c, t, s, stag) { const k = stag ? "#f2f4f8" : "#a8744a", d = stag ? "#cfd6e2" : "#e9dcc6"; c.save(); c.scale(1.35, 1.35); beast(c, k, d, s, 6.4); blob(c, "#fff", -5.8, -9.4, 1.4, 1.7); strokes(c, k, 3, [4.6, -9.6, 7, -14.4]); blob(c, k, 8.2, -15.4, 2.8, 1.7, .25); strokes(c, k, 1.4, [6.6, -16.4, 4.8, -18]); blob(c, "#222", 8.6, -15.9, .5, .5); if (stag) strokes(c, "#e2d6b8", 1.1, [7, -17, 5, -23, 2, -25], [5.4, -21.6, 7.4, -25], [8, -17, 10.6, -22.6, 14, -24.6], [10.2, -21.6, 9.6, -25.4]); c.restore(); },
  stag(c, t, s) { glowRound(c, 0, -14, 34, .5); CREATURE_ART.deer(c, t, s, true); },
  frog(c, t) { const hop = Math.max(0, Math.sin(t / 500)) ** 8 * 5; c.translate(0, -hop); blob(c, "#6f9a3e", 0, -2.2, 3.8, 2.3); blob(c, "#83ae4c", 2.6, -3.8, 2, 1.6); blob(c, "#222", 3, -5, .7, .7); strokes(c, "#5c8233", 1.3, [-2.6, -1.4, -4.6, 0, -1.8, 0], [1.8, -1, 2.6, 0]); },
  swallow(c, t) { const f = Math.sin(t / 90) * 4; c.strokeStyle = "#26334f"; c.lineWidth = 1.7; c.beginPath(); c.moveTo(-7, f - 2); c.quadraticCurveTo(-2, -2.5, 1, 0); c.quadraticCurveTo(3, -3, 6, -f - 3); c.stroke(); blob(c, "#26334f", 0, 0, 3.6, 1.4); blob(c, "#b4472e", 3, .1, 1, .9); strokes(c, "#26334f", .8, [-3, 0, -8, -1.6], [-3, 0, -8, 1.8]); },
  bat(c, t) { const f = Math.sin(t / 55) * 4.5; c.fillStyle = "#3a3340"; c.beginPath(); c.moveTo(0, -1.5); c.quadraticCurveTo(-4, -5 + f, -9, -2 + f); c.quadraticCurveTo(-6, f, -4, 2 + f * .3); c.lineTo(0, 1.6); c.lineTo(4, 2 + f * .3); c.quadraticCurveTo(6, f, 9, -2 + f); c.quadraticCurveTo(4, -5 + f, 0, -1.5); c.fill(); blob(c, "#3a3340", 0, 0, 1.5, 2.2); },
  owl(c, t) { const f = Math.sin(t / 260) * 5; c.fillStyle = "#d9b27a"; c.beginPath(); c.moveTo(0, -2); c.quadraticCurveTo(-7, -6 - f, -15, -1 - f); c.quadraticCurveTo(-7, 1, 0, 2.4); c.quadraticCurveTo(7, 1, 15, -1 - f); c.quadraticCurveTo(7, -6 - f, 0, -2); c.fill(); blob(c, "#f8f1e2", 0, 0, 3.2, 4); blob(c, "#f8f1e2", 0, -4, 3, 2.7); blob(c, "#222", -1, -4.2, .6, .6); blob(c, "#222", 1, -4.2, .6, .6); },
  butterfly(c, t) { const f = Math.abs(Math.sin(t / 110)); for (const s of [-1, 1]) { blob(c, "#33261f", s * 2.4 * f, -1.4, 2.7 * f + .3, 2.5); blob(c, "#33261f", s * 1.9 * f, 1.5, 2 * f + .3, 1.8); blob(c, "#d9502c", s * 2.7 * f, -1, 1.6 * f + .1, .8); } strokes(c, "#221a16", 1, [0, -3, 0, 3]); },
  geese(c, t) { for (let i = 0; i < 9; i++) { const side = i % 2 ? 1 : -1, n = Math.ceil(i / 2), x = -n * 13, y = side * n * 8, f = Math.sin(t / 170 + i) * 4; strokes(c, "#544a42", 1.7, [x - 7, y - f, x, y, x + 1, y, x - 5, y + 7 * side - f]); blob(c, "#6e6258", x, y, 5, 1.8); strokes(c, "#2f2a27", 1.8, [x + 4, y, x + 10, y - .6]); } },
};
function glowRound(c, x, y, r, strength) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(225,235,255,${strength})`); g.addColorStop(1, "rgba(225,235,255,0)"); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }

function drawCreature(c, w, time, still) {
  const t = still ? 0 : time + w.id * 777, height = FLYING[w.kind] || 0;
  c.save(); c.lineCap = "round"; c.lineJoin = "round";
  if (height && w.kind !== "geese") blob(c, "rgba(30,30,50,.16)", w.x + 4, w.y, 4, 1.6); else if (!height) blob(c, "rgba(30,30,50,.25)", w.x, w.y, 6, 1.9);
  c.translate(w.x, w.y - height + (height && !still ? Math.sin(t / 700) * 4 : 0)); c.scale(w.face * 1.15, 1.15);
  CREATURE_ART[w.kind](c, t, w.moving && !still ? Math.sin(t / 80) * 2 : 0);
  c.restore();
}
