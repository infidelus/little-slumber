/* Throwing a stick for the dog, when you're down there on foot (see onfoot.js). None of it is kept, except by the dog. */
"use strict";

/* What a dog might come back with, how often, and what you'd say about it. */
const FETCHES = [
  ["stick", 11, ["{dog} has brought it back, and would like you to do it again.", "{dog} has brought it back, and won’t let go of it.", "There it is. It’s mostly dribble now.", "{dog} drops it on your foot, and looks at it, and looks at you."]],
  ["branch", 3, ["That isn’t the stick. That’s most of a tree.", "{dog} has found a better one."]],
  ["boot", 2, ["{dog} has brought you a boot. Somebody’s going to be hopping.", "It’s a boot. It’s still warm."]],
  ["brolly", 1, ["{dog} has brought back an umbrella, and there’s nobody under it."]],
  ["sausages", 2, ["{dog} has brought back some sausages. You ought both to leave.", "Those are somebody’s sausages. {dog} says that they were like that."]],
];
const FETCHED = {
  stick(c) { c.strokeStyle = INK; c.lineWidth = 5; c.beginPath(); c.moveTo(-13, -3); c.lineTo(13, -5); c.stroke(); c.strokeStyle = "#8a5a2c"; c.lineWidth = 3; c.stroke(); },
  branch(c) { for (const [colour, w] of [[INK, 6.5], ["#7a4f28", 4.5]]) { c.strokeStyle = colour; c.lineWidth = w; c.beginPath(); c.moveTo(-30, -3); c.lineTo(30, -7); c.moveTo(8, -5); c.lineTo(20, -17); c.moveTo(-12, -4); c.lineTo(-20, -14); c.stroke(); } c.fillStyle = "#5c8a45"; for (const [x, y] of [[21, -19], [26, -15], [-22, -16]]) { c.beginPath(); c.ellipse(x, y, 5, 3, .6, 0, 7); c.fill(); } },
  boot(c) { c.fillStyle = "#4d7a45"; c.strokeStyle = INK; c.lineWidth = 1.8; c.beginPath(); c.moveTo(-7, -24); c.lineTo(3, -24); c.lineTo(3, -9); c.quadraticCurveTo(13, -8, 13, -1); c.lineTo(-7, -1); c.closePath(); c.fill(); c.stroke(); },
  brolly(c) { c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(-20, -5); c.lineTo(18, -5); c.arc(18, -1, 4, -Math.PI / 2, Math.PI / 2); c.stroke(); c.fillStyle = "#c4453a"; c.beginPath(); c.moveTo(-18, -5); c.quadraticCurveTo(-8, -13, 9, -7); c.lineTo(9, -3); c.quadraticCurveTo(-8, 3, -18, -5); c.fill(); c.stroke(); },
  sausages(c) { c.strokeStyle = INK; c.lineWidth = 1.5; for (let i = -2; i < 3; i++) { c.fillStyle = "#c9785a"; c.beginPath(); c.ellipse(i * 11, -5 + Math.abs(i) * 1.8, 6.5, 3.6, i * .25, 0, 7); c.fill(); c.stroke(); } },
};

class Stick {
  constructor() { this.what = null; this.wet = false; }
  /* Where it's got to: "up" in the air, "down" on the ground, or "back" in the dog's mouth. */
  throwIt(walk) { const up = 4.4 + Math.max(-.3, walk.pitch) * 3; Object.assign(this, { at: "up", what: "stick", x: walk.x, z: walk.z, y: .8, side: Math.sin(walk.yaw) * 7, on: -Math.cos(walk.yaw) * 7, v: up, stuck: 0, wet: false }); }
  /* Returns what there is to say, when there is anything. */
  tick(walk, dog, name, dt, land, houses, trees) {
    if (!this.what) return ""; const water = (x, z) => land.at(Math.floor(x), Math.floor(z)) === "~" && !state.frozen, run = (x, z, near) => { const a = x - dog.x, b = z - dog.z, n = Math.hypot(a, b); if (n < near) return true; const k = Math.min(n, 5.6 * dt) / n, side = a * Math.cos(walk.yaw) + b * Math.sin(walk.yaw), clear = (x, z) => !houses.some(h => Math.abs(x - h.x) < h.w / 2 + .3 && Math.abs(z - h.z) < h.d / 2 + .3); if (Math.abs(side) > .3) dog.face = Math.sign(side);
      if (this.stuck > 1 || clear(dog.x + a * k, dog.z + b * k)) { dog.x += a * k; dog.z += b * k; } else { this.stuck += dt; const s = 5.6 * dt * (this.stuck % .5 < .4 ? 1 : -1); if (Math.abs(a) > Math.abs(b) ? clear(dog.x, dog.z + s) : !clear(dog.x + s, dog.z)) dog.z += s; else dog.x += s; } if (water(dog.x, dog.z)) this.wet = true; return false; };
    if (this.at === "up") {
      this.v -= 9.8 * dt; this.y += this.v * dt; const x = this.x + this.side * dt, z = this.z + this.on * dt; if (houses.some(h => Math.abs(x - h.x) < h.w / 2 && Math.abs(z - h.z) < h.d / 2 && this.y < h.top)) { this.side *= -.3; this.on *= -.3; } else { this.x = Math.max(.6, Math.min(land.w - .6, x)); this.z = Math.max(.6, Math.min(land.h - .6, z)); }
      if (this.y < .02) { this.y = 0; this.at = "down"; this.stuck = 0; if (sound.on && sound.audio) water(this.x, this.z) ? sound.plop() : sound.clack(); }
      else if (this.v < 0 && this.y > 1.2 && trees.some(t => Math.hypot(t.x - this.x, t.z - this.z) < .8)) { this.what = null; return `It’s stuck in the tree. ${name} is telling the tree to give it back.`; } run(this.x, this.z, 1.5);
    } else if (this.at === "down") { if (run(this.x, this.z, .5)) { const all = FETCHES.flatMap(q => Array(q[1]).fill(q)); this.found = all[Math.floor(Math.random() * all.length)]; this.what = this.found[0]; this.at = "back"; this.stuck = 0; } }
    else if (run(walk.x + Math.sin(walk.yaw) * 1.6, walk.z - Math.cos(walk.yaw) * 1.6, .45)) { const lines = this.found[2], wet = this.wet; this.what = null; return wet ? `${name} has been in the water, and has come right up close to shake it off.` : lines[Math.floor(Math.random() * lines.length)].replace("{dog}", name); }
    return "";
  }
  /* As something for onfoot.js to put in its crowd: [what, x, z, height off the ground]. */
  seen(walk, dog) { if (!this.what) return null; if (this.at !== "back") return [this.what, this.x, this.z, this.y]; const s = dog.face * .36; return [this.what, dog.x + Math.cos(walk.yaw) * s - Math.sin(walk.yaw) * .06, dog.z + Math.sin(walk.yaw) * s + Math.cos(walk.yaw) * .06, .3]; }
}
