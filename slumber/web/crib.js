/* Cribbage in the pub. The rules, and what the other person is holding, are in crib.py. This is the table, the cards and the board. */

const CRIBTABLE = { w: 372, h: 330 }, CARD = { w: 36, h: 50 }, FACES = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];
let cribOn = null;                      // the table, for as long as you are sitting at it

/* A club, a diamond, a heart or a spade, by its middle. */
function drawSuit(c, suit, x, y, k) {
  c.save(); c.translate(x, y); c.scale(k, k); c.fillStyle = suit === 1 || suit === 2 ? "#b8312a" : "#221e1b"; c.beginPath();
  if (suit === 1) { c.moveTo(0, -6); c.lineTo(4.6, 0); c.lineTo(0, 6); c.lineTo(-4.6, 0); }
  if (suit === 2) { c.moveTo(0, 5.6); c.bezierCurveTo(-9, -1, -5, -7.5, 0, -2.8); c.bezierCurveTo(5, -7.5, 9, -1, 0, 5.6); }
  if (suit === 3) { c.moveTo(0, -6); c.bezierCurveTo(9, .6, 5, 6, .8, 2.6); c.lineTo(2.4, 6); c.lineTo(-2.4, 6); c.lineTo(-.8, 2.6); c.bezierCurveTo(-5, 6, -9, .6, 0, -6); }
  if (suit === 0) { for (const [a, b] of [[0, -3], [-3.2, 1.4], [3.2, 1.4]]) { c.moveTo(a + 2.9, b); c.arc(a, b, 2.9, 0, 7); } c.moveTo(0, -1); c.lineTo(2.4, 6); c.lineTo(-2.4, 6); c.closePath(); c.moveTo(1.8, 0); c.arc(0, 0, 1.8, 0, 7); }
  c.closePath(); c.fill(); c.restore();
}

/* One card, by its middle. Without a number, it is the back. */
function drawCard(c, x, y, card, turn = 0, k = 1) {
  const { w, h } = CARD; c.save(); c.translate(x, y); c.rotate(turn); c.scale(k, k); c.fillStyle = "#1a120a55"; c.beginPath(); c.roundRect(-w / 2 + 1.4, -h / 2 + 2, w, h, 4); c.fill(); c.fillStyle = "#fbf6e8"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.roundRect(-w / 2, -h / 2, w, h, 4); c.fill(); c.stroke();
  if (card === null || card === undefined) { c.fillStyle = "#3d6690"; c.beginPath(); c.roundRect(-w / 2 + 3, -h / 2 + 3, w - 6, h - 6, 2); c.fill(); c.strokeStyle = "#bcd9e6"; c.lineWidth = .8; c.beginPath(); for (let i = -4; i < 5; i++) { c.moveTo(i * 6 - 8, -h / 2 + 3); c.lineTo(i * 6 + 8, h / 2 - 3); c.moveTo(i * 6 + 8, -h / 2 + 3); c.lineTo(i * 6 - 8, h / 2 - 3); } c.save(); c.clip(new Path2D(`M${-w / 2 + 3} ${-h / 2 + 3}h${w - 6}v${h - 6}h${6 - w}Z`)); c.stroke(); c.restore(); c.restore(); return; }
  const rank = card % 13, suit = Math.floor(card / 13); c.fillStyle = suit === 1 || suit === 2 ? "#b8312a" : "#221e1b"; c.font = "700 14px Alegreya, Georgia, serif"; c.textAlign = "center"; c.fillText(FACES[rank], -w / 2 + 9, -h / 2 + 14); drawSuit(c, suit, -w / 2 + 9, -h / 2 + 21.5, .72);
  if (rank < 10) drawSuit(c, suit, 5, 8, 1.75); else { c.fillStyle = "#e3b93c"; c.strokeStyle = INK; c.lineWidth = .9; const y = -8; c.beginPath(); if (rank === 10) { c.moveTo(-5, y + 2); c.quadraticCurveTo(4, y - 9, 14, y); c.lineTo(14, y + 3); c.lineTo(-5, y + 4); } else { c.moveTo(-3, y + 3); c.lineTo(-4, y - 6); c.lineTo(1, y - 1); c.lineTo(5, y - (rank === 12 ? 9 : 5)); c.lineTo(9, y - 1); c.lineTo(14, y - 6); c.lineTo(13, y + 3); } c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#f0cfae"; c.beginPath(); c.arc(5, y + 9, 6.4, 0, 7); c.fill(); c.stroke(); c.fillStyle = INK; for (const s of [-2.2, 2.2]) { c.beginPath(); c.arc(5 + s, y + 8, .9, 0, 7); c.fill(); } if (rank === 12) { c.fillStyle = "#8a5a35"; c.beginPath(); c.arc(5, y + 11, 5.4, 0, Math.PI); c.fill(); } c.fillStyle = ["#4d7a45", "#b8412f", "#79446b", "#3d6690"][suit]; c.beginPath(); c.moveTo(-6, h / 2 - 3); c.quadraticCurveTo(-4, y + 16, 5, y + 16); c.quadraticCurveTo(14, y + 16, w / 2 - 3, h / 2 - 3); c.closePath(); c.fill(); c.stroke(); }
  c.restore();
}

/* The nth hole: out along the top, round the end, and back along the bottom. Sixty-one is in the middle, where you began. */
function cribHole(n, side) {
  if (n >= 61) return [24, 301]; const lane = side === "you" ? 1 : 0; if (!n) return [38, [283, 291][lane]];
  const back = n > 30, i = (n - 1) % 30, x = 50 + i * 9.1 + Math.floor(i / 5) * 4.6; return [back ? 50 + 29 * 9.1 + 5 * 4.6 - (x - 50) : x, back ? [320, 312][lane] : [283, 291][lane]];
}

function layCribTable() {
  const { w: W, h: H } = CRIBTABLE, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench cribbage", role: "img" }), c = pic.getContext("2d"), room = new Room(pic, world.places.pub), began = performance.now();
  const T = { pic, s: null, who: "", name: "", here: [], pegs: [0, 0], flying: null, busy: false, dealer: "" };
  const peg = (x, y, tint) => { c.fillStyle = "#1a120a66"; c.beginPath(); c.arc(x + 1, y + 1.4, 3.2, 0, 7); c.fill(); c.fillStyle = tint; c.strokeStyle = INK; c.lineWidth = .9; c.beginPath(); c.arc(x, y, 3.2, 0, 7); c.fill(); c.stroke(); };
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const s = T.s;
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#c99a5e"; c.fillRect(0, 0, W, 90); for (const x of [-4, 118, 245, 367]) room.box(x, 0, 9, 90, "#5a4030"); c.lineWidth = 1.6; room.box(-2, -2, W + 4, 9, "#5a4030"); room.window(282, 20, 54, 46); room.box(34, 22, 56, 40, "#26211d"); c.fillStyle = "#f1ead6"; c.font = "11px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("SOUP", 62, 38); c.fillText("of the day", 62, 51);
    const figure = (id, x, y, k) => { const f = figures.get(id); if (!f) return; c.save(); c.translate(x, y); c.scale(k, k); room.person({ ...f, activity: "" }, 0, 0, false); c.restore(); }; room.spots = [];
    if (s) figure(T.who, 186, 132 + (calm || !T.busy ? 0 : Math.sin(now / 160) * .8), 1.8); else T.here.slice(0, 5).forEach((id, i, all) => figure(id, W / 2 + (i - (all.length - 1) / 2) * 58, 132, 1.6));
    c.fillStyle = "#7a4a2c"; c.strokeStyle = INK; c.lineWidth = 1.5; c.beginPath(); c.moveTo(12, 82); c.lineTo(360, 82); c.lineTo(394, H + 4); c.lineTo(-22, H + 4); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#3f6b4d"; c.beginPath(); c.moveTo(34, 92); c.lineTo(338, 92); c.lineTo(356, 266); c.lineTo(16, 266); c.closePath(); c.fill(); c.stroke();
    if (!s) { for (let i = 0; i < 14; i++) drawCard(c, 110 + i * 11.5, 180 + Math.abs(i - 6.5) * 2.4, i === 6 ? 36 : null, (i - 6.5) * .05); }
    else {
      const N = s.theirs; for (let i = 0; i < N; i++) drawCard(c, 186 + (i - (N - 1) / 2) * 15, 112, null, (i - (N - 1) / 2) * .05, .72);
      if (s.shown.length) s.shown.forEach((h, i) => { const x = 66 + i * 120; h.cards.forEach((q, k) => drawCard(c, x - 33 + k * 22, 178, q, 0, .92)); c.fillStyle = "#f7f0dc"; c.font = "13px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(h.whose, x, 146); c.font = "19px Fell, Georgia, serif"; c.fillStyle = "#ffe07a"; c.fillText(String(h.points), x, 224); });
      else {
        const fly = T.flying ? Math.min(1, (now - T.flying) / 260) : 1; s.pile.forEach((q, i) => { const last = i === s.pile.length - 1, k = last ? 1 - (1 - fly) ** 3 : 1, x = 96 + i * Math.min(27, 176 / Math.max(1, s.pile.length)), y = 186 + (scatter(q, 8) - .5) * 8; drawCard(c, 186 + (x - 186) * k, (T.from === "them" ? 112 : 300) + (y - (T.from === "them" ? 112 : 300)) * k, q, (scatter(q, 9) - .5) * .16); });
        if (s.starter !== null) { c.fillStyle = "#ffe07a"; c.font = "30px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(String(s.count), 48, 196); }
        for (let i = 0; i < Math.min(4, s.crib); i++) drawCard(c, 304 + i * 2, T.dealer === "you" ? 240 : 128, null, .1 + i * .06, .5);
      }
      const up = s.shown.length ? [186, 246, .7] : [318, 186, 1]; if (!s.shown.length) for (let i = 3; i; i--) drawCard(c, up[0] + i * 1.2, up[1] + i * 1.2, null); drawCard(c, up[0], up[1], s.starter, s.shown.length ? Math.PI / 2 : 0, up[2]);
      c.fillStyle = "#1a120a55"; c.fillRect(13, 276, 350, 53); c.lineWidth = 1.2; room.box(10, 273, 350, 53, "#c39a62"); c.fillStyle = "#3a2a1c"; for (const side of ["you", "them"]) for (let n = 0; n <= 61; n++) { c.beginPath(); c.arc(...cribHole(n, side), n === 61 ? 2.8 : 1.3, 0, 7); c.fill(); }
      c.strokeStyle = "#8a5a35"; c.lineWidth = 1; c.beginPath(); c.moveTo(46, 301.5); c.lineTo(336, 301.5); c.stroke();
      for (const [i, side] of ["you", "them"].entries()) { const tint = i ? "#2f5b86" : "#c0392f", go = T.pegs[i] = calm || Math.abs(s.score[i] - T.pegs[i]) < .05 ? s.score[i] : T.pegs[i] + (s.score[i] - T.pegs[i]) * .14, from = Math.floor(go), [xa, ya] = cribHole(from, side), [xb, yb] = cribHole(Math.min(61, from + 1), side), k = go - from; if (s.was[i] !== s.score[i]) peg(...cribHole(s.was[i], side), tint); peg(xa + (xb - xa) * k, ya + (yb - ya) * k - Math.sin(k * Math.PI) * 4, tint); }
    }
    requestAnimationFrame(paint);
  })(began);
  return T;
}

async function drawCrib(said = "", again = false) {
  const d = await get("crib"), entering = tab !== "crib"; if (entering && again) return; tab = "crib"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const g = d.game, on = g && !g.done, fresh = !cribOn || !cribOn.pic.isConnected, T = cribOn = fresh ? layCribTable() : cribOn, wait = (ms) => new Promise(r => setTimeout(r, calm ? 0 : ms));
  Object.assign(T, { s: g, who: g ? g.who.id : "", name: g ? g.who.first : "", here: d.here.map(p => p.id), busy: false, dealer: g ? g.dealer : "" }); if (fresh && g) T.pegs = [...g.score];
  T.pic.setAttribute("aria-label", g ? `A table in the pub, with ${g.who.name} on the other side of it, and a cribbage board. ${g.starter === null ? "" : `The card on the top of the pack is ${FACES[g.starter % 13]}. `}${g.pile.length ? `The count is ${g.count}.` : ""}` : "A table in the pub, with a pack of cards on it");
  const says = el("div", { className: "answer says", role: "status" }), say = (t) => { if (t) says.append(el("p", {}, t)); }, score = el("p", { className: "quiet scores" }), tell = (s) => { score.textContent = `You are on ${s.score[0]}, and ${T.name} is on ${s.score[1]}.`; }, hand = el("div", { className: "hand cards", role: "group", "aria-label": "Your cards" }), row = el("div", { className: "row" }); let picked = [];
  const act = async (body) => {
    if (T.busy) return; T.busy = true; const held = document.activeElement, at = [...hand.children].indexOf(held), keys = held && held.matches(":focus-visible") && (at >= 0 || row.contains(held)); for (const b of row.children) b.disabled = true;
    const got = await post("crib", { ...body, turn: g ? g.turn : 0 }).catch(() => ({ ok: false, said: "Somebody has knocked the table. Try again." })); if (tab !== "crib" || !T.pic.isConnected) return;
    if (got.advice) { T.busy = false; for (const b of row.children) b.disabled = false; says.replaceChildren(el("p", {}, got.advice)); [...hand.children].forEach(b => b.classList.toggle("tip", got.cards.includes(Number(b.value)))); controls(); return; }
    says.replaceChildren(); if (got.ok && body.do === "start") { const p = d.here.find(p => p.id === body.with); T.who = p.id; T.name = p.first; T.pegs = [0, 0]; }
    for (const s of got.steps || []) {
      if (s.who === "them" && s.card !== undefined) await wait(560); if (tab !== "crib" || !T.pic.isConnected) return;
      T.from = s.who; if (s.card !== undefined) { T.flying = performance.now(); sound.clack(); if (s.who === "you") for (const b of hand.children) if (Number(b.value) === s.card) b.classList.add("gone"); } else if (s.go) sound.rap();
      T.s = s; tell(s); say(s.said); await wait(s.shown.length ? 900 : s.who === "you" ? 160 : 420);
    }
    if (tab !== "crib" || !T.pic.isConnected) return; await drawCrib(got.ok ? "" : got.said, true); if (keys && cribOn) cribOn.focus();
  };
  const go = (body) => () => act(typeof body === "function" ? body() : body).catch(() => { T.busy = false; }), button = (label, body, plain, off) => el("button", { className: `action${plain ? " plain" : ""}`, disabled: Boolean(off), onclick: go(body) }, label);
  const controls = () => row.replaceChildren(...(g.stage === "throw" ? [button(g.dealer === "you" ? "Put two in your crib" : `Put two in ${T.name}'s crib`, () => ({ do: "throw", cards: picked }), false, picked.length !== 2), button("Ask somebody", { do: "advise" }, true)] : g.stage === "play" ? [button("Ask somebody", { do: "advise" }, true)] : [button("Shuffle, and deal again", { do: "next" })]));
  T.focus = () => { const b = [...hand.children].find(b => !b.disabled) || row.querySelector("button:not(:disabled)"); if (b) b.focus({ preventScroll: true }); };
  if (on) {
    hand.replaceChildren(...g.yours.map(({ card, name, ok }) => {
      const face = el("canvas", { width: 116, height: 160, "aria-hidden": "true" }), c = face.getContext("2d"); c.scale(3, 3); drawCard(c, 19, 26, card);
      const b = el("button", { value: card, className: ok ? "" : "no", "aria-label": `The ${name}${ok ? "" : ", which would go over thirty-one"}`, onclick: () => {
        if (T.busy) return; if (!ok) return says.replaceChildren(el("p", {}, "That would go over thirty-one.")); if (g.stage === "play") return go({ do: "play", card })();
        picked = picked.includes(card) ? picked.filter(q => q !== card) : [...picked, card].slice(-2); for (const x of hand.children) x.setAttribute("aria-pressed", String(picked.includes(Number(x.value)))); controls();
      } }, face); if (g.stage === "throw") b.setAttribute("aria-pressed", "false"); return b;
    })); controls();
  }
  if (g) tell(g); if (said) say(said); else if (g) g.said.forEach(say);
  const choose = on ? null : d.why ? el("p", { className: "gap" }, `${d.why[0].toUpperCase()}${d.why.slice(1)}.`) : [el("h3", { className: "gap" }, g ? "Another game?" : "Who would you like to play?"), d.here.map(p => el("div", { className: "line" }, el("button", { className: "action", onclick: go({ do: "start", with: p.id }) }, p.name), " ", el("span", { className: "quiet" }, [p.tally ? `You ${p.tally[0]}, ${p.first} ${p.tally[1]}.` : "", p.good ? "Plays every night, and does not make mistakes." : ""].filter(Boolean).join(" ") || "You have not played before.")))];
  const rule = (n, t) => el("div", { className: "line" }, el("b", {}, n), ` ${t}`);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, `Cribbage at ${d.pub}`), T.pic, g ? score : null, on ? [hand, row] : null, says, choose, on ? el("div", { className: "line small" }, el("button", { className: "link", onclick: go({ do: "stop" }) }, "Give it up, and put the cards away")) : null,
    el("details", { className: "gap", open: !g }, el("summary", {}, "How it goes"),
      el("p", {}, "You get six cards, and throw two of them into the crib. That is an extra hand, which belongs to whoever is dealing. Then a card is turned up, which counts as part of everybody's hand."),
      el("p", { className: "gap" }, "First, you take it in turns to put a card down, and add them up as you go. You can't go over thirty-one. Whoever makes fifteen or thirty-one gets two holes, and you also score for matching the last card, or finishing a run. If nobody can go, the last card is worth one, and you start again from nothing."),
      el("p", { className: "gap" }, "Then the hands are counted, and the crib. It is all added up for you."), el("h3", { className: "gap" }, "What is worth having"),
      rule("Any cards that make fifteen", "are worth 2. A jack, a queen or a king is ten, and an ace is one."), rule("A pair", "is 2, three the same is 6, and four the same is 12."), rule("A run", "of three or more is worth one for each card, in any suit."), rule("Four of a suit", "in your hand is 4, and 5 if the turned-up card is the same."), rule("One for his nob", "is for holding the jack of the suit that was turned up."), rule("Two for his heels", "goes to the dealer, if the turned-up card is a jack."),
      el("p", { className: "gap" }, `The first to ${d.target} wins, which is once round the board.`)),
    d.slate.length ? [el("h3", { className: "gap" }, "The back of the menu, where the scores are kept"), d.slate.map(s => el("div", { className: "line" }, link(s), `. You ${s.won}, ${s.first} ${s.lost}.`))] : null);
  if (on && entering && says.offsetTop + says.offsetHeight - content.offsetTop > content.clientHeight) content.scrollTop = T.pic.offsetTop - content.offsetTop - 8;
  if (!on) { const key = (d) => JSON.stringify([d.why, d.here.map(p => p.id)]), look = setInterval(async () => { if (tab !== "crib" || cribOn !== T || !says.isConnected) return clearInterval(look); if (T.busy || content.contains(document.activeElement)) return; const now = await get("crib").catch(() => null); if (now && key(now) !== key(d) && !T.busy && says.isConnected && tab === "crib") { clearInterval(look); await drawCrib("", true); } }, 2500); }
}
