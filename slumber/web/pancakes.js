/* The Pancake Race. Hold to wind up, let go to toss, and press again to catch. */
"use strict";

const COURSE = 100;                       // from one end to the other
function newRun() { return { began: 0, far: 0, boost: 0, held: 0, up: null, spilt: 0, over: 0, last: 0, tosses: 0 }; }
/* One small step of the race. The pancake is the only thing that makes you go any faster. */
function stepRun(r, now, spill) {
  const dt = Math.min(.05, (now - r.last) / 1000); r.last = now; if (r.over) return "";
  if (r.spilt) { if (now < r.spilt) return ""; r.spilt = 0; }
  r.boost *= 1 - dt * .3; r.far += (2.9 + r.boost) * (r.up ? .86 : 1) * dt;
  if (r.far >= COURSE) { r.over = now; r.up = null; return "over"; }
  if (r.up && now > r.up.lands + r.up.slack) { r.up = null; r.boost = 0; r.spilt = now + spill * 1000; return "dropped"; }
  return "";
}
function pressRun(r, now, spill) {
  if (r.over || r.spilt) return "";
  if (!r.up) { r.held = now; return ""; }
  const out = now - r.up.lands; if (Math.abs(out) <= r.up.slack) { r.boost = Math.min(3.6, r.boost - .3 + r.up.high * 3); const high = r.up.high; r.up = null; r.tosses++; return high > .8 ? "splendid" : "caught"; }
  r.up = null; r.boost = 0; r.spilt = now + spill * 1000; return "snatched";
}
function releaseRun(r, now) {
  if (!r.held || r.up || r.over || r.spilt) { r.held = 0; return false; }
  const high = .25 + .75 * Math.min(1, (now - r.held) / 900), long = 650 + high * 950; r.held = 0; r.up = { at: now, lands: now + long, high, slack: 230 - high * 60 }; return true;
}

async function drawPancakes() {
  const d = await get("pancakes"), entering = tab !== "pancakes"; tab = "pancakes"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "The Pancake Race"), record = d.record ? el("p", { className: "quiet" }, `The record is ${d.record.time.toFixed(1)} seconds, by ${d.record.name} in ${d.record.year}.`) : null;
  if (!d.on) return fill(back, title, el("p", {}, "It is run on Shrove Tuesday, across the green, and never on an empty stomach."), record);
  const table = (list) => list.map((o, i) => el("div", { className: "line" }, `${i + 1}. `, o.id === "you" ? el("b", {}, "You") : link(o), `, ${o.time.toFixed(1)} seconds`));
  if (d.over) return fill(back, title, el("p", {}, "It is over. The green is being hosed down."), table(d.order), record);
  if (!d.open) return fill(back, title, el("p", {}, "It is at eleven o'clock. You can start practising at nine."), record);
  const pic = el("canvas", { width: 744, height: 560, className: "bench race", role: "img", "aria-label": "Six runners with frying pans, on the green" }), c = pic.getContext("2d"), says = el("p", { className: "answer", role: "status" }, "Hold the button to wind up, and let go to toss. Press again to catch it as it lands. The higher it goes, the faster you run."), button = el("button", { className: "action pull" }, "Start");
  let r = null, results = el("div"), pressed = false; const me = figures.get(state.you) || { coat: "mustard", hat: "no hat at all", height: "middling", age: 35, skin: "#e8bd95", hair: "#5b3a24", seed: .5 };
  const word = { dropped: "You missed it! It has gone face down.", snatched: "Too soon! You have batted it into the crowd.", caught: "Caught!", splendid: "Splendid! There was a gasp." };
  const show = (what) => { if (!what || what === "over") return; says.textContent = word[what]; if (what === "caught" || what === "splendid") sound.snap(); else sound.plop(); button.textContent = "Hold to toss"; };
  const down = () => {
    if (pressed) return; pressed = true; const now = performance.now();
    if (r && r.over && (!r.told || now - r.over < 1500)) return;      // somebody still trying to catch it
    if (!r || r.over) { r = newRun(); r.began = r.last = now; says.textContent = "They're off! Hold to wind up."; button.textContent = "Hold to toss"; results.replaceChildren(); r.idle = true; return; }
    show(pressRun(r, now, d.spill));
  };
  const up = () => { if (!pressed) return; pressed = false; if (r && r.idle) { r.idle = false; return; } if (r && releaseRun(r, performance.now())) { button.textContent = "Catch it!"; says.textContent = "Up it goes. Wait for it..."; } };
  button.onpointerdown = (e) => { e.preventDefault(); button.focus({ preventScroll: true }); button.setPointerCapture(e.pointerId); down(); }; button.onpointerup = button.onpointercancel = up; button.oncontextmenu = (e) => e.preventDefault();
  button.onkeydown = (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); if (!e.repeat) down(); } }; button.onkeyup = (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); up(); } }; button.onblur = up;
  const finish = async () => {
    const mine = r, got = await post("pancakes", { seconds: (r.over - r.began) / 1000 }).catch(() => ({ said: "Nobody was holding the stopwatch." })); mine.told = true; button.textContent = "Run again"; says.textContent = got.ok ? `${got.time.toFixed(1)} seconds. ${got.said}` : got.said;
    const fresh = await get("pancakes").catch(() => null); if (fresh && fresh.on) results.replaceChildren(el("h3", { className: "gap" }, "How it stands"), ...table(fresh.order));
  };
  const place = (runner, t) => {      // where somebody else has got to, allowing for picking it up
    const run = runner.time - runner.drops.length * d.spill; let lost = 0;
    for (const at of runner.drops) { const from = at * run + lost; if (t > from && t < from + d.spill) return [at, true]; if (t >= from + d.spill) lost += d.spill; } return [Math.min(1, (t - lost) / run), false];
  };
  const runner = (f, x, y, k, moving, pan, flat) => { const old = pen; pen = c; try { c.save(); c.translate(x, y); c.scale(k, k); drawFigure({ ...f, x: 0, y: 0, moving, dog: "" }, performance.now()); c.strokeStyle = INK; c.lineWidth = 1.5; c.beginPath(); c.moveTo(3, -9); c.lineTo(8, -9); c.stroke(); c.fillStyle = INK; c.beginPath(); c.ellipse(11.5, -9, 4.4, 1.5, 0, 0, 7); c.fill(); if (pan !== null) { c.translate(11.5, -10 - pan); if (pan) c.rotate(performance.now() / 110); c.fillStyle = flat ? "#ffe9a0" : "#e9b45e"; c.strokeStyle = flat ? "#fff" : INK; c.lineWidth = flat ? 1.2 : .7; c.beginPath(); c.ellipse(0, 0, 3.8, 1.3, 0, 0, 7); c.fill(); c.stroke(); } c.restore(); } finally { pen = old; } };
  fill(back, title, pic, button, says, results, el("h3", { className: "gap" }, "Who is running"), d.runners.map(o => el("div", { className: "line withface" }, facesIn({ who: [o.id] }), el("div", {}, link(o), o.text ? `. \u201c${o.text}\u201d` : ""))), d.you ? el("p", { className: "quiet" }, `Your best so far is ${d.you.toFixed(1)} seconds. You may run as often as you like, and the best one counts.`) : el("p", { className: "quiet" }, "You may run as often as you like until half past twelve, and the best one counts."), record);
  const start = performance.now(), x0 = 24, x1 = 338;
  (function paint(now) {
    if (!pic.isConnected && now - start > 1000) return;
    if (r) { const what = stepRun(r, now, d.spill); if (what === "over") finish().catch(() => {}); else show(what); }
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#c9dde3"; c.fillRect(0, 0, 372, 60); c.fillStyle = "#8aa562"; c.fillRect(0, 48, 372, 232);
    for (let i = 0; i < 34; i++) { const x = 6 + i * 11 + scatter(i, 1) * 6, y = 58 + scatter(i, 2) * 7 - (!calm && r && !r.over ? Math.abs(Math.sin(now / 160 + i)) * 3 : 0); c.strokeStyle = INK; c.lineWidth = .8; c.fillStyle = ["#b8412f", "#4d7a45", "#3d6690", "#c99a2e", "#79446b", "#77797d"][i % 6]; c.beginPath(); c.roundRect(x - 4, y, 8, 12, 2); c.fill(); c.stroke(); c.fillStyle = ["#f0cfae", "#c99266", "#e8bd95", "#9a6844"][i % 4]; c.beginPath(); c.arc(x, y - 3, 4, 0, 7); c.fill(); c.stroke(); }
    c.fillStyle = "#7a5535"; c.fillRect(0, 71, 372, 2.5); for (let i = 0; i < 13; i++) c.fillRect(i * 31, 68, 2.5, 10);
    c.fillStyle = "#97b16c"; c.fillRect(0, 80, 372, 200); c.strokeStyle = "#f7f3e677"; c.lineWidth = 1.2; c.beginPath(); for (let i = 1; i < 6; i++) { c.moveTo(0, 80 + i * 26); c.lineTo(372, 80 + i * 26); } c.stroke();
    for (let i = 0; i < 24; i++) { c.fillStyle = (i % 2) ^ (Math.floor(i / 12)) ? "#33302c" : "#f7f3e6"; c.fillRect(x1 + 12 + Math.floor(i / 12) * 6, 80 + (i % 12) * 16.7, 6, 16.7); }
    const t = r ? ((r.over || now) - r.began) / 1000 : 0, later = r ? (now - r.began) / 1000 : 0;
    d.runners.forEach((o, i) => { const [far, down] = place(o, later), y = 101 + i * 26, x = x0 + far * (x1 - x0), f = figures.get(o.id); if (!f) return; if (down) { c.fillStyle = "#e9b45e"; c.strokeStyle = INK; c.lineWidth = .8; c.beginPath(); c.ellipse(x + 15, y + 1, 5, 1.8, 0, 0, 7); c.fill(); c.stroke(); } const hop = later * 1.1 % 3.1; runner(f, x, y, 1.25, far < 1 && later > 0 && !down, down ? null : far < 1 && later > 0 && hop < .9 && !calm ? Math.sin(hop / .9 * 3.14) * 8 : 0, false); });
    const x = x0 + (r ? Math.min(1, r.far / COURSE) : 0) * (x1 - x0), y = 262, a = r && r.up, k = a ? Math.max(0, Math.min(1, (now - a.at) / (a.lands - a.at))) : 0, ready = a && Math.abs(now - a.lands) <= a.slack;
    if (r && r.spilt) { c.fillStyle = "#e9b45e"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.ellipse(x + 24, y + 1, 8, 2.8, 0, 0, 7); c.fill(); c.stroke(); }
    if (ready) { c.strokeStyle = "#fff"; c.lineWidth = 2; c.beginPath(); c.arc(x + 24, y - 19, 15, 0, 7); c.stroke(); }
    runner(me, x, y, 2.1, !!r && !r.over && !r.spilt, r && r.spilt ? null : a ? Math.sin(k * 3.14159) * (14 + a.high * 62) : 0, ready);
    if (r && r.held) { const w = Math.min(1, (now - r.held) / 900); c.fillStyle = "#26304a"; c.fillRect(x - 12, y + 5, 32, 5); c.fillStyle = w >= 1 ? "#fff" : "#e0ae4d"; c.fillRect(x - 11, y + 6, 30 * w, 3); }
    if (r) { c.fillStyle = "#26304a"; c.font = "17px Fell, Georgia, serif"; c.textAlign = "left"; c.fillText(t.toFixed(1), 8, 22); }
    requestAnimationFrame(paint);
  })(start);
}
