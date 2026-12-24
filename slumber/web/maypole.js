/* May Day: eight ribbons, eight dancers, and an old photograph of how it ought to look. */
"use strict";

const MAYPOLE = { beat: .21, rows: 20, tune: "d G2 A B2 G A2 B C3 B2 G A2 A d3  d G2 A B2 G A2 C B2 A G2 G G3  D-2 D- C2 B A2 C B3 D-2 D- C2 B A2 G A3  d G2 A B2 G A2 C B2 A G2 G G3" };      // our own
let ribbonsHeld = { key: "", order: [], first: null };

/* The woven part of the pole. Only the front half can be seen, which is four squares. */
function plaitOn(c, x, y, w, high, grid, rows, colours, turn = 0) {
  c.save(); c.beginPath(); c.rect(x - w / 2, y, w, high * rows); c.clip(); const whole = Math.floor(turn), part = turn - whole, edge = (k) => x - Math.cos(Math.max(0, Math.min(1, k / 4)) * Math.PI) * w / 2;
  for (let r = 0; r < Math.ceil(rows); r++) for (let k = 0; k < 5; k++) {
    const col = (k + whole) % 8, a = edge(k - part), b = edge(k + 1 - part); if (b - a < .1) continue; c.fillStyle = colours[grid[r % 8][col]]; c.fillRect(a, y + r * high, b - a + .3, high + .3);
    c.strokeStyle = "#2b20181f"; c.lineWidth = 1; c.beginPath(); (r + col) % 2 ? (c.moveTo(b, y + r * high), c.lineTo(a, y + r * high + high)) : (c.moveTo(a, y + r * high), c.lineTo(b, y + r * high + high)); c.stroke(); c.strokeStyle = "#2b201866"; c.lineWidth = .7; c.strokeRect(a, y + r * high, b - a, high);
  }
  const round = c.createLinearGradient(x - w / 2, 0, x + w / 2, 0); round.addColorStop(0, "#1a120a55"); round.addColorStop(.35, "#fff0"); round.addColorStop(.6, "#fff0"); round.addColorStop(1, "#1a120a77"); c.fillStyle = round; c.fillRect(x - w / 2, y, w, high * rows); c.restore();
}

function maypoleSpot() { const g = world.places.green; return [g.x * CELL - 12, g.y * CELL + 34]; }

async function drawMaypole(said = "") {
  const d = await get("maypole"), entering = tab !== "maypole"; if (!entering && content.querySelector(".maypole[data-busy]")) return; tab = "maypole"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: () => openTab("news") }, "Back"), title = el("h2", { className: "gap" }, "The maypole");
  const history = d.past.length ? [el("h3", { className: "gap" }, "Former years"), d.past.map(p => el("div", { className: "line" }, `${p.year}: ${p.best === null ? "nobody was in charge of the ribbons" : p.best === 100 ? "exactly right" : `${p.best} squares in every hundred were right`}.`))] : null;
  if (!d.on) return fill(back, title, el("p", {}, "On the first of May there is dancing on the green, with ribbons. It is not as easy as it looks, and it does not look easy."), history);
  const key = `${world.names.village} ${state.date}`, latest = d.goes[d.goes.length - 1]; if (ribbonsHeld.key !== key) ribbonsHeld = { key, order: latest ? [...latest.ribbons] : [...d.box], first: null };
  const W = 372, H = 330, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench maypole", role: "img", "aria-label": "A maypole with eight dancers round it, and beside it an old photograph of the pattern that it ought to have" }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status" }, said || (latest ? latest.said : d.open ? "Say who is to hold what, and then ask the band to begin." : d.over ? "The band has gone home." : "The band comes at nine o'clock.")), perfect = latest && latest.alike === 100, may = d.open && d.left > 0 && !perfect; let turning = null, shown = latest;
  const row = el("div", { className: "ribbons", role: "group", "aria-label": "The ribbons, in order, going round" });
  const lay = () => row.replaceChildren(...ribbonsHeld.order.map((colour, i) => {
    const who = d.dancers[i], b = el("button", { "aria-pressed": ribbonsHeld.first === i, "aria-label": `Ribbon ${i + 1}: ${colour}${who ? `, held by ${who.first}` : ""}, going ${i % 2 ? "anticlockwise" : "clockwise"}`, title: who ? who.name : "", disabled: !may, onclick: () => { if (turning) return; const h = ribbonsHeld; if (h.first === null) h.first = i; else { [h.order[h.first], h.order[i]] = [h.order[i], h.order[h.first]]; h.first = null; } lay(); row.children[i].focus({ preventScroll: true }); } }, el("span", {}, i % 2 ? "\u21ba" : "\u21bb"));
    b.style.background = d.colours[colour]; return b;
  }));
  const start = async () => {
    const got = await post("maypole", { ribbons: ribbonsHeld.order }).catch(() => ({ ok: false, said: "Somebody has stood on a ribbon. Try again." })); if (!got.ok) { says.textContent = got.said; go.disabled = false; return; }
    const now = await get("maypole"), length = carolNotes(MAYPOLE.tune).reduce((sum, [, beats]) => sum + beats, 0) * MAYPOLE.beat; if (!pic.isConnected || !now.on) return; pic.dataset.busy = "yes"; for (const b of row.children) b.disabled = true; shown = now.goes[now.goes.length - 1]; turning = { began: performance.now(), length: calm ? 1.5 : length }; says.textContent = "In, and out, and in, and mind the vicar."; content.scrollTop = 0;
    if (sound.on && sound.audio && !calm) { let when = .1; for (const [note, beats] of carolNotes(MAYPOLE.tune)) { const p = PITCH[note]; sound.tone(p * 2, when, beats * MAYPOLE.beat * .95, .05, p * 2, "triangle"); sound.tone(p, when, beats * MAYPOLE.beat * .9, .05, p, "triangle"); if (beats > 1) sound.tone(p / 2, when, .12, .06); when += beats * MAYPOLE.beat; } }
    setTimeout(() => { delete pic.dataset.busy; turning = null; if (tab === "maypole" && pic.isConnected) drawMaypole(got.said).catch(() => {}); }, turning.length * 1000 + 500);
  };
  const go = el("button", { className: "action", disabled: !may, onclick: () => { if (turning) return; go.disabled = true; ribbonsHeld.first = null; start().catch(() => { go.disabled = false; }); } }, d.goes.length ? "Undo it, and dance again" : "Strike up the band"); lay();
  fill(back, title, pic, says, latest && !perfect ? el("p", {}, `${latest.alike} squares in every hundred are like the photograph.`) : null,
    may ? [el("p", {}, "The photograph is ", link(d.owner), `'s, and was taken in ${d.taken}. The pattern depends only on who holds which ribbon. Every other dancer goes the other way. Click on two ribbons to make them change places.`), row, el("div", { className: "row gap" }, go, el("span", { className: "quiet" }, d.left === 1 ? "The band knows it once more." : `The band knows it ${["", "", "twice", "three times"][d.left]} ${d.goes.length ? "more" : "altogether"}.`)),
      el("p", { className: "quiet gap" }, "Follow one colour down the pole in the photograph, and see which way it goes, and what comes after it.")] : null,
    d.dancers.length ? el("p", { className: "gap" }, "Dancing: ", listed(d.dancers), ".") : null, history);
  const began = performance.now(), px = 128, top = 34, foot = 268, tau = Math.PI * 2;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    c.setTransform(2, 0, 0, 2, 0, 0); const sky = c.createLinearGradient(0, 0, 0, 190); sky.addColorStop(0, "#a9cde0"); sky.addColorStop(1, "#e9efd9"); c.fillStyle = sky; c.fillRect(0, 0, W, H);
    c.fillStyle = "#8fae72"; for (const [x, r] of [[20, 26], [66, 34], [180, 30], [226, 38], [300, 28], [352, 36]]) { c.beginPath(); c.arc(x, 190, r, 0, 7); c.fill(); } c.fillStyle = "#a9c276"; c.fillRect(0, 186, W, H); c.fillStyle = "#b7cd85"; c.beginPath(); c.ellipse(px, foot, 122, 46, 0, 0, 7); c.fill(); for (let i = 0; i < 46; i++) { c.fillStyle = ["#fff", "#f4d75c", "#f3b9cb"][i % 3]; c.fillRect(scatter(i, 1) * W, 200 + scatter(i, 2) * 126, 2, 2); }
    const t = turning ? Math.min(1, (now - turning.began) / 1000 / turning.length) : shown ? 1 : 0, spin = turning ? t * tau * 2.5 : 0, rows = MAYPOLE.rows * (shown ? t : 0), high = 7, w = 26, knot = top + 8 + rows * high;
    const people = ribbonsHeld.order.map((colour, i) => { const way = i % 2 ? -1 : 1, a = i / 8 * tau + spin * way, far = 1 + (turning ? Math.sin(spin * 8 + i) * .1 * way : 0) - (rows / MAYPOLE.rows) * .32; return { colour, i, a, x: px + Math.cos(a) * 104 * far, y: foot + Math.sin(a) * 38 * far }; }).sort((p, q) => p.y - q.y);
    const old = pen, dancer = (p) => { const f = d.dancers[p.i] && figures.get(d.dancers[p.i].id), size = 2; c.strokeStyle = "#2b201855"; c.lineWidth = 4.2; c.lineCap = "round"; const line = () => { c.beginPath(); c.moveTo(px + Math.cos(p.a) * w * .4, knot); c.quadraticCurveTo((px + p.x) / 2, (knot + p.y - 28) / 2 + 12, p.x, p.y - 22); c.stroke(); }; line(); c.strokeStyle = d.colours[p.colour]; c.lineWidth = 3; line(); if (!f) return; c.save(); c.translate(p.x, p.y - (turning && !calm ? Math.abs(Math.sin(now / 130 + p.i)) * 5 : 0)); c.scale(size, size); drawFigure({ ...f, x: 0, y: 0, moving: Boolean(turning), dog: "" }, now); c.restore(); };
    pen = c; try { for (const p of people) if (p.y < foot) dancer(p); c.fillStyle = "#f3ead2"; c.strokeStyle = INK; c.lineWidth = 1.5; c.fillRect(px - 9, top, 18, foot - top + 4); c.strokeRect(px - 9, top, 18, foot - top + 4); if (shown && rows > 0) { plaitOn(c, px, top + 8, w, high, shown.plait, rows, d.colours); c.strokeStyle = INK; c.lineWidth = 1.2; c.strokeRect(px - w / 2, top + 8, w, rows * high); }
      for (let i = 0; i < 11; i++) { const a = i / 11 * tau; c.fillStyle = ["#f3b9cb", "#fffdf2", "#f4d75c", "#7ea35a"][i % 4]; c.beginPath(); c.arc(px + Math.cos(a) * 15, top + Math.sin(a) * 7, 6, 0, 7); c.fill(); } c.fillStyle = "#c4453a"; c.beginPath(); c.arc(px, top - 11, 5, 0, 7); c.fill(); c.lineWidth = 1; c.stroke(); for (const p of people) if (p.y >= foot) dancer(p); } finally { pen = old; }
    // The photograph, which somebody has coloured in by hand.
    c.save(); c.translate(308, 98); c.rotate(.04); c.fillStyle = "#0003"; c.fillRect(-49, -77, 104, 170); c.fillStyle = "#f6f1e2"; c.strokeStyle = "#8a7c62"; c.lineWidth = 1; c.fillRect(-52, -80, 104, 170); c.strokeRect(-52, -80, 104, 170); c.fillStyle = "#cbbf9f"; c.fillRect(-44, -72, 88, 134); plaitOn(c, 0, -72, 78, 11.2, d.card, 12, d.colours); c.fillStyle = "#4b4030"; c.textAlign = "center"; c.font = "15px Fell, Georgia, serif"; c.fillText(`May Day, ${d.taken}`, 0, 81); c.restore();
    requestAnimationFrame(paint);
  })(began);
}
