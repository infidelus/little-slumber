/* The seating plan for the supper in the hall. supper.py knows what everybody wants. Click on a person, and then on a chair. */

function cardOf(p) {
  const pic = el("canvas", { width: 88, height: 80, "aria-hidden": "true" }), c = pic.getContext("2d"), old = pen; c.scale(2, 2); c.translate(22, 50); c.scale(2.35, 2.35); if (p.height === "tall") c.translate(0, 2); pen = c;
  try { drawFigure({ ...sitter(p), hat: p.hat }, 0); } finally { pen = old; } return pic;
}

/* The table, the people who are still standing, and what they all want. `send` tells the village, and comes back with how things are now.
 * Anybody in `fixed` has their chair already, and is not going to move. */
function layPlaces(d, { send, fixed = [] }) {
  let picked = null; const table = el("div", { className: "longtable" }), waiting = el("div", { className: "standing" }), wants = el("div"), says = el("p", { className: "answer", role: "status" }), tools = el("div", { className: "row" }), cards = new Map();
  const person = (id) => d.guests.find(g => g.id === id), face = (id) => { if (!cards.has(id)) cards.set(id, cardOf(person(id))); return cards.get(id); };
  const chair = (n) => `${n < 5 ? "on the radiator side" : "away from the radiator"}, ${["at the hatch end", "one from the hatch", "in the middle", "one from the door", "at the door end"][n % 5]}`;
  const feeling = (id) => { const mine = d.wishes.filter(w => w.who === id); return mine.some(w => w.kept === false) ? "cross" : mine.length && mine.every(w => w.kept) ? "happy" : ""; };
  const tell = (t) => { says.textContent = t || (d.begun ? "Shh. Somebody is about to say grace." : "Click on a person, and then on a chair. Green means that they are happy."); };
  const move = async (who, seat) => { const got = await send({ do: "sit", who, seat }).catch(() => ({ ok: false, said: "Somebody has walked off with the pencil. Try again." })); if (got.ok) d = got.now; else tell(got.said); picked = null; show(); if (!got.ok) return;
    const left = d.seats.filter(s => !s).length, cross = d.wishes.filter(w => w.kept === false).length; tell(left ? "" : cross ? `Everybody has a chair. There ${cross === 1 ? "is one complaint" : `are ${cross} complaints`}.` : "Everybody has a chair, and nobody has a word to say about it. Leave it exactly like that."); };
  const press = (id, seat) => { if (d.begun) return tell("They have all sat down. It is too late to move anybody now."); if (id && fixed.includes(id)) return tell(`${person(id).first} is staying there. It was all in the vows.`); if (picked === null) { if (!id) return tell("Choose somebody first, and then their chair."); picked = id; tell(`Where would you like ${person(id).first}?`); return show(); } if (picked === id) { picked = null; tell(""); return show(); } if (seat === null) { picked = id; tell(`Where would you like ${person(id).first}?`); return show(); } return move(picked, seat); };
  const place = (id, seat) => el("button", { className: `place ${id ? feeling(id) : "empty"}`, "data-at": seat === null ? id : `seat${seat}`, "aria-pressed": String(Boolean(id) && picked === id), "aria-label": id ? `${person(id).name}${seat === null ? ", standing" : `, ${chair(seat)}`}${{ cross: ", not happy", happy: ", happy" }[feeling(id)] || ""}` : `An empty chair, ${chair(seat)}`, onclick: () => press(id, seat) }, id ? [face(id), el("span", {}, person(id).first)] : el("span", {}, "\u00a0"));
  function show() {
    const on = document.activeElement && content.contains(document.activeElement) ? document.activeElement.dataset.at : null;
    const about = picked && new Set([picked, ...d.wishes.filter(w => w.who === picked).flatMap(w => w.others)]);
    table.replaceChildren(el("div", { className: "warmside" }, "The radiator"), ...[0, 1, 2, 3, 4].map(n => place(d.seats[n], n)), el("div", { className: "cloth" }, el("span", {}, "The hatch"), el("span", {}, "The door")), ...[5, 6, 7, 8, 9].map(n => place(d.seats[n], n)));
    const up = d.guests.filter(g => !d.seats.includes(g.id)); waiting.replaceChildren(...up.map(g => place(g.id, null))); waiting.hidden = !up.length;
    wants.replaceChildren(...d.guests.map(g => { const mine = d.wishes.filter(w => w.who === g.id); return mine.length ? el("div", { className: "line want" + (about && about.has(g.id) ? " chosen" : "") }, mine.map((w, i) => el("p", { className: w.kept === null ? "" : w.kept ? "kept" : "broken" }, i ? el("span", {}, `Also, ${g.first} `) : el("b", {}, g.first + " "), w.text, el("i", {}, w.kept === null ? "" : w.kept ? " Yes." : " No.")))) : null; }).filter(Boolean));
    tools.replaceChildren(...(d.begun ? [] : [picked && d.seats.includes(picked) ? el("button", { className: "action plain", "data-at": "up", onclick: () => move(picked, null) }, `Ask ${person(picked).first} to stand up`) : null, d.seats.some(s => s && !fixed.includes(s)) ? el("button", { className: "action plain", "data-at": "clear", onclick: async () => { const got = await send({ do: "clear" }); if (got.ok) d = got.now; tell(got.ok ? "" : got.said); picked = null; show(); } }, "Start again") : null].filter(Boolean)));
    if (on) { const same = content.querySelector(`[data-at="${on}"]`); if (same) same.focus(); }
  }
  tell(""); show(); return { table, wants, tell, parts: [table, waiting, says, tools], busy: () => picked !== null };
}

async function drawSupper(said = "") {
  const d = await get("supper"), entering = tab !== "supper"; tab = "supper"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const top = !d.guests.length ? "There are not enough people in the village to make up a table." : d.begun ? `${d.name} has started. They are on the soup.` : `${d.name} is ${["this evening", "tomorrow evening"][d.ahead] || `on ${d.day}`}. Ten people are coming, and all of them have had a word with you about it.`;
  const plan = d.guests.length ? layPlaces(d, { send: async (body) => { const got = await post("supper", body); return { ...got, now: got }; } }) : null, before = el("div", {}, (d.past.length ? [el("h3", {}, "How the last ones went"), ...d.past.map(p => el("details", {}, el("summary", {}, `${p.name}, ${p.day}: ${p.kept === p.of ? "everybody was happy" : `${p.kept} wishes out of ${p.of}`}`), p.planned ? null : el("p", {}, "There was no plan. They sat in alphabetical order."), p.notes.length ? p.notes.map(n => el("p", {}, n)) : el("p", {}, "There is nothing to report. It was lovely.")))] : []));
  if (said && plan) plan.tell(said);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The seating plan"), el("p", { className: "quiet" }, top), plan ? [plan.parts, el("h3", {}, "What they said"), plan.wants] : null, before);
  // The village goes on while you are thinking, and in the end they come in and sit down.
  const began = JSON.stringify([d.day, d.begun, d.ahead]); const watch = setInterval(async () => { if (!before.isConnected) return clearInterval(watch); if (plan && plan.busy()) return; const now = await get("supper").catch(() => null); if (now && before.isConnected && tab === "supper" && JSON.stringify([now.day, now.begun, now.ahead]) !== began) { clearInterval(watch); drawSupper().catch(() => {}); } }, 2500);
}
