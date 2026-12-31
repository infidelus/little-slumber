/* The post: writing to people, and what they say back. */
"use strict";

/* A stamp with a duck on it, and a postmark over the corner. Some letters come with a drawing. */
function stampOn(day) {
  const s = el("canvas", { width: 220, height: 130, className: "stamp" }), c = s.getContext("2d"); s.setAttribute("aria-hidden", "true"); c.scale(2, 2);
  c.fillStyle = "#fffdf4"; c.fillRect(64, 4, 40, 48); c.fillStyle = "#f1ead8"; for (let i = 0; i < 7; i++) for (const x of [64, 104]) { c.beginPath(); c.arc(x, 7 + i * 7, 1.9, 0, 7); c.fill(); } for (let i = 0; i < 6; i++) for (const y of [4, 52]) { c.beginPath(); c.arc(67 + i * 7, y, 1.9, 0, 7); c.fill(); }
  c.fillStyle = "#7fb0b5"; c.fillRect(68, 8, 32, 40); duckOn(c, 84, 33, 1);
  c.strokeStyle = "#23211fb0"; c.lineWidth = 1.3; c.beginPath(); c.arc(52, 32, 17, 0, 7); c.stroke(); c.beginPath(); c.arc(52, 32, 11.5, 0, 7); c.stroke();
  for (let i = 0; i < 4; i++) { c.beginPath(); for (let x = 0; x <= 34; x += 2) c.lineTo(x, 22 + i * 7 + Math.sin(x / 4) * 1.6); c.stroke(); }
  c.fillStyle = "#23211fc0"; c.textAlign = "center"; c.font = "7px Alegreya"; const [n, month] = day.split(" "); c.fillText(n, 52, 31); c.fillText(month.slice(0, 3).toUpperCase(), 52, 38); return s;
}
function duckOn(c, x, y, k) {
  c.save(); c.translate(x, y); c.scale(k, k); c.strokeStyle = INK; c.lineWidth = 1.1; c.fillStyle = "#8a6240";
  c.beginPath(); c.moveTo(-12, -4); c.quadraticCurveTo(-9, 6, 2, 6); c.quadraticCurveTo(11, 6, 9, -3); c.quadraticCurveTo(0, -1, -12, -4); c.fill(); c.stroke();
  c.fillStyle = "#2f6b4d"; c.beginPath(); c.arc(8, -8, 5, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#e0ae4d"; c.beginPath(); c.moveTo(12.5, -9); c.lineTo(18, -7); c.lineTo(12.5, -5.4); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = INK; c.beginPath(); c.arc(9.2, -9.2, .9, 0, 7); c.fill(); c.restore();
}
/* A child's idea of a duck. */
function drawnDuck() {
  const s = el("canvas", { width: 260, height: 150, className: "child-duck", role: "img", "aria-label": "A drawing of a duck, in crayon" }), c = s.getContext("2d"); c.scale(2, 2); c.lineCap = c.lineJoin = "round"; c.lineWidth = 3;
  c.strokeStyle = "#e0ae4d"; c.beginPath(); c.ellipse(52, 44, 27, 15, -.1, 0, 6.6); c.stroke(); c.beginPath(); c.arc(84, 22, 11, .3, 6.9); c.stroke();
  c.strokeStyle = "#d9792b"; c.beginPath(); c.moveTo(95, 19); c.lineTo(110, 23); c.lineTo(95, 27); c.moveTo(45, 59); c.lineTo(43, 70); c.lineTo(50, 71); c.moveTo(60, 58); c.lineTo(61, 70); c.lineTo(68, 69); c.moveTo(72, 55); c.lineTo(76, 68); c.lineTo(82, 66); c.stroke();
  c.fillStyle = INK; c.beginPath(); c.arc(86, 19, 2, 0, 7); c.fill(); return s;
}

/* Evidence. */
function pawPrints() {
  const s = el("canvas", { width: 744, height: 300, className: "paws" }), c = s.getContext("2d"); s.setAttribute("aria-hidden", "true"); c.scale(2, 2); c.fillStyle = "#6b4a2f38";
  for (let i = 0; i < 6; i++) { c.save(); c.translate(24 + i * 62, 118 - i * 17 + (i % 2) * 20); c.rotate(1.2); c.beginPath(); c.ellipse(0, 3, 6.4, 5, 0, 0, 7); c.fill(); for (const [x, y] of [[-7, -3], [-2.6, -7], [2.6, -7], [7, -3]]) { c.beginPath(); c.ellipse(x, y, 2.3, 3, x / 14, 0, 7); c.fill(); } c.restore(); }
  return s;
}

/* Everybody has their own paper, and their own ink, and holds the pen in their own way. */
const NOTEPAPER = ["#f1ead8", "#e6edf0", "#f3e3dc", "#e7eddc", "#efe6f0", "#f6ecc4", "#e9e4da"], INKS = ["#23211f", "#1f3a6b", "#4a2a5c", "#5c2f1c", "#1d4a3a"];
const PENMANSHIP = { chatty: ["18px", "1.32", "0"], nosy: ["17px", "1.4", "0"], kind: ["19px", "1.5", "0"], grumpy: ["20px", "1.35", "-.02em"], shy: ["16px", "1.6", ".01em"], proud: ["22px", "1.4", "0"], dreamy: ["19px", "1.75", ".04em"], tidy: ["18px", "28px", ".01em"], daring: ["21px", "1.35", "-.01em"], honest: ["18px", "1.45", "0"], early: ["18px", "1.45", "0"], nightowl: ["18px", "1.5", ".01em"] };
function inTheirHand(sheet, id, hand) {
  const n = Number(String(id).slice(1)) || 0, [size, high, wide] = PENMANSHIP[hand] || PENMANSHIP.kind, s = sheet.style;
  s.backgroundColor = NOTEPAPER[(n * 3) % NOTEPAPER.length]; s.color = INKS[(n * 2) % INKS.length]; s.fontSize = size; s.lineHeight = high; s.letterSpacing = wide; if (hand === "tidy") sheet.classList.add("ruled"); return sheet;
}

const letterDraft = { to: "", topic: "how", about: "" }; let opened = 0, lettersOf = "", justCome = new Set();          // the ones that hadn’t been opened when you came in
async function writeTo(id) { letterDraft.to = id; await drawLetters(); content.querySelector(".writing select")?.focus(); }

async function drawLetters(said) {
  const d = await get("letters"), entering = tab !== "letters"; tab = "letters"; chosen = null; if (entering) { content.scrollTop = 0; lettersOf = ""; justCome = new Set(); } for (const l of d.letters) if (l.answer && !l.read) justCome.add(l.id);
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const free = d.people.filter(p => !p.no); if (!d.people.some(p => p.id === letterDraft.to)) letterDraft.to = (free[0] || d.people[0]).id;
  const pick = (list, key, label, change = () => {}) => el("select", { "aria-label": label, onchange: (e) => { letterDraft[key] = e.target.value; change(); } }, list.map(o => el("option", { value: o.id ?? o.key, selected: (o.id ?? o.key) === letterDraft[key] }, o.name ?? o.label)));
  const reason = el("p", { className: "answer", role: "status" }), send = el("button", { className: "action", onclick: async () => {
    send.disabled = true; const got = await post("letters", { do: "write", to: letterDraft.to, topic: letterDraft.topic, about: letterDraft.about }).catch(() => ({ said: "The post box is stuck." })); if (got.ok && sound.on && sound.audio) sound.clack(0); await drawLetters(got.said);
  } }, "Post it");
  if (!letterDraft.about || letterDraft.about === letterDraft.to) letterDraft.about = d.everybody.find(p => p.id !== letterDraft.to).id;
  const mine = el("article", { className: "letter-paper yours" }), about = el("label", {}, "Who do you mean?", pick(d.everybody, "about", "Who you are asking about", () => check()));
  const check = () => {
    about.hidden = letterDraft.topic !== "neighbour"; const to = d.people.find(p => p.id === letterDraft.to), no = to.no, words = d.topics.find(t => t.key === letterDraft.topic).text;
    send.disabled = !!no; reason.textContent = said ? said : no ? no[0].toUpperCase() + no.slice(1) + "." : `The answer should come on ${d.next}, with the post.`;
    mine.replaceChildren(el("p", {}, `Dear ${to.first},`), el("p", {}, words.replace("{name}", d.everybody.find(p => p.id === letterDraft.about).name).replace("{hobby}", to.hobby)), el("p", { className: "sign" }, d.you || "Somebody who’s been watching"));
  };
  const changed = () => { said = ""; check(); };
  const form = el("div", { className: "writing" }, el("label", {}, "Write to", pick(d.people, "to", "Who to write to", changed)), el("label", {}, "And", pick(d.topics, "topic", "What to say", changed)), about, mine, el("div", { className: "row" }, send), reason); check();
  const open = async (l) => { if (!l.read) { await post("letters", { do: "read", id: l.id }).catch(() => {}); state.post = Math.max(0, state.post - 1); } opened = opened === l.id ? 0 : l.id; await drawLetters(said); };
  const answer = async (l, what) => { const got = await post("letters", { do: "reply", id: l.id, what }).catch(() => ({ said: "The post box is stuck." })); if (got.ok && sound.on && sound.audio) sound.clack(0); await drawLetters(got.said); };
  // Whose letters to look at, if there are a lot of them.
  const from = new Map(); for (const l of d.letters) from.set(l.to.id, { ...l.to, n: (from.get(l.to.id)?.n || 0) + 1 }); if (!from.has(lettersOf)) lettersOf = "";
  const shelf = from.size > 1 ? el("div", { className: "penfriends", role: "group", "aria-label": "Whose letters" }, el("button", { "aria-pressed": String(!lettersOf), onclick: () => { lettersOf = ""; drawLetters(said); } }, el("span", {}, "All of them")),
    [...from.values()].map(p => el("button", { "aria-pressed": String(lettersOf === p.id), "aria-label": `${p.name}, ${p.n}`, title: p.name, onclick: () => { lettersOf = lettersOf === p.id ? "" : p.id; drawLetters(said); } }, smallFace(p), el("span", {}, p.name.split(" ")[0])))) : null;
  const pile = d.letters.filter(l => !lettersOf || l.to.id === lettersOf), waiting = pile.filter(l => !l.answer), come = pile.filter(l => l.answer && !justCome.has(l.id)), today = d.letters.filter(l => justCome.has(l.id));
  const envelope = (l) => {
    const b = el("button", { className: "unopened" + (l.read ? " slit" : ""), onclick: () => open(l) }, stampOn(l.came), l.answer.returned ? [el("s", {}, l.to.name), el("b", {}, "Return to sender")] : [el("b", {}, `${d.you || "You"},`), el("span", {}, world.names.village)], el("small", {}, `${l.answer.returned ? `Your letter to ${l.to.name}, returned` : `From ${l.to.name}`}. Came ${l.came}.${l.read ? l.replies.length ? " You haven’t answered it." : "" : " Not opened yet."}`));
    b.style.backgroundColor = NOTEPAPER[(Number(l.to.id.slice(1)) * 3) % NOTEPAPER.length]; b.style.backgroundImage = "linear-gradient(170deg, #ffffff60, #00000010)"; return b;
  }, show = (l) => l.id === opened ? sheet(l, open, answer) : envelope(l);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The post"),
    el("p", { className: "quiet" }, "Write to anybody you like. They will write back by the next post", d.postie ? [", which is brought by ", link(d.postie)] : "", ". There is none on a Sunday. If anything happens to them, they might write to you first."),
    today.length ? [el("h3", {}, "On the mat"), today.map(show), el("h3", {}, "Write to somebody")] : null, form,
    pile.length > today.length || come.length ? el("h3", {}, "Your letters") : null, shelf,
    waiting.map(l => el("div", { className: "line" }, el("time", {}, `Posted ${l.sent}`), "To ", link(l.to), ". No answer yet.")),
    come.map(show));
}

function sheet(l, open, answer) {
  const a = l.answer, theirs = el("article", { className: "letter-paper" }, l.paws ? pawPrints() : null, stampOn(l.came), a.returned ? null : el("p", {}, a.dear), a.lines.map(t => el("p", {}, t)), l.duck ? drawnDuck() : null,
    a.returned ? null : el("p", { className: "sign" }, `${a.close},`, el("br"), a.sign), a.ps ? el("p", {}, `P.S. ${a.ps}`) : null);
  if (!a.returned) inTheirHand(theirs, l.to.id, l.hand);
  return el("div", { className: "opened" }, l.mine ? el("p", { className: "youput" }, el("span", { className: "quiet" }, `You wrote, on ${l.sent}: `), l.mine) : null, theirs,
    l.replies.length ? el("div", { className: "sendback" }, el("h4", {}, "What will you say?"), l.replies.map(r => el("button", { className: "action plain", onclick: (e) => { e.target.disabled = true; answer(l, r.key).catch(() => {}); } }, r.label))) : null,
    el("div", { className: "whofrom" }, a.returned ? null : smallFace(l.to), el("p", { className: "quiet" }, l.mine ? "" : `${l.asked} `, el("button", { className: "link", onclick: () => open(l) }, "Fold it up"), a.returned ? null : link({ id: l.to.id, name: `See ${l.to.name}` }))));
}
