/* The knitting: work out what the picture was, from the numbers that the tea didn't reach. */
"use strict";

/* One stitch, or as many as will go in this square. Knitting is all Vs. */
function stitches(c, x, y, size, colour, across = 2) {
  const w = size / across; c.fillStyle = colour; c.fillRect(x, y, size, size); c.lineCap = "round"; c.lineWidth = w * .3;
  for (const [shade, off] of [["#0000002e", w * .1], ["#ffffff38", 0]]) { c.strokeStyle = shade; c.beginPath(); for (let i = 0; i < across; i++) for (let j = 0; j < across; j++) { const a = x + (i + .5) * w, b = y + (j + .78) * w + off; c.moveTo(a - w * .34, b - w * .48); c.lineTo(a, b); c.lineTo(a + w * .34, b - w * .48); } c.stroke(); }
}

/* A whole jumper, with the picture on the front of it. Its middle is at 0, 0, and it is about 100 across. */
function jumperOn(c, rows, [plain, bright]) {
  const outline = () => { c.beginPath(); c.moveTo(-15, -44); c.quadraticCurveTo(0, -35, 15, -44); c.lineTo(31, -38); c.quadraticCurveTo(47, -10, 52, 26); c.lineTo(38, 30); c.lineTo(29, 0); c.lineTo(29, 44); c.lineTo(-29, 44); c.lineTo(-29, 0); c.lineTo(-38, 30); c.lineTo(-52, 26); c.quadraticCurveTo(-47, -10, -31, -38); c.closePath(); };
  c.save(); c.lineJoin = "round"; outline(); c.save(); c.clip(); for (let x = -54; x < 54; x += 9) for (let y = -46; y < 46; y += 9) stitches(c, x, y, 9.2, plain, 2);
  const n = rows.length, k = (n > 6 ? 46 : 30) / n, top = n > 6 ? -25 : -16; rows.forEach((r, j) => [...r].forEach((s, i) => { if (s === "#") { c.fillStyle = bright; c.fillRect(-n * k / 2 + i * k, top + j * k, k + .3, k + .3); } }));
  // The ribbing, at every end that it has.
  c.fillStyle = bright; c.fillRect(-29, 38, 58, 3); c.save(); c.rotate(-.28); c.fillRect(20, 33, 40, 3); c.restore(); c.save(); c.rotate(.28); c.fillRect(-60, 33, 40, 3); c.restore(); c.restore();
  outline(); c.strokeStyle = INK; c.lineWidth = 1.8; c.stroke(); c.beginPath(); c.moveTo(-15, -44); c.quadraticCurveTo(0, -35, 15, -44); c.strokeStyle = bright; c.lineWidth = 4; c.stroke(); c.restore();
}

function jumperPicture(one) {
  const pic = el("canvas", { width: 220, height: 200, role: "img", "aria-label": `A jumper with ${one.what} on it` }), c = pic.getContext("2d"); c.scale(2, 2); c.translate(55, 50); jumperOn(c, one.rows, one.wools); return pic;
}

async function drawKnitting(said = "") {
  const d = await get("knitting"), entering = tab !== "knitting"; tab = "knitting"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The knitting")], says = el("p", { className: "answer", role: "status", hidden: !said }, said);
  const drawer = d.made.length ? [el("h3", {}, "What you have knitted"), el("div", { className: "jumpers" }, d.made.map(m => el("div", {}, jumperPicture(m), el("div", {}, `${m.what[0].toUpperCase()}${m.what.slice(1)}, for `, link(m.who)))))] : null;
  if (d.done) {
    const rows = d.rows.map((_, j) => [...d.grid.slice(j * d.columns.length, (j + 1) * d.columns.length)].map(s => s === "1" ? "#" : ".").join("")), pic = el("canvas", { width: 744, height: 560, className: "bench", role: "img", "aria-label": `A finished jumper, with ${d.what} on it` }), c = pic.getContext("2d");
    c.scale(2, 2); c.fillStyle = "#e7dcc0"; c.fillRect(0, 0, 372, 280); c.strokeStyle = "#8c6238"; c.lineWidth = 5; c.lineCap = "round"; c.beginPath(); c.moveTo(92, 52); c.quadraticCurveTo(186, 8, 280, 52); c.moveTo(186, 28); c.quadraticCurveTo(186, 6, 198, 12); c.stroke(); c.translate(186, 150); c.scale(2.5, 2.5); jumperOn(c, rows, d.wools);
    const pick = el("select", { "aria-label": "Who to give it to" }, el("option", { value: "" }, "Who is it for?"), d.people.map(p => el("option", { value: p.id }, p.name)));
    return fill(head, says, pic, el("p", {}, `It’s ${d.what}. It has also got sleeves. Somebody will have to have it, and they will wear it for a week, because you will be looking.`), pick, el("div", { className: "row gap" }, el("button", { className: "action", onclick: async () => {
      if (!pick.value) return pick.focus(); const got = await post("knitting", { do: "give", who: pick.value }).catch(() => ({ said: "They had gone out." })); await drawKnitting(got.said).catch(() => {}); content.scrollTop = 0;
    } }, "Give it to them")), drawer);
  }
  // The numbers go along the top and down the side, and take up as much room as they need.
  const n = d.columns.length, W = 372, most = (all) => Math.max(...all.map(l => l.length)), left = 14 + most(d.rows) * 15, top = 10 + most(d.columns) * 17, size = Math.min(56, Math.floor((W - left - 6) / n)), x0 = Math.round((W - left - size * n) / 2) + left, H = top + size * n + 8;
  const pic = el("canvas", { width: W * 2, height: H * 2, className: "bench pattern", tabIndex: 0, role: "application", "aria-label": `A knitting pattern, ${n} by ${n}. Arrow keys move, space knits a stitch of the picture or of the background, and backspace takes it out.` }), c = pic.getContext("2d"), where = el("p", { className: "quiet", role: "status" });
  let grid = [...d.grid], at = null, keys = false, stroke = null, saving = null, waiting = false, before = [];
  const lineOf = (k, down) => Array.from({ length: n }, (_, i) => grid[down ? i * n + k : k * n + i]), runs = (line) => { const r = line.join("").split(/[^1]+/).filter(Boolean).map(s => s.length); return r.length ? r : [0]; }, right = (k, down) => String(runs(lineOf(k, down))) === String((down ? d.columns : d.rows)[k]);
  const save = async () => { if (saving) { waiting = true; return; } saving = post("knitting", { do: "knit", number: d.number, grid: grid.join("") }).catch(() => null); const got = await saving; saving = null; if (waiting) { waiting = false; return save(); } if (!pic.isConnected || !got) return; if (got.ok ? got.said : true) { if (sound.on && sound.audio && got.ok) [262, 330, 392, 523].forEach((f, i) => sound.tone(f, i * .12, .5, .1)); drawKnitting(got.said).catch(() => {}); } };
  const paint = () => {
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#f7efd9"; c.fillRect(0, 0, W, H);
    // What happened to the picture.
    c.strokeStyle = "#8a5a2b55"; c.lineWidth = 5; c.beginPath(); c.arc(left * .45, top * .5, 30, .5, 6.2); c.stroke(); c.fillStyle = "#8a5a2b22"; c.beginPath(); c.arc(left * .45, top * .5, 30, 0, 7); c.fill();
    if (at) { c.fillStyle = "#e0ae4d44"; c.fillRect(x0 + at[0] * size, 0, size, H); c.fillRect(0, top + at[1] * size, W, size); }
    c.textAlign = "center"; c.textBaseline = "middle"; c.font = "bold 16px Alegreya, Georgia, serif";
    d.columns.forEach((l, i) => { c.fillStyle = right(i, true) ? "#33241a59" : "#33241a"; l.forEach((v, k) => c.fillText(v, x0 + (i + .5) * size, top - 11 - (l.length - 1 - k) * 17)); });
    d.rows.forEach((l, j) => { c.fillStyle = right(j, false) ? "#33241a59" : "#33241a"; l.forEach((v, k) => c.fillText(v, x0 - 11 - (l.length - 1 - k) * 15, top + (j + .5) * size + 1)); });
    grid.forEach((s, i) => { const x = x0 + i % n * size, y = top + Math.floor(i / n) * size; if (s === "0") { c.fillStyle = "#fffaf0"; c.fillRect(x, y, size, size); } else stitches(c, x, y, size, d.wools[s === "1" ? 1 : 0], size > 40 ? 3 : 2); });
    for (let i = 0; i <= n; i++) { c.strokeStyle = i % 5 ? "#33241a40" : "#33241ab0"; c.lineWidth = i % 5 ? .8 : 1.6; c.beginPath(); c.moveTo(x0 + i * size, top); c.lineTo(x0 + i * size, top + n * size); c.moveTo(x0, top + i * size); c.lineTo(x0 + n * size, top + i * size); c.stroke(); }
    if (keys && at) { c.strokeStyle = "#b8412f"; c.lineWidth = 3; c.strokeRect(x0 + at[0] * size + 1.5, top + at[1] * size + 1.5, size - 3, size - 3); }
    undo.disabled = !before.length; again.disabled = !grid.some(s => s !== "0");
  };
  const keep = () => { before.push([...grid]); if (before.length > 200) before.shift(); }, set = (i, s) => { if (grid[i] === s) return; grid[i] = s; if (sound.on && sound.audio) sound.tone(s === "1" ? 900 : s === "2" ? 640 : 420, 0, .04, .03); };
  const spot = (e) => { const r = pic.getBoundingClientRect(), x = Math.floor(((e.clientX - r.left) / r.width * W - x0) / size), y = Math.floor(((e.clientY - r.top) / r.height * H - top) / size); return x >= 0 && y >= 0 && x < n && y < n ? [x, y] : null; };
  const next = { 0: "1", 1: "2", 2: "0" };
  pic.onpointerdown = (e) => { const p = spot(e); keys = false; if (!p || stroke) return; e.preventDefault(); pic.focus({ preventScroll: true }); try { pic.setPointerCapture(e.pointerId); } catch { /* it has gone already */ } keep(); const i = p[1] * n + p[0]; stroke = { from: grid[i], to: e.button === 2 ? (grid[i] === "2" ? "0" : "2") : next[grid[i]] }; set(i, stroke.to); at = p; paint(); };
  // Dragging carries on with the same wool, and only over squares that are the same as the first one was.
  pic.onpointermove = (e) => { const p = spot(e); if (String(p) === String(at)) return; if (stroke && p) { const i = p[1] * n + p[0]; if (grid[i] === stroke.from) set(i, stroke.to); } if (p || !stroke) at = p; paint(); };
  pic.onpointerup = pic.onpointercancel = () => { if (!stroke) return; stroke = null; save(); };
  pic.onpointerleave = () => { if (!stroke && !keys) { at = null; paint(); } };
  pic.oncontextmenu = (e) => e.preventDefault();
  pic.onkeydown = (e) => {
    const move = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (e.ctrlKey || e.metaKey || e.altKey || !(move || [" ", "Enter", "Backspace", "Delete"].includes(e.key))) return;
    e.preventDefault(); e.stopPropagation(); if (!at) at = [0, 0]; else if (move && keys) at = [(at[0] + move[0] + n) % n, (at[1] + move[1] + n) % n]; keys = true; const i = at[1] * n + at[0];
    if (!move) { keep(); set(i, e.key === " " || e.key === "Enter" ? next[grid[i]] : "0"); save(); }
    where.textContent = `Row ${at[1] + 1}: ${d.rows[at[1]].join(", ")}. Column ${at[0] + 1}: ${d.columns[at[0]].join(", ")}. This one is ${["not knitted yet", "part of the picture", "background"][grid[i]]}.`; paint();
  };
  const undo = el("button", { className: "action plain", onclick: () => { if (before.length) { grid = before.pop(); paint(); save(); } } }, "Undo a bit"), again = el("button", { className: "action plain", onclick: () => { keep(); grid = grid.map(() => "0"); paint(); save(); } }, "Pull it all out");
  const ask = el("button", { className: "action", onclick: async () => { ask.disabled = true; if (saving) await saving; const got = await post("knitting", { do: "ask" }).catch(() => ({ said: "They had gone to put the kettle on." })); ask.disabled = false; if (pic.isConnected) { says.hidden = false; says.textContent = got.said; says.scrollIntoView({ block: "nearest" }); } } }, `Ask ${d.helper.first}`);
  fill(head, el("p", {}, d.number ? "Another page of the pattern book, and another mug has been stood on it." : "There was a picture with this pattern, and somebody has put a mug of tea down on it. You can still read the numbers."), says, pic, where, el("div", { className: "row gap" }, ask, undo, again),
    el("details", { className: "gap", open: !d.number }, el("summary", {}, "How to read a pattern"), el("p", {}, "The numbers say how many stitches of the picture there are together in that row or column, in order. “2 1” is two of them, then a gap of at least one, and then one more."), el("p", {}, "Press a square once for the picture, again for the background, and again to take it out. You can drag along a row. The background is only there to help you: when all of the picture is right, it’s finished. The numbers fade once a line agrees with them.")), drawer);
  paint();
}
