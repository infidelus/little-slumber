/* Sounds, made from scratch in the browser: bells, weather, birds, ducks,
 * an owl, and carols on the proper evening.
 * There are no recordings; everything is built from simple waves and noise. */
"use strict";

class Soundscape {
  constructor() { this.on = false; this.lastMinute = null; this.calling = ""; this.singing = 0; }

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

  bell(start, pitch = 330, loud = 1) { for (const [ratio, volume, length] of [[.5, .16, 4], [1, .2, 3], [1.19, .1, 2.2], [1.5, .07, 1.7], [2, .09, 1.4], [2.74, .04, .8]]) this.tone(pitch * ratio, start, length, volume * loud); }

  /* The church bells, coming down the scale as ringers do. */
  peal(rounds) { for (let r = 0; r < rounds; r++) [523, 466, 415, 392, 349].forEach((pitch, i) => this.bell(r * 1.9 + i * .34, pitch, .4)); }

  quack(start) { for (let i = 0, n = 2 + Math.random() * 3; i < n; i++) this.tone(310 - i * 14, start + i * .19, .13, .05, 215, "sawtooth"); }

  caw(start) { for (let i = 0; i < 3; i++) this.tone(640, start + i * .42, .26, .028, 470, "sawtooth"); }

  /* Good King Wenceslas, one verse, on something like a small organ. Each note is a pitch and how long to hold it. */
  carol() {
    const G = 392, D = 293.66, E = 329.63, F = 369.99, A = 440, B = 493.88, C = 523.25, high = 587.33, beat = .42;
    const line = [[G, 1], [G, 1], [G, 1], [A, 1], [G, 1], [G, 1], [D, 2], [E, 1], [D, 1], [E, 1], [F, 1], [G, 2], [G, 2]];
    const rest = [[high, 1], [C, 1], [B, 1], [A, 1], [B, 1], [A, 1], [G, 2], [E, 1], [D, 1], [E, 1], [F, 1], [G, 2], [G, 2],
      [D, 1], [D, 1], [E, 1], [F, 1], [G, 1], [G, 1], [A, 2], [high, 1], [C, 1], [B, 1], [A, 1], [G, 2], [C, 2], [G, 4]];
    let when = .2;
    for (const [pitch, beats] of [...line, ...line, ...rest]) {
      this.tone(pitch, when, beats * beat * 1.5, .11, pitch, "triangle"); this.tone(pitch / 2, when, beats * beat * 1.5, .06); when += beats * beat;
    }
    this.singing = this.audio.currentTime + when + 4;
  }

  /* Called several times a second with the latest news from the village. */
  update(state) {
    if (!this.on || !this.audio) return;
    const now = this.audio.currentTime, wet = { drizzle: .035, rain: .09, storm: .15 }[state.sky] || 0;
    this.rain.gain.setTargetAtTime(wet, now, 1); this.wind.gain.setTargetAtTime({ wind: .3, storm: .4, snow: .16 }[state.sky] || .1, now, 1);
    // An hour goes by every thirty seconds, so the clock keeps quiet. The bells are saved for noon, for church
    // and for weddings, and only at a stroll.
    const minute = state.now, before = this.lastMinute, calling = state.events.filter(e => e.on && ["service", "midnight", "christmas", "wedding"].includes(e.key)).map(e => e.key).join();
    if (before !== null && state.speed > 0 && state.speed <= 2) {
      if (before < 720 && minute >= 720 && minute < 730) for (let i = 0; i < 3; i++) this.bell(i * 1.6);
      if (calling && calling !== this.calling) this.peal(calling.includes("wedding") ? 5 : 2);
    }
    this.lastMinute = minute; this.calling = calling;
    if (state.speed === 0) return;
    const carols = state.speed <= 12 && state.events.some(e => e.key === "carols" && e.on);
    if (carols && now > this.singing) this.carol();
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
