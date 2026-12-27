/* Skittles, in the shed behind the pub. This draws it, and says where you stood and how hard you threw. What falls over is worked out by skittles.py. */
"use strict";

const SHED = { w: 372, h: 430 };
/* From centimetres on the floor to places in the picture. Everything gets smaller as it goes away. */
const alleySpot = (x, y, up = 0) => { const s = 1240 / (y + 400); return [186 + (x - 50) * s, 38 + 118 * s - up * s, s]; };
function drawSkittle(c, x, y, over = 0, way = 1, dark = 0) {
  const [sx, sy, s] = alleySpot(x, y); c.save(); c.translate(sx, sy); c.fillStyle = "#00000040"; c.beginPath(); c.ellipse(way * over * 9 * s, 1.5, (5 + over * 8) * s, 2.4 * s, 0, 0, 7); c.fill(); c.scale(s, s); c.translate(0, -3 * over); c.rotate(way * over * 1.5); c.scale(.74, .94); c.lineJoin = "round"; c.lineWidth = 1.1; c.strokeStyle = INK;
  const body = () => { c.beginPath(); c.moveTo(-3.4, 0); c.bezierCurveTo(-6.6, -9, -5.6, -14, -2.4, -19); c.bezierCurveTo(-1.6, -21, -3.6, -22, -3.2, -25); c.bezierCurveTo(-2.6, -29.5, 2.6, -29.5, 3.2, -25); c.bezierCurveTo(3.6, -22, 1.6, -21, 2.4, -19); c.bezierCurveTo(5.6, -14, 6.6, -9, 3.4, 0); c.closePath(); };
  body(); c.fillStyle = "#dcb274"; c.fill(); c.save(); c.clip(); c.fillStyle = "#b8894b"; c.fillRect(1.6, -30, 6, 32); c.fillStyle = "#f3d7a2"; c.fillRect(-4.2, -30, 1.8, 32); c.fillStyle = "#a9382e"; c.fillRect(-7, -20.6, 14, 2.2); if (dark) { c.fillStyle = `rgba(20,16,30,${dark})`; c.fillRect(-9, -32, 18, 34); } c.restore(); body(); c.stroke(); c.restore();
}
function drawCheese(c, x, y, r, turn = 0) {
  const [sx, sy, s] = alleySpot(x, y); c.save(); c.translate(sx, sy); c.fillStyle = "#00000050"; c.beginPath(); c.ellipse(1.5, 1, r * s * 1.05, r * s * .34, 0, 0, 7); c.fill(); c.translate(0, -r * s * .92); const wood = c.createRadialGradient(-r * s * .35, -r * s * .4, 1, 0, 0, r * s); wood.addColorStop(0, "#c98d56"); wood.addColorStop(1, "#6d4022"); c.fillStyle = wood; c.beginPath(); c.arc(0, 0, r * s, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = 1.5; c.stroke();
  c.beginPath(); c.arc(0, 0, r * s - 1, 0, 7); c.clip(); c.strokeStyle = "#4f2d1788"; c.lineWidth = 1.4; for (const n of [-1, 0, 1]) { const at = ((turn + n * .9 + 40) % 2.7 - 1.35) * r * s; c.beginPath(); c.ellipse(0, at, r * s, r * s * .3, 0, 0, 3.2); c.stroke(); } c.restore();
}
let shedPicture = null;
/* The shed, once, and then it's kept. */
function drawShed(a) {
  if (shedPicture) return shedPicture; shedPicture = el("canvas", { width: SHED.w * 2, height: SHED.h * 2 }); const c = shedPicture.getContext("2d"); c.scale(2, 2); c.lineJoin = "round"; c.fillStyle = "#4b392c"; c.fillRect(0, 0, SHED.w, SHED.h); for (let i = 0; i < 13; i++) { c.fillStyle = scatter(i, 3, 77) > .5 ? "#574334" : "#513e30"; c.fillRect(i * 30 - 6, 0, 28, 230); }
  const path = (colour, ...p) => { c.fillStyle = colour; c.beginPath(); p.forEach(([x, y], i) => c[i ? "lineTo" : "moveTo"](x, y)); c.closePath(); c.fill(); }, spot = (x, y) => alleySpot(x, y).slice(0, 2); path("#5d574e", [0, 180], [SHED.w, 180], [SHED.w, SHED.h], [0, SHED.h]);
  const far = a.long + 14, near = -30; path("#2d211a", spot(-8, near), spot(-8, far), spot(108, far), spot(108, near)); for (let i = 0; i < 10; i++) path(["#b98650", "#c08e58", "#b27f49"][Math.floor(scatter(i, 5, 77) * 3)], spot(i * 10, near), spot(i * 10, far), spot(i * 10 + 10, far), spot(i * 10 + 10, near)); c.strokeStyle = "#8a5f35"; c.lineWidth = 1; for (let i = 0; i <= 10; i++) { c.beginPath(); c.moveTo(...spot(i * 10, near)); c.lineTo(...spot(i * 10, far)); c.stroke(); }
  const [l, y] = spot(-8, far), [r] = spot(108, far); c.fillStyle = "#33261e"; c.fillRect(l, y - 74, r - l, 74); c.strokeStyle = INK; c.lineWidth = 2; c.strokeRect(l, y - 74, r - l, 74); c.fillStyle = "#6d2f2a"; for (let i = 0; i < 7; i++) { const x = l + i * (r - l) / 7; c.beginPath(); c.moveTo(x, y - 74); c.lineTo(x + (r - l) / 7, y - 74); c.lineTo(x + (r - l) / 14, y - 62); c.fill(); }
  c.fillStyle = "#e9dcbc"; c.strokeStyle = INK; c.lineWidth = 1.4; c.save(); c.translate(38, 78); c.rotate(-.05); c.fillRect(-28, -17, 56, 34); c.strokeRect(-28, -17, 56, 34); c.fillStyle = INK; c.font = "9.5px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("MIND", 0, -3); c.fillText("THE STEP", 0, 10); c.restore();
  const lamp = c.createRadialGradient(186, 22, 4, 186, 120, 250); lamp.addColorStop(0, "#ffe0a055"); lamp.addColorStop(.6, "#ffe0a010"); lamp.addColorStop(1, "#0a081066"); c.fillStyle = lamp; c.fillRect(0, 0, SHED.w, SHED.h); c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(186, 0); c.lineTo(186, 12); c.stroke(); path("#3f6350", [172, 24], [200, 24], [192, 12], [180, 12]); c.stroke(); c.fillStyle = "#fff3c4"; c.beginPath(); c.ellipse(186, 25, 7, 4, 0, 0, 7); c.fill(); return shedPicture;
}

let cheeseStance = 1;
async function drawSkittles(said = "") {
  const d = await get("skittles"), entering = tab !== "skittles"; tab = "skittles"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const a = d.alley, done = !d.game || d.game.done, ask = (body) => post("skittles", body).catch(() => ({ ok: false, said: "Nobody heard that, over the noise. Try again." })), again = async (body) => { const got = await ask(body); if (tab === "skittles") await drawSkittles(got.ok && body.do === "start" ? "" : got.said); };
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Skittles")], sum = (l) => l.reduce((x, y) => x + y, 0);
  const tally = el("p", { className: "quiet gap" }, d.won + d.lost ? `You have won ${d.won} and lost ${d.lost}. ` : "", d.best ? `Your best go is ${d.best}${d.most ? `, and your best game is ${d.most}` : ""}. ` : "", d.star ? "There is a gold star for it." : "Win three games, and there is a gold star for it.");
  const who = done ? [el("h3", { className: "gap" }, d.game ? "Another game" : "Who is about"), d.there.map(p => el("div", { className: "cutting" }, el("p", {}, link(p), ` ${p.how}.`), el("button", { className: "link", onclick: () => again({ do: "start", with: p.id }) }, `Play ${p.first}`))), d.there.length ? null : el("p", { className: "quiet" }, `${d.why ? `${d.why[0].toUpperCase()}${d.why.slice(1)}. ` : ""}You can always have a go by yourself.`), el("div", { className: "row" }, el("button", { className: "action plain", onclick: () => again({ do: "start", with: "" }) }, "Practise by yourself"))] : null;
  const rules = el("details", { className: "gap" }, el("summary", {}, "How to play skittles"), el("ul", {}, ["You have three balls in each go. Every pin that falls over is one to you.", "If they are all down before you’ve finished, they’re put up again, and you carry on. So the most that anybody can get is 27, and nobody has.", "It is five goes each, and the most pins wins.", "Point at where you want it to go, and then press and hold. The longer you hold, the harder you throw. Or use the left and right arrow keys, and hold down the space bar. Escape means that you’ve changed your mind.", "The floor leans, always the same way. A slow ball bends more. A fast one goes straighter, but it’s hard to be accurate with it.", "The dotted line is where it would go if the floor were level. The faint one is where the last ball really went, so aim off by the difference."].map(line => el("li", {}, line))));
  if (!d.game) return fill(head, said ? el("p", { className: "answer", role: "status" }, said) : null, el("p", {}, "There is a long shed behind the pub, with nine wooden pins at the far end of it, and a floor that isn’t quite level. ", el("b", {}, "Knock down as many as you can.")), who, rules, tally);

  let g = d.game, x = 50, held = 0, busy = false, film = null, standing = g.standing, moving = 0, scores = g.scores; const FULL = 1700, pic = el("canvas", { width: SHED.w * 2, height: SHED.h * 2, className: "bench alley", tabIndex: done ? -1 : 0, role: done ? "img" : "application" }), c = pic.getContext("2d");
  const here = () => pic.isConnected && tab === "skittles", wait = (ms) => new Promise(r => setTimeout(r, ms)), says = el("p", { className: "answer", role: "status" }, said || g.said), board = el("table", { className: "alleyscore" });
  const label = () => { pic.setAttribute("aria-label", `The alley. ${standing.filter(Boolean).length} pins are up.${done ? "" : ` You have ${a.balls - g.ball} balls left in this go. The arrow keys aim, and holding the space bar throws.`}`); const row = (name, s, now) => el("tr", {}, el("th", { scope: "row" }, name), [...Array(a.goes).keys()].map(i => el("td", {}, s[i] !== undefined ? String(s[i]) : now !== null && i === s.length ? `${now}…` : "")), el("td", { className: "total" }, String(sum(s) + (now || 0)))); board.replaceChildren(row("You", scores[0], !done && g.ball ? g.score : null), ...(g.who ? [row(g.who.first, scores[1], null)] : [])); }; label();
  const show = async (frames) => {
    if (sound.on && sound.audio) sound.tone(70, 0, .8, .12, 58, "triangle"); let hit = frames.findIndex(([, pins]) => pins.some(p => p && p[2] > 0)); if (calm) { film = { frames, at: frames.length - 1 }; if (hit >= 0 && sound.on && sound.audio) sound.clack(); return wait(700); }
    film = { frames, from: performance.now() }; if (hit >= 0) { await wait(hit * 1000 / 60); if (!here()) return; if (sound.on && sound.audio) { sound.clack(); setTimeout(() => sound.clack(), 90); setTimeout(() => sound.clack(), 210); } } await wait((frames.length - Math.max(0, hit)) * 1000 / 60 + 350);
  };
  const upNow = (frames) => frames.at(-1)[1].map(p => Boolean(p && !p[2]));
  const throwIt = async (hard) => {
    if (busy || g.done) return; busy = true; const got = await ask({ do: "throw", n: g.n, stance: cheeseStance, aim: Math.round(x), hard }), fresh = got.ok ? await get("skittles").catch(() => null) : null; if (!here()) return; if (!got.ok || !fresh || !fresh.game) { busy = false; return drawSkittles(got.said); }
    const now = fresh.game; await show(got.film); if (!here()) return; standing = upNow(got.film); film = null; says.textContent = got.said; if (got.cleared) { if (sound.on && got.down === 9) sound.crowd(); await wait(700); if (!here()) return; }
    if (got.over) {
      scores = [now.scores[0], g.scores[1]]; g = { ...now, done: false, ball: 0 }; label(); await wait(1300); if (!here()) return; standing = Array(9).fill(true);
      for (const t of now.theirs) { await show(t.film); if (!here()) return; standing = upNow(t.film); film = null; if (!standing.some(Boolean)) { await wait(400); standing = Array(9).fill(true); } await wait(250); if (!here()) return; }
      scores = now.scores; if (now.theirs.length) says.textContent = now.said; label(); await wait(now.theirs.length ? 700 : 200); if (!here()) return; if (now.done) { if (now.won === "you" && sound.on) sound.crowd(); return drawSkittles(); }
    }
    g = now; standing = now.standing; scores = now.scores; busy = false; label();
  };
  const begin = () => { if (!busy && !g.done && !held) held = performance.now(); }, let_go = () => { if (!held) return; const hard = Math.round(Math.min(1, (performance.now() - held) / FULL) * a.hardest); held = 0; throwIt(hard); }, aim = (v) => { x = Math.max(0, Math.min(a.wide, v)); };
  if (!done) {
    const at = (e) => { const r = pic.getBoundingClientRect(), px = (e.clientX - r.left) / r.width * SHED.w; if (!held) aim(50 + (px - 186) / alleySpot(0, a.front)[2]); };
    pic.onpointermove = at; pic.onpointerdown = (e) => { if (e.button) return; at(e); pic.setPointerCapture(e.pointerId); begin(); }; pic.onpointerup = let_go; pic.onpointercancel = () => { held = 0; }; pic.addEventListener("touchmove", (e) => e.preventDefault(), { passive: false }); pic.oncontextmenu = (e) => e.preventDefault();
    pic.onkeydown = (e) => { if (e.key === "Escape" && held) { held = 0; e.preventDefault(); e.stopPropagation(); return; } if (!/^Arrow(Left|Right)$|^ $|^Enter$/.test(e.key)) return; e.preventDefault(); if (e.key === " " || e.key === "Enter") { if (!e.repeat) begin(); } else moving = e.key === "ArrowLeft" ? -1 : 1; };
    pic.onkeyup = (e) => { if (e.key === " " || e.key === "Enter") let_go(); else if (/^Arrow/.test(e.key)) moving = 0; }; pic.onblur = () => { held = 0; moving = 0; };
  }
  const stances = done ? null : el("div", { className: "row stances", role: "group", "aria-label": "Where to stand" }, ["On the left", "In the middle", "On the right"].map((name, i) => { const b = el("button", { className: "action plain small", onclick: () => { cheeseStance = i; for (const o of stances.children) o.setAttribute("aria-pressed", String(o === b)); } }, name); b.setAttribute("aria-pressed", String(i === cheeseStance)); return b; }));
  fill(head, el("p", {}, g.who ? ["You are playing ", link(g.who), "."] : "There’s only you."), pic, stances, says, board, done ? null : el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: () => again({ do: "stop" }) }, "Give up")), who, rules, tally);

  const began = performance.now(); let last = began;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const gone = Math.max(0, Math.min(60, now - last)) / 1000; last = now; if (moving && !held) aim(x + moving * gone * 34); c.setTransform(2, 0, 0, 2, 0, 0); c.lineCap = "round"; c.drawImage(drawShed(a), 0, 0, SHED.w, SHED.h);
    const waiting = !done && !busy && !g.done, stand = a.stances[cheeseStance], pull = held ? Math.max(0, Math.min(1, (now - held) / FULL)) : 0;
    if (waiting) { c.strokeStyle = "#fffaf080"; c.lineWidth = 1.4; c.setLineDash([4, 6]); c.beginPath(); c.moveTo(...alleySpot(stand, 20)); c.lineTo(...alleySpot(x, a.front - 14)); c.stroke(); c.setLineDash([]); const [mx, my, s] = alleySpot(x, a.front - 14); c.beginPath(); c.ellipse(mx, my, 6 * s, 2.2 * s, 0, 0, 7); c.stroke(); }
    if (waiting && g.path.length) { c.fillStyle = "#33211599"; for (const [px, py] of g.path) { const [sx, sy, s] = alleySpot(px, py); c.beginPath(); c.ellipse(sx, sy, 2.4 * s, 1.2 * s, 0, 0, 7); c.fill(); } }
    const frame = film ? film.frames[film.at !== undefined ? film.at : Math.max(0, Math.min(film.frames.length - 1, Math.floor((now - film.from) * .06)))] : null, things = [];
    if (frame) { frame[1].forEach(p => p && things.push([p[1], () => drawSkittle(c, ...p)])); if (frame[0]) things.push([frame[0][1], () => drawCheese(c, frame[0][0], frame[0][1], a.ball, frame[0][1] / 9)]); } else a.pins.forEach((p, i) => standing[i] && things.push([p[1], () => drawSkittle(c, ...p)]));
    things.sort((p, q) => q[0] - p[0]).forEach(t => t[1]());
    if (waiting) {
      drawCheese(c, stand, -6 - pull * 14, a.ball); for (let i = 1; i < a.balls - g.ball; i++) { c.save(); c.translate(0, 26); drawCheese(c, 112, 40 + i * 40, a.ball * .8); c.restore(); }
      c.fillStyle = "#241812"; c.beginPath(); c.roundRect(36, SHED.h - 13, 300, 8, 4); c.fill(); if (pull) { c.fillStyle = "#e0a83c"; c.beginPath(); c.roundRect(36, SHED.h - 13, Math.max(8, 300 * pull), 8, 4); c.fill(); } if (g.last.length) { const at = 36 + 300 * g.last[2] / a.hardest; c.fillStyle = "#fffaf0"; c.beginPath(); c.moveTo(at, SHED.h - 12); c.lineTo(at - 5, SHED.h - 19); c.lineTo(at + 5, SHED.h - 19); c.fill(); }
    }
    // Which are still up, as somebody in the roof would see it
    c.fillStyle = "#1f1713cc"; c.beginPath(); c.roundRect(302, 44, 60, 66, 5); c.fill(); const up = frame ? frame[1].map(p => Boolean(p && !p[2])) : standing; a.pins.forEach(([px, py], i) => { c.beginPath(); c.arc(332 + (px - 50) * .62, 98 - (py - a.front) * .39, 3.6, 0, 7); c.fillStyle = up[i] ? "#f0cf94" : "#ffffff22"; c.fill(); });
    requestAnimationFrame(paint);
  })(began);
}
