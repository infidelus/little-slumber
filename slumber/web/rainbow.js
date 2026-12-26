/* Puddles, and the rainbow. How wet it is, and where the end of the rainbow has got to, are worked out in slumber/rainbow.py. */
"use strict";

const BOW = ["#c9463d", "#e08a3c", "#ecd05a", "#6fae5b", "#4f8fc4", "#4b5aa8", "#7d4e97"], BOW_SIZE = 300;
let rainbowAt = null;                                              // the end of it slides across, rather than jumping

function puddlesAbout(c, time) {
  const raining = { drizzle: 1, rain: 3, storm: 4 }[state.sky] || 0;
  for (const [x, y, size] of state.puddles) {
    const px = (x + .5) * CELL, py = (y + .62) * CELL, w = 5 + size * 10, h = 2 + size * 4, seed = scatter(x, y, 41); c.save(); c.translate(px, py); c.beginPath();
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, r = .84 + scatter(x + i, y, 42) * .3; i ? c.lineTo(Math.cos(a) * w * r, Math.sin(a) * h * r) : c.moveTo(Math.cos(a) * w * r, Math.sin(a) * h * r); } c.closePath();
    c.lineJoin = "round"; c.strokeStyle = "rgba(74,62,48,.35)"; c.lineWidth = 2; c.stroke(); c.fillStyle = "#8fb2bd"; c.fill(); c.clip();
    c.fillStyle = "rgba(255,255,255,.4)"; c.beginPath(); c.ellipse(-w * .3, -h * .3, w * .36, h * .2, -.1, 0, 7); c.fill();
    if (!calm) { c.strokeStyle = "rgba(255,255,255,.75)"; c.lineWidth = .7; for (let i = 0; i < raining; i++) { const t = (time / 900 + seed + i / raining) % 1, turn = Math.floor(time / 900 + seed + i / raining); c.globalAlpha = 1 - t; c.beginPath(); c.ellipse((scatter(x + turn, y + i, 43) - .5) * w * 1.3, (scatter(x + i, y + turn, 44) - .5) * h * 1.2, t * 5, t * 2.2, 0, 0, 7); c.stroke(); } }
    c.restore();
  }
}
const splash = (c, x, y, k, far) => { c.save(); c.fillStyle = "#a9c9d3"; c.strokeStyle = "rgba(60,80,95,.6)"; c.lineWidth = .5; for (let i = 0; i < 7; i++) { const a = Math.PI * (1.08 + i * .14), r = far * (.45 + k); c.globalAlpha = Math.max(0, 1 - k); c.beginPath(); c.arc(x + Math.cos(a) * r * 1.2, y + Math.sin(a) * r * (1 - k * .6), 1.3, 0, 7); c.fill(); c.stroke(); } c.restore(); };

/* Up, and down again. How high somebody is at the moment, with a splash when they land. */
function hop(c, f, time) {
  const dry = f.activity === "jumping in the leaves"; if (!dry && f.activity !== "jumping in puddles" || f.moving || calm || !state.speed) return 0;
  const t = (time / 620 + f.seed * 7) % 1; if (t > .55) { if (dry) scattering(c, (t - .55) / .45); else splash(c, 0, 0, (t - .55) / .45, 9); } return t < .55 ? Math.sin(t / .55 * Math.PI) * 8 : 0;
}
/* Anything with wheels goes straight through the middle of them. */
function wheelsThrough(c, passing, time) { if (!calm) for (const v of passing) if (v.moving) for (const [x, y, size] of state.puddles) { const px = (x + .5) * CELL, py = (y + .62) * CELL; if (Math.abs(py - v.y) < 14 && Math.abs(px - v.x) < 26) for (const side of [-1, 1]) splash(c, px + side * 9, py, (time / 380 + (side > 0 ? .5 : 0)) % 1, 8 + size * 6); } }

function rainbowEnd() {
  const r = state.rainbow; if (!r) { rainbowAt = null; return null; }
  const to = [(r.at[0] + .5) * CELL, (r.at[1] + .5) * CELL]; if (!rainbowAt) rainbowAt = to; else rainbowAt = rainbowAt.map((v, i) => v + (to[i] - v) * (calm ? 1 : .05)); return rainbowAt;
}
function rainbowAbout(c) {
  const at = rainbowEnd(); if (!at) return; const r = state.rainbow, [x, y] = at, middle = x + r.way * BOW_SIZE; c.save(); c.lineWidth = 5.4;
  BOW.forEach((colour, i) => { const tint = (a) => colour + Math.round(a * r.strong * 255).toString(16).padStart(2, "0"), shade = c.createLinearGradient(x - r.way * 20, 0, middle + r.way * BOW_SIZE, 0); shade.addColorStop(0, tint(.62)); shade.addColorStop(.5, tint(.4)); shade.addColorStop(1, tint(0)); c.strokeStyle = shade; c.beginPath(); c.ellipse(middle, y, BOW_SIZE + 16 - i * 5, (BOW_SIZE + 16 - i * 5) * .82, 0, Math.PI, Math.PI * 2); c.stroke(); });
  c.globalCompositeOperation = "lighter"; const pool = c.createRadialGradient(x, y, 0, x, y, 30); pool.addColorStop(0, `rgba(255,240,190,${.5 * r.strong})`); pool.addColorStop(1, "rgba(255,240,190,0)"); c.fillStyle = pool; c.beginPath(); c.ellipse(x, y, 30, 12, 0, 0, 7); c.fill(); c.restore();
}
const rainbowUnder = (x, y) => { const at = state.rainbow && rainbowEnd(); return at && Math.abs(at[0] - x) < 24 && y < at[1] + 12 && y > at[1] - 46 ? { rainbow: true } : null; };

function potPicture(found) {
  const pic = el("canvas", { width: 744, height: 300, className: "bench", role: "img", "aria-label": found ? "A pot, at the end of a rainbow" : "The end of a rainbow, in some wet grass" }), c = pic.getContext("2d"); c.scale(2, 2);
  const sky = c.createLinearGradient(0, 0, 0, 104); sky.addColorStop(0, "#8ea9b8"); sky.addColorStop(1, "#dbe5dc"); c.fillStyle = sky; c.fillRect(0, 0, 372, 150); c.fillStyle = "#7d9a5c"; c.beginPath(); c.moveTo(0, 104); c.quadraticCurveTo(120, 84, 372, 100); c.lineTo(372, 150); c.lineTo(0, 150); c.fill();
  BOW.forEach((colour, i) => { c.strokeStyle = colour + "b0"; c.lineWidth = 7.4; c.beginPath(); c.ellipse(340, 118, 212 - i * 7, 190 - i * 7, 0, Math.PI, Math.PI * 1.6); c.stroke(); });
  c.strokeStyle = "#5f7c45"; c.lineWidth = 1.2; for (let i = 0; i < 70; i++) { const x = scatter(i, 1, 45) * 372, y = 112 + scatter(i, 2, 45) * 36; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 2, y - 5); c.stroke(); }
  if (found) { c.save(); c.translate(150, 126); c.strokeStyle = INK; c.lineWidth = 1.6; c.lineJoin = "round"; c.fillStyle = "#00000030"; c.beginPath(); c.ellipse(0, 11, 34, 5, 0, 0, 7); c.fill(); potShape(c); c.restore(); } return pic;
}
function potShape(c) { c.fillStyle = "#3d3a42"; for (const x of [-15, 12]) { c.beginPath(); c.rect(x, 6, 4, 6); c.fill(); c.stroke(); } c.beginPath(); c.moveTo(-20, -16); c.bezierCurveTo(-34, 14, 34, 14, 20, -16); c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.roundRect(-24, -22, 48, 7, 3); c.fill(); c.stroke(); c.fillStyle = "#ffffff30"; c.beginPath(); c.ellipse(-13, -5, 3, 7, .2, 0, 7); c.fill(); }

async function drawRainbow(said = "", known = null) {
  const d = known || await get("rainbow"), entering = tab !== "rainbow"; tab = "rainbow"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const total = d.total ? el("p", { className: "quiet" }, `You have been to the end of ${d.total === 1 ? "one rainbow" : `${d.total} rainbows`}.`) : null;
  const wet = d.wet > .7 ? "The puddles are full, and so are several boots." : d.wet > .3 ? "There are some good puddles about." : d.wet > .07 ? "The puddles have nearly gone." : "It is dry underfoot.";
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The end of the rainbow"),
    d.out ? potPicture(d.found) : null, said ? el("p", { className: "answer", role: "status" }, said) : null,
    d.found ? el("p", {}, `You found ${d.found}.`) : d.out ? el("p", {}, `It comes down at ${d.where}${d.goes ? ", now" : ""}. Click on the end of it on the map, or walk over there.`) : el("p", {}, "There isn’t one at the moment. You need some rain, and then some sun, and the sun has to be low. In the middle of the day in summer it is too high, so look later on."),
    d.out && !d.found ? el("div", { className: "row" }, el("button", { className: "action", onclick: () => toTheEnd(d) }, "Walk to the end of it")) : null, el("p", { className: "quiet" }, wet), total);
}
async function toTheEnd(known) {
  const d = known || await get("rainbow"); if (!d.out || d.found) return drawRainbow("", d);
  const got = await post("rainbow", { day: d.day, goes: d.goes }).catch(() => ({ ok: false, said: "You slipped over on the way. Try again." })); if (got.ok && got.found) sound.plop();
  if (got.ok && state.rainbow) { const s = await get("state?since=" + lastLine).catch(() => null); if (s && s.rainbow) state.rainbow = s.rainbow; } return drawRainbow(got.said, got.ok ? got : null);
}
