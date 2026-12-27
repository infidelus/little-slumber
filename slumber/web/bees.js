/* Telling the bees. They fly about, and when they are told something true, they show you what they think of it. The rules are in slumber/bees.py. */
"use strict";

const HONEYS = { love: "#e79a8c", sad: "#7a4320", cross: "#8f8f3a", daft: "#f0b93a", wild: "#e6d36a", new: "#f4c98a" };
/* What they make in the air. Each takes how far round it a bee is, from 0 to 1, and says where to go. */
const along = (points) => { const n = points.length - 1; return (t) => { const i = Math.min(n - 1, Math.floor(t * n)), k = t * n - i, [a, b] = points[i], [x, y] = points[i + 1]; return [a + (x - a) * k, b + (y - b) * k]; }; };
const SHOWN = {
  love: (t) => { const a = t * Math.PI * 2; return [Math.sin(a) ** 3 * 46, -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) * 2.9]; },
  sad: (t) => { const a = t * Math.PI * 2; return [Math.sin(a) * Math.sin(a / 2) ** 2 * 40, -Math.cos(a) * 44 * -1 * -1 + 2]; },
  cross: (t) => t < .5 ? [-44 + t * 176, -40 + t * 160] : [44 - (t - .5) * 176, -40 + (t - .5) * 160],
  daft: (t) => { if (t < .7) { const a = Math.PI * (.06 + t / .7 * .88); return [Math.cos(a) * 46, Math.sin(a) * 34 + 2]; } const eye = t < .85 ? -1 : 1, a = ((t - .7) % .15) / .15 * Math.PI * 2; return [eye * 20 + Math.cos(a) * 6, -26 + Math.sin(a) * 9]; },
  wild: (t) => { const a = t * Math.PI * 2, r = 26 + 20 * Math.cos(5 * a); return [Math.cos(a - Math.PI / 2) * r, Math.sin(a - Math.PI / 2) * r]; },
  new: along([[-34, 38], [-34, -4], [-46, -4], [0, -42], [46, -4], [34, -4], [34, 38], [8, 38], [8, 12], [-8, 12], [-8, 38], [-34, 38]]),
};
function beeOn(c, x, y, way, k, now, n) {
  c.save(); c.translate(x, y); c.scale(k * (way < 0 ? -1 : 1), k); const flap = calm ? .7 : .55 + Math.abs(Math.sin(now / 95 + n)) * .4;
  c.fillStyle = "rgba(255,255,255,.75)"; c.strokeStyle = "rgba(60,50,40,.5)"; c.lineWidth = .5; for (const s of [-1.4, 1]) { c.beginPath(); c.ellipse(s, -3.2, 1.7, 3 * flap, s * .25, 0, 7); c.fill(); c.stroke(); }
  c.fillStyle = "#f0b93a"; c.strokeStyle = INK; c.lineWidth = .9; c.beginPath(); c.ellipse(0, 0, 4.2, 2.8, 0, 0, 7); c.fill(); c.fillStyle = INK; c.fillRect(-2, -2.6, 1.3, 5.2); c.fillRect(.6, -2.6, 1.2, 5.2); c.beginPath(); c.ellipse(0, 0, 4.2, 2.8, 0, 0, 7); c.stroke(); c.restore();
}
/* An old straw hive, on a stool. It stands on 0, 0, and is about 40 across. */
function skep(c, k = 1, snow = 0) {
  c.save(); c.scale(k, k); c.strokeStyle = INK; c.lineWidth = 1.4; c.lineJoin = "round"; const box = (colour, x, y, w, h) => { c.fillStyle = colour; c.fillRect(x, y, w, h); c.strokeRect(x, y, w, h); };
  box("#7a5535", -15, -12, 4, 12); box("#7a5535", 11, -12, 4, 12); box("#94694a", -22, -15, 44, 5); const dome = () => { c.beginPath(); c.moveTo(-18, -15); c.bezierCurveTo(-22, -40, -10, -51, 0, -51); c.bezierCurveTo(10, -51, 22, -40, 18, -15); c.closePath(); };
  c.fillStyle = "#d9ab57"; dome(); c.fill(); c.save(); dome(); c.clip(); c.strokeStyle = "#a87a30"; c.lineWidth = 1.2; for (let y = -46; y < -15; y += 5.6) { c.beginPath(); c.moveTo(-22, y); c.quadraticCurveTo(0, y + 4, 22, y); c.stroke(); } if (snow > 1) { c.fillStyle = "#f3f6f8"; c.fillRect(-24, -54, 48, 11); } c.restore(); dome(); c.stroke();
  c.fillStyle = "#2b211c"; c.beginPath(); c.arc(0, -15, 5.4, Math.PI, 0); c.fill(); c.restore();
}
/* On the map: by the gate of the allotments, with one or two of them about when it's warm. */
const HIVE = [42.52, 36.4];
function hiveAbout(c, time) {
  const x = HIVE[0] * CELL, y = HIVE[1] * CELL; c.save(); c.translate(x, y); c.fillStyle = "rgba(30,30,50,.22)"; c.beginPath(); c.ellipse(1, 0, 8, 2.4, 0, 0, 7); c.fill(); skep(c, .35, state.snow);
  if (state.temp > 8 && darkness() < .5) for (let n = 0; n < 3; n++) { const a = calm ? n * 2 : time / 1300 + n * 2.1; beeOn(c, Math.cos(a) * (11 + n * 3), -14 + Math.sin(a * 1.7 + n) * 7, -Math.sin(a), .42, time, n); } c.restore();
}
const hiveUnder = (x, y) => Math.abs(x - HIVE[0] * CELL) < 9 && y < HIVE[1] * CELL + 3 && y > HIVE[1] * CELL - 22;

function hivePicture(d, just) {
  const W = 372, H = 216, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench", role: "img", "aria-label": d.sort ? `The hive at the allotments, and the bees, who have made ${{ love: "a heart", sad: "a tear", cross: "a cross", daft: "a smile", wild: "a flower", new: "a house" }[d.sort]} in the air` : "A straw hive at the allotments" }), c = pic.getContext("2d"), began = performance.now();
  const hush = d.asleep || d.picked !== null && !d.sort, many = hush ? 0 : d.sort ? 74 : d.winter ? 5 : 26, home = [84, 170], middle = [246, 82];
  requestAnimationFrame(function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const since = Math.max(0, now - began), dark = darkness(), snow = state.snow; c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = c.lineCap = "round";
    c.fillStyle = { clear: "#a9d3e6", cloud: "#b8c6cc", drizzle: "#a3b1b8", rain: "#93a2ab", storm: "#76848f", fog: "#ccd2d2", snow: "#dbe3e8", wind: "#b3ccd6" }[state.sky]; c.fillRect(0, 0, W, H);
    const grass = snow > 1 ? "#edf2f5" : PALETTES[state.season].grass; c.fillStyle = grass; c.globalAlpha = .6; c.beginPath(); c.ellipse(270, 178, 240, 40, 0, 0, 7); c.fill(); c.globalAlpha = 1; c.fillRect(0, 164, W, H - 164);
    // The beans, and the shed, and the fence, a long way off
    c.strokeStyle = INK; c.lineWidth = 1.2; c.fillStyle = "#8a6240"; c.fillRect(318, 118, 38, 34); c.strokeRect(318, 118, 38, 34); c.fillStyle = "#6d4a35"; c.beginPath(); c.moveTo(312, 120); c.lineTo(337, 102); c.lineTo(362, 120); c.closePath(); c.fill(); c.stroke();
    for (let i = 0; i < 6; i++) { const x = 176 + i * 22; c.beginPath(); c.moveTo(x - 6, 168); c.lineTo(x + 2, 130); c.moveTo(x + 8, 168); c.lineTo(x, 130); c.stroke(); if (state.month >= 5 && state.month <= 10) for (let l = 0; l < 6; l++) { c.fillStyle = l % 3 ? "#5f8a4a" : "#d9583f"; c.beginPath(); c.arc(x + Math.sin(l * 2 + i) * 5, 137 + l * 5, l % 3 ? 3.4 : 1.8, 0, 7); c.fill(); } }
    if (["spring", "summer"].includes(state.season)) for (let i = 0; i < 30; i++) { c.fillStyle = ["#fffaf0", "#e79ab0", "#f0c94a", "#a58fd0"][i % 4]; c.beginPath(); c.arc(scatter(i, 5) * W, 176 + scatter(i, 6) * 36, 2, 0, 7); c.fill(); }
    c.save(); c.translate(...home); c.fillStyle = "rgba(30,30,50,.2)"; c.beginPath(); c.ellipse(6, 8, 52, 8, 0, 0, 7); c.fill(); c.translate(0, 8); skep(c, 2.1, snow); if (d.picked !== null && !d.sort) { c.fillStyle = "#94694a"; c.strokeStyle = INK; c.lineWidth = 1.4; c.save(); c.rotate(.06); c.fillRect(-14, -44, 27, 13); c.strokeRect(-14, -44, 27, 13); c.restore(); } c.restore();
    const gather = d.sort ? just && !calm ? Math.min(1, Math.max(0, since - 500) / 2600) : 1 : 0, ease = gather * gather * (3 - 2 * gather), t = calm ? 0 : now / 1000;
    for (let n = 0; n < many; n++) {
      const wide = 34 + scatter(n, 2) * 120, a = t * (.35 + scatter(n, 3) * .5) * (n % 2 ? 1 : -1) + n * 2.4, x = home[0] + 60 + Math.cos(a) * wide * .9, y = 84 + Math.sin(a * 1.6 + n) * (18 + scatter(n, 4) * 46); let px = x, py = y, way = -Math.sin(a) * (n % 2 ? 1 : -1);
      if (d.sort) { const [sx, sy] = SHOWN[d.sort]((n / many + t * .025) % 1), wob = calm ? 0 : Math.sin(t * 3 + n) * 1.6; px = x + (middle[0] + sx * 1.5 + wob - x) * ease; py = y + (middle[1] + sy * 1.5 + wob - y) * ease; way = ease > .5 ? (d.sort === "cross" && n < many / 2 ? 1 : -1) : way; }
      beeOn(c, px, py, way, d.sort ? 1.05 : 1.2, now, n);
      if (d.winter) { c.strokeStyle = ["#c4553f", "#3d6690", "#4d7a45"][n % 3]; c.lineWidth = 1.8; c.beginPath(); c.moveTo(px + 1.8 * Math.sign(way || 1), py - 2.6); c.lineTo(px + 1.8 * Math.sign(way || 1), py + 2.6); c.stroke(); }
    }
    if (dark > .1) { c.fillStyle = `rgba(22,30,66,${dark * .55})`; c.fillRect(0, 0, W, H); }
    requestAnimationFrame(paint);
  });
  return pic;
}
function honeyJar(jar) {
  const pic = el("canvas", { width: 88, height: 104, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.lineWidth = 1.4; c.strokeStyle = INK; c.lineJoin = "round"; const glass = () => { c.beginPath(); c.roundRect(6, 13, 32, 35, 6); };
  c.save(); glass(); c.clip(); jar.spoons.forEach((sort, i) => { c.fillStyle = HONEYS[sort]; c.fillRect(6, 48 - (i + 1) * 6.4, 32, 6.8); }); c.fillStyle = "rgba(255,255,255,.35)"; c.fillRect(10, 18, 3, 26); c.restore(); glass(); c.stroke(); c.fillStyle = "#c4553f"; c.fillRect(8, 5, 28, 8); c.strokeRect(8, 5, 28, 8); c.fillStyle = "#fffaf0"; c.fillRect(14, 26, 22, 13); c.strokeRect(14, 26, 22, 13); beeOn(c, 25, 33.5, 1, 1.2, 0, 1); return pic;
}
async function drawBees(just = false) {
  const d = await get("bees"), entering = tab !== "bees"; tab = "bees"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const done = d.picked !== null, says = el("p", { className: "answer", role: "status", hidden: !d.said }, d.said), head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Telling the bees")];
  const say = (n) => async () => { for (const b of content.querySelectorAll(".rumours button")) b.disabled = true; const got = await post("bees", { n }).catch(() => ({ ok: false, said: "They didn’t hear. Try again." })); if (tab !== "bees") return; if (got.ok) { if (sound.on && sound.audio) sound.clack(); return drawBees(true); } await drawBees(); const box = content.querySelector(".answer"); box.hidden = false; box.textContent = got.said; };
  const news = d.news.length && !(d.asleep && !done) ? el("div", { className: "rumours" }, d.news.map((one, n) => done ? el("div", { className: `rumour${n === d.picked ? " told" : ""}` }, el("p", {}, one.text), el("p", { className: "quiet" }, one.true ? "True, every word." : ["Not true. ", el("em", {}, one.real)])) : el("button", { className: "rumour", onclick: say(n) }, one.text))) : null;
  const left = d.need - d.spoons.length, pot = el("p", { className: "gap" }, d.filled ? "That has filled the jar." : d.spoons.length ? `In the jar so far: ${d.spoons.map(s => d.tastes[s]).join(", ")}. ${left === 1 ? "One more true thing" : `${["", "", "Two", "Three", "Four", "Five"][left]} more true things`}, and it will be full.` : `${d.need === 5 ? "Five" : d.need} true things make a jar of honey, and it will taste of whatever they were.`);
  fill(head, done ? null : el("p", {}, "When something has happened, somebody has to go and tell the bees, or they take it badly. Only one of these is true. In the other two, it was somebody else. ", el("button", { className: "link", onclick: () => openTab("news") }, "It has all been in the news"), "."), hivePicture(d, just), says,
    d.asleep && !done ? el("p", {}, "They have gone to bed. They will want to hear about it from seven in the morning.") : !d.news.length ? el("p", {}, "Not enough has happened to be worth walking down here for. Come back tomorrow.") : done ? null : el("p", { className: "gap" }, d.winter ? "In the winter only the ones with scarves come out, but they will tell the rest. Knock, and say:" : "Knock, and say:"), news,
    done ? el("p", { className: "quiet" }, "They will want something else tomorrow.") : null, pot, d.jars.length ? [el("h3", { className: "gap" }, d.made > d.jars.length ? `The last ${d.jars.length} jars of ${d.made}` : "On the shelf"), d.jars.map(j => el("div", { className: "line honeyed" }, honeyJar(j), el("div", {}, `${j.label[0].toUpperCase()}${j.label.slice(1)}.`, el("div", { className: "quiet" }, `${j.goes} ${j.date}.`))))] : null);
}
