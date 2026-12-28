/* The model railway: three sidings, one small engine, and a train to put together in the right order. */
"use strict";

const RAILS = { w: 372, h: 262, car: 29, gap: 31, home: 17, points: 128, spread: 44, top: 122, end: 362 };
const railway = { held: 0 };                 // how many of the wagons behind the engine are to be left, or 0 for all of them

/* What each wagon has got in it, sitting on the floor of the wagon at 0, 0. They are in the same order as GOODS in railway.py. */
const LOADS = [
  (c, b) => { b("#2b2a29", () => { c.moveTo(-10, 0); c.lineTo(-7, -6); c.lineTo(-2, -8); c.lineTo(3, -6); c.lineTo(7, -7); c.lineTo(10, 0); }); },
  (c, b) => { for (const x of [-7, 0, 7]) { b("#dfe5e3", () => { c.moveTo(x - 3, 0); c.lineTo(x - 2.4, -8); c.lineTo(x - 1.2, -10); c.lineTo(x + 1.2, -10); c.lineTo(x + 2.4, -8); c.lineTo(x + 3, 0); }); } },
  (c, b) => { b("#7fa9b8", () => { c.ellipse(-1, -5, 8, 4.4, 0, 0, 7); }); b("#7fa9b8", () => { c.moveTo(6, -5); c.lineTo(11, -9); c.lineTo(11, -1); }); c.fillStyle = INK; c.beginPath(); c.arc(-5.5, -6, 1, 0, 7); c.fill(); },
  (c, b) => { b("#f6f1e4", () => { c.ellipse(1, -6, 8, 5.4, 0, 0, 7); }); b("#3a3532", () => { c.ellipse(-8, -9, 3.2, 2.6, .5, 0, 7); }); },
  (c, b) => { for (const [x, y] of [[-6, -3], [0, -3], [6, -3], [-3, -8.4], [3, -8.4]]) { b("#c39a62", () => c.arc(x, y, 3, 0, 7)); c.beginPath(); c.arc(x, y, 1.2, 0, 7); c.stroke(); } },
  (c, b) => { b("#fbf5e4", () => c.rect(-9, -9, 18, 9)); c.beginPath(); c.moveTo(-9, -9); c.lineTo(0, -3); c.lineTo(9, -9); c.stroke(); },
  (c, b) => { b("#4f8a4a", () => c.ellipse(0, -5, 11, 5, 0, 0, 7)); c.strokeStyle = "#c9dd9a"; c.beginPath(); c.moveTo(-9, -5); c.quadraticCurveTo(0, -9, 9, -5); c.moveTo(-9, -4); c.quadraticCurveTo(0, -1, 9, -4); c.stroke(); },
  (c, b) => { b("#e2bf58", () => c.roundRect(-10, -10, 20, 10, 2)); c.strokeStyle = "#a9852f"; c.beginPath(); for (const x of [-4, 4]) { c.moveTo(x, -10); c.lineTo(x, 0); } c.stroke(); },
  (c, b) => { b("#a8672f", () => { c.moveTo(-9, -1); c.quadraticCurveTo(-11, -5.5, -9, -10); c.lineTo(9, -10); c.quadraticCurveTo(11, -5.5, 9, -1); }); c.beginPath(); for (const x of [-5, 5]) { c.moveTo(x, -10); c.lineTo(x, -1); } c.stroke(); },
  (c, b) => { b("#3b2520", () => { c.moveTo(-10, 0); c.lineTo(-10, -11); c.lineTo(2, -11); c.lineTo(3, -6); c.lineTo(10, -6); c.lineTo(10, 0); }); c.fillStyle = "#fffdf4"; c.fillRect(2, -5.4, 7.6, 2.4); },
  (c, b) => { for (const [x, k] of [[-6.5, "#b8412f"], [0, "#7a3b6d"], [6.5, "#d9862b"]]) { b(k, () => c.roundRect(x - 2.8, -7.6, 5.6, 7.6, 1)); b("#f3ead0", () => c.rect(x - 3, -9.6, 6, 2.4)); } },
  (c, b) => { for (const [x, y] of [[-6.6, -4], [0, -4], [6.6, -4], [-3.3, -8], [3.3, -8]]) b("#c0593f", () => c.rect(x - 3.3, y, 6.6, 4)); },
];
const CARS = ["#7d3b34", "#3d6690", "#5c6f4c", "#8a6a2c"];

/* A wagon, with the middle of its wheels on the rail at 0, 0. */
function wagonOn(c, load) {
  const body = (colour, draw) => { c.beginPath(); draw(); c.closePath(); c.fillStyle = colour; c.fill(); c.strokeStyle = INK; c.stroke(); };
  c.save(); c.lineWidth = 1.1; c.lineJoin = "round"; c.strokeStyle = INK; c.beginPath(); c.moveTo(-15.5, -5); c.lineTo(15.5, -5); c.stroke();
  c.save(); c.translate(0, -9); LOADS[load](c, body); c.restore();
  body(CARS[load % CARS.length], () => c.rect(-13, -10.5, 26, 7)); for (const x of [-7.5, 7.5]) { body("#4a4744", () => c.arc(x, -2.6, 2.8, 0, 7)); } c.restore();
}

/* The engine, which has been painted several times. It faces left, because that is where Paddington is. */
function engineOn(c, puff = 0) {
  const body = (colour, draw) => { c.beginPath(); draw(); c.closePath(); c.fillStyle = colour; c.fill(); c.strokeStyle = INK; c.stroke(); };
  c.save(); c.lineWidth = 1.1; c.lineJoin = "round"; if (puff) for (let i = 0; i < 3; i++) { const a = (puff + i / 3) % 1; c.globalAlpha = (1 - a) * .8; c.fillStyle = "#fff"; c.beginPath(); c.arc(-8 + a * 18, -24 - a * 20, 2 + a * 5, 0, 7); c.fill(); } c.globalAlpha = 1;
  body("#2f5d46", () => c.roundRect(-13, -14.5, 19, 9.5, 3)); body("#2f5d46", () => c.rect(3, -21, 10, 16)); body("#d9e6ea", () => c.rect(5.4, -18.4, 5.2, 5)); body("#3a3532", () => c.rect(1.6, -23, 12.8, 2.4)); body("#3a3532", () => c.rect(-10.4, -21, 4.4, 6.5)); body("#e0ae4d", () => c.arc(-2, -14.8, 2.4, Math.PI, 0)); body("#b8412f", () => c.rect(-15, -6, 29, 2.6));
  for (const x of [-9, -1.5, 8]) body("#4a4744", () => c.arc(x, -2.8, 3, 0, 7)); c.restore();
}

/* Where something is when it has gone this far along the line into a siding: 0 is the buffer that the engine stands at. */
function alongTheLine(siding, far) {
  const { points, spread, top, home } = RAILS, x = home + far, y = top + spread, to = top + siding * spread, part = Math.max(0, Math.min(1, (x - points) / 46)), smooth = part * part * (3 - 2 * part);
  return [x, y + (to - y) * smooth, Math.atan2((to - y) * (part > 0 && part < 1 ? 6 * part * (1 - part) / 46 : 0), 1)];
}

/* The table that it is all on, which has got grass, a hill made of newspaper, and a village. */
function tableTop(d, W, H) {
  const pic = el("canvas", { width: W * 2, height: H * 2 }), c = pic.getContext("2d"), { top, spread, end, home } = RAILS; c.scale(2, 2);
  c.fillStyle = "#d8c7a0"; c.fillRect(0, 0, W, 82); c.fillStyle = "#c9b489"; for (let x = 8; x < W; x += 24) for (let y = 8; y < 80; y += 22) { c.beginPath(); c.arc(x + (y / 22 % 2) * 12, y, 2.2, 0, 7); c.fill(); }
  c.fillStyle = "#87a55f"; c.fillRect(0, 82, W, H - 82); c.fillStyle = "#8c6238"; c.fillRect(0, H - 9, W, 9); c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.moveTo(0, 82); c.lineTo(W, 82); c.moveTo(0, H - 9); c.lineTo(W, H - 9); c.stroke();
  c.fillStyle = "#a7a17a"; c.beginPath(); c.moveTo(8, 92); c.quadraticCurveTo(34, 38, 60, 66); c.quadraticCurveTo(84, 48, 112, 92); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#2b2a29"; c.beginPath(); c.arc(38, 92, 9, Math.PI, 0); c.fill(); c.font = "6px Alegreya, Georgia, serif"; c.fillStyle = "#33241a99"; c.fillText("TIMES", 66, 72); c.fillText("CROSSWORD", 58, 82);
  const cottage = (x, y, wall, roof) => { c.fillStyle = wall; c.fillRect(x, y, 22, 13); c.strokeRect(x, y, 22, 13); c.fillStyle = roof; c.beginPath(); c.moveTo(x - 3, y); c.lineTo(x + 3, y - 10); c.lineTo(x + 19, y - 10); c.lineTo(x + 25, y); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#3d6690"; c.fillRect(x + 4, y + 4, 5, 9); c.fillStyle = "#d9e6ea"; c.fillRect(x + 13, y + 4, 5, 4); };
  cottage(206, 88, "#efe2c4", "#a5533f"); cottage(238, 86, "#e6c0a4", "#6d6a62"); c.fillStyle = "#cfc4ab"; c.fillRect(272, 72, 10, 28); c.strokeRect(272, 72, 10, 28); c.fillStyle = "#565b75"; c.beginPath(); c.moveTo(270, 72); c.lineTo(277, 56); c.lineTo(284, 72); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#cfc4ab"; c.fillRect(282, 84, 22, 16); c.strokeRect(282, 84, 22, 16);
  for (const [x, y] of [[140, 98], [156, 94], [318, 98], [336, 95], [352, 99], [24, 214], [58, 224], [96, 212]]) { c.fillStyle = "#7a5636"; c.fillRect(x - 1.4, y - 2, 2.8, 7); c.fillStyle = scatter(x, y) > .5 ? "#54803f" : "#6b954b"; c.beginPath(); c.arc(x, y - 7, 7.5, 0, 7); c.fill(); c.stroke(); }
  c.fillStyle = "#7fb0b5"; c.beginPath(); c.ellipse(168, 226, 27, 11, 0, 0, 7); c.fill(); c.stroke(); c.save(); c.translate(170, 226); duckOn(c, 0, 0, .55); c.restore(); c.fillStyle = "#9b7a4c"; c.fillRect(218, 222, 70, 26); c.strokeRect(218, 222, 70, 26); c.fillStyle = "#54803f"; for (let y = 228; y < 247; y += 7) for (let x = 224; x < 286; x += 7) { c.beginPath(); c.arc(x, y, 2, 0, 7); c.fill(); }
  // The track: sleepers first, and then the rails.
  const lay = (siding, from, to) => { for (let s = from; s < to; s += 6.2) { const [x, y, turn] = alongTheLine(siding, s); c.save(); c.translate(x, y); c.rotate(turn); c.fillStyle = "#6b4a2f"; c.fillRect(-1.3, -1, 2.6, 5); c.restore(); } }, rail = (siding, from, to) => { c.strokeStyle = "#4a4744"; c.lineWidth = 1.7; c.beginPath(); for (let s = from; s <= to; s += 3) { const [x, y] = alongTheLine(siding, s); s === from ? c.moveTo(x, y + .6) : c.lineTo(x, y + .6); } c.stroke(); };
  d.room.forEach((_, n) => { lay(n, n ? 118 : -14, end - home); rail(n, n ? 112 : -14, end - home); });
  d.room.forEach((room, n) => { const y = top + n * spread; c.fillStyle = "#b8412f"; c.strokeStyle = INK; c.lineWidth = 1.2; c.fillRect(end - 1, y - 13, 5, 13); c.strokeRect(end - 1, y - 13, 5, 13);
    // As much of each siding as there is room for has a platform along it.
    c.fillStyle = "#d9cfb4"; const long = room * RAILS.gap; c.fillRect(end - long - 3, y + 5, long, 5); c.strokeRect(end - long - 3, y + 5, long, 5); });
  return pic;
}

async function drawRailway(said = "") {
  const d = await get("railway"), entering = tab !== "railway"; tab = "railway"; chosen = null; if (entering) content.scrollTop = 0; railway.held = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const { w: W, h: H, gap, end, home, points } = RAILS, cap = (t) => t[0].toUpperCase() + t.slice(1);
  const pic = el("canvas", { width: W * 2, height: H * 2, role: "img", "aria-label": "A model railway on a dining table, with three sidings" }), c = pic.getContext("2d"), table = tableTop(d, W, H), layer = el("div", { className: "points" }), box = el("div", { className: "bench railway" }, pic, layer);
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said), count = el("p", { className: "quiet" }), strip = el("canvas", { width: W * 2, height: 92, className: "bench", role: "img", "aria-label": `The train that is wanted. Behind the engine: ${d.order.map(w => d.goods[w]).join(", then ")}` });
  const s = strip.getContext("2d"); s.scale(2, 2); s.fillStyle = "#f7efd9"; s.fillRect(0, 0, W, 46); s.strokeStyle = "#4a4744"; s.lineWidth = 1.7; s.beginPath(); s.moveTo(10, 38.6); s.lineTo(W - 10, 38.6); s.stroke(); const wide = (d.order.length + 1) * 34, from = (W - wide) / 2 + 17; s.save(); s.translate(from, 38); engineOn(s); s.restore(); d.order.forEach((w, i) => { s.save(); s.translate(from + (i + 1) * 34, 38); wagonOn(s, w); s.restore(); });
  let trip = null, busy = false, typing = false, leaving = 0;
  // Where the wagons in a siding stand: up against the buffer, with the first in the list nearest to the points.
  const standing = (n, i, many) => end - home - 17 - (many - 1 - i) * gap;
  const build = () => {
    const kept = document.activeElement && layer.contains(document.activeElement) ? document.activeElement.dataset.key : null, put = (key, label, siding, far, onclick, wideness = gap, className = "") => { const [x, y] = alongTheLine(siding, far), b = el("button", { "aria-label": label, className, onclick, disabled: busy || d.done }); b.dataset.key = key; Object.assign(b.style, { left: `${(x - wideness / 2) / W * 100}%`, top: `${(y - 30) / H * 100}%`, width: `${wideness / W * 100}%`, height: `${36 / H * 100}%` }); return b; };
    const nodes = [], n = d.engine.length, leave = railway.held || n;
    d.engine.forEach((w, i) => nodes.push(put(`e${i}`, `${cap(d.goods[w])}, behind the engine. ${leave === n - i ? "This and anything after it will be left" : "Leave from here"}`, 1, (i + 1) * gap, () => { railway.held = n - i; sound.clack(); build(); }, gap, n && n - i <= leave ? "held" : "")));
    d.sidings.forEach((list, k) => {
      const spare = d.room[k] - list.length;
      list.forEach((w, i) => nodes.push(put(`s${k}${w}`, `Fetch ${d.goods[w]}${i ? `, and the ${i === 1 ? "one" : `${i}`} in front of it,` : ""} out of ${d.names[k]}`, k, standing(k, i, list.length), () => go({ siding: k, many: i + 1, fetch: true }))));
      if (n && spare >= leave && !busy) { const room = Math.min(spare, 5) * gap, b = put(`l${k}`, `Leave ${leave === n ? n === 1 ? "it" : "them all" : leave === 1 ? "one" : leave} in ${d.names[k]}`, k, standing(k, 0, list.length) - gap / 2 - room / 2, () => go({ siding: k, many: leave, fetch: false }), room, "leave"); b.append(room > gap * 2 ? "Leave here" : "Here"); nodes.push(b); }
    });
    layer.replaceChildren(...nodes); if (kept) { const same = [...layer.children].find(b => b.dataset.key === kept && !b.disabled) || (busy ? null : layer.querySelector("button:not(:disabled)")); if (same) same.focus({ preventScroll: true }); }
    count.textContent = d.done ? "" : `${d.moves ? `${d.moves} move${d.moves === 1 ? "" : "s"} so far. ` : ""}${n ? `Choose where to leave ${n === 1 ? "it" : "them"}${n > 1 ? ", or press a wagon behind the engine, to leave only that one and any after it" : ""}${n < d.pulls ? `. The engine can still pull ${d.pulls - n} more` : ""}.` : `Press a wagon, and the engine will fetch it, and whatever is in front of it. It can pull ${d.pulls}.`}`;
    startAgain.disabled = busy || !d.moves; asking.disabled = busy;
  };
  const go = async (step) => {
    if (busy) return; if (step.fetch && step.many + d.engine.length > d.pulls) { says.hidden = false; says.textContent = `That would be ${step.many + d.engine.length}, and the engine can only pull ${d.pulls}.`; return; }
    typing = layer.contains(document.activeElement) && document.activeElement.matches(":focus-visible"); busy = true; build(); const got = await post("railway", { do: "move", number: d.number, ...step }).catch(() => ({ ok: false, said: "Somebody has leant on the table. Try again." })); if (!pic.isConnected) return;
    if (!got.ok) { busy = false; says.hidden = false; says.textContent = got.said; return build(); }
    says.hidden = true; const list = d.sidings[step.siding], n = d.engine.length, touching = list.length ? standing(step.siding, 0, list.length) - gap : standing(step.siding, 0, 1);
    trip = { ...step, began: performance.now(), far: touching - n * gap, n, met: false, got }; trip.time = calm ? 60 : 380 + trip.far * 2.1; if (sound.on && sound.audio) sound.tone(1250, 0, .12, .05);
  };
  const arrive = async () => {
    const got = trip.got; trip = null; railway.held = 0; const next = await get("railway").catch(() => null); if (!pic.isConnected) return; busy = false; if (!next || next.number !== d.number) return drawRailway(got.said); const won = next.done && !d.done; Object.assign(d, next); if (won) { if (sound.on && sound.audio) for (const t of [0, .28, .36]) sound.tone(1500, t, t ? .4 : .18, .07); await drawRailway(got.said); if (typing) content.querySelector(".railway ~ .row button")?.focus(); return; }
    build(); if (typing) (layer.querySelector(".leave") || layer.querySelector("button"))?.focus({ preventScroll: true });          // whoever is using the keys carries on from here
  };
  const asking = el("button", { className: "action", onclick: async () => { const got = await post("railway", { do: "ask", number: d.number }).catch(() => ({ said: "They were under the table." })); if (pic.isConnected) { says.hidden = false; says.textContent = got.said; } } }, `Ask ${d.who.first}`);
  const startAgain = el("button", { className: "action plain", onclick: async () => { const got = await post("railway", { do: "again", number: d.number }).catch(() => ({ said: "" })); if (pic.isConnected) drawRailway(got.said).catch(() => {}); } }, "Put them all back");
  const send = el("button", { className: "action", onclick: async () => { send.disabled = true; leaving = performance.now(); if (sound.on && sound.audio) for (let i = 0; i < 9; i++) sound.tone(150, i * (.3 - i * .018), .07, .06, 90); await new Promise(r => setTimeout(r, calm ? 0 : 2600)); if (!pic.isConnected) return; await post("railway", { do: "send", number: d.number }).catch(() => {}); if (pic.isConnected) { await drawRailway(); content.scrollTop = 0; } } }, "Wave the flag");
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The model railway"),
    d.done ? el("p", {}, `${cap(d.train)} is ready.`) : el("p", {}, "This is on ", link(d.who), "’s dining table, and meals are taken in the kitchen. ", `${cap(d.train)} has to be put together in the long siding, at the top, in exactly this order:`), says, d.done ? null : strip, box, count,
    d.done ? el("div", { className: "row" }, send) : el("div", { className: "row" }, asking, startAgain), d.done ? null : theTrick("Work backwards. The wagon at the far end of the train has to go into the long siding first, right up against the buffer, and the one behind the engine goes in last.", "So the long siding has to be cleared before you can start, apart from anything at the far end that’s right already. Use the other two for whatever’s in the way.", "The engine can’t turn a row of wagons round. If two are in the wrong order, leave one in one siding and one in another, and fetch them back the other way about."),
    d.sent ? el("p", { className: "quiet gap" }, `You have sent out ${d.sent} train${d.sent === 1 ? "" : "s"}, ${d.neat ? `${d.neat === d.sent ? "all" : d.neat} of them` : "none of them"} in as few moves as it could be done in.`) : null);
  build();

  const opened = performance.now();
  (function paint(now) {
    if (!pic.isConnected && now - opened > 1000) return;
    let shift = 0, turned = 1; const coupled = [...d.engine], lists = d.sidings.map(l => [...l]); let carried = [];
    if (trip) {
      const part = Math.min(1, (now - trip.began) / trip.time), ease = (t) => t < .5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2, there = part < .5; shift = trip.far * ease(there ? part * 2 : 2 - part * 2); turned = trip.siding;
      if (!there) { if (!trip.met) { trip.met = true; sound.clack(); } if (trip.fetch) { carried = lists[trip.siding].splice(0, trip.many); coupled.push(...carried); } else lists[trip.siding].unshift(...coupled.splice(trip.n - trip.many)); }
      if (part >= 1) { const done = trip; if (!done.over) { done.over = true; arrive().catch(() => {}); } }
    }
    c.setTransform(2, 0, 0, 2, 0, 0); c.drawImage(table, 0, 0, W, H);
    if (d.cat) { c.save(); c.translate(322, H - 14); c.fillStyle = d.cat; c.strokeStyle = INK; c.lineWidth = 1.2; c.beginPath(); c.ellipse(0, -7, 15, 8, 0, 0, 7); c.fill(); c.stroke(); c.beginPath(); c.arc(-11, -9, 6, 0, 7); c.fill(); c.stroke(); for (const x of [-15, -9]) { c.beginPath(); c.moveTo(x - 2, -13); c.lineTo(x, -18); c.lineTo(x + 3, -14); c.fill(); c.stroke(); } c.beginPath(); c.arc(-13.5, -9, 1.6, .2, 3); c.moveTo(-7.4, -8.8); c.arc(-9, -9, 1.6, .2, 3); c.stroke(); c.beginPath(); c.moveTo(14, -5); c.quadraticCurveTo(10, 3, -4, 0); c.stroke(); c.restore(); }
    c.save(); c.beginPath(); c.rect(0, 0, W, 81.4); c.clip(); c.translate(180, 97); figureOn(c, sitter({ ...d.who, activity: "", inside: "" }), 3); c.restore();
    const at = (siding, far, draw) => { const [x, y, turn] = alongTheLine(siding, far); if (x < -30) return; c.save(); c.translate(x, y); c.rotate(turn); draw(); c.restore(); }, puff = calm ? 0 : (now / 900) % 1 || .01;
    // When it is ready, the engine comes round to the front of it, and away they go.
    const gone = leaving && !calm ? Math.max(0, now - leaving) / 1000 : 0;
    lists.forEach((l, n) => l.forEach((w, i) => { const run = d.done && !n ? gone * gone * 75 : 0; at(n, standing(n, i, l.length) - run, () => wagonOn(c, w)); }));
    if (d.done) { at(0, standing(0, 0, lists[0].length) - gap - gone * gone * 75, () => engineOn(c, puff)); coupled.forEach((w, i) => at(1, (i + 1) * gap, () => wagonOn(c, w))); }
    else { at(turned, shift, () => engineOn(c, trip ? puff : 0)); coupled.forEach((w, i) => at(turned, (i + 1) * gap + shift, () => wagonOn(c, w))); }
    if (!trip && !d.done && d.engine.length) { const leave = railway.held || d.engine.length, i = d.engine.length - leave, a = home + (i + .5) * gap, y = RAILS.top + RAILS.spread; c.strokeStyle = "#e0ae4d"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(a + 2, y + 8); c.lineTo(home + (d.engine.length + .5) * gap - 2, y + 8); c.stroke(); }
    requestAnimationFrame(paint);
  })(opened);
}
