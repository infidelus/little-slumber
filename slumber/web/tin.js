/* The tin on the green: choosing what goes in it, the stick on the map, and taking it all out again. The waiting is done by tin.py. */
"use strict";

const KEEPSAKES = {
  photo(b, l) { b("#fffaf0", () => c4(-22, -17, 44, 34)); b("#b99a6b", () => c4(-18, -13, 36, 26), 1); for (const x of [-9, 0, 9]) { b("#6b4a2f", () => { TINPEN.moveTo(x - 4, 11); TINPEN.lineTo(x, -1); TINPEN.lineTo(x + 4, 11); }, 1); b("#e8d2a6", () => TINPEN.arc(x, -4, 3.4, 0, 7), 1); } },
  guess(b, l) { b("#f3e2b8", () => c4(-22, -14, 44, 28)); l(1.4, INK, () => { TINPEN.moveTo(-22, -14); TINPEN.lineTo(0, 4); TINPEN.lineTo(22, -14); }); b("#a5412f", () => TINPEN.arc(0, 4, 5, 0, 7)); },
  names(b, l) { b("#fffaf0", () => c4(-15, -20, 30, 40)); for (let y = -14; y < 17; y += 5) l(1.3, "#3d6690", () => { TINPEN.moveTo(-10, y); TINPEN.lineTo(4 + (y * y) % 7, y); }); },
  paper(b, l) { b("#eee4cb", () => c4(-18, -20, 36, 40)); l(3, INK, () => { TINPEN.moveTo(-12, -14); TINPEN.lineTo(12, -14); }); b("#b8ab8c", () => c4(-12, -8, 12, 11), 1); for (let y = -7; y < 16; y += 4) l(1, "#6b6250", () => { TINPEN.moveTo(y < 4 ? 3 : -12, y); TINPEN.lineTo(12, y); }); },
  conker(b, l) { b("#7a3b22", () => TINPEN.ellipse(0, 2, 16, 14, 0, 0, 7)); b("#d9bf94", () => TINPEN.ellipse(1, -7, 9, 4.6, 0, 0, 7), 1); l(2, "#c98a64", () => TINPEN.arc(0, 2, 10, 2.4, 3.4)); },
  bun(b, l) { b("#d59a52", () => { TINPEN.moveTo(-20, 11); TINPEN.bezierCurveTo(-24, -18, 24, -18, 20, 11); TINPEN.quadraticCurveTo(0, 17, -20, 11); }); l(2.4, "#f0c98a", () => { TINPEN.moveTo(-10, -6); TINPEN.quadraticCurveTo(-3, -11, 5, -9); }); for (const [x, y] of [[-9, 3], [2, -1], [10, 4], [-1, 8], [13, -3]]) b("#3a2420", () => TINPEN.arc(x, y, 1.8, 0, 7), .5); },
  clock(b, l) { for (const s of [-1, 1]) { b("#c9a24a", () => TINPEN.ellipse(s * 10, -15, 7, 5, s * .6, 0, 7)); l(3, INK, () => { TINPEN.moveTo(s * 9, 13); TINPEN.lineTo(s * 13, 19); }); } b("#a5412f", () => TINPEN.arc(0, 1, 16, 0, 7)); b("#fffaf0", () => TINPEN.arc(0, 1, 11.5, 0, 7), 1); l(2, INK, () => { TINPEN.moveTo(5, 5); TINPEN.lineTo(0, 1); TINPEN.lineTo(4, -7); }); },
  lid(b, l) { b("#5d86a8", () => { TINPEN.moveTo(-21, 9); TINPEN.bezierCurveTo(-18, -11, 18, -11, 21, 9); }); b("#fffaf0", () => c4(-23, 8, 46, 5)); b("#c9a24a", () => TINPEN.arc(0, -11, 5, 0, 7)); for (const x of [-9, 0, 9]) b("#f3ead2", () => TINPEN.arc(x, 1, 2.4, 0, 7), .6); },
  key(b, l) { l(7, INK, () => TINPEN.arc(-11, 0, 8, 0, 7)); l(4, "#b8b4aa", () => TINPEN.arc(-11, 0, 8, 0, 7)); for (const [w, tint] of [[7, INK], [4, "#b8b4aa"]]) l(w, tint, () => { TINPEN.moveTo(-3, 0); TINPEN.lineTo(20, 0); TINPEN.moveTo(18, 0); TINPEN.lineTo(18, 8); TINPEN.moveTo(11, 0); TINPEN.lineTo(11, 6); }); },
};
let TINPEN = null, packing = { things: [], years: 5, guess: "", note: "" }, takenOut = 0;
const c4 = (x, y, w, h) => TINPEN.rect(x, y, w, h);
function keepsake(key) {
  const pic = el("canvas", { width: 128, height: 104, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.translate(32, 27); c.lineCap = c.lineJoin = "round"; TINPEN = c;
  KEEPSAKES[key]((tint, draw, wide = 1.5) => { c.beginPath(); draw(); c.closePath(); c.fillStyle = tint; c.fill(); c.strokeStyle = INK; c.lineWidth = wide; c.stroke(); }, (wide, tint, draw) => { c.beginPath(); draw(); c.strokeStyle = tint; c.lineWidth = wide; c.stroke(); }); return pic;
}

/* Everybody who was passing, squinting, in the brown that all old photographs go. */
function oldPhotograph(people) {
  const W = 340, H = 190, pic = el("canvas", { width: W * 2, height: H * 2, className: "oldphoto", role: "img", "aria-label": `An old photograph of ${people.map(p => p.name).join(", ")}` }), c = pic.getContext("2d"); c.scale(2, 2);
  c.fillStyle = "#cfe0e6"; c.fillRect(0, 0, W, 110); c.fillStyle = "#9db877"; c.fillRect(0, 104, W, H); c.fillStyle = "#6d8f55"; for (let x = -4; x < W + 20; x += 26) { c.beginPath(); c.arc(x, 100, 17 + scatter(x, 2, 87) * 9, 0, 7); c.fill(); } c.fillStyle = "#b98a62"; c.fillRect(232, 44, 78, 58); c.fillStyle = "#6b4a3a"; c.beginPath(); c.moveTo(222, 48); c.lineTo(244, 18); c.lineTo(300, 18); c.lineTo(320, 48); c.fill(); c.fillStyle = "#4b3a30"; c.fillRect(264, 68, 15, 34);
  const small = people.filter(p => p.age < 16), big = people.filter(p => p.age >= 16), row = (list, y, k, gap) => list.forEach((p, i) => { c.save(); c.translate(W / 2 + (i - (list.length - 1) / 2) * gap, y); figureOn(c, sitter({ ...p, activity: "", inside: "" }), k); c.restore(); }); row(big, 146, 2.7, Math.min(50, 300 / Math.max(1, big.length))); row(small, 172, 2.7, 58);
  c.globalCompositeOperation = "color"; c.fillStyle = "#a07c48"; c.fillRect(0, 0, W, H); c.globalCompositeOperation = "multiply"; c.fillStyle = "#f6e3bd"; c.fillRect(0, 0, W, H); c.globalCompositeOperation = "source-over"; return pic;
}

async function drawTin(said = "") {
  const d = await get("tin"), entering = tab !== "tin"; tab = "tin"; chosen = null; if (entering) { content.scrollTop = 0; takenOut = 99; }
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The tin on the green")], says = el("p", { className: "answer", role: "status", hidden: !said }, said), again = (t) => drawTin(t).catch(() => {});
  const send = async (body) => { const got = await post("tin", body).catch(() => ({ ok: false, said: "The spade has gone. Try again." })); if (tab !== "tin") return false; if (!got.ok) { says.hidden = false; says.textContent = got.said; says.scrollIntoView({ block: "nearest" }); return false; } return true; };
  const years = (n) => n === 1 ? "one year" : `${NUMBERED[n] || (n === 10 ? "ten" : n)} years`;
  // What came up, one thing at a time if it has only just done so
  const contents = (t, upTo = 99) => [el("p", { className: "quiet" }, `Buried on ${t.buried}, and dug up on ${t.opened}.`), t.found.slice(0, upTo).map(f => el("section", { className: "keepsake" }, f.photo ? null : keepsake(f.thing), el("div", {}, el("b", {}, f.name), el("p", {}, f.text)),
    f.photo ? el("div", { className: "wholerow" }, oldPhotograph(f.photo), f.photo.map(p => el("div", { className: "line" }, link(p), `, who was ${p.age}. `, el("span", { className: p.here ? "" : "quiet" }, p.text)))) : null)), upTo > t.found.length && t.note ? el("section", { className: "keepsake note" }, el("div", {}, el("b", {}, "And a note, in your own handwriting"), el("p", {}, `“${t.note}”`))) : null];
  if (d.down) {
    const n = d.down; return fill(head, el("p", {}, `There is a tin under the green. You buried it on ${n.buried}, and nobody may look until ${n.due}.`),
      n.ready ? [el("p", {}, d.light ? "And that has come. Somebody has brought a spade, and everybody else has brought advice." : "And that has come, but it’s dark out there. It can wait until the morning."), says, d.light ? el("button", { className: "action", onclick: async () => { if (await send({ do: "dig" })) { takenOut = 1; if (sound.on && sound.audio) sound.rap(); again(); } } }, "Dig it up") : null]
        : [el("p", { className: "quiet" }, `That is ${n.days === 1 ? "tomorrow" : `${n.days.toLocaleString("en-GB")} days away`}. You aren’t allowed to say what is in it, and by then you may have forgotten.`), el("button", { className: "action", onclick: () => lieDown("tin") }, "Have a nap until then"), n.days > 400 ? el("p", { className: "quiet gap" }, `It will be a long one: about ${n.days > 2500 ? "five or six minutes" : "three minutes"}, for ${years(Math.round(n.days / 365.25))}. You can get up whenever you like, and go back to bed later.`) : null],
      d.opened.length ? [el("h3", { className: "gap" }, "Tins that have come up"), d.opened.map(t => el("details", {}, el("summary", {}, `${t.buried}, for ${years(t.years)}`), contents(t)))] : null);
  }
  const fresh = d.opened[0];
  if (fresh && takenOut <= fresh.found.length + (fresh.note ? 1 : 0)) {
    fill(head, el("p", {}, `It’s up. It was down there for ${years(fresh.years)}, and the lid has gone the colour of tea.`), contents(fresh, takenOut), el("button", { className: "action", id: "nextout", onclick: () => { takenOut++; again(); } }, takenOut < fresh.found.length ? "Take something else out" : fresh.note && takenOut === fresh.found.length ? "There is something at the bottom" : "Put the kettle on"));
    const next = $("#nextout"); if (takenOut > 1) next.focus({ preventScroll: true }); next.scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" }); return;
  }
  packing.things = packing.things.filter(k => d.things.some(t => t[0] === k)); if (!d.guesses.some(g => g[0] === packing.guess)) packing.guess = "";
  const left = el("p", { className: "quiet", "aria-live": "polite" }), envelope = el("div", { className: "gap" }, el("h3", {}, "What does it say in the envelope?"), d.guesses.map(([key, text]) => el("label", { className: "guess" }, el("input", { type: "radio", name: "guess", value: key, checked: key === packing.guess, onchange: () => { packing.guess = key; } }), ` ${text}.`)));
  const note = el("textarea", { maxLength: d.longest, rows: 3, value: packing.note, "aria-label": "A note to yourself", oninput: () => { packing.note = note.value.replace(/\s+/g, " "); } });
  const tins = d.things.map(([key, name]) => el("button", { className: "action plain", onclick: () => { packing.things = packing.things.includes(key) ? packing.things.filter(k => k !== key) : packing.things.length < d.many ? [...packing.things, key] : packing.things; show(); } }, keepsake(key), el("span", {}, name)));
  const show = () => { tins.forEach((b, i) => b.setAttribute("aria-pressed", String(packing.things.includes(d.things[i][0])))); const n = d.many - packing.things.length; left.textContent = n ? `There is room for ${NUMBERED[n]} ${n === d.many ? "things" : "more"}.` : "It’s full. Somebody is sitting on the lid."; envelope.hidden = !packing.things.includes("guess"); };
  const howLong = el("div", { className: "row chapters" }, d.years.map(n => el("button", { className: "action plain small", "aria-pressed": String(n === packing.years), onclick: (e) => { packing.years = n; for (const b of howLong.children) b.setAttribute("aria-pressed", String(b === e.currentTarget)); } }, years(n)[0].toUpperCase() + years(n).slice(1))));
  fill(head, el("p", {}, `Somebody has an empty biscuit tin, and a spade. Choose ${NUMBERED[d.many]} things to go in it, and say when it may come up. Then nobody is allowed to look.`),
    el("div", { className: "packing" }, tins), left, envelope, el("h3", { className: "gap" }, "A note to yourself, if you like"), note, el("h3", { className: "gap" }, "Leave it there for"), howLong, says,
    el("button", { className: "action gap", onclick: async () => { if (await send({ do: "bury", things: packing.things, years: packing.years, guess: packing.guess, note: packing.note.trim() })) { packing = { things: [], years: packing.years, guess: "", note: "" }; if (sound.on && sound.audio) sound.rap(); await again(); content.scrollTop = 0; } } }, "Put the lid on, and bury it"),
    d.opened.length ? [el("h3", { className: "gap" }, "Tins that have come up"), d.opened.map(t => el("details", {}, el("summary", {}, `${t.buried}, for ${years(t.years)}`), contents(t)))] : null); show();
}

/* On the map: a stick with a label on it, and whatever has grown out of the last one. */
function tinAbout(c, time) {
  const t = state.tin; if (!t) return; c.save(); c.lineCap = c.lineJoin = "round"; c.strokeStyle = INK;
  for (const [x, y, age] of t.trees) {
    const k = Math.min(1, .28 + age * .05), px = (x + .5) * CELL, py = (y + .9) * CELL, sway = calm ? 0 : Math.sin(time / 1700 + x) * .8, up = 46 * k, r = 17 * k, tint = { spring: "#9cc070", summer: "#6f9a4f", autumn: "#cf8a3a" }[state.season]; c.fillStyle = "#00000026"; c.beginPath(); c.ellipse(px, py, 5 + r * .8, 2 + r * .25, 0, 0, 7); c.fill();
    for (const [w, col] of [[4.6 * k + 1.4, INK], [4.6 * k, "#6b4a2f"]]) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(px, py); c.lineTo(px + sway * .5, py - up * .7); if (!tint) { c.moveTo(px, py - up * .45); c.lineTo(px - r * .7, py - up * .9); c.moveTo(px, py - up * .55); c.lineTo(px + r * .7, py - up); c.moveTo(px, py - up * .6); c.lineTo(px + r * .1, py - up * 1.15); } c.stroke(); }
    if (tint) { const round = [[-.6, -.72, .7], [.6, -.75, .72], [0, -1.05, .85], [0, -.7, .7]]; c.fillStyle = INK; for (const [a, b, q] of round) { c.beginPath(); c.arc(px + a * r + sway, py + b * up, q * r + 1, 0, 7); c.fill(); } c.fillStyle = tint; for (const [a, b, q] of round) { c.beginPath(); c.arc(px + a * r + sway, py + b * up, q * r, 0, 7); c.fill(); } }
    if (age < 12) { c.strokeStyle = INK; c.lineWidth = 1; c.fillStyle = "#e9dfc6"; for (const n of [-1, 0, 1]) { c.beginPath(); c.rect(px + n * 7 - 1.5, py - 6, 3, 8); c.fill(); c.stroke(); } c.beginPath(); c.moveTo(px - 9, py - 3); c.lineTo(px + 9, py - 3); c.stroke(); }
  }
  if (t.stick) { const px = (t.stick[0] + .5) * CELL, py = (t.stick[1] + .8) * CELL; c.fillStyle = "#8a6346"; c.beginPath(); c.ellipse(px, py, 9, 3.4, 0, 0, 7); c.fill(); for (const [w, col] of [[3.6, INK], [2, "#c9a06a"]]) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(px, py); c.lineTo(px + 1, py - 19); c.stroke(); } c.fillStyle = t.ready ? "#e0a83c" : "#f3ead2"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.rect(px - 9, py - 25, 20, 9); c.fill(); c.stroke(); c.fillStyle = INK; c.font = "7.5px Alegreya"; c.textAlign = "center"; c.fillText(String(t.until), px + 1, py - 18); }
  c.restore();
}
function tinUnder(x, y) {
  const t = state.tin; if (!t) return ""; if (t.stick && Math.abs((t.stick[0] + .5) * CELL - x) < 11 && y < (t.stick[1] + 1) * CELL && y > (t.stick[1] + .8) * CELL - 26) return "stick";
  return t.trees.some(([a, b, age]) => { const k = Math.min(1, .28 + age * .05); return Math.abs((a + .5) * CELL - x) < Math.max(9, 17 * k) && y < (b + 1) * CELL && y > (b + .9) * CELL - 62 * k; }) ? "tree" : "";
}
