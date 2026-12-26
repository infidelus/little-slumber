/* The sheepdog, at Far Field. Seven sheep, one pen, and two and a half minutes (see slumber/sheep.py).
 * The first half of this knows about sheep, and nothing about pages, so that it can be tried out on its own. */
"use strict";

const PADDOCK = { wide: 372, high: 270, edge: 12 }, PEN = { deep: 52, half: 27, mouth: 18 };

/* Set everything out. The day's field comes from the village: where the pen is, where the trees are, and where the sheep were standing. */
function newTrial(d) {
  let seed = d.day * 7919 + 13;
  const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  return { pen: { x: PADDOCK.wide - 8 - PEN.deep, y: d.pen }, trees: d.trees, dice, time: 0, home: 0,
    dog: { x: 40, y: d.pen > 135 ? 40 : 230, vx: 0, vy: 0, down: false, face: 1 }, target: null,
    sheep: d.flock.map(([x, y], i) => ({ x, y, vx: 0, vy: 0, fear: 0, panic: 0, way: dice() * 6.28, odd: i === d.odd, home: false, face: dice() < .5 ? 1 : -1, n: i })) };
}

/* Is this inside the hurdles? The way in is on the left. */
const inPen = (t, x, y, room = 0) => x > t.pen.x - room && Math.abs(y - t.pen.y) < PEN.half + room;

/* Keep something in the field, and out of the trees and the hurdles. */
function keepOut(t, one, wasX, wasY, size) {
  for (const [x, y, r] of t.trees) { const dx = one.x - x, dy = one.y - y, far = Math.hypot(dx, dy) || 1, near = r + size; if (far < near) { one.x = x + dx / far * near; one.y = y + dy / far * near; } }
  if (inPen(t, one.x, one.y, size * .5)) { if (wasX <= t.pen.x - size * .5) { one.x = Math.min(one.x, t.pen.x - size * .5); one.vx = Math.min(0, one.vx); } else { one.y = t.pen.y + Math.sign(wasY - t.pen.y || 1) * (PEN.half + size * .5); one.vy = 0; } }
  one.x = Math.max(PADDOCK.edge, Math.min(PADDOCK.wide - PADDOCK.edge, one.x)); one.y = Math.max(PADDOCK.edge, Math.min(PADDOCK.high - PADDOCK.edge, one.y));
}

/* Once they are in, they shuffle up, and pretend that it was their idea. */
function trialHome(t, dt) {
  for (const s of t.sheep) if (s.home) { const to = [t.pen.x + PEN.deep - 10 - (s.slot % 3) * 15, t.pen.y + [0, -15, 15][Math.floor(s.slot / 3)]]; s.vx = (to[0] - s.x) * 2.5; s.vy = (to[1] - s.y) * 2.5; s.x += s.vx * dt; s.y += s.vy * dt; }
}

/* A sixtieth of a second in the life of a sheep. Returns how many have just gone in. */
function trialStep(t, dt = 1 / 60) {
  const dog = t.dog, was = t.home; t.time += dt;
  { // The dog goes where it is told, and lies down when it gets there.
    const dx = t.target ? t.target.x - dog.x : 0, dy = t.target ? t.target.y - dog.y : 0, far = Math.hypot(dx, dy), pace = far > 3 ? Math.min(128, far * 7) : 0, x = dog.x, y = dog.y;
    dog.vx += ((far ? dx / far : 0) * pace - dog.vx) * Math.min(1, dt * 9); dog.vy += ((far ? dy / far : 0) * pace - dog.vy) * Math.min(1, dt * 9);
    dog.x += dog.vx * dt; dog.y += dog.vy * dt; dog.down = Math.hypot(dog.vx, dog.vy) < 7; if (Math.abs(dog.vx) > 6) dog.face = Math.sign(dog.vx); keepOut(t, dog, x, y, 6);
  }
  const loose = t.sheep.filter(s => !s.home), reach = dog.down ? 50 : 76;
  for (const s of loose) {
    const dx = s.x - dog.x, dy = s.y - dog.y, far = Math.hypot(dx, dy) || 1, mine = reach * (s.odd ? .72 : 1); let ax = 0, ay = 0;
    if (far < mine) { const push = (1 - far / mine) * 330; ax += dx / far * push; ay += dy / far * push; s.fear = Math.min(1, s.fear + dt * 4); if (far < 30) s.panic = .6; } else s.fear = Math.max(0, s.fear - dt * .55);
    // Too close, and it is every sheep for itself, in whatever direction it was thinking of.
    s.panic = Math.max(0, s.panic - dt); if (s.panic) { ax += Math.cos(s.way) * 95; ay += Math.sin(s.way) * 95; }
    // The way in looks like a trap, because it is one. They will go in, but not at a stroll.
    const gx = t.pen.x - s.x, gy = s.y - t.pen.y; if (gx > 0 && gx < 26 && Math.abs(gy) < 34) { ax -= 20; ay += Math.sign(gy || 1) * 14; }
    // When they are worried, they would like to be in the middle of the others.
    const near = loose.filter(o => o !== s && Math.hypot(o.x - s.x, o.y - s.y) < 120);
    if (near.length) {
      const mx = near.reduce((n, o) => n + o.x, 0) / near.length - s.x, my = near.reduce((n, o) => n + o.y, 0) / near.length - s.y, m = Math.hypot(mx, my) || 1, pull = s.fear * (s.panic ? 0 : s.odd ? 10 : 55) * Math.min(1, m / 30);
      ax += mx / m * pull; ay += my / m * pull;
      for (const o of near) { const ox = s.x - o.x, oy = s.y - o.y, gap = Math.hypot(ox, oy) || 1; if (gap < 15) { ax += ox / gap * (15 - gap) * 14; ay += oy / gap * (15 - gap) * 14; } }
    }
    // Otherwise they wander about, after a better bit of grass.
    s.way += (t.dice() - .5) * dt * 9; const stroll = (1 - s.fear) * (s.odd ? 16 : 8); ax += Math.cos(s.way) * stroll; ay += Math.sin(s.way) * stroll;
    const shy = (v, most) => v < 26 ? (26 - v) * 7 : v > most - 26 ? -(v - most + 26) * 7 : 0; ax += shy(s.x, PADDOCK.wide); ay += shy(s.y, PADDOCK.high) * (s.x > t.pen.x - 20 && Math.abs(s.y - t.pen.y) < 60 ? 0 : 1);
    s.vx = (s.vx + ax * dt) * (1 - 1.9 * dt); s.vy = (s.vy + ay * dt) * (1 - 1.9 * dt);
    const pace = Math.hypot(s.vx, s.vy), most = 14 + 74 * s.fear; if (pace > most) { s.vx *= most / pace; s.vy *= most / pace; }
    const x = s.x, y = s.y; s.x += s.vx * dt; s.y += s.vy * dt; if (Math.abs(s.vx) > 3) s.face = Math.sign(s.vx);
    if (x <= t.pen.x && s.x > t.pen.x - 4 && s.vx > 0 && Math.abs(s.y - t.pen.y) < PEN.mouth) { s.home = true; s.fear = 0; s.slot = t.home++; } else keepOut(t, s, x, y, 7);
  }
  trialHome(t, dt);
  return t.home - was;
}

/* ---- what it looks like --------------------------------------------------------------------- */
function drawSheep(c, x, y, face, step, k = 1, down = false, odd = false, look = null) {
  c.save(); c.translate(x, y); c.scale(k * face, k); c.fillStyle = "#00000022"; c.beginPath(); c.ellipse(0, 5, 9, 2.6, 0, 0, 7); c.fill();
  c.strokeStyle = look && !look[2] ? "#b9ad93" : INK; c.lineWidth = 1.5; if (!down) for (const [l, s] of [[-4, 1], [-1.5, -1], [2, 1], [4.5, -1]]) { c.beginPath(); c.moveTo(l, 0); c.lineTo(l + step * s * 1.8, 5); c.stroke(); }
  c.strokeStyle = INK; c.fillStyle = look ? FLEECES[look[3]] : "#f6f2e6"; c.lineWidth = .9; c.beginPath(); for (const [a, b, r] of [[-5, -3, 3.8], [-1.5, -6, 4], [3, -5.5, 3.8], [5, -2.5, 3.2], [0, -1.5, 4.6]]) { c.moveTo(a + r, b); c.arc(a, b, r, 0, 7); } c.stroke(); c.fill();
  c.fillStyle = look ? SHEEPFACES[look[0]] : "#38333a"; c.beginPath(); c.ellipse(8.4, -5, 2.6, 3.4, -.4, 0, 7); if (look && look[0] !== 1) { c.lineWidth = .8; c.stroke(); } c.fill(); c.beginPath(); c.ellipse(6.2, -7.4, 2.2, 1, .4, 0, 7); c.fill(); c.fillStyle = look && look[0] !== 1 ? INK : "#fff"; c.beginPath(); c.arc(9, -5.8, .7, 0, 7); c.fill();
  if (odd) { c.strokeStyle = "#c8443a"; c.lineWidth = 1.7; c.beginPath(); c.moveTo(5.6, -3); c.lineTo(8, -1.2); c.stroke(); } c.restore();
}

function drawCollie(c, x, y, face, step, down) {
  c.save(); c.translate(x, y + (down ? 2 : 0)); c.scale(face, 1); c.fillStyle = "#00000022"; c.beginPath(); c.ellipse(0, down ? 3 : 5, 9, 2.4, 0, 0, 7); c.fill();
  c.strokeStyle = "#2b282c"; c.lineCap = "round"; c.lineWidth = 1.8; if (!down) for (const [l, s] of [[-5, 1], [-3, -1], [3, 1], [5, -1]]) { c.beginPath(); c.moveTo(l, 0); c.lineTo(l + step * s * 3, 5); c.stroke(); }
  c.lineWidth = 2.6; c.beginPath(); c.moveTo(-6, -1); c.quadraticCurveTo(-11, down ? 2 : 1, -13, down ? 2 : -3); c.stroke(); c.strokeStyle = "#fff"; c.lineWidth = 2; c.beginPath(); c.moveTo(-12.6, down ? 2 : -2); c.lineTo(-13, down ? 2 : -3); c.stroke();
  c.fillStyle = "#2b282c"; c.beginPath(); c.ellipse(0, -1, 7.5, 3.4, 0, 0, 7); c.fill(); c.fillStyle = "#fff"; c.beginPath(); c.ellipse(4.6, -1, 2.2, 3.2, .2, 0, 7); c.fill();
  c.fillStyle = "#2b282c"; c.beginPath(); c.ellipse(8.4, -4, 3.3, 2.8, 0, 0, 7); c.fill(); c.beginPath(); c.moveTo(6, -5); c.lineTo(5.6, -9); c.lineTo(8.6, -6.4); c.fill(); c.fillStyle = "#fff"; c.beginPath(); c.ellipse(11, -3.2, 2, 1.3, .1, 0, 7); c.fill(); c.restore();
}

/* The same seven on the big map, on the grass beside the wall, which is there to keep them out of the wheat. */
const flockSpot = (i, time) => { const slow = calm ? 0 : time / 9000, [x, y] = [60.5 + ((i * 3) % 7 + scatter(i, 3) * .7) * 1.9, 26.3 + scatter(i, 8) * 2.4]; return [(x + Math.sin(slow + i * 2.1) * .7) * CELL, (y + Math.cos(slow * .8 + i * 1.7) * .5) * CELL, Math.cos(slow + i * 2.1) < 0 ? -1 : 1]; };
function sheepAbout(c, time) { (world.flock || []).map((_, i) => [...flockSpot(i, time), world.ewes[i]]).sort((a, b) => a[1] - b[1]).forEach(([x, y, face, look]) => drawSheep(c, x, y, face, 0, .95, false, false, look)); }
const sheepUnder = (x, y) => { const i = (world.flock || []).findIndex((_, i) => { const [a, b] = flockSpot(i, performance.now()); return Math.hypot(a - x, b - 3 - y) < 10; }); return i < 0 ? null : { ewe: world.flock[i] }; };

async function drawSheepdog(said = "") {
  const d = await get("sheep"), entering = tab !== "sheep"; tab = "sheep"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "The sheepdog"), W = PADDOCK.wide, H = PADDOCK.high;
  const won = d.wins.filter(([, c]) => d.rosettes[c]).map(([, c]) => `${d.rosettes[c]} ${c}`), tally = d.days ? el("p", { className: "quiet gap" }, `${won.length ? `Rosettes so far: ${won.join(", ")}.` : "No rosettes so far."} ${d.record ? `Your best time is ${d.record} seconds.` : ""}`) : null;
  if (d.why) return fill(back, title, el("p", { className: "answer" }, `${d.why[0].toUpperCase()}${d.why.slice(1)}.`), el("p", {}, `There are seven sheep at Far Field: ${d.names.slice(0, -1).join(", ")} and ${d.names.at(-1)}. Come back when it is light, and ${d.dog} will help you to fetch them in.`), tally);

  const pic = el("canvas", { width: W * 2, height: H * 2, className: "bench trial", tabIndex: 0, role: "application", "aria-label": `Far Field, from above. The arrow keys tell ${d.dog} where to run, and the space bar means lie down.` }), c = pic.getContext("2d"); c.scale(2, 2);
  const says = el("p", { className: "answer", role: "status" }), clock = el("p", { className: "quiet" }), go = el("button", { className: "action" }, d.goes ? "Have another go" : "Come by!"), held = new Set();
  let trial = newTrial(d), running = false, over = false, wasSpeed = null, last = performance.now(), shown = "";
  const odd = d.names[d.odd], tell = (text) => { if (text !== shown) { shown = text; says.textContent = text; } };
  const time = () => { const left = Math.max(0, Math.ceil(d.limit - trial.time)); const text = `${trial.home} of 7 in the pen. ${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")} left.`; if (clock.textContent !== text) clock.textContent = text; };
  // The rest of the village waits, or it would be Thursday before you had finished.
  const hold = () => { if (state.speed) { wasSpeed = state.speed; post("speed", { speed: 0 }).catch(() => {}); } }, release = () => { if (wasSpeed) post("speed", { speed: wasSpeed }).catch(() => {}); wasSpeed = null; };
  const start = () => { trial = newTrial(d); running = true; over = false; held.clear(); hold(); go.textContent = "Start again"; tell(`Off you go. ${odd}, with the red collar, has ideas.`); pic.focus({ preventScroll: true }); pic.scrollIntoView({ block: "nearest" }); whistle(true); };
  const whistle = (up) => { if (sound.on && sound.audio) { sound.tone(up ? 1500 : 2300, 0, .22, .07, up ? 2400 : 1300); } };
  const finish = async () => {
    running = false; over = true; trial.target = null; const penned = trial.home, seconds = Math.max(1, Math.min(d.limit, Math.round(trial.time))); whistle(false);
    const got = await post("sheep", { penned, seconds, day: d.day }).catch(() => ({ ok: false, said: "Nobody was watching. Try that again." })); release(); if (!pic.isConnected || running) return;
    go.textContent = "Have another go"; tell(`${got.said}${penned === 7 ? ` That took ${seconds} seconds.` : ""}${got.rosette ? ` You get the ${got.rosette} rosette.` : ""}${got.record ? " It is your best so far." : ""}`); if (got.rosette) sound.crowd();
  };
  const at = (e) => { const r = pic.getBoundingClientRect(); trial.target = { x: Math.max(8, Math.min(W - 8, (e.clientX - r.left) / r.width * W)), y: Math.max(8, Math.min(H - 8, (e.clientY - r.top) / r.height * H)) }; };
  pic.onpointermove = (e) => { if (running && !held.size) at(e); }; pic.onpointerdown = (e) => { if (!running) return over ? null : start(); held.clear(); at(e); if (e.pointerType !== "mouse") pic.setPointerCapture(e.pointerId); };
  pic.addEventListener("touchmove", (e) => { if (running) e.preventDefault(); }, { passive: false });
  pic.onkeydown = (e) => { if (!/^Arrow|^ $|^Enter$/.test(e.key)) return; e.preventDefault(); if (!running) { if (e.key === "Enter" || e.key === " ") start(); return; } if (e.key === " ") { held.clear(); trial.target = null; } else if (e.key !== "Enter") held.add(e.key); };
  pic.onkeyup = (e) => { if (held.delete(e.key) && !held.size) trial.target = null; }; pic.onblur = () => held.clear();
  go.onclick = start; time(); tell(said || (d.goes ? d.best === 7 ? `Your best today is all seven, in ${d.seconds} seconds.` : `Your best today is ${d.best} out of 7.` : `This is ${d.dog}, who will run wherever you point, and lie down on getting there.`));
  fill(back, title, el("p", {}, "There are seven sheep to go in the pen, and you have two minutes. ", d.farmer ? [link(d.farmer), " has gone in for a cup of tea."] : null), pic, clock, says, el("div", { className: "row gap" }, go),
    el("details", { className: "gap" }, el("summary", {}, "How to work a dog"), el("p", {}, "Point to where you want the dog, or use the arrow keys, with the space bar for lie down. Sheep go directly away from a dog, so get behind them, which means on the side away from the pen."),
      el("p", {}, "Go gently. Worried sheep huddle together, which is what you want. If the dog gets too close they panic, and go in seven directions. When the dog lies down they forget about it."), el("p", {}, `${odd} is in the red collar today, doesn’t much care about the others, and may need fetching.`)),
    el("p", { className: "quiet gap" }, `The red rosette is for ${d.wins[0][0]} seconds or less, the blue for ${d.wins[1][0]}, and the yellow for getting them all in.`), tally);

  const snowy = state.snow > 3, began = performance.now();
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) { running = false; release(); return; }
    const gone = Math.max(0, Math.min(.05, (now - last) / 1000)); last = now;
    if (running) {
      if (held.size) trial.target = { x: trial.dog.x + ((held.has("ArrowRight") ? 1 : 0) - (held.has("ArrowLeft") ? 1 : 0)) * 40, y: trial.dog.y + ((held.has("ArrowDown") ? 1 : 0) - (held.has("ArrowUp") ? 1 : 0)) * 40 };
      const n = Math.max(1, Math.round(gone * 60)); for (let i = 0; i < n && gone; i++) if (trialStep(trial, gone / n)) { sound.clack(); const k = trial.sheep.filter(s => s.home).reduce((a, b) => a.slot > b.slot ? a : b); if (trial.home < 7) tell(`${d.names[k.n]} is in.`); }
      time(); if (trial.home === 7 || trial.time >= d.limit) finish();
    } else if (over && trial.home) trialHome(trial, gone);
    const t = trial, dog = t.dog; c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = snowy ? "#e6ecea" : "#a9ba6c"; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 90; i++) { const x = scatter(i, 1) * W, y = scatter(i, 2) * H; c.strokeStyle = snowy ? "#cfd9d8" : "#8fa257"; c.lineWidth = 1; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 1.5, y - 4); c.moveTo(x, y); c.lineTo(x + 2, y - 3.5); c.stroke(); }
    c.strokeStyle = "#8b8779"; c.lineWidth = 5; c.strokeRect(2.5, 2.5, W - 5, H - 5); c.strokeStyle = "#b9b4a4"; c.lineWidth = 2; c.setLineDash([7, 3]); c.strokeRect(2.5, 2.5, W - 5, H - 5); c.setLineDash([]);
    const px = t.pen.x, py = t.pen.y, h = PEN.half; c.fillStyle = snowy ? "#d9d3bd" : "#c9b878"; c.fillRect(px, py - h, PEN.deep, h * 2); c.lineCap = "round";
    const hurdle = (a, b, e, f) => { c.strokeStyle = INK; c.lineWidth = 4.2; c.beginPath(); c.moveTo(a, b); c.lineTo(e, f); c.stroke(); c.strokeStyle = "#a9794a"; c.lineWidth = 2.4; c.stroke(); };
    hurdle(px, py - h, px + PEN.deep, py - h); hurdle(px + PEN.deep, py - h, px + PEN.deep, py + h); hurdle(px, py + h, px + PEN.deep, py + h); hurdle(px, py - h, px, py - PEN.mouth); hurdle(px, py + h, px, py + PEN.mouth);
    const things = [...t.sheep.map(s => [s.y, () => { drawSheep(c, s.x, s.y, s.face, running && Math.hypot(s.vx, s.vy) > 9 ? Math.sin(now / 55 + s.n) : 0, 1, false, s.odd); }]), [dog.y, () => drawCollie(c, dog.x, dog.y, dog.face, dog.down ? 0 : Math.sin(now / 45), dog.down)],
      ...t.trees.map(([x, y, r]) => [y + r * .5, () => { c.fillStyle = "#00000022"; c.beginPath(); c.ellipse(x + 3, y + r * .7, r * 1.05, r * .5, 0, 0, 7); c.fill(); c.fillStyle = "#7a5638"; c.fillRect(x - 2.5, y, 5, r * .8); c.fillStyle = snowy ? "#dfe8e6" : "#5f8a4c"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.arc(x, y - r * .3, r, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#ffffff2e"; c.beginPath(); c.arc(x - r * .3, y - r * .6, r * .45, 0, 7); c.fill(); }])];
    things.sort((a, b) => a[0] - b[0]).forEach(([, draw]) => draw());
    if (running && t.target && !dog.down) { c.strokeStyle = "#fffbe8"; c.lineWidth = 1.4; c.beginPath(); c.arc(t.target.x, t.target.y, 5, 0, 7); c.stroke(); }
    if (!running && !over) { c.fillStyle = "#1c2f2bcc"; c.beginPath(); c.roundRect(W / 2 - 82, H - 40, 164, 26, 5); c.fill(); c.fillStyle = "#fffbe8"; c.font = "15px Alegreya, Georgia, serif"; c.textAlign = "center"; c.fillText(`${d.dog} is waiting`, W / 2, H - 22); }
    requestAnimationFrame(paint);
  })(began);
}
