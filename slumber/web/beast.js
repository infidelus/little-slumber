/* The Beast, at whatever size it is today. Who saw it, and which cat it really is, are in slumber/beast.py. */
"use strict";

const METRE = 62;                                // how many dots that is in the picture

/* A cat, walking to the left, with its feet at x, y. It is as high as you like. */
function drawBeast(c, x, y, high, marks, colour, o = {}) {
  const pale = colour === "#efe6d6", line = o.line || (pale ? "#6d5f50" : "#1e2623"), step = calm ? 0 : Math.sin((o.time || 0) / 420) * .05;
  c.save(); c.translate(x, y); c.scale(high, high); c.lineJoin = c.lineCap = "round"; c.lineWidth = Math.max(.022, 1 / high); c.strokeStyle = line; c.fillStyle = colour;
  const shape = (draw) => { c.beginPath(); draw(); c.fill(); c.stroke(); };
  // The tail, which is thick enough to have an edge of its own.
  const tail = () => { c.beginPath(); c.moveTo(.5, -.56); if (marks.tail === "bent") { c.lineTo(.74, -.66); c.lineTo(.68, -.9); c.lineTo(.9, -1.08); } else c.lineTo(.86, -1.12); c.stroke(); };
  c.save(); c.lineWidth = .13; tail(); c.strokeStyle = colour; c.lineWidth = .085; tail(); c.restore();
  const leg = (at, swing) => { shape(() => { c.moveTo(at - .06, -.42); c.lineTo(at - .055 + swing, -.03); c.lineTo(at + .055 + swing, -.03); c.lineTo(at + .07, -.42); }); c.save(); if (marks.feet === "white") c.fillStyle = "#fbf7ec"; shape(() => c.ellipse(at - .025 + swing, -.045, .085, .045, 0, 0, 7)); c.restore(); };
  leg(-.24, -step); leg(.42, step);
  shape(() => { c.moveTo(-.42, -.62); c.bezierCurveTo(-.2, -.74, .3, -.8, .5, -.66); c.bezierCurveTo(.66, -.5, .52, -.3, .4, -.32); c.bezierCurveTo(.2, -.24, -.2, -.24, -.34, -.34); c.closePath(); });
  leg(-.36, step); leg(.3, -step);
  const ear = (a, torn) => shape(() => { c.moveTo(a - .1, -.86); if (torn) { c.lineTo(a - .075, -.92); c.lineTo(a + .035, -.885); c.lineTo(a - .03, -.965); } c.lineTo(a - .01, -1); c.lineTo(a + .1, -.85); });
  ear(-.43, false); shape(() => c.ellipse(-.52, -.73, .2, .175, 0, 0, 7)); ear(-.6, marks.ears === "torn");
  if (marks.collar === "bell") { c.save(); c.strokeStyle = "#b8412f"; c.lineWidth = .05; c.beginPath(); c.arc(-.5, -.72, .2, .5, 1.75); c.stroke(); c.restore(); c.save(); c.fillStyle = "#e0b43c"; shape(() => c.arc(-.46, -.49, .05, 0, 7)); c.restore(); }
  for (const a of [-.61, -.47]) { c.fillStyle = "#f3d13c"; c.beginPath(); c.ellipse(a, -.75, .042, .036, 0, 0, 7); c.fill(); c.fillStyle = "#1e2623"; c.beginPath(); c.ellipse(a, -.75, .01, .034, 0, 0, 7); c.fill(); }
  if (o.cross) { c.strokeStyle = "#f3d13c"; c.lineWidth = .02; c.beginPath(); c.moveTo(-.69, -.83); c.lineTo(-.57, -.79); c.moveTo(-.39, -.83); c.lineTo(-.51, -.79); c.stroke(); c.fillStyle = "#fbf7ec"; for (const a of [-.59, -.5]) { c.beginPath(); c.moveTo(a - .022, -.635); c.lineTo(a + .022, -.635); c.lineTo(a, -.57); c.fill(); } }
  else { c.fillStyle = "#d98a86"; c.beginPath(); c.moveTo(-.565, -.69); c.lineTo(-.515, -.69); c.lineTo(-.54, -.66); c.fill(); }
  c.restore();
}

/* On the big map: a notice, wherever it was seen last. */
const beastSpot = () => [(state.beast.at[0] + 1.3) * CELL, (state.beast.at[1] + .9) * CELL];
function beastAbout(c) {
  if (!state.beast) return; const [x, y] = beastSpot(); c.save(); c.translate(x, y); c.strokeStyle = INK; c.lineWidth = .8; c.fillStyle = "#8a6440"; c.fillRect(-1, -9, 2, 9); c.strokeRect(-1, -9, 2, 9);
  c.fillStyle = "#f2c53d"; c.beginPath(); c.moveTo(0, -25); c.lineTo(10, -8.5); c.lineTo(-10, -8.5); c.closePath(); c.fill(); c.stroke(); drawBeast(c, -.2, -10, 7.4, { tail: "straight", ears: "whole", feet: "dark", collar: "none" }, "#1e2623"); c.restore();
}
const beastUnder = (x, y) => { if (!state.beast) return false; const [a, b] = beastSpot(); return Math.abs(a - x) < 11 && y < b + 2 && y > b - 26; };

/* The lane at night: whoever saw it, and what they say that they saw. Or, afterwards, what it was. */
function beastScene(c, s, marks, truth, time) {
  const W = 372, H = 280, floor = 256; c.setTransform(2, 0, 0, 2, 0, 0); const sky = c.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, "#141a38"); sky.addColorStop(1, "#3c4a72"); c.fillStyle = sky; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 40; i++) { c.fillStyle = `rgba(255,250,225,${.3 + scatter(i, 3) * .6})`; c.fillRect(scatter(i, 1) * W, scatter(i, 2) * 130, 1.4, 1.4); }
  c.fillStyle = "#f6edcf"; c.beginPath(); c.arc(52, 44, 17, 0, 7); c.fill(); c.fillStyle = "#1c2440"; c.beginPath(); c.moveTo(0, 190); for (let i = 0; i <= 24; i++) c.lineTo(i * 15.5, 176 + scatter(i, 9) * 14); c.lineTo(W, H); c.lineTo(0, H); c.fill();
  c.fillStyle = "#2f3a3c"; c.fillRect(0, 222, W, H); c.fillStyle = "#4a4d58"; c.fillRect(0, 236, W, 30); c.fillStyle = "#26302f"; c.fillRect(0, 266, W, H);
  // Something to measure it against. If it won't fit, you have to stand further back.
  const tall = truth ? .26 : s.tall, k = Math.min(1, 1.9 / tall), M = METRE * k;
  c.strokeStyle = "#12172a"; c.lineWidth = 1; c.fillStyle = "#a8382c"; c.beginPath(); c.roundRect(8, 238 - 1.55 * M, 26 * k, 1.55 * M, [9 * k, 9 * k, 0, 0]); c.fill(); c.stroke(); c.fillStyle = "#12172a"; c.fillRect(8 + 5 * k, 238 - 1.2 * M, 16 * k, 3 * k); c.fillStyle = "#f1e8cf"; c.fillRect(8 + 7 * k, 238 - 1.08 * M, 12 * k, 11 * k);
  const light = c.createLinearGradient(100, 0, 330, 0); light.addColorStop(0, "#ffe9a84d"); light.addColorStop(1, "#ffe9a800"); c.fillStyle = light; c.beginPath(); c.moveTo(24 + 72 * k, floor - 46 * k); c.lineTo(350, floor - 150); c.lineTo(350, floor + 8); c.closePath(); c.fill();
  const x = truth ? 190 : 24 + 80 * k + tall * M * .76;
  c.fillStyle = "#0b0f1f66"; c.beginPath(); c.ellipse(x, floor, tall * M * .75, 4 + tall * 2, 0, 0, 7); c.fill();
  drawBeast(c, x, floor, tall * M, marks, truth || "#20222e", { time, cross: !truth, line: truth ? undefined : "#0c0e18" });
  // The witness, who is five foot seven, and shaking.
  const old = pen, shake = truth || calm ? 0 : Math.sin(time / 38) * .7; c.save(); c.translate(24 + 56 * k + shake, floor); c.scale(5 * k, 5 * k); pen = c;
  try { drawFigure({ coat: s.coat, hat: s.hat, height: s.height, age: s.age, skin: "#e8bd95", hair: "#5b3a24", seed: .5, id: "witness", x: 0, y: 0, moving: false, dog: "" }, time); } finally { pen = old; } c.restore();
}

let beastly = { key: "", n: -1, truth: false };          // which sighting you are looking at
async function drawBeastPage(said = "", ok = true) {
  const d = await get("beast"), entering = tab !== "beast"; tab = "beast"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const cap = (s) => s[0].toUpperCase() + s.slice(1), head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, cap(d.name))], says = el("p", { className: "answer", role: "status", hidden: !said }, said);
  const past = d.past.length ? [el("h3", { className: "gap" }, d.on ? "Other years" : "What became of it"), d.past.map(p => el("div", { className: "line" }, el("b", {}, `${p.year}. `), `Seen ${p.seen === 1 ? "once" : p.seen === 2 ? "twice" : `${p.seen} times`}. At its biggest it was ${p.size}. ${p.how === "told" ? `It was ${p.cat}, and everybody knows.` : p.how ? `It was ${p.cat}. You have never told anybody.` : "Nobody ever found out what it was."}`))] : null;
  if (!d.on) return fill(head, says, el("p", {}, "There is nothing out there at the moment. It comes in the autumn, when the nights are drawing in and people are walking home in the dark. Somebody sees something, and then everybody does."), past);
  if (beastly.key !== world.seed + d.seen[0].who.id || beastly.n >= d.seen.length) beastly = { key: world.seed + d.seen[0].who.id, n: -1, truth: false };
  const n = beastly.n < 0 ? d.seen.length - 1 : beastly.n, s = d.seen[n], found = d.solved ? d.cats[d.cat] : null, truth = found && beastly.truth;
  // Whatever anybody has said about it up to then goes into the picture.
  const marks = { tail: "straight", ears: "whole", feet: "dark", collar: "none" }; for (const one of d.seen.slice(0, n + 1)) marks[one.part] = one.mark;
  const pic = el("canvas", { width: 744, height: 560, className: "bench", role: "img", "aria-label": truth ? `A small cat, in front of ${s.who.name}` : `What ${s.who.name} saw. It is ${s.size}` });
  const show = (i, real = false) => { beastly.n = i; beastly.truth = real; drawBeastPage().then(() => { content.scrollTop = 0; }).catch(() => {}); };
  const send = async (body) => { for (const b of content.querySelectorAll(".action, .prowler")) b.disabled = true; const got = await post("beast", body).catch(() => ({ ok: false, said: "Something moved. Try that again." })); if (tab !== "beast") return; if (got.ok) sound.plop(); if (body.do === "accuse" && got.ok) beastly.truth = true; await drawBeastPage(got.said); content.scrollTop = 0; };
  const suspect = (cat, i) => { const p = el("canvas", { width: 220, height: 164, "aria-hidden": "true" }), c = p.getContext("2d"); c.scale(2, 2); drawBeast(c, 51, 76, 60, cat.marks, cat.colour); return el("button", { className: `prowler${cat.wrong ? " ruled" : ""}`, disabled: d.solved || cat.wrong || d.tried, "aria-label": `${cat.name}. ${cat.text}${cat.wrong ? " It wasn’t this one." : ""}`, onclick: () => send({ do: "accuse", cat: i }) }, p, el("b", {}, cat.name), cat.wrong ? el("i", {}, "Not this one") : null); };
  fill(head, says, pic, el("p", {}, truth ? `This is what ${s.who.name.split(" ")[0]} was looking at. It is ${found.name}.` : [el("b", {}, `${s.when}. `), link(s.who), `, near ${s.place}. \u201cIt was ${s.size}. ${s.said}\u201d`]),
    el("div", { className: "row gap" }, n > 0 ? el("button", { className: "action plain", onclick: () => show(n - 1, truth) }, "The one before") : null, n < d.seen.length - 1 ? el("button", { className: "action plain", onclick: () => show(n + 1, truth) }, "The next one") : null, found ? el("button", { className: "action plain", onclick: () => show(n, !truth) }, truth ? "What they say they saw" : "What was really there") : null),
    d.plan ? el("p", { className: "gap" }, d.plan) : null,
    found ? d.quiet ? [el("p", { className: "gap" }, `You know that it is ${found.name}, and you haven’t told anybody.`), el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: () => send({ do: "decide", tell: true }) }, "Tell them after all"))]
      : [el("h3", { className: "gap" }, "Are you going to tell them?"), el("p", {}, `If you do, it is all over. If you don’t, they can go on having a Beast, and ${found.name} can go on being it.`), el("div", { className: "row gap" }, el("button", { className: "action", onclick: () => send({ do: "decide", tell: true }) }, "Tell everybody"), el("button", { className: "action plain", onclick: () => send({ do: "decide", tell: false }) }, "Say nothing"))]
      : [el("h3", { className: "gap" }, "What is it really?"), el("p", {}, "It is one of the five cats. People get the size wrong, but the other things that they noticed are all true.")],
    found ? null : el("div", { className: "prowlers", role: "group", "aria-label": "The cats" }, d.cats.map(suspect)), found ? null : el("p", { className: "quiet" }, d.tried ? "You have followed one cat about today. You can try another one tomorrow." : "Choose the one that you think it is, and you can follow it about after dark. You can do that once a day."),
    el("h3", { className: "gap" }, "Everybody who has seen it"), d.seen.map((q, i) => el("div", { className: "line" }, el("time", {}, q.when), link(q.who), ` saw something ${q.size}. \u201c${q.said}\u201d `, i === n ? null : el("button", { className: "link", onclick: () => show(i) }, "Picture it"))).reverse(), past);
  const began = performance.now(), c = pic.getContext("2d"); let drawn = 0;
  (function paint(now) { if (!pic.isConnected && now - began > 1000) return; if (now - drawn > 33) { drawn = now; beastScene(c, s, truth ? found.marks : marks, truth ? found.colour : "", now); } requestAnimationFrame(paint); })(began);
}
