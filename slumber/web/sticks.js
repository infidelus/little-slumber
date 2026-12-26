/* Pooh sticks: the river from above, with the bridge across the middle of it. Where things come out again comes from slumber/sticks.py. */
"use strict";

const RIVER = { w: 372, h: 330, left: 44, right: 328, top: 136, foot: 186, from: 104, pace: 46 };
const FALLEN = ["#c4553f", "#e0ae4d", "#6b954b", "#8a4f7d", "#f3ecd8", "#d9792b", "#3d6690"];

/* A leaf, or a petal, or a feather: the shape and the colour together say which one it was. */
function leafOn(c, kind, turn) {
  c.save(); c.rotate(turn); c.fillStyle = FALLEN[kind % FALLEN.length]; c.strokeStyle = INK; c.lineWidth = 1.1; c.beginPath();
  if (kind % 3 === 0) { c.moveTo(0, -9); c.quadraticCurveTo(8, 0, 0, 9); c.quadraticCurveTo(-8, 0, 0, -9); } else if (kind % 3 === 1) { for (let i = 0; i <= 10; i++) { const r = i % 2 ? 4 : 9, a = i * Math.PI / 5; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); } } else c.arc(0, 0, 6.5, 0, 7);
  c.closePath(); c.fill(); c.stroke(); if (kind % 3 === 0) { c.beginPath(); c.moveTo(0, -9); c.lineTo(0, 11); c.stroke(); } c.restore();
}

function twigOn(c, mine, turn) {
  const twig = () => { c.beginPath(); c.moveTo(-13, 0); c.lineTo(13, 1); if (mine) { c.moveTo(2, 0); c.lineTo(8, -7); } else { c.moveTo(-3, 0); c.lineTo(-8, 7); c.moveTo(5, 0); c.lineTo(10, 6); } c.stroke(); };
  c.save(); c.rotate(turn); c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = 6.4; twig(); c.strokeStyle = mine ? "#f0c55a" : "#b9693f"; c.lineWidth = 3.8; twig(); c.restore();
}

async function drawSticks(said = "") {
  const d = await get("sticks"), entering = tab !== "sticks"; tab = "sticks"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Pooh sticks")], tally = d.won || d.lost ? el("p", { className: "quiet gap" }, `You have won ${d.won} match${d.won === 1 ? "" : "es"}, and lost ${d.lost}.`) : null, says = el("p", { className: "answer", role: "status", hidden: !said }, said);
  if (d.why) return fill(head, says, el("p", {}, `${d.why[0].toUpperCase()}${d.why.slice(1)}.`), tally);
  const { w: W, h: H, left, right, top, foot, from, pace } = RIVER, lanes = d.times.length, X = (n) => left + (n + .5) * (right - left) / lanes, count = ["nil", "one", "two", "three"];
  const pic = el("canvas", { width: W * 2, height: H * 2, role: "img", "aria-label": "The river from above. Leaves go under the bridge, and come out on the other side." }), c = pic.getContext("2d"), layer = el("div", { className: "points" }), box = el("div", { className: "bench railway" }, pic, layer), score = el("p", {}), next = el("button", { className: "action", hidden: true }, "Find another stick"); next.style.scrollMarginBottom = "14px"; next.style.marginTop = "10px";
  let race = null, busy = false; const floating = [], began = performance.now(); let due = began - 6000, lately = [];
  const scored = (s) => { score.textContent = `${s[0] === s[1] ? `It is ${count[s[0]]} all` : s[0] > s[1] ? `You are winning, ${count[s[0]]}–${count[s[1]]}` : `${d.who.first} is winning, ${count[s[1]]}–${count[s[0]]}`}. The first to win ${count[d.of]} is the winner.`; };
  const go = async (lane) => {
    if (busy) return; busy = true; layer.replaceChildren(); const got = await post("sticks", { do: "drop", number: d.number, turn: d.turn, lane }).catch(() => ({ ok: false, said: "It caught on the railings. Try again." })); if (!pic.isConnected) return;
    if (!got.ok) return drawSticks(got.said); says.hidden = true; race = { began: performance.now(), lanes: [lane, got.theirs], got, told: false }; sound.plop();
  };
  // Afterwards it is the same page again, with the river in a different mood.
  const settle = (got) => { says.hidden = false; says.textContent = got.said; next.hidden = false; next.textContent = got.done ? "Play somebody else" : "Find another stick"; if (got.done) score.textContent = ""; else scored(got.score); next.onclick = async () => { next.disabled = true; if (got.done) await post("sticks", { do: "again", number: d.number }).catch(() => {}); await drawSticks().catch(() => {}); layer.isConnected || content.querySelector(".dropat")?.focus({ preventScroll: true }); }; next.focus({ preventScroll: true }); next.scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" }); };
  fill(head, el("p", {}, link(d.who), " has got a stick, and so have you. You drop them on this side, and the first to come out on the other side wins. Under the bridge the river is quicker in some places than others, and it carries things sideways. ", el("b", {}, "Watch a few leaves go in, and see which of them are quickest to come out.")), box, says, score, el("div", { className: "row" }, next), tally);
  if (d.done) { settle({ said: said || "That one is over.", done: true, score: d.score }); if (!said) says.hidden = true; }
  else { scored(d.score); for (let n = 0; n < lanes; n++) { const b = el("button", { className: "dropat", "aria-label": `Drop it at place ${n + 1}, counting from the left`, onclick: () => go(n) }, String(n + 1)); Object.assign(b.style, { left: `${(X(n) - 15) / W * 100}%`, top: `${(from - 13) / H * 100}%`, width: `${30 / W * 100}%`, height: `${30 / H * 100}%` }); layer.append(b); } }

  /* Where a thing is, so many seconds after it went past the place where sticks are dropped. */
  const drift = (lane, secs) => { const under = (top - from) / pace; if (secs < under) return [X(lane), from + secs * pace]; const out = secs - under - d.times[lane]; return out < 0 ? null : [X(d.out[lane]), foot + out * pace]; };
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return;
    const t = calm ? 0 : now;
    while (!race && !d.done && now > due) { due = Math.max(due, now - 6000) + 950; let lane; do lane = Math.floor(Math.random() * lanes); while (lately.includes(lane)); lately = [...lately, lane].slice(-3); const seen = floating.map(f => f.kind); let kind; do kind = Math.floor(Math.random() * 21); while (seen.includes(kind)); floating.push({ lane, kind, born: due - 950 + (from + 14) / pace * 1000 }); }
    c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = "round"; c.fillStyle = "#87a55f"; c.fillRect(0, 0, W, H); c.fillStyle = "#c9b27c"; c.fillRect(left - 9, 0, right - left + 18, H); c.fillStyle = "#6fa3ad"; c.fillRect(left - 3, 0, right - left + 6, H); c.strokeStyle = "#4f7f89"; c.lineWidth = 1.4; c.strokeRect(left - 3, -4, right - left + 6, H + 8);
    c.strokeStyle = "#a9cdd2"; c.lineWidth = 1.5; c.lineCap = "round"; c.beginPath(); for (let i = 0; i < 30; i++) { const x = left + 8 + scatter(i, 3) * (right - left - 16), y = (scatter(i, 7) * (H + 30) + t / 1000 * pace) % (H + 30) - 15; c.moveTo(x, y); c.quadraticCurveTo(x + 3, y + 5, x, y + 11); } c.stroke();
    for (const [x, y] of [[12, 30], [24, 74], [8, 232], [27, 286], [352, 52], [341, 98], [360, 214], [346, 262], [356, 312]]) { c.strokeStyle = "#5c7d3e"; c.lineWidth = 1.8; c.beginPath(); for (const a of [-5, -2, 2, 5]) { c.moveTo(x + a * .4, y); c.quadraticCurveTo(x + a * .6, y - 9, x + a * 1.3, y - 14); } c.stroke(); }
    for (let i = floating.length - 1; i >= 0; i--) { const f = floating[i], secs = (now - f.born) / 1000, at = drift(f.lane, secs); if (!at) continue; if (at[1] > H + 14) { floating.splice(i, 1); continue; } c.save(); c.translate(at[0] + Math.sin(now / 500 + f.kind) * 2, at[1]); leafOn(c, f.kind, calm ? f.kind : now / 1400 + f.kind); c.restore(); }
    if (race) race.lanes.forEach((lane, i) => { const secs = (now - race.began) / 1000, at = drift(lane, secs); if (!at || at[1] > H + 20) return; c.save(); c.translate(at[0], at[1]); twigOn(c, !i, Math.sin(now / 420 + i * 2) * (calm ? 0 : .35) + i * .5); c.restore(); });
    // The bridge, and both of you on it: on one side to begin with, and then on the other.
    c.fillStyle = "#00000030"; c.fillRect(left - 3, foot, right - left + 6, 7); c.fillStyle = "#a9794a"; c.strokeStyle = INK; c.lineWidth = 1.4; c.fillRect(0, top, W, foot - top); c.strokeStyle = "#8c6238"; c.lineWidth = 1; c.beginPath(); for (let x = 9; x < W; x += 13) { c.moveTo(x, top); c.lineTo(x, foot); } c.stroke();
    const across = race ? Math.min(1, Math.max(0, (now - race.began - 700) / 700)) : d.done ? 1 : 0, run = calm ? 0 : Math.sin(across * Math.PI * 5) * 2 * (across > 0 && across < 1), stand = top + 27 + across * 17;
    const people = d.you ? [[d.you, 150], [d.who, 222]] : [[d.who, 186]]; for (const [p, x] of people) { c.save(); c.translate(x, stand - Math.abs(run)); figureOn(c, sitter({ ...p, activity: "", inside: "" }), 1.75); c.restore(); }
    for (const y of [top, foot - 4]) { c.fillStyle = "#c79a62"; c.strokeStyle = INK; c.lineWidth = 1.3; c.fillRect(-2, y, W + 4, 5); c.strokeRect(-2, y, W + 4, 5); }
    if (race) {
      const out = Math.min(...race.lanes.map(l => (top - from) / pace + d.times[l])), secs = (now - race.began) / 1000;
      if (secs > out && !race.heard) { race.heard = true; if (sound.on && sound.audio) race.got.mine ? [523, 659, 784].forEach((f, i) => sound.tone(f, i * .09, .3, .08)) : sound.tone(262, 0, .3, .07); }
      if (secs > Math.max(...race.lanes.map(l => (top - from) / pace + d.times[l])) + .9 && !race.told) { race.told = true; settle(race.got); }
    }
    requestAnimationFrame(paint);
  })(began);
}
