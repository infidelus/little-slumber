/* Autumn leaves, on the map and at the end of a broom. How many there are, and what is asleep in the heap, comes from slumber/sweeping.py. */
"use strict";

const TURNED = ["#c9742f", "#b5532c", "#d9a441", "#a8432f", "#c98b3a", "#8f7a35"];
function smallLeaf(c, x, y, turn, colour, size = 2.4) { c.save(); c.translate(x, y); c.rotate(turn); c.fillStyle = colour; c.beginPath(); c.moveTo(-size * 1.3, 0); c.quadraticCurveTo(0, -size * 1.1, size * 1.3, 0); c.quadraticCurveTo(0, size * 1.1, -size * 1.3, 0); c.fill(); c.restore(); }
function heapOn(c, size, seed = 1) {
  const w = 17 * size, h = 11 * size; c.save(); c.fillStyle = "#00000028"; c.beginPath(); c.ellipse(0, 1, w * 1.15, 3.4 * size + 1, 0, 0, 7); c.fill(); c.fillStyle = "#a35f2c"; c.beginPath(); c.moveTo(-w, 1); c.bezierCurveTo(-w * .7, -h * 1.1, w * .5, -h * 1.5, w, 1); c.closePath(); c.fill();
  for (let i = 0; i < 60 * size; i++) { const x = (scatter(i, seed, 61) - .5) * 2, y = scatter(i, seed, 62) * (1 - x * x) * h * .95; smallLeaf(c, x * w, 1 - y, scatter(i, seed, 63) * 6, TURNED[i % 6], 2.5); } c.restore();
}

let underTrees = null;                                             // where they land: within a few steps of a tree
function leafyPlaces() {
  if (underTrees) return underTrees; underTrees = []; const rows = world.map;
  rows.forEach((row, y) => [...row].forEach((tile, x) => { if (tile !== "T") return; const alone = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([a, b]) => (rows[y + b] || "")[x + a] === "T").length < 3; if (!alone) return; for (let i = 0; i < 14; i++) { const a = scatter(x * 9 + i, y, 64) * 6.3, r = .5 + scatter(x, y * 9 + i, 65) * 2.7, lx = x + .5 + Math.cos(a) * r, ly = y + 1 + Math.sin(a) * r * .7; if (".g,#T^".includes((rows[Math.floor(ly)] || "")[Math.floor(lx)] || "~")) underTrees.push([lx * CELL, ly * CELL, a, i, x, y]); } })); return underTrees;
}
function leavesAbout(c) {
  const d = state.leaves; if (!d) return; const tidy = d.heaps.length ? .55 : 1;
  for (const [x, y, turn, i] of leafyPlaces()) if (scatter(x, y, 66) < d.much * tidy) smallLeaf(c, x, y, turn, TURNED[(i + Math.floor(turn * 3)) % 6]);
  d.heaps.forEach(([x, y, size], n) => { c.save(); c.translate((x + .5) * CELL, (y + .8) * CELL); heapOn(c, size, n + 1); c.restore(); });
}
/* The ones that are still on their way down. */
function leavesFalling(c, time) {
  const d = state.leaves; if (!d || calm || !state.speed) return; const all = leafyPlaces(), many = Math.min(all.length, Math.round(26 * d.much * (d.windy ? 3 : 1)));
  for (let n = 0; n < many; n++) { const long = 5200 / (d.windy ? 1.7 : 1), turn = Math.floor(time / long + n * .37), k = (time / long + n * .37) % 1, [x, y] = all[Math.floor(scatter(n, turn % 997, 67) * all.length)], blow = d.windy ? 70 : 9; c.globalAlpha = Math.min(1, (1 - k) * 5, k * 6); smallLeaf(c, x - blow * (1 - k) + Math.sin(k * 9 + n) * 6, y - 34 * (1 - k), k * 7 + n, TURNED[n % 6], 2.6); } c.globalAlpha = 1;
}
const heapUnder = (x, y) => state.leaves && state.leaves.heaps.some(([a, b, size]) => Math.abs((a + .5) * CELL - x) < 18 * size && y < (b + .8) * CELL + 4 && y > (b + .8) * CELL - 15 * size) ? { heap: true } : null;
/* Bits going up in the air, for somebody who has just landed at 0, 0. */
const scattering = (c, k) => { for (let i = 0; i < 12; i++) { const a = Math.PI * (1 + (i + .5) / 12), r = 6 + k * 15; c.globalAlpha = 1 - k; smallLeaf(c, Math.cos(a) * r, Math.sin(a) * r + k * k * 12, i + k * 5, TURNED[i % 6], 2); } c.globalAlpha = 1; };

const YARD = { w: 372, h: 270, heap: [292, 196], round: 46, many: 150, secs: 60, broom: 25, edge: 20 };
async function drawSweeping(said = "", known = null) {
  const d = known || await get("sweeping"), entering = tab !== "sweeping"; tab = "sweeping"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The leaves")], tally = d.goes ? el("p", { className: "quiet gap" }, `The most that you have had in the heap is ${d.best} leaves in a hundred.${d.met ? ` You have met ${d.met === 1 ? "a hedgehog" : `${d.met} hedgehogs`}.` : ""}`) : null;
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said), failed = () => ({ ok: false, said: "The wind took that. Try again." });
  if (!d.open && !d.heap) return fill(head, says, el("p", {}, "They are all still on the trees, or else they have all been cleared up. They come down in October and November, and there are most of them in the first week of November."), tally);
  const { w: W, h: H, heap: [hx, hy], round, many, secs } = YARD, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench", tabIndex: 0, role: "img", "aria-label": "A corner of the green, with leaves all over it, and a ring of string to sweep them into" }), c = pic.getContext("2d"); pic.style.touchAction = "none";
  const lying = Array.from({ length: many }, (_, i) => { let x, y; do { x = 22 + Math.random() * (W - 44); y = 22 + Math.random() * (H - 44); } while (Math.hypot(x - hx, y - hy) < round + 8); return { x, y, vx: 0, vy: 0, turn: Math.random() * 6, colour: TURNED[i % 6] }; });
  const inHeap = (l) => Math.hypot(l.x - hx, l.y - hy) < round, held = new Set(); let broom = [80, 130], want = null, running = false, left = secs, last = performance.now(), gust = 0, nextGust = 14, blowing = [0, 0], over = false, burst = 0, hog = 0, down = false;
  const count = () => Math.round(lying.filter(inHeap).length / many * 100), score = el("p", { "aria-live": "off" }), start = el("button", { className: "action", onclick: () => begin() }, d.goes ? "Have another go" : "Take the broom"), look = el("button", { className: "action", onclick: () => poke("look") }, "Look for hedgehogs"), jump = el("button", { className: "action plain", onclick: () => poke("jump") }, "Jump in it"), again = el("button", { className: "action plain", onclick: () => begin() }, "Have another go"), row = el("div", { className: "row" });
  const buttons = (now) => row.replaceChildren(...(now ? [now.looked ? null : look, jump, d.open ? again : null] : [start]).filter(Boolean)); buttons(d.heap);
  const tell = (text) => { says.hidden = !text; says.textContent = text; };
  const begin = () => { if (over || d.heap) return drawSweeping("", { ...d, heap: null }).then(() => { const b = content.querySelector(".row .action"); if (b) b.click(); }); running = true; left = secs; row.replaceChildren(); tell(""); last = performance.now(); pic.focus({ preventScroll: true }); pic.scrollIntoView({ block: "nearest" }); };
  const finish = async () => { running = false; over = true; const got = await post("sweeping", { do: "finish", swept: count() }).catch(failed); if (!pic.isConnected) return; tell(`${count()} in a hundred. ${got.said}${got.record ? " That’s your best yet." : ""}`); if (got.ok) buttons(got.heap); else buttons(null); };
  const poke = async (what) => { const got = await post("sweeping", { do: what }).catch(failed); if (!pic.isConnected) return; tell(got.said); if (!got.ok) return; if (got.hedgehog) hog = performance.now(); if (what === "jump") { burst = performance.now(); sound.snap(); if (!d.heap || over) for (const l of lying) if (inHeap(l)) { const a = Math.random() * 6.3, r = 60 + Math.random() * 260; l.vx = Math.cos(a) * r; l.vy = Math.sin(a) * r; } d.heap = null; over = true; } buttons(got.heap); };
  if (d.heap) { lying.forEach((l, i) => { if (i < many * d.heap.swept / 100) { const a = Math.random() * 6.3, r = Math.sqrt(Math.random()) * (round - 6); l.x = hx + Math.cos(a) * r; l.y = hy + Math.sin(a) * r; } }); over = true; }
  const point = (e) => { const r = pic.getBoundingClientRect(); return [(e.clientX - r.left) * W / r.width, (e.clientY - r.top) * H / r.height]; };
  pic.onpointermove = (e) => { want = point(e); }; pic.onpointerdown = (e) => { if (e.pointerType !== "mouse") broom = point(e); want = point(e); down = true; pic.setPointerCapture(e.pointerId); }; pic.onpointerup = pic.onpointercancel = () => { down = false; };
  pic.onkeydown = (e) => { if (!/^Arrow|^ $/.test(e.key)) return; e.preventDefault(); if (e.key !== " ") want = null; held.add(e.key); }; pic.onkeyup = (e) => held.delete(e.key); pic.onblur = () => { held.clear(); down = false; };
  fill(head, el("p", {}, `Sweep the leaves into the ring before the light goes. You have a minute, and the wind has its own ideas. The broom sweeps while you hold the mouse button down, or drag a finger, and otherwise it is up in the air. With the keyboard, use the arrow keys, and hold the space bar to lift it.`), pic, score, says, row, theTrick("The broom pushes leaves away from it on every side. So lift it up, take it round behind them, and put it down on the far side from the ring.", "Once they’re in the ring, the wind hardly moves them. The broom does, so stop at the string.", "Start with whatever’s furthest away, and collect the rest on the way in."), tally);
  const began = performance.now(), paint = (now) => {
    if (!pic.isConnected && now - began > 1000) return; const dt = Math.min(.05, (now - last) / 1000); last = now; const was = broom;
    if (running) {
      left -= dt; if (want) { const dx = want[0] - broom[0], dy = want[1] - broom[1], far = Math.hypot(dx, dy), go = Math.min(far, 520 * dt); if (far > .1) broom = [broom[0] + dx / far * go, broom[1] + dy / far * go]; }
      const kx = held.has("ArrowRight") - held.has("ArrowLeft"), ky = held.has("ArrowDown") - held.has("ArrowUp"); if (kx || ky) broom = [broom[0] + kx * 230 * dt, broom[1] + ky * 230 * dt]; broom = [Math.max(6, Math.min(W - 6, broom[0])), Math.max(8, Math.min(H - 6, broom[1]))];
      nextGust -= dt; if (nextGust < 0) { nextGust = 11 + Math.random() * 7; gust = 1.1; const a = Math.random() * 6.3; blowing = [Math.cos(a) * 60, Math.sin(a) * 42]; } if (left <= 0) finish();
    }
    const sweeping = down || !want && !held.has(" "); gust = Math.max(0, gust - dt); const speed = dt ? [(broom[0] - was[0]) / dt, (broom[1] - was[1]) / dt] : [0, 0];
    for (const l of lying) {
      if (running && sweeping) { const dx = l.x - broom[0], dy = l.y - broom[1], far = Math.hypot(dx, dy) || 1; if (far < YARD.broom) { const push = YARD.broom - far; l.x += dx / far * push * .7; l.y += dy / far * push * .7; l.vx = speed[0] * .55 + dx / far * 14; l.vy = speed[1] * .55 + dy / far * 14; } }
      const safe = inHeap(l); if (gust && running) { const k = (safe ? .12 : 1) * dt * 3.2; l.vx += blowing[0] * k * (.5 + l.turn / 6); l.vy += blowing[1] * k * (.5 + l.turn / 6); }
      const slow = Math.exp(-dt * (safe && !burst ? 11 : 4.5)); l.vx *= slow; l.vy *= slow; l.x += l.vx * dt; l.y += l.vy * dt; l.turn += (l.vx + l.vy) * dt * .02; const E = YARD.edge; if (l.x < E || l.x > W - E) { l.x = Math.max(E, Math.min(W - E, l.x)); l.vx *= -.4; } if (l.y < E || l.y > H - E) { l.y = Math.max(E, Math.min(H - E, l.y)); l.vy *= -.4; }
    }
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#a3a35e"; c.fillRect(0, 0, W, H); c.strokeStyle = "#8d8e4c"; c.lineWidth = 1.2; for (let i = 0; i < 90; i++) { const x = scatter(i, 1, 68) * W, y = scatter(i, 2, 68) * H; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 1.6, y - 5); c.stroke(); }
    c.setLineDash([6, 5]); c.strokeStyle = "#fbf6e8"; c.lineWidth = 2; c.beginPath(); c.arc(hx, hy, round, 0, 7); c.stroke(); c.setLineDash([]); if (over && d.heap || over && !burst) { c.save(); c.translate(hx, hy + 22); c.scale(2.5, 2.5); heapOn(c, Math.max(.25, count() / 100), 3); c.restore(); }
    for (const l of lying) if (!(over && !burst && inHeap(l))) smallLeaf(c, l.x, l.y, l.turn, l.colour, 5);
    if (hog) { const k = Math.min(1, (now - hog) / 5200), x = hx - 20 - k * (hx + 20); c.save(); c.translate(x, hy + 26 + (calm ? 0 : -Math.abs(Math.sin(k * 60)) * 1.4)); c.scale(1.7, 1.7); hedgehogOn(c); c.restore(); if (k === 1) hog = 0; }
    if (running) { if (!sweeping) { c.fillStyle = "#00000030"; c.beginPath(); c.ellipse(broom[0], broom[1] + 10, 17, 4, 0, 0, 7); c.fill(); } c.save(); c.translate(broom[0], broom[1] - (sweeping ? 0 : 13)); c.strokeStyle = INK; c.lineCap = "round"; c.lineWidth = 5; c.beginPath(); c.moveTo(0, -4); c.lineTo(20, -52); c.stroke(); c.strokeStyle = "#c39a5c"; c.lineWidth = 2.8; c.stroke(); c.lineWidth = 1.2; c.strokeStyle = INK; c.fillStyle = "#8a5f33"; c.beginPath(); c.moveTo(-6, -9); c.lineTo(8, -9); c.lineTo(23, 9); c.lineTo(-23, 9); c.closePath(); c.fill(); c.stroke(); c.strokeStyle = "#5f3f22"; for (let i = -2; i <= 2; i++) { c.beginPath(); c.moveTo(i * 2.6 + 1, -7); c.lineTo(i * 8.6, 8); c.stroke(); } c.restore(); }
    if (gust && running && !calm) { c.strokeStyle = `rgba(255,255,255,${gust * .5})`; c.lineWidth = 1.6; const a = Math.atan2(blowing[1], blowing[0]); for (let i = 0; i < 9; i++) { const x = scatter(i, 3, 69) * W + (1.1 - gust) * blowing[0] * 2, y = scatter(i, 4, 69) * H + (1.1 - gust) * blowing[1] * 2; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * 30, y + Math.sin(a) * 30); c.stroke(); } }
    if (running) { c.fillStyle = `rgba(30,30,70,${(1 - left / secs) * .34})`; c.fillRect(0, 0, W, H); }
    score.textContent = running ? `${count()} in a hundred. ${Math.ceil(left)} seconds of daylight left.` : over ? "" : "The gardener has gone for tea, and has left the broom."; score.hidden = !score.textContent; requestAnimationFrame(paint);
  }; requestAnimationFrame(paint);
}
function hedgehogOn(c) { c.save(); c.strokeStyle = INK; c.lineWidth = .8; c.fillStyle = "#d9b98c"; c.beginPath(); c.moveTo(-5, -5); c.quadraticCurveTo(-11, -3, -11.6, -.6); c.lineTo(-4, 0); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#6b4a2f"; c.beginPath(); c.moveTo(-6, 0); for (let i = 0; i <= 14; i++) { const a = Math.PI + i / 14 * Math.PI, r = i % 2 ? 9.6 : 7.6; c.lineTo(1 + Math.cos(a) * r, Math.sin(a) * r * .95); } c.closePath(); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(-11.6, -.9, 1, 0, 7); c.arc(-7.6, -2.8, .7, 0, 7); c.fill(); c.restore(); }
