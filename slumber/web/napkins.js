/* The napkins. The first half is the folding, which is the same sums as slumber/napkins.py, and the second half is what it looks like. */
"use strict";

const NAPKIN = { across: 8, red: "#b9402f", cream: "#f4e4bd", hem: ["#8f2d20", "#d6bf88"] };
const napkinAt = { which: "", folds: [], shown: false, hold: null, at: null };
const napPast = (l, k, x, y) => (l === "x" ? x : l === "y" ? y : l === "s" ? x + y : x - y) - 6 * k;
const napOver = (l, k, x, y) => l === "x" ? [12 * k - x, y] : l === "y" ? [x, 12 * k - y] : l === "s" ? [6 * k - y, 6 * k - x] : [y + 6 * k, x - 6 * k];
/* It's a Map from "x,y" to the pile of cloth on that triangle. */
function flatNapkin() { const m = new Map(); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (const [a, b] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) m.set(`${6 * i + 3 + a},${6 * j + 3 + b}`, [0]); return m; }
const napSpots = (m) => [...m].map(([at, pile]) => [...at.split(",").map(Number), pile]);
function foldNapkin(m, [l, k, side]) {
  const stay = new Map(), move = []; for (const [x, y, pile] of napSpots(m)) if (napPast(l, k, x, y) * side > 0) move.push([napOver(l, k, x, y), pile]); else stay.set(`${x},${y}`, pile);
  if (!move.length || !stay.size) return null; for (const [at, pile] of move) stay.set(`${at[0]},${at[1]}`, [...(stay.get(`${at[0]},${at[1]}`) || []), ...pile.map(f => 1 - f).reverse()]); return stay;
}
const napkinNow = (folds) => folds.reduce((m, f) => foldNapkin(m, f) || m, flatNapkin());
/* The three corners of a triangle, in whole squares. */
function napCorners(x, y) { const i = Math.floor(x / 6), j = Math.floor(y / 6), a = x - 6 * i - 3, b = y - 6 * j - 3; return [[i + .5, j + .5], ...(a > 0 ? [[i + 1, j], [i + 1, j + 1]] : a < 0 ? [[i, j + 1], [i, j]] : b > 0 ? [[i + 1, j + 1], [i, j + 1]] : [[i, j], [i + 1, j]])]; }
/* Whether it's the same as the one on the card, whichever way round either of them is. */
function sameNapkin(m, picture) {
  const want = picture.map(String).sort().join(";"); let cells = napSpots(m).map(([x, y, pile]) => [x, y, pile.at(-1)]);
  for (let n = 0; n < 4; n++) { const l = Math.floor(Math.min(...cells.map(c => c[0])) / 6) * 6, t = Math.floor(Math.min(...cells.map(c => c[1])) / 6) * 6; if (cells.map(([x, y, f]) => String([x - l, y - t, f])).sort().join(";") === want) return true; cells = cells.map(([x, y, f]) => [-y, x, f]); }
  return false;
}
/* Cloth, with an edge wherever one piece is higher than the next. */
function paintNapkin(c, m, size, left, top) {
  const spots = napSpots(m), px = ([x, y]) => [left + x * size, top + y * size], trace = (list) => { c.beginPath(); list.forEach((q, i) => c[i ? "lineTo" : "moveTo"](...px(q))); };
  const edges = new Map(); c.lineJoin = c.lineCap = "round";
  for (const [x, y, pile] of spots) { const f = pile.at(-1), three = napCorners(x, y); trace(three); c.closePath(); c.fillStyle = c.strokeStyle = f ? NAPKIN.cream : NAPKIN.red; c.lineWidth = .8; c.fill(); c.stroke();
    for (let i = 0; i < 3; i++) { const e = [three[i], three[(i + 1) % 3]], name = e.map(String).sort().join(" "); (edges.get(name) || edges.set(name, { e, by: [] }).get(name)).by.push([f, pile.length]); } }
  for (const { e, by } of edges.values()) { const outside = by.length < 2; if (!outside && by[0][0] === by[1][0] && by[0][1] === by[1][1]) continue; trace(e); c.strokeStyle = outside || by[0][0] !== by[1][0] ? INK : NAPKIN.hem[by[0][0]]; c.lineWidth = Math.max(1, size * (outside ? .055 : .035)); c.stroke(); }
}
/* A small one, for a card, or for the table when it's done. */
function napkinCard(picture, side = 84) {
  const pic = el("canvas", { width: side * 2, height: side * 2, className: "napcard", "aria-hidden": "true" }), c = pic.getContext("2d"), m = new Map(picture.map(([x, y, f]) => [`${x},${y}`, [f]])); c.scale(2, 2);
  const all = picture.flatMap(([x, y]) => napCorners(x, y)), xs = all.map(q => q[0]), ys = all.map(q => q[1]), w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys), size = side / 4.7;
  paintNapkin(c, m, size, (side - w * size) / 2 - Math.min(...xs) * size, (side - h * size) / 2 - Math.min(...ys) * size); return pic;
}
/* Everywhere that you could take hold of it. */
function napHolds(m) {
  const count = new Map(); for (const [x, y] of napSpots(m)) napCorners(x, y).forEach((q, i) => { const name = String(q); count.set(name, { q, n: (count.get(name)?.n || 0) + 1, middle: !i }); });
  return [...count.values()].filter(o => !o.middle || o.n < 4).map(o => o.q);
}
/* And everywhere that you could put that bit, with the fold that would do it. */
function napLands(m, [px, py]) {
  const found = []; for (const l of "xysd") { const v = napSpots(m).map(([x, y]) => napPast(l, 0, x, y)), low = Math.floor(Math.min(...v) / 6) + 1, high = Math.floor(Math.max(...v) / 6);
    for (let k = low; k <= high; k++) { const side = Math.sign(napPast(l, k, px * 6, py * 6)); if (!side || !foldNapkin(m, [l, k, side])) continue; const [x, y] = napOver(l, k, px * 6, py * 6); found.push({ q: [x / 6, y / 6], fold: [l, k, side] }); } }
  return found;
}

async function drawNapkins(said = "") {
  const d = await get("napkins"), entering = tab !== "napkins"; tab = "napkins"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const own = napkinAt.which === "own"; if (!own && !d.shapes.some(s => s.key === napkinAt.which)) napkinAt.which = (d.shapes.find(s => !s.done) || d.shapes[0]).key; const shape = d.shapes.find(s => s.key === napkinAt.which), done = d.shapes.filter(s => s.done).length;
  let cloth = napkinNow(napkinAt.folds), over = null, busy = false, finished = !own && sameNapkin(cloth, shape.picture); napkinAt.hold = null;
  const side = 372, unit = side / NAPKIN.across, board = el("canvas", { width: side * 2, height: side * 2, className: "napboard", tabIndex: 0, role: "application" }), c = board.getContext("2d"); c.scale(2, 2);
  let origin = [2, 2], keyAt = null; const says = el("div", { className: "answer napsays", role: "status" }), count = el("p", { className: "quiet napcount" });
  const settle = () => { const all = napSpots(cloth).flatMap(([x, y]) => napCorners(x, y)), on = [0, 1].map(n => { const v = all.map(q => q[n]), a = Math.min(...v), b = Math.max(...v); return a + origin[n] < 1 || b + origin[n] > 7 ? Math.round((8 - a - b) / 2) : origin[n]; }); origin = on; };
  const tell = (...text) => says.replaceChildren(...(text[0] ? text.filter(Boolean) : ["Drag a corner, or click on it and then on a blue spot."])), spots = () => finished ? [] : napkinAt.hold ? napLands(cloth, napkinAt.hold).filter(o => o.q.every((v, i) => v + origin[i] > .2 && v + origin[i] < 7.8)) : napHolds(cloth).map(q => ({ q }));
  const paint = () => {
    c.clearRect(0, 0, side, side); c.fillStyle = "#9b6b43"; c.fillRect(0, 0, side, side); c.strokeStyle = "#8a5c37"; c.lineWidth = 1.5; for (let y = unit; y < side; y += unit) { c.beginPath(); c.moveTo(0, y); c.lineTo(side, y); c.stroke(); }
    const now = over && napkinAt.hold ? foldNapkin(cloth, over.fold) : cloth; c.save(); c.shadowColor = "#0006"; c.shadowBlur = 8; c.shadowOffsetY = 3; paintNapkin(c, now, unit, origin[0] * unit, origin[1] * unit); c.restore(); paintNapkin(c, now, unit, origin[0] * unit, origin[1] * unit);
    const dot = ([x, y], r, fill) => { c.beginPath(); c.arc((x + origin[0]) * unit, (y + origin[1]) * unit, r, 0, 7); c.fillStyle = fill; c.fill(); c.strokeStyle = INK; c.lineWidth = 1.4; c.stroke(); };
    for (const s of spots()) dot(s.q, napkinAt.hold ? 6 : 4.5, napkinAt.hold ? "#8fc7dc" : "#fff8"); if (napkinAt.hold) dot(over ? over.q : napkinAt.hold, 9, "#f2c14e"); else if (over) dot(over.q, 8, "#f2c14e");
    if (keyAt && document.activeElement === board) { c.beginPath(); c.arc((keyAt[0] + origin[0]) * unit, (keyAt[1] + origin[1]) * unit, 13, 0, 7); c.strokeStyle = "#fff"; c.lineWidth = 3; c.stroke(); c.strokeStyle = INK; c.lineWidth = 1; c.stroke(); }
  };
  const n = () => napkinAt.folds.length, refresh = () => {
    count.textContent = own ? `${n() ? `${cap1(NUMBERED[n()] || String(n()))} ${n() === 1 ? "fold" : "folds"} so far.` : "It’s flat."}` : `${n() ? `${cap1(NUMBERED[n()])} ${n() === 1 ? "fold" : "folds"} so far. ` : ""}It can be done in ${NUMBERED[shape.best]}.`;
    board.setAttribute("aria-label", `The napkin. ${count.textContent} Use the arrow keys to choose a corner, Space to pick it up and put it down, and Backspace to undo a fold.`); undo.disabled = flatten.disabled = !n(); if (ask) ask.disabled = !n(); paint();
  };
  const spoken = (who, line) => el("div", { className: "napspoke" }, names.has(who) ? smallFace({ id: who }) : null, el("p", {}, `“${line}”`, names.has(who) ? [" ", link({ id: who, name: names.get(who) })] : null));
  const after = async () => {
    cloth = napkinNow(napkinAt.folds); napkinAt.hold = null; over = null; keyAt = null; settle(); if (own) { tell(); refresh(); return; }
    if (!sameNapkin(cloth, shape.picture)) { tell(n() >= d.most ? "It won’t fold any more. Undo some of it." : ""); refresh(); return; }
    finished = true; refresh(); if (napkinAt.shown) { tell("That’s it. Now flatten it, and see if you can do it without being shown."); return; }
    busy = true; const got = await post("napkins", { do: "finish", which: shape.key, folds: napkinAt.folds }).catch(() => ({ ok: false, said: "Somebody opened the door, and they’ve all blown off the table. Try that again." })); busy = false; if (tab !== "napkins" || napkinAt.which !== shape.key) return;
    if (!got.ok) return tell(got.said); if (sound.on && sound.audio) sound.rap(); const extra = n() > shape.best ? `That’s it, in ${NUMBERED[n()]}. It can be done in ${NUMBERED[shape.best]}.` : `That’s it, and in as few folds as it can be done.`; await drawNapkins([extra, got]); };
  const place = (one) => { if (n() >= d.most) return tell("It won’t fold any more. Undo some of it."); napkinAt.folds.push(one.fold); if (sound.on && sound.audio) sound.clack(); after().catch(() => {}); };
  const letGo = () => { napkinAt.hold = null; over = null; paint(); }, choose = (one) => { if (busy || finished) return; if (napkinAt.hold) { if (one.fold) place(one); else letGo(); } else { napkinAt.hold = one.q; over = null; paint(); } };
  const nearest = (e, list) => { const r = board.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 8 - origin[0], y = (e.clientY - r.top) / r.height * 8 - origin[1]; let best = null, far = .6; for (const s of list) { const how = Math.hypot(s.q[0] - x, s.q[1] - y); if (how < far) { far = how; best = s; } } return best; };
  let down = null; const handle = () => napkinAt.hold ? [{ q: napkinAt.hold }, ...spots()] : spots();
  board.onpointerdown = (e) => { if (busy || finished || e.button) return; e.preventDefault(); board.focus({ preventScroll: true }); keyAt = null; const one = nearest(e, handle()); if (!one) return letGo(); if (napkinAt.hold) { down = null; choose(one); } else { choose(one); down = one.q; board.setPointerCapture(e.pointerId); } };
  board.onpointermove = (e) => { if (busy || finished) return; const one = nearest(e, spots()), was = over && String(over.q); if ((one && String(one.q)) === (was || null)) return; over = one; board.style.cursor = one ? "pointer" : ""; paint(); };
  board.onpointerup = (e) => { if (!down || !napkinAt.hold) return; const one = nearest(e, handle()), still = one && String(one.q) === String(down); down = null; if (one?.fold) place(one); else if (!still) letGo(); };
  board.onpointercancel = () => { down = null; letGo(); }; board.onpointerleave = () => { if (!down) { over = null; paint(); } }; board.onblur = paint;
  const back = () => { if (busy || !n()) return; finished = false; napkinAt.folds.pop(); if (!n()) napkinAt.shown = false; tell(); after().catch(() => {}); };
  board.onkeydown = (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return; const way = RING_KEYS[e.key]; if (!way && ![" ", "Enter", "Backspace", "Escape"].includes(e.key)) return; e.preventDefault(); if (e.key === "Backspace") return back(); if (e.key === "Escape") return letGo(); if (busy || finished) return; const list = handle();
    if (!keyAt) { keyAt = napkinAt.hold || list.reduce((a, b) => a.q[0] + a.q[1] <= b.q[0] + b.q[1] ? a : b).q; over = null; return paint(); }
    if (!way) { if (e.repeat) return; const one = list.find(s => String(s.q) === String(keyAt)); if (one) { choose(one); over = null; paint(); } return; }
    let best = null, far = 1e9; for (const s of list) { const x = s.q[0] - keyAt[0], y = s.q[1] - keyAt[1], on = x * way[0] + y * way[1], off = Math.abs(x * way[1]) + Math.abs(y * way[0]); if (on > .01 && on + off * 2.5 < far) { far = on + off * 2.5; best = s; } } if (best) { keyAt = best.q; over = best.fold ? best : null; paint(); }
  };
  const undo = el("button", { className: "action plain small", onclick: back }, "Undo a fold"), flatten = el("button", { className: "action plain small", onclick: () => { if (busy) return; napkinAt.folds = []; napkinAt.shown = false; finished = false; origin = [2, 2]; tell(); after().catch(() => {}); } }, "Flatten it");
  const ask = own ? el("button", { className: "action small", onclick: async () => { if (busy) return; const got = await post("napkins", { do: "look", folds: napkinAt.folds }).catch(() => ({ ok: false, said: "Nobody was looking. Try that again." })); if (got.ok) tell(spoken(got.who, got.says)); else tell(got.said); } }, "What does it look like?") : null;
  const hint = own ? null : el("button", { className: "action plain small", onclick: async () => {
    if (busy) return; const more = napkinAt.shown && n() < shape.best ? n() + 1 : 1, got = await post("napkins", { do: "show", which: shape.key, n: more }).catch(() => ({ ok: false, said: "Nobody’s telling. Try that again." })); if (!got.ok) return tell(got.said); napkinAt.folds = got.folds; napkinAt.shown = true; finished = false; await after(); if (!finished) tell(more === 1 ? "That’s how it starts." : "And then that.");
  } }, "Show me how");
  const go = (key) => { napkinAt.which = key; napkinAt.folds = []; napkinAt.shown = false; drawNapkins().then(() => { content.querySelector(".naptop").scrollIntoView({ block: "nearest" }); content.querySelector(".napboard").focus({ preventScroll: true }); }).catch(() => {}); };
  if (said) tell(el("p", {}, said[0]), spoken(said[1].who, said[1].says), done < d.shapes.length ? el("button", { className: "action small", onclick: () => { const i = d.shapes.indexOf(shape); go([...d.shapes.slice(i), ...d.shapes].find(s => !s.done).key); } }, "The next one") : null);
  else if (finished) tell(napkinAt.shown ? "That’s it. Now flatten it, and see if you can do it without being shown." : "That’s it.");
  const who = names.get(d.who);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The napkins"),
    el("p", {}, who ? [link({ id: d.who, name: who }), " folds the napkins for every supper in the hall, and won’t say how it’s done. "] : "Somebody folds the napkins for every supper in the hall, and won’t say how it’s done. ", el("b", {}, "See if you can work it out from the finished ones.")),
    el("div", { className: "naptop" }, own ? el("div", { className: "napblank" }, "?") : napkinCard(shape.picture, 92), el("div", {}, el("h3", {}, own ? "One of your own" : shape.name), count)),
    board, says, el("div", { className: "row" }, ask, undo, flatten, hint),
    el("details", { className: "gap", open: !done }, el("summary", {}, "How to fold a napkin"), el("p", {}, "Drag a corner to where you’d like it, or click on it, and then on one of the blue spots. Everything on that side of the fold comes over with it, and it goes on top. When it’s finished, it can be any way round. It’s red on the front and cream on the back."), el("p", { className: "quiet" }, "With the keyboard, the arrow keys choose a corner, Space picks it up and puts it down, and Backspace undoes a fold.")),
    el("h3", { className: "gap" }, "All of them"), el("p", {}, `You can do ${done === d.shapes.length ? "every one of them" : `${done ? NUMBERED[done] || done : "none"} of the ${d.shapes.length}`}. `, d.star ? "There is a gold star for it." : `${cap1(NUMBERED[d.need] || (d.need === 12 ? "twelve" : String(d.need)))} would get you a gold star.`),
    [1, 2, 3, 4].map(many => [el("h4", { className: "napmany" }, `${cap1(NUMBERED[many])} ${many === 1 ? "fold" : "folds"}`), el("div", { className: "napkins" }, d.shapes.filter(s => s.best === many).map(s => el("button", { className: s.key === napkinAt.which ? "on" : "", "aria-pressed": String(s.key === napkinAt.which), "aria-label": `${s.name}${s.done ? ", done" : ""}`, onclick: () => go(s.key) }, napkinCard(s.picture), el("span", {}, s.name), s.done ? el("i", { "aria-hidden": "true" }, "✓") : null)))]),
    el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: () => go("own") }, "Fold one of your own")));
  if (!said && !finished) tell(); settle(); refresh(); if (entering || said) board.focus({ preventScroll: true }); keyAt = null; paint();
}
