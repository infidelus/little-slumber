/* Valentine's Day: six cards with no names on, and one of your own. valentines.py knows who sent them, and it isn't saying. */
"use strict";

let pinkPost = { year: 0, where: Array(6).fill(""), at: 0 }, ownVerse = null;

/* The front of a card. Somebody has tried hard with all of them. */
function valentineFront(design, wide = 92) {
  const W = 92, H = 106, pic = el("canvas", { width: W * 2, height: H * 2, "aria-hidden": "true" }), c = pic.getContext("2d"); pic.style.width = wide + "px"; c.scale(2, 2); c.lineCap = c.lineJoin = "round"; c.strokeStyle = INK;
  const shape = (tint, d, w = 1.8) => { const p = new Path2D(d); c.fillStyle = tint; c.fill(p); c.lineWidth = w; if (w) c.stroke(p); }, heart = (x, y, k, tint = "#b8412f", w = 1.6) => { c.save(); c.translate(x, y); c.scale(k, k); shape(tint, "M0 9C-14 -1 -10 -12 -4.5 -11C-1.5 -10.6 0 -8 0 -6C0 -8 1.5 -10.6 4.5 -11C10 -12 14 -1 0 9Z", w / k); c.restore(); }, dot = (x, y, r = 1.5, tint = INK) => { c.fillStyle = tint; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }, line = (d, w = 1.6) => { c.lineWidth = w; c.stroke(new Path2D(d)); };
  c.fillStyle = { heart: "#f6d6d2", ducks: "#cfe3e2", potato: "#f5e6b8", snail: "#dde8c4", flowers: "#f3ead2", cat: "#ead5e4" }[design]; c.fillRect(0, 0, W, H); c.lineWidth = 1.2; c.globalAlpha = .45; c.setLineDash([3, 3]); c.strokeRect(5, 5, W - 10, H - 10); c.setLineDash([]); c.globalAlpha = 1;
  if (design === "heart") { heart(46, 55, 2.9); c.fillStyle = "#e58a7c"; c.beginPath(); c.ellipse(32, 38, 4, 7, .6, 0, 7); c.fill(); }
  if (design === "ducks") for (const s of [-1, 1]) { c.save(); c.translate(46, 0); c.scale(s, 1); shape(s < 0 ? "#fffaf0" : "#b98a4a", "M7 70Q10 57 17 56Q22 63 36 58Q36 76 21 77Q9 78 7 70Z"); shape(s < 0 ? "#fffaf0" : "#3f6b4d", "M8 60A7.5 7.5 0 1 1 18 60Q15 64 9 63Z"); shape("#e0a83c", "M6 54L0 57L7 59Z", 1.2); dot(11, 53); c.restore(); }
  if (design === "ducks") { heart(46, 30, 1); line("M14 84Q22 80 30 84T46 84T62 84T78 84", 1.3); }
  if (design === "potato") { shape("#c79a62", "M22 52C20 32 40 26 49 34C66 26 78 42 70 58C66 76 48 88 36 78C26 72 23 62 22 52Z"); for (const [x, y] of [[32, 46], [60, 62], [44, 74], [62, 42]]) line(`M${x} ${y}q2 2 4 0`, 1.3); dot(40, 53, 1.9); dot(54, 53, 1.9); line("M42 61Q47 66 52 61"); heart(46, 19, .7); }
  if (design === "snail") { shape("#e8c9a0", "M14 78Q14 70 24 71L58 71Q63 60 62 48Q66 42 72 46Q76 54 72 66Q70 79 58 80L16 80Z"); line("M65 45L62 34M71 45L74 34"); dot(62, 33, 2); dot(74, 33, 2); dot(68, 52); heart(38, 54, 2, "#c4553f"); line("M38 63Q30 56 33 51Q38 48 41 53Q41 58 37 57", 1.5); }
  if (design === "flowers") { line("M46 88L34 46M46 88L46 38M46 88L60 48"); for (const [x, y, t] of [[33, 43, "#c4553f"], [46, 33, "#e0a83c"], [61, 45, "#8d5a8a"]]) { for (let i = 0; i < 5; i++) { const a = i / 5 * 6.283; c.fillStyle = t; c.beginPath(); c.arc(x + Math.cos(a) * 6, y + Math.sin(a) * 6, 4.6, 0, 7); c.fill(); c.lineWidth = 1.1; c.stroke(); } dot(x, y, 3.8, "#fffaf0"); } shape("#b8412f", "M38 68L54 68L50 76L56 88L36 88L42 76Z", 1.5); }
  if (design === "cat") { shape("#4b4650", "M28 84Q24 58 38 54L54 54Q68 58 64 84Z"); shape("#4b4650", "M30 44L30 24L40 32Q46 30 52 32L62 24L62 44Q60 58 46 58Q32 58 30 44Z"); dot(39, 42, 2.4, "#ffd75a"); dot(53, 42, 2.4, "#ffd75a"); c.strokeStyle = "#fffaf0"; line("M43 49L46 51L49 49M46 51L46 53M26 47L36 48M66 47L56 48", 1.1); c.strokeStyle = INK; heart(46, 73, 1.05); }
  return pic;
}
function neighbourPic(p) { const pic = el("canvas", { width: 120, height: 140, "aria-hidden": "true" }), c = pic.getContext("2d"); pic.style.width = "60px"; c.scale(2, 2); c.fillStyle = "#e9d9b4"; c.fillRect(0, 0, 60, 70); c.fillStyle = "#a9c08a"; c.fillRect(0, 60, 60, 10); c.strokeStyle = "#33241a33"; c.lineWidth = 1; for (let y = 5; y < 60; y += 7) { c.beginPath(); c.moveTo(0, y + .5); c.lineTo(y % 2 ? 9 : 5, y + .5); c.stroke(); } c.translate(32, 65); figureOn(c, sitter(p), 2.2); return pic; }

async function drawValentines(said = "") {
  const d = await get("valentines"), entering = tab !== "valentines", year = new Date(state.date).getFullYear(); tab = "valentines"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, d.open ? "To whom it may concern" : "Valentine’s Day")];
  const before = d.past.length ? [el("h3", { className: "gap" }, "Other years"), d.past.map(p => el("div", { className: "line" }, el("b", {}, `${p.year}: `), p.text || (p.right === 6 ? "All six went to the right people." : p.right ? `${["", "One", "Two", "Three", "Four"][p.right]} of the six went to the right ${p.right === 1 ? "person" : "people"}.` : "None of them went to the right person.")))] : null;
  if (!d.today) return fill(head, el("p", {}, "It’s on the 14th of February. The postie always has six valentines with no names on, because you aren’t supposed to say, and somebody has to work out who they are for. You can send one yourself, too."), before);
  if (pinkPost.year !== year || pinkPost.where.some(w => w && !d.street.some(p => p.id === w))) pinkPost = { year, where: Array(6).fill(""), at: 0 };
  const failed = el("p", { className: "answer", role: "status", hidden: !said }, said), send = async (body) => { const got = await post("valentines", body).catch(() => ({ ok: false, said: "It got stuck in the letterbox. Try again." })); if (tab !== "valentines") return; if (!got.ok) { failed.hidden = false; failed.textContent = got.said; failed.scrollIntoView({ block: "nearest" }); return; } sound.on && sound.audio && sound.clack(); await drawValentines(got.said || ""); if (body.do === "deliver") content.scrollTop = 0; else content.querySelector(".answer").scrollIntoView({ block: "nearest" }); };
  const verse = (lines) => el("p", { className: "rhyme" }, lines.map(l => el("span", {}, l))), board = el("div", {});
  const table = (focus = "") => {
    const { where, at } = pinkPost, card = d.cards[at], left = where.filter(w => !w).length, whose = (id) => where.indexOf(id);
    board.replaceChildren(...[el("div", { className: "envelopes" }, d.cards.map((v, n) => el("button", { "aria-pressed": n === at, className: where[n] ? "sent" : "", "aria-label": `Card ${n + 1}${where[n] ? `, for ${d.street.find(p => p.id === where[n]).name}` : ""}`, onclick: () => { pinkPost.at = n; table("card"); } }, valentineFront(v.design, 46)))),
      el("div", { className: "valentine" }, valentineFront(card.design), verse(card.verse)), el("h3", { className: "gap" }, "Who is it for?"),
      el("div", { className: "flock" }, d.street.map(p => { const n = whose(p.id); return el("button", { className: "sheepcard", "data-id": p.id, "aria-pressed": n === at, "aria-label": `${p.name}, who is ${p.tall}, wears a ${p.coat} coat and ${p.hatted}, likes ${p.hobby} and ${p.known}${n >= 0 ? `. Has card ${n + 1}` : ""}`, onclick: () => { if (n === at) where[at] = ""; else { if (n >= 0) where[n] = ""; where[at] = p.id; const next = [1, 2, 3, 4, 5].map(k => (at + k) % 6).find(k => !where[k]); if (next !== undefined) pinkPost.at = next; } table("card"); } }, el("span", { className: "pair" }, neighbourPic(p), n >= 0 ? valentineFront(d.cards[n].design, 32) : null), el("b", {}, p.first), el("span", {}, `${{ short: "Short", middling: "Middling", tall: "Tall" }[p.tall]}. Likes ${p.hobby}, and ${p.known}`)); })),
      el("div", { className: "row gap" }, el("button", { className: "action", disabled: left > 0, onclick: () => send({ do: "deliver", where }) }, "Put them through the doors")), el("p", { className: "quiet" }, left ? `${["", "One card", "Two cards", "Three cards", "Four cards", "Five cards", "Six cards"][left]} still to go. Two of the eight won’t get anything, and will say that they don’t mind.` : "That’s all six. Once they’re through the letterbox, you can’t get them back.")]);
    if (focus) board.querySelector(".envelopes [aria-pressed=true]").focus({ preventScroll: true });
  };
  let main = null;
  if (d.open) { table(); main = [el("p", {}, "The postie has six valentines, and nobody has put a name on any of them, because you aren’t supposed to. ", el("b", {}, "Every word of the verses is true"), ", so you ought to be able to tell who they’re for."), board]; }
  else if (d.cards.length) { const right = d.cards.filter(v => v.right).length; main = [el("p", {}, right === 6 ? "Every one of them went to the right person. You ought to do this for a living." : `${["None", "One", "Two", "Three", "Four"][right]} of the six went to the right ${right === 1 ? "person" : "people"}. The others have livened things up.`), d.cards.map(v => el("div", { className: "valentine" }, valentineFront(v.design, 70), el("div", {}, el("b", {}, `${v.right ? "✓ " : ""}${v.to}`), el("p", {}, v.said))))]; }
  else main = el("p", {}, "The postie hasn’t been yet.");
  fill(head, main, failed, sendingOne(d, verse, send), before);
}

/* Your own. Every beginning goes with every end. */
function sendingOne(d, verse, send) {
  const head = el("h3", { className: "gap" }, "One from you");
  if (d.sent) return [head, el("div", { className: "valentine" }, valentineFront("heart", 70), el("div", {}, el("b", {}, d.sent.name), verse(d.sent.verse), el("p", {}, `${d.sent.signed ? "You signed it. " : "You didn’t say who it was from. "}${d.sent.said}`)))];
  ownVerse = ownVerse || { who: "", verse: [0, 0, 0, 0], signed: false }; const own = ownVerse; if (!d.neighbours.some(([id]) => id === own.who)) own.who = d.neighbours[0] ? d.neighbours[0][0] : "";
  const pick = (name, options, value, onpick) => { const s = el("select", { "aria-label": name, onchange: () => onpick(s.value) }, options.map(([v, text]) => el("option", { value: v }, text))); s.value = value; return s; };
  const rows = d.lines.map((lines, n) => pick(["The first line", "The second line", "The third line", "The last line"][n], lines.map((l, i) => [i, l]), own.verse[n], v => { own.verse[n] = Number(v); }));
  const sign = el("input", { type: "checkbox", checked: own.signed && d.me, onchange: () => { own.signed = sign.checked; } });
  return [head, el("p", {}, "It can go to anybody. All the beginnings go with all the ends, more or less."), el("div", { className: "making" }, pick("Who it’s for", d.neighbours, own.who, v => { own.who = v; }), rows, d.me ? el("label", {}, sign, " Sign it") : null),
    el("div", { className: "row gap" }, el("button", { className: "action", onclick: () => send({ do: "send", who: own.who, verse: own.verse, signed: Boolean(d.me && own.signed) }) }, "Send it"), el("button", { className: "action plain", onclick: () => { d.lines.forEach((lines, n) => { own.verse[n] = Math.floor(Math.random() * lines.length); rows[n].value = own.verse[n]; }); } }, "Mix it up"))];
}
