/* The birthday book, and the cards. Who'd like which is worked out in slumber/birthdays.py. */
"use strict";

const CARDSTOCK = { cream: "#f6eed8", blue: "#c5dceb", pink: "#f0cbd2", yellow: "#f6df92", green: "#cfe0bd" };
const MYCARD = { who: "", front: "badger", paper: "cream", words: "plain", number: false };
const MONTHNAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

/* The pictures. Each is drawn about its own middle, and is about a hundred across. */
const CARDFRONTS = (() => {
  const G = "#6f9d55", R = "#c0432f", N = "#8a5a35", Y = "#e0ae4d", B = "#4f86a8", W = "#fffaf0";
  const o = (c, x, y, rx, ry, fill, turn = 0) => { c.beginPath(); c.ellipse(x, y, rx, ry, turn, 0, 7); c.fillStyle = fill; c.fill(); c.stroke(); }, b = (c, x, y, w, h, fill) => { c.fillStyle = fill; c.fillRect(x, y, w, h); c.strokeRect(x, y, w, h); };
  const s = (c, fill, d) => { const p = new Path2D(d); if (fill) { c.fillStyle = fill; c.fill(p); } c.stroke(p); }, dot = (c, x, y, r, fill = INK) => { c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = fill; c.fill(); };
  return {
    marrow(c) { c.save(); c.rotate(-.25); o(c, 0, 4, 48, 20, G); c.strokeStyle = "#cfe0a5"; c.lineWidth = 4; s(c, null, "M-40 0Q0 -14 40 0M-42 8Q0 6 42 8"); c.strokeStyle = INK; c.lineWidth = 2.4; s(c, "#4d7a45", "M46 0L60 -8L62 2L48 8Z"); c.restore(); },
    fish(c) { s(c, B, "M30 0L54 -20L50 0L54 20Z"); o(c, -4, 0, 40, 22, B); s(c, "#7fb0c9", "M-6 -21Q6 -38 18 -18Z"); dot(c, -26, -5, 5, W); dot(c, -27, -5, 2.4); s(c, null, "M-12 -14Q-4 0 -12 14M4 -12Q10 0 4 12M-42 6Q-36 10 -30 8"); },
    robin(c) { s(c, N, "M26 -4L52 -14L48 6Z"); o(c, 0, 0, 34, 30, "#9a7350"); o(c, -12, 4, 22, 23, "#d9622f"); s(c, Y, "M-32 -14L-48 -8L-32 -4Z"); dot(c, -18, -15, 3.4); s(c, null, "M-6 30L-8 46M8 29L8 46M-16 46L-2 46M0 46L16 46"); },
    bell(c) { s(c, Y, "M-34 28Q-24 20 -24 -6Q-24 -38 0 -38Q24 -38 24 -6Q24 20 34 28Z"); o(c, 0, 34, 8, 8, "#a8742c"); b(c, -6, -50, 12, 12, N); s(c, null, "M-30 18L30 18"); },
    target(c) { o(c, 0, 0, 46, 46, INK); o(c, 0, 0, 38, 38, W); c.save(); for (let i = 0; i < 20; i += 2) { c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 38, i * Math.PI / 10, (i + 1) * Math.PI / 10); c.fillStyle = "#4d7a45"; c.fill(); } c.restore(); o(c, 0, 0, 22, 22, W); o(c, 0, 0, 9, 9, R); s(c, Y, "M4 -4L34 -38L42 -36L40 -28Z"); },
    palette(c) { s(c, "#d3a672", "M-46 4Q-44 -34 4 -34Q48 -32 46 2Q44 24 22 18Q8 14 8 28Q4 40 -14 36Q-44 30 -46 4Z"); for (const [x, y, k] of [[-28, 4, R], [-18, -16, Y], [6, -22, B], [28, -8, G]]) o(c, x, y, 8, 7, k); o(c, -12, 20, 7, 6, W); },
    wool(c) { o(c, 0, 4, 36, 36, "#d9798a"); s(c, null, "M-32 -8Q0 -30 32 -4M-35 6Q0 -14 35 10M-30 22Q0 2 30 22M-14 -28Q14 4 -4 40M10 -30Q34 4 14 36"); c.lineWidth = 4; c.strokeStyle = N; s(c, null, "M-46 -34L26 36M46 -36L-24 38"); c.lineWidth = 2.4; c.strokeStyle = "#d9798a"; s(c, null, "M30 24Q52 40 62 26"); },
    cake(c) { b(c, -40, 2, 80, 36, "#f0cbd2"); s(c, W, "M-42 2Q-42 -12 -34 -12L34 -12Q42 -12 42 2Q36 16 28 4Q20 18 10 5Q0 20 -10 5Q-20 18 -28 4Q-36 16 -42 2Z"); for (const x of [-22, 0, 22]) { b(c, x - 3, -32, 6, 20, x ? B : Y); s(c, "#f0a23c", `M${x} -46Q${x + 7} -36 ${x} -33Q${x - 7} -36 ${x} -46Z`); } },
    train(c) { b(c, -44, -6, 56, 26, "#4d7a45"); b(c, 10, -30, 32, 50, "#4d7a45"); b(c, 17, -22, 18, 16, "#c5dceb"); b(c, -34, -26, 12, 20, INK); o(c, -4, -9, 8, 7, Y); for (const x of [-30, -6, 24]) { o(c, x, 26, 12, 12, R); dot(c, x, 26, 3); } c.fillStyle = "#ffffffcc"; for (const [x, y, r] of [[-26, -38, 8], [-12, -48, 11], [6, -54, 8]]) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } },
    coin(c) { o(c, 0, 0, 42, 42, "#c9963c"); o(c, 0, 0, 34, 34, Y); s(c, "#a8742c", "M-10 28Q-14 16 -8 10Q-18 6 -12 -6Q-10 -22 6 -22Q20 -20 16 -2Q14 10 8 12Q14 20 14 28Z"); s(c, W, "M-14 -16L-10 -30L-2 -22L4 -32L8 -21L18 -28L16 -12Z"); },
    quill(c) { s(c, W, "M-26 40Q-30 -10 34 -48Q40 -6 8 14Q-4 22 -16 22Z"); s(c, null, "M-34 52Q-20 10 24 -34M-8 8L-14 -4M4 -6L-2 -20M4 8L16 6"); b(c, 12, 26, 28, 22, B); b(c, 18, 19, 16, 8, INK); },
    cards(c) { for (const [turn, x, k, t] of [[-.3, -22, INK, "7"], [.05, 0, R, "8"], [.36, 24, INK, "2"]]) { c.save(); c.translate(x, 2); c.rotate(turn); b(c, -17, -28, 34, 54, W); c.fillStyle = k; c.font = "26px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(t, 0, 9); c.restore(); } },
    badger(c) { o(c, -24, -24, 10, 10, INK); o(c, 24, -24, 10, 10, INK); o(c, 0, 0, 34, 36, W); s(c, INK, "M-24 -24Q-10 -34 -8 -22Q-6 6 -12 22Q-30 12 -24 -24Z"); s(c, INK, "M24 -24Q10 -34 8 -22Q6 6 12 22Q30 12 24 -24Z"); dot(c, -15, -4, 3, W); dot(c, 15, -4, 3, W); o(c, 0, 26, 9, 7, INK); s(c, R, "M-16 -34L0 -62L16 -34Z"); dot(c, 0, -62, 5, Y); },
    flowers(c) { c.strokeStyle = "#4d7a45"; c.lineWidth = 4; s(c, null, "M0 44Q-6 10 -26 -10M0 44Q0 10 2 -24M0 44Q8 14 28 -8"); c.strokeStyle = INK; c.lineWidth = 2; for (const [x, y, k] of [[-26, -14, R], [2, -30, Y], [28, -12, "#d9798a"]]) { for (let i = 0; i < 6; i++) o(c, x + 11 * Math.cos(i * Math.PI / 3), y + 11 * Math.sin(i * Math.PI / 3), 7, 7, k); o(c, x, y, 6, 6, W); } s(c, B, "M-14 28L14 28L4 38L16 50L-16 50L-4 38Z"); },
    boat(c) { s(c, W, "M-2 -46L-2 10L-36 10Z"); s(c, R, "M4 -36L4 10L32 10Z"); s(c, N, "M-44 16L44 16L30 38L-32 38Z"); c.strokeStyle = B; c.lineWidth = 3; s(c, null, "M-56 44Q-44 36 -34 44Q-22 52 -12 44Q0 36 10 44Q22 52 32 44Q44 36 56 44"); },
  };
})();

/* The front of a card, standing up. */
function birthdayCard(card, age, wide = 150) {
  const pic = el("canvas", { className: "bcard", width: wide * 2, height: wide * 2.6, "aria-hidden": "true" }), c = pic.getContext("2d"), k = wide / 75; c.scale(k, k); pic.style.width = wide + "px";
  c.fillStyle = CARDSTOCK[card.paper]; c.fillRect(0, 0, 150, 195); c.strokeStyle = "#2b262255"; c.lineWidth = 1.5; c.strokeRect(9, 9, 132, 177); c.strokeStyle = INK; c.lineWidth = 2.2; c.lineJoin = c.lineCap = "round";
  c.save(); c.translate(75, card.number ? 78 : 98); if (card.number) c.scale(.86, .86); CARDFRONTS[card.front](c); c.restore();
  if (card.number) { c.fillStyle = "#a33a2a"; c.textAlign = "center"; c.font = "54px Fell, Georgia, serif"; c.fillText(String(age), 75, 171); }
  return pic;
}

async function drawBirthdays(said = "") {
  const d = await get("birthdays"), entering = tab !== "birthdays"; tab = "birthdays"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  await document.fonts.load("54px Fell").catch(() => {});
  const send = async (what) => { const got = await post("birthdays", what).catch(() => ({ said: "The post office is shut." })); await drawBirthdays(got.said); return got; };
  const soon = d.people.filter(p => !p.you && p.off <= d.early), open = soon.filter(p => !p.sent), when = (p) => p.off === 0 ? "today" : p.off === 1 ? "tomorrow" : p.off < 7 ? "on " + p.weekday : "in a week";
  if (!open.some(p => p.id === MYCARD.who)) MYCARD.who = open.length ? open[0].id : "";
  const desk = el("div"), show = () => {
    const p = open.find(p => p.id === MYCARD.who); if (!p) return desk.replaceChildren(el("p", { className: "quiet" }, soon.length ? "Everybody who’s got one coming has had a card from you." : "Nobody’s got one this week. You can’t send a card more than a week before, because they’d only open it."));
    const whose = el("select", { "aria-label": "Who it’s for", onchange: () => { MYCARD.who = whose.value; show(); } }, open.map(q => el("option", { value: q.id, selected: q.id === p.id }, `${q.name}, ${when(q)}`)));
    const focus = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.card : "", pick = (key, value, props, ...inside) => { const b = el("button", { ...props, "aria-pressed": String(MYCARD[key] === value), onclick: () => { MYCARD[key] = value; show(); } }, ...inside); b.dataset.card = key + value; return b; };
    const words = d.words.find(w => w.key === MYCARD.words);
    desk.replaceChildren(el("label", { className: "row" }, "For ", whose), el("p", { className: "quiet" }, `${p.first} will be ${p.turns}, and is ${p.like.join(" and ")}.${p.hobby ? ` ${p.first} likes ${p.hobby}.` : ""}`),
      el("div", { className: "bcardopen" }, birthdayCard(MYCARD, p.turns, 178), el("div", { style: `background: ${CARDSTOCK[MYCARD.paper]}` }, el("p", {}, `Dear ${p.first},`), el("p", {}, words.text), el("p", {}, `From ${names.get(state.you) ? names.get(state.you).split(" ")[0] : "somebody"}`))),
      el("h4", {}, "On the front"), el("div", { className: "bcardfronts" }, d.fronts.map(f => pick("front", f.key, { title: f.name, "aria-label": f.name }, birthdayCard({ front: f.key, paper: MYCARD.paper }, 0, 52)))),
      el("h4", {}, "The paper"), el("div", { className: "row" }, d.papers.map(k => { const b = pick("paper", k, { className: "bcardpaper", title: cap1(k), "aria-label": cap1(k) }); b.style.background = CARDSTOCK[k]; return b; })),
      el("h4", {}, "The number"), el("div", { className: "row teamsort" }, pick("number", true, {}, `Put ${p.turns} on it`), pick("number", false, {}, "Better not")),
      el("h4", {}, "The words"), el("div", { className: "bcardwords" }, d.words.map(w => pick("words", w.key, {}, w.text))),
      el("p", { className: "gap" }, el("button", { className: "action", disabled: !d.me, onclick: () => send({ do: "send", who: p.id, card: { front: MYCARD.front, paper: MYCARD.paper, words: MYCARD.words, number: MYCARD.number } }) }, "Post it"), d.me ? "" : " You’ll have to move in first, or nobody will know who it’s from."));
    if (focus) { const again = desk.querySelector(`[data-card="${focus}"]`); if (again) again.focus({ preventScroll: true }); }
  };
  const mine = d.got[0], months = [...new Set(d.people.map(p => p.month))], shared = d.shared.map(ids => ids.map(id => d.people.find(p => p.id === id))), day = d.me && el("input", { type: "number", min: 1, max: 31, value: d.me.day, "aria-label": "The day" }), month = d.me && el("select", { "aria-label": "The month" }, MONTHNAMES.map((m, n) => el("option", { value: n + 1, selected: n + 1 === d.me.month }, m)));
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The birthday book"), el("p", {}, "Everybody’s is in here, including the ones who’d rather that it wasn’t. You can make a card for anybody whose birthday is this week, and what they think of it depends on what they’re like."),
    mine && mine.cards.length ? el("details", { className: "gap", open: d.fresh }, el("summary", {}, `On your mantelpiece, from when you were ${mine.age}`), el("div", { className: "bcardshelf" }, mine.cards.map(one => el("figure", {}, birthdayCard(one.card, mine.age, 96), el("figcaption", {}, `“${one.text}”`, el("br"), names.has(one.who) ? link({ id: one.who, name: one.name }) : one.name))))) : null,
    el("h3", {}, "Make a card"), said ? el("p", { className: "answer", role: "status" }, said) : null, desk,
    d.sent.length ? [el("h3", {}, "The ones that you’ve sent"), d.sent.map(one => el("div", { className: "bcardsent" }, birthdayCard(one.card, one.age, 52), el("div", {}, names.has(one.who) ? link({ id: one.who, name: one.name }) : one.name, el("p", {}, one.how ? one.said : "It hasn’t been opened yet."), one.why ? el("p", { className: "quiet" }, one.why) : null)))] : null,
    el("h3", {}, "The book"), shared.length ? el("p", { className: "quiet" }, shared.map(two => `${two.map(p => p.first).join(" and ")} share a birthday.`).join(" ")) : null,
    months.map((m, i) => el("section", { className: "bmonth" }, el("h4", {}, MONTHNAMES[m - 1]), d.people.filter(p => p.month === m).sort((a, b) => (a.off > 330 && i === 0 && m === d.month) - (b.off > 330 && i === 0 && m === d.month) || a.day - b.day).map(p => el("div", { className: "bday" + (p.off === 0 ? " today" : "") }, el("b", {}, String(p.day)), smallFace(p), el("span", {}, p.you ? "You" : link(p), el("small", {}, `${p.turns}${p.off === 0 ? " today" : p.turns % 10 === 0 ? ", which is a big one" : ""}`)), el("small", {}, p.off === 0 ? "" : p.off === 1 ? "Tomorrow" : `${p.off} days`))))),
    d.me ? el("details", { className: "gap" }, el("summary", {}, "When’s yours?"), el("p", {}, "You can have your real one, if you like. It’s only written down here, on this computer. You’ll stay the age that you are."), el("div", { className: "row" }, day, month, el("button", { className: "action", onclick: () => send({ do: "mine", month: Number(month.value), day: Number(day.value) }) }, "Write it in"))) : null);
  show(); if (said) content.querySelector(".answer").scrollIntoView({ block: "center" });
}
