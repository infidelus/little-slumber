/* The Review of the Year. */
"use strict";

/* What you get for it. Nobody has ever asked for one of these, and nobody has ever given one back. */
const TROPHIES = {
  "The Pewter Tankard"(c) { c.fillStyle = "#aab2b5"; c.beginPath(); c.moveTo(-17, -46); c.lineTo(17, -46); c.lineTo(21, 0); c.lineTo(-21, 0); c.closePath(); c.fill(); c.stroke(); c.lineWidth = 5; c.beginPath(); c.arc(21, -24, 11, -1.3, 1.5); c.stroke(); c.lineWidth = 1.6; c.beginPath(); c.moveTo(-18, -36); c.lineTo(18, -36); c.moveTo(-20, -8); c.lineTo(20, -8); c.stroke(); c.fillStyle = "#fffaf0"; for (const x of [-11, 0, 11]) { c.beginPath(); c.arc(x, -48, 8, 0, 7); c.fill(); c.stroke(); } },
  "The Golden Duck"(c) { c.fillStyle = "#e6b93c"; c.beginPath(); c.moveTo(-28, -26); c.quadraticCurveTo(-26, -2, 0, -2); c.quadraticCurveTo(24, -2, 22, -22); c.quadraticCurveTo(10, -28, 0, -22); c.quadraticCurveTo(-14, -16, -28, -26); c.fill(); c.stroke(); c.beginPath(); c.arc(14, -34, 11, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#c4702a"; c.beginPath(); c.moveTo(24, -36); c.lineTo(36, -31); c.lineTo(24, -28); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(17, -37, 1.8, 0, 7); c.fill(); c.beginPath(); c.moveTo(-12, -15); c.quadraticCurveTo(0, -5, 11, -15); c.stroke(); },
  "The Muddy Boot"(c) { c.fillStyle = "#4d7a52"; c.beginPath(); c.moveTo(-15, -52); c.lineTo(7, -52); c.lineTo(8, -20); c.quadraticCurveTo(28, -18, 28, -4); c.lineTo(28, 0); c.lineTo(-15, 0); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#6b4528"; c.beginPath(); c.moveTo(-17, 0); c.lineTo(-16, -12); c.quadraticCurveTo(-6, -6, 0, -13); c.quadraticCurveTo(12, -4, 22, -12); c.quadraticCurveTo(31, -8, 31, 0); c.closePath(); c.fill(); c.stroke(); },
  "The Hassock"(c) { c.fillStyle = "#8e3b46"; c.beginPath(); c.roundRect(-30, -26, 60, 26, 8); c.fill(); c.stroke(); c.strokeStyle = "#e6c98d"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(0, -22); c.lineTo(0, -5); c.moveTo(-6, -16); c.lineTo(6, -16); c.stroke(); c.lineWidth = 1.4; for (const x of [-19, 19]) c.strokeRect(x - 5, -18, 10, 10); },
  "The Bent Twig"(c) { c.lineWidth = 7; c.beginPath(); c.moveTo(-22, -2); c.quadraticCurveTo(-8, -20, -6, -30); c.lineTo(16, -52); c.moveTo(-6, -30); c.lineTo(-20, -46); c.stroke(); c.strokeStyle = "#8a5a35"; c.lineWidth = 3.6; c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.6; c.fillStyle = "#6d9b4a"; for (const [x, y, a] of [[20, -53, .6], [-24, -48, 2.4], [7, -36, 1]]) { c.beginPath(); c.ellipse(x, y, 7, 4, a, 0, 7); c.fill(); c.stroke(); } },
  "The String Bag"(c) { c.beginPath(); c.arc(0, -44, 12, Math.PI, 0); c.stroke(); c.fillStyle = "#e6d9b8"; c.beginPath(); c.moveTo(-14, -44); c.quadraticCurveTo(-34, -2, 0, 0); c.quadraticCurveTo(34, -2, 14, -44); c.closePath(); c.fill(); c.save(); c.clip(); c.fillStyle = "#c4553f"; c.beginPath(); c.arc(-9, -12, 10, 0, 7); c.fill(); c.fillStyle = "#e0ae4d"; c.beginPath(); c.arc(11, -14, 11, 0, 7); c.fill(); c.lineWidth = 1.1; c.beginPath(); for (let i = -60; i < 60; i += 8) { c.moveTo(i, -50); c.lineTo(i + 40, 2); c.moveTo(i, -50); c.lineTo(i - 40, 2); } c.stroke(); c.restore(); c.beginPath(); c.moveTo(-14, -44); c.quadraticCurveTo(-34, -2, 0, 0); c.quadraticCurveTo(34, -2, 14, -44); c.closePath(); c.stroke(); },
  "The Leaning Elbow"(c) { c.lineWidth = 13; c.beginPath(); c.moveTo(-26, -40); c.lineTo(-6, -9); c.lineTo(16, -36); c.stroke(); c.strokeStyle = "#3d6690"; c.lineWidth = 9; c.stroke(); c.strokeStyle = INK; c.lineWidth = 2; c.fillStyle = "#e8bd95"; c.beginPath(); c.arc(19, -41, 7, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#b7b2a4"; c.fillRect(-30, -5, 60, 5); c.strokeRect(-30, -5, 60, 5); },
  "The Quiet Word"(c) { c.fillStyle = "#a9aca2"; c.beginPath(); c.moveTo(-19, 0); c.lineTo(-19, -34); c.quadraticCurveTo(0, -56, 19, -34); c.lineTo(19, 0); c.closePath(); c.fill(); c.stroke(); c.fillStyle = INK; c.font = "italic 15px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("Shh", 0, -20); },
};
/* The prize, and who's got it, on a shelf in the hall. */
function prizeGiven(p, name) {
  const pic = el("canvas", { width: 340, height: 170, "aria-hidden": "true" }), c = pic.getContext("2d"), f = figures.get(p.id); c.scale(2, 2); c.fillStyle = "#d9c9a0"; c.fillRect(0, 0, 170, 85); c.fillStyle = "#8a5a35"; c.fillRect(0, 72, 170, 13); c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(0, 72); c.lineTo(170, 72); c.stroke();
  if (TROPHIES[p.prize]) { c.save(); c.translate(48, 71); TROPHIES[p.prize](c); c.restore(); } if (f) { c.save(); c.beginPath(); c.rect(80, 0, 90, 71); c.clip(); const mine = state.you; state.you = null; try { bustOf(c, { ...f, moving: false }, 122, 54, 5.6); } finally { state.you = mine; } c.restore(); }
  return el("div", { className: "prizegiven" }, pic, el("b", {}, p.prize), el("p", {}, name, `, ${p.text}`));
}
/* The three who've been in the news the most, standing on something. */
function onTheBoxes(talked) {
  const pic = el("canvas", { width: 1040, height: 400, className: "bench", "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.lineJoin = "round"; c.fillStyle = "#c4dfea"; c.fillRect(0, 0, 520, 200); c.fillStyle = "#a9c684"; c.beginPath(); c.moveTo(0, 122); c.quadraticCurveTo(150, 84, 300, 116); c.quadraticCurveTo(420, 92, 520, 114); c.lineTo(520, 200); c.lineTo(0, 200); c.fill(); c.fillStyle = "#8fb05f"; c.fillRect(0, 168, 520, 32);
  const mine = state.you; state.you = null; try { talked.forEach((p, i) => { const x = [260, 134, 386][i], high = [72, 54, 40][i], f = figures.get(p.id); c.fillStyle = "#b9803f"; c.strokeStyle = INK; c.lineWidth = 2.4; c.fillRect(x - 58, 184 - high, 116, high); c.strokeRect(x - 58, 184 - high, 116, high); c.fillStyle = "#fffaf0"; c.font = "27px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(String(i + 1), x, 184 - high / 2 + 9); if (f) { c.save(); c.translate(x, 184 - high); figureOn(c, { ...f, x: 0, y: 0, moving: false, activity: "", inside: "" }, 4.4); c.restore(); } }); } finally { state.you = mine; }
  return pic;
}
/* Two people's names, with their faces, if they're still here. */
const pairOf = (text) => { const who = text.split(" and ").map(name => [...figures.values()].find(f => f.full === name)).filter(Boolean); return who.length === 2 ? el("div", { className: "lifewith" }, who.map(f => faceButton({ id: f.id, name: f.full }))) : null; };

async function drawAnnual(year) {
  const shelf = await get("annual"), latest = shelf.old[0], fresh = year === undefined && latest && state.month === 1;
  const r = fresh ? latest : shelf.old.find(o => o.year === year) || shelf.now, sofar = r === shelf.now; tab = "annual"; chosen = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const cap = (t) => t[0].toUpperCase() + t.slice(1), person = (p) => names.has(p.id) ? link(p) : p.name, days = (n) => `${n} day${n === 1 ? "" : "s"}`;
  const others = [shelf.now, ...shelf.old].filter(o => o !== r);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, sofar ? `${r.year} so far` : `Review of the Year ${r.year}`),
    el("p", { className: "quiet" }, r.days ? `${world.names.village}, from ${r.since} to ${r.until}. Every figure has been counted, by somebody who was not asked to.` : "The year has only just started. Give it a chance."),
    r.rows && r.rows.length ? [yearScarf({ year: r.year, rows: r.rows.map(([n, t]) => ({ n, t })) }), el("button", { className: "action plain gap", onclick: () => drawBlanket(r.year).catch(() => {}) }, "See it as a blanket")] : null,
    el("div", { className: "figures" }, r.figures.map(f => el("div", {}, el("b", {}, f.n), el("span", {}, f.what)))),
    r.tale ? [el("h3", {}, "Tallest story"), el("p", {}, `People were saying that ${r.tale.told}.`), el("p", { className: "quiet" }, `What happened was that ${r.tale.truth}.`)] : null,
    r.prizes.length ? [el("h3", {}, "The prizes"), el("div", { className: "prizes" }, r.prizes.map(p => prizeGiven(p, person(p))))] : null,
    r.talked.length ? [el("h3", {}, "Most talked about"), onTheBoxes(r.talked), r.talked.map(p => el("div", { className: "weighin" }, el("span", {}, person(p)), el("b", {}, `in the news ${p.n} time${p.n === 1 ? "" : "s"}`)))] : null,
    r.friends || r.feud ? [el("h3", {}, "Getting on, and not"), r.friends ? el("p", {}, `The friendship of the year is ${r.friends.names}${r.friends.cause ? `, going back to ${r.friends.cause}` : ""}.`) : null, r.friends ? pairOf(r.friends.names) : null,
      r.feud ? el("p", {}, `The feud of the year is ${r.feud.names}${r.feud.cause ? `, over ${r.feud.cause}` : ""}.`) : null, r.feud ? pairOf(r.feud.names) : null] : null,
    r.honours.length ? [el("h3", {}, "Honours"), r.honours.map(h => el("p", {}, h))] : null,
    r.hot ? [el("h3", {}, "The weather"), el("p", {}, `The warmest day was ${r.hot[1]}, at ${r.hot[0]}\u00b0. The coldest was ${r.cold[1]}, at ${r.cold[0]}\u00b0. It rained on ${days(r.wet)}${r.snow ? ` and snowed on ${days(r.snow)}` : ""}. ${cap("nobody was surprised.")}`)] : null,
    others.length ? [el("h3", {}, "Other years"), el("div", { className: "also" }, others.map(o => el("button", { className: "link", onclick: () => drawAnnual(o.year).catch(() => {}) }, o === shelf.now ? `${o.year} so far` : String(o.year))))] : null);
}
