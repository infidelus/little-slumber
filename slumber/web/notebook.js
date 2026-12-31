/* Your nature notebook: what you've found, what's about now, and when to look for the rest. The facts are in slumber/wildlife.py. */
"use strict";

let pointedAt = null;          // something on the map with a ring round it, so that you can see it
/* Put it in the middle of the map, and draw round it for a bit. The map jumps there, and doesn't swoop. */
function pointOut(w) {
  followed = null; view.zoom = Math.max(view.zoom, 2.2); middleOf(w); pointedAt = { id: w.id, until: performance.now() + 15000 };
}
function middleOf(w) { const r = canvas.getBoundingClientRect(); view.x = w.x - r.width / 2 / view.zoom; view.y = w.y - (FLYING[w.kind] || 6) - r.height / 2 / view.zoom; clampView(); }
function ringRound(c, time) {
  const w = pointedAt && creatures.get(pointedAt.id); if (!w || time > pointedAt.until) { pointedAt = null; return; }
  // If it has wandered off the edge, the map goes and finds it again, unless you have moved the map yourself.
  const b = canvas.getBoundingClientRect(), x = (w.x - view.x) * view.zoom, y = (w.y - (FLYING[w.kind] || 6) - view.y) * view.zoom, off = x < 30 || y < 30 || x > b.width - 30 || y > b.height - 80 || x < 280 && y < 160; if (off && pointedAt.x === view.x && pointedAt.y === view.y) middleOf(w); if (!off || pointedAt.x === undefined) Object.assign(pointedAt, { x: view.x, y: view.y });
  const r = 17 + (calm ? 0 : Math.sin(time / 260) * 2); c.save(); c.translate(w.x, w.y - (FLYING[w.kind] || 6)); for (const [k, wide] of [["#26302e", 3.4], ["#ffe08a", 1.8]]) { c.strokeStyle = k; c.lineWidth = wide; c.beginPath(); c.arc(0, 0, r, 0, 7); c.stroke(); } c.restore();
}
/* A creature on a card, or only the shape of one, if you haven't met. */
function creatureCard(kind, found) {
  const art = el("canvas", { width: 128, height: 112, "aria-hidden": "true" }), c = art.getContext("2d"), k = { geese: .9, stag: 1.7, deer: 2, heron: 2.6, fox: 2.6, owl: 2.8 }[kind] || 4;
  c.translate(64, { geese: 56, swallow: 56, bat: 56, owl: 62, butterfly: 56 }[kind] || 92); c.scale(k, k); c.lineCap = "round"; if (kind === "geese") c.translate(26, 0); CREATURE_ART[kind](c, kind === "butterfly" ? 160 : 60, 0);
  if (!found) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = "source-in"; c.fillStyle = "#182e2a"; c.fillRect(0, 0, 128, 112); } return art;
}

async function drawNotebook(latest) {
  const d = await get("notebook"), pages = d.pages, n = pages.filter(p => p.found).length, entering = tab !== "notebook"; tab = "notebook"; chosen = null; if (entering || latest) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const about = el("div", { className: "aboutnow" }), known = Object.fromEntries(pages.map(p => [p.kind, p])), MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], bare = (p) => p.name.replace(/^(a|the) /, "") || "?";
  // Whatever's out on the map at this moment. Nobody's going to mention the stag.
  let was = null; const look = () => {
    const kinds = [...new Set([...creatures.values()].map(w => w.kind))].filter(k => known[k]), key = kinds.join(); if (key === was) return; was = key; const held = about.contains(document.activeElement) ? document.activeElement.dataset.kind : null, shown = kinds.filter(k => k !== "stag").sort((a, b) => known[a].found - known[b].found);
    about.replaceChildren(...(shown.length ? shown.map(k => { const p = known[k], many = [...creatures.values()].filter(w => w.kind === k).length; return el("div", { className: `page${p.found ? "" : " missing"}` }, creatureCard(k, p.found), el("div", {}, el("p", {}, el("b", {}, cap1(p.name)), many > 1 && k !== "geese" ? ", and not on its own" : "", p.found ? "." : ", and you haven’t got one."), el("button", { className: `action small${p.found ? " plain" : ""}`, "data-kind": k, "aria-label": `Show me ${p.name} on the map`, onclick: () => { const w = [...creatures.values()].find(w => w.kind === k); if (w) { pointOut(w); if (sound.on && sound.audio) sound.clack(); if (!p.found) hint.hidden = false; } else look(); } }, "Show me"))); }) : [el("p", { className: "quiet" }, "Nothing’s stirring, or else it’s seen you first. They come and go every hour.")]), ...(kinds.includes("stag") ? [el("p", {}, "There’s nothing in the wood. You needn’t go and look.")] : []));
    if (held) { const b = about.querySelector(`[data-kind="${held}"]`); if (b) b.focus({ preventScroll: true }); }
  }, hint = el("p", { className: "quiet", role: "status", hidden: true }, "It’s got a ring round it, on the map. Click on it, and it’s in the book."); look();
  (async () => { while (tab === "notebook") { await new Promise(r => setTimeout(r, 2000)); if (tab !== "notebook" || !about.isConnected) return; look(); } })();
  const year = (p) => p.months ? el("div", { className: "months", role: "img", "aria-label": p.months.length === 12 ? "All year round" : `Only in ${p.months.map(m => MONTHS[m - 1]).join(", ")}` }, MONTHS.map((m, i) => el("span", { className: `${p.months.includes(i + 1) ? "on" : ""}${i + 1 === d.month ? " now" : ""}` }, m[0]))) : null;
  const rank = (p) => p.kind === latest ? -1 : p.found ? 9 : p.due === "now" ? 0 : p.due === "month" ? 1 : p.kind === "stag" ? 8 : 2, WHEN = { day: "by day", dusk: "at dawn or dusk", night: "after dark" };
  const chance = (p) => p.found || !p.when_to_look ? null : el("p", { className: "chance" }, p.due === "now" ? "This would be a good time to look." : p.due === "month" ? `You could see one this month, ${WHEN[p.when_to_look]}.` : `Not until ${MONTHS[p.next - 1]}.`);
  const seen = (p) => p.last ? el("p", { className: "quiet" }, link(p.last), ` saw one ${/day$/.test(p.last.when) ? "" : "on "}${p.last.when}.`) : null;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Your nature notebook"),
    el("p", {}, n === pages.length ? "You’ve found every one of them, including the one that isn’t there." : `You’ve found ${NUMBERED[n] === "no" ? "none" : NUMBERED[n] || n} of the ${pages.length}. `, n === pages.length ? null : el("b", {}, "When you see something on the map, click on it, and it goes in the book."), n < 12 ? " There’s a gold star for twelve." : ""),
    el("h3", { className: "gap" }, "About at the moment"), about, hint,
    el("p", { className: "gap" }, el("button", { className: "action plain", onclick: () => drawFootprints().catch(() => {}) }, "Look for footprints")),
    d.keenest ? el("p", { className: "quiet gap" }, "The sharpest eyes in the village this week are ", link(d.keenest), "’s.") : null,
    el("h3", { className: "gap" }, "The book"), [...pages].sort((a, b) => rank(a) - rank(b)).map(p => el("div", { className: `page${p.found ? "" : " missing"}` }, creatureCard(p.kind, p.found), el("div", {}, el("b", {}, cap1(bare(p))), p.when ? el("span", { className: "quiet" }, `, ${p.when}`) : null, el("p", {}, p.text), year(p), chance(p), seen(p), d.prints[p.kind] && p.found ? el("div", { className: "leftbehind" }, printCard(d.prints[p.kind], 26), el("span", { className: "quiet" }, "What it leaves behind")) : null))));
}
