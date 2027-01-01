/* What people are thinking: over their heads on the map, on their own page, and six of them sitting on a wall. slumber/thoughts.py knows. */
"use strict";

/* A thought, with a picture in it. x and y are the middle of it, and it comes from a head at hx, hy. */
function thoughtBubble(c, x, y, wide, high, hx, hy, pic) {
  c.save(); c.fillStyle = "#fffdf5"; c.strokeStyle = INK; c.lineWidth = Math.max(.7, wide / 44); c.lineJoin = "round";
  for (const [far, r] of [[.94, .055], [.72, .085]]) { c.beginPath(); c.arc(x + (hx - x) * far, y + (hy - y) * far, wide * r, 0, 7); c.fill(); c.stroke(); }
  const puffs = 9; c.beginPath(); for (let i = 0; i < puffs; i++) { const a = i / puffs * Math.PI * 2, b = (i + 1) / puffs * Math.PI * 2, m = (a + b) / 2; if (!i) c.moveTo(x + Math.cos(a) * wide * .43, y + Math.sin(a) * high * .43); c.quadraticCurveTo(x + Math.cos(m) * wide * .6, y + Math.sin(m) * high * .6, x + Math.cos(b) * wide * .43, y + Math.sin(b) * high * .43); } c.closePath(); c.fill(); c.stroke();
  if (pic) { const size = Math.min(wide, high) * .7; c.drawImage(pic, x - size / 2, y - size / 2, size, size); } c.restore();
}
const thoughtPic = (pic) => !pic ? null : pic.face ? smallFace({ id: pic.face }) : EMBLEMS.has(pic.card) ? EMBLEMS.draw(pic.card) : null;

/* ---- on the map: one of them at a time, every so often ------------------------------------------------------------ */
let overHead = null;            // whose it is, the picture, what it says, and when it goes
addEventListener("load", () => setInterval(async () => {                     // not before app.js has arrived
  if (!state || state.nap || state.speed === 0 || state.speed > 12 || document.hidden || footLoose || overHead && performance.now() < overHead.until + 5000) return;
  const chatting = new Set(state.chats.flatMap(([, a, b]) => [a, b])), left = view.x + 30, top = view.y + 60, right = view.x + canvas.clientWidth / view.zoom - 30, bottom = view.y + canvas.clientHeight / view.zoom - 10;
  const about = [...figures.values()].filter(f => !f.inside && f.id !== state.you && !chatting.has(f.id) && !hidingNow(f.id) && f.x > left && f.x < right && f.y > top && f.y < bottom); if (!about.length) return;
  const f = about[Math.floor(Math.random() * about.length)], t = await get("thought?id=" + f.id).catch(() => null), pic = t && !t.dreaming && thoughtPic(t.pic); if (pic) overHead = { id: f.id, pic, text: t.text, until: performance.now() + 9000 };
}, 2500));
const thoughtSpot = () => { const f = overHead && performance.now() < overHead.until && figures.get(overHead.id); return f && !f.inside && !hidingNow(f.id) ? [f.x + 13, f.y - 39, f] : null; };
function thinkingAbout(c) { const at = thoughtSpot(); if (at) thoughtBubble(c, at[0], at[1], 27, 23, at[2].x + 2, at[2].y - 17, overHead.pic); }
function thoughtUnder(x, y) { const at = thoughtSpot(); return at && Math.hypot(at[0] - x, at[1] - y) < 15 ? { person: at[2], thought: overHead.text } : null; }

/* ---- the six of them on the wall ---------------------------------------------------------------------------------- */
let onWall = { t: null, whose: {}, who: null };           // which of them you think it is, for each thought
function sittingOnWall(p, n, bubble, mine) {
  const pic = el("canvas", { width: 248, height: 456, "aria-hidden": "true" }), c = pic.getContext("2d"), f = figures.get(p.id); c.scale(2, 2); c.lineJoin = c.lineCap = "round";
  const dark = darkness() > .75, X = -n * 124; c.fillStyle = dark ? "#26325c" : "#b5d8e4"; c.fillRect(0, 0, 124, 228); c.save(); c.translate(X, 14); c.fillStyle = state.snow > 1 ? "#dfe8e8" : dark ? "#3d5545" : "#93b083"; c.beginPath(); c.moveTo(0, 124); c.quadraticCurveTo(190, 78, 380, 112); c.quadraticCurveTo(570, 74, 744, 116); c.lineTo(744, 228); c.lineTo(0, 228); c.fill();
  c.strokeStyle = INK; c.lineWidth = 2; for (const [x, h] of [[68, 34], [254, 28], [438, 38], [622, 30]]) { c.fillStyle = "#a9aca2"; c.beginPath(); c.moveTo(x - 13, 142); c.lineTo(x - 13, 142 - h); c.quadraticCurveTo(x, 128 - h, x + 13, 142 - h); c.lineTo(x + 13, 142); c.closePath(); c.fill(); c.stroke(); }
  c.restore(); if (mine) { c.fillStyle = "#f6dc7a55"; c.fillRect(0, 0, 124, 228); }
  // The wall goes behind their legs, and in front of everything else.
  c.save(); c.translate(X, 0); for (let row = 0; row < 4; row++) for (let i = -1; i < 14; i++) { const x = i * 58 + row % 2 * 29; c.fillStyle = ["#b7b2a4", "#a8a497", "#c2bdae"][Math.floor(scatter(i + 3, row + 5) * 3)]; c.strokeStyle = INK; c.lineWidth = 1.6; c.beginPath(); c.roundRect(x + 1, 146 + row * 20, 56, 19, 4); c.fill(); c.stroke(); } c.fillStyle = "#cfcabb"; c.fillRect(-4, 136, 752, 12); c.strokeRect(-4, 136, 752, 12); c.restore(); c.fillStyle = state.snow > 1 ? "#f3f6f4" : dark ? "#465f43" : "#86a95e"; c.fillRect(0, 216, 124, 12);
  if (f) { const was = state.you; state.you = null; c.save(); try { c.save(); c.beginPath(); c.rect(0, 0, 124, 143); c.clip(); bustOf(c, { ...f, moving: false }, 62, f.age < 16 ? 108 : 104, 6.2); c.restore(); } finally { state.you = was; c.restore(); } c.strokeStyle = INK; for (const s of [-1, 1]) { c.strokeStyle = INK; c.lineWidth = 13; c.beginPath(); c.moveTo(62 + s * 9, 146); c.lineTo(62 + s * 11, 176); c.stroke(); c.strokeStyle = "#5d5148"; c.lineWidth = 8; c.stroke(); c.fillStyle = INK; c.beginPath(); c.ellipse(62 + s * 14, 181, 11, 6, 0, 0, 7); c.fill(); } }
  if (bubble.pic) thoughtBubble(c, 60, 30, 66, 48, 88, 74, bubble.pic); else { thoughtBubble(c, 60, 28, 52, 42, 88, 74, null); c.fillStyle = INK; c.font = "27px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(bubble.text, 60, 37); }
  return pic;
}
function wallCard(p) {
  const row = (name, ...what) => [el("dt", {}, name), el("dd", {}, ...what)], faces = (name, list) => list.length ? row(name, el("div", { className: "wallfaces" }, list.map(q => el("span", {}, smallFace(q), q.name.split(" ")[0])))) : [], tie = { feud: "Not speaking to", courting: "Courting", engaged: "Engaged to" };
  return [el("h3", {}, p.name), el("dl", { className: "facts" }, row("Does", `${cap1(p.title)}, ${p.age}`), row("Birthday", p.born), row("Hobby", p.hobby), p.dog ? row("Dog", p.dog) : [], row("Hat", cap1(p.hat)), p.traits.map(([t, d]) => row({ early: "Early bird", nightowl: "Night owl" }[t] || cap1(t), d)), p.bonds.map(([k, q]) => row(tie[k], q.name)), faces("Fond of", p.fond), faces("Avoids", p.avoid))];
}
async function drawThoughts(said = "") {
  const d = await get("thoughts"), entering = tab !== "thoughts"; tab = "thoughts"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const now = d.now, head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "A penny for them")], send = async (body) => { const r = await post("thoughts", body); await drawThoughts(r.ok ? "" : r.said); };
  if (!now) return fill(head, el("p", { className: "quiet" }, "Six people are sitting on the churchyard wall, and none of them has said anything for ten minutes. You could work out what each of them is thinking."),
    d.wall.length ? el("div", { className: "wall" }, d.wall.map((p, n) => el("div", {}, sittingOnWall(p, n, { text: "…" }), el("span", {}, p.name.split(" ")[0])))) : el("p", { className: "gap" }, "There’s nobody there today. It’s the wrong sort of wind."),
    d.wall.length ? el("button", { className: "action gap", onclick: () => send({ do: "start" }) }, "Sit down opposite") : null, said ? el("p", { role: "status" }, said) : null,
    d.first ? el("p", { className: "quiet gap" }, `You’ve got all six straight off ${d.first === 1 ? "once" : d.first === 2 ? "twice" : `${d.first} times`}${d.star ? ", and there’s a gold star for that" : ""}.`) : el("p", { className: "quiet gap" }, "There’s a gold star for getting all six of them straight off, three times."));
  if (onWall.t !== now.t) onWall = { t: now.t, whose: {}, who: null };
  now.thoughts.forEach((t, n) => { if (t.of) onWall.whose[n] = t.of; });
  const people = now.people, status = el("p", { className: "wallsaid", role: "status" }, said || now.said), wall = el("div", { className: "wall" }), card = el("div", { className: "wallcard" }), list = el("div", { className: "wallthoughts" });
  const settled = (id) => now.thoughts.some(t => t.of === id), thoughtOf = (id) => Object.keys(onWall.whose).find(n => onWall.whose[n] === id);
  const ready = el("button", { className: "action gap", onclick: async () => { ready.disabled = true; const whose = now.thoughts.map((_, n) => onWall.whose[n]); onWall.whose = {}; await send({ do: "guess", whose }); } }, "Give them a penny each");
  const paint = (focus = "") => {
    wall.replaceChildren(...people.map((p, n) => { const at = thoughtOf(p.id), sure = settled(p.id), mine = onWall.who === p.id; return el("button", { className: "sitter" + (mine ? " mine" : ""), "data-who": p.id, "aria-pressed": String(mine), "aria-label": `${p.name}${sure ? ", and you were right" : at ? `, with thought ${+at + 1}` : ""}`, onclick: () => { onWall.who = p.id; paint(`[data-who="${p.id}"]`); } }, sittingOnWall(p, n, sure ? { pic: thoughtPic(now.thoughts[at].pic) } : { text: at ? String(+at + 1) : "?" }, mine), el("span", {}, p.first)); }));
    const who = people.find(p => p.id === onWall.who); card.replaceChildren(...(who ? wallCard(who).flat() : [el("p", { className: "quiet" }, now.over ? "You can still look at who they are." : "Click on one of them to see what’s known about them. Then click on the thought that you think is theirs.")]));
    list.replaceChildren(...now.thoughts.map((t, n) => { const id = onWall.whose[n], p = id && people.find(q => q.id === id); return el("div", { className: "wallthought" + (t.of ? " right" : "") },
      el("button", { "data-n": n, disabled: Boolean(t.of), "aria-label": `Thought ${n + 1}: ${t.text} ${t.of ? `That was ${p.first}.` : p ? `You’ve given it to ${p.first}.` : "Nobody has got it yet."}`, onclick: () => { if (!onWall.who) { status.textContent = "Choose somebody on the wall first."; return; } if (settled(onWall.who)) { status.textContent = `You already know what ${people.find(q => q.id === onWall.who).first} is thinking.`; return; } const had = thoughtOf(onWall.who); if (had) delete onWall.whose[had]; if (had !== String(n)) onWall.whose[n] = onWall.who; paint(`[data-n="${n}"]`); } },
        el("b", {}, String(n + 1)), el("span", {}, `“${t.text}”`), p ? el("i", {}, smallFace(p), p.first) : el("i", { className: "nobody" }, "Who?")),
      now.did && now.did.n === n ? el("p", {}, now.did.text) : t.deed ? el("button", { className: "action plain small", onclick: () => send({ do: "act", number: n }) }, t.deed) : null); }));
    ready.disabled = Object.keys(onWall.whose).length < 6; if (focus) { const it = content.querySelector(focus); if (it) it.focus({ preventScroll: true }); }
  };
  paint();
  fill(head, el("p", { className: "quiet" }, now.over ? now.did ? "That was your last penny. There’ll be six more of them tomorrow." : "You’ve got one penny left, so you could do something about one of them." : "One of these thoughts belongs to each of them. All of it’s true, and it’s all on their cards."), wall, status, card, el("h3", {}, "What they’re thinking"), list, now.over ? null : ready);
}
