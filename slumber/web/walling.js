/* The gap in the dry-stone wall at Far Field. One on two, and two on one (see slumber/walling.py). */
"use strict";

const STONES = ["#a9a698", "#b8b3a2", "#989a93", "#a89f8c", "#bdbaae", "#8f918b"], BED = 31;      // the size of the smallest stone, in dots

/* A stone, with its bottom left corner at x, y. No two are quite the same, and none of them is square. */
function drawStone(c, x, y, w, h, n, size, held) {
  const d = (k) => (scatter(n * 7 + k, k * 3 + 1) - .5) * size * .13, W = w * size, H = h * size, in1 = size * .05, r = size * .2;
  const at = [[x + in1 + Math.abs(d(1)), y - in1], [x + W - in1 - Math.abs(d(2)), y - in1], [x + W - in1, y - H / 2 + d(3)], [x + W - in1 - Math.abs(d(4)), y - H + in1], [x + W / 2 + d(5), y - H + in1 + Math.abs(d(6)) * .4], [x + in1 + Math.abs(d(7)), y - H + in1], [x + in1, y - H / 2 + d(8)]];
  c.lineJoin = "round"; c.beginPath(); at.forEach((p, i) => { const q = at[(i + 1) % at.length], o = at[(i + at.length - 1) % at.length], pull = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, k = Math.min(.5, r / l); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; }; const a = pull(p, o), b = pull(p, q); i ? c.lineTo(...a) : c.moveTo(...a); c.quadraticCurveTo(...p, ...b); }); c.closePath();
  c.fillStyle = held ? "#e0b45c" : STONES[Math.floor(scatter(n, 5) * STONES.length)]; c.fill(); c.strokeStyle = INK; c.lineWidth = Math.max(.8, size / 22); c.stroke();
  c.save(); c.clip(); c.fillStyle = "#ffffff33"; c.fillRect(x, y - H, W, size * .2); c.fillStyle = "#00000022"; c.fillRect(x, y - size * .18, W, size * .2);
  for (let i = 0; i < w * h * 2; i++) { c.fillStyle = i % 3 ? "#00000022" : "#7f9a5a99"; c.beginPath(); c.ellipse(x + scatter(n, i + 20) * W, y - scatter(n, i + 50) * H, size * .07, size * .045, 0, 0, 7); c.fill(); } c.restore();
}

/* As much of it as is standing, along the top of Far Field on the big map. */
function wallAbout(c) {
  for (let i = 0; i < state.wall; i++) { const x = (64 + i) * CELL, y = 30 * CELL + 3; for (let row = 0; row < 3; row++) for (let k = 0; k < 2; k++) { c.fillStyle = STONES[(i * 5 + row * 3 + k) % STONES.length]; c.strokeStyle = INK; c.lineWidth = .7; c.beginPath(); c.roundRect(x + k * 8 - (row % 2 ? 4 : 0), y - row * 4 - 4, 8, 4, 1.2); c.fill(); c.stroke(); } if (state.season === "winter" && state.snow > 3) { c.fillStyle = "#fff"; c.fillRect(x - 2, y - 14, 16, 2); } }
}

/* What the pile of stones looks like so far: which stone is where, and how high it is at each place. */
function wallSoFar(d, list) {
  const grid = Array.from({ length: d.high }, () => Array(d.wide).fill(-1)), tops = Array(d.wide).fill(0), at = [];
  for (const [i, x] of list) { const [w, h] = d.stones[i], y = tops[x]; at.push([i, x, y, w, h]); for (let a = x; a < x + w; a++) { for (let b = y; b < y + h; b++) grid[b][a] = i; tops[a] = y + h; } }
  const cracks = []; for (let x = 1; x < d.wide; x++) { let run = 0; for (let y = 0; y <= d.high; y++) { if (y < d.high && grid[y][x] >= 0 && grid[y][x - 1] >= 0 && grid[y][x] !== grid[y][x - 1]) run++; else { if (run >= d.crack) cracks.push([x, y - run, run]); run = 0; } } }
  return { grid, tops, at, cracks };
}

let laid = { key: "", list: [], held: -1, x: 0 };
async function drawWalling(said = "") {
  const d = await get("walling"), entering = tab !== "walling"; tab = "walling"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "The gap in the wall"), n = (k, one, many = one + "s") => `${k} ${k === 1 ? one : many}`;
  const tally = d.built ? el("p", { className: "quiet gap" }, `You have mended ${n(d.built, "gap")}, ${d.perfect || "none"} of them without a crack or a pebble. ${d.fell ? `${d.fell === 1 ? "One has" : `${d.fell} have`} come down in the night.` : "None has come down yet."}`) : null;
  if (d.why) return fill(back, title, el("p", { className: "answer" }, `${d.why[0].toUpperCase()}${d.why.slice(1)}.`), el("p", {}, "There is a gap in the wall at Far Field, and there is always another one tomorrow. Come back when it is light."), tally);
  const key = `${world.seed} ${d.day}`; if (laid.key !== key) laid = { key, list: [], held: -1, x: 0 };
  const list = d.done ? d.layers : laid.list, W = 372, S = BED, ground = d.high * S + 34, H = ground + 22;
  const pic = el("canvas", { width: W * 2, height: H * 2, className: "bench stonewall", role: d.done ? "img" : "application", tabIndex: d.done ? -1 : 0, "aria-label": d.done ? "The wall that you built today" : "The gap. Choose a stone from the heap, move along with the left and right arrow keys, and press Enter to put it down. Backspace takes the last one off." }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status" }), heapAt = el("div", { className: "heap" }), under0 = el("div", { className: "row gap" }); let now0 = wallSoFar(d, list), dropped = null;
  const fits = (i, x) => { const [w, h] = d.stones[i]; return x >= 0 && x + w <= d.wide && now0.tops.slice(x, x + w).every(t => t === now0.tops[x]) && now0.tops[x] + h <= d.high; };
  const size = (i) => { const w = ["", "one", "two", "three", "four"]; return `${w[d.stones[i][0]]} long and ${w[d.stones[i][1]]} high`; };
  const count = () => { const holes = now0.grid.flat().filter(v => v < 0).length, bad = now0.cracks.length; return `${holes ? `${n(holes, "hole")} left to fill` : "Every hole is filled"}, and ${bad ? `${n(bad, "crack")} (in red)` : "no cracks"}.`; };
  const show = (text = "") => {
    now0 = wallSoFar(d, list); if (d.done) return; const used = new Set(list.map(([i]) => i));
    says.textContent = text || (laid.held >= 0 ? `That one is ${size(laid.held)}. ${count()}` : list.length ? count() : "Choose a stone from the heap, and then say where it goes. It has to sit flat.");
    heapAt.replaceChildren(...d.stones.map(([w, h], i) => { if (used.has(i)) return null; const s = el("canvas", { width: w * 32 + 4, height: h * 32 + 4, "aria-hidden": "true", style: `width: ${w * 16 + 2}px; height: ${h * 16 + 2}px` }), k = s.getContext("2d"); k.scale(2, 2); drawStone(k, 1, h * 16 + 1, w, h, i, 16, i === laid.held); return el("button", { className: "stone", "aria-label": `A stone, ${size(i)}`, "aria-pressed": i === laid.held, "data-stone": i, onclick: () => { laid.held = laid.held === i ? -1 : i; laid.x = Math.min(laid.x, d.wide - w); show(); heapAt.querySelector(`[data-stone="${i}"]`).focus({ preventScroll: true }); } }, s); }).filter(Boolean));
    const holes = now0.grid.flat().filter(v => v < 0).length;
    under0.replaceChildren(el("button", { className: "action", disabled: holes > d.wide * d.high / 2, onclick: () => finish().catch(() => {}) }, holes ? "Fill the rest with rubble" : "Stand back"), el("button", { className: "action plain", disabled: !list.length, onclick: off }, "Take the last one off"), el("button", { className: "action plain", disabled: !list.length, onclick: () => { list.length = 0; laid.held = -1; show("It is all back on the heap."); } }, "Start again"));
  };
  const put = (x) => { if (laid.held < 0) return show("Choose a stone from the heap first."); if (!fits(laid.held, x)) return show("It would wobble there. A stone has to sit flat on whatever is under it, and not stick up above the wall."); list.push([laid.held, x]); laid.held = -1; dropped = performance.now(); if (sound.clack) sound.clack(); show(); };
  const off = () => { if (!list.length) return; laid.held = list.pop()[0]; show(); };
  const finish = async () => { const got = await post("walling", { layers: list, day: d.day }).catch(() => ({ ok: false, said: "The heap has slipped. Try that again." })); if (tab !== "walling" || !pic.isConnected) return; if (!got.ok) return show(got.said); laid = { key, list: [], held: -1, x: 0 }; content.scrollTop = 0; drawWalling().catch(() => {}); };
  const column = (e) => { const r = pic.getBoundingClientRect(), w = laid.held < 0 ? 1 : d.stones[laid.held][0]; return Math.max(0, Math.min(d.wide - w, Math.round((e.clientX - r.left) / r.width * W / S - w / 2))); };
  if (!d.done) { pic.onpointermove = (e) => { laid.x = column(e); }; pic.onclick = (e) => { laid.x = column(e); put(laid.x); }; pic.onkeydown = (e) => { const w = laid.held < 0 ? 1 : d.stones[laid.held][0]; if (e.key === "ArrowLeft") laid.x = Math.max(0, laid.x - 1); else if (e.key === "ArrowRight") laid.x = Math.min(d.wide - w, laid.x + 1); else if (e.key === "Enter" || e.key === " ") put(laid.x); else if (e.key === "Backspace") off(); else return; e.preventDefault(); }; }
  show(said); const r = d.result;
  fill(back, title, d.done ? null : el("p", {}, "Some of the wall at Far Field has fallen down. All of the stones are there, and all of them did fit."), pic, d.done ? [el("p", { className: "answer", role: "status" }, r.said), el("p", {}, `${r.cracks ? n(r.cracks, "crack") : "No cracks"}, and ${r.rubble ? `${n(r.rubble, "hole")} filled with rubble` : "no rubble"}. ${r.how === "poor" ? "It may not be there in the morning." : "It ought to stand."}`), d.judge ? el("p", { className: "quiet" }, link(d.judge), " came to look at it.") : null, el("p", { className: "quiet" }, "There will be another gap tomorrow.")]
    : [says, heapAt, under0, el("details", { className: "gap" }, el("summary", {}, "How to build a wall"), el("p", {}, "One on two, and two on one. Put the middle of a stone over the joint between the two underneath it. If the joints line up through three courses, that is a crack, and it shows in red."), el("p", {}, `A wall will stand with one crack in it, and up to ${d.loose} holes full of rubble. Any more than that, and it comes down in the night.`), el("p", {}, "You can put every stone back without either, but nobody will mind if you don’t."))],
    d.standing ? el("p", { className: "quiet gap" }, `There ${d.standing === 1 ? "is one length" : `are ${d.standing} lengths`} of your wall standing at Far Field.`) : null, tally);
  const began = performance.now(), snowy = state.snow > 3;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#cfe0e4"; c.fillRect(0, 0, W, H); c.fillStyle = snowy ? "#e9eeea" : "#b5c283"; c.beginPath(); c.moveTo(0, 92); c.quadraticCurveTo(110, 40, 220, 84); c.quadraticCurveTo(300, 104, W, 70); c.lineTo(W, H); c.lineTo(0, H); c.fill(); c.fillStyle = snowy ? "#dde4df" : "#96a85c"; c.fillRect(0, ground - 14, W, H);
    // Somebody is taking an interest.
    for (const [x, y, k] of [[70, 86, 0], [255, 96, 2], [318, 92, 4]]) { const nod = calm ? 0 : Math.max(0, Math.sin(now / 1300 + k)) * 3; c.strokeStyle = INK; c.lineWidth = 1.2; for (const l of [-6, 5]) { c.beginPath(); c.moveTo(x + l, y + 4); c.lineTo(x + l, y + 12); c.stroke(); } c.fillStyle = "#f4f0e4"; c.beginPath(); for (const [a, b, q] of [[-6, 0, 6], [0, -3, 7], [6, 0, 6], [0, 3, 6]]) { c.moveTo(x + a + q, y + b); c.arc(x + a, y + b, q, 0, 7); } c.fill(); c.fillStyle = "#3a3436"; c.beginPath(); c.ellipse(x - 13, y - 3 + nod, 4, 5, .3, 0, 7); c.fill(); }
    c.strokeStyle = "#8a5a3a"; c.lineWidth = 3; for (const x of [2, W - 2]) { c.beginPath(); c.moveTo(x, ground); c.lineTo(x, ground - d.high * S - 8); c.stroke(); } c.strokeStyle = "#fbf6e8"; c.lineWidth = 1.2; c.beginPath(); c.moveTo(2, ground - d.high * S - 1); c.lineTo(W - 2, ground - d.high * S - 1); c.stroke();     // two pegs and a piece of string, to show how high it goes
    const lately = dropped === null || calm ? 1 : Math.min(1, (now - dropped) / 160);
    now0.at.forEach(([i, x, y, w, h], k) => drawStone(c, x * S, ground - y * S - (k === now0.at.length - 1 ? (1 - lately) * 26 : 0), w, h, i, S));
    if (d.done) now0.grid.forEach((row, y) => row.forEach((v, x) => { if (v < 0) for (let i = 0; i < 9; i++) { c.fillStyle = STONES[(i + x) % 6]; c.strokeStyle = INK; c.lineWidth = .8; c.beginPath(); c.arc(x * S + 6 + (i % 3) * 9.5, ground - y * S - 6 - Math.floor(i / 3) * 9.5, 4.6, 0, 7); c.fill(); c.stroke(); } }));
    c.lineWidth = 3.4; c.strokeStyle = "#d8342a"; c.lineCap = "round"; for (const [x, y, run] of now0.cracks) { c.beginPath(); c.moveTo(x * S, ground - y * S - 3); for (let k = 1; k < run * 2; k++) c.lineTo(x * S + (k % 2 ? 2.5 : -2.5), ground - (y + k / 2) * S); c.lineTo(x * S, ground - (y + run) * S + 3); c.stroke(); }
    if (!d.done && laid.held >= 0) { const [w, h] = d.stones[laid.held], x = Math.min(laid.x, d.wide - w), good = fits(laid.held, x), y = Math.max(...now0.tops.slice(x, x + w)); c.globalAlpha = good ? .75 : .35; drawStone(c, x * S, ground - y * S, w, h, laid.held, S, true); c.globalAlpha = 1; if (!good) { c.strokeStyle = "#d8342a"; c.lineWidth = 2; c.strokeRect(x * S + 2, ground - (y + h) * S + 2, w * S - 4, h * S - 4); } }
    if (!d.done && document.activeElement === pic && laid.held < 0) { c.fillStyle = "#e0a93f"; c.fillRect(laid.x * S + 4, ground + 4, S - 8, 4); }
    requestAnimationFrame(paint);
  })(began);
}
