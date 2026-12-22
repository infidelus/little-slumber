/* Sounds, made from scratch in the browser: bells, rain, birds and an owl.
 * There are no recordings; everything is built from simple waves and noise. */
"use strict";

class Soundscape {
  constructor() { this.on = false; this.lastHour = null; }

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
    return this.on;
  }

  tone(pitch, start, length, volume, glide = pitch, shape = "sine") {
    const osc = this.audio.createOscillator(), gain = this.audio.createGain(), t = this.audio.currentTime + start;
    osc.type = shape; osc.frequency.setValueAtTime(pitch, t); osc.frequency.exponentialRampToValueAtTime(glide, t + length);
    gain.gain.setValueAtTime(0, t); gain.gain.linearRampToValueAtTime(volume, t + .012); gain.gain.exponentialRampToValueAtTime(.0004, t + length);
    osc.connect(gain).connect(this.master); osc.start(t); osc.stop(t + length + .05);
  }

  bell(start) { for (const [ratio, volume, length] of [[.5, .16, 4], [1, .2, 3], [1.19, .1, 2.2], [1.5, .07, 1.7], [2, .09, 1.4], [2.74, .04, .8]]) this.tone(330 * ratio, start, length, volume); }

  /* Called several times a second with the latest news from the village. */
  update(state) {
    if (!this.on || !this.audio) return;
    const now = this.audio.currentTime, wet = { drizzle: .035, rain: .09, storm: .15 }[state.sky] || 0;
    this.rain.gain.setTargetAtTime(wet, now, 1); this.wind.gain.setTargetAtTime({ wind: .3, storm: .4, snow: .08 }[state.sky] || .02, now, 2);
    const hour = Math.floor(state.now / 60);
    if (this.lastHour !== null && hour !== this.lastHour && state.speed > 0 && state.speed <= 12) {
      const strokes = state.speed <= 2 ? (hour % 12 || 12) : 1;
      for (let i = 0; i < strokes; i++) this.bell(i * 1.5);
    }
    this.lastHour = hour;
    if (state.speed === 0) return;
    const day = state.now > state.rise - 40 && state.now < state.down;
    if (day && !wet && state.sky !== "snow" && Math.random() < (state.season === "winter" ? .015 : .05)) {
      const base = 2400 + Math.random() * 1700;
      for (let i = 0, n = 2 + Math.random() * 4; i < n; i++) this.tone(base * (1 + Math.random() * .2), i * .11, .08, .035, base * (.8 + Math.random() * .5));
    }
    if (!day && !wet && Math.random() < .006) { this.tone(420, 0, .35, .06, 390); this.tone(420, .65, .12, .05, 410); this.tone(430, .85, .7, .07, 370); }
  }
}
