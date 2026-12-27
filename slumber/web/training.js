/* Teaching a dog. What it has learnt, and from whom, is in slumber/training.py. This is the dog. */
"use strict";

/* The same dog as at the fete (see paintDog), but able to do something about it. `t` goes from 0 to 1 while it does it. */
function paintTrainee(c, id, act, t, now) {
  const n = Number(id.slice(1)), s = (i) => scatter(n, 40 + i), coat = ["#8a5a35", "#e6dccb", "#3b3532"][Math.floor(scatter(n, 3) * 3)], dark = { "#8a5a35": "#6b4428", "#e6dccb": "#b89a72", "#3b3532": "#7a5a42" }[coat];
  const long = 27 + s(1) * 17, legs = 11 + s(2) * 19, fat = 12 + s(3) * 7, shaggy = s(4) > .62, ear = s(5) > .5, curl = Math.floor(s(6) * 3), up = Math.min(1, t * 4) * Math.min(1, Math.max(0, act === "off" || act === "spin" ? 1 : (1 - t) * 8 + (calm ? 1 : 0))), mix = (a, b, k = up) => a + (b - a) * k;
  const shape = (colour, draw) => { c.fillStyle = colour; c.beginPath(); draw(); c.fill(); c.stroke(); }, sitting = act === "sit" || act === "paw" || act === "scratch", wag = calm ? 0 : Math.sin(now / 90) * (act === "sniff" ? .2 : .5);
  c.save(); c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = 1.8;
  if (act === "off") c.translate(calm ? 60 : Math.sin(t * Math.PI) * 250, 0); if (act === "off" && (calm ? false : t > .5)) c.scale(-1, 1); if (act === "spin") { const f = calm ? -1 : Math.cos(t * Math.PI * 4); c.scale(Math.abs(f) < .12 ? .12 * Math.sign(f || 1) : f, 1); }
  c.fillStyle = "#26304a22"; c.beginPath(); c.ellipse(4, 1, long + 14, 5, 0, 0, 7); c.fill();
  // where the middle of it is, how far it's tipped up, and where that puts each end
  let y = -legs - fat, tilt = 0, down = 0; if (sitting) { tilt = mix(0, -.72); y = mix(y, -fat * .8 - long * .62); } if (act === "lie") { y = mix(y, -fat); down = up; }
  if (act === "roll") { const over = calm ? 1 : Math.min(1, Math.max(0, Math.sin(t * Math.PI) * 1.6)); c.translate(0, -(fat + 15) * over); c.rotate(over * Math.PI * (t > .5 && !calm ? -1 : 1)); c.translate(0, mix(0, fat, over)); if (over > .5) y = -fat - legs * .55; }
  const end = (d, h = 0) => [Math.cos(tilt) * d - Math.sin(tilt) * h, y + Math.sin(tilt) * d + Math.cos(tilt) * h], [bx, by] = end(-long + 3, -3), [fx, fy] = end(long - 6, 2), step = act === "off" && !calm ? Math.sin(now / 60) * 6 : 0, kick = act === "roll" && !calm ? Math.sin(now / 80) * 4 : 0;
  const leg = (colour, x, y0, foot, ground = 0) => { c.strokeStyle = INK; c.lineWidth = 9.6; const go = () => { c.beginPath(); c.moveTo(x, y0); c.lineTo(foot, ground - 4); c.stroke(); }; go(); c.strokeStyle = colour; c.lineWidth = 6.2; go(); c.strokeStyle = INK; c.lineWidth = 1.8; };
  c.save(); c.translate(bx, sitting ? Math.min(by, -4) : by); c.rotate(wag); c.lineWidth = 8; const tail = () => { c.beginPath(); c.moveTo(0, 0); curl === 0 ? c.lineTo(-11, -9) : curl === 1 ? c.quadraticCurveTo(-17, -5, -20, -20) : c.bezierCurveTo(-20, -4, -20, -24, -7, -20); c.stroke(); }; tail(); c.strokeStyle = coat; c.lineWidth = 4.6; tail(); c.restore();
  if (down > .5) { shape(dark, () => c.roundRect(-long + 2, -8, 21, 8, 4)); shape(dark, () => c.roundRect(long - 8, -8, 25, 7, 4)); }
  else if (sitting) { shape(dark, () => c.roundRect(-long * .55, -8, 25, 8, 4)); leg(dark, fx - 4, fy, fx - 2); }
  else { leg(dark, -long + 13, y + 4, -long + 13 - step + kick); leg(dark, long - 9, y + 4, long - 9 + step - kick); leg(coat, -long + 6, y + 4, -long + 6 + step - kick); leg(coat, long - 2, y + 4, long - 2 - step + kick); }
  c.save(); c.translate(0, y); c.rotate(tilt); shape(coat, () => { if (!shaggy) return c.ellipse(0, 0, long + 5, fat, 0, 0, 7); for (let i = 0; i <= 26; i++) { const a = i / 26 * 6.283, r = i % 2 ? 1.12 : .97; c.lineTo(Math.cos(a) * (long + 5) * r, Math.sin(a) * fat * r); } }); if (s(8) > .55) { c.fillStyle = dark; c.beginPath(); c.ellipse(-long * .3, -fat * .35, long * .34, fat * .5, .2, 0, 7); c.fill(); } c.restore();
  if (down > .5) { shape(coat, () => c.roundRect(-long, -9, 24, 9, 4)); shape(coat, () => c.roundRect(long - 4, -8, 27, 8, 4)); }
  if (sitting) {
    if (act === "scratch" && up > .5) { const [hx0, hy0] = end(-long * .3, 4), itch = calm ? 0 : Math.sin(now / 28) * 5; leg(coat, hx0, hy0, fx - 14 + itch, fy - 14 + itch); } else { shape(coat, () => c.ellipse(bx + 10, -fat * .62 - 2, fat * .8, fat * .66, 0, 0, 7)); shape(coat, () => c.roundRect(bx + 6, -8, 25, 8, 4)); }
    if (act === "paw" && up > .5) leg(coat, fx, fy, fx + 27, fy + 2 + (calm ? 0 : Math.sin(now / 170) * 3)); else leg(coat, fx + 2, fy, fx + 4);
  }
  // the head, wherever that has got to
  const [nx, ny] = end(long - 2, -4), low = act === "sniff" ? up : 0, bark = act === "speak" ? (calm ? 1 : Math.max(0, Math.sin(t * Math.PI * 6)) * (t < .84 ? 1 : 0)) : 0, hx = nx + mix(6, 14, low), hy = mix(ny - 13 - s(7) * 6 - (sitting ? 3 * up : 0), -13, low) + (low && !calm ? Math.sin(now / 90) * 1.5 : 0);
  shape(coat, () => { c.moveTo(nx - 8, ny + 1); c.lineTo(hx - 8, hy + 1); c.lineTo(hx + 7, hy + 7); c.lineTo(nx + 5, ny + 11); }); c.save(); c.translate(hx, hy); c.rotate(low * .55 - bark * .4);
  if (bark > .3) shape("#7c2f2f", () => { c.moveTo(4, 6); c.lineTo(20 + s(9) * 5, 13); c.lineTo(8, 14); c.closePath(); });
  shape(coat, () => c.ellipse(12, 4 - bark * 3, 11 + s(9) * 5, 6, .1 - bark * .2, 0, 7)); shape(coat, () => c.ellipse(0, 0, 12, 11, 0, 0, 7)); shape(dark, () => ear ? c.ellipse(-8, 3, 5, 11, .25, 0, 7) : (c.moveTo(-9, -6), c.lineTo(-7, -21), c.lineTo(2, -10), c.closePath()));
  c.fillStyle = coat === "#3b3532" ? "#f7f0dc" : INK; c.beginPath(); c.arc(4, -2, 2.1, 0, 7); c.fill(); if (coat === "#3b3532") { c.fillStyle = INK; c.beginPath(); c.arc(4.6, -2, 1.1, 0, 7); c.fill(); } c.fillStyle = INK; c.beginPath(); c.ellipse(22 + s(9) * 5, 2 - bark * 4, 3.4, 2.7, 0, 0, 7); c.fill(); if (!bark && s(10) > .45) shape("#e58a8a", () => c.ellipse(12, 12, 3, 5, 0, 0, 7));
  if (bark > .3) { c.lineWidth = 2.4; c.beginPath(); for (const a of [-.5, 0, .5]) { c.moveTo(34 + s(9) * 5, a * 16); c.lineTo(45 + s(9) * 5, a * 28); } c.stroke(); } c.restore();
  c.strokeStyle = "#c4453a"; c.lineWidth = 3.4; c.beginPath(); c.moveTo(nx - 6, ny - 5); c.lineTo(nx + 7, ny + 3); c.stroke(); c.restore();
}

const TRAINING = { pic: null, id: "", act: "", from: 0, biscuit: 0, takes: 1700 };
function paintLesson(now) {
  const c = TRAINING.pic.getContext("2d"), t = (now - TRAINING.from) / TRAINING.takes, act = t < 1 || calm ? TRAINING.act : ""; c.setTransform(2, 0, 0, 2, 0, 0);
  c.fillStyle = "#bfe0ea"; c.fillRect(0, 0, 372, 210); c.fillStyle = "#a8c98a"; c.beginPath(); c.moveTo(0, 96); c.quadraticCurveTo(110, 66, 220, 92); c.quadraticCurveTo(300, 74, 372, 90); c.lineTo(372, 210); c.lineTo(0, 210); c.fill(); c.fillStyle = "#8db56a"; c.fillRect(0, 128, 372, 82);
  c.strokeStyle = INK; c.lineWidth = 1.6; c.fillStyle = "#8a6240"; for (let x = 6; x < 372; x += 30) { c.beginPath(); c.roundRect(x, 84, 7, 47, 2); c.fill(); c.stroke(); } for (const y of [94, 111]) { c.beginPath(); c.rect(-3, y, 378, 6); c.fill(); c.stroke(); }
  c.strokeStyle = "#6f9a4f"; c.lineWidth = 2; for (let i = 0; i < 26; i++) { const x = scatter(i, 1) * 372, y = 140 + scatter(i, 2) * 64; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 2, y - 6); c.moveTo(x, y); c.lineTo(x + 3, y - 5); c.stroke(); }
  c.save(); c.translate(164, 188); c.scale(1.35, 1.35); paintTrainee(c, TRAINING.id, act, calm ? .6 : Math.min(1, Math.max(0, t)), now); c.restore();
  const b = (now - TRAINING.biscuit) / 420; if (!calm && b >= 0 && b < 1) { c.save(); c.translate(360 - b * 118, 150 - Math.sin(b * Math.PI) * 60); c.rotate(b * 7); c.fillStyle = "#d59a4c"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); for (const [x, y] of [[-6, -3], [-6, 3], [6, 3], [6, -3]]) { c.moveTo(x + 4, y); c.arc(x, y, 4, 0, 7); } c.fill(); c.stroke(); c.fillRect(-6, -3, 12, 6); c.restore(); }
}
function keepTraining(now) { if (tab !== "training" || !TRAINING.pic || !TRAINING.pic.isConnected) { TRAINING.pic = null; return; } paintLesson(now); if (!calm) requestAnimationFrame(keepTraining); }

async function drawTraining(said = "", focus = "") {
  const d = await get("training"), entering = tab !== "training"; tab = "training"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, d.dog ? `Teaching ${d.dog}` : "Teaching a dog")];
  if (!d.dog) return fill(head, el("p", {}, "Nobody has a dog at the moment. If you live here, you could always get one."), el("button", { className: "action", onclick: () => drawYou() }, "Go home and think about it"));
  const running = TRAINING.pic && TRAINING.pic.isConnected, pic = running ? TRAINING.pic : el("canvas", { width: 744, height: 420, className: "bench lesson", role: "img" }); TRAINING.pic = pic; TRAINING.id = d.id; if (entering) { TRAINING.act = ""; TRAINING.from = TRAINING.biscuit = -9999; }
  pic.setAttribute("aria-label", `${d.dog}, on the grass, ${TRAINING.act ? d.does[TRAINING.act] : "looking at you"}`);
  let busy = false; const send = async (body, next) => { if (busy) return; busy = true; const got = await post("training", body).catch(() => ({ ok: false, said: `${d.dog} didn’t hear you. Try that again.` })); if (tab !== "training") return; if (got.ok) { const now = performance.now(); if (got.did) { TRAINING.act = got.did; TRAINING.from = now; if (got.did === "speak" && sound.on && sound.audio) { const at = sound.audio.currentTime; for (const [wait, pitch] of [[.1, 330], [.42, 300]]) sound.tone(pitch, at + wait, .13, .07, 170, "sawtooth"); } } else if (body.do === "answer") { if (body.how === "biscuit") { TRAINING.biscuit = now; if (sound.on && sound.audio) sound.snap(); } } } await drawTraining(got.said, next); };
  const button = (key, text, body, plain, off, next) => el("button", { className: `action${plain ? " plain" : ""}`, disabled: off, "data-spot": key, onclick: () => send(body, next) }, text), words = Object.entries(d.words);
  const right = d.waiting && d.last.did === d.last.word;
  fill(head, el("p", {}, d.yours ? "" : `${d.dog} belongs to ${d.owner}, who says that you can borrow the dog for as long as you like. `, "Say something, see what happens, and say what you think of it. ", el("b", {}, "A biscuit means “do that again when you hear that”,"), " whatever it was that the dog had just done."), pic,
    el("p", { className: "answer", role: "status" }, said || `${d.dog} is looking at you, as if you had a biscuit.`),
    el("div", { className: "row", role: "group", "aria-label": "What you think of that" }, button("biscuit", `Biscuit (${d.left})`, { do: "answer", how: "biscuit" }, false, !d.waiting || !d.left, d.last ? d.last.word : ""), button("good", "Good dog", { do: "answer", how: "good" }, true, !d.waiting, d.last ? d.last.word : ""), button("no", "No", { do: "answer", how: "no" }, true, !d.waiting, d.last ? d.last.word : "")),
    d.left ? null : el("p", { className: "small quiet" }, d.full),
    el("h3", {}, "Say"), el("div", { className: "sayings" }, words.map(([key, text]) => { const it = d.thinks[key]; return el("div", {}, button(key, text, { do: "say", word: key }, true, false, d.left ? "biscuit" : "good"), el("p", { className: it.right && it.sure === 2 ? "knows" : "quiet" }, it.text)); })),
    d.always ? el("p", { className: "small quiet" }, `${d.yours ? "You’ve noticed" : `${d.owner} says`} that ${d.dog} is always ${d.does[d.always]}, whatever anybody says.`) : null,
    d.ready ? el("div", { className: "row" }, el("button", { className: "action", onclick: () => performAll(d) }, "Show everybody on the green")) : null, el("p", { className: "quiet gap" }, d.star ? "There is a gold star for teaching a dog all six." : `${d.dog} knows ${NUMBERED[d.knows.length] === "no" ? "none" : NUMBERED[d.knows.length]} of the six. Teach a dog all of them, and there’s a gold star for it.`));
  if (focus && (document.activeElement === document.body || !document.activeElement)) { const b = content.querySelector(`[data-spot="${focus}"]`); if (b && !b.disabled) b.focus({ preventScroll: true }); }
  if (entering && innerWidth <= 900) pic.scrollIntoView({ block: "start" });
  if (!running) requestAnimationFrame(keepTraining); else if (calm) paintLesson(performance.now());
}
/* All six, one after the other. */
async function performAll(d) {
  const got = await post("training", { do: "show" }).catch(() => ({ ok: false, said: "It has come on to rain. Try that again." })); if (tab !== "training") return; if (!got.ok) return drawTraining(got.said);
  for (const b of content.querySelectorAll("button:not(.link)")) b.disabled = true; const says = content.querySelector(".answer");
  if (!calm) for (const word of Object.keys(d.words)) { says.textContent = `“${d.words[word]}.”`; TRAINING.act = word; TRAINING.from = performance.now(); await new Promise(r => setTimeout(r, TRAINING.takes + 150)); if (tab !== "training") return; }
  if (sound.on && sound.audio) sound.crowd(); drawTraining(got.said);
}
