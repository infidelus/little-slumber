/* The stories of people's lives, and how each of them tells it. slumber/lives.py knows what happened. */
"use strict";

const livesTold = new Set();                    // the ones that you've asked somebody else about
/* All of the people that they've been so far, going along a path from a long time ago to now. */
function allTheirSelves(p) {
  const pic = el("canvas", { width: 1488, height: 540, className: "selves", role: "img" }), c = pic.getContext("2d"), W = 744, H = 270; c.scale(2, 2); c.lineJoin = c.lineCap = "round";
  const n = Number(p.id.slice(1)), looks = figures.get(p.id) || faceOf(n), last = p.age, ages = [1, 6, 12, 19, 32, 48, 63].filter(a => a < last - 2).concat(last), gap = W / ages.length, sky = c.createLinearGradient(0, 0, W, 0);
  sky.addColorStop(0, "#d9cba8"); sky.addColorStop(1, "#a9d0dc"); c.fillStyle = sky; c.fillRect(0, 0, W, H); c.fillStyle = "#94b483"; c.beginPath(); c.moveTo(0, 128); c.bezierCurveTo(W * .25, 84, W * .4, 134, W * .6, 104); c.bezierCurveTo(W * .75, 82, W * .9, 122, W, 102); c.lineTo(W, H); c.lineTo(0, H); c.fill();
  c.fillStyle = "#7fa35c"; c.fillRect(0, 164, W, H); c.fillStyle = "#dcc595"; c.beginPath(); c.moveTo(0, 196); c.bezierCurveTo(W * .3, 186, W * .6, 204, W, 192); c.lineTo(W, 220); c.bezierCurveTo(W * .6, 232, W * .3, 212, 0, 224); c.fill();
  const coats = Object.keys(world.coats).filter(k => k !== p.coat), bought = (p.events.find(e => e.text.includes(`the ${p.coat} coat`)) || { year: 0 }).year, mine = state.you; state.you = null;
  try {
    ages.forEach((age, i) => {
      const x = gap * (i + .5), now = age === last, coat = now || p.born + age >= bought ? p.coat : coats[Math.floor(scatter(n + age, 11) * coats.length)], hat = now || age > 40 ? p.hat : ["no hat at all", "a bobble hat", "no hat at all", "a flat cap"][Math.floor(scatter(n + age, 17) * 4)];
      c.save(); c.translate(x, 206); figureOn(c, { ...looks, id: p.id, coat, hat, age, height: p.height, x: 0, y: 0, moving: false, activity: "", inside: "" }, 5.6); c.restore();
      c.fillStyle = "#2b2f26"; c.font = `${now ? 32 : 28}px Fell, Georgia, serif`; c.textAlign = "center"; c.fillText(String(p.born + age > p.year ? p.year : now ? (p.alive ? p.year : p.born + age) : p.born + age), x, 256);
    });
  } finally { state.you = mine; }
  pic.setAttribute("aria-label", `${p.name} at ${allOf(ages.map(String))}`); return pic;
}
/* Something that happened to two of them, which they don't agree about. */
function twoSides(p, s) {
  const key = `${s.title} ${p.id} ${s.them.id}`, side = (q, words, cls = "") => el("div", { className: "tells " + cls }, el("button", { className: "tellsface", "aria-label": `${q.name}’s life`, onclick: () => { if (q.id !== p.id) drawLives(q.id).catch(() => {}); }, disabled: q.id === p.id }, smallFace(q)), el("p", {}, el("b", {}, q.name.split(" ")[0]), `: “${words}”`));
  const third = el("div", { className: "thirdside", "aria-live": "polite" }), show = () => third.replaceChildren(side(s.saw, s.saw.text, "saw"));
  if (s.saw && livesTold.has(key)) show(); else if (s.saw) third.append(el("button", { className: "action plain small", onclick: () => { livesTold.add(key); show(); } }, "Ask somebody who was there"));
  return el("div", { className: "twosides" }, el("h3", {}, s.title), side(p, s.mine), side(s.them, s.theirs), third);
}
const lifeOf = (p, close) => el("ol", { className: "life" }, p.events.map(e => el("li", { className: e.real ? "real" : "" }, el("div", { className: "lifeyear" }, el("b", {}, String(e.year)), el("small", {}, e.day || (e.age ? `aged ${e.age}` : ""))), e.story ? twoSides(p, e.story) : el("div", {}, el("p", {}, e.text), e.who.length ? el("div", { className: "lifewith" }, e.who.map(q => faceButton(q))) : null))),
  el("li", { className: "tocome" }, el("div", { className: "lifeyear" }, el("b", {}, p.alive ? "…" : "")), el("p", {}, p.end)));

async function drawLives(who = "", said = "") {
  const d = await get("lives" + (who ? "?id=" + who : "")); const entering = tab !== "lives" || who !== livesAt; livesAt = who; tab = "lives"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  if (d.one) {
    const p = d.one, first = p.first;
    return fill(el("button", { className: "link", onclick: () => drawLives().catch(() => {}) }, "Everybody’s lives"), el("h2", { className: "gap" }, `The life of ${p.name}`), el("p", { className: "quiet" }, p.alive ? `${p.born} to now, and still going.` : `Born in ${p.born}.`), allTheirSelves(p), lifeOf(p),
      el("div", { className: "row gap" }, el("button", { className: "action", onclick: () => showPerson(p.id) }, `See ${first} now`), el("button", { className: "action plain", onclick: () => printLife(p) }, "Print it")));
  }
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The story of their life"), el("p", { className: "quiet" }, "Everybody here has got one. Some of it happened to two people at once, and they don’t agree about it. The oldest are first."),
    el("div", { className: "everylife" }, d.people.map(p => el("button", { onclick: () => drawLives(p.id).catch(() => {}) }, smallFace(p), el("span", {}, el("b", {}, p.name), el("small", {}, p.told.join(". ") + ".")), el("i", {}, String(p.age))))));
}
let livesAt = "";
/* On paper, everybody has already been asked. */
function printLife(p) {
  const before = document.activeElement, close = () => { reader.remove(); document.removeEventListener("keydown", key); if (before && before.isConnected) before.focus(); }, key = (e) => { if (e.key === "Escape") close(); }, print = el("button", { className: "action", onclick: () => window.print() }, "Print it");
  const said = (q, words) => el("p", {}, el("b", {}, q.name.split(" ")[0]), `: “${words}”`), page = el("article", { className: "lifesheet" }, el("h1", {}, `The life of ${p.name}`), allTheirSelves(p), el("dl", {}, p.events.map(e => [el("dt", {}, String(e.year)), el("dd", {}, e.story ? [el("h3", {}, e.story.title), said(p, e.story.mine), said(e.story.them, e.story.theirs), e.story.saw ? said(e.story.saw, e.story.saw.text) : null].filter(Boolean) : el("p", {}, e.text))]).flat()), el("p", { className: "theend" }, p.end));
  const reader = el("div", { id: "reader", role: "dialog", "aria-modal": "true", "aria-label": `The life of ${p.name}` }, el("div", { className: "row tools" }, print, el("button", { className: "action plain", onclick: close }, "Put it away")), page); document.body.append(reader); document.addEventListener("keydown", key); print.focus();
}
