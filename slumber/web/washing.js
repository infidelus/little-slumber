/* The washing: five lines of it, and five front doors. Whose it all is comes from slumber/washing.py. */
"use strict";

const HANKIES = ["#7fa05c", "#4f8fb0", "#8a6b4a", "#b8412f", "#2f5a45", "#3d6690", "#c99a2e", "#d98a9a", "#5c5548", "#b0a37a", "#79446b", "#a4683f"];

/* One thing, hanging from the line at 0, 0. */
function peggedOn(c, t) {
  const edge = () => { c.strokeStyle = INK; c.lineWidth = 1.5; c.lineJoin = "round"; c.stroke(); };
  if (t.kind === "jumper") {
    const k = t.small ? .62 : 1; c.save(); c.scale(k, k); c.beginPath(); c.moveTo(-19, 0); c.lineTo(-9, -1); c.quadraticCurveTo(0, 7, 9, -1); c.lineTo(19, 0); c.lineTo(31, 27); c.lineTo(21, 32); c.lineTo(17, 21); c.lineTo(17, 50); c.lineTo(-17, 50); c.lineTo(-17, 21); c.lineTo(-21, 32); c.lineTo(-31, 27); c.closePath(); c.fillStyle = world.coats[t.what]; c.fill(); edge();
    c.strokeStyle = "#ffffff55"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(-15, 45); c.lineTo(15, 45); c.moveTo(-28, 25); c.lineTo(-20, 29); c.moveTo(28, 25); c.lineTo(20, 29); c.stroke(); c.restore();
  } else if (t.kind === "hanky") {
    c.beginPath(); c.moveTo(-14, 0); c.quadraticCurveTo(0, 4, 14, 0); c.lineTo(16, 25); c.quadraticCurveTo(8, 29, 0, 26); c.quadraticCurveTo(-8, 23, -15, 27); c.closePath(); c.fillStyle = "#fffdf4"; c.fill(); edge();
    c.strokeStyle = HANKIES[t.what % HANKIES.length]; c.lineWidth = 1.6; c.beginPath(); c.moveTo(-11, 4); c.lineTo(-11.5, 21); c.moveTo(11, 4); c.lineTo(12.5, 21); c.stroke(); c.fillStyle = HANKIES[t.what % HANKIES.length]; c.beginPath(); c.arc(1, 14, 4, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = 1; c.stroke();
  } else if (t.what === "a bobble hat") {
    c.beginPath(); c.arc(0, 18, 14, Math.PI, 0); c.closePath(); c.fillStyle = "#c4553f"; c.fill(); edge(); c.beginPath(); c.roundRect(-16, 16, 32, 8, 3); c.fillStyle = "#f3ecd8"; c.fill(); edge(); c.beginPath(); c.arc(0, 3, 5, 0, 7); c.fillStyle = "#fff"; c.fill(); edge();
  } else if (t.what === "a flat cap") {
    c.beginPath(); c.moveTo(-17, 16); c.quadraticCurveTo(-16, 1, 1, 1); c.quadraticCurveTo(16, 2, 17, 13); c.closePath(); c.fillStyle = "#5c5548"; c.fill(); edge(); c.beginPath(); c.moveTo(5, 14); c.lineTo(25, 17); c.quadraticCurveTo(14, 23, -2, 17); c.closePath(); c.fill(); edge();
  } else {
    c.beginPath(); c.ellipse(0, 18, 23, 6, 0, 0, 7); c.fillStyle = "#dcb964"; c.fill(); edge(); c.beginPath(); c.moveTo(-12, 17); c.quadraticCurveTo(-11, 1, 0, 1); c.quadraticCurveTo(11, 1, 12, 17); c.closePath(); c.fill(); edge(); c.beginPath(); c.rect(-12, 12, 24, 4); c.fillStyle = "#b8412f"; c.fill();
  }
}

/* A whole line of it, between two posts. */
function washingLine(lot, n) {
  const W = 372, H = 84, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench hung", role: "img", "aria-label": `Line ${n + 1}: ${lot.things.map(t => t.name).join(", ")}` }), c = pic.getContext("2d"), many = lot.things.length, began = performance.now(), sag = (x) => 13 + Math.sin((x - 18) / (W - 36) * Math.PI) * 8;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    const t = calm || document.hidden ? 0 : now; c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#c9dfe4"; c.fillRect(0, 0, W, H); c.fillStyle = "#fffc"; for (const [x, y, r] of [[60 + n * 47, 20, 9], [72 + n * 47, 17, 12], [87 + n * 47, 21, 8]]) { c.beginPath(); c.arc(x % W, y, r, 0, 7); c.fill(); }
    c.fillStyle = "#93ad68"; c.beginPath(); c.moveTo(0, H); c.lineTo(0, 70); c.quadraticCurveTo(W / 2, 60 + n * 2, W, 71); c.lineTo(W, H); c.fill(); c.strokeStyle = INK; c.lineWidth = 6; c.lineCap = "round"; for (const x of [16, W - 16]) { c.beginPath(); c.moveTo(x, 9); c.lineTo(x, H - 6); c.stroke(); } c.strokeStyle = "#a4683f"; c.lineWidth = 3.4; for (const x of [16, W - 16]) { c.beginPath(); c.moveTo(x, 9); c.lineTo(x, H - 6); c.stroke(); }
    c.strokeStyle = INK; c.lineWidth = 1.3; c.beginPath(); for (let x = 16; x <= W - 16; x += 10) c.lineTo(x, sag(x)); c.stroke();
    lot.things.forEach((thing, i) => { const x = 18 + (i + .5) * (W - 36) / many; c.save(); c.translate(x, sag(x)); c.rotate(Math.sin(t / 620 + i * 1.7 + n) * .07); peggedOn(c, thing); c.fillStyle = "#e2cc93"; c.strokeStyle = INK; c.lineWidth = .9; for (const s of thing.kind === "hat" ? [0] : [-1, 1]) { const at = s * (thing.kind === "hanky" ? 11 : thing.small ? 9 : 14); c.beginPath(); c.roundRect(at - 1.8, -5, 3.6, 10, 1); c.fill(); c.stroke(); } c.restore(); });
    if (!calm) requestAnimationFrame(paint);
  })(began);
  return pic;
}

/* On the big map, every cottage with a bit of grass beside it has a line of its own. This finds the grass, once. */
const linePosts = {};
function postsFor(id) {
  if (id in linePosts) return linePosts[id];
  const p = world.places[id], grass = (x, y) => (world.map[y] || "")[x] === ".", taken = Object.keys(BUILT).flatMap(key => builtSpots(key, world.places)), others = Object.values(linePosts).filter(Boolean), rows = [p.y + p.h - 1, p.y + p.h - 2, p.y + p.h];
  const clear = (x, y) => [0, 1, 2].every(i => grass(x + i, y) && grass(x + i, y - 1)) && !taken.some(([a, b]) => a > (x - 1) * CELL && a < (x + 4) * CELL && b > (y - 1.5) * CELL && b < (y + 2) * CELL) && !others.some(([a, b]) => Math.abs(a - x) < 4 && Math.abs(b - y) < 2);
  for (const y of rows) for (const x of [p.x + p.w, p.x - 3]) if (clear(x, y)) return linePosts[id] = [x, y];
  return linePosts[id] = null;
}

function washingAbout(c, time) {
  const gale = state.sky === "wind" ? .34 : .12, t = calm || !state.speed ? 0 : time;
  for (const [id, things] of Object.entries(state.drying)) {
    const at = postsFor(id); if (!at) continue; const x = at[0] * CELL + 4, y = at[1] * CELL + 13, wide = 40, seed = scatter(at[0], at[1], 6) * 9, sag = (u) => -15 + Math.sin(u * Math.PI) * 2.4;
    c.save(); c.translate(x, y); c.lineCap = "round"; c.strokeStyle = "#00000026"; c.lineWidth = 2; c.beginPath(); c.moveTo(1, 1.5); c.lineTo(wide + 1, 1.5); c.stroke();
    c.strokeStyle = "#6b4a2f"; c.lineWidth = 1.7; c.beginPath(); c.moveTo(0, 1); c.lineTo(0, -16); c.moveTo(wide, 1); c.lineTo(wide, -16); c.stroke(); c.strokeStyle = INK; c.lineWidth = .6; c.beginPath(); for (let u = 0; u <= 1; u += .1) c.lineTo(u * wide, sag(u)); c.stroke();
    things.forEach(([coat, small], i) => {
      const u = (i + .5) / things.length, k = small ? .62 : 1; c.save(); c.translate(u * wide, sag(u)); c.rotate((state.sky === "wind" ? -.2 : 0) + Math.sin(t / (state.sky === "wind" ? 190 : 640) + i + seed) * gale); c.scale(k, k); c.lineWidth = .7; c.strokeStyle = INK;
      c.fillStyle = world.coats[coat]; c.beginPath(); c.moveTo(-3, 0); c.lineTo(3, 0); c.lineTo(5.6, 4.6); c.lineTo(3.8, 5.8); c.lineTo(3, 4.2); c.lineTo(3, 9.6); c.lineTo(-3, 9.6); c.lineTo(-3, 4.2); c.lineTo(-3.8, 5.8); c.lineTo(-5.6, 4.6); c.closePath(); c.fill(); c.stroke(); c.restore();
    });
    c.restore();
  }
}

const lineUnder = (x, y) => Object.keys(state.drying).find(id => { const at = postsFor(id); return at && x > at[0] * CELL + 2 && x < at[0] * CELL + 46 && y > at[1] * CELL - 5 && y < at[1] * CELL + 15; });

const pegs = { day: -1, homes: [] };                // what you have chosen so far, for as long as the page is open

async function drawWashing(said = "") {
  const d = await get("washing"), entering = tab !== "washing"; tab = "washing"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The washing")], tally = d.total ? el("p", { className: "quiet gap" }, `You have taken the washing home ${d.total === 1 ? "once" : `${d.total} times`}${d.first ? `, and got it right first time ${d.first === d.total ? "every time" : d.first === 1 ? "once" : `on ${d.first} of them`}` : ""}.`) : null;
  if (!d.lots.length) return fill(head, el("p", {}, "There isn’t enough washing in the whole village to get it mixed up."), tally);
  if (pegs.day !== d.day || pegs.homes.length !== d.lots.length) { pegs.day = d.day; pegs.homes = d.lots.map(() => ""); }
  if (d.done) pegs.homes = d.lots.map(l => l.home);
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said), picks = [], name = Object.fromEntries(d.doors.map(o => [o.home, o.name]));
  const show = () => { picks.forEach((p, n) => { p.value = pegs.homes[n]; }); go.disabled = pegs.homes.includes(""); };
  const send = async (what) => { const got = await post("washing", { do: what, day: d.day, homes: pegs.homes }).catch(() => ({ ok: false, said: "Something blew past just then. Try again." })); if (!says.isConnected) return; if (got.done) { await drawWashing(got.said); return content.querySelector(".answer").scrollIntoView({ block: "center" }); } if (got.home) { pegs.homes = pegs.homes.map(h => h === got.home ? "" : h); pegs.homes[got.lot] = got.home; show(); } says.hidden = false; says.textContent = got.ok === false ? got.said : what === "ask" ? got.lot === null ? got.said : `Line ${got.lot + 1}? ${got.said}` : got.said; says.scrollIntoView({ block: "nearest" }); };
  const go = el("button", { className: "action", onclick: () => send("take") }, "Take it all round"), lines = d.lots.map((lot, n) => {
    const pick = el("select", { "aria-label": `Where line ${n + 1} belongs`, onchange: () => { pegs.homes = pegs.homes.map((h, i) => i === n ? pick.value : h === pick.value ? "" : h); show(); } }, el("option", { value: "" }, "Whose is it?"), d.doors.map(o => el("option", { value: o.home }, o.name))); picks.push(pick);
    const words = lot.things.map(t => t.name).join(", "); return el("div", { className: "lot" }, washingLine(lot, n), el("p", {}, el("b", {}, `${n + 1}. `), `${words[0].toUpperCase()}${words.slice(1)}.`), d.done ? el("p", {}, el("b", {}, name[lot.home])) : el("div", { className: "row" }, pick)); });
  const door = (o) => { const W = 372, pic = el("canvas", { width: W * 2, height: 108, className: "bench hung", "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.fillStyle = "#d8c39a"; c.fillRect(0, 0, W, 54); c.fillStyle = "#93ad68"; c.fillRect(0, 44, W, 10); o.people.forEach((p, i) => { c.save(); c.translate(W / 2 + (i - (o.people.length - 1) / 2) * Math.min(60, 340 / o.people.length), 49); figureOn(c, sitter({ ...p, activity: "", inside: "" }), 1.9); c.restore(); });
    return el("div", { className: "lot" }, el("b", {}, o.name), pic, o.people.map(p => el("p", {}, link({ id: p.id, name: p.first }), `, ${p.age ? p.age : "a baby"}. ${p.coat[0].toUpperCase()}${p.coat.slice(1)}, ${p.hat}, and ${p.age ? "" : "one day "}${p.hobby}.`))); };
  fill(head, d.done ? el("p", {}, "All of it has gone home. There will be some more tomorrow, if there is any wind.") : el("p", {}, "It blew down in the night, and most of it was in the duck pond. Somebody has pegged it up again, with a line for each house, but there are five houses and nobody labelled anything. Everybody keeps to one colour, and to one sort of hat. ", el("b", {}, "A line might suit several of the houses, but there is only one way that all five can go home.")),
    lines, says, d.done ? null : el("div", { className: "row" }, go, el("button", { className: "action plain", onclick: () => send("ask") }, "Ask over the hedge")), tally, el("h3", {}, "Five front doors"), el("p", { className: "quiet small", style: "margin-bottom: 14px" }, `Anybody younger than ${d.small} has a small jumper.`), d.doors.map(door));
  show();
}
