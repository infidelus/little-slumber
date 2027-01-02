/* What there is to do wherever you've clicked: a building, or the green, or the bridge. It's the same cards as on the noticeboard. */
"use strict";

let backWay = null;                // where the Back at the top of a page goes, if it isn't to the noticeboard or the news
/* Which cards belong where. Most things are only in one place, and anything that could be anywhere is on the noticeboard and nowhere else. */
const AROUND = {
  pub: ["jokes", "darts", "draughts", "limericks", "dominoes", "crib", "hapenny", "skittles", "quiz", "patience", "jigsaw", "passage", "treasure", "conjuror", "listening", "introduce"],
  hall: ["sleepover", "parcel", "chairs", "wrongcoats", "imaginary", "dollshouse", "passiton", "winking", "napkins", "pinball", "above", "comic", "snakes", "introduce", "alike", "beetle", "topiary", "surprise", "museum", "supper", "bingo", "auction", "barndance", "handbells", "band", "drawing", "pottery", "marbles", "leaks", "council", "quilt", "guessing"],
  church: ["lives", "bells", "window", "flags", "pulpit", "hopes", "aeroplane", "morris", "register"],
  shop: ["sweets", "sillydays", "captions", "lostproperty", "counter", "exchange", "paperround", "letters", "swaps", "forecast", "crossword", "poster"],
  school: ["lunchbox", "hopscotch", "marking", "schoolphoto", "adventure", "basic", "robot", "flickbook", "foldedpaper", "fences", "conkers", "kaleidoscope"],
  bakery: ["lardycake", "breakfast", "milk", "nicknames", "gobetween"],
  surgery: ["waitingroom", "problems", "clocks", "horoscope", "forecast", "dreams"],
  farm: ["sheep", "pig", "walling", "carpark", "snails", "mole"],
  home: ["goodbye", "tealeaves", "givingback", "tooth", "doorframe", "charades", "babysitting", "haircut", "nextdoor", "bedtime", "crossed", "shoes", "birthdays", "snakes", "neighbour", "roast", "surprise", "snowglobe", "washing", "gobetween", "dresser", "diaries", "cats", "knitting", "sampler", "ancestors", "wireless"],
  mine: ["cottage", "snowglobe", "garden", "company", "favours", "letters", "training", "roast", "wireless", "dreams", "nap"],
  green: ["welly", "oddone", "threelegged", "tug", "stroll", "teamsheet", "kite", "bowls", "golf", "batting", "hideseek", "balloon", "tin", "modelvillage", "benches", "villagesign", "detector", "bicycle", "sweeping", "snowballs"],
  pond: ["ferry", "camera", "notebook", "snowballs", "listening"],
  bridge: ["busqueue", "onetorch", "fishing", "sticks", "ferry", "locks", "asking", "ride", "traffic"],
  wood: ["onetorch", "footprints", "stroll", "birdtable", "chorus", "owls", "maze", "tangram", "conkers"],
  field: ["footprints", "sheep", "walling", "carpark", "kite", "stars", "mole", "rainbow", "marsh"],
  allotments: ["allotments", "bees", "snails", "washing"],
  churchyard: ["churchyard", "thoughts", "ghostwalk", "sweeping", "stars", "ancestors"],
};
const aroundIn = (p) => AROUND[state.cottage && p.id === state.cottage.place ? "mine" : p.kind] || AROUND.home;

/* A piece of the map, with whoever's standing about on it. */
function outsideAt(p) {
  const wide = 18 * CELL, tall = 10 * CELL, X = Math.max(0, Math.min(painter.w * CELL - wide, (p.x + .5) * CELL - wide / 2)), Y = Math.max(0, Math.min(painter.h * CELL - tall, (p.y + .5) * CELL - tall / 2)), k = 744 / wide;
  const pic = el("canvas", { width: 1488, height: Math.round(tall * k * 2), className: "bench", role: "img", "aria-label": `${cap1(p.name)}. Everybody there is listed underneath.` }), c = pic.getContext("2d"), list = el("div"), spots = []; let was = null;
  const paint = () => {
    c.setTransform(k * 2, 0, 0, k * 2, -X * k * 2, -Y * k * 2); c.imageSmoothingQuality = "high"; c.drawImage(painter.sheet, X * SHARP, Y * SHARP, wide * SHARP, tall * SHARP, X, Y, wide, tall); spots.length = 0;
    for (const f of [...figures.values()].filter(f => !f.inside && !hidingNow(f.id) && f.x > X - 10 && f.x < X + wide + 10 && f.y > Y && f.y < Y + tall + 20).sort((a, b) => a.y - b.y)) { c.save(); c.translate(f.x, f.y); figureOn(c, { ...f, x: 0, y: 0 }, 1); c.restore(); spots.push(f); }
    const dim = darkness(); if (dim > .05) { c.fillStyle = `rgba(16,24,58,${(dim * .5).toFixed(2)})`; c.fillRect(X, Y, wide, tall); }
    const here = state.people.filter(q => q[4] === p.id).map(q => figures.get(q[0])).filter(f => f && !f.inside && !hidingNow(f.id)), key = here.map(f => f.id + f.activity).join(); if (key === was) return; was = key;
    list.replaceChildren(...(here.length > 5 ? [el("p", {}, el("span", { className: "quiet" }, "There just now: "), listed(here.map(f => ({ id: f.id, name: f.full }))), ".")] : here.length ? [el("p", { className: "quiet" }, "There just now:"), ...here.map(f => el("div", { className: "line" }, link({ id: f.id, name: f.full }), `, ${f.activity}`))] : [el("p", { className: "quiet" }, "Nobody there at the moment.")]));
  };
  pic.onclick = (e) => { const r = pic.getBoundingClientRect(), x = X + (e.clientX - r.left) / r.width * wide, y = Y + (e.clientY - r.top) / r.height * tall, f = spots.findLast(f => Math.hypot(f.x - x, f.y - 9 - y) < 11); if (f) showPerson(f.id); };
  paint(); const tick = setInterval(() => { if (!pic.isConnected) return clearInterval(tick); paint(); }, 250); return el("div", {}, pic, list);
}

/* The cards. What hasn't been tried goes first, and what's shut goes last. */
function aroundHere(p) {
  const box = el("div", { className: "aroundhere" }); let all = false;
  (async () => {
    const { shut, stars } = await get("yearahead").catch(() => ({ shut: {}, stars: [] })); if (!box.isConnected && lastPlace !== p) return;
    const rank = ([key]) => (shut[key] ? 2 : 0) + (noticed.tried.has(key) ? 1 : 0), list = aroundIn(p).map(anyNotice).sort((a, b) => rank(a) - rank(b));
    const card = ([key, name, about, open], n) => el("button", { className: `notice lean${n % 5}${noticed.tried.has(key) ? "" : " fresh"}`, onclick: () => { backWay = () => showPlace(p); Promise.resolve(open()).catch(() => {}); } }, stars.includes(key) ? el("em", { title: "You have a gold star for this", role: "img", "aria-label": "Gold star" }, "★") : null, emblemAnd(key, noticeName([key, name])), el("span", {}, about), shut[key] ? el("i", { className: "shut" }, shut[key]) : null);
    const show = () => { const some = all ? list : list.slice(0, 6), rest = list.length - some.length, cards = some.map(card); box.replaceChildren(el("h3", { className: "gap" }, state.cottage && p.id === state.cottage.place ? "What there is to do at home" : "What there is to do here"), el("div", { className: "cork" }, cards), ...(rest ? [el("button", { className: "action plain", onclick: () => { all = true; show(); box.querySelectorAll(".notice")[6].focus({ preventScroll: true }); } }, `${cap1(NUMBERED[rest] || String(rest))} more`)] : [])); }; show();
  })().catch(() => {}); return box;
}
/* Who the front door belongs to. */
function livesHere(p) {
  const box = el("div"); if (p.kind !== "home") return box;
  get("people").then(all => { const here = all.filter(q => q.home === p.id); box.replaceChildren(here.length ? el("p", { className: "gap" }, el("b", {}, here.length > 1 ? "Who lives here: " : "Only one person lives here: "), listed(here), ".") : el("p", { className: "gap" }, "Nobody lives here at the moment. There’s post on the mat.")); }).catch(() => {}); return box;
}
