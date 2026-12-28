/* What goes past: the bus, the milk float and everything else with wheels. When it comes is decided in slumber/traffic.py. */
"use strict";

/* The road from one edge of the map to the other, as a list of points with the corners taken off. It is worked out once. */
let wayThrough = null;
function throughRoad() {
  if (wayThrough) return wayThrough;
  const rows = world.map, wide = rows[0].length, road = (x, y) => "#=".includes((rows[y] || "")[x] || " "), from = rows.map((r, y) => [0, y]).filter(([x, y]) => road(x, y)), before = new Map(from.map(([x, y]) => [`${x},${y}`, null])), queue = [...from]; let end = null;
  while (queue.length && !end) { const [x, y] = queue.shift(); if (x === wide - 1) { end = [x, y]; break; } for (const [a, b] of [[1, 0], [0, 1], [0, -1], [-1, 0]]) { const n = [x + a, y + b]; if (road(...n) && !before.has(`${n}`)) { before.set(`${n}`, [x, y]); queue.push(n); } } }
  const steps = []; for (let at = end; at; at = before.get(`${at}`)) steps.unshift(at);
  if (!steps.length) return wayThrough = [];
  const tiles = [[-4, steps[0][1]], [-3, steps[0][1]], [-2, steps[0][1]], [-1, steps[0][1]], ...steps, ...[0, 1, 2, 3].map(i => [wide + i, steps[steps.length - 1][1]])], round = (n, k) => { let sum = 0, many = 0; for (let i = Math.max(0, n - 2); i <= Math.min(tiles.length - 1, n + 2); i++) { sum += tiles[i][k]; many++; } return sum / many; };
  return wayThrough = tiles.map((t, n) => [(round(n, 0) + .5) * CELL, (round(n, 1) + .5) * CELL + 3]);
}
function roadAt(along) { const p = throughRoad(), u = Math.max(0, Math.min(1, along)) * (p.length - 1), n = Math.min(p.length - 2, Math.floor(u)), k = u - n; return [p[n][0] + (p[n + 1][0] - p[n][0]) * k, p[n][1] + (p[n + 1][1] - p[n][1]) * k]; }

/* Each of them faces right, with its wheels on 0, 0. */
const WHEELED = {
  bus(c, b) { b("#b8412f", () => c.roundRect(-23, -21, 46, 18, 3)); b("#f3e3b8", () => c.rect(-23, -11, 46, 2.4)); for (let x = -20; x < 12; x += 8) b("#cfe3ea", () => c.rect(x, -18.4, 6.4, 5.8)); b("#cfe3ea", () => c.rect(14, -18.4, 8, 7.4)); },
  milk(c, b) { b("#f7f4ea", () => c.roundRect(4, -16, 11, 13, 2)); b("#cfe3ea", () => c.rect(8, -14, 6.4, 5)); b("#7fb0c9", () => c.rect(-17, -6, 21, 3)); b("#f7f4ea", () => c.rect(-17, -17, 21, 2)); for (let x = -15; x < 3; x += 4) b("#fffdf4", () => c.roundRect(x, -11, 2.6, 5, 1)); },
  bins(c, b) { b("#4d7a45", () => c.roundRect(-21, -20, 28, 17, 2)); b("#35573a", () => c.roundRect(-24, -17, 5, 13, 1)); b("#e9e2cf", () => c.roundRect(8, -16, 12, 13, 2)); b("#cfe3ea", () => c.rect(12, -14, 7, 5)); b("#e8a13a", () => c.rect(11, -18.4, 4, 2.4)); },
  library(c, b) { b("#3d6690", () => c.roundRect(-21, -20, 40, 17, 3)); b("#cfe3ea", () => c.rect(10, -17.6, 8, 6.4)); b("#f7efd9", () => c.rect(-18, -17, 24, 8)); ["#b8412f", "#4d7a45", "#c99a2e", "#79446b", "#b8412f", "#5c5548", "#4d7a45"].forEach((k, i) => { c.fillStyle = k; c.fillRect(-16.6 + i * 3.1, -15.6 + i % 2, 2.2, 6 - i % 2); }); },
  ices(c, b) { b("#fbe3e8", () => c.roundRect(-17, -18, 24, 15, 2)); b("#fff", () => { c.moveTo(7, -14); c.lineTo(11, -14); c.lineTo(17, -8); c.lineTo(17, -3); c.lineTo(7, -3); }); b("#cfe3ea", () => { c.moveTo(9, -12.4); c.lineTo(11, -12.4); c.lineTo(14.6, -8.4); c.lineTo(9, -8.4); }); b("#cfe3ea", () => c.rect(-13, -15, 12, 6)); b("#d98a9a", () => c.rect(-15, -16.6, 16, 2)); b("#d9a860", () => { c.moveTo(-8, -18); c.lineTo(-11, -25); c.lineTo(-5, -25); }); b("#fffaf0", () => c.arc(-8, -26.4, 3.6, 0, 7)); },
  tractor(c, b, l) { b("#c4553f", () => c.roundRect(-2, -12, 16, 8, 1.6)); b("#cfe3ea", () => c.rect(-11, -21, 10, 9)); b("#c4553f", () => c.rect(-12, -23, 12, 2.6)); b("#c4553f", () => c.rect(-12, -12, 11, 7)); l(1.6, () => { c.moveTo(9, -12); c.lineTo(9, -19); }); },
  gritter(c, b) { b("#e0a83c", () => { c.moveTo(-22, -18); c.lineTo(5, -18); c.lineTo(1, -4); c.lineTo(-17, -4); }); b("#c9b489", () => c.ellipse(-9, -18, 12, 3.4, 0, Math.PI, 0)); b("#e0a83c", () => c.roundRect(6, -16, 12, 13, 2)); b("#cfe3ea", () => c.rect(10, -14, 7, 5)); b("#d9792b", () => c.rect(9, -18.6, 4, 2.6)); b("#77797d", () => { c.moveTo(18, -9); c.lineTo(22, -3); c.lineTo(22, 0); c.lineTo(18, 0); }); },
  car(c, b) { b("#5d87a1", () => { c.moveTo(-12, -4); c.lineTo(-12, -8); c.lineTo(-7, -9); c.lineTo(-4, -14); c.lineTo(4, -14); c.lineTo(7, -9); c.lineTo(12, -8); c.lineTo(12, -3); c.lineTo(-12, -3); }); b("#cfe3ea", () => { c.moveTo(-5.4, -9); c.lineTo(-3.2, -12.6); c.lineTo(3.2, -12.6); c.lineTo(5.4, -9); }); },
};
const AXLES = { bus: [-13, 14], milk: [-11, 9], bins: [-14, 13], library: [-12, 12], ices: [-10, 10], tractor: [-7, 9], gritter: [-13, 12], car: [-7, 7] }, LAMPS = { bus: 23, milk: 15, bins: 20, library: 19, ices: 17, tractor: 14, gritter: 19, car: 12 };

function wheelsOn(c, kind, way, time, moving) {
  const b = (colour, draw) => { c.beginPath(); draw(); c.closePath(); c.fillStyle = colour; c.fill(); c.stroke(); }, l = (wide, draw) => { c.save(); c.lineWidth = wide; c.beginPath(); draw(); c.stroke(); c.restore(); };
  c.save(); c.scale(way, 1); c.strokeStyle = INK; c.lineWidth = 1; c.lineJoin = "round"; c.fillStyle = "#0000002c"; c.beginPath(); c.ellipse(0, .6, LAMPS[kind] + 2, 3, 0, 0, 7); c.fill();
  c.save(); c.translate(0, moving && !calm ? Math.sin(time / 50) * .4 : 0); WHEELED[kind](c, b, l); c.restore();
  AXLES[kind].forEach((x, i) => { const r = kind === "tractor" ? i ? 3.4 : 6.6 : 3.2; c.fillStyle = "#2c2430"; c.beginPath(); c.arc(x, -r + 1.2, r, 0, 7); c.fill(); c.fillStyle = "#c9c3b4"; c.beginPath(); c.arc(x, -r + 1.2, r * .42, 0, 7); c.fill(); }); c.restore();
}

/* Python says where everything is about once a second, and this fills in what happens in between. */
const trips = new Map(); let heardFrom = null, heardAt = 0, rolledAt = 0;
function onTheRoad(time) {
  const dt = Math.max(0, Math.min(.2, (time - rolledAt) / 1000)); rolledAt = Math.max(rolledAt, time);
  if (state !== heardFrom) { heardFrom = state; heardAt = time; const about = new Set(state.traffic.map(t => t.kind + t.way)); for (const key of trips.keys()) if (!about.has(key)) trips.delete(key); }
  if (state.speed > 12 || !throughRoad().length) return [];
  return state.traffic.flatMap(t => {
    const key = t.kind + t.way, target = t.along + t.pace * state.rate * Math.min(3, (time - heardAt) / 1000), was = trips.has(key) ? trips.get(key) : target, gone = was + t.pace * state.rate * dt, now = Math.abs(target - was) > .16 ? target : Math.max(was, gone + (target - gone) * Math.min(1, dt * 1.3)); trips.set(key, now);
    const place = (along) => roadAt(t.way > 0 ? along : 1 - along), facing = (u) => { const [a, b] = place(u - .012), [p, q] = place(u + .012); return [p - a || t.way * .01, q - b]; }, [x, y] = place(now), found = [{ kind: t.kind, way: t.way, x, y, to: facing(now), moving: t.pace > 0 && state.speed > 0, late: t.late }];
    if (t.kind === "tractor") { const [a, b] = place(Math.max(0, now - .03)); found.push({ kind: "car", way: t.way, x: a, y: b, to: facing(Math.max(0, now - .03)), moving: state.speed > 0, late: 0 }); } return found; });
}

/* Anybody who is in the road gets up on the verge until it has gone by. */
const stepAside = (f, passing) => { let up = 0; for (const v of passing) if (Math.abs(f.y - v.y) < 15) up = Math.max(up, Math.min(1, Math.max(0, 1.9 - Math.abs(f.x - v.x) / 25))); return up * 15; };
const trafficUnder = (x, y) => onTheRoad(performance.now()).find(v => Math.abs(v.x - x) < LAMPS[v.kind] + 3 && y < v.y + 5 && y > v.y - 26);

function lampsOf(passing, dark) {
  pen.globalCompositeOperation = "lighter";
  for (const v of passing) { const x = v.x + v.way * LAMPS[v.kind], y = v.y - 6; glow(x, y, 11, .6 * dark); const beam = pen.createLinearGradient(x, 0, x + v.way * 46, 0); beam.addColorStop(0, `rgba(255,236,170,${dark * .42})`); beam.addColorStop(1, "rgba(255,236,170,0)"); pen.fillStyle = beam; pen.beginPath(); pen.moveTo(x, y - 1.5); pen.lineTo(x + v.way * 46, y - 6); pen.lineTo(x + v.way * 46, y + 9); pen.lineTo(x, y + 1.5); pen.fill();
    if (v.kind === "bus") { pen.fillStyle = `rgba(255,222,140,${dark * .8})`; for (let i = -20; i < 12; i += 8) pen.fillRect(v.x + (v.way > 0 ? i : -i - 6.4), v.y - 18.4, 6.4, 5.8); } if (v.kind === "gritter" && (calm || Math.sin(performance.now() / 160) > 0)) glow(v.x + v.way * 11, v.y - 18, 16, .7 * dark); }
  pen.globalCompositeOperation = "source-over";
}

/* What somebody has in their hand, if they have been to the van, the library or town. */
function carrying(c, f) {
  c.strokeStyle = INK; c.lineWidth = .6;
  if (f.activity === "eating an ice cream") { c.fillStyle = "#d9a860"; c.beginPath(); c.moveTo(3, -10.4); c.lineTo(6.2, -10.4); c.lineTo(4.6, -6); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#fffaf0"; c.beginPath(); c.arc(4.6, -11.4, 1.9, 0, 7); c.fill(); c.stroke(); }
  else if (f.activity === "choosing a library book") { c.fillStyle = ["#b8412f", "#4d7a45", "#3d6690"][Math.floor(f.seed * 3)]; c.beginPath(); c.rect(2.2, -10, 4.4, 5); c.fill(); c.stroke(); c.fillStyle = "#fffaf0"; c.fillRect(3.2, -8.8, 2.4, 1); }
  else if (f.activity === "carrying the shopping home") for (const x of [-7.4, 3]) { c.beginPath(); c.arc(x + 2.2, -6, 1.6, Math.PI, 0); c.stroke(); c.fillStyle = x < 0 ? "#e9e2cf" : "#7fb0c9"; c.beginPath(); c.rect(x, -6, 4.4, 5); c.fill(); c.stroke(); }
}

/* The bus stop, on the verge beside the green. */
function busStop(c) {
  if (!throughRoad().length) return; const [x, y] = roadAt(.46); c.save(); c.translate(x + 30, y - 11); c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = 2.6; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -20); c.stroke(); c.strokeStyle = "#c9c3b4"; c.lineWidth = 1.4; c.stroke();
  c.strokeStyle = INK; c.lineWidth = .9; c.fillStyle = "#b8412f"; c.beginPath(); c.roundRect(-5, -27, 10, 8, 1.4); c.fill(); c.stroke(); c.fillStyle = "#fffaf0"; c.fillRect(-3, -24.4, 6, 2.6); c.fillStyle = "#fffaf0"; c.beginPath(); c.rect(-2.4, -14, 4.8, 6); c.fill(); c.stroke(); c.restore();
}

/* One wheelie bin for each cottage, on bin night. */
function binsAbout(c) {
  for (const [id, colour] of Object.entries(state.bins)) { const p = world.places[id], x = (p.door[0] + 1.35) * CELL, y = (p.door[1] + .75) * CELL; c.save(); c.translate(x, y); c.strokeStyle = INK; c.lineWidth = .8; c.fillStyle = "#00000028"; c.beginPath(); c.ellipse(0, 0, 5, 1.6, 0, 0, 7); c.fill(); c.fillStyle = colour === "green" ? "#4d7a45" : "#77797d"; c.beginPath(); c.moveTo(-3.6, -8); c.lineTo(3.6, -8); c.lineTo(2.8, 0); c.lineTo(-2.8, 0); c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.roundRect(-4.4, -9.8, 8.8, 2.2, .8); c.fill(); c.stroke(); c.restore(); }
}

async function drawTraffic() {
  const d = await get("traffic"), entering = tab !== "traffic"; tab = "traffic"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const small = (r) => { const pic = el("canvas", { width: 144, height: 88, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.fillStyle = "#c9dfe4"; c.fillRect(0, 0, 72, 44); c.fillStyle = "#93ad68"; c.fillRect(0, 28, 72, 6); c.fillStyle = "#cdb68a"; c.fillRect(0, 33, 72, 11); c.translate(r.kind === "tractor" ? 45 : 36, 39); c.scale(1.12, 1.12); wheelsOn(c, r.kind, 1, 0, false); if (r.kind === "tractor") { c.translate(-32, 0); wheelsOn(c, "car", 1, 0, false); } return pic; };
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The timetable"), el("p", {}, d.closed || "It is on the bus stop, behind some glass. Somebody has written “ha” next to most of it."),
    d.rows.map(r => el("div", { className: "timed" }, small(r), el("div", {}, el("b", {}, r.name), el("p", { className: "small quiet" }, `${r.days}${r.times.length ? `, ${r.times.join(", ")}` : ""}`), el("p", {}, r.about), !d.closed && r.note ? el("p", {}, el("b", {}, r.note)) : null))));
}
