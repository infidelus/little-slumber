/* The guessing game: twenty people on twenty cards. slumber/guessing.py knows which one they have chosen, and isn't saying. */
"use strict";

const ASKING_ABOUT = [["Coat", "coat-"], ["Hat", "hat-"], ["And", ""]], ASK_SHORT = { "hat-cap": "flat cap", "hat-bobble": "bobble hat", "hat-straw": "straw hat", "hat-none": "no hat", child: "under sixteen", forty: "over forty", seventy: "over seventy", dog: "a dog", married: "married", job: "a job here", early: "name from A to H", late: "name from P to Z" };
let guessAt = "", guessWas = { n: -1, up: new Set() };
async function drawGuessing(said = "") {
  const d = await get("guessing"), entering = tab !== "guessing"; tab = "guessing"; chosen = null; if (entering) { content.scrollTop = 0; guessAt = ""; } for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const g = d.game, on = g && !g.done, head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The guessing game")];
  const send = async (body) => { const got = await post("guessing", body).catch(() => ({ ok: false, said: "Somebody has sat on the cards. Try again." })); if (tab !== "guessing") return; if (got.ok) { guessAt = ""; if (sound.on && sound.audio) (body.do === "ask" || body.do === "guess") ? sound.clack() : sound.rap(); } await drawGuessing(got.ok ? "" : got.said); };
  const tally = d.won + d.lost ? el("p", { className: "quiet gap" }, `You have won ${d.won} and lost ${d.lost}.${d.won < d.need ? " Winning five would get you a gold star." : ""}`) : null;
  const offers = [el("h3", { className: "gap" }, g ? "Another game" : "Who wants a game"), el("div", { className: "row" }, d.there.map(p => el("button", { className: "action plain", onclick: () => send({ do: "start", with: p.id }) }, `${p.name}, ${p.age}`)))];
  if (!g) return fill(head, said ? el("p", { className: "answer", role: "status" }, said) : null, el("p", {}, "There are twenty people on twenty little cards, and all of them live here. You choose one, and so does somebody else. Then you take turns to ask about it: is it a red coat, is there a dog? ", el("b", {}, "The first to say the right name has won.")), offers, tally);

  const fresh = guessWas.n === g.n - 1 ? guessWas.up : null; guessWas = { n: g.n, up: new Set(g.cards.filter(p => p.up).map(p => p.id)) };
  const facts = (p) => [p.age, p.dog ? "dog" : "", p.married ? "married" : "", p.job ? "job" : ""].filter(Boolean).join(", "), board = el("div", { className: "facecards" });
  const deal = (focus = "") => {
    board.replaceChildren(...g.cards.map(p => {
      const face = el("canvas", { width: 120, height: 108, "aria-hidden": "true" }), c = face.getContext("2d"); c.scale(2, 2); c.translate(30, 49); figureOn(c, sitter({ ...p, activity: "", inside: "" }), 2);
      const down = !p.up && !(g.done && p.id === g.secret), can = on && (!g.mine || p.up), key = `facecard${down ? " facedown" : ""}${down && fresh && fresh.has(p.id) && !calm ? " falling" : ""}${g.done && p.id === g.secret ? " itwas" : ""}`;
      return el(can ? "button" : "div", { className: key, "data-id": p.id, ...(can ? { "aria-pressed": String(guessAt === p.id), "aria-label": `${p.name}: ${p.coat} coat, ${p.hat}, ${facts(p)}`, onclick: () => { guessAt = guessAt === p.id ? "" : p.id; deal(p.id); } } : down ? { "aria-label": `${p.first}, turned down`, role: "img" } : {}) }, face, el("b", {}, p.first), el("small", {}, facts(p)));
    })); const who = g.cards.find(p => p.id === guessAt);
    choice.replaceChildren(...(!on ? [] : !g.mine ? [el("button", { className: "action", disabled: !who, onclick: () => send({ do: "choose", card: guessAt }) }, who ? `${who.first} will be mine` : "Choose somebody")] : who ? [el("button", { className: "action", onclick: () => send({ do: "guess", card: guessAt }) }, `I think that it’s ${who.first}`)] : []));
    if (focus) board.querySelector(`[data-id="${focus}"]`).focus({ preventScroll: true });
  };
  const choice = el("div", { className: "row gap guesschoice" }), mine = g.cards.find(p => p.id === g.mine);
  const line = (l) => el("div", { className: `asked${l.you ? " byyou" : ""}` }, el("b", {}, l.you ? "You: " : `${g.first}: `), l.text, " ", el("b", { className: "reply" }, `${l.answer}.`), l.gone && l.you ? ` ${l.gone === 1 ? "One card" : `${l.gone} cards`} down.` : "");
  const asks = on && g.mine ? el("div", { className: "askings" }, ASKING_ABOUT.map(([name, start]) => [name, g.asks.filter(q => q.use && (start ? q.key.startsWith(start) : !q.key.includes("-")))]).filter(([, some]) => some.length).map(([name, some]) => el("div", { role: "group", "aria-label": name }, el("span", {}, name), some.map(q => el("button", { title: q.text, "aria-label": q.text, onclick: () => send({ do: "ask", key: q.key }) }, ASK_SHORT[q.key] || q.key.split("-")[1]))))) : null;
  const last = g.log.length ? el("div", { className: "askedlog", role: "status" }, g.log.slice(-2).map(line)) : null;
  deal();
  fill(head, said || g.said ? el("p", { className: "answer", role: "status" }, said || g.said) : null, last,
    on ? el("p", {}, g.mine ? [`${g.left === 1 ? "There is only one left" : `There are ${g.left} left`}, and ${g.first} has ${g.theirs === 1 ? "one" : g.theirs} left. `, el("b", {}, g.asks.some(q => q.use) ? "Ask something, or click on a card to say who it is." : "Click on a card, and say who it is."), ` Yours is ${mine.first}.`] : el("b", {}, `Choose somebody for ${g.first} to guess.`)) : null,
    asks, g.done ? offers : null, choice, board, on ? el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: () => send({ do: "stop" }) }, "Put the cards away")) : null, tally);
}
