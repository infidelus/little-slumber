/* The I-Spy book. While it is open, clicking on the map means "there!". What counts is settled in slumber/spy.py. */
"use strict";

/* The people first, because there is usually one of them in front of everything else. */
function spyAt([x, y]) {
  let best = null, near = 16;
  for (const f of figures.values()) if (!f.inside) { const d = Math.hypot(f.x - x, f.y - 8 - y); if (d < near) { near = d; best = ["person", f.id]; } }
  for (const w of creatures.values()) { const d = Math.hypot(w.x - x, w.y - (FLYING[w.kind] || 6) - y); if (d < near || w.kind === "geese" && d < 50) { near = Math.min(d, near); best = ["creature", w.id]; } }
  if (best) return best; if (trafficUnder(x, y)) return ["wheels", ""];
  if (state.cats.some(([, cx, cy]) => Math.hypot((cx + .5) * CELL - x, (cy + .8) * CELL - 4 - y) < 12)) return ["cat", ""];
  for (const [key, p] of Object.entries(world.places)) if (!p.outdoors && x > p.x * CELL && x < (p.x + p.w) * CELL && y > p.y * CELL - 8 && y < (p.y + p.h) * CELL) return ["place", key];
  return ["", ""];
}
let spyBusy = false;
async function thereItIs(spot) {
  if (spyBusy) return; spyBusy = true; const [what, which] = spyAt(spot), got = await post("spy", { what, which }).catch(() => ({ ok: false, said: "Somebody walked in front. Try again." })); spyBusy = false;
  if (tab !== "spy" || chosen) return; if (got.ok && sound.on && sound.audio) sound.clack(); await drawSpy(got.said, got.ok);
}
const SPYING = {
  wings(c) { c.beginPath(); c.ellipse(22, 25, 11, 9, 0, 0, 7); c.fill(); c.beginPath(); c.arc(32, 17, 6, 0, 7); c.fill(); c.beginPath(); c.moveTo(37, 15); c.lineTo(43, 18); c.lineTo(37, 20); c.moveTo(13, 22); c.lineTo(3, 17); c.lineTo(12, 29); c.fill(); c.fillRect(19, 33, 2, 8); c.fillRect(25, 33, 2, 8); },
  legs(c) { c.beginPath(); c.ellipse(22, 26, 13, 9, 0, 0, 7); c.fill(); c.beginPath(); c.arc(36, 20, 6.5, 0, 7); c.fill(); c.beginPath(); c.ellipse(34, 10, 2.4, 7, -.15, 0, 7); c.ellipse(39, 10, 2.4, 7, .25, 0, 7); c.fill(); c.beginPath(); c.arc(8, 23, 4, 0, 7); c.fill(); for (const x of [12, 17, 27, 32]) c.fillRect(x, 32, 3, 8); },
  cat(c) { c.beginPath(); c.ellipse(24, 31, 9, 11, 0, 0, 7); c.fill(); c.beginPath(); c.arc(24, 16, 7, 0, 7); c.fill(); c.beginPath(); c.moveTo(17, 14); c.lineTo(17, 5); c.lineTo(23, 10); c.moveTo(31, 14); c.lineTo(31, 5); c.lineTo(25, 10); c.fill(); c.lineWidth = 3.4; c.beginPath(); c.moveTo(31, 38); c.quadraticCurveTo(43, 36, 38, 24); c.stroke(); },
  dog(c) { c.beginPath(); c.roundRect(11, 20, 22, 11, 5); c.fill(); c.beginPath(); c.roundRect(28, 11, 14, 10, 4); c.fill(); c.beginPath(); c.ellipse(29, 16, 3, 7, .3, 0, 7); c.fill(); for (const x of [13, 18, 25, 29]) c.fillRect(x, 29, 3, 11); c.lineWidth = 3; c.beginPath(); c.moveTo(12, 23); c.lineTo(5, 13); c.stroke(); },
  wheels(c) { c.beginPath(); c.roundRect(4, 11, 38, 20, 4); c.fill(); c.fillStyle = "#fbf4e0"; for (const x of [8, 17, 26]) c.fillRect(x, 15, 7, 7); c.fillStyle = "#3f6b57"; for (const x of [13, 33]) { c.beginPath(); c.arc(x, 32, 5.5, 0, 7); c.fill(); c.fillStyle = "#fbf4e0"; c.beginPath(); c.arc(x, 32, 2, 0, 7); c.fill(); c.fillStyle = "#3f6b57"; } },
  home(c) { c.beginPath(); c.moveTo(3, 21); c.lineTo(23, 5); c.lineTo(43, 21); c.fill(); c.fillRect(8, 21, 30, 19); c.fillStyle = "#fbf4e0"; c.fillRect(19, 27, 8, 13); },
  child(c) { c.beginPath(); c.arc(23, 17, 6, 0, 7); c.fill(); c.beginPath(); c.moveTo(23, 22); c.lineTo(32, 39); c.lineTo(14, 39); c.fill(); c.lineWidth = 1.6; c.beginPath(); c.moveTo(29, 28); c.lineTo(37, 15); c.stroke(); c.beginPath(); c.arc(38, 9, 5.5, 0, 7); c.fill(); },
  old(c) { c.beginPath(); c.arc(25, 11, 6, 0, 7); c.fill(); c.beginPath(); c.moveTo(22, 17); c.quadraticCurveTo(11, 25, 14, 40); c.lineTo(26, 40); c.lineTo(29, 20); c.fill(); c.lineWidth = 2.6; c.beginPath(); c.moveTo(27, 23); c.lineTo(35, 27); c.moveTo(32, 25); c.quadraticCurveTo(38, 22, 37, 29); c.lineTo(37, 40); c.stroke(); },
  at(c) { c.beginPath(); c.arc(23, 17, 11, 0, 7); c.fill(); c.beginPath(); c.moveTo(13, 22); c.lineTo(23, 41); c.lineTo(33, 22); c.fill(); c.fillStyle = "#fbf4e0"; c.beginPath(); c.arc(23, 17, 4.4, 0, 7); c.fill(); },
  riddle(c) { c.font = "700 40px Fell, Georgia, serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("?", 23, 24); },
};
async function drawSpy(said = "", got = false) {
  const d = await get("spy"), entering = tab !== "spy"; tab = "spy"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const found = d.page.filter(one => one.got).length, all = d.page.length && found === d.page.length;
  const picture = (one) => { const pic = el("canvas", { width: 92, height: 88, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.fillStyle = c.strokeStyle = "#3f6b57"; c.lineCap = c.lineJoin = "round"; if (one.kind === "wearing") { c.translate(23, 40); figureOn(c, sitter({ id: "p0", first: "", coat: one.coat, hat: one.hat, height: "middling", age: 40, activity: "", inside: "" }), 1.7); } else SPYING[one.kind](c); return pic; };
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The I-Spy book"),
    d.page.length ? [all ? el("p", {}, "That is a whole page. There will be another one ", d.days === 1 ? "tomorrow." : `in ${d.days} days.`) : el("p", {}, "Six things, and you can see them all from here, if you wait. ", el("b", {}, "When you see one on the map, click on it."), " While the book is open, clicking on things won’t take you anywhere else."),
      el("p", { className: "answer", role: "status", hidden: !said }, said),
      el("div", { className: "ispy" }, el("div", { className: "ispytitle" }, el("b", {}, `I-Spy in ${world.names.village}`), el("span", {}, `${found} out of ${d.page.length}`)), d.page.map(one => el("div", { className: `spything${one.got ? " spied" : ""}` }, picture(one), el("div", {}, one.text, one.got ? el("i", {}, `Spied: ${one.got}`) : null), el("span", { className: "spyworth", role: "img", "aria-label": `${one.points} points${one.got ? ", and ticked" : ""}` }, one.got ? "✓" : String(one.points))))),
      all ? null : el("p", { className: "quiet" }, `${d.days === 1 ? "This is the last day for this page." : `You have ${d.days} days left for this page.`} More people are about in the daytime. You can drag the map, and make it bigger. If you pause the clock, nobody can get away.`)] : el("p", {}, "The book hasn’t come yet. Try again in a few minutes."),
    d.spied ? el("p", { className: "gap" }, `You have ${d.points} points altogether, for ${d.spied === 1 ? "one thing" : `${d.spied} things`}. ${d.full ? `You have filled in ${d.full === 1 ? "one page" : `${d.full} pages`}. ` : ""}${d.full < d.need ? "Three full pages would get you a gold star." : ""}`) : null);
  if (got && !entering) content.querySelector(".answer").scrollIntoView({ block: "nearest" });
}
