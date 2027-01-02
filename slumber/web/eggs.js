/* The Easter egg hunt. Twelve eggs, each with only its top showing. */
"use strict";

/* An egg, with its lowest point at 0, 0 and one unit tall. There are twelve designs. */
function paintEgg(c, style, tall) {
  const w = .39, base = ["#7fb8d6", "#f2c14e", "#e58aa0", "#9cc67a", "#f4f0e2", "#b79bd0", "#f0a35e", "#6fb5a6", "#f4f0e2", "#d9635a", "#5f7fb8", "#f6dfe4"][style], ink = ["#fff", "#c4453a", "#fff", "#f7f3e6", "#3d6690", "#f6d63a", "#7a3f2a", "#fff", "#c4453a", "#f7e6b0", "#f6d63a", "#79446b"][style];
  const shell = () => { c.beginPath(); c.moveTo(0, -1); c.bezierCurveTo(w * .8, -1, w * 1.25, -.02, 0, 0); c.bezierCurveTo(-w * 1.25, -.02, -w * .8, -1, 0, -1); c.closePath(); };
  c.save(); c.scale(tall, tall); c.lineJoin = c.lineCap = "round"; c.fillStyle = base; shell(); c.fill(); c.save(); c.clip(); c.strokeStyle = c.fillStyle = ink; c.lineWidth = .065; c.beginPath();
  const kind = style % 6;
  if (kind === 0) { for (const y of [-.76, -.5, -.24]) { c.moveTo(-.5, y); c.lineTo(.5, y); } c.stroke(); }
  if (kind === 1) { for (let i = 0; i < 14; i++) { const x = -.36 + (i % 4) * .22 + (Math.floor(i / 4) % 2) * .11, y = -.84 + Math.floor(i / 4) * .21; c.moveTo(x, y); c.arc(x, y, .055, 0, 7); } c.fill(); }
  if (kind === 2) { for (const y of [-.7, -.36]) for (let i = 0; i <= 8; i++) { const x = -.48 + i * .12, b = y + (i % 2) * .13; i ? c.lineTo(x, b) : c.moveTo(x, b); } c.stroke(); }
  if (kind === 3) for (const [x, y] of [[0, -.52], [-.24, -.24], [.23, -.2], [-.17, -.8], [.2, -.8]]) { for (let i = 0; i < 5; i++) { c.beginPath(); c.arc(x + Math.cos(i * 1.257) * .075, y + Math.sin(i * 1.257) * .075, .05, 0, 7); c.fill(); } c.fillStyle = "#f2a33a"; c.beginPath(); c.arc(x, y, .04, 0, 7); c.fill(); c.fillStyle = ink; }
  if (kind === 4) { c.fillStyle = "#33302c"; for (const x of [-.12, .12]) { c.beginPath(); c.arc(x, -.6, .035, 0, 7); c.fill(); } c.lineWidth = .045; c.beginPath(); c.arc(0, -.47, .13, .35, 2.8); c.stroke(); c.fillStyle = ink; c.fillRect(-.5, -.3, 1, .1); c.beginPath(); c.moveTo(0, -.25); c.lineTo(-.16, -.35); c.lineTo(-.16, -.14); c.lineTo(.16, -.35); c.lineTo(.16, -.14); c.fill(); }
  if (kind === 5) { for (let i = -4; i < 6; i++) { c.moveTo(i * .16 - .5, -1); c.lineTo(i * .16 + .5, 0); c.moveTo(i * .16 + .5, -1); c.lineTo(i * .16 - .5, 0); } c.lineWidth = .04; c.stroke(); }
  c.restore(); c.strokeStyle = INK; c.lineWidth = Math.min(.07, 1.1 / tall); shell(); c.stroke(); c.fillStyle = "#ffffff88"; c.beginPath(); c.ellipse(-.13, -.7, .05, .11, .3, 0, 7); c.fill(); c.restore();
}

/* An egg for the page, or only the place where one ought to be. */
function eggPic(style, name = "") { const pic = el("canvas", { width: 108, height: 132, className: name, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.translate(27, 62); if (style >= 0) { paintEgg(c, style, 58); return pic; } c.strokeStyle = name ? "#9db5a6" : "#6d5f48"; c.lineWidth = 2; c.setLineDash([5, 5]); c.beginPath(); c.moveTo(0, -56); c.bezierCurveTo(18, -56, 28, -1, 0, -1); c.bezierCurveTo(-28, -1, -18, -56, 0, -56); c.stroke(); c.setLineDash([]); c.fillStyle = c.strokeStyle; c.font = "26px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("?", 0, -17); return pic; }

/* On the map, tucked down into a tuft of grass. */
function hiddenEggs(c) {
  for (const [, x, y, style] of state.eggs) {
    c.save(); c.translate(x * CELL, y * CELL); c.save(); c.beginPath(); c.rect(-8, -14, 16, 11.4); c.clip(); c.rotate((style % 3 - 1) * .3); paintEgg(c, style, 10); c.restore();
    c.strokeStyle = state.snow > 1 ? "#dfe7ea" : "#4d7a35"; c.lineWidth = 1.2; c.lineCap = "round"; c.beginPath(); for (let i = -3; i <= 3; i++) { c.moveTo(i * 1.7, 0); c.lineTo(i * 2 + (i % 2) * .8, -4 - scatter(style, i + 5) * 2.4); } c.stroke(); c.restore();
  }
}
const eggUnder = (x, y) => state.eggs.find(([, a, b]) => Math.hypot(a * CELL - x, b * CELL - 4 - y) < 8);

async function pickUpEgg([n]) {
  const r = await post("eggs", { n }).catch(() => null), note = $("#spotted"); if (!r) return;
  state.eggs = state.eggs.filter(e => e[0] !== n); sound.plop();
  note.textContent = r.ok ? `An egg! ${r.note} ${r.left ? `${r.left} still to find.` : "And that is all of them!"}` : r.said; note.onclick = () => { note.hidden = true; drawEggs().catch(() => {}); };
  note.hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => note.hidden = true, 8000); if (tab === "eggs" && !chosen) drawEggs().catch(() => {});
}

async function drawEggs() {
  const d = await get("eggs"), entering = tab !== "eggs"; tab = "eggs"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "The Easter egg hunt");
  if (!d.on) return fill(back, title, el("p", {}, d.soon ? "The eggs are being hidden now. Please look the other way until seven." : "There are no eggs about. They are hidden early on Easter Sunday."));
  const mine = d.eggs.filter(e => e.found === "you").length, all = d.eggs.length;
  fill(back, title, el("p", {}, "Twelve eggs were hidden about the village", d.by ? [" by ", link(d.by), ", who has left a clue to each."] : ".", " Look for them on the map, and click on any that you see. Zooming in helps. Or go and look for them on foot."), d.left ? el("div", { className: "row" }, el("button", { className: "action plain", onclick: () => goDownThere() }, "Go and look on foot")) : null,
    el("p", { className: "quiet" }, d.left ? `${d.before ? "The children start at two o'clock, and they are quick. " : ""}You have ${mine || "none"}, and there ${d.left === 1 ? "is one" : `are ${d.left}`} still out there.` : mine === all ? "You found every one of them." : `All found. You had ${mine} of them.`),
    el("div", { className: "eggbox", role: "img", "aria-label": `An egg box for ${all}, with ${all - d.left || "none"} in it` }, [...d.eggs.filter(e => e.found), ...d.eggs.filter(e => !e.found)].map(e => el("div", {}, eggPic(e.found ? e.style : -1)))),
    d.left ? el("h3", { className: "gap" }, "The clues") : null, d.eggs.filter(e => !e.found).map(e => el("div", { className: "catch" }, eggPic(-1, "eggclue"), el("div", {}, `\u201c${e.clue}\u201d`))),
    d.left < all ? el("h3", { className: "gap" }, "Found") : null,
    d.eggs.filter(e => e.found).map(e => { return el("div", { className: "catch" }, eggPic(e.style, "egg"), el("div", {}, e.note, el("div", { className: "quiet" }, "Found by ", e.found === "you" ? "you" : link(e.found), "."))); }));
}
