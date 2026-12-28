/* Sounds, made from scratch in the browser: bells, weather, birds, ducks,
 * an owl, and carols on the proper evening.
 * There are no recordings; everything is built from simple waves and noise. */
"use strict";

/* The carols, all old enough to belong to everybody. A small letter is a low note, and a capital with a dash is a high one.
 * The number is how many beats to hold it, and a note without one lasts a single beat. */
const PITCH = { g: 196, a: 220, b: 246.94, c: 261.63, d: 293.66, e: 329.63, f: 369.99, G: 392, A: 440, B: 493.88, C: 523.25, "D-": 587.33 };
const CAROLS = {
  "Good King Wenceslas": { beat: .36, tune: "G G G A G G d2 e d e f G2 G2  G G G A G G d2 e d e f G2 G2" },
  "Deck the Halls": { beat: .3, tune: "D-1.5 C.5 B A G A B G A.5 B.5 C.5 A.5 B1.5 A.5 G f G2  D-1.5 C.5 B A G A B G A.5 B.5 C.5 A.5 B1.5 A.5 G f G2" },
  "We Wish You a Merry Christmas": { beat: .4, tune: "d G G.5 A.5 G.5 f.5 e e e A A.5 B.5 A.5 G.5 f d d B B.5 C.5 B.5 A.5 G e d.5 d.5 e A f G2" },
  "Jingle Bells": { beat: .28, tune: "B B B2 B B B2 B D- G1.5 A.5 B4 C C C1.5 C.5 C B B B.5 B.5 D- D- C A G4" },
  "Silent Night": { beat: .33, tune: "d1.5 e.5 d b3 d1.5 e.5 d b3 A2 A f3 G2 G d3 e2 e G1.5 f.5 e d1.5 e.5 d b3 e2 e G1.5 f.5 e d1.5 e.5 d b3 "
    + "A2 A C1.5 A.5 f G3 B3 G1.5 d.5 b d1.5 c.5 a g3" },
};
const carolNotes = (tune) => tune.trim().split(/\s+/).map(n => { const [, note, beats] = n.match(/^([a-gA-G]-?)([\d.]*)$/); return [note, Number(beats) || 1]; });
const carolLength = (name) => carolNotes(CAROLS[name].tune).reduce((sum, [, beats]) => sum + beats, 0) * CAROLS[name].beat;

class Soundscape {
  constructor() { this.on = false; this.lastMinute = null; this.calling = ""; this.singing = 0; this.sung = []; }

  toggle() {
    this.on = !this.on;
    if (this.on && !this.audio) {
      this.audio = new AudioContext();
      this.master = this.audio.createGain(); this.master.gain.value = .5; this.master.connect(this.audio.destination);
      // Rain and wind are both just filtered noise.
      const noise = this.audio.createBuffer(1, this.audio.sampleRate * 3, this.audio.sampleRate), data = noise.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      const loop = (kind, pitch) => {
        const source = this.audio.createBufferSource(), filter = this.audio.createBiquadFilter(), gain = this.audio.createGain();
        source.buffer = noise; source.loop = true; filter.type = kind; filter.frequency.value = pitch; gain.gain.value = 0;
        source.connect(filter).connect(gain).connect(this.master); source.start(); return gain;
      };
      this.rain = loop("highpass", 2200); this.wind = loop("lowpass", 320);
    }
    if (this.audio) this.on ? this.audio.resume() : this.audio.suspend();
    if (this.on) { this.lastMinute = null; this.bell(.1); }          // so that you know it is working
    return this.on;
  }

  tone(pitch, start, length, volume, glide = pitch, shape = "sine") {
    const osc = this.audio.createOscillator(), gain = this.audio.createGain(), t = this.audio.currentTime + start;
    osc.type = shape; osc.frequency.setValueAtTime(pitch, t); osc.frequency.exponentialRampToValueAtTime(glide, t + length);
    gain.gain.setValueAtTime(0, t); gain.gain.linearRampToValueAtTime(volume, t + .012); gain.gain.exponentialRampToValueAtTime(.0004, t + length);
    osc.connect(gain).connect(this.master); osc.start(t); osc.stop(t + length + .05);
  }

  /* Whatever's played in here comes from one side or the other: -1 is right over on the left, and 1 is on the right. */
  from(pan, loud, play) {
    const real = this.master, gain = this.audio.createGain(), side = this.audio.createStereoPanner(); gain.gain.value = loud; side.pan.value = pan; gain.connect(side).connect(real);
    this.master = gain; try { play(); } finally { this.master = real; } setTimeout(() => side.disconnect(), 6000);
  }

  bell(start, pitch = 330, loud = 1) { for (const [ratio, volume, length] of [[.5, .16, 4], [1, .2, 3], [1.19, .1, 2.2], [1.5, .07, 1.7], [2, .09, 1.4], [2.74, .04, .8]]) this.tone(pitch * ratio, start, length, volume * loud); }

  /* The church bells, coming down the scale as ringers do. */
  peal(rounds) { for (let r = 0; r < rounds; r++) [523, 466, 415, 392, 349].forEach((pitch, i) => this.bell(r * 1.9 + i * .34, pitch, .4)); }

  quack(start) { for (let i = 0, n = 2 + Math.random() * 3; i < n; i++) this.tone(310 - i * 14, start + i * .19, .13, .05, 215, "sawtooth"); }

  caw(start) { for (let i = 0; i < 3; i++) this.tone(640, start + i * .42, .26, .028, 470, "sawtooth"); }

  /* Sing something that will be finished before everybody goes home, and has not been sung this evening. */
  carol(seconds) {
    const fits = Object.keys(CAROLS).filter(name => !this.sung.includes(name) && carolLength(name) < seconds);
    if (!fits.length) return;
    const name = fits[Math.floor(Math.random() * fits.length)], { beat, tune } = CAROLS[name];
    let when = .2;
    for (const [note, beats] of carolNotes(tune)) {
      const pitch = PITCH[note], hold = beats * beat * 1.4;
      this.tone(pitch, when, hold, .11, pitch, "triangle"); this.tone(pitch / 2, when, hold, .06); when += beats * beat;
    }
    this.sung.push(name); this.singing = this.audio.currentTime + when + 1.2;
  }

  /* A hall full of people making a noise, for the pantomime. */
  crowd() {
    if (!this.on || !this.audio) return;
    for (let i = 0; i < 26; i++) this.tone(170 + Math.random() * 330, Math.random() * .35, .5 + Math.random() * .7, .018, 120 + Math.random() * 200, "sawtooth");
  }

  /* A firework, some way off. */
  bang() {
    if (!this.on || !this.audio) return;
    this.tone(110, 0, .5, .16, 38); this.tone(70, .02, .7, .1, 30, "triangle");
    for (let i = 0; i < 7; i++) this.tone(1500 + Math.random() * 2200, .15 + Math.random() * .7, .05, .012, 900);
  }

  /* A domino going down, and somebody who cannot go. */
  clack() { if (this.on && this.audio) { this.tone(1250, 0, .035, .16, 520, "triangle"); this.tone(310, 0, .07, .16, 130); } }
  rap() { if (this.on && this.audio) for (const at of [0, .17]) { this.tone(190, at, .09, .3, 75); this.tone(620, at, .03, .08, 240, "triangle"); } }

  /* A cracker, which is mostly disappointment. */
  snap() { if (this.on && this.audio) { this.tone(1900, 0, .05, .2, 300); this.tone(700, .02, .08, .16, 120); } }
  /* A float going under. */
  plop() { if (this.on && this.audio) { this.tone(420, 0, .12, .12, 130); this.tone(260, .09, .16, .08, 90); } }

  /* Called several times a second with the latest news from the village. */
  update(state) {
    if (!this.on || !this.audio) return;
    if (state.nap) { this.lastMinute = null; for (const gain of [this.rain, this.wind]) gain.gain.setTargetAtTime(0, this.audio.currentTime, .5); return; }      // shh
    const now = this.audio.currentTime, wet = { drizzle: .035, rain: .09, storm: .15 }[state.sky] || 0, through = this.indoors ? .3 : 1;      // there may be a wall in the way
    this.rain.gain.setTargetAtTime(wet * through, now, 1); this.wind.gain.setTargetAtTime(({ wind: .3, storm: .4, snow: .16 }[state.sky] || .1) * through, now, 1);
    // An hour goes by every thirty seconds, so the clock keeps quiet. The bells are saved for noon, for church
    // and for weddings, and only at a stroll.
    const minute = state.now, before = this.lastMinute, calling = state.events.filter(e => e.on && ["service", "midnight", "christmas", "wedding"].includes(e.key)).map(e => e.key).join();
    if (before !== null && state.speed > 0 && state.speed <= 2) {
      if (before < 720 && minute >= 720 && minute < 730) for (let i = 0; i < 3; i++) this.bell(i * 1.6);
      if (state.month === 1 && state.day === 1 && before > 1400 && minute < 20) { this.peal(4); this.singing = Math.max(this.singing, now + 9); }
      if (calling && calling !== this.calling) { this.peal(calling.includes("wedding") ? 5 : 2); this.singing = Math.max(this.singing, now + 6); }
    }
    this.lastMinute = minute; this.calling = calling;
    concertUpdate(state, now);
    if (state.speed === 0) return;
    const singing = state.events.find(e => e.on && ["carols", "midnight", "christmas"].includes(e.key));
    if (!singing) this.sung = []; else if (now > this.singing && state.speed <= 12) this.carol(singing.left / state.rate + 1);
    if (this.indoors) return;
    const day = state.now > state.rise - 40 && state.now < state.down;
    if (day && !wet && state.sky !== "snow" && Math.random() < (state.season === "winter" ? .03 : .06)) {
      const base = 2400 + Math.random() * 1700;
      for (let i = 0, n = 2 + Math.random() * 4; i < n; i++) this.tone(base * (1 + Math.random() * .2), i * .11, .08, .035, base * (.8 + Math.random() * .5));
    }
    if (day && !state.frozen && Math.random() < .012) this.quack(0);
    if (day && state.season !== "summer" && Math.random() < .008) this.caw(0);
    if (!day && !wet && Math.random() < .006) { this.tone(420, 0, .35, .06, 390); this.tone(420, .65, .12, .05, 410); this.tone(430, .85, .7, .07, 370); }
  }
}
