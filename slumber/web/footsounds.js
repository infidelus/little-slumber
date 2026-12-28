/* What you can hear when you're down there on foot (see onfoot.js), and which side it's coming from. All made from scratch, like the rest of the
   sounds in sound.js: footsteps, the river, whatever's going past on the road, sheep, a fire, your dog, and people talking. */
"use strict";

/* What it's like to walk on: how high it sounds, how long each step lasts, how loud, and how hard a knock there is in it. */
const TREAD = { grass: [900, .09, .05, 0], road: [2300, .06, .07, .02], mud: [420, .13, .09, 0], wood: [500, .05, .05, .11], stone: [1500, .04, .06, .07], snow: [3100, .15, .08, 0], leaves: [4200, .12, .06, 0] };
const FOOT_HEARS = { water: 9, wheels: 16, sheep: 11, ducks: 9, talk: 6 };

class FootSounds {
  constructor() { this.gone = 0; this.left = false; this.next = {}; this.loops = null; this.was = null; }
  /* How loud something at x, z is, and how far to the right. */
  bearing(walk, x, z, far) { const a = x - walk.x, b = z - walk.z, n = Math.hypot(a, b); return [Math.max(0, 1 - n / far) ** 1.5, n < .4 ? 0 : (a * Math.cos(walk.yaw) + b * Math.sin(walk.yaw)) / n * .85]; }
  noise(kind, pitch) {
    const { audio } = sound, source = audio.createBufferSource(), filter = audio.createBiquadFilter(), gain = audio.createGain(), side = audio.createStereoPanner(); source.buffer = this.hiss; source.loop = true; filter.type = kind; filter.frequency.value = pitch; gain.gain.value = 0; source.connect(filter).connect(gain).connect(side).connect(sound.master); source.start();
    return { to: (loud, pan) => { gain.gain.setTargetAtTime(loud, audio.currentTime, .3); side.pan.setTargetAtTime(pan, audio.currentTime, .15); }, stop: () => { gain.gain.setTargetAtTime(0, audio.currentTime, .1); source.stop(audio.currentTime + .8); setTimeout(() => side.disconnect(), 1500); } };
  }
  start() { const { audio } = sound, hiss = audio.createBuffer(1, audio.sampleRate * 2, audio.sampleRate), data = hiss.getChannelData(0); for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1; this.hiss = hiss; this.loops = { river: this.noise("bandpass", 620), burner: this.noise("lowpass", 1100), wheels: this.noise("lowpass", 170) }; }
  stop() { sound.indoors = false; if (this.loops) for (const loop of Object.values(this.loops)) loop.stop(); this.loops = null; }
  step(under) {
    const [pitch, length, loud, knock] = TREAD[under], { audio } = sound, t = audio.currentTime, source = audio.createBufferSource(), filter = audio.createBiquadFilter(), gain = audio.createGain(); this.left = !this.left; source.buffer = this.hiss; filter.type = "bandpass"; filter.frequency.value = pitch * (.85 + Math.random() * .3); filter.Q.value = .8;
    gain.gain.setValueAtTime(0, t); gain.gain.linearRampToValueAtTime(loud, t + .008); gain.gain.exponentialRampToValueAtTime(.0004, t + length); sound.from(this.left ? -.18 : .18, 1, () => { source.connect(filter).connect(gain).connect(sound.master); if (knock) sound.tone(150, 0, .07, knock, 70); if (under === "stone") sound.tone(150, .16, .08, knock * .25, 70); }); source.start(t, Math.random() * 1.5); source.stop(t + length + .05);
  }
  baa() { const p = 270 + Math.random() * 120; for (let i = 0; i < 7; i++) sound.tone(p + (i % 2) * 26, i * .075, .1, .05, p - 14, "sawtooth"); }
  woof() { for (const at of [0, .24]) { sound.tone(360, at, .13, .1, 150, "sawtooth"); sound.tone(180, at, .12, .12, 90); } }
  /* Several people running away at once. */
  steps() { for (let i = 0; i < 5; i++) sound.tone(190 + Math.random() * 60, i * .13, .05, .09, 80); }
  giggle() { const p = 620 + Math.random() * 200; for (let i = 0; i < 6; i++) sound.tone(p * (1 + (i % 2) * .12), i * .085, .07, .07, p * .82, "triangle"); }
  /* Somebody saying something, when you can't make out what. */
  mumble(age) { const p = (age < 12 ? 330 : 130 + Math.random() * 90); for (let i = 0, n = 3 + Math.random() * 6; i < n; i++) sound.tone(p * (.9 + Math.random() * .3), i * .13, .11, .045, p * (.8 + Math.random() * .3), "triangle"); }
  /* Not more often than every so many seconds, give or take. */
  due(what, every, now) { if (!(what in this.next)) this.next[what] = now + Math.random() * every; if (now < this.next[what]) return false; this.next[what] = now + every * (.6 + Math.random() * .8); return true; }

  /* Called for every picture that's drawn. */
  hear(walk, room, land, time) {
    if (!sound.on || !sound.audio) return; if (!this.loops) this.start(); sound.indoors = Boolean(room);
    const place = room ? room.p.id : "", far = this.was && this.was[2] === place ? Math.hypot(walk.x - this.was[0], walk.z - this.was[1]) : 0; this.was = [walk.x, walk.z, place]; this.gone += Math.min(far, .5);
    if (walk.fly) { this.gone = 0; const { river, wheels, burner } = this.loops; river.to(0, 0); wheels.to(0, 0); burner.to(walk.fly.burning ? .32 : 0, 0); return; } this.loops.burner.to(0, 0);
    if (this.gone > .68) { this.gone = 0; const c = room ? "" : land.at(Math.floor(walk.x), Math.floor(walk.z)); this.step(room ? room.stone ? "stone" : "wood" : c === "=" ? "stone" : state.snow > 1 ? "snow" : "#,".includes(c) ? "road" : "fa".includes(c) ? "mud" : state.leaves && state.leaves.much > .5 && c === "T" ? "leaves" : "grass"); }
    if (time - (this.looked || 0) < 200) return; this.looked = time; const now = time / 1000, { river, wheels } = this.loops, from = (x, z, reach, play) => { const [loud, pan] = this.bearing(walk, x, z, reach); if (loud > .02) sound.from(pan, loud, play); return loud > .02; };
    if (room) { river.to(0, 0); wheels.to(0, 0); } else {
      let best = FOOT_HEARS.water, wx = 0, wz = 0; const R = FOOT_HEARS.water, X = Math.floor(walk.x), Z = Math.floor(walk.z); for (let z = Z - R; z <= Z + R; z++) for (let x = X - R; x <= X + R; x++) if (land.at(x, z) === "~" && !land.isPond(x, z)) { const n = Math.hypot(x + .5 - walk.x, z + .5 - walk.z); if (n < best) { best = n; wx = x + .5; wz = z + .5; } }
      const [loud, pan] = best < R ? this.bearing(walk, wx, wz, R) : [0, 0]; river.to(state.frozen ? 0 : loud * .16, pan);
      let loudest = 0, side = 0; if (state.speed) for (const v of onTheRoad(time)) if (!/bike|bicycle|horse|pony/.test(v.kind)) { const [l, p] = this.bearing(walk, v.x / CELL, v.y / CELL, FOOT_HEARS.wheels); if (l > loudest) { loudest = l; side = p; } } wheels.to(loudest * .8, side);
    }
    if (!state.speed) return;
    if (room) { if (room.fire && this.due("crackle", .5, now)) from(...room.fire, 8, () => { for (let i = 0; i < 1 + Math.random() * 3; i++) sound.tone(1400 + Math.random() * 2600, Math.random() * .3, .018, .05, 700, "triangle"); }); }
    else {
      const day = state.now > state.rise - 30 && state.now < state.down + 30; if (day && (world.flock || []).length && this.due("sheep", 5, now)) { const i = Math.floor(Math.random() * world.flock.length), [x, y] = flockSpot(i, time); from(x / CELL, y / CELL, FOOT_HEARS.sheep, () => this.baa()); }
      const p = world.places.pond; if (day && !state.frozen && this.due("ducks", 7, now)) from(p.x, p.y, FOOT_HEARS.ducks, () => sound.quack(0));
    }
    if (this.due("talk", room ? 1.1 : 1.6, now)) { const near = room ? [...room.places.values()].filter(q => !q.bed && q.f.id !== state.you).map(q => [q.x, q.z, q.f]) : [...figures.values()].filter(f => !f.inside && !footAway.has(f.id) && f.id !== state.you && Math.hypot(f.x / CELL - walk.x, f.y / CELL - walk.z) < FOOT_HEARS.talk).map(f => [f.x / CELL, f.y / CELL, f]), quiet = room && ["wedding", "service", "council"].some(k => state.events.some(e => e.on && e.key === k && e.place === room.p.name)); if (near.length > 1 && !(quiet && Math.random() < .8)) { const [x, z, f] = near[Math.floor(Math.random() * near.length)]; from(x, z, room ? 12 : FOOT_HEARS.talk, () => this.mumble(f.age)); } }
    if (walk.dog) { const cat = !room && state.cats.some(([, x, y]) => Math.hypot(x - walk.dog.x, y - walk.dog.z) < 3.5); if (cat ? this.due("cat", 14, now) : this.due("dog", 90, now)) from(walk.dog.x, walk.dog.z, 9, () => this.woof()); }
  }
}
