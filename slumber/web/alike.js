/* Ten questions, and then you find out which of them you are (see slumber/alike.py). */
"use strict";

/* Your answers so far, so that you can go and meet somebody and then come back. */
const alikeSoFar = [];

/* Something to keep: a picture of who you are, and what else there is in you. */
function alikeCard(p, r) {
  const card = el("canvas", { width: 1500, height: 900, className: "bench theircard", role: "img", "aria-label": `A card with a picture of ${p.name} on it. It says that you’re mostly ${r.first}, with a bit of ${r.bit.first} and a pinch of ${r.pinch.first}.` }), c = card.getContext("2d");
  c.fillStyle = "#f6f0df"; c.fillRect(0, 0, 1500, 900); c.imageSmoothingQuality = "high"; c.drawImage(likenessOf({ ...p, thinking: null }), 44, 44, 1412, 569); c.strokeStyle = INK; c.lineWidth = 4; c.strokeRect(44, 44, 1412, 569);
  const say = (text, y, size, colour, slope = "") => { do c.font = `${slope} ${size--}px Fell, Georgia, serif`; while (c.measureText(text).width > 1400); c.textAlign = "center"; c.fillStyle = colour; c.fillText(text, 750, y); };
  say(`I’m ${p.name}`, 712, 92, "#233f3a"); say(`with a bit of ${r.bit.first}, and a pinch of ${r.pinch.first}`, 782, 50, "#2c3f6b", "italic"); say(`The village of ${world.names.village}`, 854, 36, "#8a5a35"); return card;
}

async function drawAlike() {
  const d = await get("alike"), entering = tab !== "alike", picked = alikeSoFar; tab = "alike"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = () => [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Which of us are you?")];
  const ask = (move) => {
    const n = picked.length, q = d.questions[n], heading = el("h3", { tabIndex: -1 }, q.text);
    fill(...head(), el("p", { className: "quiet" }, "Ten questions. There aren’t any right answers, and nobody in the village will be told. You can do it again for anybody else who’s in the room."),
      el("div", { className: "line asked alikeasks" }, faceButton(q.who), el("div", {}, heading, el("p", { className: "quiet" }, "What would you do?"))),
      el("div", { className: "alikeanswers" }, q.answers.map((answer, i) => el("button", { className: "action plain", onclick: () => { picked.push(i); if (picked.length < d.questions.length) ask(true); else tell().catch(() => {}); } }, cap1(answer)))),
      el("div", { className: "row gap" }, el("span", { className: "quiet" }, `${n + 1} of ${d.questions.length}`), n ? el("button", { className: "link", onclick: () => { picked.pop(); ask(true); } }, "The one before") : null));
    if (move) heading.focus({ preventScroll: true });
  };
  const tell = async () => {
    const r = await get(`alike?answers=${picked.join("")}`), p = await get(`person?id=${r.id}`); try { await Promise.all([document.fonts.load("40px Fell"), document.fonts.load("italic 40px Fell")]); } catch { /* It'll be in another sort of writing. */ } if (tab !== "alike" || chosen || picked.length < d.questions.length) return;
    const card = alikeCard(p, r), heading = el("h2", { className: "gap", tabIndex: -1 }, `You’re ${p.name}`), said = el("p", { className: "quiet", role: "status" });
    fill(el("button", { className: "link", onclick: goBack }, "Back"), heading, card,
      r.why.map(w => el("p", { className: "alikewhy" }, `${w.when}, you’d ${w.you}. ${r.first} ${w.hobby ? `likes ${w.hobby}` : w.them}.`)), r.why.length ? null : el("p", {}, `It’s hard to say why. It’s something about the way that you both hold a cup.`),
      el("p", {}, "There’s a bit of ", link(r.bit), " in you as well, and a pinch of ", link(r.pinch), "."), el("p", {}, "You’re nothing like ", link(r.least), `, who ${r.least.them}. You might want to sit at different tables.`),
      el("div", { className: "row gap" }, el("button", { className: "action", onclick: () => showPerson(r.id) }, `Go and meet ${r.first}`), el("button", { className: "action plain", onclick: () => { el("a", { download: `I’m ${p.name}.png`, href: card.toDataURL("image/png") }).click(); said.textContent = "It’s in your Downloads folder."; } }, "Save the picture"),
        el("button", { className: "action plain", onclick: () => { picked.length = 0; content.scrollTop = 0; ask(true); } }, "Somebody else’s turn")), said);
    content.scrollTop = 0; heading.focus({ preventScroll: true });
  };
  if (picked.length < d.questions.length) ask(false); else await tell();
}
