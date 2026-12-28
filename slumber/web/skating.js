/* Skating on the pond. You draw a line, somebody follows it, and three judges have views. */
"use strict";

/* Where a skater is at any moment, on the map: each goes round in a loop of their own. */
function gliding(f, time) {
  const p = world.places.pond, own = scatter(f.seed * 77, 3), t = calm || !state.speed ? own * 6.3 : time / (1500 + own * 900) + own * 6.3, way = own > .5 ? 1 : -1;
  // Round the outside, if the council has put a house in the middle.
  if (state.built.some(b => b[0] === "duckhouse")) return [(p.x + .5) * CELL + Math.cos(t * way) * (38 + own * 8), (p.y - 1.5) * CELL + 5 + Math.sin(t * way) * 17];
  return [(p.x + .5) * CELL + Math.cos(t * way) * (18 + scatter(f.seed * 77, 4) * 22), (p.y - 1.5) * CELL + 3 + Math.sin(t * way * (own > .75 ? 2 : 1)) * (8 + scatter(f.seed * 77, 5) * 7)];
}
function scratches(c) {
  const p = world.places.pond, x = (p.x + .5) * CELL, y = (p.y - 1.5) * CELL + 3; if (!state.rink.length) return;
  const house = state.built.some(b => b[0] === "duckhouse"), ox = house ? 31 : 0, w = house ? 18 : 40, h = house ? 11 : 17;      // the ducks have the middle
  c.strokeStyle = "#ffffffd9"; c.lineWidth = 1.5; c.lineJoin = c.lineCap = "round"; c.beginPath(); for (const [a, b] of state.rink) c.lineTo(x + ox + a * w, y + b * h); c.stroke();
}

/* For anybody who would rather not draw. */
const FIGURES = {
  "a figure of eight": (t) => [186 + Math.sin(t * 6.283) * 118, 118 + Math.sin(t * 12.566) * 62], "a circle": (t) => [186 + Math.sin(t * 6.283) * 82, 132 - Math.cos(t * 6.283) * 82],
  "a spiral": (t) => [186 + Math.sin(t * 17) * (14 + t * 74), 134 - Math.cos(t * 17) * (14 + t * 88)], "a heart": (t) => { const a = t * 6.283, s = Math.sin(a); return [186 + 88 * s * s * s, 126 - 5.4 * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a))]; },
  "a star": (t) => { const i = Math.min(4, Math.floor(t * 5)), k = t * 5 - i, at = (n) => [186 + Math.sin(n * 2.5133) * 92, 136 - Math.cos(n * 2.5133) * 92], [a, b] = at(i), [d, e] = at(i + 1); return [a + (d - a) * k, b + (e - b) * k]; },
};

async function drawSkating() {
  const d = await get("skating"), entering = tab !== "skating"; tab = "skating"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), book = el("div");
  const pages = (d) => book.replaceChildren(...(d.best.length ? [el("h3", { className: "gap" }, "The best this village has seen"), ...d.best.map(b => el("div", { className: "line" }, el("time", {}, plainDate(b.on)), link(b), `: ${b.figure}, ${b.total.toFixed(1)}`))] : [])); pages(d);
  if (!d.frozen) return fill(back, el("h2", { className: "gap" }, "Skating on the pond"), el("p", {}, "The pond is not frozen. There would be nothing to stop you."), book);
  const rink = el("canvas", { width: 744, height: 472, className: "bench rink", role: "img", "aria-label": "The frozen pond, to draw on" }), c = rink.getContext("2d");
  const start = "Draw a line on the ice with your mouse or finger, and somebody will skate it.", says = el("p", { className: "answer", role: "status" }, d.open ? start : "The judges have gone to bed. They will be back at eight."), cards = el("div", { className: "judges" });
  const who = el("select", {}, d.skaters.map(s => el("option", { value: s.id }, `${s.name} (${s.how})`))), ready = el("select", {}, Object.keys(FIGURES).map(k => el("option", { value: k }, k[0].toUpperCase() + k.slice(1))));
  let line = [], drawing = false, busy = false, run = null;
  const go = async () => {
    if (busy) return; if (line.length > 500) line = line.filter((_, i) => !(i % Math.ceil(line.length / 500)));
    busy = true; cards.replaceChildren(); const id = who.value, r = await post("skating", { points: line, who: id }).catch(() => ({ said: "The judges were not looking. Try again." }));
    if (!r.ok) { says.textContent = r.said; line = []; busy = false; return; }
    says.textContent = "Quiet, please."; const f = figures.get(id) || { coat: "red", hat: "a bobble hat", height: "middling", age: 30, skin: "#f0cfae", hair: "#5b3a24", seed: .4 }, lengths = [0]; for (let i = 1; i < line.length; i++) lengths.push(lengths[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]));
    run = { ...r, f, lengths, began: performance.now(), takes: calm ? 1 : Math.min(7000, 1800 + lengths.at(-1) * 3.6) };
  };
  const done = async () => {
    const r = run; run.over = true; busy = false; says.textContent = `The judges say that was ${r.figure}. ${r.said ? r.said + " " : ""}${r.total.toFixed(1)} out of ${r.most}.${r.record ? " Nobody here has ever done better." : ""}`;
    cards.replaceChildren(...r.judges.map(j => el("div", { className: "judge" }, el("b", {}, j.mark.toFixed(1)), el("div", {}, `\u201c${j.text}\u201d `, link(j))))); const fresh = await get("skating").catch(() => null); if (fresh) pages(fresh);
  };
  const spot = (e) => { const b = rink.getBoundingClientRect(), into = (v, most) => Math.round(Math.max(0, Math.min(most, v)) * 10) / 10; return [into((e.clientX - b.left) / b.width * 372, 372), into((e.clientY - b.top) / b.height * 236, 236)]; };
  rink.onpointerdown = (e) => { if (busy || !d.open) return; e.preventDefault(); drawing = true; run = null; line = [spot(e)]; cards.replaceChildren(); rink.setPointerCapture(e.pointerId); };
  rink.onpointermove = (e) => { if (!drawing) return; const p = spot(e), l = line.at(-1); if (Math.hypot(p[0] - l[0], p[1] - l[1]) > 2) line.push(p); };
  rink.onpointerup = rink.onpointercancel = () => { if (drawing) { drawing = false; go(); } };
  const ask = el("button", { className: "action plain", disabled: !d.open, onclick: () => { if (busy) return; const wide = .82 + Math.random() * .18; run = null; line = Array.from({ length: 121 }, (_, i) => { const [x, y] = FIGURES[ready.value](i / 120); return [186 + (x - 186) * wide, 126 + (y - 126) * wide]; }); go(); } }, "Skate that");
  fill(back, el("h2", { className: "gap" }, "Skating on the pond"), rink, says, cards, el("div", { className: "writing" }, el("label", {}, "Who is to skate", who), el("label", {}, "If you would rather not draw", ready), ask), theTrick("Hearts, stars, spirals and figures of eight start with better marks than a circle does. If it’s the sort of figure that joins up, finish exactly where you began.", "Each of the three judges likes something different, and has gone on liking it all day. What they say will tell you what it is.", "Every corner is a chance to fall over, so if there are a lot of them, pick somebody who’s steady."), book);
  const stand = (f, x, y, tilt, moving) => { const old = pen; pen = c; try { c.save(); c.translate(x, y); c.rotate(tilt); c.scale(2.3, 2.3); drawFigure({ ...f, x: 0, y: 0, moving, dog: "" }, performance.now()); c.restore(); } finally { pen = old; } };
  const began = performance.now();
  (function paint(now) {
    if (!rink.isConnected && now - began > 1000) return;
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = state.snow > 1 ? "#f3f7f9" : PALETTES[state.season].grass; c.fillRect(0, 0, 372, 236); c.fillStyle = "#8fa3ad"; c.beginPath(); c.roundRect(5, 5, 362, 226, 70); c.fill(); c.fillStyle = "#cfdfe6"; c.beginPath(); c.roundRect(9, 9, 354, 218, 66); c.fill();
    c.strokeStyle = "#e9f2f5"; c.lineWidth = 1.4; c.beginPath(); for (let i = 0; i < 34; i++) { const x = 40 + scatter(i, 1) * 280, y = 24 + scatter(i, 2) * 180; c.moveTo(x, y); c.lineTo(x + 10 + scatter(i, 3) * 14, y - 6 - scatter(i, 3) * 7); } c.stroke();
    const trace = (list, colour, wide) => { c.strokeStyle = colour; c.lineWidth = wide; c.lineJoin = c.lineCap = "round"; c.beginPath(); list.forEach(p => c.lineTo(...p)); c.stroke(); };
    if (line.length > 1) trace(line, run ? "#7f98a866" : "#5f7c8d", 2);
    if (run) {
      let t = Math.min(1, (now - run.began) / run.takes), down = false;
      if (run.fell !== null && !calm) { const at = run.fell, sit = 1100, gone = now - run.began, there = at * run.takes; down = gone > there && gone < there + sit; t = gone < there ? gone / run.takes : down ? at : Math.min(1, (gone - sit) / run.takes); }
      const far = Math.max(0, t) * run.lengths.at(-1); let i = run.lengths.findIndex(l => l >= far); if (i < 1) i = 1;
      const [a, b] = [line[i - 1], line[i]], k = (far - run.lengths[i - 1]) / (run.lengths[i] - run.lengths[i - 1] || 1), x = a[0] + (b[0] - a[0]) * k, y = a[1] + (b[1] - a[1]) * k;
      trace([...line.slice(0, i), [x, y]], "#fff", 3.4); stand(run.f, x, y, down ? 1.35 : t < 1 ? Math.max(-.3, Math.min(.3, (b[0] - a[0]) * .05)) : 0, t < 1 && !down);
      if (down) { c.fillStyle = "#e0ae4d"; for (let n = 0; n < 4; n++) { const w = now / 200 + n * 1.57; c.beginPath(); c.arc(x + 32 + Math.cos(w) * 11, y - 12 + Math.sin(w) * 5, 2, 0, 7); c.fill(); } }
      if (t >= 1 && !run.over) done().catch(() => {});
    }
    requestAnimationFrame(paint);
  })(began);
}
