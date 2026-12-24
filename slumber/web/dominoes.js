/* Dominoes in the pub. The table is drawn here, but the rules, and what the other person is up to, are in dominoes.py. */
"use strict";

const BONE = { long: 36, wide: 18, gap: 1 }, TABLE = { w: 372, h: 340, x: 186, y: 203, edge: 14 }, SIDE = { you: ["#c0392f", 324], them: ["#2f5b86", 308] };
/* Where the spots go on half a domino that is lying on its side. */
const PIPS = [[], [[0, 0]], [[-1, -1], [1, 1]], [[-1, -1], [0, 0], [1, 1]], [[-1, -1], [1, -1], [-1, 1], [1, 1]], [[-1, -1], [1, -1], [0, 0], [-1, 1], [1, 1]], [[-1, -1], [0, -1], [1, -1], [-1, 1], [0, 1], [1, 1]]];
let pubTable = null, fromHere = 0;        // the table, and which game was last scrolled to

/* One domino, by its middle. */
function drawBone(c, x, y, turn, a, b, size = 1) {
  const L = BONE.long / 2, w = BONE.wide / 2, shape = (tint) => { c.fillStyle = tint; c.beginPath(); c.roundRect(-L, -w, L * 2, w * 2, 3); c.fill(); };
  c.save(); c.translate(x + 1.2 * size, y + 1.8 * size); c.rotate(turn); c.scale(size, size); shape("#1a120a55"); c.restore();
  c.save(); c.translate(x, y); c.rotate(turn); c.scale(size, size); shape("#f8f1df"); c.strokeStyle = INK; c.lineWidth = 1; c.stroke();
  c.strokeStyle = "#2b262299"; c.lineWidth = .9; c.beginPath(); c.moveTo(0, -w + 3); c.lineTo(0, w - 3); c.stroke(); c.fillStyle = "#b98d3a"; c.beginPath(); c.arc(0, 0, 1.6, 0, 7); c.fill();
  c.fillStyle = "#221e1b"; for (const [spots, side] of [[a, -1], [b, 1]]) for (const [u, v] of PIPS[spots]) { c.beginPath(); c.arc(side * L / 2 + u * 4.9, v * 4.9, 1.85, 0, 7); c.fill(); }
  c.restore();
}

/* Where everything lies. The first one goes in the middle. The line runs off to the right and then turns down, and
 * off to the left and then turns up, so that the two halves never meet. */
function boneLine(line, first) {
  const { long: L, wide: w, gap } = BONE, places = new Array(line.length); if (!line.length) return places;
  const [a, b] = line[first], half = (a === b ? w : L) / 2; places[first] = { x: TABLE.x, y: TABLE.y, turn: a === b ? Math.PI / 2 : 0, a, b };
  const arm = (ones, out) => {
    const down = out; let dx = out, dy = 0, x = TABLE.x + out * (half + gap), y = TABLE.y, row = y, twin = a === b;
    for (const [i, inner, outer] of ones) {
      const need = inner === outer ? w : L, cx = x - dx * (gap + w / 2), cy = y - dy * (gap + w / 2), wide = (twin ? L : w) / 2 + gap;      // the middle of the last square
      if (dx && (dx > 0 ? x + need > TABLE.w - TABLE.edge : x - need < TABLE.edge)) { x = cx; y = cy + down * wide; dx = 0; dy = down; }
      else if (dy && Math.abs(cy - row) >= L) { out = -out; x = cx + out * wide; y = row = cy; dx = out; dy = 0; }
      twin = inner === outer; places[i] = { x: x + dx * need / 2, y: y + dy * need / 2, turn: Math.atan2(dy, dx) + (twin ? Math.PI / 2 : 0), a: inner, b: outer }; x += dx * (need + gap); y += dy * (need + gap);
    }
  };
  arm(line.slice(first + 1).map(([l, r], i) => [first + 1 + i, l, r]), 1); arm(line.slice(0, first).map(([l, r], i) => [i, r, l]).reverse(), -1);
  return places;
}

/* The nth hole on the cribbage board. The last one is in the middle, at the end. */
const pegHole = (n, y) => n > 30 ? [347, 316] : [n ? 82 + (n - 1) * 7.9 + Math.floor((n - 1) / 5) * 3.6 : 72, y];

function layTable() {
  const pic = el("canvas", { width: TABLE.w * 2, height: TABLE.h * 2, className: "bench dominoes", role: "img" }), c = pic.getContext("2d"), room = new Room(pic, world.places.pub), began = performance.now();
  const T = { pic, line: [], first: 0, theirs: 0, shown: [], score: [0, 0], was: [0, 0], pegs: [0, 0], who: "", name: "", watching: [], here: [], flying: null, offer: null, busy: false, playing: false };
  const figure = (id, x, y, size) => { const f = figures.get(id); if (!f) return; c.save(); c.translate(x, y); c.scale(size, size); room.person(id === T.who ? { ...f, activity: "" } : f, 0, 0, false); c.restore(); };
  const glass = (x, y, full) => { c.fillStyle = "#f7f4e855"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.moveTo(x - 8, y - 24); c.lineTo(x + 8, y - 24); c.lineTo(x + 6, y); c.lineTo(x - 6, y); c.closePath(); c.fill(); if (full > 0) { const t = y - 1 - 21 * full; c.fillStyle = "#b9772a"; c.fillRect(x - 6, t, 12, y - 1 - t); c.fillStyle = "#fbf3dd"; c.fillRect(x - 6.6, t - 3, 13.2, 4); } c.stroke(); };
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const { w: W, h: H } = TABLE;
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#4a3222"; c.fillRect(0, 0, W, H); c.fillStyle = "#c99a5e"; c.fillRect(0, 0, W, 90); for (const x of [-4, 118, 245, 367]) room.box(x, 0, 9, 90, "#5a4030"); c.lineWidth = 1.6; room.box(-2, -2, W + 4, 9, "#5a4030"); room.window(36, 22, 50, 44);
    for (const y of [36, 62]) room.shelf(264, y, 94, (x, y, i) => { room.box(x, y - 15, 6, 15, ["#4d7a45", "#c08a2d", "#7a3f34", "#8fb0b8"][(i + y) % 4]); room.box(x + 1.6, y - 20, 3, 5, "#4a3a2c"); });
    room.spots = []; if (T.playing) { T.watching.forEach((id, i) => figure(id, [104, 272][i], 128, 1.45)); figure(T.who, 186, 139 + (calm || !T.busy ? 0 : Math.sin(now / 160) * .8), 1.9); } else T.here.slice(0, 5).forEach((id, i, all) => figure(id, W / 2 + (i - (all.length - 1) / 2) * 58, 134, 1.7));
    // The table, with what is on it.
    c.fillStyle = "#875833"; c.strokeStyle = INK; c.lineWidth = 1.5; c.beginPath(); c.moveTo(12, 82); c.lineTo(360, 82); c.lineTo(394, H + 4); c.lineTo(-22, H + 4); c.closePath(); c.fill(); c.stroke(); c.strokeStyle = "#5a371f66"; c.lineWidth = 1;
    for (let i = 1; i < 7; i++) { c.beginPath(); c.moveTo(12 + i * 50, 83); c.lineTo(-22 + i * 59.5, H); c.stroke(); } c.strokeStyle = "#5a371f55"; c.lineWidth = 2; for (const [x, y, r] of [[52, 262, 13], [330, 150, 12]]) { c.beginPath(); c.arc(x, y, r, .4, 6.1); c.stroke(); }
    glass(324, 112, .72); glass(300, 104, 0); c.save(); c.translate(50, 104); c.rotate(-.12); c.fillStyle = "#a8433a"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.moveTo(-19, -12); c.lineTo(18, -13); c.lineTo(20, 11); c.lineTo(-18, 12); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#f7f0dc"; c.font = "9px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("CRISPS", .5, 2); c.restore();
    if (!T.playing) { for (let i = 0; i < 28; i++) { const x = 96 + scatter(i, 41) * 180, y = 140 + scatter(i, 42) * 96; c.save(); c.translate(x, y); c.rotate(scatter(i, 43) * 6); c.fillStyle = "#1a120a55"; c.fillRect(-17, -7, 36, 18); c.fillStyle = "#2b2622"; c.strokeStyle = "#110d0b"; c.lineWidth = 1; c.beginPath(); c.roundRect(-18, -9, 36, 18, 3); c.fill(); c.stroke(); c.strokeStyle = "#55493f"; c.beginPath(); c.roundRect(-15, -6, 30, 12, 2); c.stroke(); c.restore(); } }
    if (T.shown.length) T.shown.forEach(([a, b], i, all) => drawBone(c, 186 + (i - (all.length - 1) / 2) * 22, 101, Math.PI / 2, b, a));
    else for (let i = 0; i < T.theirs; i++) { const x = 186 + (i - (T.theirs - 1) / 2) * 17; c.fillStyle = "#1a120a55"; c.fillRect(x - 6, 113, 14, 4); c.fillStyle = "#2b2622"; c.strokeStyle = "#110d0b"; c.lineWidth = 1; c.beginPath(); c.roundRect(x - 7, 89, 14, 25, 2); c.fill(); c.stroke(); c.fillStyle = "#55493f"; c.fillRect(x - 5, 91, 10, 1.6); }
    const fly = T.flying && Math.min(1, (now - T.flying.began) / 320), places = boneLine(T.line, T.first);
    places.forEach((p, i) => { if (T.flying && T.flying.at === i) return; drawBone(c, p.x, p.y, p.turn, p.a, p.b); });
    if (T.flying) { const p = places[T.flying.at], k = 1 - (1 - fly) ** 3; if (p) drawBone(c, T.flying.x + (p.x - T.flying.x) * k, T.flying.y + (p.y - T.flying.y) * k, p.turn + (1 - k) * 1.2, p.a, p.b, 1 + (1 - k) * .5); if (fly >= 1) T.flying = null; }
    if (T.offer) for (const o of T.offer) { c.globalAlpha = calm ? .6 : .55 + Math.sin(now / 240) * .2; drawBone(c, o.p.x, o.p.y, o.p.turn, o.p.a, o.p.b); c.globalAlpha = 1; c.strokeStyle = "#ffd97a"; c.lineWidth = 2; c.save(); c.translate(o.p.x, o.p.y); c.rotate(o.p.turn); c.beginPath(); c.roundRect(-BONE.long / 2 - 2, -BONE.wide / 2 - 2, BONE.long + 4, BONE.wide + 4, 4); c.stroke(); c.restore(); }
    if (T.playing) {
      c.fillStyle = "#1a120a55"; c.fillRect(13, 298, 350, 38); c.lineWidth = 1.2; room.box(10, 295, 350, 38, "#c39a62"); c.fillStyle = "#3a2a1c"; for (const [, y] of Object.values(SIDE)) for (let n = 0; n <= 30; n++) { const [x] = pegHole(n, y); c.beginPath(); c.arc(x, y, 1.5, 0, 7); c.fill(); }
      c.beginPath(); c.arc(...pegHole(31), 3, 0, 7); c.fill(); c.font = "12px Fell, Georgia, serif"; for (const [i, k] of ["you", "them"].entries()) { const [tint, y] = SIDE[k]; c.fillStyle = "#2b1c10"; c.textAlign = "left"; c.fillText(i ? T.name : "You", 15, y + 4, 34); c.textAlign = "right"; c.fillText(T.score[i], 65, y + 4);
        T.pegs[i] = calm || Math.abs(T.score[i] - T.pegs[i]) < .05 ? T.score[i] : T.pegs[i] + (T.score[i] - T.pegs[i]) * .14; const from = Math.floor(T.pegs[i]), [xa, ya] = pegHole(from, y), [xb, yb] = pegHole(Math.min(31, from + 1), y), k2 = T.pegs[i] - from, hop = Math.sin(k2 * Math.PI) * 5; if (T.was[i] !== T.score[i]) peg(...pegHole(T.was[i], y), tint); peg(xa + (xb - xa) * k2, ya + (yb - ya) * k2 - hop, tint); }
    }
    requestAnimationFrame(paint);
  })(began);
  function peg(x, y, tint) { c.fillStyle = "#1a120a66"; c.beginPath(); c.arc(x + 1, y + 1.4, 3.4, 0, 7); c.fill(); c.fillStyle = tint; c.strokeStyle = INK; c.lineWidth = .9; c.beginPath(); c.arc(x, y, 3.4, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#ffffff88"; c.beginPath(); c.arc(x - 1, y - 1.1, 1, 0, 7); c.fill(); }
  return T;
}

async function drawDominoes(said = "", again = false) {
  const d = await get("dominoes"), entering = tab !== "dominoes"; if (entering && again) return; tab = "dominoes"; chosen = null; if (entering) content.scrollTop = fromHere = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const g = d.game, on = g && !g.done, fresh = !pubTable || !pubTable.pic.isConnected, T = pubTable = fresh ? layTable() : pubTable, cap = (t) => t[0].toUpperCase() + t.slice(1), holes = (n) => `${n} hole${n === 1 ? "" : "s"}`;
  Object.assign(T, { line: g ? g.line : [], first: g ? g.first : 0, theirs: g ? g.theirs : 0, shown: g ? g.shown : [], score: g ? g.score : [0, 0], was: g ? g.was : [0, 0], who: g ? g.who.id : "", name: g ? g.who.first : "", watching: d.watching, here: d.here.map(p => p.id), offer: null, busy: false, playing: Boolean(g) }); if (fresh) T.pegs = [...T.score];
  T.pic.setAttribute("aria-label", g ? `A table in the pub, with ${g.who.name} on the other side of it. ${g.line.length ? `The line is ${g.line.map(t => t.join("-")).join(", ")}. The ends come to ${g.total}.` : "There is nothing on it yet."}` : "A table in the pub, with the dominoes face down on it");
  const says = el("div", { className: "answer says", role: "status" }), say = (text) => { if (text) says.append(el("p", {}, text)); }, wait = (ms) => new Promise(r => setTimeout(r, calm ? 0 : ms));
  const hand = el("div", { className: "hand", role: "group", "aria-label": "Your dominoes" }), row = el("div", { className: "row" }); let picked = -1, keys = false;

  // Whatever was done comes back as a list of steps, which are gone through one at a time.
  const act = async (body) => {
    if (T.busy) return; T.busy = true; T.offer = null; picked = -1; const here = document.activeElement, at = [...hand.children].indexOf(here), held = keys && (at >= 0 || row.contains(here)); says.replaceChildren(); for (const b of row.children) b.disabled = true;
    const got = await post("dominoes", { ...body, turn: g ? g.turn : 0 }).catch(() => ({ ok: false, said: "The lights flickered, and nobody saw what happened. Try again." })); if (tab !== "dominoes" || !T.pic.isConnected) return;
    if (got.ok && (body.do === "next" || body.do === "start") && got.steps.some(s => !s.said.includes("shakes hands"))) { if (!on || !g.won) { Object.assign(T, { line: [], first: 0, theirs: 7, shown: [], playing: true }); hand.replaceChildren(); } if (body.with) { const p = d.here.find(p => p.id === body.with); Object.assign(T, { who: p.id, name: p.first, score: [0, 0], was: [0, 0], pegs: [0, 0], watching: T.watching.filter(i => i !== p.id) }); } }
    for (const s of got.steps || []) {
      if (s.who === "them") await wait(620); if (!T.pic.isConnected || tab !== "dominoes") return;
      if (s.tile) {
        const left = s.end === "left" && T.line.length; T.line = left ? [s.tile, ...T.line] : [...T.line, s.tile]; if (left) T.first++;
        if (s.who === "them") T.theirs--; else for (const b of hand.children) if (b.value === [...s.tile].sort().join("-")) b.classList.add("gone");
        if (!calm) T.flying = { at: left ? 0 : T.line.length - 1, x: 186, y: s.who === "them" ? 100 : TABLE.h + 20, began: performance.now() }; await wait(300); sound.clack();
      } else if (/knock/i.test(s.said) && s.who) sound.rap();
      T.score = s.score; T.was = s.was; say(s.said); await wait(s.who === "you" ? 120 : 200);
    }
    if (tab !== "dominoes" || !T.pic.isConnected) return; await drawDominoes(got.ok ? "" : got.said, true); if (held && pubTable) pubTable.focus(Math.max(0, at));
  };
  const go = (body) => () => act(body).catch(() => { T.busy = false; });
  const button = (label, body, plain, off) => el("button", { className: `action${plain ? " plain" : ""}`, disabled: Boolean(off), onclick: go(body) }, label);
  const controls = () => {
    const t = picked >= 0 && g.yours[picked], where = (m) => `${m.end === "left" ? "\u2190 Left" : "Right \u2192"}, for ${d.counting ? m.points ? holes(m.points) : "nothing" : m.total}`;
    row.replaceChildren(...(t ? t.moves.map(m => button(where(m), { do: "play", tile: t.tile, end: m.end })) : [g.won ? button("Shake hands", { do: "next" }) : g.result ? button("Shuffle, and deal again", { do: "next" }) : button("Knock on the table", { do: "knock" }, !g.knock, !g.knock), button("Count that again", { do: "check" }, true, !g.claim)]));
  };
  const pick = (i) => {
    if (T.busy) return; const t = g.yours[i]; if (!t.moves.length) { says.replaceChildren(el("p", {}, g.result || g.won ? "That hand is over." : `The ${t.name} does not go anywhere.`)); return; }
    if (t.moves.length === 1) return go({ do: "play", tile: t.tile, end: t.moves[0].end })();
    picked = picked === i ? -1 : i; T.offer = picked < 0 ? null : t.moves.map(m => { const left = m.end === "left", [a, b] = t.tile, inside = left ? g.line[0][0] : g.line.at(-1)[1], laid = left ? [a === inside ? b : a, inside] : [inside, a === inside ? b : a], line = left ? [laid, ...g.line] : [...g.line, laid]; return { end: m.end, p: boneLine(line, g.first + (left ? 1 : 0))[left ? 0 : line.length - 1] }; });
    [...hand.children].forEach((b, k) => b.setAttribute("aria-pressed", k === picked)); controls();
  };
  const onkeydown = (e) => {
    keys = true; const way = { ArrowLeft: -1, ArrowRight: 1 }[e.key], at = [...hand.children].indexOf(document.activeElement); if (e.key === "Escape" && picked >= 0) return pick(picked); if (!way || at < 0) return; e.preventDefault();
    if (picked >= 0) go({ do: "play", tile: g.yours[picked].tile, end: way < 0 ? "left" : "right" })(); else hand.children[(at + way + hand.children.length) % hand.children.length].focus({ preventScroll: true });
  };
  hand.onkeydown = onkeydown; hand.onpointerdown = row.onpointerdown = () => { keys = false; }; row.onkeydown = () => { keys = true; };
  T.pic.onclick = (e) => { if (!T.offer || T.busy) return; const r = T.pic.getBoundingClientRect(), k = TABLE.w / r.width, x = (e.clientX - r.left) * k, y = (e.clientY - r.top) * k, near = [...T.offer].sort((a, b) => Math.hypot(a.p.x - x, a.p.y - y) - Math.hypot(b.p.x - x, b.p.y - y))[0]; if (Math.hypot(near.p.x - x, near.p.y - y) < 40) go({ do: "play", tile: g.yours[picked].tile, end: near.end })(); };
  T.focus = (at) => { const list = [...hand.children], next = list.slice(at).concat(list.slice(0, at)).find(b => !b.classList.contains("no")) || row.querySelector("button:not(:disabled)"); if (next) next.focus({ preventScroll: true }); };
  if (on) {
    hand.replaceChildren(...g.yours.map((t, i) => {
      const face = el("canvas", { width: 72, height: 136, "aria-hidden": "true" }), c = face.getContext("2d"), best = [...new Set(t.moves.map(m => m.points))].sort((a, b) => b - a); c.scale(3.6, 3.6); drawBone(c, 9.6, 18.6, Math.PI / 2, t.tile[1], t.tile[0]);
      return el("button", { value: t.tile.join("-"), className: t.moves.length ? "" : "no", "aria-pressed": false, "aria-label": `${cap(t.name)}${t.moves.length ? d.counting ? `, worth ${best.join(" or ")}` : "" : ", does not go"}`, onclick: () => pick(i) }, face, el("span", { "aria-hidden": "true" }, t.moves.length && d.counting ? best.join("/") : "\u00a0"));
    })); controls();
  }
  if (said) say(said); else if (on) { if (g.waited && entering) say("The landlord lifts off the tea towel. Nobody has touched it."); g.said.forEach(say); } else if (g) g.said.forEach(say); else say(d.said);
  const others = d.here.filter(p => !(on && p.id === g.who.id)), tally = (won, lost, first) => `You ${won}, ${first} ${lost}.`;
  const choose = on ? null : d.why ? el("p", { className: "gap" }, `${cap(d.why)}.`) : [el("h3", { className: "gap" }, g ? "Another game?" : "Who would you like to play?"), others.map(p => el("div", { className: "line" }, el("button", { className: "action", onclick: go({ do: "start", with: p.id }) }, p.name), " ", el("span", { className: "quiet" }, p.tally ? `${tally(...p.tally, p.first)} ${cap(p.ways[0])}.` : "You have not played them before.")))];
  fill(el("button", { className: "link", onclick: () => openTab("news") }, "Back"), el("h2", { className: "gap" }, `Dominoes at ${d.pub}`), T.pic, on ? [hand, row] : null, says, on && g.note ? el("p", { className: "quiet gap" }, g.note) : null, choose,
    on ? el("div", { className: "line row small" }, el("button", { className: "link", onclick: go({ do: "count", on: !d.counting }) }, d.counting ? "Don't tell me what they are worth" : "Tell me what they are worth"), g.won ? null : el("button", { className: "link", onclick: go({ do: "stop" }) }, "Put them back in the box")) : null,
    el("h3", { className: "gap" }, "How it goes"), el("p", {}, "Put down a domino that matches one end of the line, and add up the two ends. Every three in the total is worth a hole on the board, and so is every five, so fifteen is worth eight. A double lies across the end, and counts twice for as long as it is there."),
    el("p", { className: "gap" }, `If you can't go, you knock. Going out is worth one more hole, and the first to ${d.target} wins. You can leave it whenever you like, and the landlord will put a tea towel over it.`),
    el("div", { className: "beermat", role: "group", "aria-label": "What each total is worth" }, d.worth.map(([n, p]) => el("span", {}, el("b", {}, String(n)), ` is ${p}`))),
    el("p", {}, "Not everybody pegs what they should. If you don't believe it, ask them to count that again. If they were right, it costs you a hole."),
    el("h3", { className: "gap" }, "The slate behind the bar"), el("p", {}, d.rank, d.beaten ? ` You have beaten ${d.beaten} of the ${d.players} people who play.` : ""), d.slate.map(s => el("div", { className: "line" }, link(s), `. ${tally(s.won, s.lost, s.first)} `, el("span", { className: "quiet" }, s.ways.map(w => `${cap(w)}.`).join(" ")))));
  // If it does not all fit in the window, go straight to the table.
  if (on && fromHere !== g.number && says.offsetTop + says.offsetHeight - content.offsetTop > content.clientHeight) content.scrollTop = T.pic.offsetTop - content.offsetTop - 8; fromHere = on ? g.number : 0;
  // People come and go. If you are only choosing, the list keeps up with them.
  if (!on) { const key = (d) => JSON.stringify([d.why, d.here.map(p => p.id)]), look = setInterval(async () => { if (tab !== "dominoes" || pubTable !== T || !T.pic.isConnected || !says.isConnected) return clearInterval(look); if (T.busy || content.contains(document.activeElement)) return; const now = await get("dominoes").catch(() => null); if (now && key(now) !== key(d) && !T.busy && says.isConnected && tab === "dominoes") { clearInterval(look); await drawDominoes("", true); } }, 2500); }
}
