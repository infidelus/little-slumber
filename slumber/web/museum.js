/* The village museum: one glass cabinet, and everything in it. */
"use strict";

/* Each of these is drawn standing on 0, 0, and about 40 wide. */
const EXHIBITS = (() => {
  const oval = (c, x, y, w, h, fill, turn = 0) => { c.fillStyle = fill; c.beginPath(); c.ellipse(x, y, w, h, turn, 0, 7); c.fill(); c.stroke(); };
  const shape = (c, fill, ...points) => { c.fillStyle = fill; c.beginPath(); points.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fill(); c.stroke(); };
  const box = (c, x, y, w, h, fill, r = 1) => { c.fillStyle = fill; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); c.stroke(); };
  const line = (c, ...points) => { c.beginPath(); points.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.stroke(); };
  const arc = (c, x, y, r, a, b) => { c.beginPath(); c.arc(x, y, r, a, b); c.stroke(); };
  const dots = (c, colour, r, ...points) => { c.fillStyle = colour; for (const [x, y] of points) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } };
  return {
    stone(c) { shape(c, "#9b9a92", [-15, 0], [-17, -9], [-8, -19], [6, -20], [16, -11], [14, 0]); line(c, [-6, -12], [2, -15]); },
    card(c) { shape(c, "#f7f3e6", [-13, 0], [-10, -17], [14, -17], [11, 0]); line(c, [-6, -11], [8, -11]); line(c, [-7, -6], [3, -6]); },
    lid(c) { oval(c, 0, -14, 16, 14, "#5f6b66"); oval(c, 0, -14, 11, 9, "#74817b"); box(c, -5, -17, 10, 5, "#4a5450", 2); },
    sausage(c) { c.lineWidth = 11; c.strokeStyle = INK; c.beginPath(); c.arc(0, -22, 17, .5, 2.64); c.stroke(); c.lineWidth = 8.5; c.strokeStyle = "#a8573a"; c.stroke(); c.lineWidth = 1.4; c.strokeStyle = "#e0a183"; arc(c, 0, -23, 17, 1.2, 1.9); },
    bun(c) { oval(c, 0, -8, 17, 8, "#c98f4d"); c.fillStyle = "#fdf6f3"; c.beginPath(); c.ellipse(0, -11, 14, 7, 0, Math.PI, 0); c.quadraticCurveTo(9, -5, 5, -9); c.quadraticCurveTo(0, -3, -5, -9); c.quadraticCurveTo(-10, -5, -14, -11); c.fill(); c.stroke(); oval(c, 0, -19, 3, 3, "#c23b34"); },
    boot(c) { shape(c, "#4d7a45", [-10, -30], [3, -30], [3, -12], [16, -8], [17, 0], [-10, 0]); line(c, [-10, -25], [3, -25]); c.fillStyle = "#7fa9b5aa"; c.beginPath(); c.ellipse(4, 1, 20, 3, 0, 0, 7); c.fill(); },
    marrow(c) { oval(c, 0, -9, 21, 9, "#6f8f3f"); for (const y of [-13, -9, -5]) line(c, [-16, y], [16, y]); shape(c, "#8a7a45", [20, -11], [26, -14], [26, -9], [21, -7]); },
    feather(c) { c.save(); c.translate(0, -2); c.rotate(.5); oval(c, 0, -19, 5.5, 17, "#fbfaf5"); line(c, [0, 2], [0, -34]); for (const y of [-26, -18, -10]) { line(c, [0, y], [-4, y - 5]); line(c, [0, y], [4, y - 5]); } c.restore(); },
    scone(c) { box(c, -13, -15, 26, 15, "#4b3a2c", 4); oval(c, 0, -15, 13, 5, "#2f261f"); c.strokeStyle = "#8a8a8a88"; for (const x of [-5, 4]) { c.beginPath(); c.moveTo(x, -23); c.quadraticCurveTo(x + 5, -28, x, -33); c.stroke(); } },
    hat(c) { oval(c, 0, -4, 20, 4.5, "#3a4a63"); box(c, -11, -20, 22, 16, "#3a4a63", 5); box(c, -11, -10, 22, 4, "#c9a24a", 0); },
    envelope(c) { box(c, -17, -23, 34, 22, "#efe5cc"); line(c, [-17, -23], [0, -10], [17, -23]); box(c, 9, -8, 6, 5, "#b8412f", 0); },
    dart(c) { c.save(); c.translate(-14, -5); c.rotate(-.35); line(c, [-4, 0], [10, 0]); box(c, 8, -2.5, 14, 5, "#c9a24a", 2); line(c, [22, 0], [27, 0]); shape(c, "#b8412f", [26, 0], [33, -6], [37, -5], [32, 0], [37, 5], [33, 6]); c.restore(); },
    parcel(c) { box(c, -16, -22, 32, 22, "#b98d5a"); line(c, [0, -22], [0, 0]); line(c, [-16, -11], [16, -11]); oval(c, -4, -25, 4, 2.6, "#e9dcc0", .4); oval(c, 4, -25, 4, 2.6, "#e9dcc0", -.4); },
    penny(c) { oval(c, 0, -13, 13, 13, "#a8683c"); arc(c, 0, -13, 10, 0, 7); oval(c, 0, -15, 3, 4, "#8f5530"); line(c, [-5, -6], [5, -6]); },
    bell(c) { box(c, -3, -5, 6, 5, "#555"); c.fillStyle = "#c5cdd0"; c.beginPath(); c.arc(0, -6, 14, Math.PI, 0); c.closePath(); c.fill(); c.stroke(); line(c, [12, -9], [20, -13]); oval(c, 21, -14, 2.5, 2.5, "#333"); arc(c, 0, -6, 9, 3.5, 4.4); },
    biscuit(c) { oval(c, 0, -13, 13, 13, "#d8a75f"); dots(c, "#8a5a2c", 1.5, [-5, -18], [5, -17], [0, -12], [-6, -8], [6, -8]); },
    bee(c) { oval(c, -3, -17, 5, 8, "#fff9", -.5); oval(c, 4, -17, 5, 8, "#fff9", .5); oval(c, 0, -7, 13, 7, "#e8b93c"); c.lineWidth = 4; line(c, [-4, -12.5], [-4, -1.5]); line(c, [4, -12.5], [4, -1.5]); c.lineWidth = 1.3; dots(c, INK, 1.3, [10, -8]); },
    teapot(c) { shape(c, "#5f86a0", [12, -14], [24, -23], [26, -20], [14, -6]); arc(c, -15, -12, 6, 1.2, 5); oval(c, 0, -11, 15, 11, "#5f86a0"); oval(c, 0, -21, 7, 2.5, "#4c7089"); oval(c, 0, -25, 2.4, 2.4, "#4c7089"); c.strokeStyle = "#f2e6c6"; line(c, [-6, -19], [-2, -12], [-6, -8], [0, -2]); },
    pencil(c) { c.save(); c.translate(-18, -4); c.rotate(-.12); box(c, 6, -3, 26, 6, "#d9a63a", 0); shape(c, "#efd9b0", [6, -3], [-2, 0], [6, 3]); box(c, 32, -3, 5, 6, "#c47f7f", 2); dots(c, INK, 1, [24, -1], [28, 1], [30, -2]); c.restore(); },
    loaf(c) { box(c, -17, -15, 34, 15, "#b9803f", 4); c.fillStyle = "#c98f4d"; c.beginPath(); c.ellipse(0, -14, 18, 9, 0, Math.PI, 0); c.closePath(); c.fill(); c.stroke(); for (const x of [-8, 0, 8]) line(c, [x - 2, -20], [x + 2, -15]); },
    scarf(c) { box(c, -17, -9, 34, 9, "#b8412f", 4); box(c, -14, -16, 28, 8, "#c9543f", 4); shape(c, "#b8412f", [6, -9], [16, -9], [19, 3], [9, 3]); for (const x of [10, 13, 16]) line(c, [x, 3], [x + 1, 7]); c.strokeStyle = "#f7f3e6"; for (const x of [-8, 0, 8]) line(c, [x, -15], [x, -9]); },
    kite(c) { shape(c, "#3d6690", [0, -36], [12, -23], [0, -5], [-12, -23]); line(c, [0, -36], [0, -5]); line(c, [-12, -23], [12, -23]); c.beginPath(); c.moveTo(0, -5); c.bezierCurveTo(10, 3, -14, 2, 14, -1); c.stroke(); },
    crumpet(c) { oval(c, 0, -5, 16, 5, "#b9803f"); oval(c, 0, -8, 16, 5.5, "#e3b574"); dots(c, "#a87440", 1.2, [-8, -8], [-3, -10], [2, -7], [7, -9], [-1, -5], [11, -7]); c.fillStyle = "#f3d65e"; c.beginPath(); c.ellipse(-4, 0, 12, 2, 0, 0, 7); c.fill(); },
    conker(c) { oval(c, 0, -10, 12, 10, "#6e3618"); oval(c, 0, -17, 6, 3, "#cdb28a"); c.strokeStyle = "#d59a6e"; arc(c, 0, -10, 8, 3.4, 4.2); },
    mushroom(c) { box(c, -4, -16, 8, 16, "#f1e8d6", 3); c.fillStyle = "#c4453a"; c.beginPath(); c.ellipse(0, -15, 15, 13, 0, Math.PI, 0); c.closePath(); c.fill(); c.stroke(); dots(c, "#fff", 2.2, [-7, -20], [1, -24], [8, -19]); },
    cone(c) { shape(c, "#d9a55f", [-9, -20], [9, -20], [0, 0]); line(c, [-5, -20], [3, -7]); line(c, [5, -20], [-3, -7]); c.fillStyle = "#f7e9e2"; c.beginPath(); c.ellipse(13, 0, 9, 3, 0, 0, 7); c.fill(); c.stroke(); },
    book(c) { box(c, -14, -25, 27, 25, "#79446b"); box(c, -14, -25, 5, 25, "#5f3454"); box(c, -4, -20, 13, 7, "#f2e6c6"); line(c, [-1, -16.5], [6, -16.5]); },
    egg(c) { c.fillStyle = "#f3e2c8"; c.beginPath(); c.ellipse(0, -12, 10, 13, 0, 0, 7); c.fill(); c.stroke(); line(c, [-9, -14], [-4, -10], [0, -15], [4, -10], [9, -14]); },
    plaster(c) { c.save(); c.translate(0, -10); c.rotate(-.25); box(c, -18, -5, 36, 10, "#e3b48f", 5); box(c, -6, -5, 12, 10, "#f1d5bd", 0); dots(c, "#a87b58", .9, [-12, -1], [-12, 2], [12, -1], [12, 2]); c.restore(); },
    telescope(c) { line(c, [0, -14], [-9, 0]); line(c, [0, -14], [9, 0]); line(c, [0, -14], [0, 0]); c.save(); c.translate(0, -17); c.rotate(-.45); box(c, -17, -4, 20, 8, "#b98d3a"); box(c, 3, -5.5, 16, 11, "#c9a24a"); c.restore(); },
    sandwich(c) { shape(c, "#f1e0bb", [-15, 0], [15, 0], [13, -20], [8, -17], [6, -13], [2, -12], [0, -7], [-6, -7]); shape(c, "#8fb255", [-15, -1], [15, -1], [15, -5], [-11, -5]); line(c, [-15, 0], [15, 0]); },
    tin(c) { box(c, -19, -20, 38, 20, "#a63b32", 3); box(c, -21, -26, 42, 8, "#b8493d", 3); box(c, -12, -16, 24, 12, "#ead9a8", 1); line(c, [-12, -7], [12, -7]); box(c, -9, -13, 7, 5, "#2f5d56", 1); dots(c, INK, 1.4, [-8, -7], [-3, -7]); shape(c, "#8a5a2c", [2, -8], [1, -12], [7, -12], [9, -14], [9, -11], [7, -10], [7, -8]); line(c, [-2, -10], [2, -11]); },
    carrot(c) { c.save(); c.translate(-14, -6); c.rotate(-.1); shape(c, "#e07b2e", [0, -5], [30, 1], [0, 6]); line(c, [6, -3], [8, 0]); line(c, [13, 3], [15, 0]); for (const y of [-6, 0, 5]) { c.strokeStyle = "#4d7a45"; c.lineWidth = 2; line(c, [0, 0], [-9, y]); } c.restore(); },
  };
})();
const GLASS = { w: 372, across: 4, row: 84, top: 26 };
let museumLook = null;                    // whichever card you are reading

async function drawMuseum(said = "") {
  const d = await get("museum"), entering = tab !== "museum"; tab = "museum"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "The village museum");
  if (!d.curator) return fill(back, title, el("p", {}, "It is shut. Somebody has the key."));
  const things = d.shelf, now = things.find(e => e.id === museumLook) || things[things.length - 1]; museumLook = now.id;
  const rows = Math.ceil(d.spaces / GLASS.across), tall = GLASS.top + rows * GLASS.row + 12, pic = el("canvas", { width: GLASS.w * 2, height: tall * 2, className: "bench museum", role: "img", "aria-label": `A glass cabinet with ${things.length} things in it, listed below` }), c = pic.getContext("2d"), wide = (GLASS.w - 24) / GLASS.across;
  const spot = (i) => [12 + wide * (i % GLASS.across + .5), GLASS.top + Math.floor(i / GLASS.across) * GLASS.row + 58];
  c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = c.lineCap = "round"; c.fillStyle = "#6b4a2f"; c.fillRect(0, 0, GLASS.w, tall); c.fillStyle = "#33483f"; c.fillRect(10, 18, GLASS.w - 20, tall - 28);
  c.fillStyle = "#e9d9ab"; c.font = "13px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("PLEASE DO NOT LEAN ON THE HISTORY", GLASS.w / 2, 13);
  for (let r = 0; r < rows; r++) { const y = GLASS.top + r * GLASS.row + 58; c.fillStyle = "#8a6340"; c.fillRect(10, y, GLASS.w - 20, 7); c.fillStyle = "#0003"; c.fillRect(10, y + 7, GLASS.w - 20, 4); }
  things.forEach((e, i) => {
    const [x, y] = spot(i);
    if (e.id === now.id) { const g = c.createRadialGradient(x, y - 20, 4, x, y - 20, 46); g.addColorStop(0, "#fff2c066"); g.addColorStop(1, "#fff2c000"); c.fillStyle = g; c.fillRect(x - 46, y - 58, 92, 58); }
    c.save(); c.translate(x, y); c.scale(1.12, 1.12); c.strokeStyle = INK; c.lineWidth = 1.3; (EXHIBITS[e.drawing] || EXHIBITS.card)(c); c.restore();
    c.fillStyle = "#f7f3e6"; c.fillRect(x - 13, y + 1.5, 26, 9); c.strokeStyle = "#0004"; c.lineWidth = .6; c.strokeRect(x - 13, y + 1.5, 26, 9); c.strokeStyle = "#33302c99"; c.lineWidth = .8; c.beginPath(); c.moveTo(x - 9, y + 4.6); c.lineTo(x + 9, y + 4.6); c.moveTo(x - 9, y + 7.4); c.lineTo(x + 4, y + 7.4); c.stroke();
    if (e.kept) { c.fillStyle = "#e8c14e"; c.beginPath(); for (let k = 0; k < 10; k++) { const a = k * Math.PI / 5 - Math.PI / 2, s = k % 2 ? 2.4 : 5.6; c.lineTo(x + 30 + Math.cos(a) * s, y - 6 + Math.sin(a) * s); } c.fill(); }
  });
  c.fillStyle = "#ffffff12"; c.beginPath(); c.moveTo(60, 18); c.lineTo(120, 18); c.lineTo(30, tall - 10); c.lineTo(10, tall - 10); c.lineTo(10, 130); c.fill(); c.beginPath(); c.moveTo(250, 18); c.lineTo(272, 18); c.lineTo(170, tall - 10); c.lineTo(148, tall - 10); c.fill();
  const look = (id) => { museumLook = id; drawMuseum().catch(() => {}); };
  const find = (e) => { const b = pic.getBoundingClientRect(), k = GLASS.w / b.width, x = (e.clientX - b.left) * k, y = (e.clientY - b.top) * k; return things.find((_, i) => { const [a, f] = spot(i); return Math.abs(x - a) < wide / 2 && y > f - 58 && y < f + 14; }); };
  pic.onclick = (e) => { const t = find(e); if (t) look(t.id); }; pic.onpointermove = (e) => { const t = find(e); pic.style.cursor = t ? "pointer" : ""; pic.title = t ? t.name : ""; };
  const act = async (what) => { const got = await post("museum", { do: what, id: now.id }).catch(() => ({ said: "The curator is at lunch." })); if (tab === "museum") await drawMuseum(got.said); };
  fill(back, title, el("p", {}, "One cabinet, at the back of the hall. The curator is ", link(d.curator), ", who writes down whatever people say happened."), state.treasure.on ? el("div", { className: "row" }, el("button", { className: "action plain", onclick: () => drawTreasure() }, "Look at the torn map")) : null, pic,
    el("article", { className: "letter-paper card" }, el("p", {}, el("b", {}, `${now.name}.`)), el("p", {}, now.label), el("p", { className: "diary-date" }, `Taken in on ${now.since}.`)),
    now.truth ? el("p", { className: "quiet" }, `What really happened: ${now.truth}`) : now.legend ? el("p", { className: "quiet" }, `It used to say: ${now.legend}`) : null,
    el("div", { className: "row" }, now.truth ? el("button", { className: "action", onclick: () => act("correct") }, "Point out the mistake") : null, el("button", { className: "action plain", onclick: () => act("keep") }, now.kept ? "Let it go" : "Ask them to keep it")),
    said ? el("p", { className: "answer", role: "status" }, said) : null,
    el("p", { className: "quiet" }, `There is room for ${d.spaces}. When it is full, the oldest thing goes back to whoever will have it, unless it has a gold star.`),
    el("h3", { className: "gap" }, "Everything in it"), [...things].reverse().map(e => el("div", { className: "line" }, el("button", { className: "link", onclick: () => look(e.id) }, e.name), e.kept ? ", with a gold star" : "")),
    d.comments.length ? el("h3", { className: "gap" }, "In the visitors' book") : null, d.comments.map(o => el("div", { className: "line" }, `\u201c${o.text}\u201d `, link(o))));
}
