/* The snowman on the green, for as long as there is one. */
"use strict";

/* Drawn with its feet at 0, 0, about 34 tall. It gets shorter and wider as it goes. */
function snowmanOn(c, man) {
  const s = man.size, sag = 1 - s, line = () => { c.fill(); c.stroke(); };
  const ball = (x, y, r, squash = 1) => { c.fillStyle = "#f7fafc"; c.beginPath(); c.ellipse(x, y, r, r * squash, 0, 0, 7); line(); c.fillStyle = "#c9d8e655"; c.beginPath(); c.ellipse(x + r * .28, y + r * .2 * squash, r * .66, r * .7 * squash, .5, 0, 7); c.fill(); };
  c.save(); c.strokeStyle = INK; c.lineWidth = .9; c.lineCap = c.lineJoin = "round";
  c.fillStyle = "#26304a2e"; c.beginPath(); c.ellipse(2, 0, 13 + sag * 7, 3.6, 0, 0, 7); c.fill(); if (sag > .15) { c.fillStyle = "#9cc3d3"; c.beginPath(); c.ellipse(0, .6, 12 + sag * 9, 3.4, 0, 0, 7); c.fill(); }
  const base = 9.6 * (.55 + .45 * s), belly = 7 * (.5 + .5 * s), head = 6.4 * (.78 + .22 * s), y1 = -base * .8, y2 = y1 - base * .72 - belly * .66, y3 = y2 - belly * .72 - head * .82, lean = sag * 5;
  ball(0, y1, base * (1 + sag * .25), .88);
  c.strokeStyle = "#5a4632"; c.lineWidth = 1.3; for (const d of [-1, 1]) { const droop = sag * 9; c.beginPath(); c.moveTo(lean * .4 + d * belly * .8, y2 - 1); c.lineTo(lean * .4 + d * (belly + 7), y2 - 6 + droop); c.lineTo(lean * .4 + d * (belly + 10), y2 - 8 + droop); c.moveTo(lean * .4 + d * (belly + 7), y2 - 6 + droop); c.lineTo(lean * .4 + d * (belly + 8), y2 - 10 + droop); c.stroke(); }
  c.strokeStyle = INK; c.lineWidth = .9; ball(lean * .4, y2, belly, .94); c.fillStyle = INK; for (let i = 0; i < 3; i++) { c.beginPath(); c.arc(lean * .4, y2 - 2.6 + i * 2.8, .75, 0, 7); c.fill(); }
  ball(lean, y3, head);
  const wool = { red: "#c4453a", mustard: "#c99a2e", plum: "#79446b", tinsel: "#e8d27a" }[man.scarf];
  if (wool) { const y = y3 + head * 1.02; c.fillStyle = wool; c.beginPath(); c.roundRect(lean - head * .95, y - 1.5, head * 1.9, 3.1, 1.4); line(); c.beginPath(); c.roundRect(lean + head * .2, y + .6, 3, 8, 1); line(); if (man.scarf === "tinsel") { c.strokeStyle = "#fffbe0"; c.lineWidth = .6; for (let i = 0; i < 8; i++) { c.beginPath(); c.moveTo(lean - head + i * 1.3, y - 2.4); c.lineTo(lean - head + .6 + i * 1.3, y + 2.4); c.stroke(); } c.strokeStyle = INK; c.lineWidth = .9; } }
  c.save(); c.translate(lean, y3); const f = man.face; c.fillStyle = INK;
  for (const d of [-1, 1]) { c.beginPath(); if (f === "wink" && d > 0) { c.moveTo(1.1, -1.4); c.lineTo(3, -1.4); c.stroke(); } else { c.arc(d * 2, -1.3, f === "surprised" ? 1 : .8, 0, 7); c.fill(); } }
  if (f === "stern") { c.beginPath(); c.moveTo(-3.3, -3.4); c.lineTo(-1, -2.7); c.moveTo(3.3, -3.4); c.lineTo(1, -2.7); c.stroke(); }
  c.beginPath(); if (f === "surprised") { c.arc(0, 2.9, .9, 0, 7); c.fill(); } else if (f === "stern") { c.arc(0, 4.2, 1.9, 3.8, 5.6); c.stroke(); } else { c.arc(0, .9, 2.5, .5, 2.6); c.stroke(); }
  c.lineWidth = .7; const poly = (colour, ...p) => { c.fillStyle = colour; c.beginPath(); p.forEach(([a, b], i) => i ? c.lineTo(a, b) : c.moveTo(a, b)); c.closePath(); line(); };
  if (man.nose === "sprout") { c.fillStyle = "#6f9a4a"; c.beginPath(); c.arc(0, .5, 1.5, 0, 7); line(); } else if (man.nose === "peg") { c.fillStyle = "#c98a4a"; c.fillRect(-.8, -1, 1.6, 4); c.strokeRect(-.8, -1, 1.6, 4); } else poly(man.nose === "parsnip" ? "#efe0b4" : "#e07b28", [0, -.7], [6.6, 1.1], [0, 1.6]);
  c.lineWidth = .9; const t = -head * .7; c.translate(0, -.5);
  if (man.hat === "bucket") { poly("#8fa3a8", [-4, t + .8], [-3, t - 6], [3, t - 6], [4, t + .8]); c.beginPath(); c.arc(0, t + .4, 4, .3, 2.84); c.stroke(); }
  if (man.hat === "top") { poly("#26262e", [-3.2, t], [-3.4, t - 7.4], [3.4, t - 7.4], [3.2, t]); poly("#26262e", [-6, t + 1], [6, t + 1], [6, t - .4], [-6, t - .4]); c.fillStyle = "#c4453a"; c.fillRect(-3.1, t - 2.3, 6.2, 1.6); }
  if (man.hat === "cap") { c.fillStyle = "#8a7a5c"; c.beginPath(); c.ellipse(-.4, t, 5, 2.9, 0, Math.PI, 0); c.closePath(); line(); poly("#8a7a5c", [2, t], [7.4, t + .9], [7, t - .6], [4, t - 1.4]); }
  if (man.hat === "bobble") { c.fillStyle = "#3d6690"; c.beginPath(); c.ellipse(0, t + .4, 4.6, 5.6, 0, Math.PI, 0); c.closePath(); line(); c.fillStyle = "#f4f0e2"; c.beginPath(); c.roundRect(-5, t - .8, 10, 2.4, 1); line(); c.beginPath(); c.arc(0, t - 5.8, 1.8, 0, 7); line(); }
  if (man.hat === "straw") { c.fillStyle = "#e3c56c"; c.beginPath(); c.ellipse(0, t + .4, 7.4, 1.7, 0, 0, 7); line(); c.beginPath(); c.ellipse(0, t, 3.9, 3.9, 0, Math.PI, 0); c.closePath(); line(); c.fillStyle = "#c4453a"; c.fillRect(-3.8, t - 1.4, 7.6, 1.2); }
  c.restore(); c.restore();
}
const plainDate = (iso) => new Date(iso + "T12:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
const snowmanSpot = () => { const far = world.places.pond.x < 27 ? 1 : -1; return [(27.5 + far * 7.4) * CELL, 30.8 * CELL]; };

async function drawSnowman(said) {
  const d = await get("snowman"), entering = tab !== "snowman"; tab = "snowman"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: () => openTab("news") }, "Back"), gone = d.gone.length ? [el("h3", {}, "Gone, but not dry"), ...d.gone.map(g => el("div", { className: "line" }, el("time", {}, `Went on ${plainDate(g.on)}`), `${g.name}. ${g.days} day${g.days === 1 ? "" : "s"}.`))] : [];
  if (!d.man) return fill(back, el("h2", { className: "gap" }, "The snowman"), el("p", {}, "There is no snowman at present. It needs a few inches of snow, and some people with nothing better to do."), gone);
  const m = d.man, pic = el("canvas", { width: 744, height: 520, className: "bench snowfield", role: "img", "aria-label": `${m.name}, on the green` }), c = pic.getContext("2d"); c.scale(2, 2);
  const paint = () => {
    const dark = darkness(), sky = c.createLinearGradient(0, 0, 0, 180); sky.addColorStop(0, dark > .5 ? "#27325c" : "#a9c4d6"); sky.addColorStop(1, dark > .5 ? "#5d6a94" : "#e6eef0"); c.fillStyle = sky; c.fillRect(0, 0, 372, 260);
    c.fillStyle = dark > .5 ? "#8e9cc0" : "#dfe9ef"; c.beginPath(); c.moveTo(0, 150); c.quadraticCurveTo(100, 118, 210, 146); c.quadraticCurveTo(300, 164, 372, 132); c.lineTo(372, 260); c.lineTo(0, 260); c.fill();
    for (const [x, y, h] of [[36, 146, 44], [66, 142, 34], [318, 148, 50], [350, 142, 36]]) { c.fillStyle = dark > .5 ? "#2f4a4d" : "#5f8a72"; c.beginPath(); c.moveTo(x, y - h); c.lineTo(x + h * .34, y); c.lineTo(x - h * .34, y); c.fill(); c.fillStyle = "#f7fafc"; c.beginPath(); c.moveTo(x, y - h); c.lineTo(x + h * .13, y - h * .62); c.lineTo(x - h * .13, y - h * .62); c.fill(); }
    c.fillStyle = dark > .5 ? "#aab6d2" : m.thawing ? "#dbe5cf" : "#f3f7f9"; c.beginPath(); c.moveTo(0, 204); c.quadraticCurveTo(186, 176, 372, 206); c.lineTo(372, 260); c.lineTo(0, 260); c.fill();
    c.save(); c.translate(186, 234); c.scale(5.4, 5.4); snowmanOn(c, m); c.restore();
    if (state.sky === "snow") { c.fillStyle = "#fff"; const t = calm || !state.speed ? 0 : performance.now() / 30; for (let i = 0; i < 70; i++) { c.beginPath(); c.arc((scatter(i, 1) * 372 + Math.sin(t / 30 + i) * 6 + 372) % 372, (scatter(i, 2) * 260 + t * (.6 + scatter(i, 3))) % 260, 1 + scatter(i, 4) * 1.6, 0, 7); c.fill(); } }
  };
  const label = { hat: "Hat", nose: "Nose", scarf: "Scarf", face: "Looking" }, answer = el("p", { className: "answer", role: "status", hidden: !said }, said || "");
  const pick = (p) => el("label", {}, label[p.key], el("select", { onchange: async (e) => { const got = await post("snowman", { part: p.key, choice: e.target.value }).catch(() => null); await drawSnowman(got && !got.ok ? got.said : ""); } }, p.options.map(o => el("option", { value: o.key, selected: o.key === p.now }, o.label))));
  fill(back, el("h2", { className: "gap" }, m.name), el("p", { className: "quiet" }, "Built by ", listed(m.by), `, ${m.days ? `${m.days} day${m.days === 1 ? "" : "s"} ago` : "today"}. ${m.size < .65 ? "Not as big as it was." : m.thawing ? "It is thawing. Say nothing." : "In good health."}`), pic,
    el("div", { className: "writing" }, d.parts.map(pick), answer), d.remarks.length ? el("h3", {}, "What people say") : null, d.remarks.map(r => el("div", { className: "line" }, `\u201c${r.text}\u201d `, link(r))), gone);
  (function again() { if (!pic.isConnected) return; paint(); if (!calm) requestAnimationFrame(again); })();
}
