/* The Village Fete: a cake, some coconuts, and a dog show with one judge, who is you. */
"use strict";

function paintCake(c, kind, size) {
  const k = .62 + size * .42, look = { sponge: ["#e9c27a", "#c4453a", "#fff6e6"], lemon: ["#f0d264", "#e8bf3a", "#fffbe8"], chocolate: ["#6b4429", "#4d2f1c", "#8a5a3a"], fruit: ["#7a5230", "#5f3f24", "#f7f3e6"] }[kind], shape = (colour, draw) => { c.fillStyle = colour; c.beginPath(); draw(); c.fill(); c.stroke(); };
  c.save(); c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = 2 / k; c.scale(k, k);
  shape("#f4f0e2", () => c.ellipse(0, 4, 84, 17, 0, 0, 7)); shape("#fff", () => c.ellipse(0, 1, 74, 13, 0, 0, 7));
  const tall = kind === "fruit" ? 56 : 46, side = () => { c.moveTo(-60, -tall); c.lineTo(-60, -2); c.bezierCurveTo(-56, 14, 56, 14, 60, -2); c.lineTo(60, -tall); }; shape(look[0], side);
  if (kind !== "fruit") { c.fillStyle = look[1]; c.beginPath(); c.moveTo(-60, -tall / 2 - 4); c.bezierCurveTo(-56, -tall / 2 + 12, 56, -tall / 2 + 12, 60, -tall / 2 - 4); c.lineTo(60, -tall / 2 + 3); c.bezierCurveTo(56, -tall / 2 + 19, -56, -tall / 2 + 19, -60, -tall / 2 + 3); c.fill(); }
  else { for (let i = 0; i < 26; i++) { c.fillStyle = ["#2f1d12", "#c4453a", "#e0ae4d"][i % 3]; c.beginPath(); c.arc(-52 + scatter(i, 1) * 104, -tall + 18 + scatter(i, 2) * 34, 2.4, 0, 7); c.fill(); } }
  shape(look[2], () => { c.moveTo(60, -tall); for (let i = 0; i <= 8; i++) { const x = 60 - i * 15; c.quadraticCurveTo(x + 7.5, -tall + 12 + scatter(i, kind.length) * 18, x, -tall + 5); } c.bezierCurveTo(-58, -tall - 18, 58, -tall - 18, 60, -tall); });
  shape(look[2], () => c.ellipse(0, -tall, 60, 13, 0, 0, 7)); c.lineWidth = 1.3 / k;
  for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283, x = Math.cos(a) * 42, y = -tall + Math.sin(a) * 8.5; shape({ sponge: "#c4453a", lemon: "#f6d63a", chocolate: "#f1e6c8", fruit: "#c98a4a" }[kind], () => c.ellipse(x, y - 3, 5.4, 4.6, 0, 0, 7)); }
  c.restore();
}

/* A dog, seen from the side, about 100 across. Each is its own shape, and the same colour as on the map. */
function paintDog(c, id, wag, prize) {
  const n = Number(id.slice(1)), s = (i) => scatter(n, 40 + i), coat = ["#8a5a35", "#e6dccb", "#3b3532"][Math.floor(scatter(n, 3) * 3)], dark = { "#8a5a35": "#6b4428", "#e6dccb": "#b89a72", "#3b3532": "#7a5a42" }[coat];
  const long = 27 + s(1) * 17, legs = 11 + s(2) * 19, fat = 12 + s(3) * 7, shaggy = s(4) > .62, ear = s(5) > .5, tail = Math.floor(s(6) * 3), y = -legs - fat, hx = long + 4, hy = y - 17 - s(7) * 6, shape = (colour, draw) => { c.fillStyle = colour; c.beginPath(); draw(); c.fill(); c.stroke(); };
  c.save(); c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = 1.8; c.fillStyle = "#26304a22"; c.beginPath(); c.ellipse(4, 1, long + 14, 5, 0, 0, 7); c.fill();
  c.save(); c.translate(-long + 3, y - 3); c.rotate(wag * .5); c.lineWidth = 8; const t = () => { c.beginPath(); c.moveTo(0, 0); tail === 0 ? c.lineTo(-7, -9) : tail === 1 ? c.quadraticCurveTo(-17, -5, -20, -24) : c.bezierCurveTo(-20, -4, -20, -26, -6, -22); c.stroke(); }; t(); c.strokeStyle = coat; c.lineWidth = 4.6; t(); c.restore();
  for (const x of [-long + 10, long - 12]) shape(dark, () => c.roundRect(x, y + 3, 8, legs + fat - 3, 3)); for (const x of [-long + 3, long - 5]) shape(coat, () => c.roundRect(x, y + 3, 8, legs + fat - 3, 3));
  shape(coat, () => { if (!shaggy) return c.ellipse(0, y, long + 5, fat, 0, 0, 7); for (let i = 0; i <= 26; i++) { const a = i / 26 * 6.283, r = i % 2 ? 1.12 : .97; c.lineTo(Math.cos(a) * (long + 5) * r, y + Math.sin(a) * fat * r); } });
  if (s(8) > .55) { c.fillStyle = dark; c.beginPath(); c.ellipse(-long * .3, y - fat * .35, long * .34, fat * .5, .2, 0, 7); c.fill(); }
  shape(coat, () => { c.moveTo(long - 9, y - 4); c.lineTo(hx - 7, hy + 2); c.lineTo(hx + 8, hy + 6); c.lineTo(long + 4, y + 5); }); shape(coat, () => c.ellipse(hx + 12, hy + 4, 11 + s(9) * 5, 6, .1, 0, 7)); shape(coat, () => c.ellipse(hx, hy, 12, 11, 0, 0, 7));
  shape(dark, () => ear ? c.ellipse(hx - 8, hy + 3, 5, 11, .25, 0, 7) : (c.moveTo(hx - 9, hy - 6), c.lineTo(hx - 7, hy - 21), c.lineTo(hx + 2, hy - 10), c.closePath()));
  c.fillStyle = INK; c.beginPath(); c.arc(hx + 4, hy - 2, 1.9, 0, 7); c.fill(); c.beginPath(); c.ellipse(hx + 22 + s(9) * 5, hy + 2, 3.4, 2.7, 0, 0, 7); c.fill(); if (s(10) > .45) shape("#e58a8a", () => c.ellipse(hx + 12, hy + 12, 3, 5, 0, 0, 7));
  c.strokeStyle = "#c4453a"; c.lineWidth = 3.4; c.beginPath(); c.moveTo(long - 7, y - 9); c.lineTo(long + 7, y - 3); c.stroke();
  if (prize) { c.strokeStyle = INK; c.lineWidth = 1.2; const x = long - 6, py = y + 2; for (const d of [-4, 3]) shape("#3d6690", () => { c.moveTo(x + d, py); c.lineTo(x + d - 2, py + 16); c.lineTo(x + d + 4, py + 16); c.closePath(); }); shape("#c4453a", () => { for (let i = 0; i < 20; i++) { const a = i * .314, r = i % 2 ? 9.4 : 7.4; c.lineTo(x + Math.cos(a) * r, py + Math.sin(a) * r); } c.closePath(); }); shape("#ffe9a8", () => c.arc(x, py, 4.4, 0, 7)); }
  c.restore();
}

/* Five coconuts, four of which can be knocked off. The sight swings to and fro, and you throw. */
function coconutShy(d, says) {
  const pic = el("canvas", { width: 744, height: 400, className: "bench shy", role: "img", "aria-label": "Five coconuts on posts" }), c = pic.getContext("2d"), throwIt = el("button", { className: "action" }, "Throw");
  const spots = Array.from({ length: 5 }, (_, i) => 62 + i * 62); let left, down, ball, over, began, wobble, busy;
  const again = () => { left = 5; down = {}; ball = null; over = false; busy = false; wobble = -9999; began = performance.now(); throwIt.textContent = "Throw"; };
  const sight = (now) => 186 + Math.sin((now - began) / (calm ? 1500 : 760) + 4.7) * 158;
  const go = async () => {
    if (busy) return; if (over) { again(); says.textContent = "Five balls. Throw when the ring is over a coconut."; return; } if (ball) return;
    ball = { x: sight(performance.now()), at: performance.now() }; left--;
  };
  const land = async () => {
    const x = ball.x, i = spots.findIndex((s, n) => Math.abs(s - x) < 15 && !down[n]); ball = null;
    if (i === d.glued) { wobble = performance.now(); sound.plop(); says.textContent = "A direct hit, and it never moved. Perhaps it is a very heavy one."; } else if (i >= 0) { down[i] = performance.now(); sound.snap(); says.textContent = "Off it goes!"; } else says.textContent = "Missed. It has gone into the tea tent.";
    if (left) return; busy = true; const r = await post("fete", { do: "shy", hits: Object.keys(down).length }).catch(() => ({ said: "The stallholder looked away." })); busy = false; over = true; says.textContent = r.said; throwIt.textContent = "Another go";
  };
  throwIt.onclick = go; pic.onpointerdown = (e) => { e.preventDefault(); go(); }; again(); const start = performance.now();
  (function paint(now) {
    if (!pic.isConnected && now - start > 1000) return;
    c.setTransform(2, 0, 0, 2, 0, 0); for (let i = 0; i < 12; i++) { c.fillStyle = i % 2 ? "#f1e6c8" : "#c4453a"; c.fillRect(i * 31, 0, 31, 142); } c.fillStyle = "#2f453e"; c.fillRect(18, 26, 336, 116); c.fillStyle = "#7fa055"; c.fillRect(0, 142, 372, 58); c.fillStyle = "#6d8f47"; for (let i = 0; i < 40; i++) c.fillRect(scatter(i, 1) * 372, 146 + scatter(i, 2) * 50, 2, 5);
    for (let i = 0; i < 12; i++) { c.fillStyle = i % 2 ? "#f1e6c8" : "#c4453a"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.moveTo(i * 31, 14); c.lineTo(i * 31 + 31, 14); c.arc(i * 31 + 15.5, 14, 15.5, 0, Math.PI); c.fill(); c.stroke(); } c.fillStyle = "#94694a"; c.fillRect(0, 0, 372, 14); c.strokeRect(0, 0, 372, 14);
    spots.forEach((x, i) => {
      c.strokeStyle = INK; c.lineWidth = 1.2; c.fillStyle = i % 2 ? "#f1e6c8" : "#3d6690"; c.beginPath(); c.roundRect(x - 4, 98, 8, 56, 2); c.fill(); c.stroke(); c.fillStyle = "#94694a"; c.beginPath(); c.moveTo(x - 10, 91); c.lineTo(x + 10, 91); c.lineTo(x + 5, 100); c.lineTo(x - 5, 100); c.closePath(); c.fill(); c.stroke();
      const t = down[i] ? (now - down[i]) / 1000 : 0; if (t > 1.1) return; const shake = i === d.glued && now - wobble < 500 ? Math.sin(now / 24) * 2 : 0;
      c.save(); c.translate(x + shake + t * 34, 80 - t * 70 + t * t * 200); c.rotate(t * 9); c.fillStyle = "#6b4a2c"; c.lineWidth = 1.6; c.beginPath(); c.ellipse(0, 0, 12, 13, 0, 0, 7); c.fill(); c.stroke(); c.strokeStyle = "#a07a4c"; c.lineWidth = 1; c.beginPath(); for (let k = 0; k < 9; k++) { const a = k * .7; c.moveTo(Math.cos(a) * 6, Math.sin(a) * 7); c.lineTo(Math.cos(a) * 10, Math.sin(a) * 11); } c.stroke(); c.fillStyle = INK; for (const [a, b] of [[-3.4, -2], [3.4, -2], [0, 4]]) { c.beginPath(); c.arc(a, b, 1.6, 0, 7); c.fill(); } c.restore();
    });
    if (!over && !ball && left) { const x = sight(now); c.strokeStyle = "#ffe07a"; c.lineWidth = 2.4; c.beginPath(); c.arc(x, 80, 15, 0, 7); c.moveTo(x - 20, 80); c.lineTo(x - 11, 80); c.moveTo(x + 11, 80); c.lineTo(x + 20, 80); c.stroke(); }
    for (let i = 0; i < left; i++) { c.fillStyle = "#f7f3e6"; c.strokeStyle = INK; c.lineWidth = 1.2; c.beginPath(); c.arc(22 + i * 17, 184, 7, 0, 7); c.fill(); c.stroke(); }
    if (ball) { const t = (now - ball.at) / 320, x = 186 + (ball.x - 186) * t, y = 200 - 120 * t - Math.sin(t * 3.14) * 18; c.fillStyle = "#f7f3e6"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.arc(x, y, 11 - t * 5, 0, 7); c.fill(); c.stroke(); if (t >= 1) land().catch(() => {}); }
    requestAnimationFrame(paint);
  })(start);
  return [pic, throwIt];
}

async function drawFete(said = {}) {
  const d = await get("fete"), entering = tab !== "fete"; tab = "fete"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: () => openTab("news") }, "Back"), title = el("h2", { className: "gap" }, "The Village Fete"), cap = (t) => t[0].toUpperCase() + t.slice(1);
  if (!d.on) return fill(back, title, el("p", {}, "The fete is on the second Saturday in July, on the green. It has never once been moved for rain."));
  if (d.early) return fill(back, title, el("p", {}, "The tents are up. It opens at noon."), el("p", { className: "quiet" }, "There will be a cake to guess the weight of, a coconut shy, and a dog show. You have been put down as the judge. Nobody asked you."));
  const answer = (text) => el("p", { className: "answer", role: "status", hidden: !text }, text || ""), send = async (body, where) => { const r = await post("fete", body).catch(() => ({ said: "The band was playing. Try again." })); drawFete({ [where]: r.said }).catch(() => {}); };
  const pic = (w, h, label, draw) => { const p = el("canvas", { width: w * 2, height: h * 2, className: "bench", role: "img", "aria-label": label }), c = p.getContext("2d"); c.scale(2, 2); draw(c); return p; };

  const k = d.cake, cake = pic(372, 190, cap(k.name), (c) => { c.fillStyle = "#dfe8cf"; c.fillRect(0, 0, 372, 190); c.fillStyle = "#f7f3e6"; c.fillRect(0, 138, 372, 52); for (let i = 0; i < 31; i += 2) { c.fillStyle = "#c4453a55"; c.fillRect(i * 12, 138, 12, 52); } c.fillStyle = "#c4453a55"; c.fillRect(0, 150, 372, 12); c.fillRect(0, 174, 372, 12); c.save(); c.translate(168, 158); paintCake(c, k.kind, k.size); c.restore();
    c.fillStyle = "#94694a"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.roundRect(322, 66, 9, 92, 4); c.fill(); c.stroke(); c.fillStyle = "#b98a5a"; c.beginPath(); c.ellipse(326.5, 62, 13, 18, 0, 0, 7); c.fill(); c.stroke(); });
  const count = (label, most) => el("select", { "aria-label": label }, Array.from({ length: most + 1 }, (_, i) => el("option", { value: i, selected: i === (most === 15 ? 0 : 3) }, `${i} ${label === "Pounds" ? "lb" : "oz"}`))), lb = count("Pounds", 9), oz = count("Ounces", 15);
  const guess = d.done ? el("p", {}, `It weighed ${k.weight}. `, k.winner === "you" ? el("b", {}, "You won it.") : k.winner ? ["It was won by ", link(k.winner), "."] : "Nobody guessed.", k.yours ? ` You said ${k.yours}.` : "") : k.yours ? el("p", {}, `You have put ${k.yours}. The winner is announced at four o'clock.`)
    : d.judging ? el("div", { className: "row gap" }, lb, oz, el("button", { className: "action", onclick: () => send({ do: "guess", pounds: Number(lb.value), ounces: Number(oz.value) }, "cake") }, "Write it in the book")) : el("p", {}, "The book is closed.");

  const wag = [], ring = d.dogs.map(g => { const mine = d.prizes.filter(p => p.won && p.won.id === g.id), p = el("canvas", { width: 300, height: 190, className: "show-dog", role: "img", "aria-label": g.dog }), c = p.getContext("2d");
    wag.push((now) => { c.setTransform(2, 0, 0, 2, 0, 0); c.clearRect(0, 0, 150, 95); c.translate(68, 88); const speed = 60 + scatter(Number(g.id.slice(1)), 51) * 260; paintDog(c, g.id, calm ? 0 : Math.sin(now / speed), mine.length > 0); });
    return el("div", { className: "catch" }, p, el("div", {}, el("b", {}, g.dog), ", with ", link(g), el("div", { className: "quiet" }, g.turn), mine.map(m => el("div", { className: "won" }, m.name)))); });
  const next = d.prizes.find(p => !p.won), dogs = !d.dogs.length ? el("p", {}, "Nobody has a dog this year. The ring is being used by a goat.") : d.judging && next ? el("div", { className: "judging" }, el("p", {}, el("b", {}, `${next.name}. `), next.about), answer(said.dogs), el("div", { className: "row" }, d.dogs.map(g => el("button", { className: "action plain", onclick: () => send({ do: "award", prize: next.key, who: g.id }, "dogs") }, d.dogs.filter(o => o.dog === g.dog).length > 1 ? `${g.dog} (${g.name.split(" ")[0]}’s)` : g.dog)))) : [answer(said.dogs), el("p", { className: "quiet" }, d.prizes.some(p => p.won) ? "The judging is over. Leave by the back of the tent." : "There was no judging this year.")];

  const says = el("p", { className: "answer", role: "status" }, "Five balls. Throw when the ring is over a coconut.");
  fill(back, title, d.done ? el("p", { className: "quiet" }, d.open ? "The prizes have been given out. The coconut shy is open until half past four." : "It is over for another year. Somebody is still looking for a tent peg.") : null,
    el("h3", {}, "Guess the weight of the cake"), cake, el("p", {}, cap(k.name), k.baker ? [", made by ", link(k.baker), ", who is saying nothing."] : "."), answer(said.cake), guess, el("h4", {}, "Already in the book"), k.book.map(g => el("div", { className: "line" }, el("b", {}, g.guess), " ", link(g), `. \u201c${g.text}\u201d`)),
    el("h3", { className: "gap" }, "The dog show"), dogs, ring,
    el("h3", { className: "gap" }, "The coconut shy"), d.open ? [coconutShy(d.shy, says), says, d.shy.keeper ? el("p", { className: "quiet" }, "The stall is run by ", link(d.shy.keeper), ", who bought a large pot of glue on Thursday.") : null] : el("p", { className: "quiet" }, d.shy.goes ? `Your best was ${d.shy.best} out of five.` : "The coconuts have gone back in the loft."));
  const began = performance.now(); (function again(now) { if (!ring.length || !ring[0].isConnected && now - began > 1000) return; wag.forEach(w => w(now)); if (!calm) requestAnimationFrame(again); })(began);
}
