/* The cats, and everybody who thinks they own one. */
"use strict";

/* A portrait, sitting. The more dinners it has had since yesterday, the more of it there is. */
function catPortrait(cat) {
  const pic = el("canvas", { width: 600, height: 420, className: "cat", role: "img", "aria-label": `A portrait of ${cat.name}. ${cat.build}` }); catOn(pic.getContext("2d"), cat); return pic;
}
/* `mood` is "purr" or "cross", or nothing in particular. */
function catOn(c, cat, mood = "", beat = 0) {
  const w = 300, h = 210, fat = 34 + Math.min(cat.dinners, 7) * 7, pale = cat.colour === "#efe6d6", line = pale ? "#6d5f50" : "#1e2623";
  c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#b9c9b2"; c.fillRect(0, 0, w, h); c.fillStyle = "#a5533f"; c.beginPath(); c.ellipse(w / 2, h - 18, 120, 15, 0, 0, 7); c.fill();
  c.lineWidth = 2; c.strokeStyle = line; c.lineJoin = c.lineCap = "round"; c.fillStyle = cat.colour;
  const x = w / 2, floor = h - 18, shape = (draw) => { c.beginPath(); draw(); c.fill(); c.stroke(); };
  const m = cat.marks, white = pale ? "#ffffff" : "#f4efe2";
  c.save(); c.lineWidth = 15; c.beginPath(); c.moveTo(x + fat * .7, floor - 8); if (m.tail === "bent") { c.lineTo(x + fat + 26, floor - 10); c.lineTo(x + fat + 18, floor - 34); c.lineTo(x + fat + 38, floor - 52); } else c.quadraticCurveTo(x + fat + 42, floor - 2, x + fat + 24, floor - 44); c.stroke(); c.strokeStyle = cat.colour; c.lineWidth = 11; c.stroke(); c.restore();
  shape(() => c.ellipse(x, floor - 52, fat, 54, 0, 0, 7));
  shape(() => { c.moveTo(x - 27, 66); c.lineTo(x - 25, 30); c.lineTo(x - 5, 48); }); shape(() => { c.moveTo(x + 27, 66); c.lineTo(x + 25.7, 44); if (m.ears === "torn") { c.lineTo(x + 17, 43); c.lineTo(x + 24, 36); } c.lineTo(x + 25, 30); c.lineTo(x + 5, 48); });
  shape(() => c.ellipse(x, 71, 32, 27, 0, 0, 7));
  if (m.feet === "white") c.fillStyle = white; for (const s of [-1, 1]) shape(() => c.ellipse(x + s * 13, floor - 3, 11, 6, 0, 0, 7));
  if (m.collar === "bell") { c.save(); c.strokeStyle = "#b8412f"; c.lineWidth = 5; c.beginPath(); c.arc(x, 74, 29, .75, Math.PI - .75); c.stroke(); c.restore(); c.fillStyle = "#e0b43c"; shape(() => c.arc(x, 105, 5.5, 0, 7)); }
  // Contented cats have their eyes shut.
  for (const s of [-1, 1]) {
    if (mood ? mood === "purr" : cat.dinners > 3) { c.beginPath(); c.arc(x + s * 13, 66, 6, .2, Math.PI - .2); c.stroke(); }
    else { c.fillStyle = "#d9c04a"; shape(() => c.ellipse(x + s * 13, 67, 6, 6.5, 0, 0, 7)); c.fillStyle = "#1e2623"; c.beginPath(); c.ellipse(x + s * 13, 67, mood === "cross" ? 4.4 : 1.8, 5, 0, 0, 7); c.fill(); }
    c.lineWidth = 1; for (const a of [-.12, .06, .24]) { c.beginPath(); c.moveTo(x + s * 14, 80); c.lineTo(x + s * 48, 80 + a * 34); c.stroke(); } c.lineWidth = 2;
  }
  c.fillStyle = "#d98a86"; c.beginPath(); c.moveTo(x - 4, 75); c.lineTo(x + 4, 75); c.lineTo(x, 80); c.fill(); c.beginPath(); c.moveTo(x, 80); c.quadraticCurveTo(x - 4, 86, x - 9, 82); c.moveTo(x, 80); c.quadraticCurveTo(x + 4, 86, x + 9, 82); c.stroke();
  if (cat.label) { c.strokeStyle = "#e9dcc0"; c.lineWidth = 2; c.beginPath(); c.arc(x, 74, 30, .7, Math.PI - .7); c.lineTo(x - 30, 122); c.stroke(); c.save(); c.translate(x - 30, 122); c.rotate(.16); c.fillStyle = "#f3e3bd"; c.strokeStyle = "#26302e"; c.lineWidth = 1.6; shape(() => { c.moveTo(0, 0); c.lineTo(17, 11); c.lineTo(17, 46); c.lineTo(-17, 46); c.lineTo(-17, 11); c.closePath(); }); c.fillStyle = "#26302e"; c.beginPath(); c.arc(0, 8, 2.2, 0, 7); c.fill(); c.lineWidth = 1.2; for (let i = 0; i < Math.min(5, 1 + cat.label.said.length); i++) { c.beginPath(); c.moveTo(-12, 18 + i * 6); c.quadraticCurveTo(-3, 15 + i * 6, 11 - i % 2 * 5, 18 + i * 6); c.stroke(); } c.restore(); }
  c.lineJoin = c.lineCap = "round"; if (mood === "cross") { c.save(); c.translate(x - 66, 128); c.rotate(-.7); c.strokeStyle = line; c.fillStyle = cat.colour; c.lineWidth = 2; shape(() => c.roundRect(-9, -26, 18, 52, 9)); c.restore(); c.strokeStyle = "#b8412f"; c.lineWidth = 3; for (const i of [0, 1, 2]) { c.beginPath(); c.moveTo(x - 126 + i * 11, 78 + i * 3); c.quadraticCurveTo(x - 122 + i * 11, 98, x - 108 + i * 10, 112); c.stroke(); } }
  if (mood === "purr") { c.fillStyle = "#26302e"; c.font = "italic 17px Alegreya, Georgia, serif"; c.textAlign = "center"; for (const [i, s] of ["prrr", "rrrr", "rrp"].entries()) { c.globalAlpha = .85 - i * .2; c.fillText(s, x + 78 + i * 22, 52 - i * 13 + (beat % 2 ? 2 : 0)); } c.globalAlpha = 1; }
}

/* Where it likes to be stroked. One of the five likes the last thing that you'd expect. */
const CAT_SPOTS = { chin: "Under its chin", ears: "Behind its ears", back: "Along its back", tummy: "Its tummy" }, CAT_LIKES = ["ears", "chin", "back", "tummy", "ears"];
function strokeable(cat) {
  const pic = catPortrait(cat), c = pic.getContext("2d"), says = el("p", { className: "catsays", role: "status" }, "You can stroke it, if it’ll let you."), best = CAT_LIKES[cat.number % 5], fat = 34 + Math.min(cat.dinners, 7) * 7; let joy = 0, times = 0, mood = "", from = null, gone = 0, until = 0, beat = 0;
  const show = (now, text) => { mood = now; if (text) says.textContent = text; pic.classList.toggle("purring", now === "purr" && !calm); catOn(c, cat, mood, ++beat); };
  const stroke = (spot) => {
    if (performance.now() < until) return; const at = sound.on && sound.audio && sound.audio.currentTime; times++;
    if (spot === "tummy" && best !== "tummy") { joy = times = 0; until = performance.now() + 1300; if (at) sound.tone(900, at, .25, .05, 260, "sawtooth"); show("cross", ["Ow. It’s always a trap.", "It has got you with a front paw, and it’s thinking about the back ones.", "No. Not even a bit."][gone++ % 3]); setTimeout(() => { if (pic.isConnected && mood === "cross") show(""); }, 1800); return; }
    if (times > 14) { joy = times = 0; until = performance.now() + 900; return show("", `That was enough. ${cat.name} has remembered something that it had to look at.`); }
    joy = spot === best ? joy + 2 : Math.min(3, joy + 1); const purring = joy >= 6; if (at) for (let i = 0; i < (purring ? 14 : 5); i++) sound.tone(48, at + i * .055, .05, purring ? .09 : .04, 40, "sawtooth");
    show(purring ? "purr" : "", purring ? times > 11 ? "It’s purring so hard that it’s dribbling." : "It’s purring. You can’t get up now." : spot === best ? joy < 3 ? "Oh, it likes that." : "It’s leaning on you." : joy < 3 ? "It doesn’t mind that." : "It’s looking at you, as if there’s somewhere better.");
  };
  const where = (e) => { const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 300 - 150, y = (e.clientY - r.top) / r.height * 210; return Math.abs(x) < 34 && y > 26 && y < 72 ? "ears" : Math.abs(x) < 34 && y >= 72 && y < 104 ? "chin" : Math.hypot(x / (fat + 6), (y - 140) / 58) > 1 ? "" : Math.abs(x) > fat * .55 ? "back" : "tummy"; };
  pic.classList.add("stroke"); pic.onpointerdown = (e) => { const spot = where(e); from = spot && { spot, x: e.clientX, y: e.clientY }; if (from) try { pic.setPointerCapture(e.pointerId); } catch { /* it's only a pretend finger */ } if (spot) stroke(spot); };
  pic.onpointermove = (e) => { if (!from || Math.hypot(e.clientX - from.x, e.clientY - from.y) < 45) return; const spot = where(e); from = { spot: spot || from.spot, x: e.clientX, y: e.clientY }; if (spot) stroke(spot); }; pic.onpointerup = pic.onpointercancel = () => { from = null; };
  return { pic, again: (fresh) => { cat = fresh; catOn(c, cat, mood, beat); }, parts: [pic, says, el("div", { className: "row chapters", role: "group", "aria-label": "Where to stroke it" }, Object.entries(CAT_SPOTS).map(([key, name]) => el("button", { className: "action plain small", onclick: () => stroke(key) }, name)))] };
}
/* Where it has been, with paw prints. The numbers are in the order that it had them. */
function catMap(cat) {
  const at = ([x, y]) => [x * CELL + CELL / 2, y * CELL + CELL * .8], meals = cat.round.slice().reverse(), stops = [at(cat.start), ...meals.map(r => at(r.door)), at(cat.at)], xs = stops.map(s => s[0]), ys = stops.map(s => s[1]), high = 400;
  const k = Math.min(2.4, 744 / (Math.max(...xs) - Math.min(...xs) + 130), high / (Math.max(...ys) - Math.min(...ys) + 130), 9), wide = 744 / k, tall = high / k, keep = (mid, size, all) => Math.max(0, Math.min(all - size, mid - size / 2)), X = keep((Math.max(...xs) + Math.min(...xs)) / 2, wide, painter.w * CELL), Y = keep((Math.max(...ys) + Math.min(...ys)) / 2 - 10, tall, painter.h * CELL);
  const pic = el("canvas", { width: 1488, height: high * 2, className: "bench", role: "img", "aria-label": `A map of where ${cat.name} has been. It’s all listed underneath.` }), c = pic.getContext("2d"); c.setTransform(k * 2, 0, 0, k * 2, -X * k * 2, -Y * k * 2); c.imageSmoothingQuality = "high"; c.drawImage(painter.sheet, X * SHARP, Y * SHARP, wide * SHARP, tall * SHARP, X, Y, wide, tall); c.fillStyle = "#f5ecd430"; c.fillRect(X, Y, wide, tall);
  const paw = (x, y, turn) => { c.save(); c.translate(x, y); c.rotate(turn); c.scale(1 / k, 1 / k); c.fillStyle = "#26302e"; c.beginPath(); c.ellipse(0, 2, 4.6, 3.8, 0, 0, 7); c.fill(); for (const [a, b] of [[-5, -2.5], [-1.8, -5], [1.8, -5], [5, -2.5]]) { c.beginPath(); c.arc(a, b, 1.7, 0, 7); c.fill(); } c.restore(); };
  for (let i = 1; i < stops.length; i++) { const [ax, ay] = stops[i - 1], [bx, by] = stops[i], far = Math.hypot(bx - ax, by - ay), bend = Math.min(26, far * .18) * (i % 2 ? 1 : -1), n = Math.floor(far * k / 21); for (let j = 1; j < n; j++) { const t = j / n, s = Math.sin(t * Math.PI) * bend, px = ax + (bx - ax) * t - (by - ay) / far * s, py = ay + (by - ay) * t + (bx - ax) / far * s, side = (j % 2 ? 4 : -4) / k, turn = Math.atan2(by - ay, bx - ax); paw(px - Math.sin(turn) * side, py + Math.cos(turn) * side, turn + Math.PI / 2); } }
  const used = new Map(); meals.forEach((r, i) => { const [x, y] = at(r.door), key = r.door.join(), n = used.get(key) || 0; used.set(key, n + 1); c.save(); c.translate(x, y); c.scale(1 / k, 1 / k); c.translate((n % 4) * 27, 14 + Math.floor(n / 4) * 27); c.fillStyle = "#e0ae4d"; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.arc(0, 0, 13, 0, 7); c.fill(); c.stroke(); c.fillStyle = INK; c.font = "700 16px Alegreya, Georgia, serif"; c.textAlign = "center"; c.fillText(String(i + 1), 0, 5.5); c.restore(); });
  { const [x, y] = at(cat.at); c.save(); c.translate(x, y); c.scale(2.2 / k, 2.2 / k); const was = pen; pen = c; try { animal(0, 0, cat.colour, .85, 0, false); } finally { pen = was; } c.restore(); } return pic;
}
/* The label. It looks after itself: somebody might write on it while you're here. */
function catLabel(cat, changed) {
  const box = el("div", { className: "catlabel" }), says = el("p", { className: "catsays", role: "status" });
  const send = async (body, keep) => { const got = await post("cats", { cat: cat.number, ...body }).catch(() => ({ ok: false, said: "It has gone under the settee. Try that again." })); if (!box.isConnected) return; if (!keep) says.textContent = got.said; if (got.ok && !keep) await look(); };
  const look = async () => { const fresh = (await get("cats"))[cat.number]; if (!box.isConnected || !fresh) return; const was = JSON.stringify(cat.label && [cat.label.said, cat.label.show]); cat = fresh; changed(cat); if (was !== JSON.stringify(cat.label && [cat.label.said, cat.label.show])) show(); };
  const show = () => { const l = cat.label, asks = { owner: "Is this your cat?", dinner: "This cat has HAD its dinner", name: "What do you call this cat?" };
    box.replaceChildren(...[!l ? el("p", {}, `You could tie one round ${cat.name}’s neck, and see what people write on it. What should it say?`) : null, l ? el("div", { className: "luggage" }, el("b", {}, l.asks), l.said.length ? el("ul", {}, l.said.map((o, i) => el("li", { className: i >= l.said.length - l.new ? "fresh" : "" }, o.text, el("small", {}, link(o.who), `, ${o.when}`)))) : el("p", {}, "Nobody has written on it yet. It might take a day or two.")) : el("div", { className: "row" }, Object.entries(asks).map(([key, text]) => el("button", { className: "action plain", onclick: () => send({ do: "tie", asks: key }) }, text))),
      l && l.full ? el("p", { className: "quiet" }, "There’s no more room on it.") : null, l && l.show ? el("p", {}, "Two of those people think that it’s their cat. You could show everybody. Or you could say nothing, which is what the cat would do.") : null, says, l ? el("div", { className: "row" }, l.show ? el("button", { className: "action", onclick: () => send({ do: "show" }) }, "Show everybody") : null, el("button", { className: "action plain", onclick: () => send({ do: "off" }) }, "Take it off")) : null].filter(Boolean)); if (l && l.new) send({ do: "read" }, true); };
  show(); const tick = setInterval(() => { if (!box.isConnected) return clearInterval(tick); if (cat.label && !document.hidden) look().catch(() => {}); }, 5000); return box;
}

async function drawCats(number) {
  if (number !== undefined) await post("cats", { do: "look", cat: number }).catch(() => {});
  const cats = await get("cats"), all = await get("catwatch"), cat = cats[number], cap = (t) => t[0].toUpperCase() + t.slice(1); tab = "cats"; chosen = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const choose = cats.map((c, i) => i === number ? null : el("button", { className: "link", onclick: () => drawCats(i).catch(() => {}) }, c.name));
  if (!cat) return fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The cats"),
    el("p", {}, "There are five cats in the village. If you add up everybody who owns one, there are rather more. ", el("span", { className: "quiet" }, "Press one, to go over to it.")),
    el("div", { className: "catshow" }, cats.map((c, i) => el("button", { onclick: () => drawCats(i).catch(() => {}) }, catBusy(c), el("b", {}, c.name), el("small", {}, c.doing.name), c.label && c.label.new ? el("small", { className: "written" }, "Somebody has written on its label") : null, el("small", {}, `${c.dinners || "no"} dinner${c.dinners === 1 ? "" : "s"} since yesterday`)))), catAlbum(cats, all));
  const others = cat.homes.slice(1), me = strokeable(cat), going = el("div", {}, catBusy(cat), el("p", { className: "catsays" }, cat.doing.text), el("button", { className: "action", onclick: () => { going.replaceChildren(...me.parts); going.querySelector("button").focus({ preventScroll: true }); } }, `Stroke ${cat.name}`));
  fill(el("button", { className: "link", onclick: () => drawCats().catch(() => {}) }, "All the cats"), el("h2", { className: "gap" }, cat.name), going,
    el("p", {}, `Officially of ${cat.homes[0].place}. ${cat.build} ${cat.text}`),
    others.length ? [el("h3", {}, "Also answers to"), others.map(o => el("div", { className: "weighin" }, el("span", {}, `\u201c${o.name}\u201d`, el("i", {}, `at ${o.place}`)), el("b", {}, `${o.meals} dinners`))),
      el("p", { className: "quiet gap" }, cat.known ? "This has all come out. It has made no difference." : others.length === 1 ? "Neither household knows about the other. Nobody has asked the cat." : "None of them know about the rest. Nobody has asked the cat.")]
      : el("p", { className: "quiet" }, "Nobody else has claimed it yet, but it is working on that."),
    el("h3", {}, "A label"), catLabel(cat, me.again), el("h3", {}, "Where it has been"), catMap(cat), cat.round.length ? cat.round.map((r, i) => el("div", { className: "line" }, el("time", {}, `${cat.round.length - i}. ${cap(r.day)}, ${r.at}`), cap(r.dish), ", from ", link(r.by), ` at ${r.place}`)) : el("p", {}, "No dinners at all, to hear it tell it."),
    el("h3", {}, "The others"), el("div", { className: "also" }, choose));
}
