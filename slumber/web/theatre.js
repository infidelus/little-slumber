/* The village pantomime: casting it, and watching it on a very small stage. */
"use strict";

const STAGE = { w: 760, h: 430, floor: 350 };
const PLACES = { fairy: 130, dame: 245, hero: 365, front: 520, back: 480, villain: 640 };
let performance_ = null;            // what is being watched at the moment, if anything

/* One actor, in costume over their own coat. (x, y) is where the feet go. */
function actor(c, a, x, y, k, talking, time) {
  const skin = ["#f0cfae", "#e8bd95", "#c99266", "#9a6844", "#f3d9c0"][Math.floor(scatter(Number(a.id.slice(1)), 5) * 5)], coat = world.coats[a.coat];
  const tall = a.age < 16 ? .78 : { short: .9, middling: 1, tall: 1.1 }[a.height], bob = talking && !calm ? Math.abs(Math.sin(time / 130)) * 1.2 : 0;
  c.save(); c.translate(x, y); c.scale(k * tall, k * tall);
  c.fillStyle = "rgba(20,10,10,.3)"; c.beginPath(); c.ellipse(0, 0, 6, 1.6, 0, 0, 7); c.fill();
  c.translate(0, -bob); c.strokeStyle = INK; c.lineWidth = 1.5; c.lineCap = "round";
  const shape = (fill, ...p) => { c.fillStyle = fill; c.beginPath(); p.forEach(([u, v], i) => i ? c.lineTo(u, v) : c.moveTo(u, v)); c.closePath(); c.fill(); c.lineWidth = .7; c.stroke(); };
  if (a.slot === "fairy") { c.globalAlpha = .85; for (const s of [-1, 1]) { c.fillStyle = "#e9f2ff"; c.beginPath(); c.ellipse(s * 5, -10, 4.6, 2.6, s * -.6, 0, 7); c.fill(); c.lineWidth = .5; c.stroke(); } c.globalAlpha = 1; }
  if (a.slot === "villain") shape("#33203c", [-2.5, -11.5], [2.5, -11.5], [6.6, -.8], [-6.6, -.8]);
  c.lineWidth = 1.6; c.beginPath(); c.moveTo(-1.5, -5); c.lineTo(-1.8, 0); c.moveTo(1.5, -5); c.lineTo(1.8, 0); c.stroke();
  if (a.slot === "dame") { shape("#d9628f", [-2.6, -11.5], [2.6, -11.5], [7, -1], [-7, -1]); shape("#fff3f7", [-1.6, -8], [1.6, -8], [3, -1.6], [-3, -1.6]); }
  else if (a.slot === "fairy") { shape(coat, [-2.6, -11.5], [2.6, -11.5], [3, -6.5], [-3, -6.5]); shape("#f6d9ee", [-3, -7], [3, -7], [6, -3.4], [-6, -3.4]); }
  else shape(coat, [-3.8, -4], [-2.6, -11.5], [2.6, -11.5], [3.8, -4]);
  c.lineWidth = 1.3; const lift = talking && !calm ? Math.sin(time / 170) * 1.6 : 0;
  c.beginPath(); c.moveTo(-2.6, -10); c.lineTo(-5.6, -7 + lift); c.moveTo(2.6, -10); c.lineTo(5.8, talking ? -12 - lift : -7); c.stroke();
  c.fillStyle = skin; c.beginPath(); c.arc(0, -13.8, 2.9, 0, 7); c.fill(); c.lineWidth = .7; c.stroke();
  c.fillStyle = INK; for (const s of [-1, 1]) { c.beginPath(); c.arc(s * 1.05, -14.1, .36, 0, 7); c.fill(); }
  c.beginPath(); if (talking) c.ellipse(0, -12.5, .8, calm ? .5 : .3 + Math.abs(Math.sin(time / 90)) * .6, 0, 0, 7); else { c.arc(0, -13.2, 1.1, .4, 2.7); } talking ? c.fill() : c.stroke();
  if (a.slot === "hero") { shape("#4d7a45", [-3.6, -15.2], [3.6, -15.2], [2.4, -18], [-1.6, -18.2]); c.strokeStyle = "#e0ae4d"; c.lineWidth = .9; c.beginPath(); c.moveTo(2, -17); c.lineTo(4.6, -21); c.stroke(); }
  if (a.slot === "villain") { shape("#1d1a22", [-4.6, -15.6], [4.6, -15.6], [4.6, -16.5], [2.6, -16.5], [2.4, -21], [-2.4, -21], [-2.6, -16.5], [-4.6, -16.5]); c.lineWidth = .8; c.beginPath(); c.moveTo(-2, -12.4); c.quadraticCurveTo(-.9, -13.6, 0, -13); c.quadraticCurveTo(.9, -13.6, 2, -12.4); c.stroke(); }
  if (a.slot === "dame") { c.fillStyle = "#f08a3c"; for (const [u, v, r] of [[-2.6, -16, 1.9], [0, -17.6, 2.3], [2.6, -16, 1.9], [-3.4, -13.6, 1.3], [3.4, -13.6, 1.3]]) { c.beginPath(); c.arc(u, v, r, 0, 7); c.fill(); c.lineWidth = .5; c.stroke(); } c.fillStyle = "#e2475f"; for (const s of [-1, 1]) { c.beginPath(); c.arc(s * 1.8, -12.9, .6, 0, 7); c.fill(); } }
  if (a.slot === "fairy") { shape("#f3d36b", [-2.4, -16], [-2.6, -18.6], [-1, -17.2], [0, -19.4], [1, -17.2], [2.6, -18.6], [2.4, -16]); c.strokeStyle = "#8a6b2a"; c.lineWidth = .8; const v = talking ? -12 - lift : -7; c.beginPath(); c.moveTo(5.8, v); c.lineTo(8, v - 5); c.stroke(); c.fillStyle = "#ffe28a"; c.beginPath(); c.arc(8, v - 5.6, 1.4, 0, 7); c.fill(); }
  c.restore();
}

/* Two people and one animal. The head is worn by whoever is in front, and the other one takes it on trust. */
function beastOf(c, kind, front, back, x, y, k, talking, time) {
  const hide = { cow: "#f3efe6", horse: "#a8744a", cat: "#d98a3d" }[kind], split = talking === "back" && !calm ? Math.sin(time / 160) * .8 : 0;
  c.save(); c.translate(x, y); c.scale(k, k); c.strokeStyle = INK; c.lineCap = "round";
  c.fillStyle = "rgba(20,10,10,.3)"; c.beginPath(); c.ellipse(0, 0, 15, 2.2, 0, 0, 7); c.fill();
  const step = talking && !calm ? Math.sin(time / 130) * 1.2 : 0;
  for (const [u, s, who] of [[-9, step, back], [-6, -step, back], [6, step, front], [9, -step, front]]) { c.strokeStyle = who ? world.coats[who.coat] : "#6b5b4a"; c.lineWidth = 2.6; c.beginPath(); c.moveTo(u, -6); c.lineTo(u + s, -.6); c.stroke(); c.strokeStyle = INK; c.lineWidth = 2.6; c.beginPath(); c.moveTo(u + s, -.5); c.lineTo(u + s + 1, -.5); c.stroke(); }
  c.lineWidth = .8; c.strokeStyle = INK; c.fillStyle = hide;
  c.beginPath(); c.moveTo(-12, -6 + split); c.quadraticCurveTo(-14, -15 + split, -6, -15 + split); c.quadraticCurveTo(0, -12.6, 6, -15); c.quadraticCurveTo(12, -15, 11.5, -6); c.quadraticCurveTo(0, -4, -12, -6 + split); c.fill(); c.stroke();
  if (kind === "cow") { c.fillStyle = "#3b3532"; for (const [u, v, r] of [[-7, -11, 2.6], [1, -9, 2], [7, -11.5, 1.8]]) { c.beginPath(); c.ellipse(u, v, r, r * .75, .4, 0, 7); c.fill(); } }
  if (kind === "cat") { c.strokeStyle = "#a55f1f"; c.lineWidth = 1; for (let u = -9; u < 9; u += 4) { c.beginPath(); c.moveTo(u, -13.6); c.lineTo(u + 1, -9.5); c.stroke(); } }
  c.strokeStyle = INK; c.lineWidth = 1.2; c.beginPath(); c.moveTo(-12.6, -11 + split); c.quadraticCurveTo(-18, -12 + step * 2, -16, kind === "cat" ? -20 : -4); c.stroke();
  const nod = talking === "front" && !calm ? Math.sin(time / 140) * 1.3 : 0; c.translate(13, -17 + nod); c.lineWidth = .8; c.fillStyle = hide;
  if (kind === "cat") { for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 1.2, -4); c.lineTo(s * 4.2, -8.4); c.lineTo(s * 4.8, -2.4); c.fill(); c.stroke(); } c.beginPath(); c.arc(0, 0, 5.2, 0, 7); c.fill(); c.stroke(); }
  else { for (const s of [-1, 1]) { c.beginPath(); c.ellipse(s * 4.6 - 1, -3.6, 2.4, 1.1, s * -.5, 0, 7); c.fill(); c.stroke(); } c.beginPath(); c.ellipse(0, 0, 4.2, 5.6, -.25, 0, 7); c.fill(); c.stroke(); c.fillStyle = kind === "cow" ? "#eeb3ab" : "#8d5d39"; c.beginPath(); c.ellipse(1.6, 4, 3.3, 2.3, -.2, 0, 7); c.fill(); c.stroke(); }
  if (kind === "cow") { c.lineWidth = 1.4; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 2, -5); c.quadraticCurveTo(s * 4, -7, s * 3.4, -9); c.stroke(); } }
  if (kind === "horse") { c.fillStyle = "#4b3323"; c.beginPath(); c.moveTo(-1.5, -5.4); c.quadraticCurveTo(-7, -3, -7, 5); c.lineTo(-3.6, 1); c.fill(); }
  c.fillStyle = "#fff"; for (const s of [-1, 1]) { c.beginPath(); c.arc(s * 1.8, -1.2, 1.5, 0, 7); c.fill(); c.lineWidth = .5; c.stroke(); } c.fillStyle = INK; c.beginPath(); c.arc(-1.4, -1, .6, 0, 7); c.fill(); c.beginPath(); c.arc(2.4, -1.5, .6, 0, 7); c.fill();
  c.restore();
}

function scenery(c, kind, night) {
  const { w, floor } = STAGE, sky = c.createLinearGradient(0, 40, 0, floor);
  sky.addColorStop(0, night ? "#26315f" : "#8fc3d6"); sky.addColorStop(1, night ? "#5a5f92" : "#e4eed8"); c.fillStyle = sky; c.fillRect(0, 0, w, floor); c.strokeStyle = INK; c.lineWidth = 1.5;
  c.fillStyle = night ? "#f4ecc8" : "#f3c94f"; c.beginPath(); c.arc(150, 95, 24, 0, 7); c.fill(); c.strokeStyle = "#0006"; c.beginPath(); c.moveTo(150, 71); c.lineTo(150, 0); c.stroke(); c.strokeStyle = INK;
  const box = (x, y, wide, high, colour) => { c.fillStyle = colour; c.fillRect(x, y, wide, high); c.strokeRect(x, y, wide, high); };
  if (kind === "beanstalk") {
    box(500, 190, 150, 160, "#e6d3a8"); c.fillStyle = "#b5874a"; c.beginPath(); c.moveTo(480, 192); c.lineTo(575, 120); c.lineTo(670, 192); c.closePath(); c.fill(); c.stroke(); box(555, 270, 40, 80, "#7c4a35"); box(515, 220, 32, 32, "#9cc7d3");
    if (night) { c.strokeStyle = "#3f7a3b"; c.lineWidth = 13; c.beginPath(); c.moveTo(310, floor); for (let y = floor; y > 0; y -= 10) c.lineTo(310 + Math.sin(y / 28) * 16, y); c.stroke(); c.fillStyle = "#5f9e4c"; for (let y = 320, s = 1; y > 40; y -= 38, s = -s) { c.beginPath(); c.ellipse(310 + s * 30, y, 22, 10, s * -.4, 0, 7); c.fill(); } }
  } else if (kind === "palace") {
    for (const x of [230, 340, 450, 560]) { box(x, 110, 26, 240, "#efe3ee"); box(x - 7, 100, 40, 12, "#cfa9c4"); }
    box(286, 180, 24, 60, "#f7e7a6"); box(506, 180, 24, 60, "#f7e7a6"); c.fillStyle = "#f6f1de"; c.beginPath(); c.arc(423 - 15, 92, 26, 0, 7); c.fill(); c.stroke(); c.beginPath(); c.moveTo(408, 92); c.lineTo(408, 72); c.moveTo(408, 92); c.lineTo(400, 78); c.stroke();
  } else {
    [[210, 150, 70], [285, 110, 60], [350, 170, 80], [560, 130, 70]].forEach(([x, y, wide], i) => { box(x, y, wide, floor - y, ["#b98d6b", "#a9756a", "#c9a877", "#9d8aa0"][i]); c.fillStyle = "#f5dd8d"; for (let v = y + 18; v < 300; v += 44) for (let u = x + 12; u < x + wide - 14; u += 26) { c.fillRect(u, v, 13, 20); } });
    box(455, 70, 56, floor - 70, "#c6b88e"); c.fillStyle = "#58705f"; c.beginPath(); c.moveTo(450, 70); c.lineTo(483, 14); c.lineTo(516, 70); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#fff"; c.beginPath(); c.arc(483, 100, 19, 0, 7); c.fill(); c.stroke(); c.beginPath(); c.moveTo(483, 100); c.lineTo(483, 86); c.moveTo(483, 100); c.lineTo(493, 104); c.stroke();
  }
}

function drawStage(c, p, look, time) {
  const { w, h, floor } = STAGE, by = Object.fromEntries(p.cast.map(a => [a.slot, a])), who = (s) => by[s].here ? by[s] : null;
  c.clearRect(0, 0, w, h); scenery(c, p.scenery, look.night);
  c.fillStyle = "#a9794f"; c.fillRect(0, floor, w, h - floor); c.strokeStyle = "#7d5636"; c.lineWidth = 1; for (let x = -200; x < w + 200; x += 46) { c.beginPath(); c.moveTo(w / 2 + (x - w / 2) * .8, floor); c.lineTo(x, h); c.stroke(); }
  if (look.speaker) { const x = look.speaker === "back" || look.speaker === "front" ? 505 : PLACES[look.speaker], g = c.createRadialGradient(x, 320, 10, x, 320, 110); g.addColorStop(0, "rgba(255,240,180,.55)"); g.addColorStop(1, "rgba(255,240,180,0)"); c.fillStyle = g; c.fillRect(x - 120, 180, 240, 220); }
  for (const s of ["fairy", "dame", "hero", "villain"]) {
    const talking = look.speaker === s, y = floor + (talking ? 34 : 22);
    if (who(s)) actor(c, who(s), PLACES[s], y, 7.2, talking, time);
    else { c.strokeStyle = "#8a6b3a"; c.lineWidth = 5; c.beginPath(); c.moveTo(PLACES[s], y); c.lineTo(PLACES[s], y - 105); c.stroke(); c.fillStyle = "#d9b45c"; c.beginPath(); c.moveTo(PLACES[s] - 16, y - 136); c.lineTo(PLACES[s] + 16, y - 136); c.lineTo(PLACES[s] + 9, y - 98); c.lineTo(PLACES[s] - 9, y - 98); c.fill(); }
  }
  beastOf(c, p.beast, who("front"), who("back"), 505, floor + 30, 5, ["front", "back"].includes(look.speaker) ? look.speaker : "", time);
  // The curtains, and the backs of everybody's heads.
  const open = look.open, cloth = (x0, x1) => { const g = c.createLinearGradient(x0, 0, x1, 0); for (let i = 0; i <= 8; i++) g.addColorStop(i / 8, i % 2 ? "#8f2430" : "#b93542"); c.fillStyle = g; c.fillRect(Math.min(x0, x1), 0, Math.abs(x1 - x0), h - 26); };
  const wide = 62 + (w / 2 - 62) * (1 - open); cloth(0, wide); cloth(w, w - wide);
  c.fillStyle = "#a02c39"; c.fillRect(0, 0, w, 30); for (let x = 0; x < w; x += 76) { c.beginPath(); c.arc(x + 38, 30, 38, 0, Math.PI); c.fill(); c.strokeStyle = "#e0ae4d"; c.lineWidth = 3; c.stroke(); }
  c.fillStyle = "#172421"; c.fillRect(0, h - 26, w, 26);
  for (let i = 0; i < 19; i++) { const jump = look.loud && !calm ? Math.abs(Math.sin(time / 110 + i * 1.7)) * 9 : 0, x = 20 + i * 40, y = h - 18 - scatter(i, 2) * 10 - jump; c.fillStyle = "#172421"; c.beginPath(); c.arc(x, y, 14, 0, 7); c.fill(); if (scatter(i, 7) > .55) { c.fillRect(x - 17, y - 10, 34, 5); c.fillRect(x - 10, y - 24, 20, 16); } else if (scatter(i, 7) > .3) { c.beginPath(); c.arc(x, y - 16, 5, 0, 7); c.fill(); } }
}

const SHOUTS = { boo: "Boo!", behind: "He's behind you!", oh: "Oh no it isn't!" };
const HEARD = ["You were loud. A baby has joined in.", "Your neighbour has moved their ear trumpet to the other side.", "A small child looks at you with respect.", "That came out louder than you meant. Nobody minds.", "Somebody passes you a toffee."];
const UNHEARD = ["You kept quiet. The infants covered for you.", "You mouthed it.", "You were unwrapping a sweet at the time."];

async function drawPanto(p) {
  if (performance_) { performance_.stop = true; performance_ = null; }
  p = p || await get("panto"); if (!p) { tab = "panto"; chosen = null; content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news"); return fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The pantomime"), el("p", { className: "gap" }, "It is in the village hall on the twenty-ninth of December. Oh no, it isn’t. It is, though.")); } tab = "panto"; chosen = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const stage = el("canvas", { width: STAGE.w * 2, height: STAGE.h * 2, className: "stage", role: "img", "aria-label": `The stage, with the cast of ${p.play}` }), c = stage.getContext("2d"); c.scale(2, 2);
  const look = { open: 1, speaker: "", night: false, loud: false }, below = el("div");
  fill(el("button", { className: "link", onclick: () => { if (performance_) performance_.stop = true; performance_ = null; goBack(); } }, "Back"), el("h2", { className: "gap" }, p.play),
    el("p", { className: "quiet" }, p.done ? `The village pantomime, ${p.year}.` : p.playing ? "It has started! There is a seat at the end of the third row." : "The village pantomime. In the hall on 29 December, at half past six. Bring a cushion."), stage, below);
  const me = { stop: false }; performance_ = me;
  const paint = (time) => { if (me.stop || !stage.isConnected) return; look.open += ((look.want ?? 1) - look.open) * .06; drawStage(c, p, look, time); if (!calm || me.dirty !== look.speaker) me.dirty = look.speaker; requestAnimationFrame(paint); };
  requestAnimationFrame(paint);
  if (p.script.length) return offerSeat(p, look, below, me);
  castList(p, below);
}

function castList(p, below) {
  const send = async (body) => { const top = content.scrollTop; await drawPanto(await post("panto", body).catch(() => null)); content.scrollTop = top; };
  const about = (a) => `${a.name}, ${a.age}: ${a.traits.map(t => ({ early: "early bird", nightowl: "night owl" })[t] || t).join(", ")}`;
  const which = el("select", { "aria-label": "Which pantomime", onchange: () => send({ play: which.value }) }, p.plays.map(t => el("option", { value: t, selected: t === p.play }, t)));
  below.replaceChildren(...[
    p.may_cast ? el("p", { className: "gap" }, "You may change the cast until the day. At present the parts have gone to whoever put their hand up. What goes wrong will depend on who they are, and on whether they get on.") : null,
    p.may_cast ? el("div", { className: "part" }, el("label", {}, "The pantomime", which)) : null,
    ...p.cast.map(a => {
      if (!p.may_cast) return el("div", { className: "line" }, el("time", {}, a.part), link(a));
      const pick = el("select", { "aria-label": a.part, onchange: () => send({ slot: a.slot, id: pick.value }) }, p.actors.map(x => el("option", { value: x.id, selected: x.id === a.id }, about(x))));
      return el("div", { className: "part" }, el("label", {}, el("b", {}, a.part[0].toUpperCase() + a.part.slice(1)), el("span", { className: "quiet" }, a.hint), pick));
    }),
    p.notes.length ? el("h3", {}, `At rehearsal${p.rehearsed ? ` (${p.rehearsed} so far)` : ""}`) : null, ...p.notes.map(n => el("div", { className: "line" }, n[0].toUpperCase() + n.slice(1)))].filter(Boolean));
}

function offerSeat(p, look, below, me) {
  const verdict = (q) => q.done ? el("div", { className: "verdict" }, el("p", {}, el("b", {}, `${q.marks} biscuit${q.marks === 1 ? "" : "s"} out of five. `), q.review)) : el("p", { className: "quiet" }, "The critic is still looking for a pencil. The verdict will be in when the hall empties." + (state.speed ? "" : " The village clock is stopped, so that may be some time."));
  const said = (line) => { const a = p.cast.find(a => a.slot === line[0]); return line[1] === "line" ? el("div", { className: "said" }, el("b", {}, a.part[0].toUpperCase() + a.part.slice(1)), " ", line[2]) : el("div", { className: "said direction" }, line[2]); };
  const seat = el("button", { className: "action gap", onclick: () => play().catch(() => {}) }, p.done ? "Watch it again" : "Take your seat");
  below.replaceChildren(p.done ? verdict(p) : "", seat, el("h3", { className: "castlist" }, "The cast"), ...p.cast.map(a => el("div", { className: "line" }, el("time", {}, a.part), a.here ? link(a) : `${a.name}, who has left`)));

  async function play() {
    const now = el("div", { className: "caption-line", "aria-live": "polite" }), shout = el("div", { className: "row shout" }), past = el("div", { className: "script" });
    let hurry = false, skip = () => {};
    const wait = (ms) => new Promise(done => { const t = setTimeout(done, ms); skip = () => { clearTimeout(t); done(); }; });
    below.replaceChildren(now, shout, el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: () => skip() }, "Next line"), el("button", { className: "action plain", onclick: () => { hurry = true; skip(); } }, "Skip to the end")), past);
    look.open = 0; look.want = 1; look.night = false; let scenes = 0;
    for (const line of p.script) {
      if (me.stop) return;
      const [slot, kind, text] = line; look.speaker = kind === "line" ? slot : ""; look.loud = kind in SHOUTS;
      if (kind === "scene" && scenes++) { look.want = 0; if (!hurry) await wait(1100); look.night = true; look.want = 1; }
      if (now.firstChild) past.prepend(...now.childNodes);
      now.replaceChildren(said(line)); let heard = false;
      if (kind in SHOUTS && !hurry) {
        shout.replaceChildren(el("button", { className: "action", onclick: () => { heard = true; shout.replaceChildren(); sound.crowd(); skip(); } }, text));
        await wait(4500); shout.replaceChildren(); now.append(el("div", { className: "said direction" }, (heard ? HEARD : UNHEARD)[Math.floor(Math.random() * (heard ? HEARD : UNHEARD).length)])); await wait(heard ? 2200 : 1800);
      } else if (!hurry) await wait(1500 + text.split(" ").length * 210);
    }
    if (me.stop) return;
    look.speaker = ""; look.loud = true; look.want = 0; sound.crowd(); past.prepend(...now.childNodes);
    // The verdict may not be in yet, if the village clock is behind.
    for (let q = p; !me.stop; q = await get("panto")) { now.replaceChildren(verdict(q)); if (q.done) break; await wait(2000); }
    shout.replaceChildren(el("button", { className: "action plain", onclick: () => drawPanto().catch(() => {}) }, "Leave the hall"));
    await wait(5000); look.loud = false;
  }
}
