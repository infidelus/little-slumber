/* Somebody who lives here shows you round. They point at things, and nothing on the map moves unless you move it. */
"use strict";

const TOUR = [
  { at: (g) => g.f && !g.f.inside ? aroundThem(g.f) : null, says: (g) => [`Hello. I’m ${g.name}. `, g.job ? `${g.job} ` : "", g.f && !g.f.inside ? "That’s me, in the ring. " : "I’m indoors just now, but there’ll be somebody about. ", "If you click on anybody, then you can follow them, and see what they’re thinking. We don’t mind. We do it to each other."] },
  { at: () => aroundPlace("shop"), says: () => ["You can look in at any window, too. Click on a building, or the green, or the bridge, and it’ll tell you who’s there, and what there is to do."] },
  { at: () => pointAt("#speeds"), says: () => ["This is how fast the day goes. You can leave it alone, because nothing’s in much of a hurry here. If you’re in the middle of a game, then the clock waits for you."] },
  { at: () => pointAt("#panel nav"), says: () => ["The News is what’s happened. The Gossip is what people say has happened. There’s generally a Mystery, and the Gazette’s our newspaper. It’s mostly about marrows."] },
  { at: () => pointAt("#content .todays"), says: () => ["If you don’t know where to start, then start here. It’s different every day."] },
  { at: () => pointAt("#content .toboard"), says: () => ["Everything else is on the noticeboard. There’s a lot of it, and nobody will ever expect you to do it all."] },
  { at: () => pointAt("#content .yourhome"), says: () => state.you ? ["This is your own front door. Everything to do with your life here is behind it."] : ["You could move in, if you like. You’ll get a hat. After that you can bring in anybody that you know."] },
  { at: () => null, says: () => ["That’s all of it, more or less. I’d better get on. If you want showing round again, then there’s a button for it on the News page."], last: true },
];
function pointAt(name) { const one = document.querySelector(name); if (!one) return null; const r = one.getBoundingClientRect(); return r.width && r.height ? { x: r.left - 6, y: r.top - 6, w: r.width + 12, h: r.height + 12 } : null; }
/* Where something on the map has got to on the screen, or nothing if it isn't on it. */
function onScreen(x, y, half) { const r = canvas.getBoundingClientRect(), a = r.left + (x - view.x) * view.zoom, b = r.top + (y - view.y) * view.zoom, k = half * view.zoom; return a < r.left || a > r.right || b < r.top || b > r.bottom ? null : { x: a - k, y: b - k, w: k * 2, h: k * 2, round: true }; }
const aroundThem = (f) => onScreen(f.x, f.y - 9, 25), aroundPlace = (kind) => { const p = Object.values(world.places).find(q => q.kind === kind); return p ? onScreen((p.door[0] + .5) * CELL, (p.door[1] - 1.2) * CELL, 46) : null; };

async function showMeRound() {
  const people = (await get("people")).filter(p => p.adult && !p.guest && p.id !== state.you && figures.has(p.id)); if (!people.length) return;
  openTab("news"); content.scrollTop = 0; const out = people.filter(p => !figures.get(p.id).inside && aroundThem(figures.get(p.id))), one = (out.length ? out : people)[0], job = one.title;
  const a = /^[aeiou]/.test(job) ? "an" : "a", guide = { ...one, get f() { return figures.get(one.id); }, job: job === "retired" ? "I’m retired, so I’ve got the time." : /between jobs/.test(job) ? "I’m between jobs, so I’ve got the time." : /computers/.test(job) ? "I do something in computers." : `I’m ${/postie|vicar|landlord|shopkeeper|baker$|doctor|head|constable|nurse|caretaker/.test(job) ? "the" : a} ${job}.` };
  const box = el("dialog", { id: "tour", "aria-label": "Being shown round" }), hole = el("div", { className: "tourhole", "aria-hidden": "true" }), says = el("p", { role: "status" }), count = el("small"), buttons = el("div", { className: "row" }), pic = el("canvas", { width: 168, height: 190, "aria-hidden": "true" }), card = el("div", { className: "tourcard" }, pic, el("div", {}, says, buttons, count)); let n = 0;
  const c = pic.getContext("2d"); c.scale(2, 2); c.fillStyle = "#b9c9b2"; c.fillRect(0, 0, 84, 95); const mine = state.you; state.you = null; try { bustOf(c, { ...guide.f, moving: false }, 42, 72, 8.6); } finally { state.you = mine; }
  const stop = () => { box.close(); box.remove(); };
  const button = (label, onclick, plain) => el("button", { className: plain ? "action plain" : "action", onclick }, label);
  const step = (to) => {
    n = to; const now = TOUR[n]; says.replaceChildren(...now.says(guide)); count.textContent = `${n + 1} of ${TOUR.length}`; content.scrollTop = 0; const one = [".todays", ".toboard", ".yourhome"][n - 4]; if (one && content.querySelector(one)) content.querySelector(one).scrollIntoView({ block: "nearest" });
    buttons.replaceChildren(...(now.last ? [button("Open the noticeboard", () => { stop(); drawBoard(); }), state.you ? null : button("Move in", () => { stop(); drawYou().catch(() => {}); }, true), button("I’ll just watch", stop, true)] : [button("Next", () => step(n + 1)), n ? button("Back", () => step(n - 1), true) : null, button("That’s enough", stop, true)]).filter(Boolean)); buttons.firstChild.focus(); place();
  };
  const place = () => {
    const r = TOUR[n].at(guide); hole.className = `tourhole${r ? r.round ? " round" : "" : " none"}`; const h = r || { x: innerWidth / 2, y: innerHeight / 2, w: 0, h: 0 }; Object.assign(hole.style, { left: `${h.x}px`, top: `${h.y}px`, width: `${h.w}px`, height: `${h.h}px` });
    /* The card goes wherever it isn't in the way of what's being pointed at. It only moves if it has to. */
    const wide = card.offsetWidth, tall = card.offsetHeight, room = [[(innerWidth - wide) / 2, (innerHeight - tall) / 2], [(innerWidth - wide) / 2, innerHeight - tall - 16], [(innerWidth - wide) / 2, 16], [16, (innerHeight - tall) / 2], [16, innerHeight - tall - 16], [16, 16]], clash = ([x, y]) => r ? Math.max(0, Math.min(x + wide, r.x + r.w) - Math.max(x, r.x)) * Math.max(0, Math.min(y + tall, r.y + r.h) - Math.max(y, r.y)) : 0;
    const key = `${n} ${innerWidth} ${innerHeight}`; if (card.dataset.key !== key || r && clash([card.offsetLeft, card.offsetTop]) > 0) { const best = room.map((spot, i) => [clash(spot), i, spot]).sort((a, b) => a[0] - b[0] || a[1] - b[1])[0][2]; card.dataset.key = key; card.style.left = `${Math.max(8, best[0])}px`; card.style.top = `${Math.max(8, best[1])}px`; }
  };
  box.append(hole, card); box.addEventListener("close", () => box.remove()); document.body.append(box); box.showModal(); step(0);
  requestAnimationFrame(function follow() { if (!box.isConnected) return; place(); requestAnimationFrame(follow); });
}
