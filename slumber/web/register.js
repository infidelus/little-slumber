/* The parish register: what has happened, in a ledger, and then who lives where, house by house. */
"use strict";

/* Which part of the register each sort of line belongs to. Anything not mentioned is a high day. */
const CHAPTERS = [["all", "Everything"], ["comings", "Comings and goings"], ["weddings", "Weddings and babies"], ["farewells", "Farewells"], ["days", "High days"]];
const CHAPTER_OF = { arrival: "comings", departure: "comings", stranger: "comings", village: "comings", romance: "weddings", birth: "weddings", farewell: "farewells" };
const registerAt = { view: "ledger", chapter: "all", who: "" };

/* A small drawing in the margin, so that the page can be read from across the room. */
function marginMark(chapter) {
  const s = el("canvas", { width: 44, height: 44, "aria-hidden": "true" }), c = s.getContext("2d"); c.scale(2, 2); c.strokeStyle = INK; c.lineWidth = 1.2; c.lineJoin = c.lineCap = "round";
  const path = (colour, draw) => { c.beginPath(); draw(); if (colour) { c.fillStyle = colour; c.fill(); } c.stroke(); };
  if (chapter === "comings") { path("#a9703f", () => c.roundRect(3, 8, 16, 10, 1.5)); path(null, () => { c.moveTo(8, 8); c.lineTo(8, 5); c.lineTo(14, 5); c.lineTo(14, 8); }); path(null, () => { c.moveTo(7, 8); c.lineTo(7, 18); c.moveTo(15, 8); c.lineTo(15, 18); }); }
  else if (chapter === "weddings") { path(null, () => c.arc(8, 13, 5, 0, 7)); path(null, () => c.arc(14, 13, 5, 0, 7)); path("#e8f1f2", () => { c.moveTo(14, 8); c.lineTo(11.5, 5); c.lineTo(13, 3); c.lineTo(15, 3); c.lineTo(16.5, 5); c.closePath(); }); }
  else if (chapter === "farewells") { path(null, () => { c.moveTo(11, 20); c.quadraticCurveTo(12, 14, 11, 9); c.moveTo(11.4, 15); c.lineTo(16, 13); }); for (const a of [-1.1, -.55, 0, .55, 1.1]) { c.save(); c.translate(11, 8); c.rotate(a); path("#fffdf4", () => c.ellipse(0, -3.4, 1.7, 3.2, 0, 0, 7)); c.restore(); } path("#e0ae4d", () => c.arc(11, 8, 2, 0, 7)); }
  else { path(null, () => { c.moveTo(1, 5); c.quadraticCurveTo(11, 10, 21, 5); }); ["#c4553f", "#e0ae4d", "#3d6690"].forEach((k, i) => path(k, () => { const x = 2.5 + i * 6, y = i === 1 ? 7.5 : 6.4; c.moveTo(x, y); c.lineTo(x + 5, y); c.lineTo(x + 2.5, y + 9); c.closePath(); })); }
  return s;
}

/* One cottage, cut out of the map, with everybody who lives in it stood outside. */
function outsideTheHouse(home) {
  const W = 372, H = 190, across = 11.5 * CELL, k = W / across, down = H / k, p = world.places[home.id], pic = el("canvas", { width: W * 2, height: H * 2, className: "housefront", role: "img", "aria-label": `${home.name}${home.people.length ? `, with ${home.people.map(q => q.name).join(", ")} outside` : ", empty"}` }), c = pic.getContext("2d"), scale = painter.sheet.width / (painter.w * CELL);
  // The step outside the front door is three quarters of the way down.
  const doorX = (p.door[0] + .5) * CELL, doorY = (p.door[1] + .5) * CELL, x = Math.max(0, Math.min(painter.w * CELL - across, doorX - across / 2)), y = Math.max(0, Math.min(painter.h * CELL - down, doorY - down * .76));
  c.scale(2, 2); c.imageSmoothingQuality = "high"; c.drawImage(painter.sheet, x * scale, y * scale, across * scale, down * scale, 0, 0, W, H);
  const n = home.people.length, apart = Math.min(38, 300 / Math.max(1, n)), middle = Math.max(20 + apart * (n - 1) / 2, Math.min(W - 20 - apart * (n - 1) / 2, (doorX - x) * k)), foot = Math.min(H - 10, (doorY - y) * k + 14);
  home.people.forEach((q, i) => { c.save(); c.translate(middle + (i - (n - 1) / 2) * apart, foot + (i % 2) * 5); figureOn(c, sitter(q), 1.9); c.restore(); });
  return pic;
}

const wentWhere = (g) => [`In ${g.year} `, g.people.flatMap((q, i) => [i ? (i === g.people.length - 1 ? " and " : ", ") : "", link(q)]), g.moved ? ` went away ${g.moved}` : " died", ". "];

/* The family trees. Everybody stands on their own branch, with their children underneath. */
const NUMBERED = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"];
function onTheBranch(q) {
  const face = el("canvas", { width: 60, height: 84, "aria-hidden": "true" }), c = face.getContext("2d"); c.scale(2, 2); c.translate(15, 37); if (!q.here) c.globalAlpha = .45; figureOn(c, sitter({ ...q, activity: "", inside: "" }), 1.35);
  return el("div", { className: `relation${q.here ? "" : " away"}${q.id === registerAt.who ? " sought" : ""}` }, face, el("div", {}, link(q), q.here ? `, ${q.age}` : "", el("small", {}, q.text)));
}
const branchOf = (b) => el("li", {}, onTheBranch(b.who), b.unions.map(u => [u.who ? el("div", { className: "joined" }, onTheBranch(u.who)) : null, u.children.length ? el("ul", {}, u.children.map(branchOf)) : null]));
/* The same thing as a list, for where they all went. It's still open when you come back to it. */
const treesOpen = new Set();
function listOf(t) { const d = el("details", { className: "oaklist", open: treesOpen.has(t.tree.who.id), ontoggle: () => { treesOpen[d.open ? "add" : "delete"](t.tree.who.id); } }, el("summary", {}, el("span", { className: "trace" }, "Where they all are")), el("ul", { className: "familytree" }, branchOf(t.tree))); return d; }
function familyTrees(head, trees) {
  const holds = (b) => b.who.id === registerAt.who || b.unions.some(u => (u.who && u.who.id === registerAt.who) || u.children.some(holds)), mine = trees.filter(t => registerAt.who && holds(t.tree)), shown = mine.length ? mine : trees, longest = Math.max(0, ...trees.map(t => t.depth));
  fill(head, mine.length ? null : el("p", { className: "quiet" }, trees.length ? `${longest > 2 ? `The longest goes back ${NUMBERED[longest] || longest} generations. ` : ""}The eldest are at the bottom. Anybody with a suitcase has gone away, and anybody with a daisy is in the churchyard.` : "There are no families here at the moment, only people."),
    mine.length ? el("button", { className: "action plain small", onclick: () => { registerAt.who = ""; drawRegister().catch(() => {}); } }, "See all the families") : null,
    shown.map(t => el("section", { className: "family" }, el("h3", {}, `The ${t.name} family`), el("p", { className: "quiet" }, `${t.people} people in ${NUMBERED[t.depth] || t.depth} generations. ${t.here === t.people ? "They are all still here." : t.here === 1 ? "One of them is still here." : `${t.here} are still here.`}`), climbable(t), el("div", { className: "row" }, el("button", { className: "action plain small", onclick: () => printOak(t) }, "A copy to print")), listOf(t))));
  const sought = content.querySelector(".sought"); if (sought) sought.scrollIntoView({ block: "center" });
}

/* Anybody who's named in it, as long as they're still here. */
function namedIn(text) {
  const who = [...figures.values()].filter(f => f.full && text.includes(f.full)).sort((a, b) => text.indexOf(a.full) - text.indexOf(b.full)).slice(0, 2);
  return el("div", { className: "namedin", "aria-hidden": "true" }, who.map(f => { const pic = smallFace(f); pic.onclick = () => showPerson(f.id); return pic; }));
}
async function drawRegister() {
  const houses = registerAt.view === "houses", d = await get(houses ? "households" : registerAt.view === "trees" ? "families" : "register"), entering = tab !== "register"; tab = "register"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const choose = (key, list) => el("div", { className: "row chapters" }, list.map(([value, label]) => el("button", { className: "action plain small", "aria-pressed": String(registerAt[key] === value), onclick: () => { registerAt[key] = value; registerAt.who = ""; drawRegister().catch(() => {}); } }, label)));
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The parish register"), choose("view", [["ledger", "What has happened"], ["houses", "House by house"], ["trees", "Family trees"]])];
  if (registerAt.view === "trees") { await Promise.all(["27px Alegreya", "italic 22px Alegreya", "62px Fell"].map(f => document.fonts.load(f))).catch(() => {}); if (tab !== "register" || registerAt.view !== "trees") return; return familyTrees(head, d); }
  if (houses) return fill(head, el("p", { className: "quiet" }, "Everybody has been asked to stand outside for a moment."),
    d.map(h => el("section", { className: "household" }, el("h3", {}, h.name), outsideTheHouse(h), el("button", { className: "link", onclick: () => { fromModel = false; drawHouse(h.id).catch(() => {}); } }, "Take the front off"),
      h.people.length ? h.people.map(q => el("div", {}, link(q), `, ${q.title}${q.age ? `, ${q.age}` : ""}`)) : el("p", {}, "Empty. There is a card in the shop window about it, which mentions the character and not the damp."),
      h.before.length ? el("p", { className: "quiet" }, h.before.map(wentWhere)) : null)));
  const lines = d.map(l => ({ ...l, chapter: CHAPTER_OF[l.kind] || "days" })), shown = lines.filter(l => registerAt.chapter === "all" || l.chapter === registerAt.chapter); let year = null;
  fill(head, choose("chapter", CHAPTERS),
    shown.length ? el("article", { className: "ledger" }, shown.flatMap(l => [l.year !== year ? el("h3", {}, String(year = l.year)) : null, el("div", { className: "entry" }, marginMark(l.chapter), el("div", {}, el("time", {}, l.date), l.text), namedIn(l.text))])) : el("p", {}, "Nothing has been written under this yet. Give them time."));
}
