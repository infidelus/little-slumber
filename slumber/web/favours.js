/* Whoever is at your front door, what they want, and what they have given you for it. The rules are in slumber/favours.py. */
"use strict";

/* Everything that can be on the mantelpiece, standing on 0, 0. Each of them is less than 28 wide and 36 high. */
const GIFTED = {
  jar(c, box) { box("#8fb0a0", -8, -20, 16, 20, 3); c.fillStyle = "#5d7a3c"; for (const [x, y] of [[-3, -5], [3, -8], [-2, -12], [4, -3]]) { c.beginPath(); c.ellipse(x, y, 3.4, 2, .5, 0, 7); c.fill(); } box("#c4553f", -9, -24, 18, 5, 1); },
  knitting(c, box) { box("#c99a2e", -8, -18, 16, 18, 2); c.save(); c.translate(-7, -15); c.rotate(.5); box("#c99a2e", -4, 0, 5, 17, 2); c.restore(); c.strokeStyle = "#8a6416"; c.lineWidth = .9; for (let y = -14; y < 0; y += 4) { c.beginPath(); c.moveTo(-7, y); for (let x = -7; x < 7; x += 3.5) { c.lineTo(x + 1.7, y + 2); c.lineTo(x + 3.5, y); } c.stroke(); } },
  egg(c) { c.fillStyle = "#e6d3b1"; c.beginPath(); c.moveTo(0, -27); c.bezierCurveTo(9, -27, 13, -12, 10, -6); c.bezierCurveTo(7, 1, -7, 1, -10, -6); c.bezierCurveTo(-13, -12, -9, -27, 0, -27); c.fill(); c.stroke(); c.fillStyle = "#a8835a"; for (const [x, y] of [[-4, -8], [3, -17], [5, -7], [-2, -20], [-6, -14]]) { c.beginPath(); c.arc(x, y, 1, 0, 7); c.fill(); } },
  candle(c, box, now) { box("#77797d", -8, -4, 16, 4, 1); box("#f4ead2", -4, -23, 8, 19, 1); const lean = calm ? 0 : Math.sin(now / 230) * 1.2; c.fillStyle = "#f2b33d"; c.beginPath(); c.moveTo(-2.6, -25); c.quadraticCurveTo(-2, -30, lean, -34); c.quadraticCurveTo(3, -29, 2.6, -25); c.closePath(); c.fill(); c.stroke(); },
  plant(c, box) { c.strokeStyle = "#3f6a3a"; c.lineWidth = 2; for (const [x, y] of [[-9, -24], [-3, -31], [4, -29], [10, -22]]) { c.beginPath(); c.moveTo(0, -10); c.quadraticCurveTo(x / 3, y + 4, x, y); c.stroke(); c.fillStyle = "#5d8f4e"; c.beginPath(); c.ellipse(x, y, 4, 2.4, x / 9, 0, 7); c.fill(); } c.strokeStyle = INK; c.lineWidth = 1.2; c.fillStyle = "#b8623f"; c.beginPath(); c.moveTo(-8, -12); c.lineTo(8, -12); c.lineTo(5.5, 0); c.lineTo(-5.5, 0); c.closePath(); c.fill(); c.stroke(); },
  jug(c) { c.lineWidth = 2.2; c.beginPath(); c.arc(9, -12, 5, -1.5, 1.6); c.stroke(); c.lineWidth = 1.2; c.fillStyle = "#d9a07a"; c.beginPath(); c.moveTo(-8, -24); c.lineTo(8, -24); c.quadraticCurveTo(12, -8, 7, 0); c.lineTo(-7, 0); c.quadraticCurveTo(-12, -8, -8, -24); c.fill(); c.stroke(); c.fillStyle = INK; for (const x of [-3.5, 3]) { c.beginPath(); c.arc(x, -15, 1.3, 0, 7); c.fill(); } c.beginPath(); c.moveTo(0, -13); c.lineTo(-2, -9); c.lineTo(1, -9); c.stroke(); c.beginPath(); c.arc(0, -8, 4, .5, 2.6); c.stroke(); },
  clock(c, box) { box("#7b4f2f", -11, -25, 22, 25, 4); c.fillStyle = "#f7efd9"; c.beginPath(); c.arc(0, -14, 7.5, 0, 7); c.fill(); c.stroke(); c.beginPath(); c.moveTo(0, -20); c.lineTo(0, -14); c.lineTo(4, -12); c.stroke(); },
  shell(c) { c.fillStyle = "#efc7b2"; c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(-19, -6, -11, -22, 0, -21); c.bezierCurveTo(11, -22, 19, -6, 0, 0); c.fill(); c.stroke(); c.lineWidth = .9; for (const x of [-9, -4.5, 0, 4.5, 9]) { c.beginPath(); c.moveTo(0, -1); c.lineTo(x, -18 + Math.abs(x) * .5); c.stroke(); } },
  portrait(c, box) { box("#c99a2e", -11, -29, 22, 29, 1); box("#dfe6df", -8, -26, 16, 23, 0); c.fillStyle = "#e8bd95"; c.beginPath(); c.arc(0, -16, 4.4, 0, 7); c.fill(); c.stroke(); box("#3d6690", -6, -11, 12, 8, 2); },
  bell(c, box) { box("#6b452a", -2, -29, 4, 9, 1.5); c.fillStyle = "#d9ac3f"; c.beginPath(); c.moveTo(-3, -21); c.lineTo(3, -21); c.quadraticCurveTo(5, -7, 10, -3); c.lineTo(-10, -3); c.quadraticCurveTo(-5, -7, -3, -21); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(0, -1.6, 1.8, 0, 7); c.fill(); },
  cat(c) { c.fillStyle = "#f3efe4"; c.beginPath(); c.moveTo(-8, 0); c.quadraticCurveTo(-10, -14, -4, -16); c.lineTo(-7, -28); c.lineTo(-3, -24); c.lineTo(3, -24); c.lineTo(5, -26); c.lineTo(7, -23); c.quadraticCurveTo(8, -18, 4, -16); c.quadraticCurveTo(10, -14, 8, 0); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#3d6690"; for (const [x, y] of [[-3, -20], [3, -20], [0, -8], [-4, -5], [4, -5]]) { c.beginPath(); c.arc(x, y, 1.3, 0, 7); c.fill(); } },
  ship(c, box) { c.save(); c.translate(-1, -9); box("#c79a62", 11, -3, 4, 6, 1); c.fillStyle = "#cfe3e6cc"; c.beginPath(); c.ellipse(-1, 0, 13, 9, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#4f87a0"; c.beginPath(); c.ellipse(-1, 0, 13, 9, 0, .25, 2.9); c.fill(); c.translate(-2, 1); c.rotate(-.5); box("#7b4f2f", -4, -1, 8, 3, 1); c.beginPath(); c.moveTo(0, -1); c.lineTo(0, -7); c.stroke(); c.fillStyle = "#fff"; c.beginPath(); c.moveTo(1, -7); c.lineTo(5, -2); c.lineTo(1, -2); c.closePath(); c.fill(); c.stroke(); c.restore(); },
};
function giftOn(c, gift, now = 0) {
  c.save(); c.strokeStyle = INK; c.lineWidth = 1.2; c.lineJoin = "round";
  GIFTED[gift](c, (k, x, y, w, h, r) => { c.fillStyle = k; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); c.stroke(); }, now); c.restore();
}

/* Your own fireplace, with room for twelve things that you didn't ask for. */
function mantelpiece(shelf, spaces) {
  const pic = el("canvas", { width: 744, height: 300, className: "bench", role: "img", "aria-label": shelf.length ? `The mantelpiece. On it there is ${shelf.map(g => g.name).join(", ")}` : "The mantelpiece, with nothing on it" }), c = pic.getContext("2d"), began = performance.now();
  requestAnimationFrame(function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = "round";
    c.fillStyle = "#d9cfae"; c.fillRect(0, 0, 372, 150); c.fillStyle = "#cdbf96"; for (let x = 9; x < 372; x += 24) for (let y = 12; y < 150; y += 24) { c.beginPath(); c.arc(x + (y % 48 > 20 ? 12 : 0), y, 2.2, 0, 7); c.fill(); }
    c.strokeStyle = INK; c.lineWidth = 1.5; const box = (k, x, y, w, h) => { c.fillStyle = k; c.fillRect(x, y, w, h); c.strokeRect(x, y, w, h); };
    box("#a9553c", 70, 72, 232, 90); c.lineWidth = .7; for (let y = 82, i = 0; y < 150; y += 10, i++) { c.beginPath(); c.moveTo(70, y); c.lineTo(302, y); for (let x = 82 + (i % 2) * 12; x < 302; x += 24) { c.moveTo(x, y); c.lineTo(x, y - 10); } c.stroke(); }
    c.lineWidth = 1.5; box("#2b211c", 126, 90, 120, 62); box("#7b4f2f", 146, 138, 80, 9);
    for (let i = 0; i < 5; i++) { const x = 154 + i * 16, h = 20 + scatter(i, 3) * 12 + (calm ? 0 : Math.sin(now / 170 + i * 2) * 4); for (const [k, part] of [["#d9622b", 1], ["#f2b33d", .55]]) { c.fillStyle = k; c.beginPath(); c.moveTo(x - 9 * part, 139); c.quadraticCurveTo(x - 7 * part, 139 - h * part * .6, x, 139 - h * part); c.quadraticCurveTo(x + 7 * part, 139 - h * part * .6, x + 9 * part, 139); c.fill(); } }
    box("#8a5a35", 4, 60, 364, 12); shelf.forEach((g, i) => { c.save(); c.translate(22 + i * 328 / (spaces - 1), 60); giftOn(c, g.gift, now); c.restore(); });
    requestAnimationFrame(paint);
  });
  return pic;
}

/* The front door, from the inside. */
function doorway(p, holding) {
  const pic = el("canvas", { width: 744, height: 300, className: "bench", role: "img", "aria-label": p ? `${p.name}, on the doorstep` : "The front door, with nobody at it" }), c = pic.getContext("2d"), began = performance.now();
  requestAnimationFrame(function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; c.setTransform(2, 0, 0, 2, 0, 0); c.strokeStyle = INK; c.lineWidth = 1.5; c.lineJoin = "round"; const box = (k, x, y, w, h) => { c.fillStyle = k; c.fillRect(x, y, w, h); c.strokeRect(x, y, w, h); };
    c.fillStyle = "#d9cfae"; c.fillRect(0, 0, 372, 150); c.fillStyle = "#a9835a"; c.fillRect(0, 132, 372, 18); box("#f3ecd8", 128, -6, 116, 140);
    c.save(); c.beginPath(); c.rect(138, -2, 96, 134); c.clip(); c.fillStyle = "#cfe0e4"; c.fillRect(138, -2, 96, 90); c.fillStyle = "#a9b96a"; c.fillRect(138, 84, 96, 50); c.fillStyle = "#dcc9a0"; c.beginPath(); c.moveTo(178, 84); c.lineTo(194, 84); c.lineTo(222, 134); c.lineTo(150, 134); c.fill();
    for (const x of [142, 158, 208, 224]) box("#f7efd9", x, 72, 7, 20); c.restore(); c.strokeRect(138, -2, 96, 134);
    if (p) { c.save(); c.translate(186, 128 + (calm ? 0 : Math.sin(now / 700) * .8)); figureOn(c, sitter({ ...p, activity: "", inside: "" }), 3.4); c.restore(); }
    if (holding === "cake") { c.save(); c.translate(186, 111); c.strokeStyle = INK; c.lineWidth = 1.2; c.fillStyle = "#fff"; c.beginPath(); c.ellipse(0, 4, 17, 3.4, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#c98f55"; c.beginPath(); c.roundRect(-11, -8, 22, 11, 2); c.fill(); c.stroke(); c.fillStyle = "#f7d9dd"; c.beginPath(); c.roundRect(-12, -11, 24, 5, 2); c.fill(); c.stroke(); c.restore(); }
    // The door itself is open, and has been hung with the coats.
    c.fillStyle = "#3f6a5d"; c.beginPath(); c.moveTo(138, -2); c.lineTo(100, -10); c.lineTo(100, 142); c.lineTo(138, 132); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#e0a93f"; c.beginPath(); c.arc(107, 70, 2.6, 0, 7); c.fill(); c.stroke();
    box("#7b4f2f", 268, 30, 78, 6); for (const [x, k, h] of [[282, "#b8412f", 62], [306, "#c99a2e", 54], [331, "#4d7a45", 68]]) { c.fillStyle = k; c.beginPath(); c.moveTo(x - 4, 36); c.lineTo(x + 4, 36); c.lineTo(x + 10, 36 + h); c.lineTo(x - 10, 36 + h); c.closePath(); c.fill(); c.stroke(); }
    box("#8d5a4a", 150, 137, 72, 8);
    requestAnimationFrame(paint);
  });
  return pic;
}

async function drawFavours(said = "") {
  const d = await get("favours"), entering = tab !== "favours"; tab = "favours"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Small favours")], words = said || d.ended || d.said, says = el("p", { className: "answer", role: "status", hidden: !words }, words);
  if (!d.here) return fill(head, el("p", {}, "If you lived here, people would come to your front door and want things. They would remember whether you did them, and the ones whom you had helped would owe you a favour."), el("button", { className: "action", onclick: () => drawYou().catch(() => {}) }, "Move in"));
  const send = (body, now) => async () => { for (const b of content.querySelectorAll(".asks")) b.disabled = true; const got = await post("favours", body).catch(() => ({ ok: false, said: "They didn’t catch that. Try again." })); if (tab !== "favours") return; if (got.ok) sound.clack(); if (now) content.scrollTop = 0; await drawFavours(got.said); };
  const button = (label, body, plain = false, more = {}) => el("button", { className: `action asks${plain ? " plain" : ""}`, onclick: send(body, true), ...more }, label);
  // Whoever owes you one, and what they could do about it. Nobody can be asked for something that isn't going on.
  const JOBS = [["case", "Ask around", "ask who didn’t take it"], ["stranger", "The stranger", "sit near the stranger"], ["plot", "My plot", "see to your allotment"], ["tale", "Gossip", "tell you something that you didn’t know"]].filter(([k]) => d.wants && d.wants[k]);
  const owed = d.owed && (d.owed.length || d.heard.length) && !d.away ? [el("h3", { className: "gap" }, "People who owe you one"), d.owed.length ? d.owed.map(p => el("div", { className: "line owing" }, link(p), el("div", {}, JOBS.map(([k, label, does]) => el("button", { className: "action plain small asks", "aria-label": `Ask ${p.name} to ${does.replace("your ", "my ").replace(" you ", " me ").replace("you didn", "I didn")}`, onclick: send({ do: "owed", who: p.id, what: k }, true) }, label))))) : el("p", { className: "quiet" }, "Nobody, at the moment. You have had it all back."),
    d.owed.length ? el("p", { className: "quiet gap" }, `Each of them will do one thing for you. They could ${JOBS.map(j => j[2]).join(", or ")}.`) : null, d.heard.length ? el("details", { className: "gap", open: false }, el("summary", {}, "What people have done for you"), d.heard.map(t => el("p", {}, t))) : null] : [];
  const shelf = [...owed, el("h3", { className: "gap" }, "Your mantelpiece"), mantelpiece(d.shelf, d.spaces), d.shelf.length ? d.shelf.map(g => el("div", { className: "line" }, `${g.name[0].toUpperCase()}${g.name.slice(1)}. `, el("span", { className: "quiet" }, `From ${g.by}, ${g.date}, because ${g.why}.`))) : el("p", { className: "quiet" }, "There is room on it for twelve things. People here don’t say thank you. They give you something.")];
  // Things happen while you are looking at this: you find somebody, or somebody finds you.
  const seen = JSON.stringify(d); (async () => { while (tab === "favours") { await new Promise(r => setTimeout(r, 2500)); if (tab !== "favours" || !says.isConnected) return; const next = await get("favours").catch(() => null); if (next && says.isConnected && JSON.stringify(next) !== seen) return drawFavours().catch(() => {}); } })();
  if (d.away) return fill(head, el("p", {}, "You are away, staying in somebody else’s village. Whoever it was has gone home."), shelf);
  if (!d.on) return fill(head, says, doorway(null), el("p", {}, "There is nobody at the door. Somebody will want something in a day or two."), shelf);
  const by = d.by, days = `You have ${d.left === 1 ? "until this time tomorrow" : `${d.left} days`}.`;
  if (!d.yes) return fill(head, says, doorway(by), el("p", {}, link(by), " is on the doorstep, and ", { dish: `is holding ${d.what}. “I’ve had this for eleven years,” says ${by.first}, “and I can’t think whose it is. I can’t very well go round asking.”`,
    note: "has an envelope. “I’d take it myself,” they say, “but then I would have to be there when it was read. You won’t look inside, will you?”", secret: "looks both ways. “I’ve got to tell somebody,” they say. “You won’t say anything, will you? People are bound to ask.”", hens: "has a bucket. “It’s the hens,” they say. “We’re not speaking. It’s only for two days.”" }[d.kind].replace(/they say/g, `says ${by.first}`)),
    el("div", { className: "row gap" }, button("Say yes", { do: "answer", yes: true }), button("Say that you’re busy", { do: "answer", yes: false }, true)), shelf);
  const looking = d.looking && !said ? el("p", {}, `You are looking for ${d.looking}. You will find them when you find them.`) : null;
  if (d.kind === "dish") return fill(head, says, el("p", {}, `You have ${d.what}, and ${by.first} would like it to go back to whoever it belongs to. All that `, link(by), ` can remember is somebody who ${d.clues[0]}, who ${d.clues[1]}, and who ${d.clues[2]}.`),
    el("p", { className: "quiet" }, `It was one of these six. Click on a name to find out about them. ${days} If you get it wrong twice, somebody will keep it.`), looking,
    el("div", { className: "doorstep" }, d.crowd.map(p => { const face = el("canvas", { width: 144, height: 164, "aria-hidden": "true" }), c = face.getContext("2d"), no = d.wrong.includes(p.id) || !p.here; c.scale(2, 2); c.translate(36, 76); figureOn(c, sitter({ ...p, activity: "", inside: "" }), 2.7); return el("div", { className: `${no ? "no" : ""}` }, face, link(p), no ? el("i", {}, "not theirs") : el("button", { className: "action plain small asks", "aria-label": `Take it to ${p.name}`, disabled: d.looking === p.first, onclick: send({ do: "take", who: p.id }, true) }, "Take it")); })), shelf);
  if (d.kind === "note") return fill(head, says, el("p", {}, "You have a note from ", link(by), " to ", link(d.to), `. ${days}`), d.read ? [el("blockquote", { className: "noted" }, d.text), el("p", { className: "quiet" }, `You could always hope that ${d.to.first} doesn’t look at the envelope. Some people would.`)] : el("p", { className: "quiet" }, "It isn’t stuck down very well."), looking,
    el("div", { className: "row gap" }, d.looking ? null : button(`Take it to ${d.to.first}`, { do: "take", who: d.to.id }), d.read ? null : button("Read it", { do: "peek" }, true)), shelf);
  if (d.kind === "secret") return fill(head, says, d.asking ? doorway(d.asking, "cake") : null, d.asking ? el("p", {}, link(d.asking), ` has come round with a cake, and wants to know what ${by.first} said to you.`) : el("p", {}, `${d.asked ? "Somebody else is" : "People are"} bound to ask. Until then, there is nothing to do except know it.`),
    d.asking ? el("div", { className: "row gap" }, button("Say nothing", { do: "reply", how: "nothing" }), button("Make something up", { do: "reply", how: "lie" }, true), button("Tell them", { do: "reply", how: "tell" }, true)) : null,
    el("p", { className: "gap" }, "This is what ", link(by), " told you:"), el("blockquote", { className: "noted" }, `“${d.text}.”`), shelf);
  return fill(head, says, el("p", {}, "You have said that you will see to the hens for ", link(by), `, on two different days. ${d.fed ? "One of them is done." : days}`), d.going ? el("p", {}, "You are on your way, or in among them.") : d.today ? el("p", { className: "quiet" }, "They have been fed today, whatever they tell you.") : el("div", { className: "row gap" }, button("Take the bucket", { do: "feed" })), shelf);
}
