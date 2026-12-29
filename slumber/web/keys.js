/* Going about the map without a mouse. The arrow keys move a ring, and Enter clicks on whatever is in it. */
"use strict";

const ringAt = { x: 0, y: 0, on: false, said: "" }, RING_EDGE = 56, RING_KEYS = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
/* The same as a mouse would say about where it is. */
const ringPoint = () => { const r = canvas.getBoundingClientRect(); return { clientX: r.left + ringAt.x, clientY: r.top + ringAt.y }; };

function showRing() {
  const mark = $("#ring"), w = canvas.clientWidth, h = canvas.clientHeight; if (!ringAt.on) { ringAt.on = true; ringAt.x = w / 2; ringAt.y = h / 2; }
  ringAt.x = Math.max(8, Math.min(w - 8, ringAt.x)); ringAt.y = Math.max(8, Math.min(h - 8, ringAt.y)); mark.hidden = false; mark.style.left = `${ringAt.x}px`; mark.style.top = `${ringAt.y}px`; explain(ringPoint());
}
function hideRing() { if (!ringAt.on) return; ringAt.on = false; ringAt.said = ""; $("#ring").hidden = true; $("#tip").hidden = true; $("#ringsays").textContent = ""; }
/* It moves across the screen, and when it gets near the edge the map moves instead, if there is any more of it. */
function moveRing(dx, dy) {
  const w = canvas.clientWidth, h = canvas.clientHeight, was = [view.x, view.y], x = ringAt.x + dx, y = ringAt.y + dy; followed = null;
  if (dx > 0 && x > w - RING_EDGE || dx < 0 && x < RING_EDGE) view.x += dx / view.zoom; if (dy > 0 && y > h - RING_EDGE || dy < 0 && y < RING_EDGE) view.y += dy / view.zoom; clampView();
  if (view.x === was[0]) ringAt.x = x; if (view.y === was[1]) ringAt.y = y; showRing();
}
canvas.addEventListener("keydown", (e) => {
  if (!world || !state || !painter || state.nap || e.ctrlKey || e.metaKey || e.altKey) return; const way = RING_KEYS[e.key], first = !ringAt.on;
  if (way) { e.preventDefault(); if (first) return showRing(); const far = e.shiftKey ? 60 : 12; moveRing(way[0] * far, way[1] * far); }
  else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); if (first) return showRing(); if (!e.repeat) pick(ringPoint()); }
  else if (e.key === "+" || e.key === "=" || e.key === "-") { e.preventDefault(); if (first) showRing(); const at = ringPoint(); zoomAt(at.clientX, at.clientY, e.key === "-" ? 1 / 1.3 : 1.3); showRing(); }
  else if (e.key === "Escape") hideRing();
});
/* Only for somebody who came here with the Tab key. A mouse has a pointer of its own. */
canvas.addEventListener("focus", () => { if (painter && state && !state.nap && canvas.matches(":focus-visible")) showRing(); });
canvas.addEventListener("blur", hideRing); canvas.addEventListener("pointerdown", hideRing); canvas.addEventListener("pointermove", (e) => { if (e.movementX || e.movementY) hideRing(); });
/* People walk in and out of it, so what it says has to keep up. Anybody listening is only told when it is something else, and has stopped for a moment. */
setInterval(() => {
  if (!ringAt.on || !world || !state) return; if (state.nap) return hideRing(); showRing(); const tip = $("#tip"), text = tip.hidden ? "" : tip.textContent; if (text === ringAt.said) $("#ringsays").textContent = text; ringAt.said = text;
}, 400);

/* The keys go to whatever game is on the page, without anybody having to click on it first. It only happens if nothing else wants them: if you're
   typing, or you've got to something with the Tab key, then you know where you are. */
const PLAYABLE = '#content [data-keys], #content canvas[tabindex="0"]';
document.addEventListener("keydown", (e) => {
  if (e.defaultPrevented || !e.isTrusted || e.ctrlKey || e.metaKey || e.altKey || footLoose || document.querySelector("dialog[open]")) return; const on = document.activeElement, nowhere = !on || on === document.body || on === content, arrow = Boolean(RING_KEYS[e.key]), letter = /^[a-z0-9]$/i.test(e.key) || e.key === "Backspace";
  if (!nowhere && !(arrow && on.tagName === "BUTTON" && (content.contains(on) || on.closest("nav")))) return; if (!arrow && !letter && e.key !== " " && e.key !== "Enter") return;
  const game = [...document.querySelectorAll(PLAYABLE)].find(g => { const r = g.getBoundingClientRect(), box = content.getBoundingClientRect(); return g.offsetParent && r.bottom > box.top + 30 && r.top < box.bottom - 30; }); if (!game || game.contains(on)) return;
  if (game.tabIndex >= 0) game.focus({ preventScroll: true }); const wants = !game.dispatchEvent(new KeyboardEvent("keydown", { key: e.key, code: e.code, repeat: e.repeat, shiftKey: e.shiftKey, bubbles: false, cancelable: true }));
  if (wants) e.preventDefault(); else if (game === document.activeElement) { if (nowhere) game.blur(); else on.focus({ preventScroll: true }); }
});
