/* The old wireless on the shelf. What is on it comes from wireless.py. The crackle, and getting it in tune, are done here. */
"use strict";

const SET = { w: 372, h: 262, zero: 56, step: 2.6, top: 152, foot: 188 };      // where 0 is on the dial, and how far it is to 1
const SHARPNESS = { clear: 1.2, gone: 4.4 };       // how far off the station you can be before it goes, and before it has gone

/* The records, which are all old enough to belong to everybody. They are written down the way that fiddlers do it: a small
 * letter is an octave higher than a capital, a comma is an octave lower, and a number is how long to hold it. "beat" is the
 * length of a plain note in seconds, "round" is how many notes go by before somebody else comes in, and "rush" is how much
 * faster it has got by the end. */
const AIRS = {
  "Daisy Bell": { beat: .2, abc: "G3 E3 C3 G,3 A,B,C A,2C G,6 D3 G3 E3 C3 A,B,C D2E D5 E FED G2E D2 C4 DE2 CA,2 CA,G,4 G, C2E D2G, C2E DEF GEC D2G, C6" },
  "Greensleeves": { beat: .18, abc: "A c2d e>fe d2B G>AB c2A A>^GA B2^G E2A c2d e>fe d2B G>AB c>BA ^G>^F^G A3 A3 g3 g>fe d2B G>AB c2A A>^GA B2^G E3 g3 g>fe d2B G>AB c>BA ^G>^F^G A3 A3" },
  "Auld Lang Syne": { beat: .34, abc: "C F>FFA G>FGA F>FAc d3 d c>AAF G>FGA F>DDC F3 d c>AAF G>FGd c>AAc d3 f c>AAF G>FGA F>DDC F4" },
  "The Drunken Sailor": { beat: .25, abc: "AA/A/AA/A/ ADFA GG/G/GG/G/ GCEG AA/A/AA/A/ ABcd cAGE D2D2 A2A2 ADFA G2G2 GCEG A2A2 ABcd cAGE D2D2" },
  "Ode to Joy": { beat: .34, abc: "EEFG GFED CCDE E>DD2 EEFG GFED CCDE D>CC2" },
  "Fr\u00e8re Jacques": { beat: .3, round: 8, abc: "CDEC CDEC EFG2 EFG2 G/A/G/F/EC G/A/G/F/EC CG,C2 CG,C2" },
  "London's Burning": { beat: .2, round: 14, abc: "CC F2F2CC F2F2GG A2A2GG A2A2c2 c4c2 c4c_B A2A2c_B A2A2" },
  "Pop Goes the Weasel": { beat: .17, abc: "C2CD2D EGEC2G, C2CD2D E3C3 C2CD2D EGEC3 z4A3D2F E3C3" },      // the wait is the best part
  "In the Hall of the Mountain King": { beat: .2, rush: .62, abc: "A,B,CD ECE2 ^DB,^D2 D_B,D2 A,B,CD ECEA GECE G4 A,B,CD ECE2 ^DB,^D2 D_B,D2 A,B,CD ECEA GECE G4 ABcd ece2 ^dB^d2 d_Bd2 ABcd ecea gece g4" },
  "Three Blind Mice": { beat: .24, box: true, abc: "e3d3 c6 e3d3 c6" },
};
const SCALE = { C: 60, D: 62, E: 64, F: 65, G: 67, A: 69, B: 71 };
function airNotes(name) {
  if (CAROLS[name]) return carolNotes(CAROLS[name].tune).map(([note, beats]) => [Math.round(69 + 12 * Math.log2(PITCH[note] / 440)), beats]);
  if (name === "A Cat") return Array.from({ length: 18 }, (_, i) => [45 + Math.floor(Math.random() * (i % 5 ? 9 : 26)), .6 + Math.random() * 1.6]);
  const notes = [...AIRS[name].abc.matchAll(/([\^_]?)([A-Ga-gz])(,*)(\d*)(\/?)(>?)/g)].map(([, bend, letter, low, long, half]) =>
    [letter === "z" ? null : SCALE[letter.toUpperCase()] + (letter > "Z" ? 12 : 0) - low.length * 12 + (bend === "^" ? 1 : bend === "_" ? -1 : 0), (Number(long) || 1) / (half ? 2 : 1)]);
  [...AIRS[name].abc.matchAll(/[A-Ga-gz],*\d*\/?(>?)/g)].forEach(([, dotted], i) => { if (dotted) { notes[i][1] *= 1.5; notes[i + 1][1] *= .5; } });
  return notes;
}
/* When each note begins, how long it lasts, and how high it is. */
function airTimes(name) {
  const { beat, rush = 0 } = AIRS[name] || CAROLS[name] || { beat: .24 }, notes = airNotes(name), all = notes.reduce((sum, [, beats]) => sum + beats, 0); let done = 0, at = 0;
  return notes.map(([pitch, beats]) => { const long = beats * beat * (1 - rush * done / all), start = at; done += beats; at += long; return [start, long, pitch]; });
}

/* What to do about anything in brackets. The numbers are pitch, when, how long, how loud, and what it slides to. */
const NOISES = [
  [/gate|door\b|floorboard/i, (s) => { s.tone(210, 0, .5, .035, 330, "sawtooth"); s.tone(330, .5, .35, .03, 180, "sawtooth"); s.tone(80, .9, .12, .2, 50); }],
  [/cow/i, (s) => { s.tone(118, 0, .4, .09, 165, "sawtooth"); s.tone(165, .38, 1.1, .09, 112, "sawtooth"); }], [/bell/i, (s) => { for (const at of [0, .16, .34]) s.tone(1750, at, .5, .05); }],
  [/quack|duck/i, (s) => { for (const at of [0, .2, .38]) s.tone(310, at, .13, .06, 215, "sawtooth"); }], [/bleat/i, (s) => { for (let i = 0; i < 9; i++) s.tone(430 - i * 6, i * .07, .06, .05, 390, "sawtooth"); }],
  [/poured/i, (s) => { for (let i = 0; i < 16; i++) s.tone(420 + i * 26 + Math.random() * 90, i * .075, .06, .03, 640 + i * 30); }], [/knock|footsteps|digging/i, (s) => { for (const at of [0, .32, .64]) s.tone(150, at, .09, .22, 60); }],
  [/gull/i, (s) => { for (const at of [0, .5, .85]) s.tone(1500, at, .34, .03, 850, "triangle"); }], [/trumpet/i, (s) => { for (const [at, p] of [[0, 392], [.18, 392], [.36, 523]]) s.tone(p, at, .3, .04, p, "sawtooth"); }],
  [/glass|spoon/i, (s) => { for (const p of [2300, 3100, 2700]) s.tone(p, Math.random() * .2, .3, .03); }], [/ticking/i, (s) => { for (let i = 0; i < 6; i++) s.tone(i % 2 ? 1200 : 1500, i * .5, .03, .06, 700, "triangle"); }],
  [/pips/i, (s) => { for (const at of [0, .3, .6]) s.tone(1000, at, .1, .05); }], [/snor/i, (s) => { for (const at of [0, 1.1]) s.tone(75, at, .7, .1, 130, "sawtooth"); }], [/applause|ladder|knob/i, (s) => { for (let i = 0; i < 7; i++) s.tone(700 + Math.random() * 500, i * .21, .03, .07, 300, "triangle"); }],
];

/* The loudspeaker, which is about as big as a saucer. It is only here while the page is open and the sound is on. */
class Loudspeaker {
  constructor() {
    const a = this.a = sound.audio, noise = a.createBuffer(1, a.sampleRate * 2, a.sampleRate), data = noise.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = (Math.random() * 2 - 1) * (Math.random() < .0004 ? 3 : .7);
    const gain = (to) => { const g = a.createGain(); g.gain.value = 0; g.connect(to); return g; }, filter = (type, pitch, q, to) => { const f = a.createBiquadFilter(); f.type = type; f.frequency.value = pitch; f.Q.value = q; f.connect(to); return f; };
    const loop = (to) => { const s = a.createBufferSource(); s.buffer = noise; s.loop = true; s.connect(to); s.start(0, Math.random()); return s; };
    this.out = gain(sound.master); this.cone = filter("highpass", 230, .6, filter("lowpass", 3300, .8, this.out)); this.show = gain(this.cone);
    this.hiss = gain(filter("bandpass", 1600, .4, this.cone)); this.surf = gain(filter("lowpass", 760, .3, this.cone)); this.whistle = gain(this.cone);
    this.pitch = a.createOscillator(); this.pitch.connect(this.whistle); this.pitch.start(); this.going = [loop(this.hiss), loop(this.surf), this.pitch];
  }
  /* Off the station there is a hiss, and a whistle that gets lower as you get nearer. */
  tune(q, off, sea, volume) {
    const now = this.a.currentTime, ease = (param, to, slow = .05) => param.setTargetAtTime(to, now, slow);
    ease(this.out.gain, volume / 10); ease(this.show.gain, q * q * 2.8); ease(this.hiss.gain, .01 + (1 - q) ** 1.5 * .24);
    ease(this.whistle.gain, off > .3 && off < 5 ? .02 * (1 - off / 5) : 0); ease(this.pitch.frequency, 90 + off * 380); ease(this.surf.gain, sea ? q * (.3 + .24 * Math.sin(now * .8)) : 0, .4);
  }
  tone(pitch, start, length, volume, glide = pitch, shape = "sine", to = this.show) {
    const o = this.a.createOscillator(), g = this.a.createGain(), t = this.a.currentTime + start; o.type = shape; o.frequency.setValueAtTime(pitch, t); o.frequency.exponentialRampToValueAtTime(glide, t + length);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(volume, t + .012); g.gain.exponentialRampToValueAtTime(.0004, t + length); o.connect(g).connect(to); o.start(t); o.stop(t + length + .05);
  }
  /* Somebody talking in the next room. */
  mumble(pitch) { this.tone(pitch * (.92 + Math.random() * .2), 0, .1, .05, pitch * .86, "sawtooth"); this.tone(pitch * (3 + Math.floor(Math.random() * 3)), 0, .08, .022, pitch * 3); }
  play(name) {
    this.hush(); const record = this.record = this.a.createGain(); record.connect(this.show);
    if (name === "The Pips") { for (let i = 0; i < 6; i++) this.tone(1000, i * .5, i < 5 ? .1 : .45, .07, 1000, "sine", record); return; }
    const box = AIRS[name] && AIRS[name].box, voices = [[0, 1]]; if (AIRS[name] && AIRS[name].round) voices.push([AIRS[name].round * AIRS[name].beat, .6]);
    for (const [late, loud] of voices) for (const [at, long, pitch] of airTimes(name)) {
      if (pitch === null) continue; const f = 440 * 2 ** ((pitch - 69) / 12), hold = box ? 1.3 : long * 1.25;
      if (box) { this.tone(f * 2, at, hold, .06, f * 2, "sine", record); this.tone(f * 6, at, .25, .012, f * 6, "sine", record); } else { this.tone(f, at + late, hold, .075 * loud, f, "triangle", record); this.tone(f / 2, at + late, hold, .04 * loud, f / 2, "sine", record); }
    }
  }
  hush() { if (this.record) { this.record.disconnect(); this.record = null; } }
  stop() { this.hush(); this.out.gain.setTargetAtTime(0, this.a.currentTime, .06); setTimeout(() => { for (const s of this.going) s.stop(); this.out.disconnect(); }, 500); }
}
const airLength = (name) => { if (name === "The Pips") return 3.4; const [at, long] = airTimes(name).at(-1), { round = 0, beat = 0 } = AIRS[name] || {}; return at + long + round * beat + .5; };

/* The whole of the wireless, as far as the browser is concerned. It stays as you left it while you are off looking at something else. */
const wireless = { on: false, warm: 0, at: 47, to: null, volume: 6, plays: new Map(), tape: null, aloud: false, ear: null, duck: [0, 0], twitch: -9e9, since: 0 };
const cue = (show) => ({ ...show, i: 0, said: 0, got: "", spoilt: 0, spent: 0, began: false, log: [], over: false });

/* A flying duck, made of plaster. There are always three. */
function plasterDuck(c, x, y, size, turn) {
  c.save(); c.translate(x, y); c.rotate(-.36 + turn); c.scale(size, size); c.strokeStyle = INK; c.lineWidth = 1.3 / size; c.lineJoin = "round";
  const shape = (fill, draw) => { c.fillStyle = fill; c.beginPath(); draw(); c.closePath(); c.fill(); c.stroke(); };
  shape("#8c7760", () => { c.moveTo(-3, -3); c.lineTo(-1, -22); c.quadraticCurveTo(9, -14, 8, -2); }); shape("#b99a6d", () => { c.moveTo(-23, -3); c.quadraticCurveTo(-8, -9, 9, -5); c.quadraticCurveTo(15, -3, 9, 3); c.quadraticCurveTo(-6, 9, -23, -3); });
  shape("#f4efe0", () => c.rect(9, -5, 3, 7)); shape("#2f6b4a", () => { c.moveTo(12, -5); c.quadraticCurveTo(17, -9, 22, -6); c.quadraticCurveTo(24, -2, 19, 0); c.lineTo(12, 1); }); shape("#d9a13a", () => { c.moveTo(22, -5); c.lineTo(30, -2.4); c.lineTo(21.5, -1); });
  shape("#6d5a47", () => { c.moveTo(-9, -3); c.quadraticCurveTo(-17, -14, -14, -25); c.quadraticCurveTo(-2, -17, 6, -2); }); c.strokeStyle = "#3d6690"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(-9, -11); c.lineTo(-2, -8); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(18, -4.4, 1, 0, 7); c.fill(); c.restore();
}

/* A cat that has found somewhere warm. x, y is the top of the wireless. */
function warmCat(c, x, y, colour, now, twitch, asleep) {
  const breath = calm ? 0 : Math.sin(now / 900) * .8, disc = (x, y, w, h) => { c.beginPath(); c.ellipse(x, y, w, h, 0, 0, 7); c.fill(); c.stroke(); }, ear = (dx, lean) => { c.beginPath(); c.moveTo(x - 30 + dx - 5, y - 21); c.lineTo(x - 30 + dx + lean, y - 33); c.lineTo(x - 30 + dx + 4, y - 22); c.closePath(); c.fill(); c.stroke(); };
  c.fillStyle = colour; c.strokeStyle = INK; c.lineWidth = 1.5; disc(x, y - 11 - breath / 2, 30, 12.5 + breath); ear(-4, -3); ear(5, twitch ? 7 : 2); disc(x - 30, y - 15, 11, 9.5);
  c.strokeStyle = colour === "#3b3532" ? "#d8cdbd" : INK; c.lineWidth = 1.2; for (const s of [-5, 4]) { c.beginPath(); if (asleep) c.arc(x - 30 + s, y - 17, 2.6, .2, Math.PI - .2); else c.arc(x - 30 + s, y - 15.6, 1.1, 0, 7); c.stroke(); }
  c.beginPath(); c.arc(x - 32, y - 11.4, 1.8, .1, Math.PI - .4); c.arc(x - 28.6, y - 11.4, 1.8, .4, Math.PI - .1); c.stroke(); c.strokeStyle = INK; c.fillStyle = colour; c.lineWidth = 1.4; disc(x - 14, y - 2.6, 7, 3);
}
/* Its tail, which hangs down over the front. */
function warmTail(c, x, y, colour, now) {
  const sway = calm ? 0 : Math.sin(now / 1300) * 5; c.lineCap = "round"; for (const [wide, tint] of [[8.4, INK], [5.4, colour]]) { c.strokeStyle = tint; c.lineWidth = wide; c.beginPath(); c.moveTo(x + 21, y - 7); c.quadraticCurveTo(x + 40, y - 7, x + 37, y + 12); c.quadraticCurveTo(x + 34, y + 25, x + 37 + sway, y + 34); c.stroke(); }
  c.fillStyle = colour; c.beginPath(); c.ellipse(x + 17, y - 8.6, 9, 6.6, 0, 0, 7); c.fill();
}

async function drawWireless() {
  const entering = tab !== "wireless"; if (!entering && content.querySelector(".wireless")) return;
  let d = await get("wireless"); tab = "wireless"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const W = wireless, pic = el("canvas", { width: SET.w * 2, height: SET.h * 2, className: "bench wireless", role: "img" }), c = pic.getContext("2d");
  const power = el("button", { className: "action" }), tuner = el("input", { type: "range", min: 0, max: 100, step: .5, value: W.at, "aria-label": "Tuning" }), loud = el("input", { type: "range", min: 0, max: 10, step: 1, value: W.volume, "aria-label": "Volume" });
  const box = el("div", { className: "broadcast" }), live = el("p", { className: "unheard", role: "status" }), after = el("div", { className: "row" }), hush = el("span", { className: "small quiet" }), found = el("div", { className: "stations" }), paper = el("div"), listings = el("details", { className: "listings" }), asking = el("details");
  const tick = el("input", { type: "checkbox", checked: W.aloud }), aloud = el("label", { hidden: true }, tick, "Read it out loud"), volume = el("label", {}, "Volume", loud), cat = d.cat && d.cat.name;
  const heard = () => new Set(d.heard), named = (s) => s.marked || heard().has(s.key) ? s.name : "", nearest = () => d.stations.reduce((a, b) => Math.abs(b.at - W.at) < Math.abs(a.at - W.at) ? b : a);
  const quality = (off) => Math.max(0, Math.min(1, 1 - (off - SHARPNESS.clear) / (SHARPNESS.gone - SHARPNESS.clear)));
  let busy = false, shown = null, now = null, noises = 0, last = performance.now(), told = "", pictured = "", letters = null, jotted = null, speaking = 0, wet = 0, fetched = last;
  const began = last;

  /* -- the words -- */
  const line = (l) => el("p", { className: l.kind }, l.text);
  const roll = () => { box.scrollTop = box.scrollHeight; };
  const showLog = (play) => { shown = play; now = null; after.replaceChildren(...(play && play.key === "tape" ? [stopTape()] : []), hush); if (!play) return box.replaceChildren(el("p", { className: "static", "aria-hidden": "true" })); box.replaceChildren(el("h3", {}, play.key === "tape" ? `On tape: ${play.title}` : play.title), ...play.log.map(line)); if (play.over) ended(play); roll(); };
  const stopTape = () => el("button", { className: "action plain", onclick: () => { W.tape = null; } }, "Stop the tape");
  const ended = (play) => after.replaceChildren(el("button", { className: "action plain", onclick: () => { const again = cue(play); again.log = []; play.key === "tape" ? W.tape = again : W.plays.set(play.key, again); } }, "Hear that again"),
    play.key === "tape" ? stopTape() : el("span", { className: "small quiet" }, play.key === "sea" ? "It goes on like that." : `Something else at ${clockOf(play.until)}.`));
  const clockOf = (t) => { const m = t % 1440, h = Math.floor(m / 60); return `${h % 12 || 12}.${String(m % 60).padStart(2, "0")}${h < 12 ? "am" : "pm"}`; };
  const refresh = async () => { if (busy) return; busy = true; try { d = await get("wireless"); fillIn(); } catch { /* it will be asked for again */ } finally { setTimeout(() => { busy = false; }, 400); } };
  const tell = async (body) => { const got = await post("wireless", body); if (got.ok && got.stations && pic.isConnected) { d = got; fillIn(); } return got; };

  /* Say a little more of whatever is on. Nothing is said while nobody is listening. */
  const speak = (play, q, dt, t) => {
    if (play.over) { if (play.key !== "tape" && state.t >= play.until) refresh().then(() => { const next = d.stations.find(s => s.key === play.key); if (next.id !== play.id) W.plays.set(play.key, cue(next)); else play.until = next.until; }); return; }
    const item = play.lines[play.i], tune = item.tune, text = tune ? `\u266a ${tune} \u266a` : item.text || item, kind = tune ? "tune" : text[0] === "(" ? "noise" : text[0] === "\u201c" ? "talk" : "";
    if (!play.began) {
      Object.assign(play, { began: true, said: 0, got: "", spoilt: 0, spent: 0 }); if (!now || !now.isConnected) { now = el("p", { "aria-hidden": "true" }); box.append(now); } now.className = `now ${kind}`; now.textContent = "";
      if (kind === "noise") { W.twitch = t; const effect = NOISES.find(([like]) => like.test(text)); if (effect && W.ear) effect[1](W.ear); }
      const record = item.abc ? "The village band" : tune; if (item.abc) AIRS[record] = { beat: item.beat, abc: item.abc };
      if (tune) { play.long = W.ear ? airLength(record) * 1000 : tune === "The Pips" ? 2400 : 5200; if (W.ear) W.ear.play(record); }
      else if (W.aloud && voice() && kind !== "noise" && q > .8) { const u = new SpeechSynthesisUtterance(text.replace(/[\u201c\u201d]/g, "")); u.voice = voice(); u.volume = W.volume / 10; speaking = t + 5000 + text.length * 150; u.onend = u.onerror = () => { speaking = 0; }; speechSynthesis.speak(u); }
    }
    play.spent += dt; const upTo = tune || calm ? text.length : Math.min(text.length, Math.floor(play.spent / 30));
    if (play.said < upTo) {
      for (; play.said < upTo; play.said++) {
        const letter = text[play.said], lost = letter !== " " && Math.random() > q ** 1.5 * (d.rough && play.key !== "tape" ? .97 : 1); play.spoilt += lost; play.got += lost ? "\u00b7.~\u2013:'\u02d9"[Math.floor(Math.random() * 7)] : letter;
        if (W.ear && !tune && kind !== "noise" && !W.aloud && /[aeiou]/i.test(letter) && !/[aeiou]/i.test(text[play.said - 1] || "")) W.ear.mumble((PITCHES[play.key] || 130) * (kind === "talk" && play.i % 2 ? 1.5 : 1));
        if (/^Duck/.test(text.slice(play.said))) W.duck = [t, (W.duck[1] + 1) % 3];
      }
      if (now) { now.textContent = play.got; const low = box.scrollHeight - box.scrollTop - box.clientHeight; if (low < 90) roll(); }
      if (play.said === text.length && play.spoilt <= text.length * .05) live.textContent = tune ? `A tune: ${tune}.` : text;
    }
    if (play.spent < (tune ? play.long : text.length * 56 + 700) || t < speaking) return;
    const clear = play.spoilt <= text.length * .05; play.log.push({ text: play.got, kind }); if (now) { now.classList.remove("now"); now.removeAttribute("aria-hidden"); now = null; }
    if (clear && item.code !== undefined) jot(play, item); if (clear && play.key !== "tape" && !heard().has(play.key)) tell({ do: "found", key: play.key }).catch(() => {});
    play.i++; play.began = false; if (play.i >= play.lines.length) { play.over = true; ended(play); }
  };
  const voice = () => { const all = (window.speechSynthesis ? speechSynthesis.getVoices() : []).filter(v => v.localService && /^en/i.test(v.lang)); return all.find(v => /GB/i.test(v.lang)) || all[0]; };
  const PITCHES = { local: 118, light: 150, heavy: 88, over: 185, alarm: 165, numbers: 205, crossed: 140, sea: 120, tape: 124 };

  /* What to do every sixtieth of a second. */
  const step = (dt, t) => {
    if (W.on && state.dark.out) { W.on = false; label(); }
    W.warm = Math.max(0, Math.min(1, W.warm + (W.on ? dt / (calm ? 1 : 1900) : -dt / 300)));
    if (W.to !== null) { const gap = W.to - W.at, near = Math.abs(gap) < .06 || calm; W.at = near ? W.to : W.at + gap * Math.min(1, dt / 130); if (near) W.to = null; }
    const s = nearest(), off = Math.abs(s.at - W.at), q = (W.tape ? 1 : quality(off)) * (W.warm > .75 ? 1 : 0); if (Number(tuner.value) !== Math.round(W.at * 2) / 2) tuner.value = W.at;
    const words = `${Math.round(W.at * 2) / 2}, ${q > .6 && !W.tape ? named(s) || "something" : "nothing but crackle"}`; if (words !== told) { told = words; tuner.setAttribute("aria-valuetext", words); for (const b of found.querySelectorAll("button")) b.setAttribute("aria-pressed", String(!W.tape && b.dataset.key === s.key && off < 2)); }
    if (sound.on && sound.audio && W.on && !document.hidden) { W.ear = W.ear || new Loudspeaker(); W.ear.tune(q, W.tape ? 0 : off, !W.tape && s.key === "sea", W.volume * W.warm); } else if (W.ear) { W.ear.stop(); W.ear = null; }
    if (state.t >= d.stations[0].until && t - fetched > 5000) { fetched = t; refresh(); }
    volume.hidden = !sound.on; aloud.hidden = !voice(); hush.hidden = sound.on || !W.on;
    let play = W.tape; if (!play && q > .1) { play = W.plays.get(s.key); if (!play) { if (state.t >= s.until) refresh(); else W.plays.set(s.key, play = cue(s)); } }
    if (!W.on || q <= .1) play = null; const before = shown;
    if (play !== shown || !W.on && box.dataset.off !== "yes") {
      if (before && before.began && !before.over) { before.began = false; if (W.ear) W.ear.hush(); if (window.speechSynthesis) speechSynthesis.cancel(); speaking = 0; }
      box.dataset.off = W.on ? "" : "yes"; if (W.on) showLog(play); else { shown = null; now = null; after.replaceChildren(); box.replaceChildren(el("p", { className: "quiet" }, `It is not switched on. It takes a moment to warm up${cat ? `, and so does ${cat}` : ""}.`)); }
    }
    if (play) speak(play, q, dt, t); else if (W.on && box.firstChild && (!box.firstChild.textContent || !calm && t - noises > 110)) { noises = t; box.firstChild.textContent = Array.from({ length: 74 }, () => Math.random() < .55 ? " " : "\u00b7.~\u2013:'\u02d9"[Math.floor(Math.random() * 7)]).join(""); }
    return { s, off, q, play };
  };

  /* -- the picture -- */
  const paint = (t, { s, q, play }) => {
    const { w, h, zero, step: wide, top, foot } = SET, night = darkness(), lit = W.warm < .25 ? 0 : (W.warm - .25) / .75 * (calm ? 1 : .97 + .03 * Math.sin(t / 70) * Math.sin(t / 310)), wood = "#8f5f38", dark = "#5a371f";
    const round = (x, y, w, h, r, fill, line = INK) => { c.beginPath(); c.roundRect(x, y, w, h, r); if (fill) { c.fillStyle = fill; c.fill(); } if (line) { c.strokeStyle = line; c.stroke(); } };
    c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = c.lineCap = "round"; c.fillStyle = "#cdbf98"; c.fillRect(0, 0, w, h); c.strokeStyle = "#b3a679"; c.lineWidth = 1;
    for (let y = 0; y < 9; y++) for (let x = 0; x < 13; x++) {          // wallpaper
      const a = x * 31 + (y % 2) * 15 - 4, b = y * 29 + 8; c.beginPath(); c.moveTo(a - 2, b + 10); c.quadraticCurveTo(a + 2, b + 3, a, b - 2); c.stroke(); c.fillStyle = "#aeae83"; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(a + s * 4.4, b + 4 + s, 4.2, 1.7, s * -.6, 0, 7); c.fill(); }
      c.fillStyle = "#c79f86"; for (let i = 0; i < 5; i++) { c.beginPath(); c.arc(a + Math.sin(i * 1.257) * 2.7, b - 4 - Math.cos(i * 1.257) * 2.7, 1.9, 0, 7); c.fill(); } c.fillStyle = "#e6d3a0"; c.beginPath(); c.arc(a, b - 4, 1.4, 0, 7); c.fill();
    }
    for (const [i, [x, y, size]] of [[232, 48, .98], [283, 35, .8], [324, 24, .64]].entries()) { const go = !calm && i === W.duck[1] ? Math.max(0, 1 - (t - W.duck[0]) / 700) : 0; plasterDuck(c, x, y, size, Math.sin((t - W.duck[0]) / 45) * .22 * go); }
    // The shelf, and the shadow of the wireless on the wall.
    c.fillStyle = "#2b1c1033"; c.beginPath(); c.roundRect(32, 84, 324, 150, [34, 34, 8, 8]); c.fill(); c.lineWidth = 1.5; c.fillStyle = "#7a5535"; c.strokeStyle = INK; for (const x of [46, 306]) { c.beginPath(); c.moveTo(x, 243); c.lineTo(x + 20, 243); c.lineTo(x + 20, 262); c.quadraticCurveTo(x + 16, 250, x, 247); c.closePath(); c.fill(); c.stroke(); }
    c.fillStyle = "#a07447"; c.fillRect(-2, 230, w + 4, 6); c.fillStyle = "#7a5535"; c.fillRect(-2, 235, w + 4, 9); c.beginPath(); c.moveTo(0, 230); c.lineTo(w, 230); c.moveTo(0, 235.5); c.lineTo(w, 235.5); c.moveTo(0, 244); c.lineTo(w, 244); c.stroke();
    const up = !W.on || !cat ? 0 : calm ? 1 : Math.max(0, Math.min(1, (t - W.since - 5000) / 900)); if (up > 0) { c.save(); if (up < 1) { c.beginPath(); c.rect(0, 0, w, 78); c.clip(); } warmCat(c, 122, 78 + (1 - up) * 44, d.cat.colour, t, t - W.twitch < 260 || t - W.twitch > 420 && t - W.twitch < 620, !(play && play.key === "light" && play.title.includes("nobody"))); c.restore(); }
    if (jotted) { c.save(); c.translate(298, 78); c.rotate(.1); round(-21, -27, 42, 27, 1.5, "#efe5cc"); c.fillStyle = "#3a4a63"; c.font = "7px Fell, Georgia, serif"; c.textAlign = "center"; for (let i = 0; i < Math.min(3, jotted.length); i++) c.fillText(jotted[i].slice(0, 5).map(n => String(n).padStart(2, "0")).join(" "), 0, -18 + i * 7.5); c.restore(); }
    // The case.
    c.lineWidth = 1.8; round(24, 78, 324, 153, [36, 36, 8, 8], wood); c.save(); c.clip(); c.strokeStyle = "#7d502d"; c.lineWidth = 1; for (let i = 0; i < 17; i++) { const y = 84 + i * 9.3; c.beginPath(); c.moveTo(20, y); c.bezierCurveTo(120, y + scatter(i, 3) * 9 - 4, 240, y - scatter(i, 5) * 9 + 4, 352, y + 2); c.stroke(); } c.fillStyle = "#b07a4a66"; c.fillRect(24, 78, 324, 4); c.restore();
    c.lineWidth = 1.2; round(34, 87, 304, 60, [27, 27, 3, 3], "#c9ad78", dark); c.save(); c.clip(); c.strokeStyle = "#b3935c"; c.lineWidth = .9; c.beginPath(); for (let i = 0; i < 104; i++) { c.moveTo(34 + i * 3, 86); c.lineTo(34 + i * 3, 148); } for (let i = 0; i < 21; i++) { c.moveTo(34, 87 + i * 3); c.lineTo(340, 87 + i * 3); } c.stroke();
    for (const [spread, tint] of [[8.5, INK], [5.6, wood]]) { c.strokeStyle = tint; c.lineWidth = spread; for (let i = 0; i < 9; i++) { const a = Math.PI * (.045 + i * .1138); c.beginPath(); c.moveTo(186 - Math.cos(a) * 30, 150 - Math.sin(a) * 26); c.lineTo(186 - Math.cos(a) * 190, 150 - Math.sin(a) * 110); c.stroke(); } c.beginPath(); c.ellipse(186, 150, 27, 24, 0, Math.PI, 0); c.stroke(); } c.restore(); c.strokeStyle = dark; c.lineWidth = 1.6; c.beginPath(); c.roundRect(34, 87, 304, 60, [27, 27, 3, 3]); c.stroke();
    if (up === 1) warmTail(c, 122, 78, d.cat.colour, t);
    // The knobs, and the maker's name.
    for (const [x, turn] of [[62, W.on ? -2.1 + W.volume * .42 : -2.5], [310, W.at / 100 * 9 - 4.5]]) { c.fillStyle = "#2b1c1055"; c.beginPath(); c.arc(x + 1.5, 211.5, 13.5, 0, 7); c.fill(); c.lineWidth = 1.5; c.fillStyle = "#3a2317"; c.strokeStyle = INK; c.beginPath(); for (let i = 0; i <= 48; i++) { const a = i / 48 * Math.PI * 2 + turn, r = 13 + Math.cos(i * Math.PI / 2) * .8; c.lineTo(x + Math.cos(a) * r, 209.5 + Math.sin(a) * r); } c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#5b3a26"; c.beginPath(); c.arc(x, 209.5, 9, 0, 7); c.fill(); c.strokeStyle = "#efe2c4"; c.lineWidth = 2; c.beginPath(); c.moveTo(x + Math.sin(turn) * 3, 209.5 - Math.cos(turn) * 3); c.lineTo(x + Math.sin(turn) * 8, 209.5 - Math.cos(turn) * 8); c.stroke(); }
    c.fillStyle = "#e7c069"; c.font = "italic 14px Fell, Georgia, serif"; c.textAlign = "center"; c.fillText("Mumblephone", 124, 214); c.font = "10.5px Fell, Georgia, serif"; c.fillText("De Luxe", 248, 213);
    c.fillStyle = `rgba(20,24,52,${night * .5})`; c.fillRect(0, 0, w, h);
    // The glass, which lights up, and everything that is printed on it.
    const glass = [42, top, 288, foot - top]; c.lineWidth = 1.6; round(...glass, 4, "#332c20"); c.save(); c.clip(); c.globalAlpha = lit; const glow = c.createLinearGradient(0, top, 0, foot); glow.addColorStop(0, "#ffe9ae"); glow.addColorStop(1, "#eec673"); c.fillStyle = glow; c.fillRect(...glass); c.globalAlpha = 1;
    const ink = lit > .4 ? "#4a2f1a" : "#8d7f63"; c.strokeStyle = c.fillStyle = ink; c.lineWidth = 1; c.beginPath(); for (let i = 0; i <= 50; i++) { const x = zero + i * 2 * wide; c.moveTo(x, foot - 11); c.lineTo(x, foot - (i % 5 ? 14 : 18)); } c.moveTo(zero, foot - 11); c.lineTo(zero + 100 * wide, foot - 11); c.stroke();
    c.font = "8px Fell, Georgia, serif"; [200, 250, 300, 350, 400, 500, 600, 800, 1000, 1500, 2000].forEach((n, i) => c.fillText(n, zero + i * 10 * wide, foot - 3)); c.font = "12px Fell, Georgia, serif"; for (const x of d.stations) if (x.marked) { const short = { local: "Local", light: "Light", heavy: "Heavy" }[x.key] || x.name.replace("Radio ", ""); c.fillText(short, zero + x.at * wide, top + 12.5); }
    const needle = zero + W.at * wide; c.strokeStyle = "#2b1c1055"; c.lineWidth = 2.2; c.beginPath(); c.moveTo(needle + 1.6, top); c.lineTo(needle + 1.6, foot); c.stroke(); c.strokeStyle = "#c0392f"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(needle, top); c.lineTo(needle, foot); c.stroke(); c.fillStyle = "#ffffff18"; c.beginPath(); c.moveTo(60, top); c.lineTo(120, top); c.lineTo(96, foot); c.lineTo(36, foot); c.fill(); c.restore(); c.strokeStyle = "#c9a24a"; c.lineWidth = 2; c.beginPath(); c.roundRect(...glass, 4); c.stroke();
    if (lit > 0) { const g = c.createRadialGradient(186, 170, 40, 186, 170, 210); g.addColorStop(0, `rgba(255,205,120,${lit * (.1 + night * .3)})`); g.addColorStop(1, "rgba(255,205,120,0)"); c.fillStyle = g; c.fillRect(0, 0, w, h); }
    // The magic eye, which closes when you have got it right.
    wet += (q - wet) * .16; const open = .1 + (1 - wet) * 1.15; c.lineWidth = 2; c.strokeStyle = "#c9a24a"; c.fillStyle = "#14261c"; c.beginPath(); c.arc(186, 209.5, 10.5, 0, 7); c.fill(); if (lit > 0) { c.globalAlpha = lit; c.fillStyle = "#5fe08a"; c.beginPath(); c.moveTo(186, 209.5); c.arc(186, 209.5, 9, Math.PI / 2 + open, Math.PI / 2 - open + Math.PI * 2); c.closePath(); c.fill(); c.globalAlpha = 1; } c.fillStyle = "#14261c"; c.beginPath(); c.arc(186, 209.5, 3, 0, 7); c.fill(); c.beginPath(); c.arc(186, 209.5, 10.5, 0, 7); c.stroke();
    const singing = play && !play.over && play.began && play.lines[play.i].tune; if (singing && q > .4) { c.fillStyle = c.strokeStyle = "#3a2317"; for (let i = 0; i < 4; i++) { const k = calm ? .3 + i * .15 : (t / 2600 + i / 4) % 1, x = 150 + i * 26 + Math.sin(k * 6 + i) * 9, y = 128 - k * 104; c.globalAlpha = Math.min(1, (1 - k) * 2, k * 5); c.lineWidth = 1.6; c.beginPath(); c.ellipse(x, y, 4, 3, -.4, 0, 7); c.fill(); c.beginPath(); c.moveTo(x + 3.6, y - 1); c.lineTo(x + 3.6, y - 14); c.quadraticCurveTo(x + 9, y - 12, x + 8, y - 6); c.stroke(); } c.globalAlpha = 1; }
    if (play && play.key === "heavy" && !play.over && W.on && cat && !calm) { c.fillStyle = "#3a2317"; for (let i = 0; i < 3; i++) { const k = (t / 3600 + i / 3) % 1; c.globalAlpha = Math.min(1, (1 - k) * 2, k * 5); c.font = `italic ${9 + k * 8}px Fell, Georgia, serif`; c.fillText("z", 84 - k * 14 + Math.sin(k * 7) * 4, 50 - k * 36); } c.globalAlpha = 1; }
    const label = W.on ? `An old wireless, switched on, with a cat asleep on it. The needle is at ${Math.round(W.at)}.` : "An old wireless on a shelf, under three plaster ducks. It is switched off."; if (label !== pictured) pic.setAttribute("aria-label", pictured = label);
  };

  /* -- turning things -- */
  const turnTo = (at, glide = false) => { W.tape = null; const to = Math.max(0, Math.min(100, at)); if (glide) W.to = to; else { W.to = null; W.at = to; } };
  const place = (e) => { const r = pic.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * SET.w, (e.clientY - r.top) / r.height * SET.h]; };
  const over = ([x, y]) => Math.hypot(x - 62, y - 209) < 18 ? "power" : Math.hypot(x - 310, y - 209) < 18 ? "knob" : y > SET.top - 6 && y < SET.foot + 6 && x > 36 && x < 336 ? "glass" : ""; let drag = null;
  pic.onpointerdown = (e) => { const p = place(e), on = over(p); if (on === "power") return power.click(); if (!on) return; drag = { on, x: p[0], at: W.at }; pic.setPointerCapture(e.pointerId); if (on === "glass") turnTo((p[0] - SET.zero) / SET.step); };
  pic.onpointermove = (e) => { const p = place(e); if (!drag) { pic.style.cursor = { power: "pointer", knob: "ew-resize", glass: "ew-resize" }[over(p)] || ""; return; } turnTo(drag.on === "glass" ? (p[0] - SET.zero) / SET.step : drag.at + (p[0] - drag.x) * .35); };
  // It finds the middle of a station for itself, if you let go near enough.
  pic.onpointerup = pic.onpointercancel = () => { if (!drag) return; drag = null; const s = nearest(); if (Math.abs(s.at - W.at) < 2.6) W.to = s.at; };
  const label = () => { power.textContent = W.on ? "Switch it off" : "Switch it on"; };
  const look = (block) => box.scrollIntoView({ block, behavior: calm ? "auto" : "smooth" });
  power.onclick = () => { if (!W.on && state.dark.out) { power.textContent = "Nothing happens. It is the power cut"; return; } W.on = !W.on; W.tape = null; if (W.on) { W.since = performance.now(); look("nearest"); } if (W.ear) W.ear.hush(); label(); };
  tuner.oninput = () => turnTo(Number(tuner.value)); loud.oninput = () => { W.volume = Number(loud.value); }; tick.onchange = () => { W.aloud = tick.checked; if (!W.aloud && window.speechSynthesis) speechSynthesis.cancel(); speaking = 0; };
  hush.append("The sound is off, but the words appear all the same. ", el("button", { className: "link", onclick: () => $("#sound").click() }, "Turn the sound on"));

  /* -- the back of an envelope -- */
  const jot = (play, item) => {
    if (d.envelope || !d.stations.find(s => s.key === "numbers").lines.some(l => l.text === item.text)) return; const words = play.lines.filter(l => l.code !== undefined), numbers = (l) => l.text.match(/\d+/g).map(Number); play.jots = play.jots || []; play.jots[item.code] = numbers(item); jotted = words.map((l, i) => play.jots[i] || numbers(l).map(() => "??"));
    if (words.every((l, i) => play.jots[i])) tell({ do: "write" }).catch(() => {}); else envelope();
  };
  let saving = null, story = null;
  const send = (body) => { clearTimeout(saving); return tell({ letters: Object.fromEntries(Object.entries(letters).filter(([, l]) => l)), ...body }); };
  const envelope = (said = "") => {
    const e = d.envelope, words = e ? e.words : jotted; if (story) return; if (!words) return paper.replaceChildren(...bench());
    jotted = words; if (e && (!letters || letters.for !== e.number)) { letters = { ...e.letters }; Object.defineProperty(letters, "for", { value: e.number }); }
    const inputs = [], says = el("p", { role: "status", className: "small" }, said), write = (n, letter) => { letters[n] = letter; says.textContent = ""; for (const i of inputs) if (i.n === n) i.box.value = letter; clearTimeout(saving); saving = setTimeout(() => send({ do: "fill" }).catch(() => {}), 700); };
    const cell = (n) => {
      if (!e) return el("span", { className: "cell" }, el("b", {}, String(n).padStart(2, "0"))); const at = inputs.length, box = el("input", { type: "text", maxLength: 2, value: letters[n] || "", autocomplete: "off", autocapitalize: "characters", spellcheck: false, "aria-label": `Letter for ${n}` });
      inputs.push({ n, box }); box.onfocus = () => { box.select(); for (const i of inputs) i.box.classList.toggle("same", i.n === n); }; const go = (way) => { for (let i = at + way; inputs[i]; i += way) { inputs[i].box.focus(); return; } };
      box.oninput = () => { const letter = (box.value.toUpperCase().match(/[A-Z]/g) || []).pop() || ""; write(n, letter); if (letter) { const empty = [...inputs.slice(at + 1), ...inputs.slice(0, at)].find(i => !letters[i.n]); if (empty) empty.box.focus(); } };
      box.onkeydown = (k) => { if (k.key === "ArrowLeft" || k.key === "ArrowRight") { k.preventDefault(); go(k.key === "ArrowLeft" ? -1 : 1); } else if (k.key === "Enter") { k.preventDefault(); check.click(); } else if (k.key === "Backspace" && !box.value) { k.preventDefault(); go(-1); } };
      return el("label", { className: "cell" }, el("b", {}, String(n).padStart(2, "0")), box);
    };
    const check = el("button", { className: "action", onclick: async () => { const got = await send({ do: "check" }).catch(() => null); if (!got) return; if (!got.ok || !got.solved) { says.textContent = got.said; return; } letters = jotted = null; story = [el("p", { className: "code" }, got.message), ...got.story.map(l => el("p", {}, l)), el("button", { className: "action plain", onclick: () => { story = null; envelope(); } }, got.tins ? "Go home" : "Good")]; paper.replaceChildren(el("div", { className: "letter found" }, story)); paper.querySelector("button").focus(); } }, "Is that it?");
    const help = e && e.more ? el("button", { className: "action plain", onclick: async () => { await tell({ do: "hint" }).catch(() => {}); envelope(); } }, e.hints.length ? "Another hint" : "A hint") : null;
    paper.replaceChildren(el("div", { className: "letter envelope" }, el("p", {}, e ? "You wrote it down on the back of an envelope. Every number seems to be a letter, and the same number is always the same letter." : "You are writing it down on the back of an envelope."), el("div", { className: "cipher" }, words.map(word => el("div", {}, word.map(cell)))), e ? e.hints.map(h => el("p", { className: "small" }, h)) : null), ...(e ? [el("div", { className: "row" }, check, help), says] : []));
  };
  const bench = () => {
    if (!d.bench) return d.met ? [el("p", { className: "small quiet" }, `The numbers are ${d.met}, on the bench by the pond. There is another message whenever you have worked one out.`)] : [];
    const says = el("p", { role: "status", className: "small" }); return [el("div", { className: "letter found" }, el("p", {}, "You have three ginger biscuits, and somebody will be on the bench by the pond."), el("button", { className: "action", onclick: async () => { const got = await tell({ do: "bench" }).catch(() => null); if (!got) return; if (!got.ok) { says.textContent = got.said; return; } story = got.story.map(l => el("p", {}, l)); paper.replaceChildren(el("div", { className: "letter found" }, story, el("button", { className: "action plain", onclick: () => { story = null; envelope(); } }, "Go home"))); } }, "Go and sit down"), says)];
  };

  /* -- the listings, and asking for a record -- */
  const play = async (begins) => { const got = await get(`wireless?tape=${begins}`); if (!got.ok || !pic.isConnected) return; if (!W.on) power.click(); W.warm = 1; W.tape = cue(got); look("end"); };
  let who = "", wants = "", record = "", saidSo = "";
  /* Bring the rest of the page up to date, leaving alone anything that has not changed, as somebody may be using it. */
  const keys = {}, changed = (what, now) => { const is = JSON.stringify(now), was = keys[what]; keys[what] = is; return is !== was; }, guide = el("div");
  listings.append(el("summary", {}, el("div", { className: "say" }, "What is on the Local Service")), el("p", { className: "small quiet" }, "Anything that you have missed today has been taped."), guide);
  const fillIn = () => {
    const known = d.stations.filter(s => heard().has(s.key)), held = document.activeElement && document.activeElement.dataset.key;
    if (changed("found", known.map(s => s.name))) {
      found.replaceChildren(el("p", { className: "small quiet" }, known.length === d.stations.length ? "You have found all eight of the things that there are to hear." : `You have found ${NUMBER[known.length]} of the eight things that there are to hear. Not all of them are marked.`),
        known.length ? el("div", { className: "row" }, known.map(s => { const b = el("button", { className: "action plain", onclick: () => { if (!W.on) power.click(); turnTo(s.at, true); } }, s.name); b.dataset.key = s.key; return b; })) : ""); told = "";
    }
    if (changed("guide", d.guide)) guide.replaceChildren(...d.guide.map(g => { const b = g.been || g.on ? el("button", { className: "link", onclick: () => play(g.begins).catch(() => {}) }, g.title) : null; if (b) b.dataset.key = g.begins; return el("div", { className: "weighin" }, el("span", {}, b || g.title), el("b", {}, g.on ? "now" : g.at)); }));
    if (held && !document.activeElement.dataset.key) { const again = content.querySelector(`[data-key="${held}"]`); if (again) again.focus(); }
    if (changed("ask", d.ask)) ask(); if (!paper.contains(document.activeElement) && !story && (d.envelope || !jotted)) envelope();
  };
  const NUMBER = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight"];
  const ask = () => {
    const a = d.ask, pick = (name, options, was, keep) => { const s = el("select", { onchange: () => keep(s.value), "aria-label": name }, options.map(([v, t]) => el("option", { value: v, selected: v === was }, t))); if (!options.some(([v]) => v === was)) keep(s.value); return el("label", {}, name, s); };
    const says = el("p", { role: "status", className: "small" }, saidSo), form = a.coming ? [el("p", {}, `There is one coming up for ${a.coming.name} on the Light Music, at ${a.coming.at}, after the news about the drains.`)] : a.done ? [el("p", {}, "You have asked for one today. There are other people.")] : [
      el("p", { className: "quiet" }, "They will play it on the Light Music, with a message. They never say who it was from, so people have to work that out for themselves."), el("div", { className: "asking" }, pick("It is for", a.people.map(p => [p.id, p.name]), who, v => { who = v; }), pick("The message", Object.entries(a.messages), wants, v => { wants = v; }), pick("The record", a.tunes.map(t => [t, t]), record, v => { record = v; })),
      el("button", { className: "action", onclick: async () => { const got = await tell({ do: "ask", who, say: wants, tune: record }).catch(() => null); if (got) { saidSo = got.ok ? "" : got.said; ask(); } } }, "Send it in")];
    asking.replaceChildren(el("summary", {}, el("div", { className: "say" }, "Ask for a record")), ...form, a.coming || a.done ? "" : says);
  };

  label(); fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The wireless"), pic, el("div", { className: "tuning" }, power, el("label", {}, "Tuning", tuner), volume, aloud), box, after, live, found, paper, listings, asking); fillIn(); envelope();
  (function turn(t) {
    if (!pic.isConnected) { if (t - began > 1000) { if (W.ear) { W.ear.stop(); W.ear = null; } if (window.speechSynthesis) speechSynthesis.cancel(); for (const p of [...W.plays.values(), W.tape]) if (p && !p.over) p.began = false; W.tape = null; return; } return requestAnimationFrame(turn); }
    const dt = Math.max(0, Math.min(100, t - last)); last = t; paint(t, step(dt, t)); requestAnimationFrame(turn);
  })(began);
}
/* A hidden page is not painted, so nothing would tell the loudspeaker to stop. */
document.addEventListener("visibilitychange", () => { if (document.hidden && wireless.ear) { wireless.ear.stop(); wireless.ear = null; } });
