/* The kite. There is only one thing to do, which is to pull or not to pull (see slumber/kite.py).
 * The first half of this knows about wind, and nothing about pages, so that it can be tried out on its own. */
"use strict";

const ALOFT = { wide: 372, high: 270, x: 112, y: 222, short: 42, long: 262 };

/* A flight. The same day always has the same wind and the same clouds in it. */
function newFlight(d) {
  let seed = d.day * 6151 + d.goes * 101 + 17;
  const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647; dice();
  const gusts = []; for (let at = 9; at < d.limit + 10; at += 3.6 + dice() * 3.4) gusts.push({ at, long: 1.3 + dice() * 1.3, by: (dice() < .36 ? -.3 - dice() * .12 : .2 + dice() * .3) * d.gusty });
  const clouds = Array.from({ length: d.clouds }, (_, i) => ({ x: 205 + ((i * 3 % d.clouds) + dice() * .8) / d.clouds * 130, y: 48 + (i * 2 % d.clouds) / d.clouds * 104 + dice() * 14, r: 18 + dice() * 5, way: 3 + dice() * 4, been: 0 }));
  return { d, gusts, clouds, slow: dice() * 6, time: 0, a: .55, long: 70, strain: 0, pull: false, down: 0, falls: 0, touched: 0, snapped: false, over: false };
}

/* How hard it is blowing where you are standing, or will be in so many seconds. */
function windAt(t, ahead = 0) {
  const time = t.time + ahead; let w = t.d.wind + Math.sin(time * .5 + t.slow) * .05;
  for (const g of t.gusts) { const far = (time - g.at) / g.long; if (Math.abs(far) < 1) w += g.by * (1 + Math.cos(far * Math.PI)) / 2; }
  return Math.max(.08, w);
}
const kiteAt = (t) => [ALOFT.x + Math.cos(t.a) * t.long, ALOFT.y - Math.sin(t.a) * t.long];

/* A sixtieth of a second of holding on. Returns the word for anything that has just happened. */
function flightStep(t, dt = 1 / 60) {
  if (t.over) return ""; t.time += dt; let news = "";
  for (const c of t.clouds) { c.x += c.way * dt; if (c.x > 345) c.x = 198; }
  if (t.time >= t.d.limit) { t.over = true; return "time"; }
  if (t.down) { t.down = Math.max(0, t.down - dt); if (t.down) return ""; t.a = .5; t.long = 60; t.strain = 0; return "up"; }     // somebody is running with it
  const w = windAt(t);
  // Pulling makes it climb, and brings it nearer. Letting go lets it out, and it sinks unless there is some wind under it.
  const wants = t.pull ? Math.min(1.36, .42 + w * 1.15) : Math.min(1.1, w * 0.9 - .5);
  t.a += (wants - t.a) * dt * (t.pull ? 1.15 : .7); t.long += (t.pull ? -17 : 13 + w * 32) * dt; t.long = Math.max(ALOFT.short, Math.min(ALOFT.long, t.long));
  const load = t.pull ? w * 1.5 : w * .55; t.strain = Math.max(0, Math.min(1, t.strain + (load > .98 ? (load - .8) * 1.6 : -.55) * dt));
  if (t.strain >= 1) { t.snapped = t.over = true; return "snap"; }
  const [x, y] = kiteAt(t); if (y > ALOFT.y - 9) { t.down = 3; t.falls++; return "down"; }
  for (const c of t.clouds) if (c.been < 1) { if (Math.hypot(x - c.x, (y - c.y) * 1.25) < c.r + 5) { c.been += dt / .9; if (c.been >= 1) { c.been = 1; t.touched++; news = "cloud"; } } else c.been = Math.max(0, c.been - dt * .5); }
  if (t.touched === t.clouds.length) { t.over = true; return "all"; }
  return news;
}

/* ---- what it looks like --------------------------------------------------------------------- */
const DYES = ["#c4443a", "#e0a83c", "#3d6690", "#f3ecd8", "#4d8a5b", "#79446b"], MAKES = ["Diamond", "Box", "Bird"];
/* One kite, at 0, 0, with the string coming from below it on the left. */
function kiteOn(c, [make, a, b], time, k = 1) {
  c.save(); c.scale(k, k); c.rotate(.35); c.strokeStyle = INK; c.lineWidth = 1.1; c.lineJoin = c.lineCap = "round"; const one = DYES[a], two = DYES[b], flap = (n) => calm ? 0 : Math.sin(time / 130 + n) * 2.4;
  const shape = (colour, ...p) => { c.fillStyle = colour; c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fill(); c.stroke(); };
  if (make !== 1) { const from = make ? 7 : 13; c.beginPath(); c.moveTo(0, from); c.bezierCurveTo(-5 + flap(0), from + 8, 6 + flap(1), from + 14, flap(2), from + 24); c.stroke(); for (const n of [9, 17, 24]) { c.save(); c.translate(flap(n / 11) * n / 26, from + n); shape(n === 17 ? one : two, [-4, -2], [0, 0], [4, -2], [4, 2], [0, 0], [-4, 2]); c.restore(); } }
  if (make === 0) { shape(one, [0, -14], [10, -3], [0, 13], [-10, -3]); shape(two, [0, -14], [10, -3], [0, -3]); shape(two, [0, 13], [-10, -3], [0, -3]); }
  else if (make === 1) { for (const y of [-13, 3]) { shape(two, [-9, y], [4, y - 4], [4, y + 6], [-9, y + 10]); shape(one, [4, y - 4], [10, y], [10, y + 10], [4, y + 6]); } c.beginPath(); for (const x of [-9, 4, 10]) { c.moveTo(x, x === 4 ? 2 : -3); c.lineTo(x, x === 4 ? 0 : 3); } c.stroke(); }
  else { const f = flap(0); shape(one, [0, -12], [-20, -1 + f], [-8, 1], [0, 8]); shape(one, [0, -12], [20, -1 + f], [8, 1], [0, 8]); shape(two, [0, -12], [4, 0], [0, 9], [-4, 0]); c.fillStyle = INK; for (const x of [-1.6, 1.6]) { c.beginPath(); c.arc(x, -5, .8, 0, 7); c.fill(); } }
  c.restore();
}

/* On the big map: the ones that people have brought to the green, and yours, if it is on a roof. */
function kitesAbout(c, time) {
  const k = state.kites; if (!k) return; const still = calm || !state.speed;
  for (const id of k.flying) { const f = figures.get(id); if (!f || f.inside || f.moving) continue; const n = Math.floor(f.seed * 997), sway = still ? 0 : Math.sin(time / 900 + f.seed * 9), x = f.x + 46 + n % 5 * 7 + sway * 7, y = f.y - 62 - n % 4 * 11 + (still ? 0 : Math.cos(time / 640 + f.seed * 5) * 5);
    c.strokeStyle = "#fffbe8aa"; c.lineWidth = .8; c.beginPath(); c.moveTo(f.x + 4, f.y - 10); c.quadraticCurveTo(f.x + 34, f.y - 22, x, y); c.stroke(); c.save(); c.translate(x, y); kiteOn(c, [n % 3, (n >> 2) % 6, ((n >> 2) + 1 + n % 4) % 6], still ? 0 : time, .62); c.restore(); }
  const p = k.roof && world.places[k.roof]; if (p) { c.save(); c.translate((p.x + p.w * .62) * CELL, (p.y + .5) * CELL); c.rotate(1.2); kiteOn(c, k.look, 0, .72); c.restore(); }
}

async function drawKitePage(said = "") {
  const d = await get("kite"), entering = tab !== "kite"; tab = "kite"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The kite")], W = ALOFT.wide, H = ALOFT.high;
  const tally = d.flown ? el("p", { className: "quiet gap" }, `You have had it up ${d.flown === 1 ? "once" : `${d.flown} times`}. ${d.record ? `The most clouds so far is ${d.record}.` : "It hasn’t met a cloud yet."}`) : null;
  if (d.roof || d.why) return fill(head, said ? el("p", { className: "answer", role: "status" }, said) : null, d.roof ? el("p", {}, `It is on the roof of ${d.roof}, and you can see it from here. Somebody will fetch it down in the morning.`) : el("p", {}, `You can’t take it out just now, because ${d.why}.`), tally);

  const pic = el("canvas", { width: W * 2, height: H * 2, className: "bench trial", tabIndex: 0, role: "application", "aria-label": "The green, and a good deal of sky. Hold down the space bar to pull the string, and let go to let it out." }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status" }), clock = el("p", { className: "quiet" }), go = el("button", { className: "action" }, d.goes ? "Take it up again" : "Let it go");
  let look = d.look, flight = newFlight(d), running = false, landed = false, wasSpeed = null, last = performance.now(), gone = null, shown = "", goes = d.goes;
  const tell = (text) => { if (text !== shown) says.textContent = shown = text; };
  const hold = () => { if (state.speed) { wasSpeed = state.speed; post("speed", { speed: 0 }).catch(() => {}); } }, release = () => { if (wasSpeed) post("speed", { speed: wasSpeed }).catch(() => {}); wasSpeed = null; };
  const time = () => { const left = Math.max(0, Math.ceil(d.limit - flight.time)), text = `${flight.touched} of ${d.clouds} clouds. ${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")} left.`; if (clock.textContent !== text) clock.textContent = text; };
  const start = () => { flight = newFlight({ ...d, goes }); gone = null; running = true; landed = false; hold(); go.textContent = "Start again"; maker.hidden = true; tell("Up it goes. Hold to pull, and let go before the string does."); pic.focus({ preventScroll: true }); pic.scrollIntoView({ block: "nearest" }); };
  const finish = async (news) => {
    running = false; landed = true; const f = flight, snapped = news === "snap"; if (snapped) { gone = { at: kiteAt(f), t: 0 }; if (sound.on && sound.audio) sound.tone(700, 0, .16, .12, 120); }
    const got = await post("kite", { do: "finish", clouds: f.touched, snapped, day: d.day }).catch(() => ({ ok: false, said: "Nobody was looking. Try that again." })); release(); if (!pic.isConnected || flight !== f) return;
    goes++; tell(`${got.said}${got.record ? " It is the most that you have ever done." : ""}`); if (news === "all") sound.crowd(); go.textContent = "Take it up again"; go.hidden = snapped && got.ok; maker.hidden = go.hidden;
  };
  const pull = (on) => { if (running) flight.pull = on; };
  pic.onpointerdown = (e) => { if (!running) return landed ? null : start(); pull(true); pic.setPointerCapture(e.pointerId); }; pic.onpointerup = pic.onpointercancel = pic.onblur = () => pull(false); pic.oncontextmenu = (e) => e.preventDefault();
  pic.addEventListener("touchmove", (e) => { if (running) e.preventDefault(); }, { passive: false });
  pic.onkeydown = (e) => { if (e.key !== " " && e.key !== "Enter") return; e.preventDefault(); if (!running) { if (!e.repeat && !landed) start(); } else pull(true); }; pic.onkeyup = (e) => { if (e.key === " " || e.key === "Enter") pull(false); };
  go.onclick = start;
  // What it looks like is up to you.
  const maker = el("div", { className: "kitemaker" }), choose = async (i, n) => { look = look.map((was, j) => j === i ? n : was); build(); await post("kite", { do: "paint", look, day: d.day }).catch(() => {}); };
  const swatch = (i, what) => el("div", { className: "row", role: "group", "aria-label": what }, DYES.map((dye, n) => { const b = el("button", { className: "dye", "aria-label": `${what}: ${["red", "yellow", "blue", "white", "green", "purple"][n]}`, "aria-pressed": look[i] === n, onclick: () => choose(i, n) }); b.style.background = dye; return b; }));
  const build = () => { const at = document.activeElement && [...maker.querySelectorAll("button")].indexOf(document.activeElement); maker.replaceChildren(el("div", { className: "row" }, MAKES.map((name, n) => el("button", { className: "action plain small", "aria-pressed": look[0] === n, onclick: () => choose(0, n) }, name))), swatch(1, "Mostly"), swatch(2, "The rest")); if (at >= 0) maker.querySelectorAll("button")[at].focus(); };
  build(); time(); tell(said || (d.goes ? `Your best today is ${d.best === 1 ? "one cloud" : `${d.best} clouds`}.` : d.found || `${d.says}.`));
  fill(head, el("p", {}, `Put it through all seven clouds. You have a minute and a half. ${d.goes ? "" : d.found ? `${d.says}. ` : ""}Hold down the mouse, a finger or the space bar to pull the string, and let go to let it out.`), pic, clock, says, el("div", { className: "row gap" }, go), maker,
    el("details", { className: "gap" }, el("summary", {}, "How to fly it"), el("p", {}, "Pulling makes it climb, and brings it nearer. Letting go takes it further away, and it sinks. So let it out to get there, and pull to get up."), el("p", {}, "Watch the grass on the left. You can see each gust coming about two seconds before it reaches you. Never pull in a gust: when the string turns red, let go. When the wind drops, pull, or the kite will come down."), el("p", {}, "It has to stay in a cloud for about a second. If it hits the ground, somebody will run with it for you, but that takes time.")), tally);

  const began = performance.now(), windy = d.wind > .65;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) { running = false; release(); return; }
    const past = Math.max(0, Math.min(.05, (now - last) / 1000)); last = now; const f = flight;
    if (running) { const n = Math.max(1, Math.round(past * 60)); let news = ""; for (let i = 0; i < n && past && !f.over; i++) { const got = flightStep(f, past / n); if (got) news = got; if (got === "cloud") { sound.clack(); tell(["One.", "Two.", "Three.", "Four.", "Five.", "Six."][f.touched - 1] || "Seven."); } if (got === "down") tell("It is down. Somebody is running with it."); if (got === "up") tell("Up it goes again."); } time(); if (f.over) finish(news); else if (f.strain > .45) tell("Let go!"); else if (shown === "Let go!") tell("That was close."); }
    else if (!landed) f.time = (now - began) / 1000 % 3;                                      // it is only blowing, so far
    c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = c.lineCap = "round"; const air = c.createLinearGradient(0, 0, 0, 210); air.addColorStop(0, d.sky === "cloud" ? "#a9bfca" : "#8fbfd6"); air.addColorStop(1, "#e4eee6"); c.fillStyle = air; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 6; i++) { const x = (scatter(i, 4) * 460 + (calm ? 0 : now / 1000 * 5)) % 460 - 50, y = 24 + scatter(i, 5) * 60; c.fillStyle = "#ffffff55"; c.beginPath(); c.ellipse(x, y, 34, 6, 0, 0, 7); c.fill(); }
    // The village, a long way down the hill.
    c.fillStyle = "#9db7a0"; c.beginPath(); c.moveTo(0, 206); c.bezierCurveTo(90, 176, 190, 200, 260, 188); c.bezierCurveTo(310, 180, 350, 192, 372, 186); c.lineTo(372, 230); c.lineTo(0, 230); c.fill(); c.fillStyle = "#7f9a8c"; for (const [x, w] of [[222, 12], [238, 9], [272, 14], [304, 10], [322, 12]]) { c.fillRect(x, 190, w, 14); c.beginPath(); c.moveTo(x - 2, 190); c.lineTo(x + w / 2, 183); c.lineTo(x + w + 2, 190); c.fill(); } c.fillRect(256, 178, 8, 26); c.beginPath(); c.moveTo(255, 178); c.lineTo(260, 162); c.lineTo(265, 178); c.fill();
    c.fillStyle = "#94ad5c"; c.beginPath(); c.moveTo(0, 214); c.quadraticCurveTo(150, 222, 372, 206); c.lineTo(372, H); c.lineTo(0, H); c.fill();
    const [kx, ky] = kiteAt(f);
    for (const q of f.clouds) { const in_ = q.been > 0 && q.been < 1, done = q.been >= 1; c.fillStyle = done ? "#f2c14e" : "#fffdf5"; c.strokeStyle = done ? "#a87a16" : in_ ? "#c4443a" : "#6d8896"; c.lineWidth = 1.6; c.globalAlpha = done ? .75 : 1; const parts = [[-.62, .16, .5], [-.12, -.22, .62], [.48, 0, .55], [0, .28, .56]]; c.beginPath(); for (const [a, b, r] of parts) { c.moveTo(q.x + a * q.r + r * q.r, q.y + b * q.r); c.arc(q.x + a * q.r, q.y + b * q.r, r * q.r, 0, 7); } c.stroke(); c.fill(); c.globalAlpha = 1; if (in_) { c.strokeStyle = "#c4443a"; c.lineWidth = 3; c.beginPath(); c.arc(q.x, q.y, 9, -Math.PI / 2, -Math.PI / 2 + q.been * Math.PI * 2); c.stroke(); } }
    // The grass leans over, and that is how you can see what is coming.
    for (let i = 0; i < 210; i++) { const x = scatter(i, 1) * 380 - 4, deep = scatter(i, 2), y = 222 + deep * 46, w = windAt(f, (ALOFT.x - x) / 58), lean = Math.max(0, w - .22) * 17 * (.7 + deep * .5) + (calm ? 0 : Math.sin(now / 90 + i) * w), tall = 6 + deep * 6; c.strokeStyle = w > .84 ? "#f4f0b4" : w > .7 ? "#c4d17c" : w < .36 ? "#5f7a3d" : "#76913f"; c.lineWidth = 1.3; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + lean * .3, y - tall * .8, x + lean, y - tall + lean * .28); c.stroke(); }
    if (!calm) for (let i = 0; i < 7; i++) { const slow = 58, x = (scatter(i, 7) * 420 + now / 1000 * slow) % 420 - 24, w = windAt(f, (ALOFT.x - x) / slow); if (w < .7) continue; c.save(); c.translate(x, 170 + scatter(i, 8) * 60 + Math.sin(now / 200 + i) * 6); c.rotate(now / 260 + i); c.fillStyle = "#b9803a"; c.beginPath(); c.ellipse(0, 0, 3.4, 1.7, 0, 0, 7); c.fill(); c.restore(); }
    const you = figures.get(state.you), look_ = you ? { ...you } : { coat: "blue", hat: "a bobble hat", height: "tall", age: 30, skin: "#e8bd95", hair: "#5b3a24", seed: .5 }, hx = ALOFT.x + 9, hy = ALOFT.y - 8;
    c.save(); c.translate(ALOFT.x, ALOFT.y + 14); if (f.pull) c.rotate(-.13); figureOn(c, { ...look_, x: 0, y: 0, moving: false, dog: "", id: "kiter", inside: "" }, 1.7); c.restore();
    if (gone) { gone.t += past; const at = [gone.at[0] + gone.t * 120, gone.at[1] - Math.sin(gone.t * 2.1) * 50 + gone.t * gone.t * 26]; if (at[0] < W + 30) { c.save(); c.translate(...at); c.rotate(gone.t * 4); kiteOn(c, look, now, 1.15); c.restore(); } c.strokeStyle = "#5b4636"; c.lineWidth = 1; c.beginPath(); c.moveTo(hx, hy); c.quadraticCurveTo(hx + 22, hy + 4, hx + 34, hy + 20); c.stroke(); }
    else if (f.down) { const back = 1 - f.down / 3, x = ALOFT.x + 60 + (1 - back) * 60; c.save(); c.translate(x, 226 - (calm ? 0 : Math.abs(Math.sin(now / 110)) * 3)); figureOn(c, { coat: "mustard", hat: "a flat cap", height: "short", age: 9, skin: "#e8bd95", hair: "#5b3a24", seed: .2, x: 0, y: 0, moving: true, dog: "", id: "runner", inside: "" }, 1.5); c.translate(10, -26); kiteOn(c, look, now, 1); c.restore(); }
    else { const slack = f.pull ? 2 : 16, red = Math.min(1, f.strain * 1.5); c.strokeStyle = `rgb(${Math.round(70 + red * 150)},${Math.round(60 - red * 25)},${Math.round(50 - red * 20)})`; c.lineWidth = 1 + red * 1.5; const hum = red > .2 && !calm ? Math.sin(now / 14) * red * 2.4 : 0; c.beginPath(); c.moveTo(hx, hy); c.quadraticCurveTo((hx + kx) / 2, (hy + ky) / 2 + slack + hum, kx, ky); c.stroke(); c.save(); c.translate(kx, ky); c.rotate(calm ? 0 : Math.sin(now / 260) * .1); kiteOn(c, look, now, 1.15); c.restore(); }
    if (!running && !landed) { c.fillStyle = "#1c2f2bcc"; c.beginPath(); c.roundRect(W / 2 - 100, H - 32, 200, 25, 5); c.fill(); c.fillStyle = "#fffbe8"; c.font = "15px Alegreya, Georgia, serif"; c.textAlign = "center"; c.fillText(windy ? "Press when you have a good grip" : "Press when you are ready", W / 2, H - 15); }
    requestAnimationFrame(paint);
  })(began);
}
