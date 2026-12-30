/* Conkers, at the edge of the green. slumber/conkers.py says what comes of each blow. The timing is here. */
"use strict";

const THWACK = { w: 372, h: 300, x: 186, y: 214, string: 104, near: 32 };      // where a conker hangs when it is hanging still
/* The hole is at the top. Cracks come from how much of it is left. */
function drawConker(c, x, y, r, one, whole = 100, turn = 0) {
  c.save(); c.translate(x, y); c.rotate(turn); c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = Math.max(1.4, r / 11);
  const outline = () => { c.beginPath(); if (one.shape === "flat") { c.moveTo(-r * .62, -r * .78); c.bezierCurveTo(r * .5, -r * 1.25, r * 1.2, -r * .6, r, r * .2); c.bezierCurveTo(r * .8, r * 1.05, -r * .2, r * 1.05, -r * .62, r * .8); c.closePath(); } else if (one.shape === "lumpy") { c.moveTo(0, -r * .9); c.bezierCurveTo(r * .9, -r * 1.2, r * 1.2, -r * .1, r * .8, r * .35); c.bezierCurveTo(r * .75, r * 1.1, -r * .1, r * .8, -r * .4, r * .9); c.bezierCurveTo(-r * 1.2, r * .8, -r * 1.05, -r * .1, -r * .8, -r * .4); c.bezierCurveTo(-r * .7, -r * .95, -r * .25, -r * .8, 0, -r * .9); } else c.ellipse(0, 0, r, r * .95, 0, 0, 7); };
  outline(); c.fillStyle = ["#7d4a2c", "#833f1e", "#8a3a16"][one.shine]; c.fill(); c.save(); c.clip();
  c.fillStyle = "#d8bd92"; c.beginPath(); c.ellipse(0, -r * .86, r * .6, r * .3, 0, 0, 7); c.fill(); c.strokeStyle = "#00000022"; c.lineWidth = r / 12; for (const k of [.55, .8]) { c.beginPath(); c.ellipse(0, r * .1, r * k, r * k * .9, 0, .5, 2.6); c.stroke(); }
  c.strokeStyle = "#fff"; c.globalAlpha = [.12, .4, .85][one.shine]; c.lineWidth = r * .14; c.beginPath(); c.arc(0, 0, r * .66, 3.5, 4.3); c.stroke(); c.globalAlpha = 1;
  c.strokeStyle = "#f0dcb4"; c.lineWidth = Math.max(1, r / 14); for (let i = 0; i < Math.ceil((100 - whole) / 13); i++) { const a = scatter(i, 7) * 6.28; let px = Math.cos(a) * r, py = Math.sin(a) * r; c.beginPath(); c.moveTo(px, py); for (let j = 1; j < 4; j++) { px = Math.cos(a) * r * (1 - j * .27) + (scatter(i * 5 + j, 3) - .5) * r * .4; py = Math.sin(a) * r * (1 - j * .27) + (scatter(i * 5 + j, 9) - .5) * r * .4; c.lineTo(px, py); } c.stroke(); }
  c.restore(); outline(); c.strokeStyle = INK; c.lineWidth = Math.max(1.4, r / 11); c.stroke(); if (one.hole) { c.fillStyle = INK; c.beginPath(); c.arc(r * .35, r * .3, r * .1, 0, 7); c.fill(); } c.restore();
}
const conkerPicture = (one, whole, side = 60) => { const pic = el("canvas", { width: side * 2, height: side * 2, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); drawConker(c, side / 2, side / 2, side * [.27, .34, .41][one.size], one, whole); return pic; };
/* Somebody close up, with a face. The shoulders are at x, y, and a grown-up is the same size as a child would like to be. */
function bustOf(c, o, x, y, size, look = 0, glum = false) {
  const child = o.age < 16, tall = (child ? .55 + o.age * .02 : { short: .88, middling: 1, tall: 1.13 }[o.height]) * 1.15, k = size * (child ? .88 : 1), f = sitter({ ...o, activity: "", inside: "" }), top = y - 2.9 * k; c.save(); c.translate(x, y + 11 * k); figureOn(c, f, k / tall); c.restore();
  c.save(); c.fillStyle = c.strokeStyle = INK; c.lineCap = "round"; c.lineWidth = k * .2; for (const s of [-1, 1]) { c.beginPath(); if (o.shut) { c.arc(x + s * 1.05 * k, top, .42 * k, .3, 2.84); c.stroke(); } else { c.arc(x + (s * 1.05 + look) * k, top + .1 * k, .3 * k, 0, 7); c.fill(); } } c.beginPath(); if (glum) c.arc(x + look * k, top + 2.1 * k, .85 * k, 3.7, 5.72); else c.arc(x + look * k, top + .7 * k, 1.05 * k, .5, 2.64); c.stroke(); c.restore(); return { k, f };
}
/* How far from the middle theirs has swung, in pixels. The worse they are at holding it, the further and the faster. */
const wobbleOf = (still, t) => { const far = [24, 36, 47, 58][still], fast = [1.7, 2.1, 2.4, 2.8][still]; return far * (Math.sin(t * fast) * .8 + Math.sin(t * fast * 1.62 + 1) * .2 * still); };

async function drawConkers(said = "") {
  const d = await get("conkers"), entering = tab !== "conkers"; tab = "conkers"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Conkers")], says = el("p", { className: "answer", role: "status", hidden: !said }, said);
  const record = d.won ? el("p", { className: "quiet gap" }, `You have won ${d.won === 1 ? "one match" : `${d.won} matches`}, and the best that you have ever had was ${d.bestcalled}. ${d.best < d.need ? `${d.needcalled[0].toUpperCase()}${d.needcalled.slice(1)} gets a gold star.` : "People still talk about it."}`) : el("p", { className: "quiet gap" }, `${d.needcalled[0].toUpperCase()}${d.needcalled.slice(1)} gets a gold star.`);
  if (!d.up) return fill(head, says, el("p", {}, d.season ? "It isn’t light yet. They will be under the tree after nine." : "There aren’t any. They come down from late September, and by the middle of November it’s all over."), d.mine ? el("p", {}, `Yours is in a drawer. It’s ${d.mine.called}, and a year in there will do it no end of good.`) : null, record);
  const send = async (body, quiet) => { const got = await post("conkers", body).catch(() => ({ ok: false, said: "The string has got into a knot. Try again." })); if (tab !== "conkers") return; if (got.ok && !quiet && sound.on && sound.audio) sound.plop(); await drawConkers(got.said); };
  if (d.match) return conkerMatch(d, head, says);
  const found = d.found.length ? el("div", { className: "conkers" }, d.found.map(one => el("div", { className: "found" }, conkerPicture(one, 100), el("p", {}, one.looks, one.sinks === null ? null : el("b", {}, one.sinks ? " It sinks." : " It floats.")), el("div", { className: "row" }, el("button", { className: "action small", onclick: () => send({ do: "take", which: one.n }) }, "This one"), one.sinks === null && d.dips ? el("button", { className: "action plain small", onclick: () => send({ do: "dip", which: one.n }) }, "Try it in the bucket") : null)))) : el("p", { className: "quiet" }, "You have been through all of them. There will be some more in the morning.");
  const tips = el("p", { className: "quiet" }, `Everybody wants a big shiny one, and everybody is wrong. A good one sinks. ${d.dips ? `You can try ${d.dips === 1 ? "one more" : "two"} in the bucket today.` : "The bucket is empty until tomorrow."}`);
  if (!d.mine) return fill(head, el("p", {}, "These came down in the night. ", el("b", {}, "Choose one, and it goes on a string."), " Then you can hit other people’s with it."), says, tips, found, record);
  const m = d.mine, free = d.others.filter(o => !o.played);
  fill(head, says, el("div", { className: "myconker" }, conkerPicture(m, m.whole, 96), el("div", {}, el("h3", {}, `Yours is ${m.called}`), el("p", {}, `${m.state}${m.old ? " It has been in a drawer, and is like a bullet." : ""}${m.soaked ? " It smells of chips." : ""}`), m.soaked ? null : el("button", { className: "action plain small", onclick: () => send({ do: "soak" }) }, "Soak it in vinegar"))),
    m.soaked ? null : el("p", { className: "quiet" }, "Vinegar makes it harder. It is also cheating, and some people have very good noses."),
    el("h3", { className: "gap" }, free.length ? "Who has got one today" : "Everybody has gone in"), free.length ? el("p", {}, "If you break theirs, yours gets everything that theirs has ever beaten, and one more. ", el("b", {}, "The cracks don’t mend.")) : el("p", {}, "There will be three more people under the tree tomorrow."),
    el("div", { className: "conkers" }, free.map(o => { const face = el("canvas", { width: 100, height: 120, "aria-hidden": "true" }), k = face.getContext("2d"); k.scale(2, 2); bustOf(k, o, 25, 47, 5.6); return el("div", { className: "found" }, face, el("p", {}, el("b", {}, o.name), ` has ${o.called}. ${o.first} ${o.says[0].toLowerCase()}${o.says.slice(1)}`), el("div", { className: "row" }, el("button", { className: "action small", onclick: () => send({ do: "challenge", who: o.id }) }, `Challenge ${o.first}`))); })),
    el("details", { className: "gap" }, el("summary", {}, "Look under the tree for another"), el("p", {}, `You can only have one at once, so this would be the end of ${m.score ? `your ${m.called.split(" ")[1]}` : "the one that you’ve got"}.`), tips, found), record);
}

function conkerMatch(d, head, says) {
  const o = d.others.find(one => one.id === d.match.who), theirs = { size: 1, shine: o.look, shape: ["round", "lumpy", "flat"][o.look] }, r = (one) => [15, 18, 21][one.size], { w, h, x: X, y: Y, string: L } = THWACK;
  const pic = el("canvas", { width: w * 2, height: h * 2, className: "bench conkering", role: "img", "aria-label": `${o.name}, holding a conker out on a string, not very still` }), c = pic.getContext("2d"), go = el("button", { className: "action" }, "Hit it");
  const left = { you: d.mine.whole, them: d.match.whole }, words = el("p", { className: "blow", "aria-live": "polite" }, says.textContent || (d.match.round ? "Your turn." : "You go first.")), wait = (ms) => new Promise(done => setTimeout(done, ms)), began = performance.now();
  let turn = "you", swing = null, struck = -9999, bits = null, busy = false, held = null, shown = began;
  const offset = (now) => turn === "you" ? wobbleOf(o.still, (now - began) / 1000) : Math.sin(now / 600) * 6, TAKES = 330;
  const land = (mine, whole, missed) => { const now = performance.now(); if (missed) return; struck = now; left[mine ? "them" : "you"] = whole; if (sound.on && sound.audio) sound.clack(); if (!whole) { bits = { from: now, one: mine ? theirs : d.mine }; if (sound.on && sound.audio) sound.snap(); } };
  const hitIt = async () => {
    if (busy || !pic.isConnected) return; busy = true; go.disabled = true; swing = { from: performance.now() }; await wait(TAKES); const off = Math.abs(offset(performance.now())), how = Math.round(Math.max(0, 1 - off / THWACK.near) * 100); held = performance.now();
    const got = await post("conkers", { do: "hit", how }).catch(() => ({ ok: false, said: "The string has got into a knot. Try again." })); if (!pic.isConnected || tab !== "conkers") return; if (!got.ok) return drawConkers(got.said);
    for (const [i, blow] of got.blows.entries()) {
      if (blow.by === "strings") { words.textContent = `The strings are in a tangle, and ${o.first} shouted “Strings!” first. That is an extra go.`; await wait(1500); continue; }
      if (blow.by === "them") { turn = "them"; held = null; swing = null; await wait(750); swing = { from: performance.now() }; await wait(TAKES); held = performance.now(); if (!pic.isConnected || tab !== "conkers") return; }
      const mine = blow.by === "you"; land(mine, mine ? blow.theirs : blow.mine, blow.missed); left.you = blow.mine; left.them = blow.theirs;
      words.textContent = mine ? (blow.missed ? "You missed, and hit your own knee." : blow.good > 85 ? "Right in the middle!" : blow.good > 50 ? "A good hit." : "You caught the edge of it.") : (blow.missed ? `${o.first} missed, and says that it was the wind.` : blow.good > 75 ? `${o.first} got yours right in the middle.` : `${o.first} hit yours.`);
      await wait(i === got.blows.length - 1 && !got.over ? 900 : 1100); if (!pic.isConnected || tab !== "conkers") return;
    }
    if (got.over) { await wait(500); if (got.over === "won" && sound.on && sound.audio) sound.crowd(); if (pic.isConnected && tab === "conkers") await drawConkers(got.said); return; }
    turn = "you"; swing = held = null; busy = false; go.disabled = false; if (document.activeElement === document.body) go.focus({ preventScroll: true });
  };
  go.onclick = pic.onclick = hitIt;
  fill(head, el("p", {}, `${o.name} has ${o.called}. `, el("b", {}, "Hit it as it goes through the ring."), " Yours takes a moment to get there. After that, it’s their turn."), pic, el("div", { className: "row gap" }, go), words, el("p", { className: "quiet" }, `${o.first} ${o.says[0].toLowerCase()}${o.says.slice(1)}`));
  const string = (ax, ay, bx, by) => { c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.moveTo(ax, ay); c.lineTo(bx, by); c.stroke(); c.strokeStyle = "#e9dcbc"; c.lineWidth = 1.6; c.stroke(); };
  const arm = (ax, ay, bx, by, coat, skin) => { c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = 19; c.beginPath(); c.moveTo(ax, ay); c.lineTo(bx, by); c.stroke(); c.strokeStyle = coat; c.lineWidth = 15; c.stroke(); c.fillStyle = skin; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.arc(bx, by, 9, 0, 7); c.fill(); c.stroke(); };
  const me = figures.get(state.you), paint = (now) => {
    if (!pic.isConnected && now - began > 1000) return; now = Math.max(now, shown); shown = now; c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = darkness() > .5 ? "#7f8fa6" : "#cfe0e2"; c.fillRect(0, 0, w, h); c.fillStyle = "#a9b26b"; c.fillRect(0, 196, w, h);
    c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(0, 196); c.lineTo(w, 196); c.stroke(); c.fillStyle = "#6d4a33"; c.fillRect(300, 0, 44, 214); c.strokeRect(300, -4, 44, 218); for (let i = 0; i < 26; i++) { c.fillStyle = ["#d29a3c", "#b8692f", "#8f9a45"][i % 3]; c.beginPath(); c.arc(180 + scatter(i, 4) * 200, scatter(i, 6) * 40 - 8, 17, 0, 7); c.fill(); }
    for (let i = 0; i < 22; i++) { c.fillStyle = ["#c98a34", "#a8562a"][i % 2]; c.save(); c.translate(scatter(i, 11) * w, 206 + scatter(i, 12) * 88); c.rotate(scatter(i, 13) * 6); c.beginPath(); c.ellipse(0, 0, 7, 3, 0, 0, 7); c.fill(); c.restore(); }
    const { k, f } = bustOf(c, o, 58, 208, 10.5, .5, Boolean(bits) && bits.one === theirs);
    const mineHits = turn === "you", hand = [X + (mineHits ? 0 : -62), Y - L], myHand = [X + (mineHits ? 62 : 0), Y - L], jolt = Math.max(0, 1 - (now - struck) / 700), off = held && mineHits && now - held < 90 ? offset(held) : held ? offset(held) * jolt + Math.sin((now - struck) / 90) * 34 * jolt * (mineHits ? -1 : 1) : offset(now);
    const hang = [X + off, Y - Math.abs(off) * .12], from = mineHits ? myHand : hand, way = mineHits ? 1 : -1, reach = Math.hypot(62, L), end = Math.atan2(L, 62), start = end + 3.28, part = swing ? Math.min(1, (now - swing.from) / TAKES) : 0, back = held ? Math.min(1, (now - held) / 420) : 0, a = start + (end - start) * (part * part) + back * .7, long = held ? reach : 67 + (reach - 67) * Math.min(1, part * 1.6), at = [from[0] - way * Math.cos(a) * long, from[1] + Math.sin(a) * long];
    // The one that is hitting waits above the hand, and then goes back and round, like the hand of a clock
    if (!swing) { at[0] = from[0] + way * 26; at[1] = from[1] - 62 + Math.sin(now / 500) * 2; }
    if (mineHits && !held) { c.save(); c.setLineDash([5, 5]); c.strokeStyle = "#fffaf0"; c.lineWidth = 2.5; c.beginPath(); c.arc(X, Y, 25, 0, 7); c.stroke(); c.restore(); }
    const gone = bits ? (bits.one === theirs ? "them" : "you") : "", hangs = mineHits ? "them" : "you", hits = mineHits ? "you" : "them", one = { you: d.mine, them: theirs };
    const straps = (who, hx, hy, [px, py]) => { if (gone === who) return string(hx, hy, hx + Math.sin(now / 200) * 5, hy + 58); string(hx, hy, px, py); drawConker(c, px, py, r(one[who]), one[who], left[who], Math.atan2(py - hy, px - hx) - Math.PI / 2); };
    straps(hangs, mineHits ? hand[0] : myHand[0], Y - L, hang); straps(hits, from[0], from[1], at);
    arm(58 + 2.4 * k, 218, hand[0] - 4, hand[1], world.coats[o.coat], f.skin); arm(w + 10, 250, myHand[0] + 6, myHand[1], me ? world.coats[me.coat] || "#c08a2d" : "#c08a2d", me ? me.skin : "#e8bd95");
    if (bits && !calm) { const t = (now - bits.from) / 1000; if (t < 1.6) for (let i = 0; i < 11; i++) { const b = scatter(i, 21) * 6.28, v = 70 + scatter(i, 22) * 130; c.save(); c.translate(X + Math.cos(b) * v * t, Y + Math.sin(b) * v * t - 40 * t + 190 * t * t); c.rotate(t * 7 + i); c.fillStyle = i % 3 ? "#833f1e" : "#ead9b0"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.moveTo(-6, -4); c.lineTo(6, -5); c.lineTo(3, 6); c.closePath(); c.fill(); c.stroke(); c.restore(); } }
    if (now - struck < 160) { c.strokeStyle = "#fffaf0"; c.lineWidth = 3; for (let i = 0; i < 8; i++) { const b = i * .785; c.beginPath(); c.moveTo(X + Math.cos(b) * 26, Y + Math.sin(b) * 26); c.lineTo(X + Math.cos(b) * 38, Y + Math.sin(b) * 38); c.stroke(); } }
    requestAnimationFrame(paint);
  }; requestAnimationFrame(paint);
}
