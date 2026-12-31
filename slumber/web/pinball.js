/* Quiet Please. It's a pinball table, and it's three in the morning. The first half of this is how the ball goes, and the second half is what it looks like. */
"use strict";

const PIN = { w: 372, h: 560, r: 7, slope: 560, quick: 980, lane: 346, floor: 522, mid: 174,
  beds: [[108, 146], [240, 146], [174, 206], [88, 256], [260, 256]], bed: 25, hush: [[144, 84], [174, 84], [204, 84]],
  candles: [[17, 306], [17, 334], [17, 362], [331, 306], [331, 334], [331, 362]],
  bats: [{ x: 111, y: 492, way: 1 }, { x: 237, y: 492, way: -1 }], long: 53, down: .5, up: -.5, swing: 17, kind: 9 };
/* Everything that it can bounce off, as lines: from, to, how bouncy it is, and what it's for. */
const PIN_WALLS = (() => {
  const all = [], add = (x1, y1, x2, y2, bounce = .45, kind = "") => all.push({ x1, y1, x2, y2, bounce, kind }), both = (x1, y1, x2, y2, bounce, kind) => { add(x1, y1, x2, y2, bounce, kind); add(348 - x1, y1, 348 - x2, y2, bounce, kind); };
  for (let i = 0; i < 26; i++) { const a = Math.PI + i * Math.PI / 26, b = Math.PI + (i + 1) * Math.PI / 26; add(186 + 172 * Math.cos(a), 186 + 172 * Math.sin(a), 186 + 172 * Math.cos(b), 186 + 172 * Math.sin(b), .3); }
  add(14, 186, 14, 560); add(334, 214, 334, 560); add(358, 186, 358, 560); both(32, 410, 32, 450); both(32, 450, 111, 492); both(14, 372, 23, 388, .3); both(23, 388, 14, 402, .3); add(14, 196, 36, 226, .4); add(36, 226, 14, 244, .4);
  both(60, 384, 60, 432, .4); both(60, 432, 98, 453, .4); both(60, 384, 98, 453, .5, "sling"); for (const x of [129, 159, 189, 219]) add(x, 74, x, 94, .4);
  return all;
})();

function newPinball() { return { ball: null, balls: 3, score: 0, times: 1, awake: PIN.beds.map(() => false), out: PIN.candles.map(() => false), hush: [false, false, false], turn: [PIN.down, PIN.down], pull: 0, lanes: 0, extra: false, nudges: 0, tilt: false, still: 0, free: 0, saved: false, over: false, t: 0, news: [] }; }
function servePinball(g, again = false) { g.ball = { x: PIN.lane, y: PIN.floor - PIN.r, vx: 0, vy: 0, lane: true }; g.pull = 0; g.free = PIN.kind; g.saved = again; g.nudges = 0; g.tilt = false; g.still = 0; }

/* Push the ball off something round, which might be the end of a line. */
function pinOff(b, x, y, reach, bounce, sx = 0, sy = 0) {
  const dx = b.x - x, dy = b.y - y, far = Math.hypot(dx, dy); if (far >= reach || !far) return 0; const nx = dx / far, ny = dy / far, into = (b.vx - sx) * nx + (b.vy - sy) * ny; b.x = x + nx * reach; b.y = y + ny * reach;
  if (into >= 0) return .001; b.vx -= (1 + bounce) * into * nx; b.vy -= (1 + bounce) * into * ny; return -into;
}
const pinNear = (b, x1, y1, x2, y2) => { const dx = x2 - x1, dy = y2 - y1, k = Math.max(0, Math.min(1, ((b.x - x1) * dx + (b.y - y1) * dy) / (dx * dx + dy * dy))); return [x1 + dx * k, y1 + dy * k]; };
const pinBat = (bat, turn) => [bat.x + bat.way * PIN.long * Math.cos(turn), bat.y + PIN.long * Math.sin(turn)];

/* A very small bit of time. "keys" is { left, right, pull }. What happened goes in g.news, for whoever is drawing it. */
function pinStep(g, dt, keys) {
  g.t += dt; const b = g.ball; const turned = [0, 0];
  PIN.bats.forEach((bat, i) => { const held = !g.tilt && (i ? keys.right : keys.left), want = held ? PIN.up : PIN.down, was = g.turn[i], by = PIN.swing * dt; g.turn[i] = was < want ? Math.min(want, was + by) : Math.max(want, was - by); turned[i] = (g.turn[i] - was) / dt; });
  if (!b) return; const points = (n) => { if (!g.tilt) g.score = Math.min(9999990, g.score + n * g.times); };
  const waiting = b.lane && b.y >= PIN.floor - PIN.r - .5 && Math.abs(b.vy) < 30;
  if (waiting) { b.x = PIN.lane; b.vx = b.vy = 0; if (keys.pull) { g.pull = Math.min(1, g.pull + dt / 1.1); b.y = PIN.floor - PIN.r; } else if (g.pull > .04) { b.vy = -(430 + 560 * g.pull); b.y -= 2; g.pull = 0; g.news.push(["off"]); } return; }
  if (!b.lane) g.free -= dt; b.vy += PIN.slope * dt; const speed = Math.hypot(b.vx, b.vy); if (speed > PIN.quick) { b.vx *= PIN.quick / speed; b.vy *= PIN.quick / speed; } b.x += b.vx * dt; b.y += b.vy * dt;
  if (b.lane) { if (b.x < 322) b.lane = false; else if (b.y > PIN.floor - PIN.r) { b.y = PIN.floor - PIN.r; b.vy = 0; } }
  for (const w of PIN_WALLS) {
    const [x, y] = pinNear(b, w.x1, w.y1, w.x2, w.y2), hit = pinOff(b, x, y, PIN.r + 1, w.bounce); if (hit < 1) continue;
    if (w.kind && hit > 40 && !g.tilt) { const side = w.x1 < PIN.mid ? 1 : -1; b.vx += side * 210; b.vy -= 120; points(10); g.news.push(["sling", side < 0 ? 1 : 0]); } else if (hit > 160) g.news.push(["tap", hit]);
  }
  if (!b.lane) { const [x, y] = pinNear(b, 334, 214, 358, 176); pinOff(b, x, y, PIN.r + 1, .4); }                           // the little gate at the top of the lane, which only opens one way
  PIN.bats.forEach((bat, i) => { const end = pinBat(bat, g.turn[i]), [x, y] = pinNear(b, bat.x, bat.y, end[0], end[1]), spin = turned[i] * bat.way; pinOff(b, x, y, PIN.r + 6, .32, -spin * (y - bat.y), spin * (x - bat.x)); });
  PIN.beds.forEach(([x, y], i) => {
    const hit = pinOff(b, x, y, PIN.r + PIN.bed, .5); if (!hit || g.tilt) return; const dx = b.x - x, dy = b.y - y, far = Math.hypot(dx, dy), out = (b.vx * dx + b.vy * dy) / far; if (out < 330) { b.vx += dx / far * (330 - out); b.vy += dy / far * (330 - out); }
    points(g.awake[i] ? 100 : 500); g.news.push(["bed", i, !g.awake[i]]); g.awake[i] = true;
    if (g.awake.every(Boolean)) { points(5000); g.lanes++; g.awake = g.awake.map(() => false); g.news.push(["lane"]); }
  });
  PIN.candles.forEach(([x, y], i) => { if (g.out[i] || g.tilt || Math.abs(b.y - y) > 14 || Math.abs(b.x - x) > PIN.r + 5) return; g.out[i] = true; points(250); g.news.push(["candle", i]); if (g.out.every(Boolean)) { points(3000); g.out = g.out.map(() => false); const more = !g.extra; if (more) { g.extra = true; g.balls++; } g.news.push(["dark", more]); } });
  PIN.hush.forEach(([x, y], i) => { if (g.hush[i] || g.tilt || Math.hypot(b.x - x, b.y - y) > 12) return; g.hush[i] = true; points(300); g.news.push(["hush", i]); if (g.hush.every(Boolean)) { g.hush = [false, false, false]; g.times = Math.min(5, g.times + 1); points(1000); g.news.push(["times", g.times]); } });
  g.still = Math.hypot(b.vx, b.vy) < 14 && !b.lane ? g.still + dt : 0; if (g.still > 2.5 && !keys.left && !keys.right) { b.vx = (b.x < PIN.mid ? 1 : -1) * 90; b.vy = -260; g.still = 0; }      // it's stuck, so somebody has leant on the table
  if (b.y > PIN.h + 20 || !(b.x > -20 && b.x < 400 && b.y > -40)) { g.ball = null; if (g.free > 0 && !g.saved && !g.tilt) { servePinball(g, true); g.news.push(["saved"]); return; } g.balls--; g.news.push(["gone"]); if (g.balls < 1) { g.over = true; g.news.push(["over"]); } }
}
/* A shove. Two of them are all right, and the third isn't. */
function pinShove(g, way) { if (!g.ball || g.ball.lane || g.tilt) return; g.nudges++; g.ball.vx += way * 95; g.ball.vy -= 130; if (g.nudges > 2) { g.tilt = true; g.news.push(["tilt"]); } else g.news.push(["shove"]); }

/* The part of the table that never changes. */
function paintPinTable(c) {
  const line = (k, w, ...p) => { c.strokeStyle = k; c.lineWidth = w; c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.stroke(); }, dice = scatter;
  c.lineCap = "round"; c.fillStyle = "#5b3a24"; c.fillRect(0, 0, PIN.w, PIN.h); const sky = c.createLinearGradient(0, 0, 0, PIN.h); sky.addColorStop(0, "#1c2450"); sky.addColorStop(.62, "#34427a"); sky.addColorStop(1, "#26345f");
  c.beginPath(); c.arc(186, 186, 172, Math.PI, 0); c.lineTo(358, 560); c.lineTo(14, 560); c.closePath(); c.save(); c.clip(); c.fillStyle = sky; c.fillRect(0, 0, PIN.w, PIN.h);
  for (let i = 0; i < 70; i++) { c.fillStyle = i % 5 ? "#ffffff66" : "#fff3c4cc"; c.beginPath(); c.arc(14 + dice(i, 3) * 344, 14 + dice(i, 8) * 330, .7 + dice(i, 5) * .9, 0, 7); c.fill(); }
  c.fillStyle = "#f5ecc4"; c.beginPath(); c.arc(62, 128, 17, 0, 7); c.fill(); c.fillStyle = "#1f2a58"; c.beginPath(); c.arc(70, 123, 14, 0, 7); c.fill();
  for (const [x, y, w, h] of [[24, 400, 52, 40], [82, 380, 48, 46], [138, 396, 60, 40], [204, 376, 50, 50], [262, 398, 64, 40]]) { c.fillStyle = "#1b2547"; c.fillRect(x, y, w, 180); c.beginPath(); c.moveTo(x - 6, y); c.lineTo(x + w / 2, y - h * .7); c.lineTo(x + w + 6, y); c.fill(); c.fillRect(x + w * .7, y - h * .8, 7, 24); c.fillStyle = "#2a3765"; for (const i of [.2, .62]) c.fillRect(x + w * i, y + 16, 10, 12); }
  c.fillStyle = "#141d3a"; c.fillRect(334, 214, 24, 346); c.restore();
  c.fillStyle = "#c0432f"; c.strokeStyle = "#f3d98a"; c.lineWidth = 2; for (const s of [0, 1]) { const X = (x) => s ? 348 - x : x; c.beginPath(); c.moveTo(X(60), 384); c.lineTo(X(60), 432); c.lineTo(X(98), 453); c.closePath(); c.fill(); c.stroke(); }
  for (const w of PIN_WALLS) if (!w.kind) line("#d9b25a", 3.4, [w.x1, w.y1], [w.x2, w.y2]); line("#e9e2cf", 2, [334, 214], [354, 182]);
  c.textAlign = "center"; c.fillStyle = "#f3d98a"; c.font = "22px Fell, Georgia, serif"; c.fillText("Quiet Please", 174, 326); c.font = "italic 13px Fell, Georgia, serif"; c.fillStyle = "#c9d2ee"; c.fillText("People are trying to sleep", 174, 344);
}

async function drawPinball(said = "") {
  const d = await get("pinball"), entering = tab !== "pinball"; tab = "pinball"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  await Promise.all(["22px Fell", "italic 13px Fell"].map(f => document.fonts.load(f))).catch(() => {});
  const K = 2, pic = el("canvas", { className: "pintable", width: PIN.w * K, height: PIN.h * K, tabIndex: 0, role: "application", "aria-label": "A pinball table. Hold the down arrow and let go to send the ball off. The left and right arrows are the bats, and the up arrow gives it a shove." }), c = pic.getContext("2d");
  const back = el("canvas", { width: PIN.w * K, height: PIN.h * K }), bc = back.getContext("2d"); bc.scale(K, K); paintPinTable(bc);
  /* Everybody in bed, twice: once with their eyes shut, and once without. */
  const faces = d.beds.map(p => [true, false].map(shut => {
    const f = el("canvas", { width: 120, height: 120 }), q = f.getContext("2d"); q.scale(2, 2); q.beginPath(); q.arc(30, 30, 24, 0, 7); q.save(); q.clip(); q.fillStyle = shut ? "#41508c" : "#f6d66f"; q.fillRect(0, 0, 60, 60); q.fillStyle = shut ? "#c9d2ee" : "#fffaf0"; q.beginPath(); q.ellipse(30, 27, 19, 14, 0, 0, 7); q.fill();
    const who = figures.get(p.id), mine = state.you; state.you = null; try { if (who) bustOf(q, { ...who, x: 0, y: 0, moving: false, hat: "no hat at all", shut }, 30, 49, 5.2); } finally { state.you = mine; } q.fillStyle = shut ? "#7a5a9a" : "#a86fb8"; q.fillRect(0, 45, 60, 20); q.fillStyle = "#ffffff40"; for (let i = 0; i < 5; i++) q.fillRect(4 + i * 12, 45, 5, 20); q.restore(); q.strokeStyle = shut ? "#8a97c9" : "#fff3c4"; q.lineWidth = 3; q.beginPath(); q.arc(30, 30, 24, 0, 7); q.stroke(); return f;
  }));
  let g = newPinball(), keys = { left: false, right: false, pull: false }, lit = [-9, -9, -9, -9, -9], slung = [-9, -9], going = false, last = 0, easy = false; g.balls = 3; servePinball(g);
  const says = el("p", { className: "answer pinsays", role: "status" }, said || "Everybody’s asleep. Pull the spring back, and let go."), score = el("strong"), rest = el("span"), again = el("button", { className: "action", hidden: true, onclick: () => { g = newPinball(); servePinball(g); again.hidden = true; says.textContent = "They’ve all gone back to sleep."; pic.focus({ preventScroll: true }); start(); } }, "Another go");
  const loud = () => sound.on && sound.audio, tone = (...a) => { if (loud()) sound.tone(...a); };
  const paint = () => {
    c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(back, 0, 0); c.setTransform(K, 0, 0, K, 0, 0); const n = g.t;
    d.beds.forEach((p, i) => { const [x, y] = PIN.beds[i], hot = n - lit[i] < .14 && !calm ? 1.08 : 1, w = 60 * hot; c.drawImage(faces[i][g.awake[i] ? 1 : 0], x - w / 2, y - w / 2, w, w); if (!g.awake[i]) { c.fillStyle = "#c9d2ee"; c.font = "italic 13px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("z", x + 21, y - 21 - (calm ? 0 : Math.sin(n * 1.6 + i) * 1.6)); } });
    c.textAlign = "center"; PIN.hush.forEach(([x, y], i) => { c.fillStyle = g.hush[i] ? "#f6d66f" : "#5a68a4"; c.font = "22px Fell, Georgia, serif"; c.fillText("SHH"[i], x, y + 8); });
    PIN.candles.forEach(([x, y], i) => { const s = x < PIN.mid ? 1 : -1; c.fillStyle = "#fffaf0"; c.fillRect(x - 3 + s, y - 4, 6, 16); if (g.out[i]) { c.strokeStyle = "#9aa6cf"; c.lineWidth = 1.2; c.beginPath(); c.moveTo(x + s, y - 5); c.quadraticCurveTo(x + s + 3, y - 9, x + s, y - 13); c.stroke(); } else { c.fillStyle = "#f6d66f30"; c.beginPath(); c.arc(x + s, y - 9, 11, 0, 7); c.fill(); c.fillStyle = "#f6b03c"; c.beginPath(); c.ellipse(x + s, y - 9, 3, 5.4, 0, 0, 7); c.fill(); } });
    for (const s of [0, 1]) if (n - slung[s] < .1) { const X = (x) => s ? 348 - x : x; c.strokeStyle = "#fff3c4"; c.lineWidth = 5; c.beginPath(); c.moveTo(X(60), 384); c.quadraticCurveTo(X(88), 412, X(98), 453); c.stroke(); }
    c.lineCap = "round"; PIN.bats.forEach((bat, i) => { const [x, y] = pinBat(bat, g.turn[i]); for (const [k, w] of [[INK, 14], [g.tilt ? "#7d8299" : "#e8674f", 11]]) { c.strokeStyle = k; c.lineWidth = w; c.beginPath(); c.moveTo(bat.x, bat.y); c.lineTo(x, y); c.stroke(); } c.fillStyle = "#fffaf0"; c.beginPath(); c.arc(bat.x, bat.y, 2.6, 0, 7); c.fill(); }); c.lineCap = "butt";
    const top = PIN.floor + g.pull * 24; c.fillStyle = "#c9ced6"; c.fillRect(339, top, 14, 5); c.strokeStyle = "#9aa3b0"; c.lineWidth = 2; c.beginPath(); for (let i = 0; i <= 8; i++) c.lineTo(i % 2 ? 351 : 341, top + 5 + i * (PIN.h - top - 5) / 8); c.stroke();
    const b = g.ball; if (b) { const y = b.lane && g.pull ? b.y + g.pull * 24 : b.y, shine = c.createRadialGradient(b.x - 2.4, y - 2.8, .6, b.x, y, PIN.r); shine.addColorStop(0, "#fff"); shine.addColorStop(.5, "#c4cbd6"); shine.addColorStop(1, "#6d7686"); c.fillStyle = shine; c.beginPath(); c.arc(b.x, y, PIN.r, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = 1; c.stroke(); }
    score.textContent = g.score.toLocaleString("en-GB"); rest.textContent = g.over ? "It’s over." : `${g.balls === 1 ? "Last ball" : g.balls + " balls left"}${g.times > 1 ? `. Everything counts ${["", "", "twice", "three times", "four times", "five times"][g.times]}` : ""}.`;
  };
  const finish = async () => {
    const got = await post("pinball", { do: "score", points: g.score, lanes: Math.min(99, g.lanes) }).catch(() => ({ said: "" })), now = await get("pinball").catch(() => null); if (!pic.isConnected) return;
    says.textContent = `That’s ${g.score.toLocaleString("en-GB")}. ${got.said || "They’ve all gone back to sleep."}`; if (now) onWall.replaceChildren(...wall(now)); again.hidden = false;
  };
  const told = () => {
    for (const [what, a, b] of g.news.splice(0)) {
      if (what === "bed") { lit[a] = g.t; tone(b ? 392 : 523 + a * 40, 0, .16, .12, b ? 784 : undefined, "triangle"); if (b) says.textContent = `${d.beds[a].first}: “${d.beds[a].says}”`; }
      if (what === "lane") { says.textContent = "That’s the whole lane up. All the lights are on, and somebody’s made toast. 5,000."; [523, 659, 784, 1047].forEach((p, i) => tone(p, .1 + i * .1, .3, .1)); }
      if (what === "sling") { slung[a] = g.t; tone(210, 0, .07, .14, 420, "triangle"); } if (what === "tap") tone(150, 0, .04, Math.min(.12, a / 5000), 90); if (what === "off") tone(120, 0, .2, .12, 480, "triangle"); if (what === "shove") tone(90, 0, .12, .2, 60);
      if (what === "candle") tone(700 - a * 30, 0, .22, .09, 340); if (what === "hush") tone([523, 587, 659][a], 0, .25, .1);
      if (what === "dark") { says.textContent = a ? "All the candles are out, and nobody saw who did it. You can have another ball." : "All the candles are out again. 3,000."; [440, 554, 659].forEach((p, i) => tone(p, i * .12, .4, .1)); }
      if (what === "times") { says.textContent = `Shh! Everything counts ${["", "", "twice", "three times", "four times", "five times"][a]} from now on.`; tone(880, 0, .5, .08); }
      if (what === "tilt") { says.textContent = "You’ve shoved it too hard, and the caretaker’s turned it off until the ball comes down."; tone(110, 0, .6, .15, 60, "sawtooth"); }
      if (what === "gone") { tone(300, 0, .5, .12, 80); if (g.balls > 0) { servePinball(g); if (!g.tilt) says.textContent = g.balls === 1 ? "It’s gone down the drain. That’s your last one coming up." : "It’s gone down the drain. There’s another."; } }
      if (what === "saved") { tone(300, 0, .3, .1, 160); says.textContent = "It’s gone straight down. Nobody saw that, so you can have it back."; }
      if (what === "over") { going = false; keys = { left: false, right: false, pull: false }; finish(); }
    }
  };
  const frame = (now) => { if (!pic.isConnected) { going = false; return; } const gone = Math.min(.04, Math.max(0, (now - last) / 1000)) * (easy ? .68 : 1); last = now; if (!document.querySelector("dialog[open]")) { const n = Math.max(1, Math.ceil(gone * 900)); for (let i = 0; i < n && !g.over; i++) pinStep(g, gone / n, keys); told(); } paint(); if (going) requestAnimationFrame(frame); };
  const start = () => { if (going) return; going = true; last = performance.now(); requestAnimationFrame(frame); };
  const press = (key, on) => { if (on && !keys[key]) tone(key === "pull" ? 200 : 260, 0, .04, .09, 140, "triangle"); keys[key] = on; };
  const WHICH = { ArrowLeft: "left", z: "left", Z: "left", ArrowRight: "right", m: "right", M: "right", ArrowDown: "pull" }, waiting = () => g.ball && g.ball.lane;
  pic.onkeydown = (e) => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (e.key === " ") { e.preventDefault(); if (e.repeat) return; if (waiting()) press("pull", true); else { press("left", true); press("right", true); } } else if (e.key === "ArrowUp") { e.preventDefault(); if (!e.repeat) pinShove(g, Math.random() < .5 ? -1 : 1); } else if (WHICH[e.key]) { e.preventDefault(); if (!e.repeat) press(WHICH[e.key], true); } };
  pic.onkeyup = (e) => { if (e.key === " ") { press("pull", false); press("left", false); press("right", false); } else if (WHICH[e.key]) press(WHICH[e.key], false); }; pic.onblur = () => { keys = { left: false, right: false, pull: false }; };
  const held = new Map(), let_go = (e) => { const key = held.get(e.pointerId); held.delete(e.pointerId); if (key && ![...held.values()].includes(key)) press(key, false); };
  pic.onpointerdown = (e) => { e.preventDefault(); pic.focus({ preventScroll: true }); pic.setPointerCapture(e.pointerId); const r = pic.getBoundingClientRect(), key = waiting() ? "pull" : e.clientX < r.left + r.width * PIN.mid / PIN.w ? "left" : "right"; held.set(e.pointerId, key); press(key, true); }; pic.onpointerup = pic.onpointercancel = let_go; pic.oncontextmenu = (e) => e.preventDefault();
  const wall = (x) => x.wall.map((r, i) => el("li", { className: r.you ? "mine" : "" }, r.id ? smallFace(r) : el("i"), r.you ? "You" : link(r), el("b", {}, r.score.toLocaleString("en-GB")))), onWall = el("ol", { className: "pinwall" }, wall(d));
  const slow = el("input", { type: "checkbox", onchange: () => { easy = slow.checked; } });
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Pinball"), el("div", { className: "pinscore" }, score, rest), pic, says, el("p", {}, again),
    el("p", { className: "quiet" }, "Hold the down arrow, and let go. The left and right arrows are the bats. You can do it all with a mouse or a finger as well: press on the left half or the right half of the table."), el("label", { className: "row" }, slow, " Prop up the front legs, so that it goes slower"),
    el("details", { className: "gap" }, el("summary", {}, "What it’s all worth"), el("p", {}, "It’s 500 for waking somebody up, and 100 if they were up already. Get all five of them up for another 5,000. They really do live here, and it’s a different five every day."), el("p", {}, "The candles down the sides are 250 each. Put out all six, and you’ll have an extra ball, once a game."), el("p", {}, "Go through S, H and H at the top, and everything counts twice after that. Do it again for three times, and so on."), el("p", {}, "The up arrow gives the table a shove. You can get away with two for each ball. If a ball goes straight down as soon as it’s gone in, you’ll get it back, but only once."), theTrick("Don’t hit everything as soon as it arrives. Hold a bat up, let the ball roll to a stop against it, and then you can choose.", "The nearer the end of the bat, the further across it goes.")),
    el("h3", {}, "On the wall above it"), el("p", { className: "quiet" }, d.star ? "You’re at the top, and there’s a gold star for that." : "There’s a gold star for getting to the top."), onWall);
  paint(); start();
}
