/* Twelfth Night in the orchard: three old trees, and two lines to sing to each. */
"use strict";

let orchardTree = 0;
const WASSAIL = { beat: .3, tune: "d G2 G A2 A B2 G d3  B C2 B A2 G A3 A2  d G2 G A2 A B2 C D-3  C B2 G A2 f G3 G2" };       // a tune of our own, that sounds as though it might be older

async function drawWassail() {
  const d = await get("wassail"), entering = tab !== "wassail"; if (!entering && content.querySelector(".orchard[data-busy]")) return; tab = "wassail"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: () => openTab("news") }, "Back"), title = el("h2", { className: "gap" }, "The Twelfth Night wassail");
  const history = d.past.length ? [el("h3", { className: "gap" }, "Former years"), d.past.map(p => el("div", { className: "line" }, `${p.year}: ${p.baskets} baskets${p.you ? ", with your verses" : ""}.`))] : null;
  if (!d.on) return fill(back, title, el("p", {}, d.waiting ? "The trees have been sung to, and are thinking about it. The apples will be counted on the twenty-first of October." : "On the fifth of January everybody goes up to the allotments with lanterns and saucepans, and sings to the apple trees."), d.trees.map(t => el("div", { className: "line" }, el("b", {}, t.name), el("br"), t.lines[0], el("br"), t.lines[1])), history);
  if (d.trees[orchardTree].sung && !d.trees.every(t => t.sung)) orchardTree = d.trees.findIndex(t => !t.sung);
  const W = 372, H = 270, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench orchard", role: "img", "aria-label": "Three bare apple trees by lantern light, with people singing to them" }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status" }), hint = el("div"), verse = el("div"), picked = [null, null], singers = [...figures.values()].filter(f => f.age >= 6).slice(0, 9); let song = null;
  const which = el("div", { className: "row" }, d.trees.map((t, i) => el("button", { className: "action plain", "aria-pressed": i === orchardTree, onclick: () => { if (song) return; orchardTree = i; picked.fill(null); show(); } }, t.name)));
  const show = () => {
    const t = d.trees[orchardTree]; which.childNodes.forEach((b, i) => b.setAttribute("aria-pressed", i === orchardTree));
    hint.replaceChildren(...(t.by && !t.sung ? [el("div", { className: "line" }, `\u201c${t.hint}\u201d `, link(t.by))] : []));
    if (t.sung) { verse.replaceChildren(el("blockquote", { className: "sung" }, t.sung.lines[0], el("br"), t.sung.lines[1])); says.textContent = t.said || (t.sung.you ? `You have sung to ${t.name}. It is thinking about it.` : `Everybody else sang to ${t.name}.`); if (d.trees.every(x => x.sung)) says.textContent += " That is all of them. The apples will be counted on the twenty-first of October."; return; }
    if (!d.open) { verse.replaceChildren(); says.textContent = d.over ? "The lanterns have gone home." : "The lanterns go up at three in the afternoon."; return; }
    says.textContent = `Choose two lines for ${t.name}. Trees are particular, and somebody has an idea what this one likes.`;
    const button = el("button", { className: "action", disabled: true, onclick: () => perform().catch(() => { song = null; delete pic.dataset.busy; }) }, "Sing it");
    verse.replaceChildren(...t.choices.map((lines, n) => el("fieldset", { className: "verse" }, el("legend", {}, n ? "And then" : "Begin with"), lines.map((line, i) => el("label", {}, el("input", { type: "radio", name: `verse${n}`, onchange: () => { picked[n] = i; button.disabled = picked.includes(null); } }), " ", line)))), button);
  };
  const perform = async () => {
    const t = d.trees[orchardTree], lines = picked.map((p, n) => t.choices[n][p]), got = await post("wassail", { tree: orchardTree, first: picked[0], second: picked[1] }); if (!got.ok) { says.textContent = got.said; return; }
    const length = carolNotes(WASSAIL.tune).reduce((sum, [, beats]) => sum + beats, 0) * WASSAIL.beat; pic.dataset.busy = "yes"; song = { began: performance.now(), length, lines, liked: got.liked, tree: orchardTree };
    verse.replaceChildren(el("blockquote", { className: "sung" }, lines[0], el("br"), lines[1])); hint.replaceChildren(); says.textContent = "Everybody is singing, and somebody has a saucepan.";
    if (sound.on && sound.audio) { let when = .1; for (const [note, beats] of carolNotes(WASSAIL.tune)) { const p = PITCH[note], hold = beats * WASSAIL.beat * 1.3; sound.tone(p, when, hold, .1, p, "triangle"); sound.tone(p / 2, when, hold, .06); when += beats * WASSAIL.beat; } }
    setTimeout(() => { if (!pic.isConnected) return; t.sung = { liked: got.liked, lines, you: true }; t.said = got.said; song.over = true; delete pic.dataset.busy; says.textContent = got.said; setTimeout(() => { song = null; if (pic.isConnected) { show(); } }, 2600); }, length * 1000 + 300);
  };
  show();
  fill(back, title, pic, which, says, hint, verse, sound.on || !d.open ? null : el("p", { className: "quiet gap" }, "Turn the sound on, under the map, to hear them sing."), history);
  const began = performance.now();
  // Each tree always grows the same way. The branches are worked out once.
  const grow = (n) => { let s = 7 + n * 31; const dice = () => (s = (s * 16807) % 2147483647) / 2147483647, limbs = [], twigs = []; const limb = (x, y, a, l, w) => { const X = x + Math.cos(a) * l, Y = y + Math.sin(a) * l; limbs.push([x, y, X, Y, w]); if (w < 1.6) { twigs.push([X, Y]); return; } const k = w > 6 ? 3 : 2; for (let i = 0; i < k; i++) limb(X, Y, a + (i - (k - 1) / 2) * .75 + (dice() - .5) * .4, l * (.68 + dice() * .16), w * .62); }; limb(0, 0, -Math.PI / 2 + [-.08, .05, .16][n], 38, 11); return { limbs, twigs }; };
  const trees = [0, 1, 2].map(grow), stars = Array.from({ length: 40 }, (_, i) => [(i * 97) % W, (i * 53) % 120, i % 3 ? .7 : 1.2]), snowy = state.weather && state.weather.snow > 1;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    c.setTransform(2, 0, 0, 2, 0, 0); const sky = c.createLinearGradient(0, 0, 0, 200); sky.addColorStop(0, "#141d38"); sky.addColorStop(1, "#3d4467"); c.fillStyle = sky; c.fillRect(0, 0, W, H); c.fillStyle = "#f5efd8"; for (const [x, y, r] of stars) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } c.beginPath(); c.arc(326, 34, 13, 0, 7); c.fill(); c.fillStyle = "#1b2543"; c.beginPath(); c.arc(320, 31, 12, 0, 7); c.fill();
    c.fillStyle = snowy ? "#9fb0c0" : "#2e4638"; c.beginPath(); c.moveTo(0, 190); c.quadraticCurveTo(W / 2, 172, W, 190); c.lineTo(W, H); c.lineTo(0, H); c.fill();
    d.trees.forEach((t, i) => {
      const x = 66 + i * 120, y = 196, here = i === orchardTree, over = song && song.over && song.tree === i, liked = over ? song.liked : t.sung ? t.sung.liked : 0, shake = over && liked && !calm ? Math.sin(now / 38) * liked * 1.1 : 0;
      if (here) { const glow = c.createRadialGradient(x, y - 30, 8, x, y - 30, 92); glow.addColorStop(0, "#ffcf6a66"); glow.addColorStop(1, "#ffcf6a00"); c.fillStyle = glow; c.fillRect(x - 95, y - 130, 190, 190); }
      c.save(); c.translate(x + shake, y); c.strokeStyle = here ? "#7a5a40" : "#4d3d38"; c.lineCap = "round"; for (const [a, b, X, Y, w] of trees[i].limbs) { c.lineWidth = w; c.beginPath(); c.moveTo(a, b); c.lineTo(X, Y); c.stroke(); }
      if (t.sung || over) trees[i].twigs.forEach(([X, Y], n) => { if (n % 7 === 3) { c.fillStyle = "#c98f48"; c.fillRect(X - 3, Y, 6, 6); c.strokeStyle = "#7d5426"; c.lineWidth = .8; c.strokeRect(X - 3, Y, 6, 6); } else if (n % 3 < liked) { c.fillStyle = "#ffd98a"; c.beginPath(); c.arc(X, Y, 1.5 + (calm ? 0 : Math.sin(now / 400 + n) * .5), 0, 7); c.fill(); } });
      // A face, if you look at it in the right light.
      c.strokeStyle = c.fillStyle = "#2a1c15"; c.lineWidth = 1.3; const awake = over || t.sung; for (const e of [-2.6, 2.6]) { c.beginPath(); awake && liked ? c.arc(e, -23, 1.2, 0, 7) : c.moveTo(e - 1.4, -23); if (!(awake && liked)) c.lineTo(e + 1.4, -23); awake && liked ? c.fill() : c.stroke(); } c.beginPath(); liked === 2 ? c.arc(0, -18.5, 2.6, .2, 2.9) : (c.moveTo(-2, -16.5), c.lineTo(2, liked ? -17.5 : -16.5)); c.stroke(); c.restore();
      c.fillStyle = here ? "#ffe3a0" : "#b9bdd0"; c.font = "14px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(t.name, x, 209);
    });
    const old = pen; pen = c; try { singers.forEach((f, i) => { const x = 28 + i * 39, hop = song && !song.over && !calm ? Math.abs(Math.sin(now / 190 + i * .9)) * 4 : 0; c.save(); c.translate(x, 261 - (i % 2) * 7 - hop); c.scale(1.6, 1.6); drawFigure({ ...f, x: 0, y: 0, moving: false, dog: "" }, now); c.restore(); if (i % 3 === 1) { c.fillStyle = "#ffcf6a40"; c.beginPath(); c.arc(x + 12, 241 - hop, 13, 0, 7); c.fill(); c.fillStyle = "#ffdf8f"; c.strokeStyle = INK; c.lineWidth = 1; c.fillRect(x + 9, 236 - hop, 6, 9); c.strokeRect(x + 9, 236 - hop, 6, 9); } }); } finally { pen = old; }
    if (song && !song.over) { const t = (now - song.began) / 1000 / song.length; c.fillStyle = "#ffe9b8"; c.font = "italic 17px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(song.lines[t < .5 ? 0 : 1], W / 2, 24); if (!calm) for (let i = 0; i < 5; i++) { const u = (t * 6 + i / 5) % 1; c.globalAlpha = 1 - u; c.fillText("\u266a", 50 + i * 68 + Math.sin(u * 6) * 6, 224 - u * 60); } c.globalAlpha = 1; }
    requestAnimationFrame(paint);
  })(began);
}
