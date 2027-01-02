/* The village band. You write the tune, and they play it, each in their own way. band.py knows who they are. */

const STAFF = { w: 372, left: 22, cell: 21.6, row: 14.5, rows: 10, across: 16, gap: 16 }, STANDING = { w: 372, h: 190 };
const NOTETINTS = ["#b8412f", "#cf6a2e", "#d9a02f", "#a3a43a", "#5f8f45", "#3f8a78", "#3d7596", "#4f5fa3", "#79446b", "#a3476f"], NOTEPITCH = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76], NOTENAMES = ["low C", "low D", "low E", "F", "G", "A", "B", "C", "D", "E"];
/* Each half of a bar gets whichever of these agrees with it best. Everything is in C, because it is the only one that they all know. */
const CHORDS = { C: [48, [64, 67, 72]], F: [41, [65, 69, 72]], G: [43, [62, 67, 71]], Am: [45, [64, 69, 72]] };

/* What goes with the tune, worked out half a bar at a time. */
function harmony(tune, notes) {
  let last = -1;
  return [0, 1, 2, 3, 4, 5, 6, 7].map(half => {
    const heard = new Array(12).fill(0); for (let i = 0; i < 4; i++) { const n = notes.indexOf(tune[half * 4 + i]); if (n >= 0) last = n; if (last >= 0) heard[NOTEPITCH[last] % 12] += i ? 1 : 2; }
    const score = ([, trio], name) => trio.reduce((sum, p) => sum + heard[p % 12], 0) + (name === "C" ? half === 7 || half === 0 ? 2.5 : .3 : name === "Am" ? -.5 : 0);
    return Object.keys(CHORDS).reduce((a, b) => score(CHORDS[b], b) > score(CHORDS[a], a) ? b : a);
  });
}

/* Everything that gets played at one step of the tune: who plays it, how high, how long for, how loud, and how late they are. */
function bandStep(d, tune, step, round) {
  const at = (n) => d.notes.indexOf(tune[(n + tune.length) % tune.length]), chords = harmony(tune, d.notes), [root, trio] = CHORDS[chords[Math.floor(step / 4)]], out = [], evening = state.now >= 1260 || state.now < 240;
  const play = (n, pitch, long, loud) => {
    const p = d.players[n]; if (!p) return; const luck = scatter(step + round * 32, n + 60), way = p.way, note = { who: n, part: p.part, pitch, long, loud: loud * ({ kind: .6, grumpy: 1.5, shy: .3 }[way] || 1), late: { nosy: .06, early: -.06, nightowl: evening ? 0 : .06 }[way] || 0 };
    if (way === "dreamy" && luck < .15) return; if (way === "honest" && luck < .07) { note.pitch += 1; note.wrong = true; } if (way === "daring" && step >= 24 && n < 3) note.pitch += 12; out.push(note);
    if (n < 3 && way === "proud" && long > 1.5) { out.unshift({ ...note, pitch: pitch + 2, long: .3, late: 0 }); note.late = .25 * d.paces[0].beat; note.long -= .3; } if (n < 3 && way === "chatty" && long > 1.5) out.push({ ...note, pitch: pitch + 2, long: .5, late: note.late, after: .5 }, { ...note, pitch, long: .5, after: 1 });
  };
  const n = at(step); if (n >= 0) { let long = 1; while (long < 4 && step + long < tune.length && at(step + long) < 0) long++; play(0, NOTEPITCH[n], long, 1); }
  if (step % 2 && step % 8 !== 7) for (const p of trio.slice(0, 2)) play(1, p - 12, .8, .42); if (step % 4 === 0) play(2, step % 8 && chords[step / 4] === chords[step / 4 - 1] ? root - 5 : root, 2.4, 1); if (step % 4 === 0) play(3, step % 8 ? 0 : 1, 1, 1); else if (step === 30 || step === 31) play(3, 0, 1, .7); if (step % 8 === 6 || step === 0) play(4, 96, 3, .7);
  return out;
}

/* The noise it makes. All of the brass goes through one filter, which is the bandstand. */
class Bandstand {
  constructor() { const a = this.a = sound.audio; this.out = a.createGain(); this.out.gain.value = .9; this.brass = a.createBiquadFilter(); this.brass.type = "lowpass"; this.brass.frequency.value = 1500; this.brass.Q.value = .5; this.brass.connect(this.out); this.out.connect(sound.master); }
  stop() { this.out.gain.setTargetAtTime(0, this.a.currentTime, .03); setTimeout(() => this.out.disconnect(), 300); }
  one(pitch, t, long, loud, shape, to, slide = pitch, soft = .02) { const o = this.a.createOscillator(), g = this.a.createGain(); o.type = shape; o.frequency.setValueAtTime(pitch, t); if (slide !== pitch) o.frequency.exponentialRampToValueAtTime(slide, t + long); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(loud, t + soft); g.gain.setValueAtTime(loud * .8, t + Math.max(soft, long * .7)); g.gain.exponentialRampToValueAtTime(.0004, t + long); o.connect(g).connect(to); o.start(t); o.stop(t + long + .03); }
  note(n, when, beat) {
    const t = Math.max(this.a.currentTime + .005, when + n.late + (n.after || 0) * beat), f = 440 * 2 ** ((n.pitch - 69) / 12), long = Math.max(.07, n.long * beat * .95);
    if (n.part === "drum") return n.pitch ? this.one(105, t, .22, .5 * n.loud, "sine", this.out, 42, .004) : [820, 1130, 1490].forEach(p => this.one(p + Math.random() * 90, t, .06, .05 * n.loud, "square", this.brass, 300, .002));
    if (n.part === "triangle") return [2093, 4980, 7340].forEach((p, i) => this.one(p, t, .7 - i * .15, .035 * n.loud / (i + 1), "sine", this.out, p, .003));
    const loud = { cornet: .1, horn: .06, euphonium: .15 }[n.part] * n.loud; this.one(f, t, long, loud, "sawtooth", this.brass, f, .03); this.one(f, t, long, loud * .8, "triangle", this.out, f, .025);
  }
}

/* What they are holding, drawn in front of them. */
function drawInstrument(c, part, x, y, blow) {
  c.save(); c.translate(x, y); c.strokeStyle = INK; c.lineWidth = 1.1; const brass = "#e0ae4d", bell = (bx, by, r, turn) => { c.save(); c.translate(bx, by); c.rotate(turn); c.fillStyle = brass; c.beginPath(); c.moveTo(-2, 0); c.quadraticCurveTo(-3, -9, -r, -13); c.lineTo(r, -13); c.quadraticCurveTo(3, -9, 2, 0); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#8a6224"; c.beginPath(); c.ellipse(0, -13, r, 2, 0, 0, 7); c.fill(); c.stroke(); c.restore(); }, tube = (path, w) => { c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = w + 1.8; c.stroke(path); c.strokeStyle = brass; c.lineWidth = w; c.stroke(path); c.strokeStyle = INK; c.lineWidth = 1.1; };
  if (part === "cornet") { tube(new Path2D("M0 -32L14 -32M4 -32Q4 -26 9 -26Q14 -26 14 -32"), 2); bell(13, -32, 6, Math.PI / 2 - blow * .12); }
  if (part === "horn") { tube(new Path2D("M0 -31Q6 -30 7 -22Q8 -11 1 -11Q-6 -11 -5 -20"), 2.6); bell(-5, -18, 7, -.35 - blow * .1); }
  if (part === "euphonium") { tube(new Path2D("M1 -31Q9 -31 10 -18Q10 -4 1 -4Q-9 -4 -8 -18"), 4); tube(new Path2D("M4 -24L4 -10M0 -22L0 -10"), 1.8); bell(-8, -16, 11, -.2 - blow * .08); }
  if (part === "drum") { c.fillStyle = "#b8412f"; c.beginPath(); c.ellipse(0, -13, 16, 16, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#f4ead0"; c.beginPath(); c.ellipse(0, -13, 12.5, 12.5, 0, 0, 7); c.fill(); c.stroke(); const s = blow * 7; c.lineWidth = 2; c.strokeStyle = "#8a6224"; c.beginPath(); c.moveTo(20, -27); c.lineTo(11 - s, -18 + s * .4); c.stroke(); c.fillStyle = "#f4ead0"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.arc(10 - s, -17 + s * .4, 3.2, 0, 7); c.fill(); c.stroke(); }
  if (part === "triangle") { c.save(); c.translate(9, -32); c.rotate(blow * .25); c.lineWidth = 1; c.beginPath(); c.moveTo(0, -4); c.lineTo(0, 0); c.stroke(); c.lineWidth = 3.4; c.beginPath(); c.moveTo(1, 0); c.lineTo(-7, 13); c.lineTo(8, 13); c.lineTo(2, 2); c.stroke(); c.strokeStyle = "#dfe4e6"; c.lineWidth = 1.8; c.stroke(); c.restore(); c.strokeStyle = "#dfe4e6"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(-4, -16); c.lineTo(5 + blow * 3, -23); c.stroke(); }
  c.restore();
}

function drawStanding(c, d, blows, puffs, now) {
  const { w: W, h: H } = STANDING, green = PALETTES[state.season].grass, night = darkness(); c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = night > .5 ? "#1d2a4a" : "#a9d3e6"; c.fillRect(0, 0, W, 110); c.fillStyle = state.snow > 2 ? "#eef3f6" : green; c.beginPath(); c.moveTo(0, 104); c.quadraticCurveTo(W / 2, 88, W, 104); c.lineTo(W, H); c.lineTo(0, H); c.fill();
  c.strokeStyle = INK; c.lineWidth = 1.3; c.fillStyle = night > .5 ? "#3a4260" : "#dfeaf0"; c.fillRect(26, 40, 320, 100);
  for (const x of [26, 132, 236, 342]) { c.fillStyle = "#f1e8d2"; c.fillRect(x - 3, 38, 7, 118); c.strokeRect(x - 3, 38, 7, 118); }
  c.fillStyle = "#3f7a63"; c.beginPath(); c.moveTo(8, 42); c.quadraticCurveTo(100, 30, 150, 8); c.lineTo(222, 8); c.quadraticCurveTo(272, 30, 364, 42); c.closePath(); c.fill(); c.stroke(); for (let i = 0; i < 22; i++) { c.fillStyle = i % 2 ? "#f1e8d2" : "#b8412f"; c.beginPath(); c.arc(8 + i * 16.2 + 8, 42, 8, 0, Math.PI); c.fill(); c.stroke(); }
  c.fillStyle = "#a9713f"; c.fillRect(14, 150, 344, 14); c.strokeRect(14, 150, 344, 14); c.fillStyle = "#8a5a35"; c.fillRect(20, 164, 332, 12); c.strokeRect(20, 164, 332, 12);
  const old = pen; pen = c;
  try { d.players.forEach((p, i) => { const x = 62 + i * 62, blow = calm ? 0 : Math.max(0, 1 - (now - (blows[i] || -9e9)) / 220), y = 151 - blow * 2; c.save(); c.translate(x, y); c.scale(2.7, 2.7); drawFigure({ ...sitter(p), hat: p.hat }, 0); c.restore(); drawInstrument(c, p.part, x, y - 6, blow); }); } finally { pen = old; }
  c.font = "13px Alegreya, serif"; c.textAlign = "center"; c.fillStyle = "#f8efd8"; d.players.forEach((p, i) => { c.lineWidth = 3; c.strokeStyle = "#5a371f"; c.strokeText(p.first, 62 + i * 62, 173); c.fillText(p.first, 62 + i * 62, 173); });
  for (const f of puffs) { const k = (now - f.at) / 1500; if (k < 0 || k > 1) continue; const x = 62 + f.who * 62 + 10 + Math.sin(k * 6 + f.at) * 5, y = 104 - k * 74; c.globalAlpha = Math.min(1, 2 - k * 2); c.fillStyle = f.wrong ? "#7a7f86" : NOTETINTS[f.tint % 10]; c.strokeStyle = INK; c.lineWidth = .8; c.beginPath(); c.ellipse(x, y, 4, 3, -.4, 0, 7); c.fill(); c.stroke(); c.lineWidth = 1.5; c.beginPath(); c.moveTo(x + 3.4, y - 1); c.lineTo(x + 3.4, y - 13); c.stroke(); c.globalAlpha = 1; }
  if (night > .5) { c.fillStyle = "rgba(255,205,120,.14)"; c.fillRect(26, 42, 320, 108); }
}

async function drawBand() {
  const entering = tab !== "band"; let d = await get("band"); tab = "band"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  let tune = [...d.tune], pace = d.pace, going = null, cursor = [0, 4], keys = false, held = null, saving = null, blows = [], puffs = [];
  const S = STAFF, tall = S.row * S.rows, H = tall * 2 + S.gap + 8, bandPic = el("canvas", { width: STANDING.w * 2, height: STANDING.h * 2, className: "bench", role: "img" }), pic = el("canvas", { width: S.w * 2, height: H * 2, className: "bench staff", role: "application", tabIndex: 0, "aria-label": "The tune. The arrow keys move about, and the space bar puts a note in or takes it out." }), c = pic.getContext("2d"), bc = bandPic.getContext("2d"), began = performance.now();
  bandPic.setAttribute("aria-label", `The bandstand, with ${d.players.map(p => `${p.name} on the ${p.part}`).join(", ")}`);
  const says = el("p", { className: "answer", role: "status", hidden: true }), tell = (t) => { says.textContent = t; says.hidden = !t; }, live = el("p", { className: "unheard", role: "status" }), written = el("input", { type: "text", maxLength: 60, spellcheck: false, autocomplete: "off", "aria-label": "The tune, as letters" }), called = el("input", { type: "text", maxLength: d.longest, autocomplete: "off", "aria-label": "What the tune is called", value: d.chosen ? d.chosen.name : "", placeholder: d.names[Math.floor(Math.random() * d.names.length)] });
  const same = () => d.chosen && d.chosen.tune === tune.join("") && d.chosen.pace === pace, mine = el("p", { className: "quiet gap" });
  const keep = () => { clearTimeout(saving); saving = setTimeout(() => { post("band", { do: "keep", tune: tune.join(""), pace }).catch(() => {}); }, 700); };
  const changed = (save = true) => { if (document.activeElement !== written) written.value = tune.join(""); mine.textContent = !d.chosen ? "The village has no tune of its own yet. If you choose one, it will be on the wireless." : same() ? `This is the village tune, “${d.chosen.name}”. You can hear it on the wireless, before The Lane, and on the green on summer Sundays.` : `The village tune is “${d.chosen.name}”. This isn't it.`; if (save) keep(); };
  const put = (step, row, on) => { const note = d.notes[row]; if (on === undefined) on = tune[step] !== note; tune[step] = on ? note : "."; if (on && !going) ping(row); changed(); return on; };
  const ping = (row) => { if (sound.on && sound.audio) { const f = 440 * 2 ** ((NOTEPITCH[row] - 69) / 12); sound.tone(f, 0, .3, .07, f, "triangle"); }; };
  const cellAt = (e) => { const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) * S.w / r.width, y = (e.clientY - r.top) * H / r.height, strip = y > tall + S.gap / 2 + 4 ? 1 : 0, col = Math.max(0, Math.min(15, Math.floor((x - S.left) / S.cell))), up = Math.floor((y - 4 - strip * (tall + S.gap)) / S.row); return [strip * 16 + col, S.rows - 1 - Math.max(0, Math.min(S.rows - 1, up))]; };
  pic.onpointerdown = (e) => { keys = false; const [s, r] = cellAt(e); cursor = [s, r]; const before = [...tune]; held = [s, put(s, r), before]; try { pic.setPointerCapture(e.pointerId); } catch { /* it had gone by then */ } };
  pic.onpointermove = (e) => { if (!held) return; const [s, r] = cellAt(e); if (s === cursor[0] && r === cursor[1]) return; cursor = [s, r]; if (s === held[0] && !held[1]) return; if (held[1] ? tune[s] !== d.notes[r] : tune[s] !== ".") put(s, r, held[1]); }; pic.onpointerup = () => { held = null; };
  pic.onpointercancel = () => { if (held) { tune = held[2]; changed(); } held = null; };          // they were only scrolling
  pic.onkeydown = (e) => { const move = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key]; if (!move && e.key !== " " && e.key !== "Enter") return; e.preventDefault(); keys = true; if (move) cursor = [(cursor[0] + move[0] + 32) % 32, Math.max(0, Math.min(9, cursor[1] + move[1]))]; else put(...cursor); const [s, r] = cursor; live.textContent = `Bar ${Math.floor(s / 8) + 1}, step ${s % 8 + 1}, ${NOTENAMES[r]}, ${tune[s] === d.notes[r] ? "on" : tune[s] === "." ? "nothing here" : `${NOTENAMES[d.notes.indexOf(tune[s])]} is here`}`; };
  pic.onblur = () => { keys = false; };
  const button = (label, onclick, plain = true) => el("button", { className: `action${plain ? " plain" : ""}`, onclick }, label), stop = () => { if (going && going.stand) going.stand.stop(); going = null; go.textContent = "Strike up"; };
  const start = () => { going = { step: 0, round: 0, next: 0, shown: -1, clock: null, queue: [] }; go.textContent = "Stop"; }, go = button("Strike up", () => going ? stop() : start(), false);
  const load = (t) => { tune = [...t]; tell(""); changed(); }, paces = el("div", { className: "row", role: "group", "aria-label": "How fast" }), showPaces = () => paces.replaceChildren(...d.paces.map((p, i) => el("button", { className: "action plain", "aria-pressed": String(i === pace), onclick: () => { pace = i; for (const [n, b] of [...paces.children].entries()) b.setAttribute("aria-pressed", String(n === pace)); changed(); } }, p.name)));
  /* Something out of nothing. It wanders about, mostly by steps, does the first bar twice, and goes home at the end. */
  const invent = () => {
    const bar = (from) => { const shape = ["x.x.x.x.", "x..xx.x.", "x.xxx.x.", "x.x.x...", "xxx.x.x."][Math.floor(Math.random() * 5)]; let at = from; return [...shape].map(s => { if (s === ".") return "."; const note = d.notes[at], hop = [-2, -1, -1, 1, 1, 2][Math.floor(Math.random() * 6)]; at = at + hop < 0 || at + hop > 9 ? at - hop : at + hop; return note; }); };
    const first = bar([2, 4, 7][Math.floor(Math.random() * 3)]), end = [["G", ".", "E", ".", "D", ".", "C", "."], ["E", ".", "D", ".", "C", ".", ".", "."], ["B", ".", "A", "B", "c", ".", ".", "."]][Math.floor(Math.random() * 3)]; load([...first, ...bar(4), ...first, ...end]);
  };
  written.oninput = () => { const t = written.value.replace(/\s/g, ""); if (t.length === d.steps && [...t].every(n => n === "." || d.notes.includes(n))) { tune = [...t]; tell(""); changed(); } }; written.onblur = () => { const t = written.value.replace(/\s/g, ""); if (t !== tune.join("")) tell("The band can’t read that. It should be thirty-two letters from C to e, with full stops for the gaps."); changed(false); };
  const choose = async () => { clearTimeout(saving); const got = await post("band", { do: "choose", tune: tune.join(""), pace, name: called.value.trim() || called.placeholder }).catch(() => ({ ok: false, said: "Somebody has dropped the music. Try again." })); if (got.ok) { d = { ...got, players: d.players }; called.value = d.chosen.name; } tell(got.ok ? `“${d.chosen.name}” is the village tune now. It will be on the wireless, before The Lane.` : got.said); changed(false); };

  function drawStaff(now) {
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#f4ead0"; c.fillRect(0, 0, S.w, H); c.textAlign = "center"; c.font = "12px Alegreya, serif"; const step = going && going.shown >= 0 ? going.shown : -1;
    for (let strip = 0; strip < 2; strip++) {
      const top = 4 + strip * (tall + S.gap); for (let r = 0; r < 10; r++) { const y = top + (9 - r) * S.row; c.fillStyle = r % 2 ? "#ece0c0" : "#f7f0dc"; c.fillRect(S.left, y, S.cell * 16, S.row); c.fillStyle = NOTETINTS[r]; c.fillText(d.notes[r].toUpperCase(), 11, y + 11); }
      for (let i = 0; i <= 16; i++) { c.strokeStyle = i % 8 ? i % 2 ? "#00000012" : "#00000026" : "#5a371f"; c.lineWidth = i % 8 ? 1 : 1.6; c.beginPath(); c.moveTo(S.left + i * S.cell, top); c.lineTo(S.left + i * S.cell, top + tall); c.stroke(); }
      if (step >= 0 && Math.floor(step / 16) === strip) { c.fillStyle = "#e0ae4d66"; c.fillRect(S.left + (step % 16) * S.cell, top, S.cell, tall); }
    }
    tune.forEach((n, s) => { const r = d.notes.indexOf(n); if (r < 0) return; let long = 1; while (long < 4 && s % 16 + long < 16 && tune[s + long] === ".") long++; const x = S.left + (s % 16) * S.cell, y = 4 + Math.floor(s / 16) * (tall + S.gap) + (9 - r) * S.row; c.fillStyle = NOTETINTS[r] + "55"; c.beginPath(); c.roundRect(x + 2, y + 4, long * S.cell - 5, S.row - 8, 3); c.fill(); c.fillStyle = NOTETINTS[r]; c.strokeStyle = INK; c.lineWidth = s === step ? 2 : 1; c.beginPath(); c.roundRect(x + 2, y + 1, S.cell - 4, S.row - 2, 5); c.fill(); c.stroke(); });
    if (keys) { const [s, r] = cursor; c.strokeStyle = "#1b1b1b"; c.lineWidth = 2.4; c.strokeRect(S.left + (s % 16) * S.cell, 4 + Math.floor(s / 16) * (tall + S.gap) + (9 - r) * S.row, S.cell, S.row); }
  }
  /* The next few notes are handed out a little early, so that nobody is late except on purpose. */
  function conduct(now) {
    const ear = Boolean(sound.on && sound.audio && sound.audio.state === "running" && !document.hidden); if (ear !== Boolean(going.stand)) { if (going.stand) going.stand.stop(); going.stand = ear ? new Bandstand() : null; going.clock = null; }
    const time = going.stand ? sound.audio.currentTime : now / 1000, beat = d.paces[pace].beat; if (going.clock === null || time - going.next > .5) { going.clock = 0; going.next = time + .25; going.queue = []; }
    while (going.next < time + .2) { const parts = bandStep(d, tune, going.step, going.round); if (going.stand) for (const n of parts) going.stand.note(n, going.next, beat); going.queue.push([going.next, going.step, parts]); going.next += beat; if (++going.step === 32) { going.step = 0; going.round++; } }
    while (going.queue.length && going.queue[0][0] <= time) { const [, step, parts] = going.queue.shift(); going.shown = step; for (const n of parts) { blows[n.who] = now + n.late * 1000; if (n.who === 0 && !n.after || n.wrong) puffs.push({ who: n.who, at: now, tint: Math.max(0, d.notes.indexOf(tune[step])), wrong: n.wrong }); } if (puffs.length > 30) puffs = puffs.slice(-30); }
  }
  showPaces(); changed(false);
  const quiet = el("p", { className: "small quiet" }, "You have the sound turned off, so they are only going through the motions. ", el("button", { className: "link", onclick: () => $("#sound").click() }, "Turn it on"));
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The village band"), el("p", { className: "quiet" }, "Click on the music to put a note in, and again to take it out. They will play whatever you write, over and over, until somebody stops them."),
    bandPic, pic, live, el("div", { className: "row" }, go, button("Make one up", invent), button("Rub it out", () => load(".".repeat(32)))), quiet, paces, says, mine,
    el("div", { className: "row naming" }, called, button("Make it the village tune", choose)),
    el("h3", {}, "Who is in it"), d.players.map(p => el("div", { className: "line withface" }, facesIn({ who: [p.id] }), el("div", {}, link(p), `, ${p.part}. ${p.says}`))),
    el("h3", {}, "Some to start with"), el("div", { className: "row" }, d.tunes.map(t => button(t.name, () => load(t.tune)))),
    el("h3", {}, "To send to somebody else"), el("p", {}, "This is the same tune, in letters. Copy it out for a friend, or put one of theirs in here."), written);
  (function paint(now) { if (!pic.isConnected && now - began > 1000) { if (going) stop(); return; } quiet.hidden = sound.on; if (going) conduct(now); drawStaff(now); drawStanding(bc, d, blows, puffs, now); requestAnimationFrame(paint); })(began);
}
