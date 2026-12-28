/* Whatever's going past on the road, when you're down there on foot. They're solid, and they point the way that they're going. The sides are the
   same pictures as on the map (see WHEELED in traffic.js), and the rest is made up from the shape of them. */
"use strict";

/* Each piece is its outline, seen from the side, and then how far out it goes, and its colour. Any edge can have something on it, counting from the first corner. */
const boxOf = (a, b, low, high) => [[a, low], [b, low], [b, high], [a, high]], BUILT_LIKE = {
  bus: [[boxOf(-23, 23, 3, 21), 8, "#b8412f", { 1: "front", 2: "top", 3: "window" }]],
  milk: [[boxOf(4, 15, 3, 16), 6.5, "#f7f4ea", { 1: "front" }], [boxOf(-17, 4, 3, 6), 6.5, "#7fb0c9", {}], [boxOf(-17, 4, 15, 17), 6.5, "#f7f4ea", {}], [boxOf(-15.5, 3, 6, 11), 5.6, "#fffdf4", { 2: "crates", 3: "bottles" }]],
  bins: [[boxOf(-21, 7, 3, 20), 7.5, "#4d7a45", {}], [boxOf(-24, -19, 4, 17), 6.4, "#35573a", { 3: "hatch" }], [boxOf(8, 20, 3, 16), 7, "#e9e2cf", { 1: "front" }], [boxOf(11, 15, 16, 18.4), 1.6, "#e8a13a", {}]],
  library: [[boxOf(-21, 19, 3, 20), 7.5, "#3d6690", { 1: "front", 3: "door" }]],
  ices: [[boxOf(-17, 7, 3, 18), 7, "#fbe3e8", { 3: "window" }], [[[7, 3], [17, 3], [17, 8], [11, 14], [7, 14]], 7, "#fff", { 1: "lights", 2: "glass" }], [[[-8, 18], [-5, 25], [-11, 25]], 2.6, "#d9a860", {}], [boxOf(-10.6, -5.4, 25, 28.4), 2.4, "#fffaf0", {}]],
  tractor: [[boxOf(-2, 14, 4, 12), 3.6, "#c4553f", { 1: "lights" }], [boxOf(-12, -1, 5, 12), 4.4, "#c4553f", {}], [boxOf(-11, -1, 12, 21), 4.2, "#cfe3ea", { 1: "window", 3: "window" }], [boxOf(-12, 0, 20.4, 23), 5, "#c4553f", {}], [boxOf(8.2, 9.8, 12, 19), .8, "#3b3029", {}]],
  gritter: [[[[-17, 4], [1, 4], [5, 18], [-22, 18]], 7.2, "#e0a83c", { 2: "grit" }], [boxOf(6, 18, 3, 16), 7, "#e0a83c", { 1: "front" }], [boxOf(9, 13, 16, 18.6), 1.6, "#d9792b", {}], [[[18, 0], [22, 0], [22, 3], [18, 9]], 9, "#77797d", {}]],
  car: [[[[-12, 3], [12, 3], [12, 8], [7, 9], [-7, 9], [-12, 8]], 5.6, "#5d87a1", { 1: "lights", 5: "tail" }], [[[-7, 9], [7, 9], [4, 14], [-4, 14]], 5, "#5d87a1", { 1: "glass", 3: "glass" }]],
}, ROAD_SIZE = .06, MINDED = { bus: "the bus", milk: "the milk float", bins: "the bin lorry", library: "the library van", ices: "the ice cream van", tractor: "a tractor", gritter: "the gritter", car: "a car" }, GLASS_IS = "#cfe3ea";
/* What's on an edge. It's w across, and h from the bottom to the top. */
function paintEdge(c, what, colour, w, h) {
  c.fillStyle = colour; c.fillRect(0, 0, w, h); c.strokeStyle = INK; c.lineWidth = .9; const b = (fill, ...at) => { c.fillStyle = fill; c.beginPath(); c.roundRect(...at); c.fill(); c.stroke(); }, both = (draw) => { draw(1); draw(-1); }, m = w / 2;
  const lamps = (fill, y) => both(s => { c.fillStyle = fill; c.beginPath(); c.arc(m + s * (m - 2.4), y, 1.35, 0, 7); c.fill(); c.stroke(); });
  if (what === "front") { b(GLASS_IS, 1.4, 1.8, w - 2.8, h * .4, 1); c.lineWidth = .6; for (const s of [.32, .62]) { c.beginPath(); c.moveTo(w * s, h * .4); c.lineTo(w * s + 2.4, h * .24); c.stroke(); } c.lineWidth = .9; b("#4a3b32", m - 2.6, h * .62, 5.2, h * .16, .6); lamps("#ffe9a3", h * .74); b("#c9c3b4", .8, h - 2.4, w - 1.6, 1.6, .5); }
  if (what === "lights") { b("#4a3b32", m - 1.8, h * .3, 3.6, h * .4, .5); lamps("#ffe9a3", h * .45); }
  if (what === "tail") { lamps("#c4453a", h * .4); b("#fffdf2", m - 2.4, h * .3, 4.8, h * .42, .3); }
  if (what === "glass") b(GLASS_IS, 1, h * .14, w - 2, h * .74, .6);
  if (what === "window") { b(GLASS_IS, 1.8, h * .14, w - 3.6, h * .42, .8); if (h > 12) lamps("#c4453a", h * .8); }
  if (what === "door") { b(GLASS_IS, 1.6, h * .14, m - 2.2, h * .32, .6); b(GLASS_IS, m + .6, h * .14, m - 2.2, h * .32, .6); c.beginPath(); c.moveTo(m, .5); c.lineTo(m, h); c.stroke(); lamps("#c4453a", h * .82); }
  if (what === "hatch") { b("#223a27", 1.6, h * .16, w - 3.2, h * .5, .8); lamps("#c4453a", h * .84); }
  if (what === "crates" || what === "bottles") for (let x = 1.6; x < w - 1.6; x += 2.2) for (let y = what === "crates" ? 1.6 : h / 2; y < h - 1; y += 2.2) { c.lineWidth = .4; c.fillStyle = what === "crates" ? "#b9c7cc" : "#fffdf4"; c.beginPath(); c.arc(x, y, .8, 0, 7); c.fill(); c.stroke(); }
  if (what === "grit") { c.fillStyle = "#c9b489"; c.fillRect(1, 1, w - 2, h - 2); c.fillStyle = "#a08c62"; for (let i = 0; i < 60; i++) c.fillRect(1 + scatter(i, 61) * (w - 2.4), 1 + scatter(i, 62) * (h - 2.4), .5, .5); }
  if (what === "top") { c.fillStyle = "#cf5a45"; c.fillRect(1.5, 1.5, w - 3, h - 3); }
  c.lineWidth = 1; c.strokeRect(.3, .3, w - .6, h - .6);
}
/* One kind of thing: a picture with every bit of it on, and all the flat pieces, as [corners, which way it faces, where on the picture]. */
function buildVehicle(kind) {
  const S = 7, wide = 512, [sheet, c] = footCanvas(wide, 640), flats = [], side = { x: 34, y: 31 }; c.lineJoin = c.lineCap = "round"; c.save(); c.scale(S, S); c.translate(side.x, side.y); wheelsOn(c, kind, 1, 0, false); c.restore();
  let x = 2, y = 36 * S, tall = 0; const cell = (w, h, draw) => { const a = Math.ceil(w * S), b = Math.ceil(h * S); if (x + a + 2 > wide) { x = 2; y += tall + 3; tall = 0; } const at = [x, y]; x += a + 3; tall = Math.max(tall, b); c.save(); c.translate(...at); c.beginPath(); c.rect(0, 0, a, b); c.clip(); c.scale(S, S); draw(c); c.restore(); return [at[0] / wide, at[1] / 640, a / wide, b / 640]; }, made = new Map();
  const solid = (shape, out, colour, on = {}, from = -out) => {
    const picture = (p, q) => [(p + side.x) * S / wide, (side.y - q) * S / 640]; for (const z of [from, out]) { const s = z === out ? 1 : -1; for (let i = 1; i < shape.length - 1; i++) flats.push([[shape[0], shape[i], shape[i + 1]].map(([p, q]) => [p, q, z]), [0, 0, s], [shape[0], shape[i], shape[i + 1]].map(([p, q]) => picture(p, q)), on.side]); }
    shape.forEach(([p, q], i) => { const [r, t] = shape[(i + 1) % shape.length], far = Math.hypot(r - p, t - q), n = [(t - q) / far, -(r - p) / far, 0], flat = Math.abs(n[1]) > .9, what = on[i] || "", key = `${what} ${colour} ${far.toFixed(1)} ${out - from}`, w = out - from; if (!made.has(key)) made.set(key, cell(w, far, () => paintEdge(c, what, colour, w, far))); const [u, v, a, b] = made.get(key), up = t > q || flat && r < p, four = [[p, q, from], [p, q, out], [r, t, out], [r, t, from]], uv = [[u, up ? v + b : v], [u + a, up ? v + b : v], [u + a, up ? v : v + b], [u, up ? v : v + b]]; for (const j of [[0, 1, 2], [0, 2, 3]]) flats.push([j.map(k => four[k]), n, j.map(k => uv[k])]); });
  };
  for (const [shape, out, colour, on] of BUILT_LIKE[kind]) solid(shape, out, colour, on);
  /* The wheels have a picture of their own, so that the ones on this side don't show through to the other. */
  const axles = AXLES[kind], most = Math.max(...BUILT_LIKE[kind].slice(0, 2).map(q => q[1])) + .3; axles.forEach((middle, i) => { const r = kind === "tractor" ? i ? 3.4 : 6.6 : 3.2, thick = kind === "tractor" && !i ? 3 : 2.2, round = [...Array(12)].map((_, k) => [middle + Math.cos(k * Math.PI / 6) * r, r - 1.2 + Math.sin(k * Math.PI / 6) * r]); solid(round, most, "#2c2430", {}, most - thick); solid(round, thick - most, "#2c2430", {}, -most); });
  const front = Math.max(...BUILT_LIKE[kind].flatMap(q => q[0].map(p => p[0]))); return { sheet, flats, long: front, back: -Math.min(...BUILT_LIKE[kind].flatMap(q => q[0].map(p => p[0]))), out: most };
}
/* All of them that are about just now. */
class Convoy {
  constructor(gl, skin) { Object.assign(this, { gl, skin, kinds: new Map(), b: gl.createBuffer(), vao: gl.createVertexArray(), here: [] }); }
  kind(k) { let had = this.kinds.get(k); if (!had) { had = buildVehicle(k); had.t = this.skin(had.sheet); this.kinds.set(k, had); } return had; }
  /* Where each one is, in squares, and which way it's pointing. */
  look(time) { this.here = onTheRoad(time).map(v => { const k = this.kind(v.kind), n = Math.hypot(...v.to) || 1; return { k, kind: v.kind, x: v.x / CELL, z: v.y / CELL, a: v.to[0] / n, b: v.to[1] / n, moving: v.moving }; }); return this.here; }
  /* How far along it somebody is, and how far to one side, from the middle of it. */
  beside(v, x, z) { const p = x - v.x, q = z - v.z; return [p * v.a + q * v.b, q * v.a - p * v.b]; }
  /* Which way to step, if there's one coming, or nothing. */
  mind(x, z) { for (const v of this.here) { const [on, off] = this.beside(v, x, z), room = v.k.out * ROAD_SIZE + .5; if (v.moving && on > -v.k.back * ROAD_SIZE - .3 && on < v.k.long * ROAD_SIZE + 2.2 && Math.abs(off) < room) { const s = off < 0 ? -1 : 1; return [-v.b * s, v.a * s, v.kind]; } } return null; }
  draw(walk) {
    const { gl } = this, sun = [-.3, .8, .52]; for (const v of this.here) {
      if (Math.hypot(v.x - walk.x, v.z - walk.z) > 90) continue; const [on, off] = this.beside(v, walk.x, walk.z), s = ROAD_SIZE; if (on > -v.k.back * s - .1 && on < v.k.long * s + .1 && Math.abs(off) < v.k.out * s + .1) continue; const numbers = [];
      for (const [corners, n, uv] of v.k.flats) { const a = n[0] * v.a - n[2] * v.b, b = n[0] * v.b + n[2] * v.a, lit = .78 + .3 * Math.max(-.3, a * sun[0] + n[1] * sun[1] + b * sun[2]); corners.forEach(([p, q, r], i) => numbers.push(v.x + (p * v.a - r * v.b) * s, (q + 1.2) * s, v.z + (p * v.b + r * v.a) * s, 0, 0, uv[i][0], uv[i][1], lit, 0, 0)); }
      gl.bindVertexArray(this.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(numbers), gl.DYNAMIC_DRAW); [[3, 0], [2, 3], [2, 5], [2, 7]].forEach(([m, from], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, m, gl.FLOAT, false, 40, from * 4); }); gl.bindTexture(gl.TEXTURE_2D, v.k.t); gl.drawArrays(gl.TRIANGLES, 0, numbers.length / 10);
    }
  }
  /* What the headlamps fall on. */
  lamps(dark) { return dark > .2 ? this.here.map(v => { const far = v.k.long * ROAD_SIZE + 1; return [v.x + v.a * far, v.z + v.b * far, dark * .6, 2.6]; }) : []; }
}
