/* Fences, or dots and boxes, against somebody in the village, or whoever is sitting next to you. The rules are in slumber/fences.py. */
"use strict";

let fenceBusy = false, fenceAt = -1, fenceCrop = -1;        // whether anything is going up, where the keyboard was, and what you last asked to plant
const FENCED = 5, FENCESTEP = 60, FENCEEDGE = 36, FENCEROW = FENCED * (FENCED + 1);
/* Which corner a piece starts from, and whether it goes down rather than across. */
const fencePiece = (n) => n < FENCEROW ? { x: n % FENCED, y: Math.floor(n / FENCED), down: false } : { x: (n - FENCEROW) % (FENCED + 1), y: Math.floor((n - FENCEROW) / (FENCED + 1)), down: true };
const CROPNAMES = { marrow: "marrows", cabbage: "cabbages", pumpkin: "pumpkins", leek: "leeks", swede: "swedes", onion: "onions" };

function paintFence(c, n, { ghost = false, last = false, rise = 1 } = {}) {
  const { x, y, down } = fencePiece(n), a = FENCEEDGE + x * FENCESTEP, b = FENCEEDGE + y * FENCESTEP; c.save(); c.translate(a, b); c.globalAlpha = ghost ? .55 : 1; c.lineWidth = 1.2; c.strokeStyle = INK; c.lineJoin = "round"; const wood = last ? "#ffe9ad" : "#d8ae6c", slat = (px, py, w, h) => { c.fillStyle = wood; c.fillRect(px, py, w, h); c.strokeRect(px, py, w, h); };
  if (down) { slat(-3.5, 6, 2.4, 50); slat(1.1, 6, 2.4, 50); for (let i = 0; i < 5; i++) slat(-4.5, 9 + i * 10 + (1 - rise) * -7, 9, 5); }
  else { slat(6, -7, 48, 2.6); slat(6, -1, 48, 2.6); for (let i = 0; i < 5; i++) { const px = 8.5 + i * 9.6, up = 14 * rise; c.fillStyle = wood; c.beginPath(); c.moveTo(px, 4); c.lineTo(px, 4 - up); c.lineTo(px + 2.4, 1 - up); c.lineTo(px + 4.8, 4 - up); c.lineTo(px + 4.8, 4); c.closePath(); c.fill(); c.stroke(); } }
  c.restore();
}
function drawPlots(c, up, plots, crops, { last = -1, ghost = -1, rising = -1, rise = 1, growing = [] } = {}) {
  c.setTransform(2, 0, 0, 2, 0, 0); c.lineCap = "round"; c.fillStyle = "#86a65c"; c.fillRect(0, 0, 372, 372); for (let i = 0; i < 110; i++) { c.strokeStyle = i % 2 ? "#77974f" : "#97b56b"; c.lineWidth = 1.4; const x = scatter(i, 41) * 372, y = scatter(i, 43) * 372; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 2, y - 5); c.stroke(); }
  c.fillStyle = "#8a6844"; c.fillRect(FENCEEDGE, FENCEEDGE, 300, 300);
  for (let n = 0; n < FENCED * FENCED; n++) {
    const x = FENCEEDGE + n % FENCED * FENCESTEP, y = FENCEEDGE + Math.floor(n / FENCED) * FENCESTEP, who = plots[n]; c.fillStyle = who < 0 ? "#94724c" : who ? "#5b4030" : "#c9a36c"; c.fillRect(x + 2, y + 2, 56, 56);
    c.strokeStyle = who < 0 ? "#83633f" : who ? "#4b3426" : "#b48d57"; c.lineWidth = 2; for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(x + 9, y + 15 + i * 11); c.lineTo(x + 51, y + 15 + i * 11); c.stroke(); }
    if (who >= 0) { c.save(); c.translate(x + 30, y + 47); const k = growing.includes(n) ? rise : 1; if (k > .02) VEG[crops[who]](c, (crops[who] === "leek" || crops[who] === "onion" ? 25 : 31) * k); c.restore(); }
  }
  for (const down of [false, true]) for (const n of up) if (fencePiece(n).down === down) paintFence(c, n, { last: n === last, rise: n === rising ? rise : 1 }); if (ghost >= 0) paintFence(c, ghost, { ghost: true });
  for (let y = 0; y <= FENCED; y++) for (let x = 0; x <= FENCED; x++) { const a = FENCEEDGE + x * FENCESTEP, b = FENCEEDGE + y * FENCESTEP; c.fillStyle = "#1a2a1044"; c.beginPath(); c.ellipse(a + 1, b + 5, 7, 3, 0, 0, 7); c.fill(); c.fillStyle = "#7a5230"; c.strokeStyle = INK; c.lineWidth = 1.3; c.fillRect(a - 4, b - 9, 8, 14); c.strokeRect(a - 4, b - 9, 8, 14); c.fillStyle = "#e6c389"; c.fillRect(a - 4, b - 11, 8, 4); c.strokeRect(a - 4, b - 11, 8, 4); }
}

async function drawFences(said = "", last = -1) {
  const d = await get("fences"), entering = tab !== "fences"; tab = "fences"; chosen = null; if (entering) { content.scrollTop = 0; fenceBusy = false; fenceAt = -1; } for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const g = d.game, title = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Fences")], send = async (body) => { const got = await post("fences", body).catch(() => ({ ok: false, said: "Somebody has walked off with the hammer. Try again." })); if (!got.ok) await drawFences(got.said); return got; };
  const face = (o) => { const pic = el("canvas", { width: 100, height: 120, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); bustOf(c, o, 25, 47, 5.6, 0, Boolean(g && g.over && g.score[0] > g.score[1])); return pic; }, tale = (s) => s ? ` You have won ${s[0]}, and lost ${s[1]}.` : "";
  const vegetable = (key) => { const pic = el("canvas", { width: 68, height: 68, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.translate(17, 28); VEG[key](c, key === "leek" || key === "onion" ? 17 : 22); return pic; };
  const rules = el("details", { className: "gap" }, el("summary", {}, "How to play"), el("ul", {}, ["Take turns to put up one piece of fence, between any two posts that are next to each other.", "If your piece is the last side of a plot, the plot’s yours. You plant it, and then you have to go again.", "When all the fence is up, whoever has the most plots has won. There are twenty-five, so it can’t be a draw."].map(line => el("li", {}, line))), el("p", {}, "Try not to put up the third side of anything, because then somebody else can put up the fourth. Sooner or later you’ll have to, so give away the shortest row that you can."), el("p", { className: "quiet" }, "People who are good at this will sometimes leave you two plots that they could have had. They haven’t forgotten."));
  if (!g) {
    if (fenceCrop < 0) fenceCrop = d.crop; const begin = async (who) => { const got = await send({ do: "start", who, crop: fenceCrop }); if (got.ok) { fenceAt = -1; await drawFences("", got.steps.length ? got.steps[got.steps.length - 1].fence : -1); } };
    const seeds = el("div", { className: "row chapters seeds", role: "group", "aria-label": "What you’ll plant" }, d.crops.map((key, n) => el("button", { className: "action plain small", "aria-pressed": String(fenceCrop === n), onclick: (e) => { fenceCrop = n; for (const b of seeds.children) b.setAttribute("aria-pressed", String(b === e.currentTarget)); } }, vegetable(key), CROPNAMES[key])));
    return fill(...title, said ? el("p", { className: "answer", role: "status" }, said) : null, el("p", {}, "There’s a spare bit at the end of the allotments, and nobody can agree whose it is. ", el("b", {}, "Put up the last side of a plot, and it’s yours."), " You may know it as dots and boxes."), el("h3", { className: "gap" }, "What you’ll plant"), seeds,
      el("h3", { className: "gap" }, "Two of you"), el("p", {}, "If there’s somebody sitting next to you, take turns with the mouse, or pass it across."), el("div", { className: "row" }, el("button", { className: "action", onclick: () => begin("friend") }, "Play each other")),
      el("h3", { className: "gap" }, "Or somebody in the village"), el("div", { className: "conkers" }, d.here.map(o => el("div", { className: "found" }, face(o), el("p", {}, el("b", {}, o.name), `. ${o.good}.`, el("span", { className: "quiet" }, tale(o.slate))), el("div", { className: "row" }, el("button", { className: "action small", onclick: () => begin(o.id) }, `Play ${o.first}`))))), d.here.length ? null : el("p", { className: "quiet" }, "Everybody is asleep."), rules,
      el("p", { className: "quiet gap" }, d.star ? `You’ve beaten ${NUMBERED[d.beaten] || d.beaten} different people, and there’s a gold star for that.` : `Beat ${NUMBERED[d.enough]} different people, and there’s a gold star. ${d.beaten ? `You’ve beaten ${NUMBERED[d.beaten]}.` : "You haven’t beaten anybody yet."}`));
  }
  const pic = el("canvas", { width: 744, height: 744, className: "bench", role: "img", "aria-label": "Twenty-five plots, in five rows of five, with a post at every corner." }), c = pic.getContext("2d"), spots = el("div", { className: "points onplots" }), says = el("p", { className: "answer", role: "status" }), what = el("p", { className: "quiet morrisnow" }), count = el("div", { className: "fencecount" });
  const mine = !g.over && (g.friend || g.turn === 0), names = g.friend ? ["The first of you", "The second of you"] : ["You", g.who.first]; let up = [...g.up], plots = [...g.plots];
  const tell = () => count.replaceChildren(...[0, 1].map(who => { const many = plots.filter(p => p === who).length; return el("div", { className: `fenceside side${who}` }, vegetable(g.crops[who]), el("p", {}, names[who], el("b", {}, String(many)))); }));
  const paint = (more = {}) => drawPlots(c, up, plots, g.crops, { last, ...more }), look = (n) => { if (!fenceBusy) paint(n >= 0 && mine && !up.includes(n) ? { ghost: n } : {}); };
  const show = (focus) => {
    paint(); tell(); what.textContent = g.over ? "" : g.friend ? `${names[g.turn]} to go, with the ${CROPNAMES[g.crops[g.turn]]}.` : "Your turn. Choose a gap between two posts."; what.hidden = g.over;
    spots.replaceChildren(...(g.over ? [] : [...Array(2 * FENCEROW).keys()].map(n => { const { x, y, down } = fencePiece(n), left = FENCEEDGE + x * FENCESTEP - (down ? FENCESTEP / 2 : 0), top = FENCEEDGE + y * FENCESTEP - (down ? 0 : FENCESTEP / 2), there = up.includes(n), size = `${FENCESTEP / 3.72}%`; return el("button", { style: `left:${left / 3.72}%;top:${top / 3.72}%;width:${size};height:${size}`, "aria-label": `${down ? `Row ${y + 1}, ${x ? `after plot ${x}` : "before plot 1"}` : `Across, ${y ? `below row ${y}` : "above row 1"}, plot ${x + 1}`}: ${there ? "fence" : "a gap"}`, disabled: there, onclick: (e) => act(n, e.detail === 0), onmouseenter: () => look(n), onmouseleave: () => look(-1), onfocus: () => look(n), onblur: () => look(-1) }); })));
    if (focus && fenceAt >= 0) { const near = [...spots.children].map((b, n) => [b, Math.abs(n - fenceAt)]).filter(([b]) => !b.disabled).sort((a, b) => a[1] - b[1])[0]; if (near) near[0].focus({ preventScroll: true }); }
  };
  const run = (ms, draw) => new Promise(done => { const began = performance.now(), go = () => { const part = calm ? 1 : Math.min(1, Math.max(0, (performance.now() - began) / ms)); draw(part); if (part < 1 && pic.isConnected) requestAnimationFrame(go); else done(); }; go(); });
  const act = async (fence, byKey) => {
    if (fenceBusy || !mine || up.includes(fence)) return; fenceBusy = true; fenceAt = byKey ? fence : -1; const got = await send({ do: "play", moves: g.moves, fence }).catch(() => null); if (!got || !got.ok) { fenceBusy = false; return; }
    for (const [i, step] of got.steps.entries()) {
      if (i) await new Promise(r => setTimeout(r, calm ? 250 : i === 1 ? 420 : 160)); if (!pic.isConnected || tab !== "fences") break; up.push(step.fence); last = step.fence; for (const p of step.got) plots[p] = step.who; if (sound.on && sound.audio) sound.clack();
      await run(step.got.length ? 320 : 200, (part) => { const u = part * (2 - part); paint({ rising: step.fence, rise: u, growing: step.got }); }); tell(); if (step.got.length && sound.on && sound.audio) sound.snap();
    }
    fenceBusy = false; if (!pic.isConnected || tab !== "fences") return; await drawFences("", last); const over = content.querySelector(".fenceover"); if (over) { over.scrollIntoView({ block: "nearest" }); if (sound.on && sound.audio && over.dataset.won) sound.crowd(); }
  };
  const [a, b] = g.score, line = said || g.said || (g.over ? `${names[a > b ? 0 : 1]} won, by ${Math.max(a, b)} plots to ${Math.min(a, b)}.` : ""); says.textContent = line; says.hidden = !line;
  const simple = (label, body, then) => el("button", { className: "action plain small", onclick: async () => { if (fenceBusy) return; const got = await send(body); if (got.ok) await then(); } }, label);
  fill(...title, g.friend ? el("p", {}, "There are two of you, so it’s between yourselves.") : el("div", { className: "conkers" }, el("div", { className: "found" }, face(g.who), el("p", {}, "You’re playing ", link(g.who), `. ${g.who.good}.`, el("span", { className: "quiet" }, tale(g.who.slate))))), el("div", { className: "railway" }, pic, spots), count, what, says,
    g.over ? el("div", { className: "row fenceover", ...(g.friend || a > b ? { "data-won": "yes" } : {}) }, el("button", { className: "action", onclick: async () => { if ((await send({ do: "stop" })).ok) await drawFences(); } }, "Another game"))
      : el("div", { className: "row" }, g.back ? simple("Take that back", { do: "back", moves: g.moves }, () => drawFences()) : null, simple("Give up", { do: "stop" }, () => drawFences("You’ve taken it all down again. Nobody has won."))), rules);
  show(!entering && fenceAt >= 0);  // now that it’s on the page, because nothing can be focused until it is
}
