/* The bell tower. Six bells, rung in rows, and one of the ropes is yours. */
"use strict";

const TOWER = { bells: 6, gap: 340, pitch: [587, 523, 466, 440, 392, 349] };
const PIECES = { rounds: { name: "Rounds", rows: 9, about: "Straight down the scale, over and over. Your bell is always in the same place." }, hunt: { name: "Plain hunt", rows: 16, about: "Two rounds, and then neighbouring bells change places in every row, until everybody is back where they started." } };
let towerChoice = { bell: 3, piece: "rounds" };

/* Every row in order. In a plain hunt, the pairs that swap are 1-2, 3-4, 5-6 and then 2-3, 4-5, turn and turn about. */
function bellRows(piece) {
  const rows = []; let row = [1, 2, 3, 4, 5, 6];
  for (let n = 0; n < PIECES[piece].rows; n++) {
    rows.push(row); if (piece !== "hunt" || n < 1 || n > 12) continue;
    row = [...row]; for (let i = n % 2 ? 0 : 1; i + 1 < row.length; i += 2) [row[i], row[i + 1]] = [row[i + 1], row[i]];
  }
  return rows;
}
/* When a bell should sound, counting from the first. There is a small breath after every other row, as there is in a real tower. */
const bellTime = (row, place) => (row * TOWER.bells + place + Math.floor(row / 2)) * TOWER.gap;

async function drawBells() {
  const d = await get("bells"), entering = tab !== "bells"; if (!entering && content.querySelector(".tower[data-busy]")) return; tab = "bells"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const W = 372, H = 372, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench tower", role: "img", "aria-label": "Six ropes, with somebody holding each, and the rows to be rung written underneath" }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status" }, d.why ? d.why[0].toUpperCase() + d.why.slice(1) + "." : "Choose a bell, and pull when it is your turn. Your number is the gold one."), pull = el("button", { className: "action pull" }, "Ring"), listen = el("button", { className: "action plain" }, "Just listen"), after = el("div");
  const me = figures.get(state.you) || { coat: "mustard", hat: "no hat at all", height: "middling", age: 35, skin: "#e8bd95", hair: "#5b3a24", seed: .5 }; let run = null;
  const who = (bell) => bell === towerChoice.bell ? null : d.band[bell > towerChoice.bell ? bell - 2 : bell - 1], pickers = [];
  const choose = (list, key, label) => { const s = el("select", { "aria-label": label, onchange: () => { towerChoice[key] = key === "bell" ? Number(s.value) : s.value; about.textContent = PIECES[towerChoice.piece].about; } }, list.map(([value, name]) => el("option", { value, selected: value === towerChoice[key] }, name))); pickers.push(s); return s; };
  const about = el("p", { className: "quiet" }, PIECES[towerChoice.piece].about);
  const sound1 = (bell) => { if (sound.on && sound.audio) sound.bell(0, TOWER.pitch[bell - 1], .55); };
  const begin = (alone) => {
    const rows = bellRows(towerChoice.piece), start = performance.now() + 900, blows = [];
    rows.forEach((row, r) => row.forEach((bell, place) => {
      const p = who(bell), out = p && !alone ? p.lean + (Math.random() + Math.random() - 1) * 2 * p.wobble : alone ? (Math.random() - .5) * 20 : 0;
      blows.push({ r, place, bell, due: start + bellTime(r, place), at: start + bellTime(r, place) + out, mine: !alone && bell === towerChoice.bell, rung: false });
    }));
    run = { rows, start, blows, alone, end: start + bellTime(rows.length - 1, 5) + 700, struck: {}, now: null }; pic.dataset.busy = "yes"; pickers.forEach(s => s.disabled = true); listen.textContent = "Stand"; pull.textContent = alone ? "Listening" : "Pull!"; pull.disabled = alone; after.replaceChildren();
    says.textContent = alone ? "Listen for one bell working its way to the back and home again." : "Look to! Your bell is on its way.";
  };
  const stop = () => { run = null; delete pic.dataset.busy; pickers.forEach(s => s.disabled = false); listen.textContent = "Just listen"; pull.textContent = "Ring"; pull.disabled = !!d.why; };
  const finish = async (done) => {
    const mine = done.blows.filter(b => b.mine && b.r), off = mine.reduce((sum, b) => sum + (b.off === undefined ? 500 : Math.abs(b.off)), 0) / (mine.length || 1), lean = mine.reduce((sum, b) => sum + (b.off || 0), 0) / (mine.length || 1); stop();
    if (done.alone) { says.textContent = "Stand! The last note takes a long time to go."; return; }
    const got = await post("bells", { piece: towerChoice.piece, off: Math.min(600, off) }).catch(() => ({ said: "The ropes have been put away." }));
    says.textContent = got.ok ? `${got.said} You were ${(got.off / 1000).toFixed(2)} of a second out, on average${Math.abs(lean) > 45 ? lean < 0 ? ", and mostly early" : ", and mostly late" : ""}.${got.best ? " That is your best so far." : ""}` : got.said;
    if (got.speaker) after.replaceChildren(el("div", { className: "line" }, `\u201c${got.quote}\u201d `, link(got.speaker)));
  };
  const strike = () => {
    if (!run) return d.why ? undefined : begin(false); if (run.alone) return;
    const now = performance.now(), next = run.blows.filter(b => b.mine && b.off === undefined && Math.abs(now - b.due) < TOWER.gap * 1.6).sort((a, b) => Math.abs(now - a.due) - Math.abs(now - b.due))[0];
    run.struck[towerChoice.bell] = now; sound1(towerChoice.bell); if (!next) return; next.off = now - next.due; next.rung = true;
    const o = next.off; says.textContent = Math.abs(o) < 50 ? "Just right." : o < 0 ? o < -120 ? "Much too soon." : "A little early." : o > 120 ? "Much too late." : "A little late.";
  };
  pull.disabled = !!d.why; listen.disabled = !!d.why;
  pull.onpointerdown = (e) => { e.preventDefault(); pull.focus({ preventScroll: true }); strike(); }; pull.onkeydown = (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); if (!e.repeat) strike(); } };
  listen.onclick = () => { if (run) { stop(); says.textContent = "Stand!"; } else begin(true); };
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The bell tower"), pic, el("div", { className: "row" }, pull, listen), says, after,
    el("div", { className: "row" }, choose(Object.entries(PIECES).map(([key, p]) => [key, p.name]), "piece", "What to ring"), choose([1, 2, 3, 4, 5, 6].map(n => [n, n === 1 ? "Bell 1, the lightest" : n === 6 ? "Bell 6, the heaviest" : `Bell ${n}`]), "bell", "Which bell to ring")), about,
    sound.on ? null : el("p", {}, "It is rather quiet in here. ", el("b", {}, "Turn sound on"), ", under the map, to hear the bells."),
    el("h3", { className: "gap" }, "On the other ropes"), d.band.map(p => el("div", { className: "line withface" }, facesIn({ who: [p.id] }), el("div", {}, link(p), p.keen ? ", who does this for pleasure" : ", who was only passing"))),
    Object.keys(d.best).length ? el("p", { className: "quiet gap" }, `Your best: ${Object.entries(d.best).map(([key, off]) => `${PIECES[key].name.toLowerCase()}, ${(off / 1000).toFixed(2)} of a second out`).join("; ")}.`) : null);
  const began = performance.now(), ropeX = (bell) => 36 + (bell - 1) * 60;
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    if (run) {
      for (const b of run.blows) if (!b.rung && !b.mine && now >= b.at) { b.rung = true; run.struck[b.bell] = now; if (now - b.at < 250) sound1(b.bell); }
      run.now = run.blows.findLast(b => now >= b.due - 20) || null; if (now > run.end) { const done = run; run = null; finish(done).catch(() => {}); }
    }
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#cfc3a8"; c.fillRect(0, 0, W, 232); c.strokeStyle = "#b9ab8c"; c.lineWidth = 1;
    for (let y = 0; y < 10; y++) for (let x = 0; x < 9; x++) c.strokeRect(x * 46 - (y % 2) * 23, y * 23, 46, 23);
    c.fillStyle = "#6b4a2f"; c.fillRect(0, 44, W, 6); c.fillStyle = "#8a6340"; c.fillRect(0, 214, W, 18); c.fillStyle = "#26304a"; c.fillRect(0, 0, W, 44);
    for (let bell = 1; bell <= 6; bell++) {
      const x = ropeX(bell), since = run && run.struck[bell] ? (now - run.struck[bell]) / 1000 : 9, swing = since < 1.7 ? Math.sin(since / 1.7 * 3.14159) : 0, drop = calm ? swing * 10 : swing * 44, size = 9 + bell * 1.3, gold = bell === towerChoice.bell;
      c.save(); c.translate(x, 8); c.rotate(calm ? 0 : Math.sin(since * 7) * Math.max(0, 1 - since / 1.7) * .9); c.fillStyle = gold ? "#e8c14e" : "#b98d3a"; c.strokeStyle = INK; c.lineWidth = 1.3; c.beginPath(); c.moveTo(-size * .45, 0); c.quadraticCurveTo(-size * .55, size * 1.2, -size, size * 1.7); c.lineTo(size, size * 1.7); c.quadraticCurveTo(size * .55, size * 1.2, size * .45, 0); c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.arc(0, size * 1.8, 2.2, 0, 7); c.fill(); c.restore();
      const y = 118 + drop; c.strokeStyle = "#efe5cc"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(x, 44); c.lineTo(x, y); c.moveTo(x, y + 30); c.quadraticCurveTo(x + 7, y + 50, x + 2, Math.min(208, y + 66)); c.stroke();
      for (let i = 0; i < 5; i++) { c.fillStyle = ["#b8412f", "#f7f3e6", "#3d6690"][i % 3]; c.fillRect(x - 4.5, y + i * 6, 9, 6); } c.strokeStyle = INK; c.lineWidth = 1; c.strokeRect(x - 4.5, y, 9, 30);
      const p = who(bell), f = gold ? me : p && figures.get(p.id); if (f) { const old = pen; pen = c; try { c.save(); c.translate(x - 13, 212); c.scale(1.9, 1.9); drawFigure({ ...f, x: 0, y: 0, moving: false, dog: "" }, now); c.restore(); } finally { pen = old; } c.strokeStyle = INK; c.lineWidth = 2.2; c.lineCap = "round"; c.beginPath(); c.moveTo(x - 8, 193); c.lineTo(x - 1, Math.min(190, y + 30)); c.stroke(); }
      c.fillStyle = gold ? "#a06d10" : "#4a4032"; c.font = `${gold ? "bold " : ""}15px Fell, Georgia, serif`; c.textAlign = "center"; c.fillText(bell, x + 15, 66);
    }
    // The rows, written out, with a line through yours.
    c.fillStyle = "#f1ead8"; c.fillRect(0, 232, W, 140); const rows = run ? run.rows : bellRows(towerChoice.piece), at = run && run.now ? run.now.r : 0, top = Math.max(0, Math.min(rows.length - 6, at - 1)), px = (place) => 96 + place * 36, py = (r) => 254 + (r - top) * 21;
    c.strokeStyle = "#d9a63a"; c.lineWidth = 9; c.lineJoin = c.lineCap = "round"; c.globalAlpha = .45; c.beginPath(); for (let r = top; r < Math.min(rows.length, top + 6); r++) { const X = px(rows[r].indexOf(towerChoice.bell)); r === top ? c.moveTo(X, py(r)) : c.lineTo(X, py(r)); } c.stroke(); c.globalAlpha = 1;
    for (let r = top; r < Math.min(rows.length, top + 6); r++) rows[r].forEach((bell, place) => {
      const here = run && run.now && run.now.r === r && run.now.place === place, mine = bell === towerChoice.bell; if (here) { c.fillStyle = "#233f3a"; c.beginPath(); c.arc(px(place), py(r), 10.5, 0, 7); c.fill(); }
      c.fillStyle = here ? "#fff" : mine ? "#8a5a08" : run && run.now && (r < run.now.r || r === run.now.r && place < run.now.place) ? "#a59c88" : INK; c.font = `${mine ? "bold " : ""}17px Fell, Georgia, serif`; c.textAlign = "center"; c.fillText(bell, px(place), py(r) + 5.5);
    });
    if (run && !run.alone) { const next = run.blows.find(b => b.mine && b.off === undefined && now < b.due + TOWER.gap); if (next) { const left = next.due - now, before = next.place ? next.r * 6 + next.place - 1 : next.r * 6 - 1, lead = run.blows[before]; c.fillStyle = "#6d6350"; c.font = "13px Fell, Georgia, serif"; c.textAlign = "left"; c.fillText("Follow", 10, 252); c.fillStyle = INK; c.font = "17px Fell, Georgia, serif"; c.fillText(lead ? `bell ${lead.bell}` : "nobody", 10, 270); c.strokeStyle = "#8a5a08"; c.lineWidth = 3; c.beginPath(); c.arc(34, 312, 6 + Math.max(0, Math.min(22, left / 45)), 0, 7); c.stroke(); c.fillStyle = Math.abs(left) < 60 ? "#d9a63a" : "#d9a63a55"; c.beginPath(); c.arc(34, 312, 6, 0, 7); c.fill(); } }
    requestAnimationFrame(paint);
  })(began);
}
