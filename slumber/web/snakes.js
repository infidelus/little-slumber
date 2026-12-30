/* Snakes and ladders. The board comes from slumber/snakes.py, and everything that's thrown is thrown here. */
"use strict";

let climbing = null, climbers = 1;                 // the game that's on, if there is one, and how many of you there were the last time
const COUNTERS = ["#c4453a", "#4b7fb0", "#5f9a52", "#e0ae4d"], SCALES = ["#5f9a52", "#c98a3a", "#7c6aa8", "#b8503f", "#3f8a86", "#8a7a3a"], BOARDS = 744, STEP = BOARDS / 8;
/* The middle of a square. The rows go backwards and forwards, and you begin just off the bottom corner. */
const squareAt = (n) => { if (n < 1) return [-20, BOARDS - STEP / 2]; const row = Math.floor((n - 1) / 8), along = (n - 1) % 8; return [((row % 2 ? 7 - along : along) + .5) * STEP, BOARDS - (row + .5) * STEP]; };
/* Everything on the board that doesn't move. */
function paintSnakeBoard(c, d) {
  c.lineCap = c.lineJoin = "round"; const TINTS = ["#f3e6c4", "#dfe6c6", "#f0d9bd", "#d5e2e0"];
  for (let n = 1; n <= 64; n++) { const [x, y] = squareAt(n); c.fillStyle = TINTS[(n * 3 + Math.floor((n - 1) / 8)) % 4]; c.fillRect(x - STEP / 2, y - STEP / 2, STEP, STEP); c.strokeStyle = "#cdbd95"; c.lineWidth = 2; c.strokeRect(x - STEP / 2, y - STEP / 2, STEP, STEP); c.fillStyle = "#6b5c48"; c.font = "26px Fell, Georgia, serif"; c.textAlign = "left"; c.fillText(String(n), x - STEP / 2 + 7, y - STEP / 2 + 26); }
  const [hx, hy] = squareAt(64); c.fillStyle = "#c4553f"; c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.moveTo(hx - 34, hy + 4); c.lineTo(hx, hy - 24); c.lineTo(hx + 34, hy + 4); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#fffaf0"; c.fillRect(hx - 24, hy + 4, 48, 34); c.strokeRect(hx - 24, hy + 4, 48, 34); c.fillStyle = "#3f6b54"; c.fillRect(hx - 8, hy + 14, 16, 24);
  for (const l of d.ladders) {
    const [ax, ay] = squareAt(l.low), [bx, by] = squareAt(l.high), long = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / long, uy = (by - ay) / long, w = 15;
    for (const [tint, wide] of [[INK, 11], ["#c58a4a", 6]]) { c.strokeStyle = tint; c.lineWidth = wide; c.beginPath(); for (let t = 16; t < long - 6; t += 27) { c.moveTo(ax + ux * t - uy * w, ay + uy * t + ux * w); c.lineTo(ax + ux * t + uy * w, ay + uy * t - ux * w); } for (const s of [-1, 1]) { c.moveTo(ax - ux * 8 - uy * w * s, ay - uy * 8 + ux * w * s); c.lineTo(bx + ux * 12 - uy * w * s, by + uy * 12 + ux * w * s); } c.stroke(); }
  }
  d.snakes.forEach((s, i) => {
    const tint = SCALES[i % SCALES.length], at = [...Array(41).keys()].map(k => slideAt(s, k / 40, i)), body = (w, colour, dash) => { c.strokeStyle = colour; c.lineWidth = w; c.setLineDash(dash || []); c.beginPath(); at.forEach(([x, y]) => c.lineTo(x, y)); c.stroke(); c.setLineDash([]); };
    body(25, INK); body(18, tint); body(9, "#fff6", [2, 21]);
    const [x, y] = at[0], [px, py] = at[2], a = Math.atan2(y - py, x - px); c.save(); c.translate(x, y); c.rotate(a);
    c.strokeStyle = "#c4322a"; c.lineWidth = 4; c.beginPath(); c.moveTo(18, 0); c.lineTo(32, 0); c.lineTo(40, -6); c.moveTo(32, 0); c.lineTo(40, 6); c.stroke();
    c.fillStyle = tint; c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.ellipse(4, 0, 23, 17, 0, 0, 7); c.fill(); c.stroke(); for (const e of [-1, 1]) { c.fillStyle = "#fffaf0"; c.beginPath(); c.arc(8, e * 8, 6, 0, 7); c.fill(); c.lineWidth = 2; c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(10, e * 8, 2.6, 0, 7); c.fill(); } c.restore();
  });
}
/* Part of the way down a snake, which isn't straight. */
function slideAt(s, t, i = 0) { const [ax, ay] = squareAt(s.high), [bx, by] = squareAt(s.low), long = Math.hypot(bx - ax, by - ay), sway = Math.sin(t * Math.PI * Math.max(2, Math.round(long / 95))) * 17 * (i % 2 ? 1 : -1) * Math.min(1, (1 - t) * 5); return [ax + (bx - ax) * t - (by - ay) / long * sway, ay + (by - ay) * t + (bx - ax) / long * sway]; }
/* One of the people playing: a counter for each of you, and a face for anybody who lives here. */
function paintClimber(c, p, x, y, k = 1) {
  c.save(); c.translate(x, y); c.scale(k, k); c.fillStyle = "#0004"; c.beginPath(); c.ellipse(2, 25, 23, 8, 0, 0, 7); c.fill(); c.fillStyle = p.tint; c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.arc(0, 0, 26, 0, 7); c.fill(); c.stroke();
  if (p.id) { c.beginPath(); c.arc(0, 0, 21, 0, 7); c.fillStyle = "#e6efe0"; c.fill(); c.clip(); const mine = state.you; state.you = null; try { bustOf(c, { ...coloursOf(Number(p.id.slice(1))), ...p, seed: .5, x: 0, y: 0, moving: false }, 0, 17, 5.2); } finally { state.you = mine; } }
  else { c.fillStyle = "#fffaf0"; c.font = "32px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText(String(p.n), 0, 11); }
  c.restore();
}
/* Where a throw would really leave you, and which way it would have gone. */
function landsOn(d, n) { const to = Math.min(64, n), up = d.ladders.find(l => l.low === to), down = d.snakes.find(s => s.high === to); return { to, up, down, end: up ? up.high : down ? down.low : to }; }
/* Somebody daring always goes as far as they can, somebody shy doesn't, and somebody dreamy picks up whichever is nearer. Anybody else looks where it goes. */
const climberPicks = (g, p, got) => p.way === "daring" ? Math.max(...got) : p.way === "shy" ? Math.min(...got) : p.way === "dreamy" ? got[0] : got.slice().sort((a, b) => landsOn(g.board, g.at[g.turn] + b).end - landsOn(g.board, g.at[g.turn] + a).end)[0];

async function drawSnakes() {
  const d = await get("snakes"), entering = tab !== "snakes"; tab = "snakes"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const title = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Snakes and ladders")]; if (climbing && climbing.seed !== world.seed) climbing = null;
  const g = climbing, board = g ? g.board : d, pic = el("canvas", { width: BOARDS, height: BOARDS, className: "bench snakeboard", role: "img" }), c = pic.getContext("2d"), under = el("canvas", { width: BOARDS, height: BOARDS });
  await Promise.all([document.fonts.load("26px Fell"), document.fonts.load("32px Fell")]).catch(() => {}); if (tab !== "snakes" || chosen) return; paintSnakeBoard(under.getContext("2d"), board);
  const line = (s, way) => el("div", { className: "line withface" }, s.who ? smallFace({ id: s.who }) : el("span"), el("span", {}, el("b", {}, way === "up" ? `${s.low} up to ${s.high}. ` : `${s.high} down to ${s.low}. `), `${s.text}.`));
  const key = el("div", { className: "snakekey" }, el("h3", { className: "gap" }, "The ladders"), board.ladders.map(s => line(s, "up")), el("h3", { className: "gap" }, "The snakes"), board.snakes.map(s => line(s, "down")));
  if (!g) {
    c.drawImage(under, 0, 0); pic.setAttribute("aria-label", "A board of sixty-four squares, with six ladders and six snakes. They’re all listed underneath"); const who = el("p"), go = el("button", { className: "action" }, "Sit down and play");
    const others = () => d.here.slice(0, climbers === 1 ? 2 : climbers === 4 ? 0 : 1), group = el("div", { className: "row chapters", role: "group", "aria-label": "How many of you there are" }, ["Just me", "Two", "Three", "Four"].map((name, i) => el("button", { className: "action plain small", "aria-pressed": String(climbers === i + 1), onclick: (e) => { climbers = i + 1; for (const b of group.children) b.setAttribute("aria-pressed", String(b === e.currentTarget)); look(); } }, name)));
    const look = () => { const some = others(); go.disabled = climbers + some.length < 2; who.replaceChildren(...(some.length ? [some.length > 1 ? "You’ll be playing " : "Somebody else would like to play: ", ...listed(some), "."] : [climbers > 1 ? "That’s everybody." : "Everybody’s asleep. You’ll need somebody to play with."])); };
    go.onclick = () => { const some = others(), names = climbers === 1 ? ["You"] : ["The first of you", "The second of you", "The third of you", "The fourth of you"]; climbing = { seed: world.seed, board: d, turn: 0, dice: null, over: false, said: "", log: [], who: [...names.slice(0, climbers).map((name, i) => ({ name, n: i + 1, tint: COUNTERS[i] })), ...some.map((p, i) => ({ ...p, full: p.name, name: p.first, tint: COUNTERS[climbers + i] }))], at: Array(climbers + some.length).fill(0), people: climbers }; drawSnakes().then(() => { const b = content.querySelector(".beetlego button"); if (b) b.focus({ preventScroll: true }); }).catch(() => {}); };
    fill(...title, el("p", {}, "It’s a new board every day, and it’s made out of what’s been going on. ", el("b", {}, "The ladders are good things that have really happened here, and the snakes aren’t.")), pic, el("h3", {}, "How many of you are there?"), group, who, el("div", { className: "row" }, go), key);
    return look();
  }

  const dice = [diePic(6), diePic(1)], says = el("p", { className: "answer snakesaid", role: "status" }), buttons = el("div", { className: "row beetlego" }), names = el("div", { className: "climbers" }), spots = g.at.map(n => squareAt(n));
  const here = () => tab === "snakes" && !chosen && says.isConnected && climbing === g, wait = (ms) => new Promise(done => setTimeout(done, calm ? ms * .6 : ms)), human = (i) => i < g.people, big = (label, onclick) => el("button", { className: "action", onclick }, label);
  const show = () => {
    c.drawImage(under, 0, 0); const crowd = new Map(); g.at.forEach((n, i) => { if (!crowd.has(n)) crowd.set(n, []); crowd.get(n).push(i); });
    [...spots.keys()].sort((a, b) => (a === g.turn) - (b === g.turn)).forEach(i => { if (g.at[i] < 1 && spots[i][0] < 0) return; const with_ = crowd.get(g.at[i]), k = with_.indexOf(i), many = with_.length > 1 && !g.moving; paintClimber(c, g.who[i], spots[i][0] + (many ? (k - (with_.length - 1) / 2) * 25 : 0), spots[i][1] + 6 + (many ? (k % 2) * 14 - 7 : 0), many ? .82 : 1); });
    names.replaceChildren(...g.who.map((p, i) => { const face = el("canvas", { width: 120, height: 120, "aria-hidden": "true" }), k = face.getContext("2d"); k.scale(2, 2); paintClimber(k, p, 30, 28); return el("div", { className: i === g.turn && !g.over ? "lit" : "" }, face, el("span", {}, el("b", {}, p.name), el("small", {}, g.at[i] ? g.at[i] === 64 ? "home" : `on ${g.at[i]}` : "not started"))); }));
    pic.setAttribute("aria-label", `The board. ${g.who.map((p, i) => `${p.name}: ${g.at[i] ? `square ${g.at[i]}` : "not started"}`).join(". ")}`);
  };
  const tell = (text) => { g.said = text; says.textContent = text || "\u00a0"; };
  const keep = (...list) => { const had = buttons.contains(document.activeElement) || document.activeElement === document.body; buttons.replaceChildren(...list); if (had) { const one = buttons.querySelector("button:not(:disabled)"); if (one) one.focus({ preventScroll: true }); } };
  const roll = async () => { if (sound.on && sound.audio) sound.clack(); const end = [1, 2].map(() => 1 + Math.floor(Math.random() * 6)); for (let i = 0; i < (calm ? 0 : 6) && here(); i++) { dice.forEach(p => paintDie(p, 1 + Math.floor(Math.random() * 6), Math.random() * 1.6 - .8)); await wait(55); } dice.forEach((p, i) => paintDie(p, end[i])); return end; };
  /* Along the board a square at a time, and then up or down whatever's there. The game knows where it ends up from the start, in case you go and look at something else. */
  const move = async (n) => {
    const i = g.turn, p = g.who[i], from = g.at[i], land = landsOn(g.board, from + n), you = !p.id && g.people === 1; g.at[i] = land.end; g.dice = null; g.moving = true;
    const what = land.up || land.down; g.said = land.to === 64 ? (you ? "You’re home! You’ve won." : `${p.name} got home first.`) : what ? `${what.text}. ${you ? "You go" : `${p.name} goes`} ${land.up ? "up" : "down"} to ${land.end}.` : `${you ? "You’re" : `${p.name} is`} on ${land.to}.`; g.over = land.to === 64; if (!g.over) g.turn = (i + 1) % g.who.length; g.ready = false;
    const turn = g.turn; g.turn = i;
    try {
      if (!calm) for (let s = from + 1; s <= land.to && here(); s++) { const a = squareAt(s - 1), b = squareAt(s); for (let t = 1; t <= 5; t++) { spots[i] = [a[0] + (b[0] - a[0]) * t / 5, a[1] + (b[1] - a[1]) * t / 5 - Math.sin(t / 5 * Math.PI) * 14]; show(); await wait(26); } if (sound.on && sound.audio) sound.clack(); }
      spots[i] = squareAt(land.to); if (here()) { show(); if (what) { says.textContent = `${what.text}.`; if (sound.on && sound.audio) sound.tone(land.up ? 330 : 440, 0, .5, .12, land.up ? 880 : 110); await wait(500); } }
      if (what && !calm) for (let t = 1; t <= 26 && here(); t++) { const [a, b] = [squareAt(land.to), squareAt(land.end)]; spots[i] = land.up ? [a[0] + (b[0] - a[0]) * t / 26, a[1] + (b[1] - a[1]) * t / 26] : slideAt(what, t / 26, g.board.snakes.indexOf(what)); show(); await wait(26); }
    } finally { spots[i] = squareAt(land.end); g.moving = false; g.turn = turn; }
    if (!here()) return; if (g.over && sound.on && sound.audio) sound.crowd(); tell(g.said); show();
  };
  /* Round the table, until it's one of you. */
  const goRound = async () => {
    if (g.busy) return; g.busy = true; keep(big("Throw the dice", null)); buttons.firstChild.disabled = true;
    try { while (here() && !g.over && !human(g.turn)) { await wait(750); if (!here()) return; const got = await roll(); if (!here()) return; const n = climberPicks(g, g.who[g.turn], got); tell(`${g.who[g.turn].name} threw a ${got[0]} and a ${got[1]}, and has picked the ${n}.`); await wait(900); if (!here()) return; await move(n); } } finally { g.busy = false; }
    if (here()) ask();
  };
  const go = async (n) => { if (g.busy) return; g.busy = true; for (const b of buttons.children) b.setAttribute("aria-disabled", "true"); try { await move(n); await wait(350); } finally { g.busy = false; } if (!here()) return; if (g.over || human(g.turn)) ask(); else goRound(); };
  const shake = async () => { if (g.busy) return; g.busy = true; try { g.dice = await roll(); } finally { g.busy = false; } if (here()) ask(); };
  function ask() {
    if (g.over) return keep(big("Another game", () => { climbing = null; drawSnakes().then(() => { content.scrollTop = 0; }).catch(() => {}); }));
    if (g.dice) return keep(...[...new Set(g.dice)].map(n => { const at = landsOn(g.board, g.at[g.turn] + n); return big(`${cap1(NUMBERED[n])}, to ${at.to === 64 ? "the end" : at.to}`, () => go(n)); }));
    keep(big(g.people > 1 ? `${g.who[g.turn].name}: throw the dice` : "Throw the dice", shake));
  }
  if (g.dice) g.dice.forEach((n, i) => paintDie(dice[i], n));
  fill(...title, pic, says, el("div", { className: "snakethrow" }, dice, buttons), names, el("p", { className: "quiet" }, "Throw two dice, and use one of them. The first one home wins."), key, el("div", { className: "row gap" }, el("button", { className: "link quiet", onclick: () => { climbing = null; drawSnakes().then(() => { content.scrollTop = 0; }).catch(() => {}); } }, "Put it back in the box")));
  tell(g.said || (g.people > 1 ? "The first of you can begin." : "You can go first.")); show(); if (g.busy) { const again = setInterval(() => { if (!here()) return clearInterval(again); if (g.busy) return; clearInterval(again); if (g.over || human(g.turn)) ask(); else goRound(); }, 200); } else if (g.over || human(g.turn)) ask(); else goRound();
}
