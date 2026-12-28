/* Nine Men's Morris, scratched into the bench in the church porch. The rules, and the other person, are in slumber/morris.py. */
"use strict";

let morrisPick = null, morrisAt = -1, morrisBusy = false;        // what you have chosen so far, where the keyboard was, and whether anything is moving
const MORRIS_TALL = 436;
/* Where each of the twenty-four places is. */
const morrisSpot = (n) => { const side = [150, 100, 50][Math.floor(n / 8)], [x, y] = [[-1, -1], [0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0]][n % 8]; return [186 + x * side, 218 + y * side]; };
const morrisName = (n) => `${["Outside", "Middle", "Inside"][Math.floor(n / 8)]} square, ${["top left", "top", "top right", "right", "bottom right", "bottom", "bottom left", "left"][n % 8]}`;
/* The ones that haven't gone on yet wait in a row. Yours are at the bottom. */
const morrisWaiting = (yours, i) => [54 + i * 33, yours ? 412 : 24];

function morrisPebble(c, x, y, yours, n, size = 1, lifted = 0) {
  const r = 13 * size; c.save(); c.translate(x, y); c.fillStyle = "#0005"; c.beginPath(); c.ellipse(2 + lifted * 3, 3.5 + lifted * 6, r, r * .86, 0, 0, 7); c.fill(); c.rotate(scatter(n, 5) * 6.28); c.beginPath();
  for (let i = 0; i <= 9; i++) { const a = i / 9 * 6.283, k = r * (.93 + scatter(n * 11 + i % 9, 3) * .14); c[i ? "lineTo" : "moveTo"](Math.cos(a) * k, Math.sin(a) * k * .93); } c.closePath(); c.lineJoin = "round"; c.fillStyle = yours ? "#f4eddc" : "#3f4450"; c.fill(); c.strokeStyle = INK; c.lineWidth = 1.7; c.stroke();
  c.strokeStyle = yours ? "#c9bfa6" : "#6d7482"; c.lineWidth = 1.5; c.beginPath(); c.arc(r * .1, r * .1, r * .55, .2 + scatter(n, 8), 1.6 + scatter(n, 8)); c.stroke(); c.restore();
  c.fillStyle = yours ? "#fff" : "#8d95a5"; c.beginPath(); c.ellipse(x - r * .34, y - r * .4, r * .24, r * .15, -.6, 0, 7); c.fill();
}
/* The bench, and everything on it. marks says which places to ring, and moving is a pebble that is between two of them. */
function drawBench(c, board, hand, { marks = new Map(), moving = null, going = null, dark = false } = {}) {
  c.setTransform(2, 0, 0, 2, 0, 0); c.lineCap = c.lineJoin = "round"; c.fillStyle = "#b08a5b"; c.fillRect(0, 0, 372, MORRIS_TALL);
  for (let i = 0; i < 46; i++) { const y = scatter(i, 2) * MORRIS_TALL, x = scatter(i, 4) * 300 - 20; c.strokeStyle = i % 3 ? "#9f7a4d" : "#c09a69"; c.lineWidth = 1 + scatter(i, 6); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 70, y + 5 * (scatter(i, 7) - .5), x + 90 + scatter(i, 8) * 130, y + 3); c.stroke(); }
  c.strokeStyle = "#8a673d"; c.lineWidth = 2; for (const y of [46, 390]) { c.beginPath(); c.moveTo(0, y); c.lineTo(372, y + 1); c.stroke(); }
  const scratches = () => { for (let r = 0; r < 3; r++) { c.beginPath(); for (const k of [0, 2, 4, 6]) { const [x, y] = morrisSpot(r * 8 + k); c[k ? "lineTo" : "moveTo"](x, y); } c.closePath(); c.stroke(); } for (const k of [1, 3, 5, 7]) { c.beginPath(); c.moveTo(...morrisSpot(k)); c.lineTo(...morrisSpot(16 + k)); c.stroke(); } };
  c.save(); c.translate(1, 1.4); c.strokeStyle = "#d9b684"; c.lineWidth = 3; scratches(); c.restore(); c.strokeStyle = "#5b3f22"; c.lineWidth = 2.6; scratches(); c.fillStyle = "#5b3f22"; for (let n = 0; n < 24; n++) { const [x, y] = morrisSpot(n); c.beginPath(); c.arc(x, y, 4.5, 0, 7); c.fill(); }
  c.fillStyle = "#6e4e2c"; c.font = "italic 15px Alegreya, serif"; c.textAlign = "center"; c.fillText("W. H.", 186, 216); c.fillText("1742", 186, 233);
  if (dark) { const glow = c.createRadialGradient(186, 200, 60, 186, 210, 290); glow.addColorStop(0, "#1a203a33"); glow.addColorStop(1, "#0d1126dd"); c.fillStyle = glow; c.fillRect(0, 0, 372, MORRIS_TALL); }
  for (const yours of [true, false]) for (let i = 0; i < hand[yours ? 0 : 1]; i++) morrisPebble(c, ...morrisWaiting(yours, i), yours, i + (yours ? 0 : 20), .82);
  for (let n = 0; n < 24; n++) { const [x, y] = morrisSpot(n); if (board[n] !== " ") morrisPebble(c, x, y, board[n] === "y", n + 3); const mark = marks.get(n); if (!mark) continue;
    c.beginPath(); c.arc(x, y, mark === "go" ? 9 : 18, 0, 7); if (mark === "go") { c.fillStyle = "#ffe9a8cc"; c.fill(); } c.strokeStyle = { take: "#c0392b", last: "#fff3cf", mine: "#ffd257", go: "#8a5a10", hint: "#2f7fb8" }[mark]; c.lineWidth = mark === "go" ? 1.5 : 3; c.setLineDash(mark === "last" ? [3, 6] : []); c.stroke(); c.setLineDash([]); }
  if (going) { c.globalAlpha = Math.max(0, 1 - going.part); morrisPebble(c, going.x, going.y - going.part * 16, going.yours, going.n, 1 + going.part * .25, going.part); c.globalAlpha = 1; }
  if (moving) morrisPebble(c, moving.x, moving.y, moving.yours, moving.n, 1.06, 1);
}

async function drawMorris(said = "", hint = null, last = []) {
  const d = await get("morris"), entering = tab !== "morris"; tab = "morris"; chosen = null; if (entering) { content.scrollTop = 0; morrisPick = null; morrisBusy = false; } for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const g = d.game, back = el("button", { className: "link", onclick: goBack }, "Back"), tale = (s) => s ? ` You have won ${s[0]}, and lost ${s[1]}${s[2] ? `, and drawn ${s[2]}` : ""}.` : "";
  const face = (o) => { const pic = el("canvas", { width: 100, height: 120, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); if (o.id !== "nobody") bustOf(c, o, 25, 47, 5.6, 0, Boolean(g && g.who.id === o.id && g.over === "won")); else { c.fillStyle = "#141a2e"; c.fillRect(0, 0, 50, 60); c.fillStyle = "#e9dcbc"; c.fillRect(22, 32, 7, 20); c.fillStyle = "#ffc65c"; c.beginPath(); c.ellipse(25.5, 25, 3.4, 6.5, 0, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = 1.4; c.strokeRect(22, 32, 7, 20); } return pic; };
  const send = async (body) => { const got = await post("morris", body).catch(() => ({ ok: false, said: "The pebbles won’t move. Try again." })); if (!got.ok) { morrisPick = null; await drawMorris(got.said); } return got; };
  const rules = el("details", { className: "gap" }, el("summary", {}, "How to play"), el("ul", {}, ["You both have nine pebbles. Take turns to put them down, anywhere that is empty.", "Three of yours in a row, along a line, is a mill. Every time that you make one, you take one of theirs off, though not out of a mill, unless there is nothing else.", "When all of the pebbles are down, move one along a line to the next place, if it’s empty. You can open a mill and close it again, and it counts again.", "When somebody is down to three, theirs can go anywhere.", "You win when they have only two left, or can’t move."].map(line => el("li", {}, line))));
  if (!g) {
    return fill(back, el("h2", { className: "gap" }, "Nine Men’s Morris"), said ? el("p", { className: "answer", role: "status" }, said) : null, el("p", {}, "It’s scratched into the bench in the church porch, by somebody who was supposed to be listening. ", el("b", {}, "Get three in a row, and take one of theirs.")),
      el("h3", { className: "gap" }, "Who would like a game?"), el("div", { className: "conkers" }, d.here.map(o => el("div", { className: "found" }, face(o), el("p", {}, el("b", {}, o.name), `. ${o.good}. `, el("span", { className: "quiet" }, o.way + tale(o.slate))), el("div", { className: "row" }, el("button", { className: "action small", onclick: async () => { const got = await send({ do: "start", who: o.id }); if (got.ok) { morrisPick = null; morrisAt = -1; await drawMorris("", null, got.steps.length ? got.steps[0].move : []); } } }, o.id === "nobody" ? "Sit down anyway" : `Play ${o.first}`))))),
      d.here.length ? null : el("p", { className: "quiet" }, "Everybody is asleep."), rules, el("p", { className: "quiet gap" }, d.star ? `You have beaten ${d.beaten} different people.` : `You have beaten ${d.beaten || "nobody"} so far. Three different people get you a gold star.`, d.dark ? "" : " There is somebody else who plays, but only after ten at night."));
  }
  const nobody = g.who.id === "nobody", pic = el("canvas", { width: 744, height: MORRIS_TALL * 2, className: "bench", role: "img", "aria-label": "The board. You have the white pebbles." }), c = pic.getContext("2d"), spots = el("div", { className: "points" }), says = el("p", { className: "answer", role: "status" }), what = el("p", { className: "quiet morrisnow" });
  let pick = morrisPick && morrisPick.turn === g.turn ? morrisPick : null; const placing = g.hand[0] > 0, flying = !placing && [...g.board].filter(x => x === "y").length === 3;
  /* What the board looks like with your pebble there already, while you choose what to take. */
  const halfway = () => { if (!pick || pick.to === undefined) return [g.board, g.hand]; const b = [...g.board]; if (pick.from >= 0) b[pick.from] = " "; b[pick.to] = "y"; return [b.join(""), [g.hand[0] - (pick.from < 0 ? 1 : 0), g.hand[1]]]; };
  const can = () => { if (g.over) return new Map(); if (pick && pick.to !== undefined) return new Map(g.moves.filter(m => m[0] === pick.from && m[1] === pick.to).map(m => [m[2], "take"])); if (placing) return new Map(g.moves.map(m => [m[1], ""])); const own = new Map(g.moves.map(m => [m[0], ""])); if (pick) { own.set(pick.from, "mine"); for (const m of g.moves) if (m[0] === pick.from) own.set(m[1], "go"); } return own; };
  const show = (focus) => {
    const [board, hand] = halfway(), ways = can(), marks = new Map([...ways].filter(([, m]) => m)); if (!marks.size) { if (hint) { if (hint[0] >= 0) marks.set(hint[0], "hint"); marks.set(hint[1], "hint"); } else if (last.length) marks.set(last[1], "last"); }
    drawBench(c, board, hand, { marks, dark: nobody || d.dark }); if (hint && hint[2] >= 0 && !pick) { c.strokeStyle = "#c0392b"; c.lineWidth = 3; c.beginPath(); c.arc(...morrisSpot(hint[2]), 18, 0, 7); c.stroke(); }
    what.textContent = g.over ? "" : pick && pick.to !== undefined ? "That’s a mill. Choose one of theirs to take off." : placing ? `Put one down, anywhere that’s empty. You have ${g.hand[0]} left to put down.` : pick ? "Now choose where it goes." : flying ? "Choose one of yours. It can go anywhere." : "Choose one of yours, and then where it goes.";
    spots.replaceChildren(...(g.over ? [] : [...Array(24).keys()].map(n => { const [x, y] = morrisSpot(n), there = board[n], free = ways.has(n); return el("button", { style: `left:${(x - 22) / 3.72}%;top:${(y - 22) / MORRIS_TALL * 100}%;width:${44 / 3.72}%;height:${44 / MORRIS_TALL * 100}%`, "aria-label": `${morrisName(n)}: ${there === "y" ? "yours" : there === "t" ? "theirs" : "empty"}${ways.get(n) === "take" ? ", take it" : ways.get(n) === "mine" ? ", chosen" : ""}`, "aria-disabled": String(!free), onclick: () => press(n) }); })));
    if (focus && morrisAt >= 0 && spots.children[morrisAt]) spots.children[morrisAt].focus({ preventScroll: true });
  };
  const press = (n) => {
    if (morrisBusy || g.over) return; const ways = can(); morrisAt = n; hint = null;
    if (pick && pick.to !== undefined) { if (ways.has(n)) return act([pick.from, pick.to, n]); pick = null; }
    else if (!ways.has(n)) pick = null;
    else if (!placing && g.board[n] === "y") pick = pick && pick.from === n ? null : { turn: g.turn, from: n };
    else { const from = placing ? -1 : pick.from, some = g.moves.filter(m => m[0] === from && m[1] === n); if (some.length === 1 && some[0][2] < 0) return act(some[0]); pick = { turn: g.turn, from, to: n }; }
    morrisPick = pick; show(true);
  };
  const act = async (move) => {
    morrisBusy = true; const shown = Boolean(pick && pick.to !== undefined); pick = morrisPick = null; const got = await send({ do: "play", turn: g.turn, from: move[0], to: move[1], take: move[2] }).catch(() => null); if (!got || !got.ok) { morrisBusy = false; return; }
    let board = g.board, hand = g.hand; for (const [i, step] of got.steps.entries()) { if (i) await new Promise(r => setTimeout(r, calm ? 250 : 420)); if (!pic.isConnected || tab !== "morris") break; await slide(board, hand, step, !i && shown); board = step.board; hand = step.hand; }
    morrisBusy = false; if (!pic.isConnected || tab !== "morris") return; const theirs = got.steps.find(s => s.who === "them"); await drawMorris("", null, theirs ? theirs.move : []); const over = content.querySelector(".morrisover"); if (over) { over.scrollIntoView({ block: "nearest" }); if (sound.on && sound.audio && over.dataset.won) sound.crowd(); }
  };
  const run = (ms, draw) => new Promise(done => { const began = performance.now(), go = () => { const part = calm ? 1 : Math.min(1, (performance.now() - began) / ms); draw(part * (2 - part)); if (part < 1 && pic.isConnected) requestAnimationFrame(go); else done(); }; go(); });
  const slide = async (board, hand, step, there) => {
    const yours = step.who === "you", [from, to, take] = step.move, b = [...board], h = [...hand], a = from >= 0 ? morrisSpot(from) : morrisWaiting(yours, hand[yours ? 0 : 1] - 1), z = morrisSpot(to), dark = nobody || d.dark; if (from >= 0) b[from] = " "; else h[yours ? 0 : 1] -= 1;
    if (!there) await run(yours ? 170 : nobody ? 800 : 420, (part) => drawBench(c, b.join(""), h, { dark, moving: { x: a[0] + (z[0] - a[0]) * part, y: a[1] + (z[1] - a[1]) * part, yours, n: to + 3 } })); b[to] = yours ? "y" : "t"; if (sound.on && sound.audio) sound.clack();
    if (take >= 0) { b[take] = " "; const [x, y] = morrisSpot(take); await run(420, (part) => drawBench(c, b.join(""), h, { dark, going: { x, y, yours: !yours, n: take + 3, part } })); } drawBench(c, b.join(""), h, { dark });
  };
  if (document.fonts) document.fonts.ready.then(() => { if (!morrisBusy && pic.isConnected) show(spots.contains(document.activeElement)); });
  says.textContent = said || (hint ? "The pigeon has looked at the board, and walked to the blue ring, and looked at you." : g.said); const simple = (label, body, then) => el("button", { className: "action plain small", onclick: async () => { if (morrisBusy) return; const got = await send(body); if (got.ok) { morrisPick = null; await then(got); } } }, label);
  fill(back, el("h2", { className: "gap" }, "Nine Men’s Morris"), el("div", { className: "conkers" }, el("div", { className: "found" }, face(g.who), el("p", {}, "You are playing ", nobody ? el("b", {}, "nobody") : link(g.who), `. ${g.who.good}. `, el("span", { className: "quiet" }, g.who.way + tale(g.who.slate))))), el("div", { className: "railway" }, pic, spots), what, says,
    g.over ? el("div", { className: "row morrisover", ...(g.over === "won" ? { "data-won": "yes" } : {}) }, el("button", { className: "action", onclick: async () => { if ((await send({ do: "stop" })).ok) { morrisAt = -1; await drawMorris(); } } }, "Put the pebbles back"))
      : el("div", { className: "row" }, g.back ? simple("Take that back", { do: "back", turn: g.turn }, () => drawMorris()) : null, g.hints ? simple(`Ask the pigeon (${g.hints})`, { do: "ask", turn: g.turn }, (got) => drawMorris("", got.hint)) : null, simple("Give up", { do: "stop" }, () => { morrisAt = -1; return drawMorris("You have put the pebbles back. Nobody has won."); })), rules);
  show(!entering && morrisAt >= 0);  // now that it’s on the page, because nothing can be focused until it is
}
