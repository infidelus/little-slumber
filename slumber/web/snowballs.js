/* Snowballs, when you're down there on foot and there's snow lying (see onfoot.js, and slumber/snowballs.py for what people think of it). */
"use strict";

const SNOWFAST = 12, SNOWFALL = 9.8, SNOWBUSY = "throwing snowballs", snowLies = () => state.snow > 1;
const SNOWMISSED = ["That one’s gone in a hedge.", "Nobody saw that.", "You’ve hit the village.", "Close. It wasn’t, but you can say that it was."];
class Snowballs {
  /* `hit(who)` is for when you've got somebody, and `ouch(who)` is for when somebody's got you. */
  constructor(walk, land, houses, trees, away, hit, ouch) { Object.assign(this, { walk, land, houses, trees, away, hit, ouch, up: [], puffs: [], marks: new Map(), face: [], owed: [], wait: 1.5, cold: 0, tried: 0 }); }
  /* Everybody who's out, and could be thrown at. */
  folk() { return [...figures.values()].filter(f => !f.inside && f.id !== state.you && !this.away().has(f.id)).map(f => ({ f, x: f.x / CELL, z: f.y / CELL, tall: f.age < 16 ? .8 : 1.1 })); }
  /* The speed that gets it from here to there, over the ground at `fast`. */
  aim(from, to, fast) { const a = to[0] - from[0], b = to[2] - from[2], far = Math.max(.3, Math.hypot(a, b)), t = far / fast; return [a / t, (to[1] - from[1]) / t + SNOWFALL * t / 2, b / t]; }
  /* It goes where you're looking. If there's somebody more or less there, you're a good enough shot to mean it. */
  throwIt() {
    if (this.cold > 0) return false; this.cold = .38; const w = this.walk, from = [w.x + Math.cos(w.yaw) * .12, FOOT.eye - .1, w.z + Math.sin(w.yaw) * .12]; let best = null;
    for (const p of this.folk()) { const a = p.x - w.x, b = p.z - w.z, far = Math.hypot(a, b), off = Math.abs(Math.atan2(a * Math.cos(w.yaw) + b * Math.sin(w.yaw), a * Math.sin(w.yaw) - b * Math.cos(w.yaw))); if (far < 11 && far > .5 && off < .07 + .22 / far && (!best || off < best.off)) best = { ...p, off, far }; }
    const v = best ? this.aim(from, [best.x, best.tall * .62, best.z], SNOWFAST) : [Math.sin(w.yaw) * SNOWFAST, 1.9 + Math.sin(w.pitch) * SNOWFAST, -Math.cos(w.yaw) * SNOWFAST]; this.up.push({ by: "you", at: from, v, age: 0 }); if (sound.on && sound.audio) sound.tone(260, 0, .16, .04, 520); return true;
  }
  /* Somebody else throws one. They aim at where you are now, so don't be there. */
  theirs(who, to) { const p = this.folk().find(q => q.f.id === who); if (!p) return; const w = this.walk, wild = () => (Math.random() - .5) * .5, goal = to || [w.x + wild() * .6, .6, w.z + wild() * .6]; if (Math.hypot(goal[0] - p.x, goal[2] - p.z) > 12) return; const from = [p.x, p.tall * .85, p.z]; this.up.push({ by: who, at: from, v: this.aim(from, goal, 7.5), age: 0 }); }
  splat(at, big = 1) { this.puffs.push({ at: [...at], age: 0, big }); const far = Math.hypot(at[0] - this.walk.x, at[2] - this.walk.z); if (sound.on && sound.audio && far < 12) { sound.tone(210, 0, .09, .15 / (1 + far * .4), 70, "triangle"); sound.tone(900, 0, .04, .04 / (1 + far * .4), 200); } }
  /* What's in the way of it, if anything is. */
  meets(b) {
    const [x, y, z] = b.at, w = this.walk; if (b.by !== "you" && Math.hypot(x - w.x, z - w.z) < .34 && y < 1.05) return "me";
    for (const p of this.folk()) if (p.f.id !== b.by && Math.hypot(x - p.x, z - p.z) < .3 && y < p.tall) return p; if (y <= .02) return "ground";
    if (this.houses.some(h => Math.abs(x - h.x) < h.w / 2 && Math.abs(z - h.z) < h.d / 2 && y < h.top)) return "wall"; if (state.snowman) { const [a, c] = snowmanSpot(); if (Math.hypot(x - a / CELL, z - c / CELL) < .35 && y < 1.1) return "snowman"; } return this.trees.some(t => Math.hypot(t.x - x, t.z - z) < .22 && y < 1.6) ? "tree" : "";
  }
  /* Returns something to say, when there's anything to say. */
  tick(dt) {
    this.cold -= dt; let said = ""; for (const o of this.owed) if ((o.in -= dt) <= 0) this.theirs(o.who); this.owed = this.owed.filter(o => o.in > 0);
    if ((this.wait -= dt) <= 0) { this.wait = 1.6 + Math.random() * 2.4; const at = this.folk().filter(p => p.f.activity === SNOWBUSY && !p.f.moving); if (at.length) { const p = at[Math.floor(Math.random() * at.length)], near = at.filter(q => q !== p && Math.hypot(q.x - p.x, q.z - p.z) < 9), q = near[Math.floor(Math.random() * near.length)]; if (Math.hypot(p.x - this.walk.x, p.z - this.walk.z) < 7 && (!q || Math.random() < .35)) this.theirs(p.f.id); else if (q) this.theirs(p.f.id, [q.x + (Math.random() - .5) * .9, .5, q.z + (Math.random() - .5) * .9]); } }
    this.up = this.up.filter(b => {
      const steps = Math.ceil(dt * 14 / .12); for (let i = 0; i < steps; i++) { const t = dt / steps; b.v[1] -= SNOWFALL * t; for (let k = 0; k < 3; k++) b.at[k] += b.v[k] * t; const met = this.meets(b); if (!met) continue; this.splat(b.at);
        if (met === "me") { const s = Math.random(); this.face.push({ age: 0, x: .25 + s * .5, y: .22 + Math.random() * .3, n: Math.floor(s * 90) }); this.ouch(b.by); } else if (met.f) { this.marks.set(met.f.id, performance.now()); if (b.by === "you") this.hit(met.f.id); } else if (b.by === "you") { if (met === "snowman") said = `${state.snowman.name.split(",")[0]} didn’t feel a thing. There’s a bit more of him now.`; else if (++this.tried % 5 === 0) said = SNOWMISSED[Math.floor(Math.random() * SNOWMISSED.length)]; } return false; }
      return (b.age += dt) < 5; });
    for (const p of this.puffs) p.age += dt; this.puffs = this.puffs.filter(p => p.age < .5); for (const f of this.face) f.age += dt; this.face = this.face.filter(f => f.age < 3.2); return said;
  }
  /* There's one on its way back, in a moment. */
  answer(who) { this.owed.push({ who, in: .9 + Math.random() * 1.2 }); }
  /* Earth goes up in the same way, when you're digging (see detector.js). */
  earth(at) { this.puffs.push({ at, age: 0, big: 1, earth: true }); }
  clear(dt = 0) { this.up = []; this.owed = []; this.face = []; for (const p of this.puffs) p.age += dt; this.puffs = this.puffs.filter(p => p.earth && p.age < .5); }
  seen(out, cardFor) {
    const white = "#fdfeff", edge = "#9db4c4"; for (const b of this.up) out.push([cardFor("snowball", "", 16, 16, 8, 8, (c) => { c.fillStyle = white; c.strokeStyle = edge; c.lineWidth = 1.2; c.beginPath(); c.arc(0, 0, 6, 0, 7); c.fill(); c.stroke(); }), b.at[0], b.at[2], b.at[1], .014]);
    for (const p of this.puffs) { const n = Math.min(4, Math.floor(p.age * 10)); out.push([cardFor(`${p.earth ? "earth" : "snowpuff"} ${n}`, "", 60, 60, 30, 30, (c) => { c.fillStyle = p.earth ? "#7a5838" : white; c.strokeStyle = p.earth ? "#4a3220" : edge; c.lineWidth = .7; for (let i = 0; i < 13; i++) { const a = scatter(i, 61) * 6.3, far = (3 + n * 5) * (.4 + scatter(i, 62) * .8), r = (4.6 - n * .8) * (.5 + scatter(i, 63) * .7); c.beginPath(); c.arc(Math.cos(a) * far, Math.sin(a) * far + n * n * .8, r, 0, 7); c.fill(); c.stroke(); } }), p.at[0], p.at[2], Math.max(.12, p.at[1]), .014 * p.big]); }
    const now = performance.now(); for (const [id, when] of this.marks) { const f = figures.get(id); if (!f || now - when > 20000) { this.marks.delete(id); continue; } if (f.inside) continue; const x = f.x / CELL, z = f.y / CELL, a = this.walk.x - x, b = this.walk.z - z, n = Math.hypot(a, b) || 1; out.push([cardFor("snowmark", "", 30, 30, 15, 15, (c) => { c.fillStyle = white; c.strokeStyle = edge; c.lineWidth = .8; for (const [x, y, r] of [[0, 0, 5.5], [-5, 3, 3], [5, -3, 3.4], [3, 5, 2.6], [-4, -5, 2.2]]) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } }), x + a / n * .06, z + b / n * .06, f.age < 16 ? .38 : .52, .016]); }
  }
  /* And what it looks like when it's you that's been hit. */
  over(c, W, H, r) {
    for (const f of this.face) {
      const fade = Math.min(1, (3.2 - f.age) / 1.2), size = Math.min(W, H) * .13, x = f.x * W, y = f.y * H + f.age * f.age * H * .02, lumps = []; for (let i = 0; i < 11; i++) { const a = i / 11 * Math.PI * 2, far = size * (.45 + scatter(i + f.n, 64) * .45); lumps.push([Math.cos(a) * far, Math.sin(a) * far, size * (.24 + scatter(i + f.n, 65) * .22)]); } lumps.push([0, 0, size * .66]);
      for (let i = 0; i < 3; i++) for (let k = 0, x = (scatter(i + f.n, 68) - .5) * size * 1.2; k < 5; k++) lumps.push([x, size * .5 + k * f.age * size * .11, size * (.13 - k * .012)]); for (let i = 0; i < 8; i++) { const a = scatter(i + f.n, 65) * 6.3, far = size * (1.15 + scatter(i, 66) * .7); lumps.push([Math.cos(a) * far, Math.sin(a) * far + f.age * 9 * r, size * (.04 + scatter(i, 67) * .08)]); }
      c.globalAlpha = .96 * fade; for (const [colour, more, up] of [["#a9c0cf", 1.6 * r, 0], ["#dfe9ef", 0, 0], ["#fcfeff", -size * .035, -size * .035]]) { c.fillStyle = colour; for (const [a, b, s] of lumps) if (s + more > 0) { c.beginPath(); c.arc(x + a, y + b + up, s + more, 0, 7); c.fill(); } }
    }
    c.globalAlpha = 1;
  }
}
/* Straight to the snow. */
function drawSnowFight() { return drawOnFoot("", "snow"); }
