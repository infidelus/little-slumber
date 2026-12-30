/* Listening in. What the speech bubbles are actually about. */
"use strict";

/* The two of them, from behind the hedge, or from behind the furniture. Whoever's talking has got the bubble. */
function fromTheHedge(c, a, b, lines) {
  const pic = el("canvas", { width: 1040, height: 440, className: "bench", "aria-hidden": "true" }), g = pic.getContext("2d"), place = world.places[c.where], out = !place || place.outdoors, began = performance.now(), looks = [a, b].map(p => ({ ...(figures.get(p.id) || { full: p.name, hat: "no hat at all", height: "middling", age: 40 }), coat: p.coat, id: p.id, x: 0, y: 0, moving: false }));
  (function paint(now) {
    if (!pic.isConnected && now - began > 1500) return; const t = now - began, n = calm ? lines.length - 1 : Math.floor(t / 700), line = lines[n], quiet = !line; g.setTransform(2, 0, 0, 2, 0, 0); g.lineJoin = g.lineCap = "round";
    if (out) { g.fillStyle = "#c4dfea"; g.fillRect(0, 0, 520, 220); g.fillStyle = "#a9c684"; g.beginPath(); g.moveTo(0, 116); g.quadraticCurveTo(140, 78, 290, 108); g.quadraticCurveTo(420, 82, 520, 106); g.lineTo(520, 220); g.lineTo(0, 220); g.fill(); g.fillStyle = "#8fb05f"; g.fillRect(0, 128, 520, 92); for (const [x, y, k] of [[56, 122, 1.1], [470, 118, .9]]) { g.fillStyle = "#8a5a35"; g.fillRect(x - 4 * k, y - 24 * k, 8 * k, 26 * k); g.fillStyle = "#5f8f45"; g.beginPath(); g.ellipse(x, y - 44 * k, 25 * k, 27 * k, 0, 0, 7); g.fill(); } }
    else { g.fillStyle = "#e6d3ae"; g.fillRect(0, 0, 520, 150); g.fillStyle = "#d9c293"; for (let x = 0; x < 520; x += 40) g.fillRect(x, 0, 16, 150); g.fillStyle = "#8a5a35"; g.fillRect(0, 146, 520, 80); g.fillStyle = "#5a3520"; g.fillRect(0, 142, 520, 6); g.strokeStyle = INK; g.lineWidth = 3; g.fillStyle = "#c4dfea"; g.fillRect(222, 26, 76, 62); g.strokeRect(222, 26, 76, 62); g.beginPath(); g.moveTo(260, 26); g.lineTo(260, 88); g.moveTo(222, 57); g.lineTo(298, 57); g.stroke(); }
    looks.forEach((f, i) => { const talking = line && line[0] === (i ? b : a).id; g.save(); g.translate(i ? 336 : 184, 192 - (talking && !calm ? Math.abs(Math.sin(now / 110)) * 2.6 : 0)); figureOn(g, f, 6.4); g.restore(); });
    if (!quiet) { const right = line[0] === b.id, x = right ? 416 : 104, long = Math.min(3, Math.ceil(line[1].length / 26)), high = 22 + long * 12, y = 14; g.fillStyle = "#fffaf0"; g.strokeStyle = INK; g.lineWidth = 2; g.beginPath(); g.roundRect(x - 70, y, 140, high, 14); g.fill(); g.stroke(); g.beginPath(); const s = right ? -1 : 1; g.moveTo(x + s * 34, y + high - 1); g.lineTo(x + s * 58, y + high + 18); g.lineTo(x + s * 54, y + high - 1); g.fill(); g.beginPath(); g.moveTo(x + s * 34, y + high); g.lineTo(x + s * 58, y + high + 18); g.lineTo(x + s * 54, y + high); g.stroke();
      g.strokeStyle = "#8d8172"; g.lineWidth = 2.4; const all = line[1].length / 26; for (let r = 0; r < long; r++) { const w = Math.min(1, Math.max(.2, all - r)) * 108; g.beginPath(); for (let i = 0; i <= w; i += 3) g.lineTo(x - 54 + i, y + 17 + r * 12 + Math.sin(i * .55 + r) * (scatter(Math.floor(i / 12), r) > .25 ? 2.6 : 0)); g.stroke(); } if (/[?!]/.test(line[1].slice(-1))) { g.fillStyle = "#b8412f"; g.font = "20px Fell, Georgia, serif"; g.textAlign = "center"; g.fillText(line[1].slice(-1), x + 60, y + high - 8); } }
    if (out) { for (const [r, tint] of [[2.5, INK], [0, "#3f6d34"]]) { g.fillStyle = tint; for (let i = 0; i < 22; i++) { g.beginPath(); g.ellipse(i * 26 - 8, 222 + scatter(i, 31) * 9, 22 + r, 24 + r, 0, 0, 7); g.fill(); } } } else { g.fillStyle = "#7c3b3b"; g.strokeStyle = INK; g.lineWidth = 2.5; g.beginPath(); g.roundRect(150, 196, 220, 60, 22); g.fill(); g.stroke(); }
    const blink = !calm && now % 3400 < 130, look = line ? line[0] === b.id ? 2.4 : -2.4 : 0; for (const x of [250, 270]) { g.fillStyle = "#fffaf0"; g.strokeStyle = INK; g.lineWidth = 1.6; g.beginPath(); g.ellipse(x, 209, 8, blink ? 1 : 7, 0, 0, 7); g.fill(); g.stroke(); if (!blink) { g.fillStyle = INK; g.beginPath(); g.arc(x + look, 208, 3, 0, 7); g.fill(); } }
    requestAnimationFrame(paint);
  })(began); return pic;
}

async function drawListening(want = {}) {
  const r = await get("listen?" + new URLSearchParams(want)), c = r.chat; tab = "listening"; chosen = null; followed = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "Listening in");
  if (!c) {
    const says = el("p", { role: "status" }, "Nobody’s said anything yet. You can hear a clock, and somebody not saying what they think. If you stay where you are, then you’ll hear whoever’s first."); fill(back, title, says);
    const wait = setInterval(async () => { if (tab !== "listening" || chosen || !says.isConnected) return clearInterval(wait); if (!state.chats.length) return; clearInterval(wait); await drawListening(); }, 1500); return;
  }
  const people = { [c.a.id]: c.a, [c.b.id]: c.b };
  // Each line arrives after a pause, as it would if you were behind the hedge.
  const lines = c.lines.map(([who, line], i) => { const n = el("p", { className: "speech" + (who === c.b.id ? " right" : "") }, el("b", {}, people[who].first), line); n.style.borderColor = world.coats[people[who].coat]; if (!calm) n.style.animationDelay = i * .7 + "s"; return n; });
  const after = el("div", { className: "after" }, c.slips.map(s => el("p", { className: "answer" }, s)), c.effects.map(e => el("p", { className: "quiet" }, e)));
  if (!calm) after.style.animationDelay = c.lines.length * .7 + "s";
  fill(back, title, el("p", { className: "quiet" }, link(c.a), " and ", link(c.b), `, at ${c.place}, ${c.at}`), fromTheHedge(c, c.a, c.b, c.lines), lines, after,
    el("button", { className: "action plain gap", onclick: () => drawListening().catch(() => {}) }, "Listen to somebody else"),
    r.others.length ? [el("h3", {}, "Also talking"), r.others.map(o => el("div", { className: "line withface" }, facesIn({ who: [o.a, o.b] }), el("div", {}, el("button", { className: "link", onclick: () => drawListening({ a: o.a, b: o.b, t: o.t }).catch(() => {}) }, o.names.join(" and ")), `, at ${o.place}`, o.gossip ? el("i", { className: "quiet" }, " (lowered voices)") : null)))] : null);
}
