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

const letterDraft = { to: "", topic: "how", about: "" };
async function writeTo(id) { letterDraft.to = id; await drawLetters(); content.querySelector(".writing select")?.focus(); }

async function drawLetters(said) {
  const d = await get("letters"), entering = tab !== "letters"; tab = "letters"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const free = d.people.filter(p => !p.no); if (!d.people.some(p => p.id === letterDraft.to)) letterDraft.to = (free[0] || d.people[0]).id;
  const pick = (list, key, label, change = () => {}) => el("select", { "aria-label": label, onchange: (e) => { letterDraft[key] = e.target.value; change(); } }, list.map(o => el("option", { value: o.id ?? o.key, selected: (o.id ?? o.key) === letterDraft[key] }, o.name ?? o.label)));
  const reason = el("p", { className: "answer", role: "status" }), send = el("button", { className: "action", onclick: async () => {
    send.disabled = true; const got = await post("letters", { do: "write", to: letterDraft.to, topic: letterDraft.topic, about: letterDraft.about }).catch(() => ({ said: "The post box is stuck." })); await drawLetters(got.said);
  } }, "Post it");
  if (!letterDraft.about || letterDraft.about === letterDraft.to) letterDraft.about = d.everybody.find(p => p.id !== letterDraft.to).id;
  const about = el("label", {}, "Who do you mean?", pick(d.everybody, "about", "Who you are asking about"));
  const check = () => { about.hidden = letterDraft.topic !== "neighbour"; const no = d.people.find(p => p.id === letterDraft.to).no; send.disabled = !!no; reason.textContent = said ? said : no ? no[0].toUpperCase() + no.slice(1) + "." : `The answer should come on ${d.next}, with the post.`; };
  const form = el("div", { className: "writing" }, el("label", {}, "Write to", pick(d.people, "to", "Who to write to", () => { said = ""; check(); })), el("label", {}, "And", pick(d.topics, "topic", "What to say", () => { said = ""; check(); })), about, el("div", { className: "row" }, send), reason); check();
  const open = async (l) => { if (!l.read) { await post("letters", { do: "read", id: l.id }).catch(() => {}); state.post = Math.max(0, state.post - 1); } opened = opened === l.id ? 0 : l.id; await drawLetters(said); };
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The post"),
    el("p", { className: "quiet" }, "Write to anybody you like. They will write back by the next post", d.postie ? [", which is brought by ", link(d.postie)] : "", ". There is none on a Sunday."), form,
    d.letters.length ? el("h3", {}, "Your letters") : null,
    d.letters.map(l => !l.answer ? el("div", { className: "line" }, el("time", {}, `Posted ${l.sent}`), "To ", link(l.to), ". No answer yet.") : l.id === opened ? sheet(l, open)
      : el("button", { className: "unopened" + (l.read ? " slit" : ""), onclick: () => open(l) }, stampOn(l.came), l.answer.returned ? [el("s", {}, l.to.name), el("b", {}, "Return to sender")] : [el("b", {}, "You,"), el("span", {}, world.names.village)], el("small", {}, `${l.answer.returned ? `Your letter to ${l.to.name}, returned` : `From ${l.to.name}`}. Came ${l.came}.${l.read ? "" : " Not opened yet."}`))));
}
let opened = 0;

function sheet(l, open) {
  const a = l.answer;
  return el("div", {}, el("article", { className: "letter-paper" }, l.paws ? pawPrints() : null, stampOn(l.came), a.returned ? null : el("p", {}, a.dear), a.lines.map(t => el("p", {}, t)), l.duck ? drawnDuck() : null,
    a.returned ? null : el("p", { className: "sign" }, `${a.close},`, el("br"), a.sign), a.ps ? el("p", {}, `P.S. ${a.ps}`) : null),
    el("p", { className: "quiet" }, l.asked, " ", el("button", { className: "link", onclick: () => open(l) }, "Fold it up"), " ", l.answer.returned ? null : link({ id: l.to.id, name: `See ${l.to.name}` })));
}
