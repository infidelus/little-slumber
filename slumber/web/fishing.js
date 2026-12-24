/* Fishing from the bridge: a float, some patience, and whatever is down there. */
"use strict";

/* Each fish: length, depth, back, belly and fins, and any markings. Drawn facing left, with its middle at 0, 0. */
const FISHES = {
  minnow: [46, 11, "#8a9a62", "#e8e6c8", "#c9b98a", "line"], roach: [120, 46, "#7f9aa5", "#eef0ea", "#c4553f", "scales"], perch: [118, 48, "#7f8f45", "#f0e7c0", "#d0582f", "bars"], chub: [140, 44, "#7c7a58", "#e9ddb4", "#b0603f", "scales"],
  grayling: [132, 38, "#8792a0", "#e6e4dc", "#79446b", "sail"], trout: [136, 42, "#8f7a45", "#f1e3b0", "#c98a4a", "spots"], bream: [138, 74, "#8a7a55", "#d9c795", "#6b5a42", "scales"], eel: [190, 17, "#4f5a3c", "#c9c48e", "#4f5a3c", "none"],
  barbel: [168, 40, "#8c7446", "#ecdcae", "#c06a3c", "beard"], bishop: [262, 58, "#5f6f42", "#d9d6a4", "#8a5a36", "pike"],
};
function paintFish(c, kind, scale = 1) {
  const [len, deep, back, belly, fin, mark] = FISHES[kind], l = len / 2, d = deep / 2;
  c.save(); c.scale(scale, scale); c.lineWidth = 2; c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK;
  const shape = (colour, draw) => { c.fillStyle = colour; c.beginPath(); draw(); c.closePath(); c.fill(); c.stroke(); };
  const body = () => { c.moveTo(-l, 0); c.bezierCurveTo(-l * .6, -d * 1.3, l * .3, -d * 1.2, l * .8, -d * .22); c.lineTo(l * .8, d * .22); c.bezierCurveTo(l * .3, d * 1.2, -l * .6, d * 1.3, -l, 0); };
  shape(fin, () => { c.moveTo(l * .74, 0); c.lineTo(l * 1.1, -d * .8 - 3); c.lineTo(l * .98, 0); c.lineTo(l * 1.1, d * .8 + 3); });
  if (mark !== "none") {
    const tall = mark === "sail" ? 2 : 1.45, from = mark === "pike" ? l * .35 : -l * .3, to = mark === "pike" ? l * .7 : l * .3;
    shape(fin, () => { c.moveTo(from, -d * .6); c.lineTo(from + 6, -d * tall); c.lineTo(to, -d * (tall - .4)); c.lineTo(to + 4, -d * .4); });
    shape(fin, () => { c.moveTo(l * .28, d * .55); c.lineTo(l * .46, d * 1.35); c.lineTo(l * .56, d * .4); }); shape(fin, () => { c.moveTo(-l * .3, d * .7); c.lineTo(-l * .12, d * 1.45); c.lineTo(-l * .06, d * .7); });
  }
  c.fillStyle = back; c.beginPath(); body(); c.fill(); c.save(); c.clip(); c.fillStyle = belly; c.beginPath(); c.ellipse(-l * .1, d * 1.05, l * 1.1, d * .95, 0, 0, 7); c.fill();
  if (mark === "bars") { c.fillStyle = "rgba(45,55,30,.6)"; for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(-l * .45 + i * l * .24, -d * 1.2); c.lineTo(-l * .33 + i * l * .24, -d * 1.2); c.lineTo(-l * .39 + i * l * .24, d * .6); c.fill(); } }
  if (mark === "spots" || mark === "pike") for (let i = 0; i < 26; i++) { c.fillStyle = mark === "pike" ? "#cfd08c" : i % 3 ? "#4a3a24" : "#c4453a"; c.beginPath(); c.ellipse(-l * .5 + scatter(i, 7) * l * 1.2, -d * .75 + scatter(i, 8) * d * 1.05, mark === "pike" ? 4 : 2, 2, 0, 0, 7); c.fill(); }
  if (mark === "scales") { c.strokeStyle = "rgba(40,40,40,.2)"; c.lineWidth = 1; for (let x = -l * .45; x < l * .75; x += 9) for (let y = -d; y < d; y += 8) { c.beginPath(); c.arc(x + (Math.round(y / 8) % 2) * 4.5, y, 5, -1.2, 1.2); c.stroke(); } }
  c.restore(); c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); body(); c.stroke();
  const eye = -l * (mark === "none" ? .9 : mark === "pike" ? .62 : .72); c.beginPath(); c.moveTo(-l * .5, -d * .6); c.quadraticCurveTo(-l * .4, 0, -l * .5, d * .6); c.stroke();
  c.fillStyle = "#f4e7a0"; c.beginPath(); c.arc(eye, -d * .2, Math.max(2, d * .17), 0, 7); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(eye, -d * .2, Math.max(1, d * .08), 0, 7); c.fill();
  if (mark === "pike") { c.beginPath(); c.moveTo(-l, 1); c.lineTo(-l * .68, d * .24); c.stroke(); c.lineWidth = 1.6; c.beginPath(); c.moveTo(eye - 8, -d * .52); c.lineTo(eye + 7, -d * .34); c.stroke(); }
  if (mark === "beard") { c.beginPath(); for (const s of [0, 7]) { c.moveTo(-l + 5 + s, d * .15); c.quadraticCurveTo(-l + s, d * .6, -l - 3 + s, d * .75); } c.stroke(); }
  c.restore();
}

/* The things that are not fish. */
const DREDGED = {
  boot(c, s) { s("#5a4632", [[-16, -34], [8, -34], [8, 2], [34, 8], [36, 24], [-16, 24]]); s("#2d2620", [[-18, 24], [38, 24], [38, 31], [-18, 31]]); },
  teeth(c, s) { s("#d98a86", [[-32, -16], [32, -16], [36, 0], [-36, 0]]); s("#d98a86", [[-36, 8], [36, 8], [30, 26], [-30, 26]]); for (let i = 0; i < 6; i++) { s("#fff", [[-29 + i * 10, -4], [-21 + i * 10, -4], [-21 + i * 10, 5], [-29 + i * 10, 5]]); s("#fff", [[-29 + i * 10, 6], [-21 + i * 10, 6], [-21 + i * 10, 15], [-29 + i * 10, 15]]); } },
  kettle(c, s) { c.beginPath(); c.lineWidth = 5; c.arc(0, -12, 24, Math.PI, 0); c.stroke(); c.lineWidth = 2; s("#8d9698", [[26, 6], [50, -12], [54, -6], [28, 22]]); s("#aab3b4", [[-22, -14], [22, -14], [32, 28], [-32, 28]]); s("#5a4632", [[-6, -21], [6, -21], [8, -14], [-8, -14]]); },
  umbrella(c, s) { s("#79446b", [[-46, 6], [-34, -18], [0, -34], [34, -18], [46, 6], [30, 0], [15, 6], [0, 0], [-15, 6], [-30, 0]]); c.lineWidth = 3; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 32); c.arc(-7, 32, 7, 0, Math.PI); c.stroke(); c.lineWidth = 2; },
  bottle(c, s) { s("#5d8a6b", [[-44, -13], [14, -13], [24, -6], [44, -6], [44, 6], [24, 6], [14, 13], [-44, 13]]); s("#f1e6c8", [[-34, -7], [4, -7], [4, 7], [-34, 7]]); s("#a8794c", [[44, -5], [52, -5], [52, 5], [44, 5]]); },
  trombone(c, s) { c.lineWidth = 8; c.beginPath(); c.moveTo(34, -10); c.lineTo(-56, -10); c.arc(-56, 2, 12, -Math.PI / 2, Math.PI / 2, true); c.lineTo(30, 14); c.stroke(); c.strokeStyle = "#d9a940"; c.lineWidth = 4.5; c.stroke(); c.strokeStyle = INK; c.lineWidth = 2; s("#e0ae4d", [[32, -13], [58, -28], [58, 8], [32, -7]]); },
  crown(c, s) { s("#e0ae4d", [[-34, 20], [-40, -20], [-19, 0], [0, -28], [19, 0], [40, -20], [34, 20]]); for (const [x, k] of [[-20, "#c4453a"], [0, "#3d6690"], [20, "#4d7a45"]]) { c.fillStyle = k; c.beginPath(); c.arc(x, 11, 4.5, 0, 7); c.fill(); c.stroke(); } },
  sign(c, s) { s("#7a5535", [[-4, 16], [4, 16], [4, 46], [-4, 46]]); s("#f1ead6", [[-52, -24], [52, -24], [52, 18], [-52, 18]]); c.fillStyle = "#a83026"; c.font = "bold 19px serif"; c.textAlign = "center"; c.fillText("NO", 0, -5); c.fillText("FISHING", 0, 13); },
};

let angler = null;                     // the cast that is going on now
function riverbank(canvas) {
  const c = canvas.getContext("2d"), W = 372, H = 236, began = performance.now();
  (function paint(now) {
    if (!canvas.isConnected && now - began > 1000) return;
    const time = calm ? 0 : now, a = angler, dark = darkness();
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#6f9aa8"; c.fillRect(0, 0, W, H);
    c.fillStyle = PALETTES[state.season].grass; c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(W, 34); for (let x = W; x >= 0; x -= 12) c.lineTo(x, 36 + scatter(x, 1) * 7); c.fill();
    c.strokeStyle = "#5d7a45"; c.lineWidth = 2; c.beginPath(); for (let i = 0; i < 15; i++) { const x = scatter(i, 3) * W, sway = Math.sin(time / 900 + i) * 2; c.moveTo(x, 44); c.quadraticCurveTo(x, 30, x + sway + 3, 18 + scatter(i, 4) * 12); } c.stroke();
    c.strokeStyle = "rgba(255,255,255,.28)"; c.lineWidth = 1.5; c.beginPath(); for (let i = 0; i < 22; i++) { const x = (scatter(i, 5) * W + time / 60) % (W + 40) - 20, y = 56 + scatter(i, 6) * 170; c.moveTo(x, y); c.quadraticCurveTo(x + 7, y - 3, x + 14, y); } c.stroke();
    const t = a && a.began ? (now - a.began) / 1000 : 0, bx = 190, by = 128;
    if (a && a.got) {
      c.fillStyle = "rgba(240,235,215,.93)"; c.beginPath(); c.ellipse(W / 2, 134, 172, 84, 0, 0, 7); c.fill(); c.save(); c.translate(W / 2, 134);
      if (a.fish) paintFish(c, a.got, Math.min(a.got === "bishop" ? 1.15 : 1.7, .85 + a.size)); else { c.scale(1.25, 1.25); c.strokeStyle = INK; c.lineWidth = 2; c.lineJoin = "round"; DREDGED[a.got](c, (colour, points) => { c.fillStyle = colour; c.beginPath(); points.forEach(p => c.lineTo(...p)); c.closePath(); c.fill(); c.stroke(); }); } c.restore();
    } else if (a && a.began) {
      const under = t > a.wait && t < a.wait + a.window, nibble = a.nibbles.some(n => t > n && t < n + .28), bob = Math.sin(time / 500) * 1.5 + (nibble ? 4 : 0);
      c.strokeStyle = "rgba(255,255,255,.8)"; c.lineWidth = 1; c.beginPath(); c.moveTo(W - 8, H); c.quadraticCurveTo(300, under ? 150 : 190, bx, by + (under ? 4 : bob - 14)); c.stroke();
      const rings = under ? 4 : nibble ? 2 : 1; c.strokeStyle = "rgba(255,255,255,.65)"; for (let i = 0; i < rings; i++) { const r = under || nibble ? 10 + i * 13 + (calm ? 0 : (now / 40) % 13) : 9; c.beginPath(); c.ellipse(bx, by + 3, r, r * .4, 0, 0, 7); c.stroke(); }
      if (!under) { c.save(); c.beginPath(); c.rect(0, 0, W, by + 3); c.clip(); c.translate(bx, by); c.scale(1.7, 1.7); c.translate(-bx, -by); c.fillStyle = "#fff"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.ellipse(bx, by + bob, 5, 8, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#c4453a"; c.beginPath(); c.ellipse(bx, by + bob, 5, 8, 0, Math.PI, 0); c.fill(); c.stroke(); c.beginPath(); c.moveTo(bx, by + bob - 8); c.lineTo(bx, by + bob - 14); c.stroke(); c.restore(); }
      if (under !== a.under) { a.under = under; a.look(under ? "It has gone under. Pull!" : "It has gone quiet again."); if (under) sound.plop(); }
    }
    c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.moveTo(W + 4, H - 28); c.lineTo(W - 34, H + 4); c.stroke();
    if (dark > 0 && !(a && a.got)) { c.fillStyle = `rgba(30,40,85,${dark * .5})`; c.fillRect(0, 0, W, H); }
    requestAnimationFrame(paint);
  })(began);
}

async function drawFishing() {
  const d = await get("fishing"), entering = tab !== "fishing"; tab = "fishing"; chosen = null; if (entering) { content.scrollTop = 0; angler = null; }
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const water = el("canvas", { width: 744, height: 472, className: "bench river" }), says = el("p", { className: "answer", role: "status" }, "Choose some bait. When the float goes right under, and not before, pull."), book = el("div", { className: "record-book" }), row = el("div", { className: "row chores" });
  water.setAttribute("role", "img"); water.setAttribute("aria-label", "The river, from the bridge");
  let busy = false;
  const rest = () => row.replaceChildren(...d.bait.map(b => el("button", { className: "action plain", onclick: () => cast(b.key) }, `Try ${b.name}`)));
  const cast = async (bait) => {
    if (busy) return; busy = true;
    const r = await post("fishing", { do: "cast", bait }).catch(() => null); busy = false; if (!r || !r.ok) { says.textContent = r ? r.said : "The line is in a tangle. Try again."; return; }
    angler = { ...r, began: performance.now(), under: false, look: (text) => { says.textContent = text; } }; says.textContent = "Now wait. A nibble is not a bite.";
    const button = el("button", { className: "action pull", onclick: pull }, "Pull!"); row.replaceChildren(button); button.focus({ preventScroll: true });
    // If nobody pulls, it gets away on its own.
    const mine = angler; setTimeout(() => { if (angler === mine && !mine.got && water.isConnected) pull(); }, (r.wait + r.window + .9) * 1000);
  };
  const pull = async () => {
    if (busy || !angler || !angler.began) return; busy = true;
    const r = await post("fishing", { do: "pull" }).catch(() => ({ said: "The line has snapped." })); busy = false;
    angler = r.got ? { got: r.got, fish: r.fish, size: r.size } : null; says.textContent = r.said; rest(); row.firstChild.focus({ preventScroll: true });
    const fresh = await get("fishing").catch(() => null); if (fresh) pages(fresh);
  };
  water.onclick = () => { if (angler && angler.began) pull(); };
  const pages = (d) => { const caught = d.pages.filter(p => p.caught).length; book.replaceChildren(el("h3", {}, "The record book"), el("p", {}, `You have caught ${caught} of the ${d.pages.length} kinds.`),
    ...d.pages.map(p => { const pic = el("canvas", { width: 160, height: 76, className: "small-fish" + (p.caught ? "" : " unseen") }), c = pic.getContext("2d"); c.translate(80, 38); paintFish(c, p.kind, 140 / FISHES[p.kind][0] * (p.kind === "minnow" ? .5 : p.kind === "bream" ? .75 : 1)); pic.setAttribute("aria-hidden", "true");
      return el("div", { className: "catch" }, pic, el("div", {}, el("b", {}, p.name === "?" ? "Nobody knows" : p.name), p.caught ? `, ${p.caught} caught, best ${p.best}` : "", el("div", { className: "quiet" }, p.caught ? "" : p.hint + " ", p.record ? ["Record: ", p.record.weight, ", ", p.record.who ? link({ id: p.record.who, name: p.record.name }) : "you", `, ${p.record.year}.`] : ""))); }),
    ...(d.found.length ? [el("h3", {}, "Also in the river"), el("p", {}, d.found.join(", ") + ".", d.left ? " There is more down there." : " That is the lot, until somebody drops something else.")] : [])); };
  pages(d); rest();
  fill(el("button", { className: "link", onclick: () => { angler = null; openTab("news"); } }, "Back"), el("h2", { className: "gap" }, "Fishing from the bridge"), water, says, row, book);
  riverbank(water);
}
