/* Darts in the pub. This draws the board and says where the dart went. What it is worth is up to darts.py. */
"use strict";

const OCHE = { w: 372, h: 372, x: 186, y: 186, k: .8 }, CLOCKWISE = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5];

/* The board, once, and then it is kept. */
let bristles = null;
function dartboardPicture() {
  if (bristles) return bristles;
  bristles = el("canvas", { width: OCHE.w * 2, height: OCHE.h * 2 }); const c = bristles.getContext("2d"); c.scale(2, 2);
  c.fillStyle = "#a5713f"; c.fillRect(0, 0, OCHE.w, OCHE.h); c.strokeStyle = "#8a5b30"; c.lineWidth = 1.5; for (let x = 31; x < OCHE.w; x += 62) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, OCHE.h); c.stroke(); }
  c.fillStyle = "#4a2f1a55"; for (let i = 0; i < 46; i++) { const a = scatter(i, 1) * 6.28, r = 172 + scatter(i, 2) * 70; c.beginPath(); c.arc(OCHE.x + Math.cos(a) * r, OCHE.y + Math.sin(a) * r, 1.1, 0, 7); c.fill(); }      // everybody who came before you
  c.translate(OCHE.x, OCHE.y); c.scale(OCHE.k, OCHE.k); c.fillStyle = "#00000044"; c.beginPath(); c.arc(4, 7, 212, 0, 7); c.fill(); c.fillStyle = "#23201f"; c.beginPath(); c.arc(0, 0, 210, 0, 7); c.fill();
  const slice = (i, from, to, tint) => { const a = (i * 18 - 99) * Math.PI / 180, b = a + Math.PI / 10; c.fillStyle = tint; c.beginPath(); c.arc(0, 0, to, a, b); c.arc(0, 0, from, b, a, true); c.closePath(); c.fill(); c.strokeStyle = "#c9c4b4"; c.lineWidth = .8; c.stroke(); };
  CLOCKWISE.forEach((n, i) => { const dark = i % 2 === 0, plain = dark ? "#2b2726" : "#ead9ae", bright = dark ? "#b93a2e" : "#3d7a4d"; slice(i, 18, 97, plain); slice(i, 97, 109, bright); slice(i, 109, 159, plain); slice(i, 159, 171, bright);
    const a = (i * 18 - 90) * Math.PI / 180; c.fillStyle = "#efe8d6"; c.font = "22px Alegreya, Georgia, serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(n, Math.cos(a) * 190, Math.sin(a) * 190 + 1); });
  for (const [r, tint] of [[18, "#3d7a4d"], [8, "#b93a2e"]]) { c.fillStyle = tint; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); c.strokeStyle = "#c9c4b4"; c.lineWidth = .8; c.stroke(); }
  return bristles;
}

/* A dart, by its point. It grows as it is thrown, because it is nearer to you. */
function drawDart(c, x, y, tint, big = 1) {
  c.save(); c.translate(x, y); c.scale(big, big); c.rotate(.5); c.lineCap = "round"; c.strokeStyle = "#0000003a"; c.lineWidth = 3; c.beginPath(); c.moveTo(2, 3); c.lineTo(5, 24); c.stroke();
  c.strokeStyle = "#d9d6cd"; c.lineWidth = 1.4; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 7); c.stroke(); c.strokeStyle = "#8f8a7d"; c.lineWidth = 3.4; c.beginPath(); c.moveTo(0, 7); c.lineTo(0, 15); c.stroke();
  c.fillStyle = tint; c.strokeStyle = INK; c.lineWidth = .8; c.beginPath(); c.moveTo(0, 14); c.lineTo(-5.5, 20); c.lineTo(-5.5, 28); c.lineTo(0, 25); c.lineTo(5.5, 28); c.lineTo(5.5, 20); c.closePath(); c.fill(); c.stroke(); c.restore();
}

async function drawDarts(said = "") {
  const d = await get("darts"), entering = tab !== "darts"; tab = "darts"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "Darts in the pub"), done = !d.game || d.game.done;
  const ask = (body) => post("darts", body).catch(() => ({ ok: false, said: "The landlord didn’t hear that. Try it again." }));
  const again = async (body) => { const got = await ask(body); if (tab === "darts") await drawDarts(got.ok && body.do === "start" ? "" : got.said); };
  const tally = d.won + d.lost ? el("p", { className: "quiet gap" }, `You have won ${d.won} and lost ${d.lost}.${d.best ? ` Your quickest took ${d.best} darts.` : ""}`) : null;
  const who = done ? d.there.length ? el("div", {}, el("h3", { className: "gap" }, d.game ? "Another game" : "Who is about"), d.there.map(p => el("div", { className: "cutting" }, el("p", {}, link(p), ` ${p.how}.`), el("button", { className: "link", onclick: () => again({ do: "start", with: p.id }) }, `Play ${p.name.split(" ")[0]}`))))
    : el("p", { className: d.game ? "quiet gap" : "answer" }, `${d.why[0].toUpperCase()}${d.why.slice(1)}.`) : null;
  const rules = el("details", { className: "gap" }, el("summary", {}, "How to play darts"),
    el("p", {}, "You both start on 301, and take off whatever you score, three darts at a time. You have to finish on exactly nothing. If you go past it, you are bust, and that go doesn’t count."),
    el("p", {}, "The narrow ring round the outside counts double, and the one half way in counts three times. The bull is 50, and the green round it is 25. The number next to 20 is 1, on purpose."),
    el("p", {}, "Your hand won’t keep still, so wait until it wanders to the right place. With a mouse, point and then click. On a phone, hold a finger down and let go to throw. Or use the arrow keys and the space bar. Half a pint is good for the nerves. Several are not."));
  if (!d.game) return fill(back, title, said ? el("p", { className: "answer", role: "status" }, said) : null, d.stolen ? null : el("p", {}, "There is a board next to the fireplace, and three darts in a glass. The clock used to be nearer."), who, rules, tally);

  let g = d.game, aim = [0, -40], flying = null, waiting = false, theirs = done ? g.theirs.length : 0, theirsFrom = 0, after = ""; const mine = done ? [] : g.hand.map(h => h.slice()), W = OCHE.w, H = OCHE.h, held = new Set();
  const pic = el("canvas", { width: W * 2, height: H * 2, className: "bench oche", tabIndex: done ? -1 : 0, role: done ? "img" : "application", "aria-label": done ? "The dartboard" : "The dartboard. The arrow keys aim, and the space bar throws." }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status" }, said || g.said), slate = el("div", { className: "slate" }), foot = el("div", { className: "row gap" });
  let left = g.left.slice(); const inHand = () => 3 - mine.length;
  const chalk = () => slate.replaceChildren(el("div", {}, el("small", {}, "You"), el("b", {}, left[0] - (g.done ? 0 : mine.reduce((n, h) => n + (h[3] || 0), 0)))), el("div", {}, el("small", {}, g.who.first), el("b", {}, left[1])));
  const buttons = () => foot.replaceChildren(...(g.done ? [] : [el("button", { className: "action plain", disabled: !g.more, onclick: async () => { const got = await ask({ do: "half" }); if (!pic.isConnected) return; if (got.ok) { const now = await get("darts"); if (now.game) { g.wobble = now.game.wobble; g.more = now.game.more; } sound.plop(); } says.textContent = got.said; buttons(); } }, "Have a half"), el("button", { className: "action plain", onclick: () => again({ do: "stop" }) }, "Give up")]));
  const wander = (now) => { const t = now / 1000, a = 15 * g.wobble; return [aim[0] + a * (Math.sin(t * 1.7) + .6 * Math.sin(t * 2.9 + 1)), aim[1] + a * (Math.cos(t * 1.3 + 2) + .6 * Math.sin(t * 2.3))]; };
  const throwIt = async () => {
    if (g.done || waiting || flying || theirsFrom || inHand() < 1) return; waiting = true; if (!mine.length) theirs = 0;
    const [ax, ay] = wander(performance.now()), stray = () => (Math.random() + Math.random() + Math.random() - 1.5) * 9, x = Math.round(ax + stray()), y = Math.round(ay + stray());
    flying = { x, y, from: performance.now() }; const got = await ask({ do: "throw", n: g.n, x, y }), fresh = got.ok ? await get("darts").catch(() => null) : null; await new Promise(r => setTimeout(r, Math.max(0, 260 - (performance.now() - flying.from)))); flying = null; if (!pic.isConnected || tab !== "darts") return;
    if (!got.ok || !fresh || !fresh.game) { waiting = false; return drawDarts(got.said); }
    sound.rap(); const over = !fresh.game.hand.length; mine.push(over ? [x, y, "", fresh.game.last.at(-1)[3]] : fresh.game.hand.at(-1)); g = fresh.game; says.textContent = got.yours || got.said; after = got.said;
    if (over) { left = [g.left[0], left[1]]; const thrown = mine.splice(0); if (g.theirs.length) { theirsFrom = performance.now() + 900; mine.push(...thrown.map(h => [h[0], h[1], "", 0])); } else { mine.push(...thrown.map(h => [h[0], h[1], "", 0])); waiting = false; if (g.done) return finish(); } } else waiting = false;
    chalk(); buttons();
  };
  const finish = async () => { if (g.won === "you") sound.crowd(); await new Promise(r => setTimeout(r, 1100)); if (pic.isConnected && tab === "darts") drawDarts(); };
  const at = (e) => { const r = pic.getBoundingClientRect(), up = e.pointerType === "mouse" ? 0 : 46; aim = [((e.clientX - r.left) / r.width * W - OCHE.x) / OCHE.k, ((e.clientY - r.top - up) / r.height * H - OCHE.y) / OCHE.k].map(v => Math.max(-210, Math.min(210, v))); };
  if (!done) {
    let finger = false; pic.onpointermove = (e) => { if (e.pointerType === "mouse" || finger) at(e); }; pic.onpointerdown = (e) => { at(e); if (e.pointerType === "mouse") { if (!e.button) throwIt(); } else { finger = true; pic.setPointerCapture(e.pointerId); } };
    pic.onpointerup = (e) => { if (finger) { finger = false; at(e); throwIt(); } }; pic.onpointercancel = () => { finger = false; }; pic.addEventListener("touchmove", (e) => e.preventDefault(), { passive: false });
    pic.onkeydown = (e) => { if (!/^Arrow|^ $|^Enter$/.test(e.key)) return; e.preventDefault(); if (e.key === " " || e.key === "Enter") { if (!e.repeat) throwIt(); } else held.add(e.key); }; pic.onkeyup = (e) => held.delete(e.key); pic.onblur = () => held.clear();
  }
  chalk(); buttons(); fill(back, title, el("p", {}, "You are playing ", link(g.who), "."), slate, pic, says, foot, who, rules, tally);

  const began = performance.now(); let last = began;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const gone = Math.max(0, Math.min(60, now - last)) / 1000; last = now;
    for (const [key, x, y] of [["ArrowLeft", -1, 0], ["ArrowRight", 1, 0], ["ArrowUp", 0, -1], ["ArrowDown", 0, 1]]) if (held.has(key)) aim = [Math.max(-210, Math.min(210, aim[0] + x * gone * 110)), Math.max(-210, Math.min(210, aim[1] + y * gone * 110))];
    if (theirsFrom && now > theirsFrom + theirs * 650) { if (theirs < g.theirs.length) { if (!theirs) mine.length = 0; theirs++; sound.rap(); } else { theirsFrom = 0; waiting = false; left = g.left.slice(); chalk(); says.textContent = after; if (g.done) finish(); } }
    c.setTransform(2, 0, 0, 2, 0, 0); c.drawImage(dartboardPicture(), 0, 0, W, H); const put = (x, y, tint, big) => drawDart(c, OCHE.x + x * OCHE.k, OCHE.y + y * OCHE.k, tint, big);
    for (const [x, y] of g.theirs.slice(0, theirs)) put(x, y, "#3f7fae"); for (const [x, y] of mine) put(x, y, "#d9502f"); if (done && g.won === "you") for (const [x, y] of g.last) put(x, y, "#d9502f");
    if (flying) { const k = Math.min(1, (now - flying.from) / 240); put(flying.x, flying.y + (1 - k) * 120, "#d9502f", 1 + (1 - k) * 2.4); }
    else if (!done && !g.done && !theirsFrom) { const [x, y] = wander(now), u = OCHE.x + x * OCHE.k, v = OCHE.y + y * OCHE.k; for (const [tint, wide] of [["#1c1917", 4], ["#ffe08a", 1.8]]) { c.strokeStyle = tint; c.lineWidth = wide; c.beginPath(); c.arc(u, v, 8, 0, 7); c.moveTo(u - 13, v); c.lineTo(u - 4, v); c.moveTo(u + 4, v); c.lineTo(u + 13, v); c.moveTo(u, v - 13); c.lineTo(u, v - 4); c.moveTo(u, v + 4); c.lineTo(u, v + 13); c.stroke(); } }
    if (!done) for (let i = 0; i < (g.done || theirsFrom ? 0 : inHand() - (flying ? 1 : 0)); i++) drawDart(c, 20 + i * 15, H - 36, "#d9502f", .9);
    requestAnimationFrame(paint);
  })(began);
}
