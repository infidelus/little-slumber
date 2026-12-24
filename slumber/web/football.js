/* The Boxing Day football match. It has gone to penalties, and everybody else is too full. */
"use strict";

const ZONE = { left: -.62, middle: 0, right: .62 }, KICKS = 5;
let myEnd = "";

async function drawFootball() {
  const d = await get("football"), entering = tab !== "football"; if (!entering && content.querySelector(".pitch[data-busy]")) return; tab = "football"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: () => openTab("news") }, "Back"), END = { top: "the Top End", bottom: "the Bottom End" };
  const history = () => d.past.length ? [el("h3", { className: "gap" }, "Former years"), el("p", {}, `The Top End has won ${d.tally.top}, and the Bottom End ${d.tally.bottom}.`), d.past.map(p => el("div", { className: "line" }, `${p.year}: ${p.score[0]}-${p.score[1]}${p.pens ? ", and penalties" : ""}. ${p.winner ? `Won by ${END[p.winner]}` : "Nobody won, though both say so"}.`))] : null;
  if (!d.on || !d.open && !d.shootout) return fill(back, el("h2", { className: "gap" }, "The Boxing Day football"), el("p", {}, d.over ? "It is all over for this year. The result is in the news, and will be argued about until Easter." : d.on ? "There is a kick-about on the green from nine in the morning." : "The Top End plays the Bottom End on Boxing Day, on the green, as they always have. Nobody knows why."), history());
  if (!myEnd || d.home) myEnd = d.home || "top"; if (d.shootout) myEnd = d.shootout.end;
  const W = 372, H = 300, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench pitch", role: "img", "aria-label": "A goal on the green, with somebody in it, and a football on the spot" }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status" }), main = el("button", { className: "action pull" }), zones = el("div", { className: "row", hidden: true }), tally = el("p", { className: "quiet" }), sides = el("div");
  const me = figures.get(state.you) || { coat: "mustard", hat: "no hat at all", height: "middling", age: 35, skin: "#e8bd95", hair: "#5b3a24", seed: .5 };
  const fallback = { id: "", first: "Somebody", favourite: "middle", straight: .7, says: "Right, then." }, theirs = () => d.sides[myEnd === "top" ? "bottom" : "top"];
  const goal = { x: W / 2, y: 178, w: 118, h: 104 }, spot = { x: W / 2, y: 262 }, marks = { you: [], them: [] };
  // The stages are: ready, aim, height, flight, then next, face, theirs, and next again until it is done.
  let g = { stage: d.shootout ? "done" : "ready", since: performance.now(), round: 0 };
  const go = (stage, more = {}) => { g = { ...g, ...more, stage, since: performance.now() }; if (stage === "ready" || stage === "done") delete pic.dataset.busy; else pic.dataset.busy = "yes"; label(); };
  const keeper = () => theirs()[0] || fallback, kicker = () => theirs()[g.round % (theirs().length || 1)] || fallback, any = () => Object.keys(ZONE)[Math.floor(Math.random() * 3)];
  const drift = (now) => Math.sin((now - g.since) / 1000 * (calm ? 1.5 : 2.1)) * 1.2, climb = (now) => .62 - Math.cos((now - g.since) / 1000 * (calm ? 1.7 : 2.4)) * .58;
  const label = () => {
    zones.hidden = g.stage !== "face"; main.hidden = g.stage === "face" || g.stage === "done"; main.disabled = g.stage === "flight" || g.stage === "theirs";
    main.textContent = { ready: "Step up", aim: "That way", height: "Kick!", flight: "Kick!", theirs: "..." }[g.stage] || (g.mine ? "Go in goal" : "Your turn");
    const score = (list) => Array.from({ length: KICKS }, (_, i) => i < list.length ? list[i] ? "\u25cf" : "\u25cb" : "\u00b7").join(" "); tally.textContent = d.shootout ? "" : `You ${score(marks.you)}\u2003\u2003Them ${score(marks.them)}`;
    tally.setAttribute("aria-label", `You have scored ${marks.you.filter(Boolean).length} of ${marks.you.length}. They have scored ${marks.them.filter(Boolean).length} of ${marks.them.length}.`);
  };
  const teams = () => { sides.replaceChildren(...["top", "bottom"].map(end => el("div", { className: "line" }, `${end === "top" ? "The Top End" : "The Bottom End"}${end === myEnd ? " (yours)" : ""}: `, d.sides[end].map((p, i) => [i ? ", " : "", link(p)]).flat()))); says.textContent = g.stage === "ready" ? `It has finished level, and everybody is too full to run. Five penalties each, and you have been asked to take them for ${END[myEnd]}, and then to go in goal. ${keeper().first} is in theirs.` : says.textContent; };
  const kicked = (x, y) => {
    const k = keeper(), dive = Math.random() < .5 ? k.favourite : any(), wide = Math.abs(x) > 1.02, over = y > 1.02, woodwork = !wide && !over && (Math.abs(x) > .96 || y > .97), saved = !wide && !over && !woodwork && Math.abs(x - ZONE[dive]) < .33 && y < .8;
    go("flight", { shot: { x, y }, dive, mine: true, out: wide || over ? "off" : woodwork ? "post" : saved ? "saved" : "goal" });
  };
  const faced = (mine) => {
    const p = kicker(), honest = Math.random() < p.straight, others = Object.keys(ZONE).filter(z => z !== g.look), to = honest ? g.look : others[Math.floor(Math.random() * 2)], x = ZONE[to] + (Math.random() - .5) * .3, y = .15 + Math.random() * .55, silly = Math.random() < .08;
    go("theirs", { shot: { x, y: silly ? 1.35 : y }, dive: mine, mine: false, to, out: silly ? "off" : mine === to ? "saved" : "goal" });
  };
  const settle = async () => {
    const good = g.out === "goal", p = g.mine ? keeper() : kicker(); marks[g.mine ? "you" : "them"].push(good);
    if (g.mine) says.textContent = { goal: "Goal! Somebody has thrown a hat.", saved: `Saved. ${p.first} looks as surprised as anybody.`, post: "It hit the woodwork, and went to look at the pond.", off: "It has gone into the churchyard." }[g.out];
    else says.textContent = { goal: `Goal. ${p.first} ${g.to === g.look ? "put it exactly where they were looking" : "was looking the other way the whole time"}.`, saved: `You saved it! ${p.first} would like it taken again.`, off: `${p.first} has kicked it over the shop.` }[g.out];
    const round = g.mine ? g.round : g.round + 1; if (round < KICKS) return go("next", { round }); go("done", { round });
    const got = await post("football", { end: myEnd, scored: marks.you.filter(Boolean).length, saved: marks.them.filter(x => !x).length }).catch(() => ({ said: "The ball has gone down." }));
    says.textContent = got.ok ? `${says.textContent} ${got.you}-${got.them}. ${got.said}` : got.said;
  };
  const press = () => {
    const now = performance.now(); if (g.stage === "ready") { pick.forEach(b => b.disabled = true); says.textContent = "Press once to choose which way, and again to choose how high."; return go("aim"); }
    if (g.stage === "aim") return go("height", { x: drift(now) }); if (g.stage === "height") return kicked(g.x, climb(now));
    if (g.stage === "next") { if (!g.mine) { says.textContent = `Your turn again. ${keeper().first} is flapping.`; return go("aim"); } const p = kicker(), look = Math.random() < .5 ? p.favourite : any(); says.textContent = `${p.first} is looking at ${look === "middle" ? "the middle" : `the ${look}`}. \u201c${p.says}\u201d Which way will you go?`; go("face", { look }); zones.firstChild.focus({ preventScroll: true }); }
  };
  main.onclick = press; zones.append(...Object.keys(ZONE).map(z => el("button", { className: "action", onclick: () => { if (g.stage === "face") { faced(z); main.focus({ preventScroll: true }); } } }, z[0].toUpperCase() + z.slice(1))));
  pic.onclick = (e) => { if (g.stage !== "face") return main.disabled ? undefined : press(); const at = (e.clientX - pic.getBoundingClientRect().left) / pic.getBoundingClientRect().width * W - goal.x; faced(at < -goal.w / 3 ? "left" : at > goal.w / 3 ? "right" : "middle"); };
  const pick = ["top", "bottom"].map(end => el("button", { className: "action plain", "aria-pressed": end === myEnd, onclick: () => { myEnd = end; pick.forEach((b, i) => b.setAttribute("aria-pressed", ["top", "bottom"][i] === end)); teams(); } }, end === "top" ? "The Top End" : "The Bottom End"));
  if (d.shootout) says.textContent = `You have taken this year's penalties, for ${END[d.shootout.end]}. It finished ${d.shootout.you}-${d.shootout.them}. ${d.over ? "It is all over now, apart from the arguing." : "The result will be in the news at one o'clock."}`;
  label(); teams();
  fill(back, el("h2", { className: "gap" }, "The Boxing Day football"), pic, el("div", { className: "row" }, main), zones, says, tally,
    d.shootout ? null : d.home ? el("p", { className: "quiet" }, `You live at ${END[d.home]}, so there is no question of playing for the others.`) : [el("h3", { className: "gap" }, "Play for"), el("div", { className: "row" }, pick)], el("h3", { className: "gap" }, "The teams"), sides, history());
  const began = performance.now(), person = (f, x, y, size, turn, now) => { const old = pen; pen = c; try { c.save(); c.translate(x, y); c.rotate(turn); c.scale(size, size); drawFigure({ ...f, x: 0, y: 0, moving: false, dog: "" }, now); c.restore(); } finally { pen = old; } };
  const white = state.weather && state.weather.snow > 1;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    const t = (now - g.since) / 1000, flying = g.stage === "flight" || g.stage === "theirs", run = g.stage === "theirs" ? .7 : 0, f = flying ? Math.max(0, Math.min(1, (t - run) / .55)) : g.stage === "next" || g.stage === "done" && g.shot ? 1 : 0;
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#bcd0d6"; c.fillRect(0, 0, W, 130); c.fillStyle = white ? "#dfe6e4" : "#8ea583"; c.beginPath(); c.moveTo(0, 96); c.quadraticCurveTo(90, 62, 190, 92); c.quadraticCurveTo(290, 66, W, 98); c.lineTo(W, 140); c.lineTo(0, 140); c.fill();
    for (const [x, tint, w] of [[14, "#c9a57a", 44], [70, "#d8c6a0", 38], [272, "#b98f74", 42], [326, "#d3bd92", 40]]) { c.fillStyle = tint; c.fillRect(x, 92, w, 34); c.fillStyle = white ? "#f4f6f4" : "#7a4a3a"; c.beginPath(); c.moveTo(x - 4, 93); c.lineTo(x + w / 2, 74); c.lineTo(x + w + 4, 93); c.fill(); c.fillStyle = "#f3d98a"; c.fillRect(x + 8, 101, 8, 9); c.fillRect(x + w - 16, 101, 8, 9); }
    c.fillStyle = white ? "#eef1ec" : "#7f9f5e"; c.fillRect(0, 126, W, H - 126); c.fillStyle = white ? "#e3e9e4" : "#76965610"; for (let i = 0; i < 4; i++) c.fillRect(0, 140 + i * 44, W, 20);
    [...d.sides.top.slice(1), ...d.sides.bottom.slice(1)].forEach((p, i) => { const fig = figures.get(p.id); if (fig) person(fig, i < 4 ? 14 + i * 17 : W - 14 - (i - 4) * 17, 152 + (i % 2) * 8 - (g.out === "goal" && g.stage === "next" && !calm ? Math.abs(Math.sin(now / 130 + i)) * 5 : 0), 1.25, 0, now); });
    // The goal and its net.
    const L = goal.x - goal.w, R = goal.x + goal.w, T = goal.y - goal.h; c.strokeStyle = "#ffffff88"; c.lineWidth = .8; c.beginPath(); for (let x = L; x <= R + 1; x += 14.75) { c.moveTo(x, T); c.lineTo(goal.x + (x - goal.x) * .9, goal.y - 8); } for (let y = T + 12; y < goal.y; y += 13) { c.moveTo(L + 4, y); c.lineTo(R - 4, y); } c.stroke();
    c.strokeStyle = "#fbf8ee"; c.lineWidth = 6; c.lineJoin = "round"; c.beginPath(); c.moveTo(L, goal.y); c.lineTo(L, T); c.lineTo(R, T); c.lineTo(R, goal.y); c.stroke(); c.strokeStyle = INK; c.lineWidth = .8; c.strokeRect(L - 3, T - 3, goal.w * 2 + 6, 1);
    // Whoever is in it: them for your kicks, and you for theirs.
    const defending = g.stage === "face" || g.stage === "theirs" || (g.stage === "next" || g.stage === "done") && g.mine === false, lean = f && g.dive ? ZONE[g.dive] : 0, sway = calm || f ? 0 : Math.sin(now / 420) * 7;
    person(defending ? me : figures.get(keeper().id) || me, goal.x + lean * goal.w * Math.min(1, f * 1.3) + sway, goal.y + 3 - Math.sin(Math.min(1, f) * 2.4) * (lean ? 20 : 8), 3.1, lean * Math.min(1, f * 1.4) * 1.5, now);
    const at = (x, y) => [goal.x + x * goal.w, goal.y - 6 - y * (goal.h - 8)], ball = (x, y, r) => { c.fillStyle = "#00000028"; c.beginPath(); c.ellipse(x, y + r, r, r * .35, 0, 0, 7); c.fill(); c.fillStyle = "#fbf8ee"; c.strokeStyle = INK; c.lineWidth = 1.2; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(x, y, r * .34, 0, 7); c.fill(); };
    if (g.stage === "aim" || g.stage === "height") { const X = g.stage === "aim" ? drift(now) : g.x, Y = g.stage === "aim" ? .1 : climb(now), [px, py] = at(X, Y); c.setLineDash([5, 5]); c.strokeStyle = "#a8322a"; c.lineWidth = 2; c.beginPath(); c.moveTo(spot.x, spot.y); c.lineTo(px, py); c.stroke(); c.setLineDash([]); c.lineWidth = 3; c.beginPath(); c.arc(px, py, 9, 0, 7); c.stroke(); }
    const kick = g.stage === "face" || g.stage === "theirs" ? figures.get(kicker().id) || me : null, step = g.stage === "theirs" ? Math.min(1, t / .7) : 0; if (kick) person(kick, spot.x - 44 + step * 30, spot.y + 24 - step * 8, 3.3, 0, now); else if (!defending && g.stage !== "done") person(me, spot.x - 34 + (f ? 16 : 0), spot.y + 20, 3.3, 0, now);
    if (g.stage === "face") { const [px, py] = at(ZONE[g.look], .45); c.strokeStyle = "#a8322a"; c.lineWidth = 2; c.setLineDash([2, 6]); c.beginPath(); c.moveTo(spot.x - 40, spot.y - 28); c.lineTo(px, py); c.stroke(); c.setLineDash([]); }
    if (g.shot && f) { let [px, py] = at(g.shot.x, g.shot.y); if (g.out === "saved") [px, py] = at(ZONE[g.dive], Math.min(.5, g.shot.y)); ball(spot.x + (px - spot.x) * f, spot.y + (py - spot.y) * f - Math.sin(f * 3.14159) * 14, 9 - f * 3.4); } else if (g.stage !== "done") ball(spot.x, spot.y, 9);
    if (flying && t > run + 1) settle().catch(() => {});
    requestAnimationFrame(paint);
  })(began);
}
