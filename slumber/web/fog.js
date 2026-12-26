/* Walking about in the fog with somebody who is lost. Who they are and what they want comes from slumber/fog.py. */
"use strict";

/* What you can hear, from how many steps away, what it sounds like written down, and how to make the noise. */
const EARFUL = [
  ["pond", 11, "the ducks", ["quack", "quack quack"], () => sound.quack(0)],
  ["church", 17, "the church clock", ["bong"], () => sound.bell(0, 262, .8)],
  ["pub", 10, "the piano in the pub", ["plinky plonk", "plonk"], () => [392, 523, 494, 392, 330].forEach((p, i) => sound.tone(p, i * .16, .3, .1, p, "triangle"))],
  ["school", 9, "a recorder, at the school", ["toot", "toot, squeak"], () => [523, 587, 659, 1480].forEach((p, i) => sound.tone(p, i * .24, .22, .06))],
  ["field", 12, "the sheep", ["baa", "baa?"], () => { for (let i = 0; i < 6; i++) sound.tone(330 + (i % 2) * 26, i * .08, .09, .05, 310, "sawtooth"); }],
  ["farm", 13, "a cow, at the farm", ["moo"], () => { sound.tone(150, 0, 1, .12, 112, "sawtooth"); sound.tone(152, .1, .9, .1, 114); }],
  ["wood", 12, "the rooks in the wood", ["caw", "caw caw"], () => sound.caw(0)],
  ["allotments", 8, "the hens, by the allotments", ["cluck", "bk-bk-bk"], () => { for (const i of [0, .13, .26, .5]) sound.tone(620, i, .06, .07, 420, "triangle"); }],
  ["hall", 8, "somebody counting, in the hall", ["and one, two, three"], () => [0, .3, .6].forEach((t, i) => sound.tone(i ? 210 : 260, t, .12, .12, 150, "triangle"))],
  ["bakery", 6, "bread, which you can only smell", ["mmm"], () => {}],
  ["river", 6, "the river", ["trickle", "gurgle"], () => { for (let i = 0; i < 7; i++) sound.tone(500 + scatter(i, 3) * 700, i * .07, .06, .03, 900); }],
];
const UNDERFOOT = { "#": "on the road", "=": "on the bridge", ",": "on a path", ".": "on grass", "g": "on very short grass, which must be the green", "^": "in somebody’s flowers, so there is a house here", "a": "in somebody’s cabbages", "f": "in a ploughed field", "T": "under a tree" };
const FEELING = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] }, GROPE = { every: 175, sight: 2.5, zoom: 2.6 };

const groundAt = (x, y) => (world.map[y] || "")[x];
/* Which way something is, for a person who has only got a map to go by. */
function whichWay(dx, dy) { const up = dy < 0 ? "up" : "down", side = dx < 0 ? "to the left" : "to the right"; return Math.abs(dx) > Math.abs(dy) * 2.4 ? side : Math.abs(dy) > Math.abs(dx) * 2.4 ? `${up} the map` : `${up} and ${side}`; }
/* Everything within earshot, with the nearest first. */
function withinEarshot(x, y) {
  const found = [];
  for (const [id, reach, name, words, noise] of EARFUL) {
    let at = id === "river" ? null : world.places[id] && world.places[id].door, far = 99;
    if (id === "river") { for (let i = -reach; i <= reach; i++) if (groundAt(x + i, y) === "~" && Math.abs(i) < far) { far = Math.abs(i); at = [x + i, y]; } } else if (at) far = Math.hypot(at[0] - x, at[1] - y);
    if (at && far <= reach) found.push({ id, name, words, noise, dx: at[0] - x, dy: at[1] - y, far, near: 1 - far / (reach + 2) });
  }
  return found.sort((a, b) => a.far - b.far);
}

let groping = null;                              // where you have got to, in case you look at something else
async function drawFog(said = "") {
  const d = await get("fog"), entering = tab !== "fog"; tab = "fog"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Lost in the fog")], answer = () => said ? el("p", { className: "answer", role: "status" }, said) : null;
  const tally = d.total ? el("p", { className: "quiet gap" }, `You have found ${d.total === 1 ? "one person" : `${d.total} people`} altogether, ${d.clean === d.total ? "and never had to ask the way" : d.clean ? `${d.clean} of them without asking the way` : "and asked the way every time"}.`) : null;
  if (d.why) return fill(head, answer(), el("p", {}, `${d.why[0].toUpperCase()}${d.why.slice(1)}.`), tally);
  if (d.found >= d.of) return fill(head, answer(), el("p", {}, "That is everybody. You have been all round, calling, and the only answer was a sheep."), tally);
  const key = `${world.names.village} ${d.day} ${d.found}`; if (!groping || groping.key !== key) groping = { key, x: d.at[0], y: d.at[1], sx: d.at[0], sy: d.at[1], tail: [d.at[0] - 1, d.at[1]], tx: d.at[0] - 1, ty: d.at[1], steps: 0, spoke: 0 };
  const g = groping, W = 372, H = 300, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench trial feeling", tabIndex: 0, role: "application", "aria-label": "Fog. Use the arrow keys to walk, and Enter to knock at a door." }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status" }, said || `“Hello?” says ${d.who}. “Is that somebody?”`), ears = el("p", { className: "quiet" }), count = el("p", { className: "quiet gap" }), knocker = el("button", { className: "action" }, "Knock at the door");
  const you = figures.get(state.you), mine = you ? { ...you } : { coat: "blue", hat: "a bobble hat", height: "tall", age: 30, skin: "#e8bd95", hair: "#5b3a24", seed: .5 }, theirs = { coat: d.coat, hat: d.hat, height: "middling", age: 48, skin: "#e8bd95", hair: "#2f2622", seed: .2 };
  let busy = false, held = null, pressed = null, last = 0, wispy = null, turn = 0, called = 0;
  const here = () => { let best = null, near = 2; for (const p of Object.values(world.places)) if (p.w) { const far = Math.max(Math.abs(p.door[0] - g.x), Math.abs(p.door[1] - g.y)); if (far < near) { near = far; best = p; } } return best; };
  const listen_ = () => {
    const all = withinEarshot(g.x, g.y); ears.textContent = `You are standing ${UNDERFOOT[groundAt(g.x, g.y)] || "on something"}. ${all.length ? `You can hear ${all.slice(0, 4).map(n => `${n.name}, ${n.far < 2 ? "right here" : `${whichWay(n.dx, n.dy)}${n.near > .6 ? " and close" : n.near < .3 ? ", a long way off" : ""}`}`).join("; ")}.` : "You can’t hear anything at all, which means that you aren’t near much."}`;
    count.textContent = g.steps ? `${g.steps} ${g.steps === 1 ? "step" : "steps"} so far.${d.knocks.length ? ` You have asked at ${d.knocks.length === 1 ? "one door" : `${d.knocks.length} doors`}.` : ""}` : "You haven’t moved yet."; knocker.disabled = busy || !here();
  };
  const step = (dx, dy) => {
    const there = groundAt(g.x + dx, g.y + dy);
    if (!there || !UNDERFOOT[there]) { if (sound.on && sound.audio) sound.tone(120, 0, .08, .16, 70, "triangle"); const bump = there === "B" ? "That was a building. It was there first." : there === "~" ? "That was water. It has gone over the top of your left boot." : "There is a hedge here, and then the rest of England."; if (says.textContent !== bump) says.textContent = bump; return false; }
    g.tail = [g.x, g.y]; g.x += dx; g.y += dy; g.steps++;
    if (g.steps === 14 || g.steps === 34) says.textContent = `“${d.says[g.spoke++ % d.says.length]}”`; else if (/^That was|^There is a hedge/.test(says.textContent)) says.textContent = "Keep going. It must be somewhere.";
    listen_(); return true;
  };
  const knock = async () => {
    const door = here(); if (busy || !door) return; busy = true; knocker.disabled = true; held = pressed = null; sound.rap();
    const got = await post("fog", { place: door.id, steps: g.steps, day: d.day }).catch(() => ({ ok: false, said: "Nobody heard you. Try again." })); busy = false; if (!pic.isConnected) return;
    if (!got.ok || got.right) { if (got.right) groping = null; const next = document.activeElement === pic; await drawFog(got.said); if (next) { const again = content.querySelector(".feeling"); if (again) again.focus({ preventScroll: true }); } return; }
    d.knocks.push(door.id); says.textContent = got.said; listen_();
  };
  knocker.onclick = knock;
  const KEYS = { ArrowLeft: "left", ArrowRight: "right", ArrowUp: "up", ArrowDown: "down", a: "left", d: "right", w: "up", s: "down" };
  pic.onkeydown = (e) => { if (e.ctrlKey || e.metaKey || e.altKey) return; const way = KEYS[e.key]; if (way) { e.preventDefault(); e.stopPropagation(); if (!e.repeat) { held = FEELING[way]; step(...held); last = performance.now(); } } else if (e.key === "Enter") { e.preventDefault(); if (!e.repeat) knock(); } };
  pic.onkeyup = (e) => { const way = KEYS[e.key]; if (way && held === FEELING[way]) held = null; }; pic.onblur = () => { held = null; };
  const point = (e) => { const r = pic.getBoundingClientRect(); pressed = [(e.clientX - r.left) / r.width * W - W / 2, (e.clientY - r.top) / r.height * H - H / 2]; };
  // Go mostly the way that you are pointing, and round things if you can.
  const towards = () => { const [px, py] = pressed; if (Math.hypot(px, py) < 16) return; const a = [Math.sign(px), 0], b = [0, Math.sign(py)], [one, two] = Math.abs(px) > Math.abs(py) ? [a, b] : [b, a], open = ([x, y]) => (x || y) && UNDERFOOT[groundAt(g.x + x, g.y + y)], slant = Math.min(Math.abs(px), Math.abs(py)) > 24; if (!open(one) && slant && open(two)) step(...two); else step(...one); };
  pic.onpointerdown = (e) => { e.preventDefault(); pic.focus({ preventScroll: true }); pic.setPointerCapture(e.pointerId); point(e); towards(); last = performance.now(); }; pic.onpointermove = (e) => { if (pressed) point(e); }; pic.onpointerup = pic.onpointercancel = () => { pressed = null; };
  fill(head, el("p", {}, `You have found ${d.who}, who wants ${d.place}. You know where that is on the map. What you don’t know is where you are.`), pic, says, el("div", { className: "row gap" }, knocker), count, ears,
    el("details", { className: "gap", open: false }, el("summary", {}, "How to find your way"), el("p", {}, "Hold down an arrow key, or press on the fog in the direction that you want to go. The top of the picture is the top of the map. Listen for things that you can find on the map, and work out where you must be. If you come to a door, you can knock, and they will tell you where it is. It’s better not to have to.")), tally);
  listen_();

  const began = performance.now(); last = began;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    if (!busy && now - last > GROPE.every) { if (held) { step(...held); last = now; } else if (pressed) { towards(); last = now; } }
    const k = calm ? 1 : .2; g.sx += (g.x - g.sx) * k; g.sy += (g.y - g.sy) * k; g.tx += (g.tail[0] - g.tx) * k; g.ty += (g.tail[1] - g.ty) * k;
    const z = GROPE.zoom, px = (g.sx + .5) * CELL, py = (g.sy + .6) * CELL, X = (x) => W / 2 + (x - px) * z, Y = (y) => H / 2 + (y - py) * z, see = GROPE.sight * CELL * z, moving = Math.abs(g.x - g.sx) + Math.abs(g.y - g.sy) > .06;
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#dfe3df"; c.fillRect(0, 0, W, H);
    c.save(); c.beginPath(); c.arc(W / 2, H / 2, see * 1.45, 0, 7); c.clip(); c.fillStyle = "#7e9a5b"; c.fillRect(0, 0, W, H); c.save(); c.translate(X(0), Y(0)); c.scale(z, z); c.drawImage(painter.sheet, 0, 0, painter.w * CELL, painter.h * CELL); c.restore();
    const pair = [[theirs, (g.tx + .5) * CELL, (g.ty + .75) * CELL], [mine, px, (g.sy + .75) * CELL]].sort((a, b) => a[2] - b[2]);
    for (const [f, x, y] of pair) { c.save(); c.translate(X(x), Y(y) - (moving && !calm ? Math.abs(Math.sin(now / 80 + x)) * 2 : 0)); figureOn(c, { ...f, x: 0, y: 0, moving: false, dog: "", id: "groping", inside: "", activity: "" }, z * .82); c.restore(); }
    c.fillStyle = "#dfe3df55"; c.fillRect(0, 0, W, H); c.restore();
    const murk = c.createRadialGradient(W / 2, H / 2, see * .55, W / 2, H / 2, see * 1.38); murk.addColorStop(0, "rgba(223,227,223,0)"); murk.addColorStop(.62, "rgba(223,227,223,.72)"); murk.addColorStop(1, "rgba(223,227,223,1)"); c.fillStyle = murk; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 9; i++) { const t = calm ? 0 : now / 26000, x = ((scatter(i, 2) + t * (1 + scatter(i, 4))) % 1.4 - .2) * W, y = scatter(i, 7) * H, r = 50 + scatter(i, 9) * 60, w = c.createRadialGradient(x, y, 0, x, y, r); w.addColorStop(0, i % 3 ? "rgba(240,243,240,.5)" : "rgba(196,204,202,.4)"); w.addColorStop(1, "rgba(240,243,240,0)"); c.fillStyle = w; c.fillRect(x - r, y - r, r * 2, r * 2); }
    // One noise at a time, in turn, at the edge of what you can see.
    if (now - called > 1500) { const all = withinEarshot(g.x, g.y); called = now; if (all.length) { const n = all[turn++ % all.length]; wispy = { ...n, word: n.words[turn % n.words.length], t: now }; if (sound.on && sound.audio && !document.hidden) fromOver(n); } }
    if (wispy && now - wispy.t < 1450) { const part = (now - wispy.t) / 1450, a = Math.atan2(wispy.dy, wispy.dx), x = W / 2 + Math.cos(a) * 132, y = H / 2 + Math.sin(a) * 118, size = 13 + wispy.near * 17; c.globalAlpha = Math.sin(Math.min(1, part * 1.05) * Math.PI) * .95; c.fillStyle = "#2e3a3a"; c.font = `italic ${size}px Fell, Georgia, serif`; c.textBaseline = "middle"; const wide = c.measureText(wispy.word).width / 2; c.textAlign = "center"; c.fillText(wispy.word, Math.max(wide + 6, Math.min(W - wide - 6, x)), y);
      c.strokeStyle = "#2e3a3a"; c.lineWidth = 1.6; for (const r of [84, 91]) { c.beginPath(); c.arc(W / 2, H / 2, r - part * 8, a - .13 - wispy.near * .1, a + .13 + wispy.near * .1); c.stroke(); } c.globalAlpha = 1; }
    if (here() && !busy) { const p = here(), x = X((p.door[0] + .5) * CELL), y = Y((p.door[1] - .7) * CELL) - 26 + (calm ? 0 : Math.sin(now / 300) * 2); c.fillStyle = "#fffaf0"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.arc(x, y, 9, 0, 7); c.fill(); c.stroke(); c.fillStyle = INK; c.font = "15px Fell, Georgia, serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("?", x, y + 1); }
    requestAnimationFrame(paint);
  })(began);
}

/* Make a noise on the side that it is coming from, and as loud as it is near. */
function fromOver(n) {
  const usual = sound.master, loud = sound.audio.createGain(), side = sound.audio.createStereoPanner(); loud.gain.value = .15 + n.near * .95; side.pan.value = Math.max(-1, Math.min(1, n.dx / 7));
  loud.connect(side).connect(usual); sound.master = loud; try { n.noise(); } finally { sound.master = usual; }
}
