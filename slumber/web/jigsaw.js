/* The jigsaw on the corner table in the pub. The picture is your own village, painted for the purpose. */
"use strict";

const JIG = { w: 372, h: 500, x: 36, y: 12, bit: 50 };         // the table, where the picture goes on it, and the size of a piece
const SCENES = {      // where to stand, what time of year it is, and what is going on
  christmas: ["green", { season: "winter", month: 12, snow: 12 }], fete: ["green", { season: "summer", month: 7, decor: ["fete"] }], church: ["church", { season: "spring", month: 4 }], bridge: ["bridge", { season: "autumn", month: 10 }],
  snow: ["church", { season: "winter", month: 1, snow: 14, frozen: true }], pub: ["pub", { season: "summer", month: 6 }], pond: ["pond", { season: "spring", month: 5 }], farm: ["farm", { season: "summer", month: 8 }],
  mayday: ["green", { season: "spring", month: 5, decor: ["mayday"] }], wood: ["wood", { season: "autumn", month: 11 }],
};
let jigPicture = { key: "" }, jigLoose = { key: "", at: new Map() };

/* Paint the whole village again, as it is on the lid, and cut out a piece of it. */
function jigsawPicture(scene, d) {
  const key = `${world.names.village} ${scene}`; if (jigPicture.key === key) return jigPicture.sheet;
  const [where, look] = SCENES[scene], p = new Painter(world), W = d.across * JIG.bit * 2, H = d.down * JIG.bit * 2;
  p.refresh({ ...state, snow: 0, frozen: false, decor: [], built: [], ...look });
  const at = world.places[where], wide = 22 * CELL, tall = wide * H / W, cx = (at.x + (at.outdoors ? 0 : at.w / 2)) * CELL, cy = (at.y + (at.outdoors ? 0 : at.h / 2)) * CELL;
  const x = Math.max(0, Math.min(p.w * CELL - wide, cx - wide / 2)), y = Math.max(0, Math.min(p.h * CELL - tall, cy - tall / 2)), sheet = el("canvas", { width: W, height: H }), c = sheet.getContext("2d");
  c.imageSmoothingQuality = "high"; c.drawImage(p.sheet, x * SHARP, y * SHARP, wide * SHARP, tall * SHARP, 0, 0, W, H); p.sheet.width = p.sheet.height = 0;
  jigPicture = { key, sheet }; return sheet;
}
/* The outline of one piece, with its corner at 0, 0. Neighbours agree about which of them has the knob. */
function jigOutline(c, n, d, s) {
  const col = n % d.across, row = Math.floor(n / d.across), knob = (x, y, way) => scatter(x + d.number * 7, y + 3, way) > .5 ? 1 : -1;
  const sides = [row ? -knob(col, row - 1, 1) : 0, col < d.across - 1 ? knob(col, row, 2) : 0, row < d.down - 1 ? knob(col, row, 1) : 0, col ? -knob(col - 1, row, 2) : 0];
  c.beginPath(); c.moveTo(0, 0);
  sides.forEach((out, i) => {
    const [ox, oy, ux, uy] = [[0, 0, 1, 0], [s, 0, 0, 1], [s, s, -1, 0], [0, s, 0, -1]][i], at = (a, b) => [ox + ux * a * s + uy * b * s * out, oy + uy * a * s - ux * b * s * out];
    if (out) { c.lineTo(...at(.38, 0)); c.bezierCurveTo(...at(.43, .06), ...at(.31, .1), ...at(.33, .17)); c.bezierCurveTo(...at(.36, .27), ...at(.64, .27), ...at(.67, .17)); c.bezierCurveTo(...at(.69, .1), ...at(.57, .06), ...at(.62, 0)); }
    c.lineTo(...at(1, 0));
  });
  c.closePath();
}
const jigHome = (n, d) => [JIG.x + n % d.across * JIG.bit, JIG.y + Math.floor(n / d.across) * JIG.bit];

async function drawJigsaw(said = "") {
  const d = await get("jigsaw"), entering = tab !== "jigsaw"; if (!entering && jigLoose.held !== undefined && jigLoose.held !== null) return; tab = "jigsaw"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "The jigsaw in the pub");
  if (!d.on) return fill(back, title, el("p", {}, "Somebody is looking for the box."));
  const sheet = jigsawPicture(d.scene, d), key = `${world.names.village} ${d.number}`; if (jigLoose.key !== key) jigLoose = { key, at: new Map(), held: null };
  const trayTop = JIG.y + d.down * JIG.bit + 16;
  for (const n of d.loose) if (!jigLoose.at.has(n)) jigLoose.at.set(n, [10 + scatter(n, d.number, 5) * (JIG.w - JIG.bit - 20), trayTop + 6 + scatter(n, d.number, 6) * (JIG.h - trayTop - JIG.bit - 14)]);
  const tall = d.loose.length ? JIG.h : trayTop - 4, pic = el("canvas", { width: JIG.w * 2, height: tall * 2, className: "bench jigsaw", tabIndex: d.loose.length ? 0 : -1, role: "application", "aria-label": `A jigsaw of ${d.title}, with ${d.done.length} of ${d.across * d.down} pieces in. Press N to pick up a piece, the arrow keys to move it, and Enter to let go.` }), c = pic.getContext("2d"), says = el("p", { className: "answer", role: "status", hidden: !said }, said);
  const say = (text) => { says.textContent = text; says.hidden = !text; };
  const done = new Set(d.done), order = [...jigLoose.at.keys()].filter(n => d.loose.includes(n)); let grip = [0, 0], glow = null;
  const piece = (n, x, y, lifted) => {
    const s = JIG.bit; c.save(); c.translate(x, y); jigOutline(c, n, d, s);
    if (!done.has(n)) { c.save(); c.shadowColor = "#0008"; c.shadowBlur = lifted ? 14 : 4; c.shadowOffsetY = lifted ? 8 : 2; c.fillStyle = "#cdbb95"; c.fill(); c.restore(); }
    c.save(); c.clip(); c.drawImage(sheet, -(n % d.across) * s, -Math.floor(n / d.across) * s, d.across * s, d.down * s); c.restore();
    c.lineWidth = .9; c.strokeStyle = done.has(n) ? "#26221c66" : "#26221cbb"; c.stroke(); if (glow === n) { c.fillStyle = "#fff6"; c.fill(); } c.restore();
  };
  const paint = () => {
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#7b5738"; c.fillRect(0, 0, JIG.w, JIG.h); c.strokeStyle = "#67472c"; c.lineWidth = 1.4;
    for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(0, i * 62 + 8); c.bezierCurveTo(120, i * 62 + 8 + scatter(i, 1) * 9, 250, i * 62 - 3 + scatter(i, 2) * 9, JIG.w, i * 62 + 6); c.stroke(); }
    c.strokeStyle = "#5b3e2655"; c.lineWidth = 4; c.beginPath(); c.arc(338, 474, 22, 0, 7); c.stroke();                                                // somebody did not use a mat
    c.fillStyle = "#00000026"; c.fillRect(JIG.x, JIG.y, d.across * JIG.bit, d.down * JIG.bit);
    for (const n of d.done) piece(n, ...jigHome(n, d)); for (const n of order) if (n !== jigLoose.held) piece(n, ...jigLoose.at.get(n)); if (jigLoose.held !== null) piece(jigLoose.held, ...jigLoose.at.get(jigLoose.held), true);
  };
  const where = (e) => { const b = pic.getBoundingClientRect(), k = JIG.w / b.width; return [(e.clientX - b.left) * k, (e.clientY - b.top) * k]; };
  const over = ([x, y]) => order.findLast(n => { const [a, b] = jigLoose.at.get(n); return x > a - 3 && x < a + JIG.bit + 3 && y > b - 3 && y < b + JIG.bit + 3; });
  pic.onpointerdown = (e) => { const p = where(e), n = over(p); if (n === undefined) return; e.preventDefault(); pic.setPointerCapture(e.pointerId); const at = jigLoose.at.get(n); grip = [p[0] - at[0], p[1] - at[1]]; jigLoose.held = n; order.splice(order.indexOf(n), 1); order.push(n); jigLoose.at.delete(n); jigLoose.at.set(n, at); paint(); };
  pic.onpointermove = (e) => { const p = where(e); if (jigLoose.held === null) { pic.style.cursor = over(p) === undefined ? "" : "grab"; return; } pic.style.cursor = "grabbing"; jigLoose.at.set(jigLoose.held, [Math.max(-8, Math.min(JIG.w - JIG.bit + 8, p[0] - grip[0])), Math.max(-8, Math.min(JIG.h - JIG.bit + 8, p[1] - grip[1]))]); paint(); };
  const letGo = async () => {
    const n = jigLoose.held; if (n === null) return; jigLoose.held = null; const [x, y] = jigLoose.at.get(n), [hx, hy] = jigHome(n, d);
    if (Math.hypot(x - hx, y - hy) > 13) return paint();
    order.splice(order.indexOf(n), 1); done.add(n); d.done.push(n); glow = n; paint(); sound.snap(); setTimeout(() => { glow = null; if (pic.isConnected) paint(); }, 160);
    const got = await post("jigsaw", { do: "place", n }).catch(() => ({ said: "The table was knocked. Try that one again." })); jigLoose.at.delete(n); if (tab === "jigsaw" && (!order.length || !got.ok)) await drawJigsaw(got.said || "");
  };
  pic.onpointerup = () => letGo().catch(() => {});
  // The same with the keyboard. N picks up the next piece, the arrows move it (further with Shift), and Enter lets go.
  pic.onkeydown = (e) => {
    const h = jigLoose, way = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (e.ctrlKey || e.metaKey || e.altKey) return;
    const where = () => { const [x, y] = h.at.get(h.held); return `over column ${Math.floor((x - JIG.x) / JIG.bit + 1.5)}, row ${Math.floor((y - JIG.y) / JIG.bit + 1.5)}`; };
    if (/^n$/i.test(e.key) && order.length) { e.preventDefault(); const n = order.shift(); order.push(n); h.held = n; const at = h.at.get(n); h.at.delete(n); h.at.set(n, at); say("You have picked up a piece. Move it with the arrow keys, and press Enter to let go, or N for a different one."); paint(); }
    else if (way && h.held !== null) { e.preventDefault(); const [x, y] = h.at.get(h.held), far = e.shiftKey ? JIG.bit : 10; h.at.set(h.held, [Math.max(-8, Math.min(JIG.w - JIG.bit + 8, x + way[0] * far)), Math.max(-8, Math.min(JIG.h - JIG.bit + 8, y + way[1] * far))]); paint(); }
    else if ((e.key === "Enter" || e.key === " ") && h.held !== null) { e.preventDefault(); const n = h.held, spot = where(); letGo().catch(() => {}); say(done.has(n) ? "It fits." : `It does not go there, ${spot}.`); }
    else if (e.key === "Escape" && h.held !== null) { h.held = null; say(""); paint(); }
  };
  pic.onblur = () => { if (jigLoose.held !== null) { jigLoose.held = null; paint(); } };
  pic.onpointercancel = () => { jigLoose.held = null; paint(); }; pic.onlostpointercapture = () => { if (jigLoose.held !== null) { jigLoose.held = null; paint(); } };
  const act = async (body) => { const got = await post("jigsaw", body).catch(() => ({ said: "The table was knocked. Try again." })); if (got.ok) sound.snap(); if (tab === "jigsaw") await drawJigsaw(got.said); };
  const names = (list) => list.flatMap((o, i) => [i ? i === list.length - 1 ? " and " : ", " : "", o.id === "you" ? "you" : link(o)]);
  fill(back, title, el("p", {}, d.stage === "finished" ? `${d.title}. It is finished, and will be left out for a day to be admired.` : d.stage === "missing" ? "It is finished, but for one piece. Somebody has it, and is waiting to be the one who puts it in." : `The lid says ${d.title}, 1,000 pieces. There are thirty. Drag one to where it goes. Anybody in the pub may put one in too.`),
    pic, says, d.stage === "going" ? el("button", { className: "action", onclick: () => act({ do: "help" }) }, "Ask for help with one") : null,
    d.stage === "missing" ? el("div", {}, el("h3", { className: "gap" }, "Who has it?"), el("p", {}, `${d.clue} These four were standing nearest. Look at each of them, and then ask one.`), d.suspects.map(o => el("div", { className: "line withface" }, facesIn({ who: [o.id] }), el("div", {}, link(o), o.asked ? ". Not guilty." : [". ", el("button", { className: "link", onclick: () => act({ do: "ask", who: o.id }) }, "Turn out your pockets")])))) : null,
    d.here.length && d.stage === "going" ? el("p", { className: "quiet gap" }, "Leaning over your shoulder: ", names(d.here), ".") : null,
    d.helpers.length ? el("h3", { className: "gap" }, "Who has done what") : null, d.helpers.map(o => el("div", { className: "line" }, o.id === "you" ? el("b", {}, "You") : link(o), `, ${o.n} piece${o.n === 1 ? "" : "s"}`)));
  paint();
}
