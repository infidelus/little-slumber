/* The band on the green, on a summer Sunday, and what happens when you pick up the baton. The rules are in concert.py. */

const CONCERT = { w: 372, h: 286, countIn: 2 };

/* Where the middle of the bandstand is on the map. The band is standing on the same squares in concert.py. */
const standSpot = () => { const g = world.places.green; return [(g.x + (world.places.pond.x < g.x ? 3 : -3) + .5) * CELL, 28.75 * CELL]; };
/* Everybody else stands about anyhow. These five have places. */
function onStage(f, x, y) { const n = state.concert.players.indexOf(f.id), [a, b] = standSpot(); if (n >= 0 && y === 28 && Math.floor(a / CELL) + n - 2 === x) { f.tx = a + (n - 2) * 16; f.ty = b - 3; } }

/* Notes, going up from the bandstand and away over the roofs. */
function bandOnMap(time) {
  if (!state.concert.on || calm || !state.speed) return; const [x, y] = standSpot();
  for (let i = 0; i < 6; i++) { const k = (time / 2600 + i / 6) % 1, a = x + (scatter(i, Math.floor(time / 2600 + i / 6)) - .5) * 78 + Math.sin(k * 7 + i) * 4, b = y - 36 - k * 44; pen.globalAlpha = Math.min(1, 2 - k * 2, k * 5); pen.fillStyle = pen.strokeStyle = "#2c2430"; pen.lineWidth = 1; pen.beginPath(); pen.ellipse(a, b, 2.3, 1.7, -.4, 0, 7); pen.fill(); pen.beginPath(); pen.moveTo(a + 2, b); pen.lineTo(a + 2, b - 7); pen.lineTo(a + 5, b - 5); pen.stroke(); }
  pen.globalAlpha = 1;
}

/* The sound of it from a little way off, when you are only looking at the village. Each tune is played through before the next. */
const drifting = { d: null, day: "", stand: null, until: 0, turn: 0 };
function concertUpdate(s, now) {
  const quiet = !s.concert || !s.concert.on || s.speed === 0 || s.speed > 12 || ["band", "concert", "wireless"].includes(tab);
  if (quiet) { if (drifting.stand) { drifting.stand.stop(); drifting.stand = null; drifting.until = 0; } return; }
  if (drifting.day !== s.date) { drifting.day = s.date; drifting.d = null; drifting.turn = 0; get("concert").then(d => { drifting.d = d; }).catch(() => { drifting.day = ""; }); }
  const d = drifting.d; if (!d || now < drifting.until) return;
  if (drifting.stand) { drifting.stand.stop(); drifting.stand = null; }
  const p = d.programme[drifting.turn % d.programme.length], beat = d.paces[p.pace].beat, once = beat * 32, left = s.concert.left / s.speed - 1, rounds = left > once * 2 ? 2 : left > once ? 1 : 0; if (!rounds) return;
  const stand = drifting.stand = new Bandstand(); stand.out.gain.value = .4;
  for (let i = 0; i < 32 * rounds; i++) for (const n of bandStep(d, [...p.tune], i % 32, Math.floor(i / 32))) stand.note(n, now + .1 + i * beat, beat);
  drifting.until = now + once * rounds + 2; drifting.turn++;
}

/* The backs of everybody's heads, which is what you see when you go to hear a band. */
function drawCrowd(c, d, beat, now) {
  d.crowd.forEach((p, i) => {
    const back = i < 7, x = (back ? 36 : 62) + (i % 7) * 50 + (scatter(i, 3) - .5) * 14, child = p.age < 16, k = child ? .74 : 1, y = (back ? 246 : 276) + (scatter(i, 4) - .5) * 8 + (child ? 8 : 0) - (calm ? 0 : beat * 3 * scatter(i, 5)); c.save(); c.translate(x, y); c.scale(k, k); c.strokeStyle = INK; c.lineWidth = 1.4;
    c.fillStyle = world.coats[p.coat]; c.beginPath(); c.moveTo(-19, 44); c.quadraticCurveTo(-19, 13, 0, 12); c.quadraticCurveTo(19, 13, 19, 44); c.fill(); c.stroke(); const f = figures.get(p.id) || {}; c.fillStyle = p.age > 62 ? "#dcdad4" : f.hair || "#5a3d28"; c.beginPath(); c.arc(0, 1, 12, 0, 7); c.fill(); c.stroke();
    if (p.hat === "a bobble hat") { c.fillStyle = "#c4553f"; c.beginPath(); c.arc(0, -1, 12.6, Math.PI, 0); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#fff"; c.beginPath(); c.arc(0, -15, 4.4, 0, 7); c.fill(); c.stroke(); }
    if (p.hat === "a flat cap") { c.fillStyle = "#5c5548"; c.beginPath(); c.ellipse(0, -6, 14, 7.5, 0, 0, 7); c.fill(); c.stroke(); } if (p.hat === "a straw hat") { c.fillStyle = "#dcb964"; c.beginPath(); c.ellipse(0, -3, 21, 5, 0, 0, 7); c.fill(); c.stroke(); c.beginPath(); c.roundRect(-10, -16, 20, 13, 5); c.fill(); c.stroke(); }
    c.restore();
  });
}

async function drawConcert() {
  const entering = tab !== "concert", d = await get("concert"); tab = "concert"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "The band, on the green"), last = d.last && el("p", { className: "quiet" }, `The last time that you picked up the baton, it was for “${d.last.tune}”, at ${d.last.beats} beats to the minute. ${d.last.report}`);
  const list = el("ol", {}, d.programme.map(p => el("li", {}, p.name, p.own ? ", which is yours" : "")));
  if (!d.on) return fill(back, title, el("p", {}, d.today ? "The bandstand has come out of its van. The band will be on it at three o'clock." : `The band plays on the green on Sunday afternoons in June, July and August, at three o'clock. The next time is ${d.day}.`), last, el("h3", {}, "What they will play"), list, el("p", {}, el("button", { className: "link", onclick: () => drawBand().catch(() => {}) }, d.programme[0].own ? "Write them another tune" : "Write a tune for them")));
  const { w: W, h: H } = CONCERT, total = d.beats + CONCERT.countIn, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench concert", role: "img", "aria-label": `The bandstand, with the band on it, and ${d.there} ${d.there === 1 ? "person" : "people"} listening. You are holding the baton.` }), c = pic.getContext("2d"), began = performance.now();
  let piece = 0, taps = [], stand = null, queue = [], blows = [], puffs = [], sending = false, before = 0;
  const says = el("div", { className: "answer", role: "status" }), say = (...t) => says.replaceChildren(...t.filter(Boolean).map(x => el("p", {}, x))), ready = "They are waiting for you. The first two beats are for nothing, and then they come in.";
  const tunes = el("div", { className: "row asked", role: "group", "aria-label": "Which tune" }), pick = () => tunes.replaceChildren(...d.programme.map((p, i) => el("button", { className: "action plain", "aria-pressed": String(i === piece), onclick: () => { if (taps.length) return; piece = i; pick(); tunes.children[i].focus({ preventScroll: true }); } }, p.name)));
  const hush = () => { if (stand) { const s = stand; stand = null; setTimeout(() => s.stop(), 900); } }, carryOn = () => { if (before) { const speed = before; before = 0; post("speed", { speed }).catch(() => {}); } };
  /* The village waits while you do this, or it would be teatime before the end. */
  const beat = async (when = performance.now()) => {
    if (sending || taps.length >= total) return; const gap = taps.length ? when - taps.at(-1) : 0; if (taps.length && gap < 40) return;
    if (!taps.length) { before = state.speed; if (before) post("speed", { speed: 0 }).catch(() => {}); if (sound.on && sound.audio && sound.audio.state === "running") { stand = new Bandstand(); } }
    taps.push(when); const n = taps.length - CONCERT.countIn - 1; stick.textContent = n >= 0 ? `Beat ${n + 1} of ${d.beats}` : "Beat time";
    if (n < 0) { say(taps.length === 1 ? "One..." : "Two..."); sound.clack(); return; } if (n === 0) say("And they're in. Keep going.");
    // Two notes to a beat. The second has to be guessed at, from how you have been going.
    const lately = taps.slice(-3), half = Math.max(.05, Math.min(.8, (lately.at(-1) - lately[0]) / (lately.length - 1) / 2000)), tune = [...d.programme[piece].tune];
    for (const s of [0, 1]) { const parts = bandStep(d, tune, n * 2 + s, 0); if (stand) for (const p of parts) stand.note(p, stand.a.currentTime + .01 + s * half, half); queue.push([when + s * half * 1000, parts, tune[n * 2 + s]]); }
    if (taps.length < total) return;
    sending = true; hush(); const gaps = taps.slice(1).map((t, i) => Math.max(40, Math.min(30000, Math.round(t - taps[i])))), got = await post("concert", { n: piece, gaps }).catch(() => ({ ok: false, said: "The music has blown away. Try it again." }));
    setTimeout(() => { if (pic.isConnected) sound.crowd(); }, half * 2000 + 300); say(got.ok ? got.verdict : got.said, got.ok ? `That was ${got.beats} beats to the minute.` : null); setTimeout(() => { taps = []; sending = false; stick.textContent = "Beat time"; carryOn(); }, 1200);
  };
  const stick = el("button", { className: "action wide", onpointerdown: (e) => { if (e.button === 0) beat(); }, onkeydown: (e) => { if (e.key !== " " && e.key !== "Enter") return; e.preventDefault(); if (!e.repeat) beat(); }, onkeyup: (e) => { if (e.key === " ") e.preventDefault(); }, onclick: (e) => { if (e.detail === 0) beat(); } }, "Beat time");
  pic.onpointerdown = (e) => { if (e.button === 0) { e.preventDefault(); beat(); } };
  pick(); say(ready); const quiet = el("p", { className: "small quiet" }, "You have the sound turned off, so they are only going through the motions. ", el("button", { className: "link", onclick: () => $("#sound").click() }, "Turn it on"));
  fill(back, title, el("p", { className: "quiet" }, "Press the button in time, or tap the picture, or use the space bar. The band goes at whatever speed you do, and stops if you stop."), tunes, pic, stick, says, quiet, last,
    el("h3", {}, "Who is playing"), d.players.map(p => el("div", { className: "line" }, link(p), `, ${p.part}. ${p.says}`)));
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) { hush(); carryOn(); return; } quiet.hidden = sound.on;
    while (queue.length && queue[0][0] <= now) { const [at, parts, letter] = queue.shift(); for (const n of parts) { blows[n.who] = at; if (n.who === 0 && !n.after || n.wrong) puffs.push({ who: n.who, at, tint: Math.max(0, d.notes.indexOf(letter)), wrong: n.wrong }); } puffs = puffs.slice(-30); }
    if (taps.length && !sending && now - taps.at(-1) > 25000) { taps = []; queue = []; hush(); carryOn(); stick.textContent = "Beat time"; say("The band has put its instruments down. Start again whenever you like."); } else if (taps.length && !sending && now - taps.at(-1) > 3500 && !/looking/.test(says.textContent)) say("Everybody is looking at you.");
    const since = taps.length ? now - taps.at(-1) : 9e9, dip = Math.max(0, 1 - since / 260); drawStanding(c, d, blows, puffs, now);
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = PALETTES[state.season].grass; c.fillRect(0, 188, W, H - 188); drawCrowd(c, d, dip, now);
    // The baton, which is yours.
    const side = taps.length % 2 ? 1 : -1, tilt = calm ? 0 : side * .5 * Math.min(1, since / 200); c.save(); c.translate(W / 2 + 96, H + 6); c.rotate(-.55 + tilt * .5); c.translate(0, dip * 12); c.strokeStyle = INK; c.lineWidth = 5; c.lineCap = "round"; c.beginPath(); c.moveTo(0, -30); c.lineTo(0, -104); c.stroke(); c.strokeStyle = "#fffaf0"; c.lineWidth = 3; c.stroke(); c.fillStyle = "#a9713f"; c.lineWidth = 1.4; c.strokeStyle = INK; c.beginPath(); c.ellipse(0, -30, 5, 9, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#e3b18e"; c.beginPath(); c.roundRect(-10, -24, 21, 34, 9); c.fill(); c.stroke(); c.restore();
    requestAnimationFrame(paint);
  })(began);
}
