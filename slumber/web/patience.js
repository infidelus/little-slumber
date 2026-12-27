/* Patience. The rules, the pack and whoever is looking over your shoulder are in slumber/patience.py. This is the table. */
"use strict";

const BAIZE = { w: 372, h: 380, step: 52, left: 30, top: 38, piles: 82 }, PLAYING = { w: 45, h: 62.5, k: 1.25 };          // `piles` is where the top edge of the seven piles is
const PACK_AT = 0, WASTE_AT = 1, columnAt = (n) => BAIZE.left + n * BAIZE.step, cardName = (q) => `${["ace", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "jack", "queen", "king"][q % 13]} of ${["clubs", "diamonds", "hearts", "spades"][Math.floor(q / 13)]}`;
/* On a telephone the table is only as long as the longest pile, so that there is room for what they say. */
const tableHeight = (g) => innerWidth > 900 ? BAIZE.h : Math.round(Math.min(BAIZE.h, Math.max(250, ...g.up.map((p, n) => BAIZE.piles + PLAYING.h + g.down[n] * 7 + Math.max(0, p.length - 1) * 25 + 10))));
/* Where every card in a pile goes: closer together, the more of them there are. */
function pileSpots(g, n) {
  const down = g.down[n], up = g.up[n].length, room = BAIZE.h - BAIZE.piles - PLAYING.h - 6, d = 7, u = up > 1 ? Math.min(25, (room - down * d) / (up - 1)) : 25;
  return { gap: u, y: (i) => BAIZE.piles + PLAYING.h / 2 + down * d + i * u, under: (i) => BAIZE.piles + PLAYING.h / 2 + i * d };
}
/* `moving` is { cards, x, y } while something is in your hand, and `lit` the places it could go. */
function drawPatienceTable(pic, g, picked = null, lit = [], moving = null) {
  const c = pic.getContext("2d"), tall = pic.height / 2; c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#2d6148"; c.fillRect(0, 0, BAIZE.w, tall); const shade = c.createRadialGradient(186, 150, 60, 186, 180, 300); shade.addColorStop(0, "#ffffff14"); shade.addColorStop(1, "#00000038"); c.fillStyle = shade; c.fillRect(0, 0, BAIZE.w, tall);
  const held = new Set(moving ? moving.cards : []), { w, h } = PLAYING;
  const place = (x, y) => { c.strokeStyle = "#ffffff4d"; c.lineWidth = 1.4; c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, 4); c.stroke(); };
  const ring = (x, y, tint) => { c.strokeStyle = tint; c.lineWidth = 3; c.beginPath(); c.roundRect(x - w / 2 - 1, y - h / 2 - 1, w + 2, h + 2, 5); c.stroke(); };
  const x0 = columnAt(PACK_AT); place(x0, BAIZE.top); if (g.pack) for (let i = Math.min(2, Math.floor(g.pack / 9)); i >= 0; i--) drawCard(c, x0 - i * 1.5, BAIZE.top - i * 1.5, null, 0, PLAYING.k); else if (g.under) { c.strokeStyle = "#ffffff8c"; c.lineWidth = 2.6; c.lineCap = "round"; c.beginPath(); c.arc(x0, BAIZE.top, 9, -.9, 4.2); c.stroke(); c.beginPath(); c.moveTo(x0 + 1, BAIZE.top - 12); c.lineTo(x0 + 7, BAIZE.top - 7.4); c.lineTo(x0 + 1, BAIZE.top - 3); c.stroke(); }
  const waste = g.waste.filter(q => !held.has(q)); if (waste.length) drawCard(c, columnAt(WASTE_AT), BAIZE.top, waste[waste.length - 1], 0, PLAYING.k);
  for (let s = 0; s < 4; s++) { const x = columnAt(3 + s), n = g.home[s] - (held.has(s * 13 + g.home[s] - 1) ? 1 : 0); place(x, BAIZE.top); if (n) drawCard(c, x, BAIZE.top, s * 13 + n - 1, 0, PLAYING.k); else { c.globalAlpha = .4; drawSuit(c, s, x, BAIZE.top, 1.7); c.globalAlpha = 1; } }
  for (let n = 0; n < 7; n++) { const x = columnAt(n), at = pileSpots(g, n); place(x, BAIZE.piles + h / 2); for (let i = 0; i < g.down[n]; i++) drawCard(c, x, at.under(i), null, 0, PLAYING.k); g.up[n].forEach((q, i) => { if (!held.has(q)) drawCard(c, x, at.y(i), q, 0, PLAYING.k); }); }
  const top = (to) => { const at = pileSpots(g, to), i = Math.max(0, g.up[to].filter(q => !held.has(q)).length - 1); return at.y(i); };
  if (picked !== null && !moving) { if (g.waste[g.waste.length - 1] === picked) ring(columnAt(WASTE_AT), BAIZE.top, "#ffe07a"); else g.up.forEach((pile, n) => { const i = pile.indexOf(picked); if (i >= 0) { const at = pileSpots(g, n); c.strokeStyle = "#ffe07a"; c.lineWidth = 3; c.beginPath(); c.roundRect(columnAt(n) - w / 2 - 1, at.y(i) - h / 2 - 1, w + 2, at.y(pile.length - 1) - at.y(i) + h + 2, 5); c.stroke(); } }); }
  for (const to of lit) { c.setLineDash([5, 4]); if (to === 7) ring(columnAt(3 + Math.floor((picked === null ? 0 : picked) / 13)), BAIZE.top, "#fff"); else ring(columnAt(to), top(to), "#fff"); c.setLineDash([]); }
  if (moving) moving.cards.forEach((q, i) => drawCard(c, moving.x, moving.y + i * 26, q, .03, PLAYING.k));
}

async function drawPatience(said = "", hint = null) {
  const d = await get("patience"), entering = tab !== "patience"; tab = "patience"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const g = d.game, head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Patience")], tally = el("p", { className: "quiet gap" }, d.won ? `It has come out ${d.won === 1 ? "once" : d.won === 2 ? "twice" : `${NUMBERED[d.won] || d.won} times`}. ` : "", d.star ? "There is a gold star for it." : "Have it come out three times, and there’s a gold star for it.");
  let busy = false, picked = null, lit = []; const says = el("p", { className: "answer", role: "status", hidden: !said }, said), say = (t) => { says.hidden = !t; says.textContent = t; };
  const send = async (body) => { if (busy) return null; busy = true; const got = await post("patience", body).catch(() => ({ ok: false, said: "Somebody opened the door, and the cards have blown about. Try that again." })); busy = false; return tab === "patience" ? got : null; };
  const go = async (body, noise = "snap") => { const focus = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.spot : "", got = await send(body); if (!got) return; if (got.ok && sound.on && sound.audio) sound[noise](); if (!got.ok) { say(got.said); look(); return; } await drawPatience(got.said || "", { ...got, dealt: body.do === "start" }); const next = focus && !content.contains(document.activeElement) && content.querySelector(`[data-spot="${focus}"]`); if (next) next.focus({ preventScroll: true }); };
  if (!g) return fill(head, says, el("p", {}, "There’s a pack of cards on the table by the window, and nobody using it. The idea is to get all four suits up at the top, in order, starting with the aces. In the piles, they go downwards, and red goes on black."), el("p", {}, el("b", {}, "Every pack can come out."), " Somebody has checked."), el("div", { className: "row" }, el("button", { className: "action", onclick: () => go({ do: "start" }) }, "Deal")), tally);
  const pic = el("canvas", { width: BAIZE.w * 2, height: tableHeight(g) * 2, className: "bench", role: "img", "aria-label": `A table with a game of patience on it. ${g.pack} left in the pack. ${g.home.reduce((a, b) => a + b, 0)} of the cards are up at the top.` }), look = (moving = null) => { if (pic.isConnected || moving === null) drawPatienceTable(pic, g, picked, lit, moving); };
  const fits = (card) => g.places[card] || [], inHand = (card) => { for (const pile of g.up) { const i = pile.indexOf(card); if (i >= 0) return pile.slice(i); } return [card]; }, drop = () => { picked = null; lit = []; look(); };
  const press = (card, column) => {                 // a card, or the top of a pile, or a space
    if (picked !== null && picked !== card && column !== null && (lit.includes(column) || fits(picked).includes(column))) return go({ do: "move", card: picked, to: column });
    if (card === null) return drop(); if (picked === card) return drop();
    const all = fits(card); if (!all.length) { picked = null; lit = []; look(); return say(`The ${cardName(card)} won’t go anywhere at the moment.`); }
    if (all.length === 1) return go({ do: "move", card, to: all[0] }); picked = card; lit = all; look(); say(`Where would you like the ${cardName(card)}?`);
  };
  const spots = [], spot = (key, words, x, y, tall, onclick, card = null) => { const b = el("button", { "aria-label": words, "data-spot": key, style: `left:${(x - PLAYING.w / 2) / 3.72}%;top:${y / pic.height * 200}%;width:${PLAYING.w / 3.72}%;height:${tall / pic.height * 200}%` }); let from = null, dragged = false;
    b.addEventListener("click", () => { if (dragged) { dragged = false; return; } onclick(); });
    if (card !== null) {                            // with a mouse you can pull them about as well. With a finger, that would stop the page from scrolling
      const where = (e) => { const r = pic.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * BAIZE.w, (e.clientY - r.top) / r.height * pic.height / 2]; };
      b.addEventListener("pointerdown", (e) => { dragged = false; if (e.pointerType === "touch" || e.button || busy) return; from = where(e); b.setPointerCapture(e.pointerId); });
      b.addEventListener("pointermove", (e) => { if (!from) return; const [mx, my] = where(e); if (!dragged && Math.hypot(mx - from[0], my - from[1]) < 5) return; if (!dragged) { dragged = true; picked = card; lit = fits(card); } look({ cards: inHand(card), x: mx, y: my + 8 }); });
      b.addEventListener("pointerup", (e) => { if (!from) return; from = null; if (!dragged) return; const [mx, my] = where(e); setTimeout(() => { dragged = false; }, 0); const column = Math.max(0, Math.min(6, Math.round((mx - BAIZE.left) / BAIZE.step))), to = my < BAIZE.piles - 6 ? (column >= 3 ? 7 : -1) : column; picked = null; lit = []; if (to >= 0 && !(to < 7 && g.up[to].includes(card))) { if (to === 7 && !fits(card).includes(7)) { look(); return say("That won’t go up yet."); } go({ do: "move", card, to }); } else look(); });
      b.addEventListener("pointercancel", () => { from = null; dragged = false; drop(); });
    }
    spots.push(b); };
  if (!g.done) {
    if (g.pack || g.under) spot("pack", g.pack ? `The pack, with ${g.pack} left in it. Turn one over` : "The pack is empty. Turn them all back over", columnAt(PACK_AT), BAIZE.top - PLAYING.h / 2, PLAYING.h, () => go({ do: "turn" }, "clack"));
    if (g.waste.length) { const q = g.waste[g.waste.length - 1]; spot("waste", `The ${cardName(q)}, from the pack`, columnAt(WASTE_AT), BAIZE.top - PLAYING.h / 2, PLAYING.h, () => press(q, null), q); }
    for (let s = 0; s < 4; s++) spot(`home${s}`, `${["Clubs", "Diamonds", "Hearts", "Spades"][s]}, ${g.home[s] ? `up to the ${cardName(s * 13 + g.home[s] - 1).split(" ")[0]}` : "with nothing up yet"}`, columnAt(3 + s), BAIZE.top - PLAYING.h / 2, PLAYING.h, () => { if (picked !== null && Math.floor(picked / 13) === s && fits(picked).includes(7)) go({ do: "move", card: picked, to: 7 }); else { drop(); say("Those are staying where they are."); } });
    for (let n = 0; n < 7; n++) { const at = pileSpots(g, n), pile = g.up[n]; if (!pile.length) spot(`space${n}`, `Pile ${n + 1}, which is empty`, columnAt(n), BAIZE.piles, PLAYING.h, () => press(null, n)); pile.forEach((q, i) => { const last = i === pile.length - 1; spot(last ? `top${n}` : `card${n}-${i}`, `The ${cardName(q)}, in pile ${n + 1}${last ? "" : `, with ${pile.length - 1 - i} on top of it`}${i === 0 && g.down[n] ? `, and ${g.down[n]} face down` : ""}`, columnAt(n), at.y(i) - PLAYING.h / 2, last ? PLAYING.h : at.gap, () => press(q, n), q); }); }
  }
  const put = async () => { const got = await send({ do: "finish" }); if (!got) return; if (!got.ok) return say(got.said); if (!calm) for (const now of got.seen) { drawPatienceTable(pic, now); if (sound.on && sound.audio) sound.clack(); await new Promise(r => setTimeout(r, 90)); if (tab !== "patience" || !pic.isConnected) return; } drawPatience(got.said); };
  const text = (words, body, off = false) => el("button", { className: "action plain", disabled: off, onclick: () => go(body, "clack") }, words), again = el("button", { className: g.done ? "action" : "link", onclick: () => { if (g.done || g.moves < 6 || again.dataset.sure) return go({ do: "start" }); again.dataset.sure = "yes"; again.textContent = "Press again, if you’re sure"; } }, g.done ? "Deal again" : "Put these away and deal again");
  const row = g.done ? el("div", { className: "row" }, again) : el("div", { className: "row" }, g.certain ? el("button", { className: "action", onclick: put }, "Put the rest up") : null, hint && hint.back ? el("button", { className: "action", onclick: () => go({ do: "back", all: true }, "clack") }, "Go back to there") : null, text("Take that back", { do: "back" }, !g.moves), g.certain ? null : text(`Ask ${g.who}`, { do: "ask" }));
  fill(head, el("div", { className: "passageview baize" }, pic, el("div", { className: "hotspots" }, spots)), says, row, g.done ? null : el("p", { className: "small quiet" }, "Press on a card to move it. If there’s more than one place for it, you’ll be asked. You can pull them about with a mouse as well."), g.done ? null : el("div", { className: "row" }, again), tally);
  if (hint && Number.isInteger(hint.card)) { picked = hint.card; lit = [hint.to]; } drawPatienceTable(pic, g, picked, lit); if (document.fonts && document.fonts.status !== "loaded") document.fonts.ready.then(() => { if (pic.isConnected) look(); });
  if ((entering || hint && hint.dealt) && innerWidth <= 900) pic.scrollIntoView({ block: "start" });
}
