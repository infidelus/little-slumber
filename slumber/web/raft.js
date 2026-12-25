/* The Raft Race: a barn door, a heap of things that might float, and the river. The sums are in slumber/raft.py. */
"use strict";

const SLOT = 34;                                          // how wide a place under the door is, in dots

/* One of the things in the heap, with its top left corner at 0, 0. It is a place high. */
function drawJunk(c, kind, wide) {
  const W = wide * SLOT, H = SLOT, box = (colour, x, y, w, h, r = 2) => { c.fillStyle = colour; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); c.stroke(); }, line = (...p) => { c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.stroke(); }, disc = (colour, x, y, r) => { c.fillStyle = colour; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.stroke(); };
  c.save(); c.strokeStyle = INK; c.lineWidth = 1.2; c.lineJoin = c.lineCap = "round";
  ({
    barrel() { c.fillStyle = "#a86f3c"; c.beginPath(); c.moveTo(6, 2); c.quadraticCurveTo(0, H / 2, 6, H - 2); c.lineTo(W - 6, H - 2); c.quadraticCurveTo(W, H / 2, W - 6, 2); c.closePath(); c.fill(); c.stroke(); for (const x of [12, 17, 22]) line([x, 3], [x, H - 3]); c.save(); c.lineWidth = 3; c.strokeStyle = "#5c5f63"; line([5, 9], [W - 5, 9]); line([5, H - 9], [W - 5, H - 9]); c.restore(); },
    tube() { disc("#34343c", W / 2, H / 2, 15.5); disc("#6b8a99", W / 2, H / 2, 6.5); c.save(); c.strokeStyle = "#777"; line([W / 2 - 11, 11], [W / 2 - 7, 7]); c.restore(); },
    bottles() { c.fillStyle = "#d9c79a"; c.beginPath(); c.moveTo(4, 9); c.quadraticCurveTo(0, H, 8, H - 2); c.lineTo(W - 8, H - 2); c.quadraticCurveTo(W, H, W - 4, 9); c.closePath(); c.fill(); c.stroke(); [["#7db37a", 8], ["#cfe3e6", 15], ["#e0a24a", 22]].forEach(([k, x]) => { box(k, x - 3, 4, 7, 9, 3); box("#b8412f", x - 1.4, 1, 3.6, 3, 1); }); },
    crate() { box("#c4553f", 2, 6, W - 4, H - 8); for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) disc(j % 3 ? "#fffaf0" : "#f0a93a", 7 + j * 6.6, 11 + i * 7, 3); c.save(); c.lineWidth = 2; c.strokeStyle = "#8d3526"; line([3, 14], [W - 3, 14]); line([3, 23], [W - 3, 23]); c.restore(); },
    bale() { box("#e0bd5a", 1, 3, W - 2, H - 5); c.save(); c.strokeStyle = "#b28f33"; c.lineWidth = .9; for (let i = 0; i < 16; i++) { const x = 4 + scatter(i, 1) * 24, y = 6 + scatter(i, 2) * 22; line([x, y], [x + 4, y + scatter(i, 3) * 4 - 2]); } c.restore(); line([10, 3], [10, H - 2]); line([24, 3], [24, H - 2]); },
    chest() { box("#cda970", 2, 3, W - 4, H - 5); c.save(); c.lineWidth = 2.4; c.strokeStyle = "#8d9296"; line([4, 5], [W - 4, 5]); line([4, H - 4], [W - 4, H - 4]); line([4, 5], [4, H - 4]); line([W - 4, 5], [W - 4, H - 4]); c.restore(); c.fillStyle = INK; c.font = "11px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("TEA", W / 2, 22); },
    bath() { c.fillStyle = "#f6f3ea"; c.beginPath(); c.moveTo(3, 5); c.lineTo(W - 3, 5); c.quadraticCurveTo(W - 4, H - 6, W - 18, H - 6); c.lineTo(18, H - 6); c.quadraticCurveTo(4, H - 6, 3, 5); c.fill(); c.stroke(); box("#f6f3ea", 1, 2, W - 2, 5, 3); for (const x of [18, W - 18]) { c.fillStyle = "#b98a3a"; c.beginPath(); c.arc(x, H - 4, 4, 0, 7); c.fill(); c.stroke(); } disc("#e0b43c", W - 12, 11, 2.4); },
    wardrobe() { box("#7b4d2c", 1, 3, W - 2, H - 5); box("#8f5c36", 5, 7, W / 2 - 7, H - 13); box("#8f5c36", W / 2 + 2, 7, W / 2 - 7, H - 13); disc("#e0b43c", W / 2 - 5, H / 2 + 1, 1.8); disc("#e0b43c", W / 2 + 5, H / 2 + 1, 1.8); },
    fridge() { box("#e8ecea", 1, 3, W - 2, H - 5, 5); line([W * .36, 3], [W * .36, H - 2]); box("#9aa3a4", W * .36 + 4, 8, 3, 12, 1); box("#9aa3a4", W * .36 - 7, 8, 3, 9, 1); disc("#c4553f", W - 12, 10, 2.5); disc("#3d6690", W - 20, 15, 2.5); },
    pool() { ["#4f9ab8", "#f0d45c", "#4f9ab8"].forEach((k, i) => box(k, 1, 2 + i * 10, W - 2, 11, 5.5)); c.save(); c.fillStyle = "#e9c3a0"; c.translate(W * .7, 18); c.rotate(-.4); c.beginPath(); c.roundRect(-8, -3, 16, 6, 3); c.fill(); c.lineWidth = .7; c.stroke(); c.restore(); },
    bass() { c.fillStyle = "#3b3532"; c.beginPath(); c.moveTo(4, 13); c.lineTo(38, 11); c.bezierCurveTo(44, 2, 58, 1, 63, 9); c.bezierCurveTo(68, 13, 72, 1, 86, 2); c.bezierCurveTo(105, 6, 105, H - 6, 86, H - 2); c.bezierCurveTo(72, H - 1, 68, 21, 63, 25); c.bezierCurveTo(58, H - 1, 44, H - 2, 38, 23); c.lineTo(4, 21); c.closePath(); c.fill(); c.stroke(); for (const x of [51, 80]) box("#e0b43c", x, 15, 5, 4, 1); },
    canoe() { c.fillStyle = "#4d7a45"; c.beginPath(); c.moveTo(W - 2, 3); c.lineTo(20, 3); c.quadraticCurveTo(6, 2, 2, 0); c.quadraticCurveTo(6, H - 3, 34, H - 3); c.lineTo(W - 2, H - 3); c.lineTo(W - 5, 22); c.lineTo(W - 1, 14); c.closePath(); c.fill(); c.stroke(); c.save(); c.strokeStyle = "#f1e8cf"; c.lineWidth = 2; line([15, 11], [W - 5, 11]); c.restore(); },
  })[kind](); c.restore();
}

/* A raft, with the middle of the door at 0, 0. How deep and how far it leans come from the sums. */
function drawRaft(c, layout, crew, kinds, o = {}) {
  const L = -4 * SLOT; for (const [kind, at] of layout) { c.save(); c.translate(L + at * SLOT, 5); drawJunk(c, kind, kinds[kind].wide); c.restore(); }
  c.fillStyle = "#9a7446"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.roundRect(L - 3, -4, 8 * SLOT + 6, 9, 2); c.fill(); c.stroke(); c.lineWidth = .8; for (let i = 1; i < 8; i += 2) { c.beginPath(); c.moveTo(L + i * SLOT, -4); c.lineTo(L + i * SLOT, 5); c.stroke(); }
  c.save(); c.strokeStyle = "#e6d9b0"; c.lineWidth = 2; for (const [kind, at] of layout) for (const x of kinds[kind].wide > 1 ? [.35, kinds[kind].wide - .35] : [.5]) { c.beginPath(); c.moveTo(L + (at + x) * SLOT, -5); c.lineTo(L + (at + x) * SLOT, 9); c.stroke(); } c.restore();
  crew.forEach((p, i) => { if (p) raftHand(c, p, L + (p.at + .5) * SLOT, -4, o.time || 0, o.paddle ? i + 1 : 0); });
}
/* Somebody on it, with a paddle, or something like one. */
function raftHand(c, p, x, y, time, paddle = 0) {
  const old = pen, swing = paddle && !calm ? Math.sin(time / 260 + paddle * 2) * .5 : .15; c.save(); c.translate(x, y); c.scale(2.7, 2.7); pen = c;
  try { drawFigure({ coat: p.coat, hat: p.hat, height: p.height, age: p.age, skin: ["#f0cfae", "#e8bd95", "#c99266", "#9a6844", "#f3d9c0"][Math.floor(scatter(Number(p.id.slice(1)), 5) * 5)], hair: "#5b3a24", seed: .5, id: "afloat", x: 0, y: 0, moving: false, dog: "" }, time); } finally { pen = old; }
  c.translate(3.4, -8); c.rotate(swing); c.strokeStyle = "#6f4a2a"; c.lineWidth = 1; c.beginPath(); c.moveTo(-1, -7); c.lineTo(2, 9); c.stroke(); c.fillStyle = "#c9a15f"; c.strokeStyle = INK; c.lineWidth = .5; c.beginPath(); c.ellipse(2.4, 11, 1.5, 3, -.15, 0, 7); c.fill(); c.stroke(); c.restore();
}

/* On the big map: down the river from the top, as far as the bridge. */
const riverAt = (far) => { const top = 2, end = world.places.bridge.y - 1.5, y = top + (end - top) * far, row = Math.max(0, Math.min(world.map.length - 1, Math.floor(y))), mid = (r) => { const line = [...world.map[Math.min(r, world.map.length - 1)]], wet = line.map((k, x) => k === "~" && Math.abs(x - world.places.bridge.x) < 9 ? x : -1).filter(x => x >= 0); return wet.length ? wet.reduce((a, b) => a + b, 0) / wet.length : world.places.bridge.x; }; const part = y - Math.floor(y); return [(mid(row) * (1 - part) + mid(row + 1) * part + .5) * CELL, (y + .5) * CELL]; };
const raftSpot = (r, i) => { const [x, y] = riverAt(r.far); return [x + (i % 2 ? 13 : -13), y - (i > 1 ? 15 : 0)]; };           // two abreast, or they bump
const afloat = () => new Set((state.rafts || []).flatMap(r => r.crew));
function raftsAbout(c, time) {
  if (!state.rafts) return; state.rafts.forEach((r, i) => {
    const [x, y] = raftSpot(r, i); c.save(); c.translate(x, y + (calm ? 0 : Math.sin(time / 400 + i) * .8)); c.strokeStyle = INK; c.lineWidth = .8;
    if (r.sunk) { c.globalAlpha = .6; c.fillStyle = "#e8f3f2"; for (let k = 0; k < 3; k++) { c.beginPath(); c.arc(k * 4 - 4, -k % 2 * 3, 1.6, 0, 7); c.fill(); c.stroke(); } }
    else { c.fillStyle = ["#a86f3c", "#4f9ab8", "#c4553f"][i % 3]; c.fillRect(-10, 0, 20, 4); c.fillStyle = "#9a7446"; c.fillRect(-11, -3, 22, 4); c.strokeRect(-11, -3, 22, 4); r.crew.forEach((id, k) => { const f = figures.get(id); if (f) drawFigure({ ...f, x: k * 10 - 5, y: -2, moving: false, dog: "" }, time); }); }
    c.restore(); });
}

const pondWater = (c, W, top, H, time, front) => { c.fillStyle = front ? "#6fa3b1aa" : "#8fbcc6"; c.beginPath(); c.moveTo(0, H); for (let x = 0; x <= W; x += 6) c.lineTo(x, top + (calm ? 0 : Math.sin(x / 26 + time / (front ? 500 : 700) + (front ? 0 : 2)) * 1.8)); c.lineTo(W, H); c.fill(); };

let shipyard = { key: "", layout: [], seats: [], held: "", x: 3, top: false, name: null }, watched = { key: "", from: 0 };
async function drawRaftPage(said = "") {
  const d = await get("raft"), entering = tab !== "raft"; tab = "raft"; chosen = null; if (entering) { content.scrollTop = 0; watched.key = ""; }
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The raft race")], says = el("p", { className: "answer", role: "status", hidden: !said }, said), minutes = (n) => `${n} minute${n === 1 ? "" : "s"}`;
  const past = d.past.length ? [el("h3", { className: "gap" }, "The cup"), d.past.map(p => el("div", { className: "line" }, el("b", {}, `${p.year}. `), p.time === null ? `Nobody finished, but ${p.name} got the furthest.` : `${p.name}, with ${p.crew[0]} and ${p.crew[1]}, in ${minutes(p.time)}.`, p.mine ? p.mine === 1 ? " It was yours." : ` Yours was ${["", "", "second", "third", "last"][p.mine]}, on ${p.called}.` : ""))] : null;
  if (!d.on) return fill(head, says, el("p", {}, `It is on the last Saturday in July, down the ${d.river} as far as the bridge. For the week before, there is a barn door outside the pub, and a heap of things that might float.`), past);
  return d.race ? raftReplay(d, head, says, past, minutes) : raftBuilding(d, head, says, past);
}

/* The week before. */
function raftBuilding(d, head, says, past) {
  const key = `${world.seed} ${d.names[0][0]} ${d.pile.join()}`, s = shipyard; if (s.key !== key) Object.assign(s, { key, layout: d.mine ? d.mine.layout.map(one => [...one]) : [], seats: d.mine ? d.mine.crew.map(p => [p.id, p.at]) : [], held: "", x: 3, top: false, name: d.mine ? d.mine.title : d.names[0][0] });
  const W = 372, H = 206, left = (W - 8 * SLOT) / 2, top = 104, water = 122, hand = (id) => d.hands.find(h => h.id === id), wide = (id) => d.kinds[id] ? d.kinds[id].wide : 1, title = (id) => d.kinds[id] ? d.kinds[id].name : hand(id).first;
  const pic = el("canvas", { width: W * 2, height: H * 2, className: "bench shipyard", tabIndex: 0, role: "application", "aria-label": "Your raft. Press something in the heap to put it on. To move it, use the left and right arrow keys, up for the people and down for what is under the door, and press Enter to pick it up and to put it down. Backspace takes it off." }), c = pic.getContext("2d"), note = el("p", { role: "status" });
  let test = null, began = performance.now(), heap, hands, go;
  const below = (id) => Boolean(d.kinds[id]), clash = (id, x) => below(id) ? s.layout.filter(([k, at]) => k !== id && x < at + wide(k) && at < x + wide(id)) : s.seats.filter(([i, at]) => i !== id && at === x);
  const inside = (id, x) => x >= 0 && x + wide(id) <= 8, room = (id) => { const tries = below(id) ? [0, 1, 2, 3, 4, 5, 6, 7] : [1, 6, 2, 5, 3, 4, 0, 7]; return tries.find(x => inside(id, x) && !clash(id, x).length); };
  const take = (id) => { s.layout = s.layout.filter(([k]) => k !== id); s.seats = s.seats.filter(([i]) => i !== id); };
  const at = (x, over) => { const found = over ? s.seats.find(([, q]) => q === x) : s.layout.find(([k, q]) => x >= q && x < q + wide(k)); return found ? found[0] : ""; };
  const show = (text = "") => {
    const lift = s.layout.reduce((n, [k]) => n + d.kinds[k].lift, 0), weigh = 34 + s.layout.reduce((n, [k]) => n + d.kinds[k].weight, 0) + s.seats.reduce((n, [i]) => n + hand(i).weight, 0);
    note.textContent = text || (s.held ? `Now say where ${below(s.held) ? "it goes" : `${title(s.held)} sits`}. If there is something there, they will change places.` : `So far it weighs ${weigh} kilos, and it can hold up ${lift}.${s.seats.length < 2 ? " It needs two people on it." : ""}`);
    const button = (id, img, name, about, on) => el("button", { className: `junk${on ? " used" : ""}`, "aria-pressed": String(Boolean(on)), onclick: () => { stop(); s.held = ""; if (on) { take(id); return show(); } if (!below(id) && s.seats.length > 1) return show("There is only room for two people. Take one of them off first."); const x = room(id); if (x === undefined) return show("There isn’t room for that. Take something else off first."); (below(id) ? s.layout : s.seats).push([id, x]); sound.clack(); show(); } }, img, el("b", {}, name), el("span", {}, about), on ? el("i", {}, "On the raft. Press to take it off") : null);
    const small = (w, h, draw) => { const t = el("canvas", { width: w * 2, height: h * 2, "aria-hidden": "true", style: `width:${w}px;height:${h}px` }), g = t.getContext("2d"); g.scale(2, 2); draw(g); return t; };
    heap.replaceChildren(...d.pile.map(k => { const j = d.kinds[k]; return button(k, small(j.wide * SLOT * .8, SLOT * .8, g => { g.scale(.8, .8); drawJunk(g, k, j.wide); }), j.name[0].toUpperCase() + j.name.slice(1), `${j.note} Weighs ${j.weight}, holds up ${j.lift}.`, s.layout.some(([q]) => q === k)); }));
    hands.replaceChildren(...d.hands.map(h => button(h.id, small(40, 62, g => { g.translate(17, 59); raftHand(g, h, 0, 0, 0); }), h.first, `About ${h.weight} kilos, and ${h.strong}.`, s.seats.some(([i]) => i === h.id))));
    for (const b of go.querySelectorAll(".action")) b.disabled = s.seats.length < 2 || !s.layout.length;
  };
  const stop = () => { test = null; };
  // Whatever was there goes back to where this came from, if it fits, or else wherever there is room.
  const put = (x) => { const id = s.held; if (!id || !inside(id, x)) return; const was = (below(id) ? s.layout : s.seats).find(([k]) => k === id), pushed = clash(id, x).map(([k]) => k); take(id); pushed.forEach(take); (below(id) ? s.layout : s.seats).push([id, x]); let lost = "";
    for (const k of pushed) { const to = was && inside(k, was[1]) && !clash(k, was[1]).length ? was[1] : room(k); if (to === undefined) lost = title(k); else (below(k) ? s.layout : s.seats).push([k, to]); } s.held = ""; sound.clack(); show(lost ? `There was no room left for ${lost}, so that is back in the heap.` : ""); };
  const pointed = (e) => { const r = pic.getBoundingClientRect(); return [((e.clientX - r.left) / r.width * W - left) / SLOT, (e.clientY - r.top) / r.height * H < top]; }, column = (x) => { const w = wide(s.held); return Math.max(0, Math.min(8 - w, Math.round(x - w / 2))); };
  let lifted = null;
  pic.onpointermove = (e) => { if (s.held) s.x = column(pointed(e)[0]); };
  pic.onpointerdown = (e) => { stop(); const [x, over] = pointed(e); lifted = null; if (!s.held) { const id = at(Math.floor(x), over); if (id) { s.held = id; s.x = column(x); s.top = over; lifted = [id, e.clientX]; show(); } else show("Press something in the heap to put it on the raft."); } };
  pic.onpointerup = (e) => { if (!s.held || lifted && Math.abs(e.clientX - lifted[1]) < 12) return; s.x = column(pointed(e)[0]); put(s.x); };
  pic.onpointercancel = () => { s.held = ""; show(); };
  pic.onkeydown = (e) => { const w = wide(s.held); if (e.key === "ArrowLeft") s.x = Math.max(0, s.x - 1); else if (e.key === "ArrowRight") s.x = Math.min(8 - w, s.x + 1); else if (e.key === "ArrowUp" || e.key === "ArrowDown") { if (!s.held) s.top = e.key === "ArrowUp"; } else if (e.key === "Enter" || e.key === " ") { stop(); if (s.held) put(Math.min(s.x, 8 - w)); else { s.held = at(s.x, s.top); const was = [...s.layout, ...s.seats].find(([k]) => k === s.held); if (was) s.x = was[1]; show(s.held ? "" : "There is nothing there to pick up."); } } else if (e.key === "Backspace") { stop(); const id = s.held || at(s.x, s.top); if (id) take(id); s.held = ""; show(); } else return; e.preventDefault(); e.stopPropagation(); };
  const send = async (body) => { for (const b of go.querySelectorAll(".action")) b.disabled = true; const got = await post("raft", { ...body, layout: s.layout, crew: s.seats }).catch(() => ({ ok: false, said: "The string has come undone. Try that again." })); if (tab !== "raft" || !pic.isConnected) return; show(got.ok && body.do === "try" ? " " : got.said); return got; };
  const tryIt = async () => { const got = await send({ do: "try" }); if (!got || !got.ok) return; sound.plop(); test = { log: got.log, from: performance.now(), said: got.said, told: false };  };
  const enter = async () => { const got = await send({ do: "enter", name: s.name }); if (got && got.ok) { sound.clack(); await drawRaftPage(got.said); content.scrollTop = 0; } };
  heap = el("div", { className: "junkheap", role: "group", "aria-label": "The heap" }); hands = el("div", { className: "junkheap", role: "group", "aria-label": "Who is going on it" });
  go = el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: () => tryIt().catch(() => {}) }, "Try it in the duck pond"), el("button", { className: "action", onclick: () => enter().catch(() => {}) }, d.mine ? "Enter this one instead" : "Enter it for the race"));
  fill(head, says, el("p", {}, `They are off ${d.when}. There is a barn door, and there are eight places underneath it. Whatever you tie on has to hold it up, and hold it level, for about half an hour. Press something in the heap to put it on, and drag things along to move them.`), el("div", { className: "slipway" }, pic, note), go, el("label", { className: "raftname" }, el("span", {}, "What it is called"), el("select", { onchange: (e) => { s.name = Number(e.target.value); } }, d.names.map(([n, t]) => el("option", { value: n, selected: s.name === n }, t)))),
    el("h3", { className: "gap" }, "The heap"), heap, el("h3", { className: "gap" }, "Who is going on it"), el("p", { className: "quiet" }, "Any two of them. Nobody would say what they weighed, so it has been estimated from a distance."), hands,
    el("h3", { className: "gap" }, "What you are up against"), d.rivals.map(r => { const t = el("canvas", { width: W * 2, height: 176, className: "bench", role: "img", "aria-label": `${r.name}, from ${r.team}. It is made of ${r.layout.map(([k]) => d.kinds[k].name).join(", ")}` }), g = t.getContext("2d"); g.scale(2, 2); g.fillStyle = "#b5c283"; g.fillRect(0, 0, W, 88); g.translate(W / 2, 54); g.scale(.72, .72); drawRaft(g, r.layout, r.crew, d.kinds); return el("div", { className: "gap" }, t, el("p", {}, el("b", {}, r.name), `, from ${r.team}, with `, link(r.crew[0]), " and ", link(r.crew[1]), ".")); }), past);
  show();
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#cfe0e4"; c.fillRect(0, 0, W, H); c.fillStyle = "#a9bd7c"; c.beginPath(); c.ellipse(90, 130, 190, 56, 0, 0, 7); c.ellipse(320, 136, 170, 46, 0, 0, 7); c.fill();
    const crew = s.seats.map(([id, at]) => ({ ...hand(id), at })), holding = !test && s.held;
    if (test) {
      const step = Math.min(test.log.length - 1, (now - test.from - 700) / (calm ? 40 : 190)), n = Math.max(0, Math.floor(step)), [depth, lean, aboard] = test.log[n], good = [...test.log].slice(0, n + 1).reverse().find(q => q[0] !== null) || [1.3, 0], sunk = depth === null, drop = Math.max(0, 1 - (now - test.from) / 700) * 40, dep = sunk ? Math.min(2.2, good[0] + .5 + (step - n)) : depth;
      pondWater(c, W, water, H, now); c.save(); c.translate(W / 2, water - 5 - (1 - dep) * SLOT - drop); c.rotate(Math.atan(sunk ? good[1] * 2 : lean)); drawRaft(c, s.layout, crew.map((p, i) => aboard.includes(String(i)) ? p : null), d.kinds, { time: now }); c.restore();
      crew.forEach((p, i) => { if (!aboard.includes(String(i)) && step >= 0) raftHand(c, p, left + (p.at + .5) * SLOT + (p.at < 4 ? -34 : 34) * (sunk ? .3 : 1), water + 22, now); });
      pondWater(c, W, water + 1, H, now, true); c.fillStyle = "#26304a"; c.font = "15px Fell, Georgia, serif"; c.textAlign = "left"; c.fillText(`${Math.min(30, n)} minutes in the pond`, 10, 20);
      if (step >= test.log.length - 1 && !test.told) { test.told = true; show(test.said); }
    } else {
      c.fillStyle = "#94a86a"; c.fillRect(0, top + 46, W, H); c.fillStyle = "#7b5a38"; for (const x of [left + 26, W - left - 40]) { c.fillRect(x, top + 41, 14, 12); }
      c.save(); c.setLineDash([3, 4]); c.strokeStyle = "#26304a77"; for (let i = 0; i < 8; i++) c.strokeRect(left + i * SLOT + 1.5, top + 6, SLOT - 3, SLOT - 2); c.restore();
      c.save(); c.translate(W / 2, top); drawRaft(c, s.layout.filter(([k]) => k !== holding), crew.filter(p => p.id !== holding), d.kinds, { time: now }); c.restore();
      const cursor = (x, w, over) => { c.strokeStyle = "#b8412f"; c.lineWidth = 2.4; c.strokeRect(left + x * SLOT + 1, over ? top - 62 : top + 5, w * SLOT - 2, over ? 57 : SLOT); };
      if (s.held) { const x = Math.min(s.x, 8 - wide(s.held)); c.save(); c.globalAlpha = .8; if (below(s.held)) { c.translate(left + x * SLOT, top + 9); drawJunk(c, s.held, wide(s.held)); } else raftHand(c, hand(s.held), left + (x + .5) * SLOT, top - 8, now); c.restore(); cursor(x, wide(s.held), !below(s.held)); }
      else if (document.activeElement === pic && pic.matches(":focus-visible")) cursor(s.x, 1, s.top);
    }
    requestAnimationFrame(paint);
  })(began);
}

/* On the day, and for a day or two afterwards. */
function raftReplay(d, head, says, past, minutes) {
  const r = d.race, W = 372, LANE = 92, H = LANE * r.rafts.length, longest = Math.max(...r.rafts.map(q => q.log.length)) - 1, key = `${world.seed} ${r.rafts.map(q => q.title).join()}`; if (watched.key !== key) watched = { key, from: performance.now() };
  const place = (n) => r.order.indexOf(n), how = (q) => q.time !== null ? `${minutes(q.time)}${q.fell.length ? `, with only ${q.crew[1 - q.fell[0][0]].first} on it` : ""}` : q.sank ? q.log.length < 2 ? "sank before it had gone anywhere" : `sank after ${minutes(q.log.length - 1)}` : q.fell.length > 1 ? `went on without them after ${minutes(q.log.length - 1)}` : "still out there at tea time";
  const pic = el("canvas", { width: W * 2, height: H * 2, className: "bench", role: "img", "aria-label": `The race. ${r.order.map(n => `${r.rafts[n].name}, ${how(r.rafts[n])}`).join(". ")}` }), c = pic.getContext("2d"), results = el("div", { hidden: true }, el("h3", { className: "gap" }, "How it went"), r.order.map((n, i) => { const q = r.rafts[n]; return el("div", { className: "line" }, el("b", {}, `${i + 1}. ${q.name}`), q.team === "you" ? " (yours)" : `, from ${q.team}`, `, ${how(q)}. On it were `, link(q.crew[0]), " and ", link(q.crew[1]), "."); }));
  const skip = el("button", { className: "action plain", onclick: () => { if (results.hidden) watched.from = -1e9; else watched.from = performance.now(); results.hidden = true; } }, "Skip to the end");
  fill(head, says, pic, el("div", { className: "row gap" }, skip), results, past);
  const began = performance.now();
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const t = Math.min(longest, Math.max(0, (now - watched.from - 1200) / (calm ? 120 : 520))); c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#cfe0e4"; c.fillRect(0, 0, W, H);
    r.rafts.forEach((q, i) => {
      const y = i * LANE, water = y + 66, n = Math.min(q.log.length - 1, Math.floor(t)), a = q.log[n], b = q.log[Math.min(q.log.length - 1, n + 1)], part = Math.min(1, t - Math.floor(t)), far = a[0] + (b[0] - a[0]) * (n < q.log.length - 1 ? part : 0), sunk = a[1] === null, X = (f) => 50 + f / 100 * 268, k = .3;
      c.save(); c.beginPath(); c.rect(0, y, W, LANE); c.clip(); c.fillStyle = "#a9bd7c"; c.fillRect(0, y + 46, W, 20); for (let j = 0; j < 9; j++) { const x = ((j * 47 + scatter(j, i) * 20 - far * 2.2) % 420 + 420) % 420 - 20; c.fillStyle = "#6f9154"; c.beginPath(); c.arc(x, y + 45, 7 + scatter(j, i + 3) * 6, 0, 7); c.fill(); }
      c.save(); c.translate(0, 0); pondWater(c, W, water, y + LANE, now + i * 900); c.restore();
      c.strokeStyle = "#7b5a38"; c.lineWidth = 3; c.beginPath(); c.moveTo(X(100) + 40, y + 30); c.lineTo(X(100) + 40, y + LANE); c.stroke(); for (let j = 0; j < 8; j++) { c.fillStyle = j % 2 ? "#fff" : "#1e2623"; c.fillRect(X(100) + 24 + (j % 4) * 4, y + 30 + Math.floor(j / 4) * 4, 4, 4); } c.strokeStyle = "#1e2623"; c.lineWidth = .8; c.strokeRect(X(100) + 24, y + 30, 16, 8);
      for (const [who, when] of q.fell) if (t >= when) { const p = q.crew[who], at = X(q.log[Math.min(when, q.log.length - 1)][0]) + (who ? 9 : -9); c.save(); c.translate(at, water + 6); c.scale(.42, .42); raftHand(c, p, 0, 0, now); c.restore(); }
      const last = q.log.slice(0, n + 1).reverse().find(z => z[1] !== null) || [0, 1.2, 0], gone = sunk ? Math.min(1.6, (t - n) * 2 + .4) : 0;
      if (!(sunk && gone > 1.5)) { c.save(); c.translate(X(far), water - 2 - (1 - (sunk ? last[1] + gone : a[1])) * SLOT * k); c.rotate(Math.atan(sunk ? last[2] * 3 : a[2])); c.scale(k, k); drawRaft(c, q.layout, q.crew.map((p, j) => a[3].includes(String(j)) ? p : null), d.kinds, { time: now, paddle: t < longest && q.time !== n }); c.restore(); }
      pondWater(c, W, water + 1, y + LANE, now + i * 900, true); c.fillStyle = "#26304a"; c.textAlign = "left"; c.font = "15px Fell, Georgia, serif"; c.fillText(q.name + (q.team === "you" ? " (yours)" : ""), 8, y + 17); c.textAlign = "right"; if (n >= q.log.length - 1) c.fillText(q.time !== null ? `${["First", "Second", "Third", "Fourth"][place(i)]}, in ${q.time}` : q.sank ? "Sunk" : q.fell.length > 1 ? "Nobody on it" : "Still going", W - 8, y + 17);
      c.strokeStyle = "#26304a55"; c.lineWidth = 1; c.beginPath(); c.moveTo(0, y + LANE); c.lineTo(W, y + LANE); c.stroke(); c.restore();
    });
    if (t >= longest && results.hidden) { results.hidden = false; skip.textContent = "Watch it again"; } else if (t < longest) { skip.textContent = "Skip to the end"; } requestAnimationFrame(paint);
  })(began);
}
