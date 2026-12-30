/* A beetle drive, at the village hall (see slumber/beetle.py). Everything that's thrown is thrown here. */
"use strict";

let drive = null, beetleLook = { colour: 0, pattern: 0, people: 1 }, driveBusy = false;       // the game that's on, if there is one, and what you asked for the last time
const BEETLE_BITS = { 1: ["the body", 1, 1], 2: ["the head", 1, 1], 3: ["two legs", 3, 2], 4: ["the eyes", 1, 2], 5: ["the feelers", 1, 2], 6: ["the tail", 1, 1] };     // what it is, how many of them there are, and what each one is worth
const BEETLE_COLOURS = [["red", "#c4453a"], ["blue", "#4b7fb0"], ["green", "#5f9a52"], ["yellow", "#e0ae4d"], ["purple", "#8a5a94"], ["black", "#4a4640"]], BEETLE_PATTERNS = ["spots", "stripes", "hearts", "plain"];
const COAT_BEETLES = { red: 0, blue: 1, green: 2, mustard: 3, plum: 4, grey: 5 };
const newBeetle = () => ({ 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0 });
const beetleWorth = (b) => Object.entries(BEETLE_BITS).reduce((n, [k, [, , worth]]) => n + b[k] * worth, 0);
const beetleDone = (b) => beetleWorth(b) === 13;
/* You can't have legs without a body to put them on, or eyes without a head. */
const canUse = (b, n) => b[n] < BEETLE_BITS[n][1] && (n === 1 || b[1] > 0) && (n < 4 || n > 5 || b[2] > 0);

/* Seen from above, with its head at the top. The middle of the body is at (0, 0). */
function paintBeetle(c, b, p, time = 0) {
  const colour = BEETLE_COLOURS[p.colour][1], go = (n) => time && !calm ? Math.sin(time / 90 + n * 2.1) * 3 : 0; c.save(); c.lineCap = c.lineJoin = "round"; c.strokeStyle = INK; c.lineWidth = 2.6; if (p.way === "shy") c.scale(.86, .86); if (p.way === "dreamy") c.rotate(.12);
  for (let i = 0; i < b[3]; i++) for (const s of [-1, 1]) { const y = -8 + i * 13, k = go(i + s); c.beginPath(); c.moveTo(s * 19, y); c.lineTo(s * 33, y - 5 + i * 4 + k); c.lineTo(s * 38, y + 4 + i * 5 + k); c.stroke(); }
  if (b[6]) { c.beginPath(); c.moveTo(0, 28); c.quadraticCurveTo(12 + go(1), 34, 2, 40); c.quadraticCurveTo(-7, 45, 4 + go(2), 50); c.stroke(); }
  if (b[2]) { if (b[5]) for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 5, -40); c.quadraticCurveTo(s * 8, -56, s * 19 + go(s), -56); c.stroke(); c.fillStyle = colour; c.beginPath(); c.arc(s * 19 + go(s), -56, 3, 0, 7); c.fill(); c.stroke(); }
    c.fillStyle = "#4a4640"; c.beginPath(); c.arc(0, -31, 13, 0, 7); c.fill(); c.stroke(); }
  if (b[1]) { c.fillStyle = colour; c.beginPath(); c.ellipse(0, 3, 22, 27, 0, 0, 7); c.fill(); c.save(); c.clip(); c.fillStyle = p.colour === 5 ? "#e8dfc8" : "#33291f";
    if (p.pattern === 0) for (const [x, y] of [[-11, -8], [11, -8], [-12, 8], [12, 8], [-7, 21], [7, 21]]) { c.beginPath(); c.arc(x, y, 4.2, 0, 7); c.fill(); }
    if (p.pattern === 1) for (const y of [-14, -1, 12]) c.fillRect(-24, y, 48, 5.5);
    if (p.pattern === 2) for (const [x, y] of [[-10, -6], [10, -6], [-9, 13], [9, 13]]) { c.beginPath(); c.moveTo(x, y + 6); c.bezierCurveTo(x - 9, y - 1, x - 5, y - 7, x, y - 2.500); c.bezierCurveTo(x + 5, y - 7, x + 9, y - 1, x, y + 6); c.fill(); }
    c.restore(); c.beginPath(); c.ellipse(0, 3, 22, 27, 0, 0, 7); c.stroke(); c.beginPath(); c.moveTo(0, -23); c.lineTo(0, 30); c.stroke(); }
  if (b[4]) for (const s of [-1, 1]) { c.fillStyle = "#fffaf0"; c.beginPath(); c.arc(s * 6, -34, 5, 0, 7); c.fill(); c.lineWidth = 1.6; c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(s * 6 + (p.way === "nosy" ? s * 2 : 0), -34 + (p.way === "dreamy" ? -2 : p.way === "shy" ? 2 : 0), 2, 0, 7); c.fill(); if (p.way === "grumpy") { c.lineWidth = 2.4; c.strokeStyle = "#fffaf0"; c.beginPath(); c.moveTo(s * 11, -43); c.lineTo(s * 3, -39); c.stroke(); c.strokeStyle = INK; } c.lineWidth = 2.6; }
  if (p.way === "proud" && beetleDone(b)) { c.fillStyle = "#e0ae4d"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(-9, -43); c.lineTo(-11, -54); c.lineTo(-4, -49); c.lineTo(0, -57); c.lineTo(4, -49); c.lineTo(11, -54); c.lineTo(9, -43); c.closePath(); c.fill(); c.stroke(); }
  c.restore();
}
/* One person's piece of paper. */
function beetlePaper(c, b, p, lit, time = 0) {
  c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = lit ? "#fffaf0" : "#ece2c8"; c.fillRect(0, 0, 180, 130); c.strokeStyle = "#cfe0e4"; c.lineWidth = 1; for (let y = 16; y < 130; y += 14) { c.beginPath(); c.moveTo(0, y); c.lineTo(180, y); c.stroke(); }
  if (p.id) { const mine = state.you; state.you = null; try { bustOf(c, { ...coloursOf(Number(p.id.slice(1))), ...p, seed: .5, x: 0, y: 0, moving: false }, 25, 124, 4); } finally { state.you = mine; } } else { c.save(); c.translate(24, 108); c.rotate(-.7); c.fillStyle = BEETLE_COLOURS[p.colour][1]; c.strokeStyle = INK; c.lineWidth = 1.6; c.fillRect(-19, -4, 30, 8); c.strokeRect(-19, -4, 30, 8); c.fillStyle = "#f0cfae"; c.beginPath(); c.moveTo(11, -4); c.lineTo(21, 0); c.lineTo(11, 4); c.closePath(); c.fill(); c.stroke(); c.restore(); }
  c.save(); c.translate(98, 68); paintBeetle(c, b, p, time); c.restore();
}
function diePic(n) { const pic = el("canvas", { width: 128, height: 128, "aria-hidden": "true" }); paintDie(pic, n); return pic; }
function paintDie(pic, n, turn = 0) {
  const c = pic.getContext("2d"); c.setTransform(2, 0, 0, 2, 0, 0); c.clearRect(0, 0, 64, 64); c.translate(32, 32); c.rotate(turn); c.fillStyle = "#fffaf0"; c.strokeStyle = INK; c.lineWidth = 2.4; c.beginPath(); c.roundRect(-22, -22, 44, 44, 9); c.fill(); c.stroke(); c.fillStyle = "#c4453a";
  const at = [[], [[0, 0]], [[-1, -1], [1, 1]], [[-1, -1], [0, 0], [1, 1]], [[-1, -1], [1, 1], [-1, 1], [1, -1]], [[-1, -1], [1, 1], [-1, 1], [1, -1], [0, 0]], [[-1, -1], [1, 1], [-1, 1], [1, -1], [-1, 0], [1, 0]]][n]; for (const [x, y] of at) { c.beginPath(); c.arc(x * 12, y * 12, n === 1 ? 6 : 4.4, 0, 7); c.fill(); }
}
/* Somebody sensible does whichever is worth more. Somebody dreamy does whichever they saw first. */
const beetleChoice = (p, can) => p.way === "dreamy" ? can[0] : can.slice().sort((a, b) => (b < 3) - (a < 3) || BEETLE_BITS[b][2] - BEETLE_BITS[a][2] || a - b)[0];

function sitDown(d) {
  const people = beetleLook.people, others = d.here.slice(0, 4 - people), taken = beetleLook.colour, names = ["You", "The second of you", "The third of you", "The fourth of you"];
  drive = { round: 1, rounds: d.rounds, turn: 0, over: false, said: "", people, total: Array(people + others.length).fill(0), beetles: Array.from({ length: people + others.length }, newBeetle),
    who: [...Array.from({ length: people }, (_, i) => ({ name: people > 1 && !i ? "The first of you" : names[i], colour: (taken + i) % 6, pattern: (beetleLook.pattern + i) % 4, way: "" })), ...others.map(p => ({ ...p, full: p.name, name: p.first, colour: COAT_BEETLES[p.coat] || 0, pattern: Number(p.id.slice(1)) % 4 }))], dice: null };
}

async function drawBeetle(said = "") {
  const d = await get("beetle"), entering = tab !== "beetle"; tab = "beetle"; chosen = null; if (entering) { content.scrollTop = 0; driveBusy = false; } for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const title = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The beetle drive")];
  const rules = el("details", { className: "gap" }, el("summary", {}, "How to play"), el("ul", {}, ["Shake two dice, and use one of them. Each number is a different piece of the beetle.", "You need a body before you can have anything else, and a head before you can have eyes or feelers.", "Whoever finishes first shouts “Beetle!”, and everybody has to stop.", `A whole beetle is worth ${d.whole}. Legs come in twos, and so do eyes and feelers. After ${NUMBERED[d.rounds]} beetles, add them up.`].map(line => el("li", {}, line))));
  if (!drive) {
    const pick = (label, key, list, show) => { const group = el("div", { className: "row chapters", role: "group", "aria-label": label }, list.map((name, i) => { const n = key === "people" ? i + 1 : i; return el("button", { className: "action plain small", "aria-pressed": String(beetleLook[key] === n), onclick: (e) => { beetleLook[key] = n; for (const b of group.children) b.setAttribute("aria-pressed", String(b === e.currentTarget)); look(); } }, show ? show(i) : null, name); })); return group; };
    const swatch = (i) => { const s = el("span", { className: "beetleswatch" }); s.style.backgroundColor = BEETLE_COLOURS[i][1]; return s; };
    const pic = el("canvas", { width: 744, height: 300, className: "bench", role: "img", "aria-label": "Your beetle, when it’s finished" }), who = el("p"), go = el("button", { className: "action", onclick: async () => { sitDown(d); await drawBeetle(); const next = content.querySelector(".beetlego button"); if (next) next.focus({ preventScroll: true }); } }, "Sit down");
    const whole = { 1: 1, 2: 1, 3: 3, 4: 1, 5: 1, 6: 1 }, look = () => { const c = pic.getContext("2d"); c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#fffaf0"; c.fillRect(0, 0, 372, 150); c.strokeStyle = "#cfe0e4"; for (let y = 14; y < 150; y += 14) { c.beginPath(); c.moveTo(0, y); c.lineTo(372, y); c.stroke(); } c.translate(186, 78); c.scale(1.2, 1.2); paintBeetle(c, whole, { ...beetleLook, way: "" });
      const others = d.here.slice(0, 4 - beetleLook.people), enough = beetleLook.people + others.length > 1; go.disabled = !enough; who.replaceChildren(...(others.length ? [others.length > 1 ? "At your table: " : "At your table there’s ", ...listed(others), "."] : [enough ? "That’s the whole table." : "Everybody’s asleep. You’ll need somebody to play with."])); };
    fill(...title, said ? el("p", { className: "answer", role: "status" }, said) : null, el("p", {}, "There’s one at the hall, with sandwiches. ", el("b", {}, "Shake the dice, and draw a beetle a piece at a time."), ` Today’s prize is ${d.prize}.`), pic,
      el("h3", {}, "How many of you are there?"), pick("How many of you there are", "people", ["Just me", "Two", "Three", "Four"]), el("h3", {}, "Your beetle"), pick("Colour", "colour", BEETLE_COLOURS.map(([n]) => cap1(n)), swatch), pick("Pattern", "pattern", BEETLE_PATTERNS.map(cap1)), who, el("div", { className: "row" }, go), rules,
      d.played ? el("p", { className: "quiet gap" }, `You’ve been to ${d.played === 1 ? "one" : NUMBERED[d.played] || d.played}, and won ${d.won ? NUMBERED[d.won] || d.won : "none of them"}. Your best score is ${d.best}, out of ${d.rounds * d.whole}.`) : null);
    return look();
  }
  const g = drive, dice = [diePic(6), diePic(5)], says = el("p", { className: "answer beetlesaid", role: "status" }), buttons = el("div", { className: "row beetlego" }), head = el("p", { className: "quiet" });
  const papers = g.who.map((p, i) => { const pic = el("canvas", { width: 360, height: 260, role: "img" }), name = el("b", {}, p.name), sum = el("small"); return { pic, sum, box: el("div", { className: "beetlepaper" }, pic, el("span", {}, name, sum)) }; });
  const here = () => tab === "beetle" && !chosen && says.isConnected && drive === g;
  const wait = (ms) => new Promise(done => setTimeout(done, calm ? ms * .7 : ms));
  const show = (time = 0) => { papers.forEach((q, i) => { const b = g.beetles[i], lit = i === g.turn && !g.over && !g.stopped; beetlePaper(q.pic.getContext("2d"), b, g.who[i], lit || beetleDone(b), beetleDone(b) ? time : 0); q.box.classList.toggle("lit", lit); q.pic.setAttribute("aria-label", `${g.who[i].name}: ${Object.entries(BEETLE_BITS).filter(([k]) => b[k]).map(([k, [name]]) => k === "3" ? `${NUMBERED[b[3] * 2]} legs` : name).join(", ") || "nothing yet"}`); q.sum.textContent = `${beetleWorth(b)} this time, ${g.total[i]} so far`; }); head.textContent = g.over ? "That’s the end of the evening." : `Beetle ${NUMBERED[g.round]} of ${NUMBERED[g.rounds]}.`; };
  const tell = (text) => { g.said = text; says.textContent = text || "\u00a0"; };
  const keep = (...list) => { const had = buttons.contains(document.activeElement) || document.activeElement === document.body; buttons.replaceChildren(...list); if (had) { const one = buttons.querySelector("button:not(:disabled)"); if (one) one.focus({ preventScroll: true }); } };
  const big = (label, onclick) => el("button", { className: "action", onclick }, label);
  const human = (i) => i < g.people;
  const roll = async () => {
    if (sound.on && sound.audio) sound.clack(); const end = [1, 2].map(() => 1 + Math.floor(Math.random() * 6));
    for (let i = 0; i < (calm ? 0 : 6) && here(); i++) { dice.forEach(pic => paintDie(pic, 1 + Math.floor(Math.random() * 6), Math.random() * 1.6 - .8)); await wait(55); }
    dice.forEach((pic, i) => paintDie(pic, end[i])); g.dice = end; return end;
  };
  const put = async (n) => {
    const i = g.turn, p = g.who[i], b = g.beetles[i]; b[n]++; g.dice = null; if (sound.on && sound.audio) sound.snap(); const what = n === 3 ? `${b[3] === 1 ? "two legs" : `${b[3] === 2 ? "four" : "six"} legs now`}` : BEETLE_BITS[n][0]; tell(p.id || g.people > 1 ? `${p.name}: ${what}.` : `You’ve drawn ${n === 3 ? "two legs" : BEETLE_BITS[n][0]}.`); show();
    if (!beetleDone(b)) return true;
    g.stopped = true; g.beetles.forEach((one, k) => { g.total[k] += beetleWorth(one); }); if (sound.on && sound.audio) sound.crowd(); tell(p.id ? `“Beetle!” ${p.name} has finished, and everybody has to put their pencils down.` : g.people > 1 ? `“Beetle!” ${p.name} finished first.` : "“Beetle!” That was you. Everybody’s putting their pencils down.");
    if (g.round === g.rounds) { g.over = true; const got = await post("beetle", { do: "finish", people: g.people, who: g.who.slice(g.people).map(q => q.id), scores: g.total }).catch(() => ({ ok: false, said: "" })); g.end = got.said; } show(); ask(); return false;
  };
  const next = () => { g.turn = (g.turn + 1) % g.who.length; g.dice = null; show(); };
  /* Go round the table until it's somebody's turn who is sitting at the computer. */
  const goRound = async () => {
    if (driveBusy) return; driveBusy = true;
    try { while (here() && !g.stopped && !human(g.turn)) { keep(big("Shake the dice", null)); buttons.firstChild.disabled = true; const p = g.who[g.turn], got = await roll(); if (!here()) return; const can = got.filter(n => canUse(g.beetles[g.turn], n)); if (can.length) { if (!await put(beetleChoice(p, can))) return; } else { g.dice = null; tell(`${p.name} can’t use either of those.`); } await wait(620); if (!here()) return; next(); } }
    finally { driveBusy = false; }
    if (here() && !g.stopped) ask();
  };
  const used = async (n) => { if (driveBusy) return; driveBusy = true; try { if (!await put(n)) return; await wait(450); } finally { driveBusy = false; } if (!here()) return; next(); if (human(g.turn)) ask(); else goRound(); };
  const shake = async () => {
    if (driveBusy) return; driveBusy = true; let can; buttons.firstChild.setAttribute("aria-disabled", "true"); try { can = [...new Set((await roll()).filter(n => canUse(g.beetles[g.turn], n)))]; if (!here()) return; if (!can.length) { g.dice = null; tell(g.beetles[g.turn][1] ? "You can’t use either of those." : "You need a one, for the body, before you can do anything else."); await wait(900); } } finally { driveBusy = false; }
    if (!here()) return; if (can.length === 1) return used(can[0]); if (can.length) return ask(); next(); if (human(g.turn)) ask(); else goRound();
  };
  function ask() {
    if (g.over) return keep(big("Another go", async () => { drive = null; await drawBeetle(); }), el("p", { className: "beetleend" }, g.end || ""));
    if (g.stopped) return keep(big("Next beetle", () => { g.round++; g.beetles = g.beetles.map(newBeetle); g.stopped = false; g.turn = (g.round - 1) % g.who.length; tell(""); show(); if (human(g.turn)) ask(); else goRound(); }));
    if (g.dice) { const can = [...new Set(g.dice.filter(n => canUse(g.beetles[g.turn], n)))]; tell("Which would you like?"); return keep(...can.map(n => big(cap1(BEETLE_BITS[n][0]), () => used(n)))); }
    keep(big(g.people > 1 ? `${g.who[g.turn].name}: shake the dice` : "Shake the dice", shake));
  }
  if (g.dice && (!human(g.turn) || !g.dice.some(n => canUse(g.beetles[g.turn], n)))) g.dice = null; if (g.dice) g.dice.forEach((n, i) => paintDie(dice[i], n));
  fill(...title, head, el("div", { className: "beetletable" }, papers.map(q => q.box)), el("div", { className: "beetledice" }, dice, el("ol", {}, Object.values(BEETLE_BITS).map(([name, many]) => el("li", {}, cap1(name) + (many > 1 ? " (×3)" : ""))))), says, buttons, rules, el("div", { className: "row gap" }, el("button", { className: "link quiet", onclick: async () => { drive = null; await drawBeetle(); } }, "Get up and leave")));
  tell(g.said); show(); if (g.stopped || human(g.turn)) ask(); else goRound();
  const began = performance.now(); if (!calm) requestAnimationFrame(function wriggle(now) { if (!says.isConnected && now - began > 1000) return; if (g.stopped && drive === g) show(now); requestAnimationFrame(wriggle); });
}
