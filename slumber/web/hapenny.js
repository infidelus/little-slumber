/* Shove ha'penny, on the slate by the window. This draws the board and says how hard you hit it. Where it all ends up is worked out by hapenny.py. */
"use strict";

const BOARD = { w: 372, h: 446, x: 51, k: .9, foot: 408 };
let slateTop = null;
/* The board, once, and then it is kept. The far end is at the top. */
function shoveBoard(b) {
  if (slateTop) return slateTop; slateTop = el("canvas", { width: BOARD.w * 2, height: BOARD.h * 2 }); const c = slateTop.getContext("2d"), up = (y) => BOARD.foot - y * BOARD.k, W = b.wide * BOARD.k, X = BOARD.x; c.scale(2, 2);
  c.fillStyle = "#5b3a26"; c.fillRect(0, 0, BOARD.w, BOARD.h); c.fillStyle = "#6b462e"; for (let y = 0; y < BOARD.h; y += 37) c.fillRect(0, y, BOARD.w, 35); c.strokeStyle = "#4d301f"; c.lineWidth = 1; for (let i = 0; i < 40; i++) { const x = scatter(i, 1, 91) * BOARD.w, y = scatter(i, 2, 91) * BOARD.h; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 26 + scatter(i, 3, 91) * 60, y); c.stroke(); }
  c.fillStyle = "#00000055"; c.fillRect(X - 38, up(b.end) - 2, W + 84, BOARD.foot - up(b.end) + 14); c.fillStyle = "#3a2418"; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.roundRect(X - 42, up(b.end) - 8, W + 84, BOARD.foot - up(b.end) + 12, 5); c.fill(); c.stroke();
  const slate = c.createLinearGradient(X, 0, X + W, 60); slate.addColorStop(0, "#4b5356"); slate.addColorStop(.5, "#5a6265"); slate.addColorStop(1, "#474e51"); c.fillStyle = slate; c.fillRect(X, up(b.end), W, b.end * BOARD.k + 4); c.strokeStyle = "#ffffff10"; for (let i = 0; i < 26; i++) { const x = X + scatter(i, 4, 91) * W, y = up(scatter(i, 5, 91) * b.end); c.beginPath(); c.moveTo(x, y); c.lineTo(Math.min(X + W, x + 5), y - 26); c.stroke(); }
  c.fillStyle = "#ffffff0d"; for (let i = 0; i < b.beds; i += 2) c.fillRect(X, up(b.first + (i + 1) * b.bed), W, b.bed * BOARD.k); c.strokeStyle = "#e9e2cc"; c.lineWidth = 1.3; for (let i = 0; i <= b.beds; i++) { c.beginPath(); c.moveTo(X, up(b.first + i * b.bed)); c.lineTo(X + W, up(b.first + i * b.bed)); c.stroke(); }
  return slateTop;
}
/* A halfpenny, with the king rubbed off. */
function halfpenny(c, x, y, r, face, spin = 0) {
  c.save(); c.translate(x, y); c.fillStyle = "#00000055"; c.beginPath(); c.arc(1.2, 2.2, r, 0, 7); c.fill(); c.fillStyle = face[0]; c.strokeStyle = INK; c.lineWidth = 1.1; c.beginPath(); c.arc(0, 0, r - .5, 0, 7); c.fill(); c.stroke(); c.strokeStyle = face[1]; c.lineWidth = 1; c.beginPath(); c.arc(0, 0, r - 3, 0, 7); c.stroke();
  c.rotate(spin); c.fillStyle = face[1]; c.beginPath(); c.arc(0, -1.6, 2.9, 0, 7); c.fill(); c.beginPath(); c.moveTo(-4.2, 5.4); c.quadraticCurveTo(0, -.6, 4.2, 5.4); c.fill(); c.restore();
}
const YOURS = ["#cf8a4d", "#9a5c2c"], THEIR_COINS = ["#b9c0bd", "#7f8a88"];

async function drawHapenny(said = "") {
  const d = await get("hapenny"), entering = tab !== "hapenny"; tab = "hapenny"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const b = d.board, back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "Shove ha’penny"), done = !d.game || d.game.done, ask = (body) => post("hapenny", body).catch(() => ({ ok: false, said: "The landlord didn’t hear that. Try it again." }));
  const again = async (body) => { const got = await ask(body); if (tab === "hapenny") await drawHapenny(got.ok && body.do === "start" ? "" : got.said); };
  const tally = d.won + d.lost ? el("p", { className: "quiet gap" }, `You have won ${d.won} and lost ${d.lost}.${d.best ? ` Your quickest took ${d.best} goes.` : ""}`) : null;
  const who = done ? d.there.length ? el("div", {}, el("h3", { className: "gap" }, d.game ? "Another game" : "Who is about"), d.there.map(p => el("div", { className: "cutting" }, el("p", {}, link(p), ` ${p.how}.`), el("button", { className: "link", onclick: () => again({ do: "start", with: p.id }) }, `Play ${p.name.split(" ")[0]}`))))
    : el("p", { className: d.game ? "quiet gap" : "answer" }, `${d.why[0].toUpperCase()}${d.why.slice(1)}.`) : null;
  const rules = el("details", { className: "gap" }, el("summary", {}, "How to play shove ha’penny"),
    el("p", {}, "You have five halfpennies each go, and shove them up the board one at a time. The seven spaces between the lines are called beds. If a coin stops in one without touching a line, then it’s worth a chalk there."),
    el("p", {}, "You need two chalks in every bed. Your chalks are down the left, and theirs are down the right. If you get one in a bed that you have already filled, then it goes to them, unless it would win them the game."),
    el("p", {}, "Point to where you want it to go from, and then press and hold. The longer you hold, the harder the shove. There is a mark for how hard the last one was. Or use the left and right arrow keys, and hold the space bar down. Escape means that you have changed your mind."),
    el("p", {}, "You are allowed to knock one coin on with another, and to say afterwards that you meant it."));
  if (!d.game) return fill(back, title, said ? el("p", { className: "answer", role: "status" }, said) : null, el("p", {}, "There is a slate on the table by the window, and a jam jar with five old halfpennies in it. The king has been rubbed off all of them."), who, rules, tally);

  let g = d.game, x = 150, held = 0, busy = false, film = null, coins = done ? (g.won === "you" || !g.their_coins.length ? g.last : g.their_coins) : g.coins, tint = done && coins === g.their_coins ? THEIR_COINS : YOURS, chalks = g.chalks, moving = 0; const FULL = 2200;
  const pic = el("canvas", { width: BOARD.w * 2, height: BOARD.h * 2, className: "bench shoving", tabIndex: done ? -1 : 0, role: done ? "img" : "application" }), c = pic.getContext("2d"), up = (y) => BOARD.foot - y * BOARD.k, across = (v) => BOARD.x + v * BOARD.k;
  const NTHS = ["first", "second", "third", "fourth", "fifth", "sixth", "top"], needs = (side) => { const left = NTHS.filter((_, i) => chalks[side][i] < b.need); return left.length ? left.join(", ") : "none"; };
  const label = () => pic.setAttribute("aria-label", `The board. You still need chalks in these beds: ${needs(0)}. ${g.who.first} still needs: ${needs(1)}.${done ? "" : ` You have ${b.coins - coins.length} coins left. The arrow keys move your hand, and holding the space bar shoves.`}`); label();
  const says = el("p", { className: "answer", role: "status" }, said || g.said), foot = el("div", { className: "row gap" }, g.done ? null : el("button", { className: "action plain", onclick: () => again({ do: "stop" }) }, "Give up"));
  const here = () => pic.isConnected && tab === "hapenny", wait = (ms) => new Promise(r => setTimeout(r, ms));
  const show = async (frames, face) => { tint = face; if (calm) { coins = frames.at(-1); if (sound.on && sound.audio) sound.clack(); return wait(350); } if (sound.on && sound.audio) sound.clack(); film = { frames, from: performance.now() }; await wait(frames.length * 1000 / 60 + 60); film = null; coins = frames.at(-1); };
  const shove = async (hard) => {
    if (busy || g.done) return; busy = true; const got = await ask({ do: "shove", n: g.n, x: Math.round(x), hard }), fresh = got.ok ? await get("hapenny").catch(() => null) : null; if (!here()) return;
    if (!got.ok || !fresh || !fresh.game) { busy = false; return drawHapenny(got.said); }
    const now = fresh.game, over = !now.coins.length && now.last.length && !got.back && got.yours !== undefined; await show(got.film, YOURS); if (!here()) return; g = { ...now, done: false };
    if (got.back) { await wait(400); coins = now.coins; }
    says.textContent = got.yours || got.said;
    if (over) {
      await wait(300); chalks = got.chalks; label();
      if (now.done && now.won === "you") { chalks = now.chalks; label(); if (sound.on) sound.crowd(); await wait(1600); return here() ? drawHapenny() : null; }
      // Your chalks go up first, and then it is their go.
      await wait(1500); coins = []; tint = THEIR_COINS; for (const frames of now.theirs) { if (!here()) return; await show(frames, THEIR_COINS); await wait(calm ? 100 : 380); } if (!here()) return;
      chalks = now.chalks; says.textContent = got.said; label(); await wait(1500); if (!here()) return; if (now.done) return drawHapenny(); coins = []; tint = YOURS; g = now;
    } else g = now;
    busy = false; label();
  };
  const begin = () => { if (!busy && !g.done && !held) held = performance.now(); }, let_go = () => { if (!held) return; const hard = Math.round(Math.min(1, (performance.now() - held) / FULL) * b.hardest); held = 0; shove(hard); }, aim = (v) => { x = Math.max(b.round, Math.min(b.wide - b.round, v)); };
  if (!done) {
    const at = (e) => { const r = pic.getBoundingClientRect(); if (!held) aim(((e.clientX - r.left) / r.width * BOARD.w - BOARD.x) / BOARD.k); };
    pic.onpointermove = at; pic.onpointerdown = (e) => { if (e.button) return; at(e); pic.setPointerCapture(e.pointerId); begin(); }; pic.onpointerup = let_go; pic.onpointercancel = () => { held = 0; }; pic.addEventListener("touchmove", (e) => e.preventDefault(), { passive: false }); pic.oncontextmenu = (e) => e.preventDefault();
    pic.onkeydown = (e) => { if (e.key === "Escape" && held) { held = 0; e.preventDefault(); e.stopPropagation(); return; } if (!/^Arrow(Left|Right)$|^ $|^Enter$/.test(e.key)) return; e.preventDefault(); if (e.key === " " || e.key === "Enter") { if (!e.repeat) begin(); } else moving = e.key === "ArrowLeft" ? -1 : 1; };
    pic.onkeyup = (e) => { if (e.key === " " || e.key === "Enter") let_go(); else if (/^Arrow/.test(e.key)) moving = 0; }; pic.onblur = () => { held = 0; moving = 0; };
  }
  fill(back, title, el("p", {}, "You are playing ", link(g.who), "."), pic, says, foot, who, rules, tally);

  const began = performance.now(); let last = began;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const gone = Math.max(0, Math.min(60, now - last)) / 1000; last = now; if (moving && !held) aim(x + moving * gone * 130);
    c.setTransform(2, 0, 0, 2, 0, 0); c.lineCap = "round"; c.drawImage(shoveBoard(b), 0, 0, BOARD.w, BOARD.h);
    // The chalks, down either side
    chalks.forEach((side, s) => side.forEach((n, i) => { const cx = s ? across(b.wide) + 21 : BOARD.x - 21, cy = up(b.first + (i + .5) * b.bed); if (n >= b.need) { c.strokeStyle = s ? "#a9c4cc" : "#f0d9a4"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(cx - 10, cy + 5); c.lineTo(cx + 10, cy - 5); c.stroke(); } for (let j = 0; j < b.need; j++) { c.strokeStyle = j < n ? "#fffaf0" : "#ffffff26"; c.lineWidth = j < n ? 2.8 : 1.4; c.beginPath(); c.moveTo(cx - 4 + j * 8 + 1, cy - 8); c.lineTo(cx - 4 + j * 8 - 1, cy + 8); c.stroke(); } }));
    const spots = film ? film.frames[Math.max(0, Math.min(film.frames.length - 1, Math.floor((now - film.from) * .06)))] : coins; spots.forEach((p, i) => { if (p) halfpenny(c, across(p[0]), up(p[1]), b.round * BOARD.k, tint, scatter(i, g.number, 92) * 6); });
    if (!done && !busy && !g.done) {
      const pull = held ? Math.max(0, Math.min(1, (now - held) / FULL)) : 0; c.strokeStyle = "#fffaf055"; c.lineWidth = 1; c.setLineDash([3, 5]); c.beginPath(); c.moveTo(across(x), up(b.round * 2)); c.lineTo(across(x), up(b.end)); c.stroke(); c.setLineDash([]); halfpenny(c, across(x), up(0) + 4 + pull * 9, b.round * BOARD.k, YOURS);
      for (let i = coins.length + 1; i < b.coins; i++) halfpenny(c, BOARD.x + 8 + (i - coins.length) * 9 - 38, BOARD.foot - 22, 8, YOURS);
      // How hard, and how hard it was last time
      const L = BOARD.x, W = b.wide * BOARD.k, y = BOARD.h - 14; c.fillStyle = "#2b1a10"; c.beginPath(); c.roundRect(L, y, W, 8, 4); c.fill(); if (pull) { c.fillStyle = "#e0a83c"; c.beginPath(); c.roundRect(L, y, Math.max(8, W * pull), 8, 4); c.fill(); } if (g.n) { c.fillStyle = "#fffaf0"; c.beginPath(); c.moveTo(L + W * g.hard / b.hardest, y + 1); c.lineTo(L + W * g.hard / b.hardest - 5, y - 6); c.lineTo(L + W * g.hard / b.hardest + 5, y - 6); c.fill(); }
    }
    requestAnimationFrame(paint);
  })(began);
}
