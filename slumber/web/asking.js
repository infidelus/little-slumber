/* Somebody is lost, and has pulled in at the side of the road. They will do exactly what you say (see slumber/asking.py). */
"use strict";

const VAN = { red: "#c4453a", mustard: "#e0a93f", green: "#4f7d4c", blue: "#3f6a99", plum: "#7f4a75", grey: "#8f9298" };
const COMPASS = { "1,0": "east", "-1,0": "west", "0,1": "south", "0,-1": "north" };

/* A van, with the middle of it at 0,0. It is seen from the side when it is going across, and from one end when it is not. */
function drawVan(c, colour, way, time, moving) {
  const bounce = moving && !calm ? Math.sin(time / 45) * .5 : 0; c.save(); c.lineJoin = "round"; c.strokeStyle = INK; c.lineWidth = 1.1;
  c.fillStyle = "#00000030"; c.beginPath(); c.ellipse(0, 5, 12, 3, 0, 0, 7); c.fill(); c.translate(0, bounce);
  if (way[0]) {
    c.scale(way[0], 1); c.fillStyle = VAN[colour]; c.beginPath(); c.roundRect(-12, -10, 16, 13, 2); c.fill(); c.stroke(); c.beginPath(); c.moveTo(4, -7); c.lineTo(8.5, -7); c.lineTo(12, -2.5); c.lineTo(12, 3); c.lineTo(4, 3); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = "#cfe3ea"; c.beginPath(); c.moveTo(5.5, -5.5); c.lineTo(8, -5.5); c.lineTo(10.2, -2.3); c.lineTo(5.5, -2.3); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#f7efd9"; c.fillRect(-10, -5.5, 12, 3);
    c.fillStyle = "#2c2430"; for (const x of [-7.5, 7]) { c.beginPath(); c.arc(x, 3.5, 2.7, 0, 7); c.fill(); } c.fillStyle = "#c9c3b4"; for (const x of [-7.5, 7]) { c.beginPath(); c.arc(x, 3.5, 1, 0, 7); c.fill(); }
  } else {
    c.fillStyle = "#2c2430"; c.fillRect(-6.5, 2, 3, 5); c.fillRect(3.5, 2, 3, 5); c.fillStyle = VAN[colour]; c.beginPath(); c.roundRect(-7, -11, 14, 15, 2); c.fill(); c.stroke();
    if (way[1] > 0) { c.fillStyle = "#cfe3ea"; c.fillRect(-5, -8.5, 10, 5); c.strokeRect(-5, -8.5, 10, 5); c.fillStyle = "#ffe9a0"; for (const x of [-4.6, 4.6]) { c.beginPath(); c.arc(x, .6, 1.4, 0, 7); c.fill(); } }
    else { c.beginPath(); c.moveTo(0, -9.5); c.lineTo(0, 3); c.stroke(); c.fillStyle = "#c4453a"; c.fillRect(-6, 0, 2, 2.4); c.fillRect(4, 0, 2, 2.4); }
  }
  c.restore();
}

/* On the big map, with a question mark over it. */
const vanSpot = (v) => [(v.at[0] + .5) * CELL + (v.at[0] < 1 ? 8 : 0), (v.at[1] + .5) * CELL];
function vanAbout(c, time) {
  const v = state.asking; if (!v) return; const [x, y] = vanSpot(v); c.save(); c.translate(x, y); drawVan(c, v.colour, v.way, time, false);
  c.translate(0, -21 + (calm ? 0 : Math.sin(time / 500) * 1.5)); c.fillStyle = "#fbf6e8"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.arc(0, 0, 7, 0, 7); c.fill(); c.stroke(); c.fillStyle = INK; c.font = "bold 11px Alegreya, Georgia, serif"; c.textAlign = "center"; c.fillText("?", 0, 3.8); c.restore();
}
const vanUnder = (x, y) => { if (!state.asking) return null; const [a, b] = vanSpot(state.asking); return Math.abs(a - x) < 14 && y < b + 9 && y > b - 30 ? { van: state.asking } : null; };

/* The lanes without the scenery. Six dots to a square, and only as far as the bridge. */
const PLAN = { wide: 62, top: 1, tall: 41, size: 6 };
const planSpot = ([x, y]) => [(x + .5) * PLAN.size, (y - PLAN.top + .5) * PLAN.size];
function drawPlan(c, d) {
  const S = PLAN.size, COLOURS = { "~": "#8fb5c4", "=": "#b98f5f", "T": "#a9bd8d", "g": "#cfdba9", "a": "#c9b088", "f": "#dcd3a0" };
  c.fillStyle = "#e3e6c6"; c.fillRect(0, 0, PLAN.wide * S, PLAN.tall * S);
  for (let y = 0; y < PLAN.tall; y++) for (let x = 0; x < PLAN.wide; x++) { const what = world.map[y + PLAN.top][x]; if (COLOURS[what]) { c.fillStyle = COLOURS[what]; c.fillRect(x * S, y * S, S + .3, S + .3); } }
  const road = (x, y) => "#=".includes(world.map[y][x] || " "), line = (test, wide, colour) => { c.strokeStyle = colour; c.lineWidth = wide; c.lineCap = "round"; c.beginPath(); for (let y = PLAN.top; y < PLAN.top + PLAN.tall; y++) for (let x = 0; x < PLAN.wide; x++) for (const [a, b] of [[1, 0], [0, 1]]) if (test(x, y, x + a, y + b)) { c.moveTo(...planSpot([x, y])); c.lineTo(...planSpot([x + a, y + b])); } c.stroke(); };
  const path = (x, y) => (world.map[y] || "")[x] === ",", either = (x, y, a, b) => b < world.map.length && (path(x, y) && (path(a, b) || road(a, b)) || road(x, y) && path(a, b)), both = (x, y, a, b) => b < world.map.length && road(x, y) && road(a, b);
  line(either, 4.4, "#8d7b5f"); line(either, 2.6, "#f7edcf"); line(both, 7.4, "#6d5d49"); line(both, 5, "#fffaf0");
  for (const p of Object.values(world.places)) if (!p.outdoors && p.x < PLAN.wide) {
    const [x, y] = [p.x * S, (p.y - PLAN.top) * S], here = p.id === d.target; c.fillStyle = here ? "#c4453a" : p.kind === "home" ? "#d8b48c" : "#9a7a63"; c.strokeStyle = INK; c.lineWidth = here ? 1.6 : .9; c.beginPath(); c.roundRect(x + 1, y + 1, p.w * S - 2, p.h * S - 2, 1.5); c.fill(); c.stroke();
    if (here) { const m = x + p.w * S / 2; c.beginPath(); c.moveTo(m, y + 6); c.lineTo(m, y - 15); c.lineWidth = 1.6; c.stroke(); c.fillStyle = "#e0a93f"; c.beginPath(); c.moveTo(m, y - 15); c.lineTo(m + 13, y - 11); c.lineTo(m, y - 6); c.closePath(); c.fill(); c.lineWidth = 1; c.stroke(); }
  }
  if (d.hole) { const [x, y] = planSpot(d.hole); for (const [a, b] of [[-6, -3], [6, -3], [0, 5]]) { c.fillStyle = "#e2702f"; c.strokeStyle = INK; c.lineWidth = .9; c.beginPath(); c.moveTo(x + a, y + b - 6); c.lineTo(x + a + 3.6, y + b + 3); c.lineTo(x + a - 3.6, y + b + 3); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#fff"; c.fillRect(x + a - 1.8, y + b - 1.6, 3.6, 1.7); } }
}

let saying = { key: "", list: [], many: 1, trail: null };          // what you have said so far, and where it took them last time
async function drawAsking(said = "") {
  const d = await get("asking"), entering = tab !== "asking"; tab = "asking"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "Asking the way"), v = d.driver;
  const tally = d.found || d.lost ? el("p", { className: "quiet gap" }, `So far, ${d.found} ${d.found === 1 ? "driver has" : "drivers have"} got there${d.first ? `, ${d.first} of them first time` : ""}. ${d.lost ? `${d.lost} may still be driving about.` : "None of them is still driving about."}`) : null;
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said);
  if (!v) return fill(back, title, says, el("p", {}, d.n >= d.of ? "Nobody else is lost, as far as anybody knows. There will be some more tomorrow." : "There is nobody at the side of the road. People get lost between nine and five."), tally);
  const key = `${world.seed} ${d.day} ${d.n}`; if (saying.key !== key) saying = { key, list: [], many: 1, trail: null };
  const pic = el("canvas", { width: PLAN.wide * PLAN.size * 2, height: PLAN.tall * PLAN.size * 2, className: "bench plan", role: "img", "aria-label": `A plan of the lanes. The van is facing ${COMPASS[v.van.way]}, and wants ${v.place}. The turnings are listed in words below.` }), c = pic.getContext("2d"), name = el("p", { className: "quiet" }, "Click on a building to see what it is called.");
  pic.onclick = (e) => { const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * PLAN.wide, y = (e.clientY - r.top) / r.height * PLAN.tall + PLAN.top, p = Object.values(world.places).find(p => !p.outdoors && x >= p.x - .3 && x <= p.x + p.w + .3 && y >= p.y - .3 && y <= p.y + p.h + .3); name.textContent = p ? `That is ${p.name}.` : "There is nothing there but grass."; };
  const back0 = document.createElement("canvas"); back0.width = pic.width; back0.height = pic.height; const under0 = back0.getContext("2d"); under0.scale(2, 2); drawPlan(under0, v);
  let going = null; const list = el("ol", { className: "spoken-way" }), controls = el("div", {});
  const turnings = (n) => `${["no", "one", "two", "three"][n]} ${saying.list.length ? "more " : ""}turning${n === 1 ? "" : "s"}`;
  const show = (focus = "") => {
    const full = saying.list.length >= v.memory, pick = el("select", { "aria-label": "Which turning" }, d.nth.map((w, n) => n ? el("option", { value: n, selected: n === saying.many }, w) : null)); pick.onchange = () => { saying.many = Number(pick.value); };
    list.replaceChildren(...saying.list.map(([n, turn], i) => el("li", {}, `${i ? "then the" : "Take the"} ${d.nth[n]} on the ${turn}`)), ...(saying.list.length ? [] : [el("li", { className: "quiet nothing" }, "You haven’t said anything yet.")]));
    const add = (turn) => el("button", { className: "action plain", disabled: full, "data-way": turn, "aria-label": `on the ${turn}`, onclick: () => { saying.list.push([Number(pick.value), turn]); saying.many = 1; show(turn); } }, turn);
    controls.replaceChildren(el("div", { className: "row" }, el("span", {}, saying.list.length ? "then the" : "Take the"), pick, el("span", {}, "on the"), add("left"), add("right")),
      el("div", { className: "row gap" }, el("button", { className: "action", "data-way": "off", disabled: !saying.list.length, onclick: () => send().catch(() => {}) }, "Off you go"), el("button", { className: "action plain", disabled: !saying.list.length, onclick: () => { saying.list.pop(); show("left"); } }, "No, not that"), el("span", { className: "quiet" }, full ? "That is as much as they can remember." : `They can remember ${turnings(v.memory - saying.list.length)}.`)));
    if (focus) { const b = [...controls.querySelectorAll("[data-way]")].find(b => b.dataset.way === focus); (b && !b.disabled ? b : controls.querySelector("[data-way=off]")).focus({ preventScroll: true }); }
  };
  const send = async () => {
    if (going) return; for (const b of controls.querySelectorAll("button, select")) b.disabled = true; says.hidden = true; const program = saying.list.map(s => [...s]);
    const got = await post("asking", { program, day: d.day }).catch(() => ({ ok: false, said: "A lorry went past, and they didn’t catch that." })); if (!pic.isConnected) return;
    if (!got.ok) { says.textContent = got.said; says.hidden = false; return show("off"); }
    saying.trail = got.went.path; saying.list = []; going = { path: got.went.path, from: performance.now(), said: got.said, what: got.went.what }; pic.scrollIntoView({ block: "nearest" });
  };
  show();
  fill(back, title, said ? says : null, el("p", { className: "gap" }, "Somebody has pulled in, and wound down the window. ", el("i", {}, `“I’ve got ${v.thing} for `), v.who ? link(v.who) : el("i", {}, "somebody"), el("i", {}, `, at ${v.place}. ${v.says} ${v.warns}”`)),
    pic, name, said ? null : says, el("p", {}, `They are facing ${COMPASS[v.van.way]}, and ${v.place} has the flag on it.${v.hole ? " There is a hole in the road, by the cones." : ""} This is their ${["", "last", "second", "first"][d.goes]} go of three.`),
    list, controls,
    el("details", { className: "gap" }, el("summary", {}, "How to give directions"), el("p", {}, "Every turning counts, including the paths up to people’s front doors. Left and right are the driver’s, and not yours. When they have done everything that you said, they carry straight on, and they will stop if they pass the right door. If the door is up a path, you have to send them up it.")),
    el("details", {}, el("summary", {}, "The turnings, in words"), v.words.map(w => el("p", {}, w))),
    el("p", { className: "quiet gap" }, `This is number ${d.n + 1} of today’s ${d.of}.`), tally);
  const began = performance.now(), start = planSpot(v.van.at);
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(back0, 0, 0); c.setTransform(2, 0, 0, 2, 0, 0);
    let spot = start, way = v.van.way, done = Infinity;
    if (going) { const T = Math.max(0, now - going.from) / 75, last = going.path.length - 1; done = calm ? last : Math.min(last, T); const i = Math.floor(done), a = i ? going.path[i - 1] : v.van.at, b = going.path[i], next = going.path[Math.min(last, i + 1)], [p, q] = [planSpot(b), planSpot(next)], u = done - i; spot = [p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u]; const step = i < last ? [next[0] - b[0], next[1] - b[1]] : [b[0] - a[0], b[1] - a[1]]; if (step[0] || step[1]) way = step;
      if (done >= last && T > last + 5) { const { said } = going; going = null; if (tab === "asking" && pic.isConnected) drawAsking(said).catch(() => {}); return; } }
    if (saying.trail) { c.strokeStyle = "#c4453a"; c.lineWidth = 1.8; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(...start); saying.trail.slice(0, Math.floor(done) + 1).forEach(s => c.lineTo(...planSpot(s))); c.stroke(); c.setLineDash([]); }
    c.save(); c.translate(Math.max(9, spot[0]), Math.max(14, spot[1] - 2)); c.scale(1.05, 1.05); drawVan(c, v.colour, way, now, !!going); c.restore(); requestAnimationFrame(paint);
  })(began);
}
