/* The cats, and everybody who thinks they own one. */
"use strict";

/* A portrait, sitting. The more dinners it has had since yesterday, the more of it there is. */
function catPortrait(cat) {
  const w = 300, h = 210, pic = el("canvas", { width: w * 2, height: h * 2, className: "cat" }), c = pic.getContext("2d"), fat = 34 + Math.min(cat.dinners, 7) * 7, pale = cat.colour === "#efe6d6", line = pale ? "#6d5f50" : "#1e2623";
  pic.setAttribute("role", "img"); pic.setAttribute("aria-label", `A portrait of ${cat.name}. ${cat.build}`);
  c.scale(2, 2); c.fillStyle = "#b9c9b2"; c.fillRect(0, 0, w, h); c.fillStyle = "#a5533f"; c.beginPath(); c.ellipse(w / 2, h - 18, 120, 15, 0, 0, 7); c.fill();
  c.lineWidth = 2; c.strokeStyle = line; c.lineJoin = c.lineCap = "round"; c.fillStyle = cat.colour;
  const x = w / 2, floor = h - 18, shape = (draw) => { c.beginPath(); draw(); c.fill(); c.stroke(); };
  const m = cat.marks, white = pale ? "#ffffff" : "#f4efe2";
  c.save(); c.lineWidth = 15; c.beginPath(); c.moveTo(x + fat * .7, floor - 8); if (m.tail === "bent") { c.lineTo(x + fat + 26, floor - 10); c.lineTo(x + fat + 18, floor - 34); c.lineTo(x + fat + 38, floor - 52); } else c.quadraticCurveTo(x + fat + 42, floor - 2, x + fat + 24, floor - 44); c.stroke(); c.strokeStyle = cat.colour; c.lineWidth = 11; c.stroke(); c.restore();
  shape(() => c.ellipse(x, floor - 52, fat, 54, 0, 0, 7));
  shape(() => { c.moveTo(x - 27, 66); c.lineTo(x - 25, 30); c.lineTo(x - 5, 48); }); shape(() => { c.moveTo(x + 27, 66); c.lineTo(x + 25.7, 44); if (m.ears === "torn") { c.lineTo(x + 17, 43); c.lineTo(x + 24, 36); } c.lineTo(x + 25, 30); c.lineTo(x + 5, 48); });
  shape(() => c.ellipse(x, 71, 32, 27, 0, 0, 7));
  if (m.feet === "white") c.fillStyle = white; for (const s of [-1, 1]) shape(() => c.ellipse(x + s * 13, floor - 3, 11, 6, 0, 0, 7));
  if (m.collar === "bell") { c.save(); c.strokeStyle = "#b8412f"; c.lineWidth = 5; c.beginPath(); c.arc(x, 74, 29, .75, Math.PI - .75); c.stroke(); c.restore(); c.fillStyle = "#e0b43c"; shape(() => c.arc(x, 105, 5.5, 0, 7)); }
  // Contented cats have their eyes shut.
  for (const s of [-1, 1]) {
    if (cat.dinners > 3) { c.beginPath(); c.arc(x + s * 13, 66, 6, .2, Math.PI - .2); c.stroke(); }
    else { c.fillStyle = "#d9c04a"; shape(() => c.ellipse(x + s * 13, 67, 6, 6.5, 0, 0, 7)); c.fillStyle = "#1e2623"; c.beginPath(); c.ellipse(x + s * 13, 67, 1.8, 5, 0, 0, 7); c.fill(); }
    c.lineWidth = 1; for (const a of [-.12, .06, .24]) { c.beginPath(); c.moveTo(x + s * 14, 80); c.lineTo(x + s * 48, 80 + a * 34); c.stroke(); } c.lineWidth = 2;
  }
  c.fillStyle = "#d98a86"; c.beginPath(); c.moveTo(x - 4, 75); c.lineTo(x + 4, 75); c.lineTo(x, 80); c.fill(); c.beginPath(); c.moveTo(x, 80); c.quadraticCurveTo(x - 4, 86, x - 9, 82); c.moveTo(x, 80); c.quadraticCurveTo(x + 4, 86, x + 9, 82); c.stroke();
  return pic;
}

async function drawCats(number) {
  const cats = await get("cats"), cat = cats[number], cap = (t) => t[0].toUpperCase() + t.slice(1); tab = "cats"; chosen = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const choose = cats.map((c, i) => i === number ? null : el("button", { className: "link", onclick: () => drawCats(i).catch(() => {}) }, c.name));
  if (!cat) return fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The cats"),
    el("p", {}, "There are five cats in the village. If you add up everybody who owns one, there are rather more."),
    el("div", { className: "catshow" }, cats.map((c, i) => el("button", { onclick: () => drawCats(i).catch(() => {}) }, catPortrait(c), el("b", {}, c.name), el("small", {}, `${c.dinners || "no"} dinner${c.dinners === 1 ? "" : "s"} since yesterday`)))));
  const others = cat.homes.slice(1);
  fill(el("button", { className: "link", onclick: () => drawCats().catch(() => {}) }, "All the cats"), el("h2", { className: "gap" }, cat.name), catPortrait(cat),
    el("p", {}, `Officially of ${cat.homes[0].place}. ${cat.build} ${cat.text}`),
    others.length ? [el("h3", {}, "Also answers to"), others.map(o => el("div", { className: "weighin" }, el("span", {}, `\u201c${o.name}\u201d`, el("i", {}, `at ${o.place}`)), el("b", {}, `${o.meals} dinners`))),
      el("p", { className: "quiet gap" }, cat.known ? "This has all come out. It has made no difference." : others.length === 1 ? "Neither household knows about the other. Nobody has asked the cat." : "None of them know about the rest. Nobody has asked the cat.")]
      : el("p", { className: "quiet" }, "Nobody else has claimed it yet, but it is working on that."),
    el("h3", {}, "Its last day's work"), cat.round.length ? cat.round.map(r => el("div", { className: "line" }, el("time", {}, `${cap(r.day)}, ${r.at}`), cap(r.dish), ", from ", link(r.by), ` at ${r.place}`)) : el("p", {}, "No dinners at all, to hear it tell it."),
    el("h3", {}, "The others"), el("div", { className: "also" }, choose));
}
