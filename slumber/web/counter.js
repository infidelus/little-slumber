/* Minding the shop. Everybody wants something, and nobody will say what. */
"use strict";

/* The things on the shelves, each drawn in a square of 48. */
const GOODS = (() => {
  const box = (c, tint, x, y, w, h) => { c.fillStyle = tint; c.fillRect(x, y, w, h); c.strokeRect(x, y, w, h); }, round = (c, tint, x, y, r, r2 = r) => { c.fillStyle = tint; c.beginPath(); c.ellipse(x, y, r, r2, 0, 0, 7); c.fill(); c.stroke(); };
  const shape = (c, tint, ...points) => { c.fillStyle = tint; c.beginPath(); points.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fill(); c.stroke(); }, line = (c, ...points) => { c.beginPath(); points.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.stroke(); };
  const jar = (c, tint, label) => { box(c, tint, 13, 14, 22, 27); box(c, "#c94f3d", 12, 8, 24, 6); box(c, "#f7f0dc", 13, 23, 22, 11); if (label) label(c); };
  return {
    "candles": c => [[14, 14], [24, 9], [34, 17]].forEach(([x, y]) => { box(c, "#f5ecd0", x - 4, y + 7, 8, 40 - y - 5); round(c, "#f0a93a", x, y + 1, 2.4, 4.5); }),
    "string": c => { round(c, "#cda468", 23, 26, 14); for (const r of [4, 8, 12]) { c.beginPath(); c.ellipse(23, 26, r, 13, .8, 0, 7); c.stroke(); } line(c, [34, 34], [42, 41], [36, 44]); },
    "stamps": c => { for (const [x, y, t] of [[7, 9, "#7d4f8e"], [25, 9, "#a8433a"], [7, 27, "#3f6f94"], [25, 27, "#7d4f8e"]]) { box(c, "#fbf6e6", x, y, 16, 15); box(c, t, x + 2.5, y + 2.5, 11, 10); round(c, "#f3d9b8", x + 8, y + 7, 2.6, 3.2); } },
    "marmalade": c => jar(c, "#e8902c", c => round(c, "#f0a33a", 24, 28.5, 4)),
    "batteries": c => [12, 27].forEach(x => { box(c, "#c79a35", x, 13, 10, 9); box(c, "#3b3a40", x, 22, 10, 19); box(c, "#d9d9d4", x + 3, 9, 4, 4); }),
    "umbrella": c => { line(c, [24, 8], [24, 38]); c.beginPath(); c.arc(28, 38, 4, 0, 3.14); c.stroke(); c.fillStyle = "#3f6f94"; c.beginPath(); c.arc(24, 25, 17, 3.14, 0); c.quadraticCurveTo(35, 20, 30, 25); c.quadraticCurveTo(24, 20, 18, 25); c.quadraticCurveTo(12, 20, 7, 25); c.fill(); c.stroke(); },
    "tea": c => { box(c, "#2f6b4f", 11, 15, 26, 26); box(c, "#e0b552", 11, 10, 26, 6); box(c, "#f7f0dc", 16, 22, 16, 11); c.fillStyle = "#2b2622"; c.font = "bold 9px Georgia, serif"; c.textAlign = "center"; c.fillText("TEA", 24, 31); },
    "mousetrap": c => { shape(c, "#cfa56b", [6, 30], [34, 24], [43, 33], [14, 41]); c.lineWidth = 2; line(c, [16, 28], [23, 38], [38, 34], [30, 25]); c.lineWidth = 1.3; shape(c, "#f1cf52", [20, 27], [28, 19], [30, 26]); },
    "birdseed": c => { shape(c, "#b98a56", [12, 14], [36, 14], [39, 42], [9, 42]); box(c, "#8c6238", 14, 9, 20, 5); round(c, "#a8433a", 24, 29, 6, 5); shape(c, "#e0b552", [30, 27], [35, 29], [30, 31]); },
    "soap": c => { c.fillStyle = "#e6b7c4"; c.beginPath(); c.roundRect(8, 23, 32, 16, 6); c.fill(); c.stroke(); for (const [x, y, r] of [[15, 15, 4], [25, 11, 5.5], [34, 17, 3]]) round(c, "#e4f1f5", x, y, r); },
    "hot-water bottle": c => { c.fillStyle = "#b8433a"; c.beginPath(); c.roundRect(12, 16, 24, 27, 7); c.fill(); c.stroke(); box(c, "#b8433a", 20, 9, 8, 7); box(c, "#3b3a40", 18, 5, 12, 4); for (const y of [23, 29, 35]) line(c, [17, y], [31, y]); },
    "matches": c => { box(c, "#e8c25a", 8, 22, 32, 18); box(c, "#a8433a", 13, 26, 22, 10); for (const x of [14, 20, 26, 32]) { line(c, [x, 22], [x + 1, 11]); round(c, "#b8322a", x + 1, 10, 2); } },
    "light bulb": c => { round(c, "#fbeeb0", 24, 20, 12.5); box(c, "#b6b7b2", 19, 32, 10, 8); line(c, [19, 36], [29, 36]); line(c, [20, 24], [22, 17], [24, 23], [26, 17], [28, 24]); },
    "wool": c => { round(c, "#c79a2e", 22, 28, 13); for (const a of [-.7, 0, .7]) { c.beginPath(); c.ellipse(22, 28, 12, 5, a, 0, 7); c.stroke(); } c.lineWidth = 2; line(c, [30, 37], [42, 8]); line(c, [20, 38], [33, 7]); c.lineWidth = 1.3; },
    "glue": c => { shape(c, "#f3efe2", [16, 20], [32, 20], [34, 42], [14, 42]); shape(c, "#d9772e", [19, 20], [29, 20], [25.5, 7], [22.5, 7]); box(c, "#3f6f94", 15, 27, 18, 9); },
    "mints": c => { c.save(); c.translate(24, 26); c.rotate(-.5); box(c, "#e9f3ee", -17, -7, 34, 14); box(c, "#3c8a6c", -9, -7, 18, 14); c.restore(); round(c, "#fbfbf6", 37, 38, 5.5); round(c, "#cfd8d2", 37, 38, 1.8); },
    "pegs": c => [[14, -.15], [25, .05], [36, .2]].forEach(([x, a]) => { c.save(); c.translate(x, 26); c.rotate(a); box(c, "#d9b27a", -4.5, -15, 4, 30); box(c, "#d9b27a", .5, -15, 4, 30); box(c, "#a9aaa6", -5.5, -4, 11, 4); c.restore(); }),
    "torch": c => { c.save(); c.translate(25, 25); c.rotate(-.6); c.fillStyle = "#ffe79a88"; c.beginPath(); c.moveTo(14, -7); c.lineTo(30, -13); c.lineTo(30, 13); c.lineTo(14, 7); c.fill(); box(c, "#3b3a40", -18, -5, 24, 10); shape(c, "#8d8e8a", [6, -5], [14, -8], [14, 8], [6, 5]); box(c, "#b8433a", -8, -7, 5, 3); c.restore(); },
    "dog biscuits": c => [[24, 16, -.3], [22, 33, .25]].forEach(([x, y, a]) => { c.save(); c.translate(x, y); c.rotate(a); for (const e of [-11, 11]) for (const f of [-4, 4]) round(c, "#c98f48", e, f, 4.8); c.fillStyle = "#c98f48"; c.fillRect(-11, -4, 22, 8); line(c, [-7, -4], [7, -4]); line(c, [-7, 4], [7, 4]); c.restore(); }),
    "pickled onions": c => { box(c, "#cfd9b8", 11, 14, 26, 28); box(c, "#4c6b3a", 10, 8, 28, 6); for (const [x, y] of [[18, 21], [29, 22], [23, 29], [17, 36], [31, 35]]) round(c, "#e9d3a6", x, y, 4.6); },
    "sticking plasters": c => [-.75, .75].forEach(a => { c.save(); c.translate(24, 25); c.rotate(a); c.fillStyle = "#e5b48c"; c.beginPath(); c.roundRect(-18, -6, 36, 12, 6); c.fill(); c.stroke(); box(c, "#f6e3cd", -6, -6, 12, 12); c.restore(); }),
    "birthday card": c => { shape(c, "#f7f0dc", [10, 9], [32, 7], [32, 41], [10, 41]); shape(c, "#e6dcc0", [32, 7], [40, 12], [40, 44], [32, 41]); box(c, "#e6b7c4", 14, 27, 14, 8); for (const x of [17, 21, 25]) { line(c, [x, 27], [x, 21]); round(c, "#f0a93a", x, 19.5, 1.2, 2); } },
    "reading glasses": c => { c.lineWidth = 2; round(c, "#dcebf0", 14, 27, 8.5); round(c, "#dcebf0", 34, 27, 8.5); c.beginPath(); c.arc(24, 27, 3, 3.5, 5.9); c.stroke(); line(c, [6, 25], [9, 14]); line(c, [42, 25], [39, 14]); c.lineWidth = 1.3; },
    "alarm clock": c => { round(c, "#d9a63a", 15, 12, 5); round(c, "#d9a63a", 33, 12, 5); line(c, [14, 38], [10, 43]); line(c, [34, 38], [38, 43]); round(c, "#a8433a", 24, 27, 14); round(c, "#fbf6e6", 24, 27, 10.5); c.lineWidth = 2; line(c, [24, 20], [24, 27], [29, 30]); c.lineWidth = 1.3; },
  };
})();
const goods = (name, size = 48) => { const pic = el("canvas", { width: 96, height: 96, "aria-hidden": "true" }), c = pic.getContext("2d"); pic.style.width = pic.style.height = `${size}px`; c.scale(2, 2); c.strokeStyle = "#2b2622"; c.lineWidth = 1.3; c.lineJoin = c.lineCap = "round"; if (GOODS[name]) GOODS[name](c); return pic; };

async function drawCounter(last = null) {
  const d = await get("counter"), entering = tab !== "counter"; tab = "counter"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const W = 372, H = 170, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench till", role: "img", "aria-label": d.customer ? `The shop counter, with ${d.customer.name} at the front of the queue` : "The shop counter, with nobody waiting" }), c = pic.getContext("2d");
  const heard = last && el("div", { className: "line heard" }, `\u201c${last.said}\u201d `, last.by), cap = (t) => t[0].toUpperCase() + t.slice(1);
  let busy = false; const hand = async (item) => { if (busy) return; busy = true; const got = await post("counter", { item }).catch(() => ({ said: "The till is stuck." })); if (tab !== "counter") return; await drawCounter(got.ok ? { said: got.said, by: got.by } : { said: got.said, by: "" }); const next = [...content.querySelectorAll(".shelves button")].find(b => b.value === item); if (next) next.focus({ preventScroll: true }); };
  const marks = d.queue.length ? el("p", { className: "quiet" }, `Served ${d.at} of ${d.queue.length}. ${d.score} out of a possible ${d.most}.`) : null, waiting = d.customer && !d.why;
  fill(el("button", { className: "link", onclick: () => openTab("news") }, "Back"), el("h2", { className: "gap" }, "Minding the shop"), pic, heard,
    d.why && !d.verdict ? el("p", { className: "answer" }, `${cap(d.why)}.`)
      : d.verdict ? [el("p", { className: "answer", role: "status" }, d.verdict), marks, el("p", {}, `You made ${d.score} out of ${d.most}. Your best so far is ${d.best}. ${d.keeper ? `${d.keeper.first} is back, and there will be another queue tomorrow.` : "There will be another queue tomorrow."}`), d.queue.map(q => el("div", { className: "line" }, link(q), q.got === "nothing" ? " went away without" : ` went home with the ${q.got}${q.tries > 1 ? ", in the end" : ""}`))]
      : [el("p", { className: "answer", role: "status" }, d.customer.opening ? `\u201c${d.customer.opening} ${d.customer.clue}\u201d` : `\u201c${d.customer.clue}\u201d`), el("p", { className: "quiet" }, link(d.customer), d.customer.again ? ". This is your last try." : d.at || d.customer.again ? "" : `. ${d.keeper ? `${d.keeper.first} has gone to see about a delivery` : "The shopkeeper has gone to see about a delivery"}, and has left you with the keys. Hand over whatever they want. You have two tries at each.`), marks],
    waiting ? el("div", { className: "shelves" }, d.shelves.map(name => el("button", { value: name, onclick: () => hand(name).catch(() => { busy = false; }) }, goods(name), el("span", {}, cap(name))))) : null);
  const began = performance.now(), queue = d.queue.slice(d.at).map(q => figures.get(q.id)).filter(Boolean);
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#d9c69b"; c.fillRect(0, 0, W, H); c.fillStyle = "#c9b283"; for (let x = 0; x < W; x += 24) c.fillRect(x, 0, 2, 120);
    c.fillStyle = "#a9c6cf"; c.fillRect(18, 18, 84, 62); c.strokeStyle = "#6b4a2f"; c.lineWidth = 5; c.strokeRect(18, 18, 84, 62); c.lineWidth = 2; c.beginPath(); c.moveTo(60, 18); c.lineTo(60, 80); c.moveTo(18, 49); c.lineTo(102, 49); c.stroke();
    c.fillStyle = "#6b4a2f"; for (const y of [40, 74]) c.fillRect(206, y, 156, 5); c.strokeStyle = INK; c.lineWidth = 1; ["#a8433a", "#3f6f94", "#d9a63a", "#4c6b3a", "#7d4f8e", "#d9772e", "#a8433a", "#3f6f94"].forEach((t, i) => { for (const y of [22, 56]) { c.fillStyle = y > 40 ? ["#d9a63a", "#4c6b3a", "#a8433a"][i % 3] : t; c.fillRect(212 + i * 18.5, y, 13, 18); c.strokeRect(212 + i * 18.5, y, 13, 18); c.fillStyle = "#f7f0dc"; c.fillRect(214 + i * 18.5, y + 5, 9, 6); } });
    c.fillStyle = "#8d6f52"; c.fillRect(0, 142, W, 28); const step = calm ? 0 : Math.max(0, 1 - (now - began) / 500) * (last ? 34 : 0), old = pen; pen = c;
    try { queue.slice(0, 6).reverse().forEach((f, i, all) => { const n = all.length - 1 - i, x = 214 - n * 36 - step, big = n ? 2.3 : 2.7; c.save(); c.translate(x, 150 - (n % 2) * 4 + (calm || n ? 0 : Math.sin(now / 500) * .8)); c.scale(big, big); drawFigure({ ...f, x: 0, y: 0, moving: false, dog: "" }, now); c.restore(); }); } finally { pen = old; }
    c.fillStyle = "#7a4f31"; c.strokeStyle = INK; c.lineWidth = 1.5; c.fillRect(248, 116, 124, 54); c.strokeRect(248, 116, 126, 56); c.fillStyle = "#a87447"; c.fillRect(240, 108, 134, 9); c.strokeRect(240, 108, 134, 9);
    c.fillStyle = "#b98d3a"; c.fillRect(306, 78, 48, 30); c.strokeRect(306, 78, 48, 30); c.fillStyle = "#f7f0dc"; c.fillRect(312, 68, 36, 12); c.strokeRect(312, 68, 36, 12); c.fillStyle = INK; c.font = "11px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(d.queue.length ? `${d.score}` : "0", 330, 78); for (let i = 0; i < 8; i++) { c.fillStyle = "#f7f0dc"; c.beginPath(); c.arc(315 + (i % 4) * 10, 89 + (i >> 2) * 9, 2.8, 0, 7); c.fill(); c.stroke(); }
    c.fillStyle = "#d9b64a"; c.beginPath(); c.arc(274, 108, 9, 3.14, 0); c.fill(); c.stroke(); c.beginPath(); c.arc(274, 98, 2, 0, 7); c.fill(); c.stroke();
    requestAnimationFrame(paint);
  })(began);
}
