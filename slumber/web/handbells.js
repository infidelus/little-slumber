/* The handbells. You hear a few notes, and ring them back, until there's a whole tune. */
"use strict";

const HANDBELLS = [["#c4453a", 523], ["#d9792b", 587], ["#e0ae4d", 659], ["#6d9a4a", 698], ["#3f8f86", 784], ["#3d6690", 880], ["#79446b", 988], ["#a8577e", 1047]], HANDBEAT = 430;
/* What the big bells do underneath, for each of the small ones. */
const UNDERNEATH = [1, 5, 1, 4, 1, 4, 5, 1];
const BELLWAYS = [["With the card", "The numbers are written down, so it’s only a matter of finding them."], ["By eye", "Watch the bells, and then ring the same ones."], ["By ear", "The bells keep still, and you only hear them. The first one lights up, to start you off."]];
let handTune = "", handWay = 0;
/* A handbell is nearly all one note, with a small high one on the top of it. */
const dingOn = (n, loud = 1) => { if (!sound.on || !sound.audio) return; const pitch = HANDBELLS[n - 1][1]; sound.tone(pitch, 0, 1.7, .15 * loud); sound.tone(pitch * 3, 0, .5, .035 * loud); sound.tone(pitch * 2, 0, .9, .03 * loud); };
const dongOn = (n) => { if (!sound.on || !sound.audio) return; const pitch = HANDBELLS[n - 1][1] / 2; sound.tone(pitch, 0, 2.2, .1); sound.tone(pitch * 3, 0, .6, .015); };
/* One bell, standing up, with the end of its handle at the top. `up` is how far through being rung it is, from 1 down to 0. */
function handbellOn(c, n, x, y, up, glow = false) {
  const [colour] = HANDBELLS[n - 1], k = 1.12 - n * .045; c.save(); c.translate(x, y - (calm ? 4 : 17) * Math.min(1, up * 2)); if (!calm) c.rotate(Math.sin(up * 15) * up * .42); c.scale(k, k); c.lineWidth = 1.5; c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK;
  if (glow) { c.fillStyle = "#fff3b8"; c.beginPath(); c.ellipse(0, -21, 23, 31, 0, 0, 7); c.fill(); }
  c.fillStyle = "#5a4030"; c.beginPath(); c.arc(0, -1, 3.4, 0, 7); c.fill(); c.stroke(); c.fillStyle = up > 0 ? "#f0cf6a" : "#d3a43c"; c.beginPath(); c.moveTo(-5, -25); c.bezierCurveTo(-12, -21, -10, -9, -16, -3); c.quadraticCurveTo(0, 2, 16, -3); c.bezierCurveTo(10, -9, 12, -21, 5, -25); c.closePath(); c.fill(); c.stroke();
  c.strokeStyle = "#fff6d0"; c.lineWidth = 2; c.beginPath(); c.moveTo(-6, -20); c.quadraticCurveTo(-8, -14, -9, -9); c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.5; c.fillStyle = colour; c.beginPath(); c.roundRect(-4.5, -47, 9, 22, 4.5); c.fill(); c.stroke();
  c.restore(); if (up > 0) { c.strokeStyle = colour; c.lineWidth = 2; for (const side of [-1, 1]) for (const r of [24, 31]) { c.globalAlpha = up; c.beginPath(); c.arc(x, y - 32, r, side > 0 ? -.45 : Math.PI - .45, side > 0 ? .45 : Math.PI + .45); c.stroke(); } c.globalAlpha = 1; }
}

async function drawHandbells(said = "") {
  const d = await get("handbells"), entering = tab !== "handbells"; if (entering) handTune = ""; tab = "handbells"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The handbells")], t = d.tunes.find(q => q.key === handTune);
  const says = el("p", { className: "answer", role: "status", hidden: !said && !t }, said), say = (text) => { says.textContent = text; says.hidden = false; };
  const quiet = sound.on ? null : el("p", {}, "It’s rather quiet in here. ", el("b", {}, "Turn sound on"), ", under the map, to hear the bells. You can do it without, but you’d miss a lot.");
  const W = 372, H = 236, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench", role: "img", "aria-label": "Eight handbells in a row on a table, numbered from 1, the lowest, to 8, the highest" }), c = pic.getContext("2d");
  const struck = Array(9).fill(-9999), xOf = (n) => 26 + (n - 1) * 45.7; let glow = 0, card = null, together = false;
  const paint = (now) => {
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#d6cfa9"; c.fillRect(0, 0, W, H); c.fillStyle = "#cbc295"; for (let x = 0; x < W; x += 31) c.fillRect(x, 0, 1.5, 170);
    d.ringers.forEach((p, i) => { const f = figures.get(p.id); if (!f) return; const mine = Math.max(up(i * 2 + 1, now), up(i * 2 + 2, now)), old = pen; pen = c; try { c.save(); c.translate(xOf(i * 2 + 1.5), 200 - (calm || !together ? 0 : mine * 5)); c.scale(4.8, 4.8); drawFigure({ ...f, x: 0, y: 0, moving: false, dog: "" }, now); c.restore(); } finally { pen = old; } });
    c.fillStyle = "#8a3b3b"; c.strokeStyle = INK; c.lineWidth = 1.6; c.fillRect(-2, 172, W + 4, 70); c.strokeRect(-2, 172, W + 4, 70); c.fillStyle = "#a04a48"; c.fillRect(0, 173, W, 32); c.strokeStyle = "#d9a63a"; c.lineWidth = 2; c.beginPath(); c.moveTo(0, 207); c.lineTo(W, 207); c.stroke();
    for (let n = 1; n <= 8; n++) { handbellOn(c, n, xOf(n), 200, up(n, now), glow === n); c.fillStyle = "#fffaf0"; c.font = "bold 18px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(n, xOf(n), 227); }
    if (!card) return; const long = card.notes.reduce((sum, [, beats]) => sum + 14 + beats * 12, 0); let x = (W - long) / 2; c.save(); c.translate(0, 7); c.fillStyle = "#fffaf0"; c.strokeStyle = INK; c.lineWidth = 1.4; c.fillRect(x - 12, 0, long + 24, 35); c.strokeRect(x - 12, 0, long + 24, 35);
    card.notes.forEach(([n, beats], i) => { const wide = 14 + beats * 12, open = card.open || i < card.at; c.fillStyle = open ? HANDBELLS[n - 1][0] : "#b9ae95"; c.font = `${i < card.at ? "bold " : ""}20px Fell, Georgia, serif`; c.textAlign = "left"; if (open) c.fillText(n, x, 23); else { c.beginPath(); c.arc(x + 5, 17, 3.5, 0, 7); c.fill(); } if (beats > 1) c.fillRect(x + 14, 16, wide - 20, 2); if (i === card.at && !card.busy) { c.fillStyle = INK; c.fillRect(x - 1, 28, 12, 2.5); } x += wide; }); c.restore();
  };
  const up = (n, now) => Math.max(0, 1 - (now - struck[n]) / 650), began = performance.now();
  const live = (now) => { if (!pic.isConnected && now - began > 1000) return; paint(now); requestAnimationFrame(live); };
  const go = (key, way) => { handTune = key; handWay = way; drawHandbells().catch(() => {}); };

  if (!t) {
    const ways = el("div", { className: "row bellways", role: "group", "aria-label": "How to learn it" }, BELLWAYS.map(([name], i) => el("button", { className: "action plain", "aria-pressed": String(handWay === i), onclick: () => { handWay = i; for (const [j, b] of [...ways.children].entries()) b.setAttribute("aria-pressed", String(i === j)); about.textContent = BELLWAYS[i][1]; } }, name))), about = el("p", { className: "quiet" }, BELLWAYS[handWay][1]);
    const row = (q) => el("button", { className: "action plain", disabled: Boolean(q.shut), onclick: () => handWay === 2 && !sound.on ? say("You’ll need the sound on to do it by ear. The button’s under the map.") : go(q.key, handWay) }, q.name, el("small", {}, q.shut || (q.learnt < 0 ? `${q.pieces.flat().length} notes` : `learnt ${BELLWAYS[q.learnt][0].toLowerCase()}`)));
    fill(head, says, pic, el("p", {}, "There are eight handbells on the big table in the hall, and four people who’d like to know a tune. ", d.ringers.length ? [d.ringers.map((p, i) => [i ? i === d.ringers.length - 1 ? " and " : ", " : "", link(p)]), " are waiting. "] : null, "You learn it a few notes at a time, and then they all join in. Nobody’s in a hurry."), quiet,
      el("h3", {}, "How would you like to learn it?"), ways, about, el("h3", {}, "Which tune?"), el("div", { className: "sorts" }, d.tunes.map(row)),
      el("p", { className: "quiet gap" }, d.star ? "They know all the tunes that aren’t just for Christmas, and you have a gold star for it." : `There’s a gold star for teaching them all the tunes that aren’t just for Christmas. ${d.still === 1 ? "There’s one" : `There are ${NUMBERED[d.still]}`} to go.`));
    requestAnimationFrame(live); return;
  }

  let piece = 0, at = 0, slips = 0, missed = 0, busy = true, turn = 0, over = false; const notes = () => t.pieces[piece];
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), here = (mine) => mine === turn && pic.isConnected;
  const show = () => { card = over ? null : { notes: notes(), at, open: handWay === 0, busy }; glow = !busy && !over && (missed > 2 || handWay === 2 && !at) ? notes()[at][0] : 0; again.disabled = busy; };
  const ring = (n, seen = true) => { dingOn(n); if (seen) struck[n] = performance.now(); };
  const yours = () => handWay === 0 ? `Your turn. The card says ${notes().map(([n]) => n).join(", ")}.` : `Your turn. There ${notes().length === 1 ? "was one note" : `were ${NUMBERED[notes().length]} notes`}.`;
  /* Somebody rings it for you, and then it's your turn. */
  const demonstrate = async (before = "") => {
    const mine = ++turn; busy = true; at = 0; show(); say(`${before} Listen${handWay === 2 ? "" : ", and watch"}.`.trim()); await wait(700);
    for (const [n, beats] of notes()) { if (!here(mine)) return; ring(n, handWay !== 2); await wait(beats * HANDBEAT); }
    await wait(150); if (!here(mine)) return; busy = false; show(); say(yours());
  };
  /* All of it, with the big bells, and with one of them behind everybody else as usual. */
  const everybody = async () => {
    const mine = ++turn; busy = together = true; show(); encore.disabled = true; await wait(900); let beat = 0;
    for (const [n, beats] of t.pieces.flat()) { if (!here(mine)) return; const late = d.ringers.length && Math.floor((n - 1) / 2) === d.late; if (late) setTimeout(() => { if (here(mine)) ring(n); }, 120); else ring(n); if (beats >= 1 && beat % 1 === 0) dongOn(UNDERNEATH[n - 1]); beat += beats; await wait(beats * HANDBEAT); }
    await wait(900); if (!here(mine)) return; encore.disabled = false; if (d.ringers[d.late]) late.replaceChildren("If anything was a little behind, that was ", link(d.ringers[d.late]), ". It always is.");
  };
  const finish = async () => {
    over = true; busy = true; show(); say("That’s all of it! Now everybody."); under.replaceChildren(el("div", { className: "row" }, encore, el("button", { className: "action plain", onclick: () => { handTune = ""; drawHandbells().catch(() => {}); } }, "Another tune")), result, late); bells.hidden = true; everybody().catch(() => {});
    const got = await post("handbells", { tune: t.key, way: handWay, slips: Math.min(slips, 999) }).catch(() => ({ said: "The table was wanted for something else, and nobody has written that down." }));
    if (!got.ok) return result.replaceChildren(got.said); result.replaceChildren(slips ? `There ${slips === 1 ? "was one wrong note" : `were ${slips < 10 ? NUMBERED[slips] : slips} wrong notes`} on the way. ` : "There wasn’t one wrong note. ", got.said, " ", ...(got.who ? [link(got.who)] : []), ...(got.star ? [el("b", {}, " That’s the last of them, and it’s a gold star.")] : []));
  };
  const press = async (n) => {
    if (over) return; if (busy) return; ring(n);
    if (n !== notes()[at][0]) {
      slips++; missed++; if (handWay === 0) { say(`That was ${n}. It’s ${notes()[at][0]} next.`); return show(); }
      return demonstrate(handWay === 1 ? `That was ${n}, and it wasn’t.` : "Not quite.");
    }
    at++; if (at < notes().length) { say(handWay === 0 ? `${notes()[at][0]} next.` : "Yes."); return show(); }
    const mine = ++turn; busy = true; show(); say("That’s it."); await wait(800); if (!here(mine)) return; missed = 0; if (++piece === t.pieces.length) return finish(); return demonstrate(`Piece ${piece + 1} of ${t.pieces.length}.`);
  };
  const again = el("button", { className: "action", onclick: () => demonstrate().catch(() => {}) }, "Hear it again"), encore = el("button", { className: "action", onclick: () => everybody().catch(() => {}) }, "Once more, everybody"), result = el("p", { className: "gap" }), late = el("p", { className: "quiet" });
  const bells = el("div", { className: "handbells", role: "group", "aria-label": "The bells" }, HANDBELLS.map(([colour], i) => { const b = el("button", { onclick: () => press(i + 1).catch(() => {}) }, i + 1); b.setAttribute("aria-label", `Bell ${i + 1}`); b.style.setProperty("--bell", colour); return b; }));
  const under = el("div", {}, el("div", { className: "row" }, again, el("button", { className: "action plain", onclick: () => { turn++; handTune = ""; drawHandbells().catch(() => {}); } }, "Choose another tune")));
  pic.onpointerdown = (e) => { const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * W, y = (e.clientY - r.top) / r.height * H; if (y > 130) press(Math.max(1, Math.min(8, Math.round((x - 26) / 45.7) + 1))).catch(() => {}); };
  const table = el("div", { onkeydown: (e) => { if (e.ctrlKey || e.metaKey || e.altKey || e.repeat || !/^[1-8]$/.test(e.key)) return; e.preventDefault(); press(Number(e.key)).catch(() => {}); } }, pic, says, bells, under); table.dataset.keys = "yes";
  fill(head, el("h3", {}, t.name), table, quiet, el("p", { className: "quiet" }, `${BELLWAYS[handWay][0]}. ${BELLWAYS[handWay][1]} Press the bells, or use the numbers on the keyboard. After three wrong notes in the same place, the right one lights up.`));
  if (innerWidth <= 900) pic.scrollIntoView({ block: "start" }); requestAnimationFrame(live); await demonstrate();
}
