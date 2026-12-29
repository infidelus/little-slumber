/* Hide and seek, from above. They hide behind the buildings on the map, and can't help peeping. Who's where is decided in slumber/hideseek.py. */
"use strict";

let seekGame = null, seekBusy = false;      // who's hiding, when their hands come off your eyes, and anybody who's running for it
const PEEP = 1500, COUNTING = 5200;
const hidingNow = (id) => Boolean(seekGame) && tab === "hideseek" && seekGame.hid.some(h => h.id === id);
/* Where somebody stands to hide: the bottom corner of a building, on whichever side it is. */
const seekSpot = ({ place, side }) => { const p = world.places[place]; return [(side === "left" ? p.x : p.x + p.w) * CELL, (p.y + p.h) * CELL - 3, side === "left" ? -1 : 1]; };
/* How long there is between peeps, and between giggles. It depends on who it is. */
const seekNerves = (h) => [h.likes.includes("shy") ? 11000 : h.likes.includes("nosy") ? 4600 : 7000, h.likes.includes("chatty") ? 9000 : 16000, h.likes.includes("dreamy") ? 2.1 : h.likes.includes("nosy") ? 1.5 : 1];

/* A new copy of what Python says, keeping whatever's going on in front of you. */
function seekFrom(now, counting = false) {
  if (!now) { seekGame = null; return; } const t = performance.now(), had = seekGame;
  seekGame = { hid: now.hid, found: now.found, from: counting ? t + (calm ? 1200 : COUNTING) : had ? had.from : t, puffs: had ? had.puffs : [], runs: had ? had.runs : [], laughed: had ? had.laughed : {}, caught: had ? had.caught : {} };
}
const seekGiggle = (x) => { if (!sound.on || !sound.audio) return; const w = canvas.clientWidth / view.zoom; sound.from(Math.max(-.9, Math.min(.9, (x - view.x) / w * 2 - 1)), .7, () => [880, 1040, 930, 1110].forEach((p, i) => sound.tone(p, i * .09, .07, .07, p * 1.12))); };

/* On the map, over the top of everything else. */
function seekersAbout(c, time) {
  const g = seekGame, on = Boolean(g) && tab === "hideseek" && !chosen; if (on !== document.body.classList.contains("seeking")) document.body.classList.toggle("seeking", on); if (!on) return; const now = performance.now(), green = world.places.green;
  if (now < g.from) {                              // you've got your hands over your eyes
    const n = Math.min(10, Math.ceil(10 - (g.from - now) / (calm ? 120 : COUNTING / 10))), w = canvas.clientWidth / view.zoom, h = canvas.clientHeight / view.zoom; c.save(); c.translate(view.x, view.y); c.fillStyle = "#15211ff2"; c.fillRect(0, 0, w, h); c.scale(1 / view.zoom, 1 / view.zoom); c.fillStyle = "#f3ead2"; c.textAlign = "center"; c.font = "64px Fell"; c.fillText(cap1([...NUMBERED, "ten"][Math.max(1, n)]), w * view.zoom / 2, h * view.zoom / 2); c.font = "19px Alegreya"; c.fillText("No peeping", w * view.zoom / 2, h * view.zoom / 2 + 34); c.restore(); return;
  }
  c.save(); c.lineJoin = c.lineCap = "round"; const person = (id, x, y, k, moving, hop = 0) => { const f = figures.get(id); if (!f) return; c.save(); c.translate(x, y - hop); c.scale(k, k); drawFigure({ ...f, x: 0, y: 0, moving, dog: "", activity: "", seated: false }, now); c.restore(); };
  g.hid.forEach((h, i) => {
    const caught = g.found.includes(h.id), run = g.runs.find(r => r.id === h.id && now < r.until);
    if (run) { const k = 1 - (run.until - now) / run.long, [ax, ay] = run.was, [bx, by] = run.to; return person(h.id, ax + (bx - ax) * k, ay + (by - ay) * k, 1.45, true); }
    if (caught) { const n = g.found.indexOf(h.id), x = (green.x + 1 + n * 1.5) * CELL, y = (green.y - 1.4) * CELL, came = g.caught[h.id]; if (came && now < came.at + 1700 && !calm) { const k = (now - came.at) / 1700; return person(h.id, came.x + (x - came.x) * k, came.y + (y - came.y) * k, 1.45, true); } return person(h.id, x, y, 1.45, false, calm ? 0 : Math.max(0, Math.sin(time / 260 + n * 2)) * 2.5); }
    const [x, y, way] = seekSpot(h), [every, laugh, long] = seekNerves(h), at = (now - g.from + i * 1931 + scatter(Number(h.id.slice(1)), 12) * 4000) % every, out = at < PEEP * long ? Math.min(1, Math.sin(at / (PEEP * long) * Math.PI) * 2) : 0;
    if (out > .02) { c.save(); c.beginPath(); c.rect(way > 0 ? x : x - 40, y - 40, 40, 48); c.clip(); c.translate(x + way * (calm ? 3 : -7 + out * 11), y); c.rotate(way * .16 * out); person(h.id, 0, 0, 1.45, false); c.restore(); }
    // A giggle is never quite where they are
    const turn = Math.floor((now - g.from + i * 3700) / laugh); if (g.laughed[h.id] === undefined) g.laughed[h.id] = turn; else if (g.laughed[h.id] !== turn) { g.laughed[h.id] = turn; const gx = x + (scatter(turn, i, 5) - .5) * CELL * 9, gy = y - 20 + (scatter(turn, i, 6) - .5) * CELL * 6; g.puffs.push({ x: gx, y: gy, at: now, says: ["hee hee", "ssh!", "tee hee", "mmf"][Math.floor(scatter(turn, i, 7) * 4)] }); seekGiggle(gx); }
  });
  g.puffs = g.puffs.filter(p => now < p.at + 2600); const z = Math.max(.6, 1.2 / view.zoom); c.textAlign = "center"; c.font = `italic ${15 * z}px Fell`; const wide = canvas.clientWidth / view.zoom, high = canvas.clientHeight / view.zoom; for (const p of g.puffs) { const k = (now - p.at) / 2600, off = p.x < view.x ? "← " : p.x > view.x + wide ? " →" : p.y < view.y ? "↑ " : p.y > view.y + high ? "↓ " : "", says = off === " →" ? p.says + off : off + p.says, x = Math.max(view.x + 34 * z, Math.min(view.x + wide - 34 * z, p.x)), y = Math.max(view.y + 24 * z, Math.min(view.y + high - 70 * z, p.y)) - (calm ? 0 : k * 14); c.globalAlpha = Math.min(1, (1 - k) * 2); c.lineWidth = 3.4 * z; c.strokeStyle = "#fffaf0"; c.strokeText(says, x, y); c.fillStyle = p.colour || "#5a3b6e"; c.fillText(says, x, y); } c.restore();
}

/* Whichever building that is, or whichever one it's nearly. */
function lookBehind([x, y]) {
  if (performance.now() < seekGame.from) { seekGame.from = performance.now(); return; }
  let best = null, near = 1.6 * CELL; for (const [key, p] of Object.entries(world.places)) if (!p.outdoors) { const dx = Math.max(p.x * CELL - x, 0, x - (p.x + p.w) * CELL), dy = Math.max(p.y * CELL - y, 0, y - (p.y + p.h) * CELL), far = Math.hypot(dx, dy); if (far < near) { near = far; best = key; } }
  if (best) seekLook(best).catch(() => {});
}
async function seekLook(place) {
  if (seekBusy || !seekGame) return; seekBusy = true; const got = await post("hideseek", { do: "look", place }).catch(() => ({ ok: false, said: "Somebody’s calling you. Try again in a minute." })); seekBusy = false; if (tab !== "hideseek" || !seekGame) return;
  const g = seekGame, p = world.places[place], now = performance.now(), hid = Object.fromEntries(g.hid.map(h => [h.id, h]));
  if (got.ok) {
    if (got.found) { const [x, y] = seekSpot(hid[got.found]); g.caught[got.found] = { x, y, at: now }; g.found = [...g.found, got.found]; if (sound.on && sound.audio) [523, 784].forEach((q, i) => sound.tone(q, i * .1, .2, .1)); } else sound.clack(.1);
    g.puffs.push({ x: (p.x + p.w / 2) * CELL, y: p.y * CELL, at: now, says: got.found ? "Found!" : "nobody", colour: got.found ? "#a5412f" : "#59636e" });
    if (got.over) { const mine = g; setTimeout(() => { if (seekGame === mine) seekGame = null; }, 6000); return drawHideseek(got.said, true); }
  }
  await drawHideseek(got.said); if (got.ran && seekGame) { const h = seekGame.hid.find(q => q.id === got.ran.id), was = seekSpot({ place: got.ran.was[0], side: got.ran.was[1] }), to = seekSpot(h), long = calm ? 1 : Math.max(1500, Math.hypot(was[0] - to[0], was[1] - to[1]) * 9); seekGame.runs = [{ id: h.id, was, to, long, until: performance.now() + long }]; }
}

async function drawHideseek(said = "", over = false) {
  const d = await get("hideseek"), entering = tab !== "hideseek"; tab = "hideseek"; chosen = null; if (entering) { content.scrollTop = 0; followed = null; seekGame = null; } for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  if (d.now) seekFrom(d.now); else if (!over) seekGame = null; const says = el("p", { className: "answer", role: "status", hidden: !said }, said), q = d.now;
  const start = async () => { if (seekBusy) return; seekBusy = true; const got = await post("hideseek", { do: "start" }).catch(() => ({ ok: false, said: "Nobody’s ready. Try again in a minute." })); seekBusy = false; if (tab !== "hideseek") return; if (!got.ok) return drawHideseek(got.said); const fresh = await get("hideseek"); if (tab !== "hideseek") return; seekGame = null; seekFrom(fresh.now, true); fitView(); await drawHideseek(); content.scrollTop = 0; };
  const portrait = (h) => { const p = el("canvas", { width: 132, height: 168, "aria-hidden": "true" }), c = p.getContext("2d"), f = figures.get(h.id); c.scale(3, 3); c.translate(22, 50); if (f) figureOn(c, { ...f, x: 0, y: 0, moving: false, dog: "", activity: "", seated: false, id: "seeker" }, 2.3); return el("div", { className: `seeker${q.found.includes(h.id) ? "" : " away"}` }, p, el("span", {}, h.first), el("span", { className: "unheard" }, q.found.includes(h.id) ? ", found" : ", still hiding")); };
  const top = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Hide and seek")];
  if (q) return fill(...top, el("p", {}, "They’re behind the buildings, and they can’t help peeping. ", el("b", {}, "Click on a building on the map"), " to look round the back of it, and drag the map if you can’t see all of it. The fewer times you have to look, the better."), says, el("div", { className: "seekers" }, q.hid.map(portrait)),
    el("p", {}, `${q.looks === 0 ? "You haven’t looked anywhere yet." : `You’ve looked ${q.looks === 1 ? "once" : q.looks === 2 ? "twice" : `${NUMBERED[q.looks] || q.looks} times`}.`} ${q.hid.length - q.found.length === 1 ? "There’s one left." : `There are ${NUMBERED[q.hid.length - q.found.length]} left.`}`),
    el("details", { className: "gap" }, el("summary", {}, "Or choose from a list"), el("div", { className: "behind" }, d.places.map(([key, name]) => el("button", { className: `action plain${q.looked.includes(key) ? " lookedat" : ""}`, onclick: () => { seekLook(key).catch(() => {}); } }, cap1(name), q.looked.includes(key) ? el("span", { className: "unheard" }, ", where you’ve looked") : null)))),
    theTrick("Make the map smaller until you can see all of it, and then don’t look at anything in particular. It’s the moving that you’ll notice.", "The giggle comes from somewhere near them, but it’s never quite the right place.", "Shy ones hardly ever look out. Nosy ones can’t stop, and dreamy ones forget to go back in."),
    el("div", { className: "row gap" }, el("button", { className: "link", onclick: async () => { const got = await post("hideseek", { do: "stop" }).catch(() => ({ said: "They didn’t hear you." })); if (tab === "hideseek") await drawHideseek(got.said); } }, "Give up, and call them all in")));
  fill(...top, says, el("p", {}, "It’s you that counts, and everybody else hides. They go behind the buildings on the map, and you say which. If you’re wrong, somebody will tell you whether you’re getting warm."),
    d.why ? el("p", {}, `You can’t just now: ${d.why}.`) : el("div", { className: "row gap" }, el("button", { className: "action", onclick: () => { start().catch(() => {}); } }, over ? "Play again" : "Count to ten")),
    d.games ? el("p", { className: "gap" }, `You’ve found everybody ${d.games === 1 ? "once" : d.games === 2 ? "twice" : `${NUMBERED[d.games] || d.games} times`}. Your best is ${NUMBERED[d.best] || d.best} looks.${d.star ? "" : ` There’s a gold star for doing it in ${d.few === 12 ? "twelve" : d.few}.`}`) : null,
    el("p", { className: "quiet gap" }, "You can also ", el("button", { className: "link", onclick: () => drawOnFoot().catch(() => {}) }, "go down there"), " and look for them on foot, in 3D."));
}
