/* The Mystery page, and the pictures for it: where it happened, what has gone, and what was left behind. */
"use strict";

const CASEBOOK = (() => {
  let c = null, ghost = false, thick = 3;
  /* The brushes. When it's still missing, they leave an outline and nothing else. */
  const ink = (k, w = thick) => { c.fillStyle = ghost ? "#fffaf0" : k; c.fill(); c.strokeStyle = INK; c.lineWidth = w; c.stroke(); };
  const b = (k, x, y, w, h, r = 0) => { c.beginPath(); c.roundRect(x, y, w, h, r); ink(k); }, o = (k, x, y, a, z = a) => { c.beginPath(); c.ellipse(x, y, a, z, 0, 0, 7); ink(k); }, p = (k, d) => { const it = new Path2D(d); c.fillStyle = ghost ? "#fffaf0" : k; c.fill(it); c.strokeStyle = INK; c.lineWidth = thick; c.stroke(it); };
  const l = (k, w, d) => { c.strokeStyle = ghost ? INK : k; c.lineWidth = ghost ? 2.4 : w; c.stroke(new Path2D(d)); }, say = (t, x, y, size, k = INK) => { c.fillStyle = k; c.font = `${size}px Fell, Georgia, serif`; c.textAlign = "center"; c.fillText(t, x, y); };
  /* Everything that can go missing (see LOOT in words.py), standing on the ground at 0, 0. */
  const loot = [
    ["bicycle clips", () => { for (const x of [-34, 34]) { l("#8a8f92", 10, `M${x - 14} -14A26 26 0 1 1 ${x + 14} -14`); l("#dfe5e8", 4, `M${x - 14} -14A26 26 0 1 1 ${x + 14} -14`); } }],
    ["candlestick", () => { p("#e0ae4d", "M-34 0Q-30 -14 -8 -16L-8 -60L-20 -66L20 -66L8 -60L8 -16Q30 -14 34 0Z"); b("#fffaf0", -7, -112, 14, 46, 2); p("#f0b23c", "M0 -136Q12 -122 0 -112Q-12 -122 0 -136Z"); }],
    ["dartboard", () => { o("#2b2b2b", 0, -62, 60); for (let i = 0; i < 20 && !ghost; i++) { c.fillStyle = i % 2 ? "#efe3c4" : "#2f3a36"; c.beginPath(); c.moveTo(0, -62); c.arc(0, -62, 48, i * Math.PI / 10, (i + 1) * Math.PI / 10); c.fill(); } o("#4d8a5a", 0, -62, 12); o("#b8412f", 0, -62, 5); }],
    ["tankard", () => { l("#8a9094", 11, "M30 -76Q66 -74 62 -46Q58 -20 32 -22"); p("#b7bec2", "M-34 0L-28 -92L28 -92L36 0Z"); o("#fffaf0", 0, -94, 29, 9); l("#7d868b", 3, "M-32 -30L34 -30"); }],
    ["cheese", () => { p("#f0c95c", "M-66 0L-66 -44L52 -78Q70 -60 68 -34L68 0Z"); l("#b98c2e", 3, "M-66 -44L68 -34"); for (const [x, y, r] of [[-38, -20, 9], [4, -16, 12], [44, -20, 7]]) o("#d9a93a", x, y, r); p("#b8412f", "M46 -84L60 -112L74 -84L68 -58L60 -72L52 -58Z"); }],
    ["humbugs", () => { b("#dfeaea", -38, -92, 76, 92, 12); b("#8a5a36", -32, -110, 64, 20, 5); for (let i = 0; i < 14; i++) { const x = -26 + i % 5 * 13 + Math.floor(i / 5) % 2 * 6, y = -12 - Math.floor(i / 5) * 18; o(i % 2 ? "#3b302a" : "#e8dfc6", Math.min(x, 28), y, 8, 7); } }],
    ["skeleton", () => { l("#fffaf0", 6, "M0 -112L0 -56M-18 -100L18 -100M-15 -88L15 -88M-12 -76L12 -76M-14 -56L14 -56M-12 -56L-16 0M12 -56L16 0M-18 -100L-30 -62M18 -100L32 -118L40 -142"); o("#fffaf0", 0, -132, 19, 20); for (const x of [-7, 7]) o(INK, x, -134, 3); l(INK, 2.4, "M-8 -122Q0 -118 8 -122"); }],
    ["tortoise", () => { for (const x of [-36, 28]) b("#8fa15c", x, -18, 16, 18, 5); o("#8fa15c", 62, -26, 17, 13); o(INK, 67, -29, 2.4); p("#7a6236", "M-56 -14Q-50 -72 0 -72Q48 -70 52 -14Z"); l("#5b4828", 3, "M-28 -16L-18 -46L18 -46L28 -16M-18 -46L-26 -62M18 -46L26 -62"); }],
    ["tea urn", () => { b("#5b5148", -40, -10, 80, 10, 3); p("#c3cacd", "M-36 -10L-40 -88Q0 -108 40 -88L36 -10Z"); o("#8a9094", 0, -108, 8); b("#8a9094", -4, -40, 34, 9, 3); b("#3b302a", 20, -56, 7, 18, 2); for (const s of [-1, 1]) l("#5b5148", 7, `M${s * 40} -76Q${s * 60} -66 ${s * 38} -52`); }],
    ["Queen Mother", () => { b("#b8842c", -50, -128, 100, 128, 3); b("#cfe0dc", -38, -116, 76, 104); p("#9cb7d8", "M-28 -12Q-28 -48 0 -48Q28 -48 28 -12Z"); o("#f0cba8", 0, -66, 17, 19); p("#9cb7d8", "M-32 -76Q0 -90 32 -76Q24 -106 0 -106Q-24 -106 -32 -76Z"); o("#fffaf0", 14, -96, 7); l("#fffaf0", 4, "M-12 -44Q0 -36 12 -44"); }],
    ["sourdough", () => { b("#e9e2d2", -34, -78, 68, 78, 10); if (!ghost) { c.fillStyle = "#e2c48a"; c.fillRect(-31, -56, 62, 50); } p("#e2c48a", "M-42 -76Q-44 -100 -18 -96Q0 -118 20 -98Q46 -98 40 -76Q26 -58 14 -74Q0 -54 -14 -74Q-30 -56 -42 -76Z"); for (const x of [-10, 10]) o(INK, x, -86, 2.6); b("#fffaf0", -22, -42, 44, 20, 2); say("Clint", 0, -26, 17); }],
    ["wedding-cake", () => { p("#fffaf0", "M-46 0Q-44 -18 0 -18Q44 -18 46 0Z"); p("#3b4a5a", "M-32 -18L-28 -64L-8 -64L-4 -18Z"); o("#f0cba8", -18, -76, 12); b("#2b2b2b", -28, -98, 20, 13, 1); p("#fffaf0", "M2 -18Q8 -64 18 -64Q28 -64 40 -18Z"); o("#f0cba8", 18, -76, 12); l("#fffaf0", 4, "M8 -86Q18 -98 30 -84Q38 -62 40 -40"); }],
    ["comfortable chair", () => { for (const x of [-46, 36]) b("#5b3a26", x, -12, 10, 12, 2); p("#4d7a58", "M-40 -20L-44 -104Q0 -128 44 -104L40 -20Z"); b("#5f8f68", -40, -52, 80, 24, 9); for (const x of [-60, 38]) b("#4d7a58", x, -70, 22, 60, 10); b("#4d7a58", -40, -30, 80, 20, 4); }],
    ["Country Life", () => { c.save(); c.translate(0, -2); c.rotate(-.07); b("#fffaf0", -42, -112, 84, 112, 2); if (!ghost) { c.fillStyle = "#a9d3e2"; c.fillRect(-36, -80, 72, 46); c.fillStyle = "#7ea25c"; c.fillRect(-36, -50, 72, 42); } say("Country", 0, -96, 17); say("Life", 0, -82, 15); b("#e9d9b4", -10, -56, 28, 20); say("1987", 22, -12, 13); c.restore(); }],
    ["pumpkin", () => { b("#5f7d3c", -7, -122, 14, 24, 4); for (const [x, w] of [[-42, 34], [42, 34], [-20, 34], [20, 34], [0, 28]]) o("#dd8a3c", x, -52, w, 52); }],
    ["trousers", () => { p("#5a6f8f", "M-32 -118L32 -118L44 0L12 0L0 -72L-12 0L-44 0Z"); b("#c4604f", -34, -46, 18, 18); b("#e0ae4d", 16, -64, 16, 16); l("#c9a35a", 5, "M-32 -110L32 -110"); }],
  ];
  /* What people leave behind, by hobby (see HOBBIES in words.py), in a bag that's 48 by 48. */
  const left = [
    ["soil", () => { p("#6b4b32", "M12 36Q12 26 20 27Q25 19 31 27Q38 28 36 36Z"); }], ["float", () => { l(INK, 2, "M24 9L24 15M24 32L24 38"); o("#fffaf0", 24, 24, 6, 9); p("#b8412f", "M18 23Q19 14 24 14Q29 14 30 23Z"); }],
    ["bird", () => { b("#fffaf0", 12, 11, 24, 28, 1); l("#5b5148", 1.8, "M17 26Q20 18 26 21Q32 19 31 25Q28 32 21 31ZM16 24L20 25"); }], ["bell-rope", () => { for (const [i, k] of ["#b8412f", "#fffaf0", "#3d6690"].entries()) l(k, 4, `M${17 + i * 7} 35Q${14 + i * 7} 24 ${19 + i * 7} 14`); }],
    ["dart", () => { p("#e0ae4d", "M24 12L35 20L31 33L24 28L17 33L13 20Z"); l(INK, 2, "M24 12L24 36"); }], ["cobalt", () => { p("#2f56a8", "M11 28Q16 18 24 23Q32 14 37 22Q34 29 26 30Q18 37 11 28Z"); }],
    ["mustard", () => l("#d1a02c", 4, "M12 32Q15 15 22 25Q28 36 32 23Q34 15 37 20")], ["icing", () => { for (const [x, y, r] of [[17, 31, 4], [24, 27, 5], [31, 31, 4], [21, 21, 2.500], [29, 20, 2]]) o("#fffaf0", x, y, r); }],
    ["signal box", () => { b("#c4604f", 16, 26, 16, 12); b("#a9cbd0", 14, 18, 20, 9); p("#4b5157", "M11 18L24 10L37 18Z"); }], ["ring-pull", () => { l("#6d777c", 6, "M24 14A7 7 0 1 1 23.900 14M24 28L24 36"); l("#dfe5e8", 2.600, "M24 14A7 7 0 1 1 23.900 14M24 28L24 36"); }],
    ["rhyme", () => { p("#fffaf0", "M12 18L20 13L29 16L37 14L35 24L38 33L28 36L19 34L11 36L14 27Z"); l("#5b5148", 1.6, "M18 21L31 20M18 26L27 26M18 31L30 30"); }], ["peg", () => { c.save(); c.translate(24, 25); c.rotate(.7); b("#b8412f", -2.600, -13, 5.200, 26, 2); c.restore(); }],
  ];
  const small = (draw) => { const pic = el("canvas", { width: 96, height: 96, className: "emblem", "aria-hidden": "true" }); c = pic.getContext("2d"); ghost = false; thick = 1.7; c.scale(2, 2); c.lineJoin = c.lineCap = "round"; c.beginPath(); c.roundRect(0, 0, 48, 48, 7); c.fillStyle = "#f7efd9"; c.fill(); draw(); thick = 3; return pic; };
  /* A thread, a hand, a stool, or whatever else was found. */
  const clue = (text) => {
    const found = /^Found at the scene/.test(text) && left.find(([word]) => text.includes(word)), wool = text.match(/thread of (\w+) wool/);
    if (found) return small(() => { b("#dfeaea", 7, 7, 34, 36, 3); l("#8a9094", 2, "M7 11L41 11"); found[1](); });
    if (wool && world.coats[wool[1]]) return small(() => { b("#8a5a36", 5, 5, 11, 38); b("#c9973a", 13, 23, 13, 6, 2); l(INK, 6.500, "M25 26Q34 20 32 31Q30 42 42 37"); l(world.coats[wool[1]], 4, "M25 26Q34 20 32 31Q30 42 42 37"); });
    if (/top shelf/.test(text)) return small(() => { for (const y of [15, 28, 41]) b("#8a5a36", 5, y, 38, 4); for (const y of [28, 41]) for (const x of [9, 20, 31]) b(["#b8412f", "#3d6690", "#e0ae4d"][(x + y) % 3], x, y - 8, 7, 8, 1); l("#b8412f", 2.400, "M24 12L24 4M20 7L24 3L28 7"); });
    if (/handprint/.test(text)) return small(() => { b("#8a5a36", 5, 3, 38, 42); p("#e8dfc6", "M17 41L14 28L10 22L14 20L18 25L17 12L21 11L23 22L24 9L28 9L28 22L32 12L35 14L32 25L32 41Z"); });
    if (/stool/.test(text)) return small(() => { l("#6b4b32", 4, "M15 24L10 42M33 24L38 42M13 34L35 34"); b("#b98550", 8, 18, 32, 7, 2); l("#a99b78", 2, "M4 44L20 44M26 44L32 44"); });
    if (/footprints/.test(text)) return small(() => { for (const [x, y, a] of [[16, 28, -.15], [32, 18, .15]]) { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = "#6f9fb8"; c.beginPath(); c.ellipse(0, -5, 6, 9, 0, 0, 7); c.fill(); c.beginPath(); c.ellipse(0, 11, 4.500, 5, 0, 0, 7); c.fill(); c.restore(); } });
    return EMBLEMS.draw("case");
  };
  /* Where it was taken from. There's an outline of it until it's back, and somebody has put a tape across. */
  let last = { key: "", pic: null };
  const scene = (d) => {
    const it = loot.find(([word]) => d.item.includes(word)), who = d.status === "open" ? d.finder_id : d.culprit_id, sees = figures.has(who), key = [d.id, d.status, who, sees, state.sky, state.season, state.snow > 1, Math.round(darkness() * 8)].join(); if (last.key === key) return last.pic;
    const back = d.status === "solved", pic = el("canvas", { width: 1488, height: 600, className: "bench portrait", role: "img", "aria-label": !who ? `${cap1(d.item)}, where it should be.` : back ? `${cap1(d.item)}, back where it was.` : `Where ${d.item} used to be. There’s only an outline.` }); c = pic.getContext("2d"); c.scale(2, 2); ghost = false; BACKDROPS(c, d.kind);
    c.strokeStyle = INK; c.lineWidth = 3; c.lineJoin = c.lineCap = "round"; b("#8a5a36", 284, 236, 176, 14, 3); b("#a97a4e", 300, 250, 144, 60); c.save(); c.translate(372, 236); c.scale(1.12, 1.12); if (!back) { ghost = true; c.globalAlpha = .86; c.setLineDash([9, 8]); } if (it) it[1](); c.restore(); ghost = false;
    if (sees) { c.save(); c.fillStyle = "#fffaf0"; c.beginPath(); c.arc(610, 168, 58, 0, 7); c.fill(); c.drawImage(smallFace({ id: who }), 556, 114, 108, 108); c.lineWidth = 3; c.strokeStyle = INK; c.beginPath(); c.arc(610, 168, 54, 0, 7); c.stroke(); c.restore(); b("#fffaf0", 494, 40, 226, 50, 16); p("#fffaf0", "M590 88L604 108L618 88"); c.fillStyle = "#fffaf0"; c.fillRect(590, 80, 28, 9); say(d.status === "open" ? "I only blinked." : back ? "I was going to ask." : "Nobody asked me.", 607, 73, 23); }
    if (d.status === "open") { for (const [x, y, a] of [[-20, 250, .035]]) { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = "#e0ae4d"; c.fillRect(0, 0, 800, 26); c.strokeStyle = INK; c.lineWidth = 2.4; c.strokeRect(0, 0, 800, 26); for (let i = 0; i < 2; i++) say("PLEASE DON’T TOUCH ANYTHING", 200 + i * 380, 19, 16); c.restore(); } }
    last = { key, pic }; return pic;
  };
  /* One of the things in the case book. It's only an outline if nobody found it. */
  const shelved = (one) => { const it = loot.find(([word]) => one.item.includes(word)), pic = el("canvas", { width: 176, height: 176, "aria-hidden": "true" }); c = pic.getContext("2d"); c.scale(1.100, 1.100); c.translate(80, 150); c.lineJoin = c.lineCap = "round"; c.fillStyle = "#0000002e"; c.beginPath(); c.ellipse(4, 0, 60, 7, 0, 0, 7); c.fill(); thick = 3; ghost = !one.solved; if (ghost) { c.globalAlpha = .8; c.setLineDash([9, 8]); } if (it) it[1](); ghost = false; return pic; };
  return { shelved, scene, clue, knows: (item) => loot.some(([word]) => item.includes(word)), keeps: (token) => left.some(([word]) => token.includes(word)) };
})();

/* ---- the page ---------------------------------------------------------------- */
let caseWho = "", caseOpen = 0;                      // whose face you've clicked on, and which of the old ones you're reading
/* Who you've ruled out. It's only a note to yourself, so it stays in the browser. */
function ruledOut(id, now) {
  const key = `slumber ruled out ${world.seed}`; let kept = {}; try { kept = JSON.parse(localStorage.getItem(key)) || {}; } catch { /* never mind */ }
  if (now) { kept = { id, who: now }; try { localStorage.setItem(key, JSON.stringify(kept)); } catch { /* never mind */ } } return kept.id === id && Array.isArray(kept.who) ? kept.who : [];
}
/* What people have told you. Once it's over, you can see who wasn't telling the truth. */
const toldYou = (c) => c.told.length ? [el("h3", { className: "gap" }, c.status === "open" ? "What you’ve been told" : "What you were told"), ...[...c.told].reverse().map(t => el("div", { className: "line withface" + (t.fib ? " fibbed" : "") }, el("div", { className: "whoin" }, smallFace(t)), el("div", {}, figures.has(t.id) ? link(t) : t.name, el("br"), el("i", {}, `“${t.said.join(" ")}”`), t.fib ? [el("br"), el("b", {}, "That wasn’t true.")] : null)))] : [];
function howYouKnew(c) {
  const h = c.how, names = (list) => list.map((p, i) => [i ? i === list.length - 1 ? " and " : ", " : "", figures.has(p.id) ? link(p) : p.name, p.asked ? "" : " (not asked)"]), step = (pic, ...words) => el("div", { className: "line withface clue" }, el("div", { className: "whoin" }, pic), el("div", {}, words));
  return [el("h3", { className: "gap" }, c.status === "solved" ? "How it fitted together" : "How you could have known"), h.clues.map(k => step(CASEBOOK.clue(k.clue), k.clue, el("br"), el("b", {}, `${k.means}.`))),
    h.saw.length ? step(smallFace(h.saw[0]), names(h.saw), " saw somebody hurrying along in the dark.", el("br"), el("b", {}, `${h.seen}.`)) : null,
    h.heard.length ? step(smallFace(h.heard[0]), names(h.heard), " heard the front door go, late on.", el("br"), el("b", {}, "Somebody from the same house.")) : null,
    el("p", { className: "gap" }, "Put the three together, and there’s only one grown-up in the village that it could have been.")];
}
/* Everything that's ever gone missing, on a shelf. */
function caseShelf(past, redraw) {
  if (!past.length) return null; const one = past.find(p => p.id === caseOpen), got = past.filter(p => p.solved).length;
  return el("section", {}, el("h2", { className: "gap" }, "The case book"), el("p", { className: "quiet" }, got === past.length ? "Everything you found is on the shelf." : got ? "What you found is on the shelf. There’s only an outline of anything that you didn’t." : "There’s only an outline of anything that you didn’t find, and so far that’s all of it."),
    el("div", { className: "caseshelf" }, past.map(p => { const b = el("button", { title: p.item, "aria-label": `${cap1(p.item)}, ${p.solved ? "solved" : "unsolved"}`, "aria-pressed": String(p.id === caseOpen), onclick: () => { caseOpen = caseOpen === p.id ? 0 : p.id; redraw(`[data-past="${p.id}"]`); } }, CASEBOOK.shelved(p)); b.dataset.past = p.id; return b; })),
    one ? el("div", { className: "verdict", role: "status" }, el("p", {}, el("b", {}, `The case of ${one.item}. `), `It went from ${one.place}, and that came to light on ${one.date}.`), el("p", {}, one.clues.join(" ")), el("p", {}, one.solved ? "Solved. It was " : "Unsolved. It was ", one.here ? link({ id: one.culprit_id, name: one.culprit }) : one.culprit, `. ${one.motive}`)) : null);
}
const sieve = { id: 0, height: "", coat: "", hobby: "" };
function drawCase(data, people, visit) {
  const c = data.case, redraw = (find) => { const at = content.scrollTop; drawCase(data, people, visit); content.scrollTop = at; const b = find && content.querySelector(find); if (b) b.focus({ preventScroll: true }); };
  const record = el("p", { className: "quiet" }, `Your record: ${data.solved} solved out of ${data.total}.`), shelf = caseShelf(data.past, redraw);
  if (!c) return fill(el("h2", {}, "Nothing is missing"), CASEBOOK.scene({ id: "", item: "the big jar of humbugs", kind: "shop", status: "solved" }), el("p", {}, "Everything is where it should be. It won't last."), strangerCard(visit));
  seenCase = Math.max(seenCase, c.id); badges();
  const title = el("h2", {}, `The case of ${c.item}`);
  if (c.status !== "open") return fill(title, CASEBOOK.scene(c), el("div", { className: "verdict" }, el("p", {}, `${c.status === "solved" ? "Solved." : "Unsolved."} It was ${c.culprit}. ${c.motive}`)), record,
    el("p", { className: "gap" }, "Something else will go missing before long."), howYouKnew(c), toldYou(c), strangerCard(visit), shelf);
  const adults = people.filter(p => p.adult), out = new Set([...ruledOut(c.id), ...c.accused]), spoken = new Map(c.told.map(t => [t.id, t.said])); if (sieve.id !== c.id) { Object.assign(sieve, { id: c.id, height: "", coat: "", hobby: "" }); caseWho = ""; }
  const sift = (what, name) => { const box = el("select", { "aria-label": `Suspects by ${what}`, "data-sift": what, onchange: () => { sieve[what] = box.value; box.blur(); redraw(`[data-sift="${what}"]`); $(`[data-sift="${what}"]`).blur(); } }, el("option", { value: "" }, name), [...new Set(adults.map(p => p[what]))].sort().map(v => el("option", { value: v, selected: v === sieve[what] }, cap1(v)))); return box; };
  const fits = adults.filter(p => ["height", "coat", "hobby"].every(what => !sieve[what] || p[what] === sieve[what])), left = fits.filter(p => !out.has(p.id)).length, who = fits.find(p => p.id === caseWho);
  const face = (p) => { const b = el("button", { className: out.has(p.id) ? "jarout" : "", title: p.name, "aria-label": `${p.name}${out.has(p.id) ? ", ruled out" : ""}${spoken.has(p.id) ? ", questioned" : ""}`, "aria-pressed": String(p.id === caseWho), onclick: () => { caseWho = caseWho === p.id ? "" : p.id; redraw(`[data-suspect="${p.id}"]`); } }, smallFace(p), el("span", {}, p.first), spoken.has(p.id) ? el("i", { className: "saidalready", "aria-hidden": "true" }, "“") : null); b.dataset.suspect = p.id; return b; };
  const ask = async (e) => { e.target.disabled = true; const said = (await post("ask", { id: who.id })).said; if (tab !== "case") return; if (!spoken.has(who.id)) c.told.push({ id: who.id, name: who.name, said, fib: false }); redraw(`[data-suspect="${who.id}"]`); };
  const card = el("div", { className: "jarsuspect casecard" }, who ? [el("p", {}, link(who), ` is ${who.height === "middling" ? "neither tall nor short" : who.height}, has a ${who.coat} coat, and goes in for ${who.hobby}.`), spoken.has(who.id) ? el("p", {}, el("i", {}, `“${spoken.get(who.id).join(" ")}”`)) : null,
    c.accused.includes(who.id) ? el("p", { className: "small" }, "You’ve accused them already, and it wasn’t.") : el("div", { className: "row" }, spoken.has(who.id) ? null : el("button", { className: "action", onclick: (e) => ask(e).catch(() => { e.target.disabled = false; }) }, `Question ${who.first}`), el("button", { className: "action plain", onclick: () => accuse(who, c).catch(() => {}) }, "Accuse"), el("button", { className: "action plain", onclick: () => { const was = ruledOut(c.id); ruledOut(c.id, out.has(who.id) ? was.filter(i => i !== who.id) : [...was, who.id]); redraw(`[data-suspect="${who.id}"]`); } }, out.has(who.id) ? "Put back" : "Rule out"))]
    : el("p", { className: "small" }, !fits.length ? "Nobody here is like that." : `Click on anybody to question them. It could be any of these ${left}.`));
  fill(title, visit && visit.here ? el("p", { className: "quiet" }, "There is a stranger at the pub as well. ", el("button", { className: "link", onclick: () => $(".stranger").scrollIntoView({ block: "start" }) }, "What has been seen")) : null, CASEBOOK.scene(c), el("p", {}, `Taken from ${c.place} at about ${c.taken}. ${c.finder} noticed, ${c.found}.`),
    el("h3", {}, "Clues"), c.clues.map(x => el("div", { className: "line withface clue" }, el("div", { className: "whoin" }, CASEBOOK.clue(x)), el("div", {}, x))),
    el("p", { className: "quiet" }, `${c.guesses} guess${c.guesses > 1 ? "es" : ""} and ${c.days_left} day${c.days_left === 1 ? "" : "s"} left. Hobbies, coats and heights matter. Somebody saw something, and somebody is fibbing.`),
    owedHint(c), el("h3", {}, "Suspects"), el("div", { className: "sifting" }, sift("height", "Any height"), sift("coat", "Any coat"), sift("hobby", "Any hobby")), card, el("div", { className: "jarfaces suspects", role: "group", "aria-label": "Suspects" }, fits.map(face)), toldYou(c), record, strangerCard(visit), shelf);
}

async function accuse(p, c) {
  if (!confirm(`Accuse ${p.name} of taking ${c.item}?`)) return;
  const { right } = await post("accuse", { id: p.id }); caseWho = "";
  await render(); content.scrollTop = 0;
  if (!right) content.prepend(el("div", { className: "verdict" }, `It wasn't ${p.name}, who is now telling everybody about you.`));
}
