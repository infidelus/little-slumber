/* The hall roof, when it rains, and what to put under it. Which drip is which comes from slumber/leaks.py. */
"use strict";

const PLINK = [246.94, 261.63, 293.66, 329.63, 349.23, 392, 440, 493.88], DRIPPING = { beat: 430, fall: 380, floor: 206, rim: [30, 27, 21, 21, 23, 20, 14, 13] };

/* The eight things from the kitchen, standing on 0, 0, from the biggest to the smallest. */
function potOn(c, n) {
  c.save(); c.strokeStyle = INK; c.lineWidth = 1.5; c.lineJoin = c.lineCap = "round";
  const tub = (colour, top, base, high, dark) => { c.fillStyle = colour; c.beginPath(); c.moveTo(-top, -high); c.lineTo(top, -high); c.lineTo(base, 0); c.lineTo(-base, 0); c.closePath(); c.fill(); c.stroke(); c.fillStyle = dark; c.beginPath(); c.ellipse(0, -high, top, Math.max(2, top * .17), 0, 0, 7); c.fill(); c.stroke(); };
  const loop = (...p) => { c.lineWidth = 2.4; c.beginPath(); c.arc(...p); c.stroke(); c.lineWidth = 1.5; }, bar = (x, y, w, h) => { c.fillStyle = "#3a3431"; c.beginPath(); c.roundRect(x, y, w, h, 2); c.fill(); c.stroke(); };
  if (n === 0) { loop(-26, -20, 5, 1.6, 4.7); loop(26, -20, 5, -1.6, 1.6); tub("#a9b4b8", 27, 20, 26, "#6e7b80"); c.beginPath(); c.moveTo(-24.5, -17); c.lineTo(24.5, -17); c.stroke(); }
  else if (n === 1) { c.beginPath(); c.arc(0, -22, 17, .35, 2.8); c.stroke(); tub("#5d87a1", 18, 13, 25, "#33505f"); }
  else if (n === 2) { loop(-20, -13, 4, 1.4, 4.9); loop(20, -13, 4, -1.7, 1.7); tub("#c77a45", 20, 17, 17, "#7e4522"); }
  else if (n === 3) { bar(13, -15, 24, 4); tub("#8a9196", 14, 12, 16, "#565d61"); }
  else if (n === 4) { c.lineWidth = 4; c.strokeStyle = INK; c.beginPath(); c.moveTo(10, -7); c.quadraticCurveTo(18, -9, 19, -17); c.stroke(); c.strokeStyle = "#b8412f"; c.lineWidth = 1.8; c.stroke(); c.strokeStyle = INK; loop(0, -15, 9, 3.5, 5.9); tub("#b8412f", 8, 13, 17, "#6b2418"); }
  else if (n === 5) { loop(9, -11, 5, -1.5, 1.7); tub("#f1ead6", 7, 10, 19, "#b9ae92"); c.strokeStyle = "#3d6690"; c.beginPath(); c.moveTo(-8.4, -9); c.lineTo(8.4, -9); c.stroke(); }
  else if (n === 6) { loop(8, -6, 3.4, -1.5, 1.6); tub("#4d8a5b", 7.4, 6.6, 12, "#2c5237"); }
  else { tub("#f3ecd8", 5, 3, 8, "#b9ae92"); c.fillStyle = "#f3ecd8"; c.fillRect(-1.2, 0, 2.4, 3); c.beginPath(); c.moveTo(-4.5, 4); c.lineTo(4.5, 4); c.stroke(); }
  c.restore();
}

let inHand = -1;                                 // which of them you have picked up
async function drawLeaks(said = "") {
  const d = await get("leaks"), entering = tab !== "leaks"; tab = "leaks"; chosen = null; if (entering) { content.scrollTop = 0; inHand = -1; }
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The hall roof")];
  const list = d.heard.length ? el("p", { className: "quiet gap" }, d.heard.length === d.of ? "It has played you everything that it knows." : `So far it has played ${d.heard.join(", ")}. It knows ${d.of} altogether, although some of them are only for December.`) : null;
  if (d.why) return fill(head, said ? el("p", { className: "answer", role: "status" }, said) : null, el("p", {}, `${d.why[0].toUpperCase()}${d.why.slice(1)}.`), list);
  const W = 372, H = 226, n = d.drips.length, spot = (i) => 38 + i * (W - 76) / (n - 1), pic = el("canvas", { width: W * 2, height: H * 2, className: "bench", role: "img", "aria-label": `The inside of the hall, with ${n} drips coming through the ceiling` }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said), shelf = el("div", { className: "leakshelf" }), floor = el("div", { className: "drips" }), mute = el("p", { className: "quiet gap" }), hint = el("p", { className: "quiet" });
  const cap = (s) => s.replace(/^the /, "").replace(/^./, a => a.toUpperCase()); let busy = false, began = performance.now(), lit = -1, from = null;
  const send = async (body) => { if (busy) return; busy = true; const got = await post("leaks", { ...body, day: d.day }).catch(() => ({ ok: false, said: "Somebody tripped over it. Try again." })); busy = false; if (!pic.isConnected) return; const next = got.ok ? await get("leaks").catch(() => null) : null; if (!pic.isConnected) return; if (!next || next.why || next.day !== d.day) return drawLeaks(got.said); const won = next.done && !d.done; Object.assign(d, next); if (won) { began = performance.now() + 300; lit = -1; } says.hidden = !got.said; says.textContent = got.said; build(); if (won) says.scrollIntoView({ block: "nearest" }); };
  const place = (i) => { if (d.done) return; if (inHand < 0) { if (d.under[i] < 0) return; inHand = d.under[i]; from = i; return build(); } const pot = inHand; inHand = -1; const same = from === i; from = null; sound.clack(); if (same) build(); else send({ do: "put", pot, at: i }); };
  const icon = (k) => { const art = el("canvas", { width: 128, height: 84, "aria-hidden": "true" }), a = art.getContext("2d"); a.scale(2, 2); a.translate(k === 3 ? 25 : 32, 36); potOn(a, k); return art; };
  const build = () => {
    const kept = document.activeElement && document.activeElement.dataset.key;
    shelf.replaceChildren(...d.pots.map((name, k) => { const used = d.under.includes(k), b = el("button", { className: "potful", "aria-pressed": inHand === k, disabled: d.done, onclick: () => { inHand = inHand === k ? -1 : k; from = null; if (sound.on && sound.audio) sound.tone(PLINK[k], 0, .7, .14); build(); } }, icon(k), cap(name), used ? el("i", {}, `under ${d.under.indexOf(k) + 1}`) : null); b.dataset.key = `p${k}`; return b; }));
    floor.replaceChildren(...d.drips.map((_, i) => { const has = d.under[i], b = el("button", { className: "action plain small", disabled: d.done || (inHand < 0 && has < 0), "aria-label": `Drip ${i + 1}: ${has < 0 ? "nothing under it" : d.pots[has]}. ${inHand >= 0 ? `Put ${d.pots[inHand]} here` : has >= 0 ? "Pick it up" : ""}`, onclick: () => place(i) }, inHand >= 0 ? "Here" : has >= 0 ? "Move" : `${i + 1}`); b.dataset.key = `d${i}`; b.style.left = `${spot(i) / W * 100}%`; return b; }));
    if (kept) { const again = [...shelf.children, ...floor.children].find(b => b.dataset.key === kept); if (again) again.focus({ preventScroll: true }); }
    asking.hidden = shelf.hidden = floor.hidden = d.done; hint.textContent = d.done ? "It will carry on until it stops raining." : "Pick something, and then choose where to put it. Big things make a low note, and small things a high one. You won’t need all of them."; mute.hidden = sound.on; mute.textContent = "The sound is off, and this is better with it on. There is a button for it under the map.";
  };
  pic.onclick = (e) => { const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * W; let best = 0; for (let i = 1; i < n; i++) if (Math.abs(spot(i) - x) < Math.abs(spot(best) - x)) best = i; place(best); };
  const asking = el("button", { className: "action", onclick: () => send({ do: "ask" }) }, `Ask ${d.who.first}`);
  // How it ought to go, for anybody who would rather see it: the higher the dot, the smaller the pot.
  const line = el("canvas", { width: 744, height: 220, className: "bench", role: "img", "aria-label": `The tune, from the biggest pot, 1, to the smallest, 8: ${d.line.map(p => p < 0 ? "nothing" : p + 1).join(", ")}` }), q = line.getContext("2d");
  build();
  fill(head, d.done ? el("p", {}, `It is raining, and the roof is playing ${d.tune}.`) : el("p", {}, `It is coming in at ${["", "", "", "", "four", "five", "six"][n]} places, and they keep time. With the right thing under every drip, `, link(d.who), ` says, it would be ${d.tune}.`), pic, floor, says, hint, shelf, el("div", { className: "row gap" }, asking), mute,
    el("details", { className: "gap", open: false }, el("summary", {}, "How it ought to go"), el("p", {}, "Each dot is a drip. The higher up it is, the smaller the thing that it lands in. The marks over the dots show which drips land at that moment."), line), list);

  const opened = performance.now(), bits = [];
  (function paint(now) {
    if (!pic.isConnected && now - opened > 1000) return;
    mute.hidden = sound.on;
    const beat = Math.floor((now - began) / DRIPPING.beat);
    if (beat !== lit && beat >= 0) {
      // Everything lands exactly on the beat, whatever else the computer is doing.
      const skipped = beat - lit > 3; lit = beat; if (!skipped) for (let i = 0; i < n; i++) if (d.drips[i].includes(beat % 16)) { const pot = d.under[i]; bits.push({ i, pot, t: now }); if (sound.on && sound.audio && !document.hidden) { if (pot >= 0) { sound.tone(PLINK[pot], 0, .85, .15); sound.tone(PLINK[pot] * 2.76, 0, .16, .035); } else sound.tone(190, 0, .06, .03, 90); } }
      while (bits.length > 30) bits.shift();
    }
    c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = c.lineCap = "round"; c.fillStyle = "#e3d8ba"; c.fillRect(0, 0, W, H); c.fillStyle = "#cdb98d"; c.fillRect(0, 128, W, 50); c.strokeStyle = "#a89467"; c.lineWidth = 1; c.beginPath(); for (let x = 10; x < W; x += 21) { c.moveTo(x, 128); c.lineTo(x, 178); } c.stroke();
    c.fillStyle = "#a9794a"; c.fillRect(0, 178, W, 48); c.strokeStyle = "#8c6238"; c.beginPath(); for (const y of [188, 201, 217]) { c.moveTo(0, y); c.lineTo(W, y); } c.stroke();
    for (const x of [62, 186, 310]) { c.fillStyle = "#7f97a4"; c.strokeStyle = INK; c.lineWidth = 1.5; c.fillRect(x - 22, 46, 44, 58); c.save(); c.beginPath(); c.rect(x - 22, 46, 44, 58); c.clip(); c.strokeStyle = "#c9d8e0aa"; c.lineWidth = 1; c.beginPath(); for (let i = 0; i < 9; i++) { const y = 40 + (scatter(i, x) * 70 + (calm ? 0 : now / 9)) % 70, a = x - 20 + i * 5; c.moveTo(a, y); c.lineTo(a - 2, y + 9); } c.stroke(); c.restore(); c.strokeStyle = "#f7f1e0"; c.lineWidth = 4; c.strokeRect(x - 22, 46, 44, 58); c.beginPath(); c.moveTo(x, 46); c.lineTo(x, 104); c.moveTo(x - 22, 75); c.lineTo(x + 22, 75); c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.3; c.strokeRect(x - 24.5, 43.5, 49, 63); }
    c.fillStyle = "#f3ecd8"; c.fillRect(0, 0, W, 16); c.strokeStyle = INK; c.lineWidth = 1.5; c.beginPath(); c.moveTo(0, 16); c.lineTo(W, 16); c.stroke();
    for (let i = 0; i < n; i++) { c.fillStyle = "#b59a5e66"; c.beginPath(); c.ellipse(spot(i), 10, 15 + scatter(i, 5) * 6, 6, 0, 0, 7); c.fill(); }
    for (let i = 0; i < n; i++) if (d.under[i] < 0) { const x = spot(i); c.fillStyle = "#6f9db388"; c.beginPath(); c.ellipse(x, DRIPPING.floor, 17, 4, 0, 0, 7); c.fill(); }
    // Whoever it is stands at the back, and nods.
    const nod = d.done && !calm ? Math.sin((now - began) / DRIPPING.beat * Math.PI) * 1.4 : 0; c.save(); c.translate(124, 186 + nod); figureOn(c, sitter({ ...d.who, activity: "", inside: "" }), 1.6); c.restore();
    for (let i = 0; i < n; i++) {
      const x = spot(i), pot = d.under[i], rim = DRIPPING.floor - (pot < 0 ? 0 : DRIPPING.rim[pot] - 4);
      if (pot >= 0) { c.save(); const hit = bits.findLast ? bits.findLast(b => b.i === i) : bits.filter(b => b.i === i).pop(), shake = hit && !calm && now - hit.t < 160 ? Math.sin((now - hit.t) / 14) * .9 : 0; c.translate(x + shake, DRIPPING.floor); potOn(c, pot); c.restore(); }
      for (const at of d.drips[i]) { const lands = began + (Math.floor((now - began) / DRIPPING.beat / 16) * 16 + at) * DRIPPING.beat; for (const when of [lands, lands + 16 * DRIPPING.beat]) { const part = 1 - (when - now) / DRIPPING.fall; if (part > -.8 && part < 1) { const y = part < 0 ? 16 + (part + .8) * 5 : 20 + part * part * (rim - 22); c.fillStyle = "#4f8fb0"; c.strokeStyle = "#2f5f78"; c.lineWidth = .8; c.beginPath(); c.moveTo(x, y - 7); c.quadraticCurveTo(x + 4, y - 1, x, y + 2.5); c.quadraticCurveTo(x - 4, y - 1, x, y - 7); c.fill(); c.stroke(); } } }
    }
    for (const b of bits) { const part = (now - b.t) / 900; if (part > 1 || part < 0) continue; const x = spot(b.i), y = DRIPPING.floor - (b.pot < 0 ? 0 : DRIPPING.rim[b.pot]); c.globalAlpha = 1 - part; if (part < .3) { c.strokeStyle = "#4f8fb0"; c.lineWidth = 1.4; c.beginPath(); for (const s of [-1, 1]) { c.moveTo(x + s * 4, y - 2); c.lineTo(x + s * (6 + part * 26), y - 6 - part * 24); } c.stroke(); }
      if (b.pot >= 0) { const up = 150 - b.pot * 13 - part * 8, a = x + 8; c.fillStyle = c.strokeStyle = d.done ? "#2f7d5b" : "#33241a"; c.lineWidth = 1.6; c.beginPath(); c.ellipse(a, up, 4.6, 3.4, -.35, 0, 7); c.fill(); c.beginPath(); c.moveTo(a + 4, up - 1); c.lineTo(a + 4, up - 15); c.stroke(); } c.globalAlpha = 1; }
    if (line.offsetParent) { const at = ((beat % 16) + 16) % 16, X = (i) => 20 + i * 22.2; q.setTransform(2, 0, 0, 2, 0, 0); q.fillStyle = "#f7efd9"; q.fillRect(0, 0, 372, 110); q.fillStyle = "#e9d9a8"; q.fillRect(X(at) - 10, 0, 20, 110); q.strokeStyle = "#33241a33"; q.lineWidth = 1; for (let y = 0; y < 8; y++) { q.beginPath(); q.moveTo(8, 100 - y * 10); q.lineTo(364, 100 - y * 10); q.stroke(); } q.textAlign = "center"; q.font = "13px Alegreya, Georgia, serif"; d.line.forEach((p, i) => { if (p < 0) return; q.fillStyle = "#33241a"; q.beginPath(); q.arc(X(i), 100 - p * 10, 5, 0, 7); q.fill(); q.fillText(String(d.drips.findIndex(b => b.includes(i)) + 1), X(i), 16); }); }
    requestAnimationFrame(paint);
  })(opened);
}
