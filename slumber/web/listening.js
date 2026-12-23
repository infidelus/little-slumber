/* Listening in. What the speech bubbles are actually about. */
"use strict";

async function drawListening(want = {}) {
  const r = await get("listen?" + new URLSearchParams(want)), c = r.chat; tab = "listening"; chosen = null; followed = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: () => openTab("news") }, "Back"), title = el("h2", { className: "gap" }, "Listening in");
  if (!c) return fill(back, title, el("p", {}, "Nobody is talking just now. You can hear a clock, and somebody not saying what they think."), el("button", { className: "action plain", onclick: () => drawListening().catch(() => {}) }, "Try again"));
  const people = { [c.a.id]: c.a, [c.b.id]: c.b };
  // Each line arrives after a pause, as it would if you were behind the hedge.
  const lines = c.lines.map(([who, line], i) => { const n = el("p", { className: "speech" + (who === c.b.id ? " right" : "") }, el("b", {}, people[who].first), line); n.style.borderColor = world.coats[people[who].coat]; if (!calm) n.style.animationDelay = i * .7 + "s"; return n; });
  const after = el("div", { className: "after" }, c.slips.map(s => el("p", { className: "answer" }, s)), c.effects.map(e => el("p", { className: "quiet" }, e)));
  if (!calm) after.style.animationDelay = c.lines.length * .7 + "s";
  fill(back, title, el("p", { className: "quiet" }, link(c.a), " and ", link(c.b), `, at ${c.place}, ${c.at}`), lines, after,
    el("button", { className: "action plain gap", onclick: () => drawListening().catch(() => {}) }, "Listen to somebody else"),
    r.others.length ? [el("h3", {}, "Also talking"), r.others.map(o => el("div", { className: "line" }, el("button", { className: "link", onclick: () => drawListening({ a: o.a, b: o.b, t: o.t }).catch(() => {}) }, o.names.join(" and ")), `, at ${o.place}`, o.gossip ? el("i", { className: "quiet" }, " (lowered voices)") : null))] : null);
}
