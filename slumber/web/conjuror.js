/* The conjuror: five tricks that really work. They're done to you, and then you do them to somebody else (see slumber/conjuror.py). */
"use strict";

let conjuringNow = { trick: "", mode: "watch" };          // which trick, and whether you are watching it, being told about it, or doing it
const PLAINSUIT = ["♣", "♦", "♥", "♠"], RANKNAMES = ["ace", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "jack", "queen", "king"], SUITNAMES = ["clubs", "diamonds", "hearts", "spades"];
const cardCalled = (card) => `the ${RANKNAMES[card % 13]} of ${SUITNAMES[Math.floor(card / 13)]}`;
/* One card, as a picture. Without a number, it's face down. */
function cardPicture(card, size = 1) {
  const pic = el("canvas", { width: 80 * size, height: 110 * size, role: "img", "aria-label": card === null ? "A card, face down" : cardCalled(card) }), c = pic.getContext("2d"), paint = () => { c.setTransform(2 * size, 0, 0, 2 * size, 0, 0); c.clearRect(0, 0, 40, 55); drawCard(c, 19.6, 26.6, card); };
  pic.style.width = `${40 * size}px`; paint(); if (document.fonts) document.fonts.ready.then(paint); return pic;
}
/* The whole pack, laid out in suits. */
function wholePack(pressed, gone, press) {
  return el("div", { className: "wholepack" }, [...Array(52)].map((_, card) => { const b = el("button", { className: [1, 2].includes(Math.floor(card / 13)) ? "redsuit" : "", disabled: gone.includes(card), "aria-label": cardCalled(card), "aria-pressed": String(pressed.includes(card)), onclick: () => press(card) }, FACES[card % 13], `${PLAINSUIT[Math.floor(card / 13)]}\uFE0E`); b.dataset.card = card; return b; }));
}
function tileFloor(tiles, side, press, mark = -1) {
  const floor = el("div", { className: "tilefloor" }, tiles.map((dark, i) => { const b = el("button", { className: `${dark ? "dark" : ""}${i === mark ? " found" : ""}`, disabled: !press, "aria-label": `Row ${Math.floor(i / side) + 1}, ${i % side + 1} along, ${dark ? "dark" : "light"}`, onclick: () => press(i) }); return b; })); floor.style.gridTemplateColumns = `repeat(${side}, 1fr)`; return floor;
}
const numberCard = (list, tick = null) => el("div", { className: `numbercard${tick === null ? "" : tick ? " yes" : " no"}` }, tick === null ? null : el("b", { role: "img", "aria-label": tick ? "Yes" : "No" }, tick ? "✓" : "✗"), el("div", {}, list.map(n => el("span", {}, String(n)))));

async function drawConjuror(said = "") {
  const d = await get("conjuror"), entering = tab !== "conjuror"; tab = "conjuror"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  if (!conjuringNow.trick) conjuringNow = d.turn ? { trick: d.turn.trick, mode: "do" } : { trick: (d.tricks.find(one => !one.learned) || d.tricks[0]).id, mode: "watch" };
  const n = d.tricks.findIndex(one => one.id === conjuringNow.trick), one = d.tricks[n], mode = conjuringNow.mode, turn = d.turn && d.turn.trick === one.id ? d.turn : null, learned = d.tricks.filter(t => t.learned).length;
  const to = (trick, how) => { conjuringNow = { trick, mode: how }; drawConjuror().then(() => { const b = [...content.querySelectorAll(".chapters [aria-pressed=true]")][how === "watch" ? 0 : 1]; if (b) b.focus({ preventScroll: true }); }).catch(() => {}); };
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said), area = el("div", { className: "conjuring" }), button = (text, onclick, plain) => el("button", { className: `action${plain ? " plain" : ""}`, onclick }, text), tell = (text) => { says.textContent = text; says.hidden = !text; };
  const ask = async (body) => { const got = await post("conjuror", body).catch(() => ({ ok: false, said: "Somebody has knocked the table. Try again." })); if (!area.isConnected || tab !== "conjuror") return null; if (!got.ok) { tell(got.said); return null; } tell(""); return got; };
  const put = (...what) => { const mine = area.contains(document.activeElement); area.replaceChildren(...what.flat().filter(Boolean)); if (mine) { const b = area.querySelector("button:not([disabled]), input"); if (b) b.focus({ preventScroll: true }); } };
  // They've got it, or at any rate they've said something
  const reveal = (...what) => { put(...what, el("div", { className: "row" }, button("Again", () => watch[one.id](), true), button("How it’s done", () => to(one.id, "how")))); if (sound.on && sound.audio) sound.crowd(); };
  const voice = (text) => el("p", { className: "spokenby" }, `“${text}” says ${d.name}.`);
  const threePiles = (piles, label, press) => el("div", { className: "threepiles" }, piles.map((pile, i) => el("div", {}, el("div", { className: "pileofcards" }, pile.map(card => cardPicture(card, 1.5))), button(label(i), () => press(i), true)))), NTH = ["first", "second", "third"];
  const watch = {
    six() {
      const told = []; const next = () => { if (told.length === 6) return ask({ do: "show", trick: "six", told }).then(got => got ? reveal(voice(`It’s ${got.answer},`)) : watch.six()); const yes = (is) => () => { told.push(is); next(); }; put(el("p", { className: "quiet" }, `Card ${told.length + 1} of 6. Is your number on it?`), numberCard(d.cards[told.length]), el("div", { className: "row" }, button("Yes", yes(1)), button("No", yes(0)))); }; next();
    },
    piles() {
      const told = []; const next = (piles) => put(el("p", { className: "quiet" }, told.length ? `They’ve been picked up, and dealt out again. Which pile is it in ${told.length === 2 ? "this time, which is the last" : "now"}?` : "Choose a card, and remember it. Which pile is it in?"), threePiles(piles, (i) => `The ${NTH[i]}`, async (i) => { const got = await ask({ do: "show", trick: "piles", told: [...told, i] }); if (!got) return; told.push(i); if (got.piles) next(got.piles); else reveal(voice(`It’s ${cardCalled(got.answer)},`), el("div", { className: "shown" }, cardPicture(got.answer, 2.4))); })); next(d.piles);
    },
    nines() {
      const box = el("input", { type: "text", inputMode: "numeric", maxLength: 4, autocomplete: "off", placeholder: "for instance, 375", "aria-label": "The figures that are left" }), go = async () => { const got = await ask({ do: "show", trick: "nines", told: box.value.replace(/\D/g, "") }); if (got) reveal(voice(`You crossed out a ${got.answer},`)); }; box.onkeydown = (e) => { if (e.key === "Enter") go(); };
      put(box, el("div", { className: "row" }, button("Those are what’s left", go)), el("p", { className: "small quiet" }, "If you haven’t got a pencil: 7,351 mixed up could be 1,573. Take one from the other, and it’s 5,778."));
    },
    five() {
      let mine = []; const next = () => put(el("p", { className: "quiet" }, mine.length < 5 ? `Choose ${["five cards", "four more", "three more", "two more", "one more"][mine.length]}.` : `That’s five. ${d.name} is looking the other way.`), wholePack(mine, [], (card) => { if (mine.includes(card)) mine = mine.filter(q => q !== card); else if (mine.length < 5) mine.push(card); next(); const b = area.querySelector(`[data-card="${card}"]`); if (b) b.focus({ preventScroll: true }); }),
        el("div", { className: "row" }, el("button", { className: "action", disabled: mine.length < 5, onclick: go }, "Hand them over"), button("Deal me five", () => { mine = []; while (mine.length < 5) { const card = Math.floor(Math.random() * 52); if (!mine.includes(card)) mine.push(card); } next(); }, true)));
      const go = async () => { const got = await ask({ do: "show", trick: "five", told: mine }); if (!got) return; const line = el("div", { className: "shown" }); put(el("p", { className: "quiet" }, "One at a time, and not a word."), line); for (const card of got.shown) { if (!calm) await new Promise(go => setTimeout(go, 650)); if (!line.isConnected) return; line.append(cardPicture(card, 1.8)); if (sound.on && sound.audio) sound.clack(); } if (!calm) await new Promise(go => setTimeout(go, 1100)); if (!line.isConnected) return; line.append(cardPicture(got.answer, 1.8)); reveal(line, voice(`And the other one is ${cardCalled(got.answer)},`)); }; next();
    },
    tiles() {
      let tiles = [...Array(d.side ** 2)].map(() => Math.random() < .5 ? 1 : 0); const press = (i) => { tiles[i] ^= 1; next(); area.querySelectorAll(".tilefloor button")[i].focus({ preventScroll: true }); };
      const next = () => put(tileFloor(tiles, d.side, press), el("div", { className: "row" }, button("That’s a proper muddle", async () => { const got = await ask({ do: "show", trick: "tiles", told: tiles }); if (!got) return; const all = got.tiles, side = d.side + 1; put(voice("There. That’ll make it harder. I’m not looking. Turn one over,"), tileFloor(all, side, async (i) => { all[i] ^= 1; const found = await ask({ do: "show", trick: "tiles", told: all }); if (found) reveal(voice("It was that one,"), tileFloor(all, side, null, found.answer)); })); }))); next();
    },
  };
  const answer = async (what) => { const got = await ask({ do: "answer", trick: one.id, answer: what }); if (!got) return; if (sound.on && sound.audio) got.won ? sound.crowd() : sound.plop(); await drawConjuror(got.said); const line = content.querySelector(".answer"); if (line) line.scrollIntoView({ block: "nearest" }); };
  const perform = {
    six() { const box = el("input", { type: "text", inputMode: "numeric", maxLength: 2, autocomplete: "off", "aria-label": "The number" }), go = () => { if (/^\d+$/.test(box.value.trim())) answer(Number(box.value)); else tell("Say a number."); }; box.onkeydown = (e) => { if (e.key === "Enter") go(); }; put(el("div", { className: "numbercards" }, d.cards.map((list, i) => numberCard(list, Boolean(turn.told[i])))), box, el("div", { className: "row" }, button("You’re thinking of that", go))); },
    piles() {
      if (turn.told) return put(el("p", {}, el("b", {}, `“It’s in the ${NTH[turn.pile]} pile,”`), ` says ${turn.who}. Pick them up. Which one goes in the middle?`), threePiles(turn.told, (i) => `The ${NTH[i]}`, async (i) => { if (await ask({ do: "gather", middle: i })) { if (sound.on && sound.audio) sound.clack(); await drawConjuror(); const b = content.querySelector(".conjuring button"); if (b) b.focus({ preventScroll: true }); } }), el("p", { className: "quiet" }, `That will be ${["once", "twice", "three times"][turn.times]}, out of three.`));
      put(el("p", {}, "Here they are, face down, from the top of the pack to the bottom. Turn one over."), el("div", { className: "backsup" }, [...Array(21)].map((_, i) => el("button", { "aria-label": `Card ${i + 1}`, onclick: () => answer(i) }, cardPicture(null, 1), String(i + 1)))));
    },
    nines() { put(el("p", { className: "bigfigures", "aria-label": turn.told.join(", ") }, turn.told.map(n => el("span", {}, String(n)))), el("div", { className: "row" }, [...Array(9)].map((_, i) => button(String(i + 1), () => answer(i + 1), true)))); },
    five() { put(el("div", { className: "shown" }, turn.told.map(card => cardPicture(card, 1.8))), wholePack([], turn.told, answer)); },
    tiles() { put(tileFloor(turn.told, d.side + 1, answer)); },
  };
  const begin = async () => { if (await ask({ do: "begin", trick: one.id })) { await drawConjuror(); const b = content.querySelector(".conjuring button, .conjuring input"); if (b) b.focus({ preventScroll: true }); } };
  const words = mode === "watch" ? one.see : mode === "do" ? turn ? one.do : "" : ""; if (mode === "watch") watch[one.id](); else if (mode === "do") turn ? perform[one.id]() : put(el("div", { className: "row" }, button(said ? "Do it to somebody else" : "Find somebody", begin)));
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The conjuror"), el("p", {}, link({ id: d.person, name: d.name }), " knows five tricks. They’re all real, and ", el("b", {}, "you can do them yourself, at home,"), " to somebody who isn’t in a computer."),
    el("div", { className: "row chapters", role: "group", "aria-label": "Which trick" }, d.tricks.map((t) => el("button", { className: "action plain small", "aria-pressed": String(t.id === one.id), onclick: () => to(t.id, t.id === one.id ? mode : "watch") }, `${t.name}${t.learned ? " ✓" : ""}`))),
    el("h3", { className: "gap" }, one.name), el("div", { className: "row chapters", role: "group", "aria-label": "What to do with it" }, [["watch", "Watch it"], ["how", "How it’s done"], ["do", "Do it yourself"]].map(([key, text]) => el("button", { className: "action plain small", "aria-pressed": String(key === mode), onclick: () => to(one.id, key) }, text))),
    mode === "how" ? [one.how.map(text => el("p", { className: "itsdone" }, text)), one.id === "six" ? [el("p", { className: "quiet" }, "These are the cards, if you’d like to copy them out."), el("div", { className: "numbercards" }, d.cards.map(list => numberCard(list)))] : null] : [words ? el("p", { className: "trickwords" }, mode === "watch" ? `“${words}”` : words) : null, says, mode === "do" && !turn && !said ? el("p", {}, one.learned ? "You’ve done this one, and it worked. There’s always somebody else." : "Once you know how it’s done, there’s somebody at the next table who’d like to see it.") : null, area],
    el("p", { className: "quiet gap" }, learned === d.tricks.length ? "You can do all five, and there’s a gold star for it." : `You can do ${NUMBERED[learned] === "no" ? "none" : NUMBERED[learned]} of the five so far.`));
}
