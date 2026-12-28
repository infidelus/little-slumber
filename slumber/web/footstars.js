/* The night sky, when you're down there on foot (see onfoot.js). It's the same sky as the star map in stars.js: every star, the Moon and
   the planets are where they really are, for the village's own date and time. Any picture that you've found is joined up. */
"use strict";

/* A star's place is an arrow, and "round" turns it to where it is over the village: east, north, up. In here, north is away from you, so it's minus. */
const FOOT_STARS_VERTEX = `#version 300 es
in vec3 place; in vec4 look; uniform mat3 round; uniform vec4 turn; uniform vec4 lens; uniform sampler2D skin; uniform vec4 air; uniform float big;
out vec4 how;
void main() {
  vec3 e = round * place, d = vec3(e.x, e.z, -e.y), across = vec3(turn.x, 0., turn.y), ahead = vec3(turn.y, 0., -turn.x);
  float x = dot(d, across), z = dot(d, ahead), up = d.y * turn.z - z * turn.w; z = z * turn.z + d.y * turn.w; gl_Position = vec4(x * lens.x, up * lens.y, z * .99, z);
  float cloud = textureLod(skin, vec2(atan(d.x, -d.z) / 6.2831853 + air.w, .25 + clamp((d.y - .06), .005, .995) * .5), 0.).a * air.y; gl_PointSize = look.w * big;
  how = vec4(look.rgb, air.x * smoothstep(.03, .2, d.y) * (1. - cloud));
}`;
const FOOT_STARS = `#version 300 es
precision highp float;
in vec4 how; uniform float dots; out vec4 done;
void main() { float far = length(gl_PointCoord - .5) * 2., k = dots > .5 ? smoothstep(1., .55, far) + .35 * smoothstep(1., 0., far) : 1.; done = vec4(how.rgb * how.a * k, 1.); }`;

class FootStars {
  constructor(gl, program) { this.gl = gl; this.p = program(FOOT_STARS_VERTEX, FOOT_STARS); this.d = null; this.asked = -1e9; this.t = null; this.falls = []; this.next = 0; this.what = null; }
  /* Whether there's anything to see: it has to be dark, and clear. */
  get out() { return Boolean(this.d) && darkness() > .5 && ["clear", "wind"].includes(state.sky); }
  async load() {
    const [text, chart, d] = await Promise.all([starList ? "" : fetch("stars.txt").then(r => { if (!r.ok) throw new Error("stars"); return r.text(); }), this.chart || get("chart"), get("stars?turn=0")]);
    if (!starList) starList = text.split("\n").filter(l => l && l[0] !== "#").map(l => { const [round, high, bright, colour, ...name] = l.split(" "); return { at: arrow(+round, +high), round: +round, bright: +bright, colour, name: name.join(" ").trim() }; });
    this.chart = chart; this.d = d; if (!this.stars) { const shade = (k) => STARLIGHT[k].split(",").map(n => n / 255); this.stars = this.heap(starList.flatMap(s => { const k = Math.max(.22, Math.min(1, 1.12 - s.bright * .16)); return [...s.at, ...shade(s.colour).map(q => q * k), Math.max(2.2, 7.6 - s.bright * 1.25)]; })); }
    const lines = [...d.found, ...d.yours].flatMap(f => f.lines.flatMap(l => l.slice(1).flatMap((b, i) => [l[i], b]))); if (this.lines) this.gl.deleteVertexArray(this.lines.vao); this.lines = this.heap(lines.flatMap(i => [...starList[i].at, .2, .27, .42, 1]));
    const far = d.wanderers.filter(w => w.name !== "The Moon"); if (this.far) this.gl.deleteVertexArray(this.far.vao); this.far = this.heap(far.flatMap(w => [...arrow(...w.at), 1, .93, .78, Math.max(6, 10 - w.bright * 1.2)]));
  }
  heap(numbers) { const { gl } = this, vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(numbers), gl.STATIC_DRAW); [[0, 3, 0], [3, 4, 3]].forEach(([i, n, from]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 28, from * 4); }); return { vao, n: numbers.length / 7 }; }
  /* Asks again now and then, as the Moon doesn't stay where it is. */
  keepUp(time) { if (darkness() < .3 || !["clear", "wind"].includes(state.sky)) return; if (time - this.asked > 30000) { this.asked = time; this.load().catch(() => {}); } if (!this.d) return; this.t = this.t === null || Math.abs(state.t - this.t) > 30 || calm ? state.t : this.t + (state.t - this.t) * .06; this.round = overhead(this.d.days + (this.t - this.d.t) / 1440, this.d.latitude, this.d.longitude); }
  /* From an address in the sky to [right, up, towards you], like everything else down there. */
  at(v) { const [e, n, u] = apply(this.round, v); return [e, u, -n]; }
  get moon() { const m = this.d.wanderers.find(w => w.name === "The Moon"); return !m || !m.up || this.d.moon === undefined ? null : this.at(arrow(...m.at)); }
  get sun() { return this.at(arrow(...this.d.sun)); }
  get pole() { return this.at(arrow(192.86, 27.13)); }
  draw(turn, lens, air, big) {
    const { gl, p: { p, u } } = this; gl.useProgram(p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniformMatrix3fv(u.round, true, this.round.flat()); gl.uniform4fv(u.turn, turn); gl.uniform4fv(u.lens, lens); gl.uniform4fv(u.air, air); gl.uniform1i(u.skin, 0);
    gl.uniform1f(u.dots, 0); gl.uniform1f(u.big, 1); if (this.lines.n) { gl.bindVertexArray(this.lines.vao); gl.drawArrays(gl.LINES, 0, this.lines.n); } gl.uniform1f(u.dots, 1); gl.uniform1f(u.big, big); for (const q of [this.stars, this.far]) if (q.n) { gl.bindVertexArray(q.vao); gl.drawArrays(gl.POINTS, 0, q.n); } gl.disable(gl.BLEND);
  }
  /* What you're looking at: the nearest thing with a name to the middle of what you can see. */
  look(yaw, pitch) {
    const way = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)], off = (v) => Math.acos(Math.max(-1, Math.min(1, v[0] * way[0] + v[1] * way[1] + v[2] * way[2]))) / DEG, { d, chart } = this, found = [], add = (key, v, reach, name, says, wide) => { const n = off(v); if (v[1] > .04 && n < reach) found.push({ key, v, name, says, wide, n: n / reach }); };
    const [m] = [this.moon]; if (m) { const w = d.wanderers.find(w => w.name === "The Moon"); add("moon", m, 11, "The Moon", `${w.looks[0].toUpperCase() + w.looks.slice(1)}, and it’s ${w.far} away.`, 3.4); }
    for (const w of d.wanderers) if (w.name !== "The Moon") add(w.name, this.at(arrow(...w.at)), 8, w.name, `It’s ${w.far} away. ${chart.planets[w.name] || ""}`, 1.3);
    for (const [i, [far, more]] of Object.entries(chart.facts)) { const s = starList[i]; add(`star ${i}`, this.at(s.at), 6.5 - Math.max(0, s.bright) * .8, s.name, `${far ? `It’s ${far} light years away. ` : ""}${more || ""}`, 1.1); }
    for (const f of [...d.found, ...d.yours]) { const all = [...new Set(f.lines.flat())].map(i => this.at(starList[i].at)); add(`fig ${f.key || f.id}`, middle(all), 14, f.name, f.proper ? "You found that one." : "You made that one up.", Math.max(...all.map(v => Math.acos(Math.min(1, v[0] * middle(all)[0] + v[1] * middle(all)[1] + v[2] * middle(all)[2])) / DEG)) + 1.5); }
    return this.what = found.sort((a, b) => a.n - b.n)[0] || null;
  }
  /* A ring round it, and anything that's falling. "put" says where on the picture something is. */
  over(c, W, H, r, time, put, looking) {
    const k = (v) => put([v[0] * 60, v[1] * 60, v[2] * 60]); if (looking && this.what && this.what.v) { const p = k(this.what.v); if (p) { const wide = Math.max(9 * r, Math.tan(this.what.wide * DEG) * H / 2 / Math.tan(FOOT.wide / 2)); c.strokeStyle = "#ffd878aa"; c.lineWidth = 1.5 * r; c.beginPath(); c.arc(p[0], p[1], wide, 0, 7); c.stroke(); c.font = `${16 * r}px Alegreya, Georgia, serif`; c.textAlign = "center"; c.fillStyle = "#ffe3a0"; c.fillText(this.what.name, p[0], p[1] + wide + 14 * r); } }
    if (calm || !state.speed) return; if (time > this.next) { if (this.next) { const az = Math.random() * 6.283, h = .6 + Math.random() * .7, way = Math.random() * 6.283; this.falls.push({ born: time, from: [az, h], to: [az + Math.cos(way) * .3, Math.max(.5, h + Math.sin(way) * .2)] }); } const many = this.d.shower ? this.d.shower.many : 0; this.next = time + (6000 + Math.random() * 40000) / (1 + many / 25); }
    this.falls = this.falls.filter(f => time - f.born < 900); for (const f of this.falls) { const t = (time - f.born) / 900, spot = (q) => { const a = f.from[0] + (f.to[0] - f.from[0]) * q, h = f.from[1] + (f.to[1] - f.from[1]) * q; return k([Math.sin(a) * Math.cos(h), Math.sin(h), -Math.cos(a) * Math.cos(h)]); }, a = spot(Math.max(0, t - .3)), b = spot(t); if (!a || !b) continue; const g = c.createLinearGradient(...a.slice(0, 2), ...b.slice(0, 2)); g.addColorStop(0, "#ffffff00"); g.addColorStop(1, `rgba(255,255,240,${1 - t})`); c.strokeStyle = g; c.lineWidth = 2.2 * r; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
  }
}
