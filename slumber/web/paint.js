/* The painter: turns the grid of letters from Python into an illustrated map.
 *
 * Everything that does not move is painted once on to a big hidden canvas and
 * reused. It is only repainted when the season or the snow changes.
 */
"use strict";

/* The outside of a cottage: what it is made of, and the colour of the door. The front garden (garden.js) needs to know as well. */
function homeLooks(p) {
  const s = p.style, pick = (list, n) => list[Math.floor(s / n) % list.length], thatch = s % 7 < 3;
  return { wall: pick(["#efe3c8", "#e8c9b4", "#d9d0bd", "#c98d6d", "#dfe0d0", "#ecd59a"], 1), thatch, roof: thatch ? "#b99a5b" : pick(["#a85d42", "#6d6f78", "#8c5a48", "#77706a"], 6), beams: s % 5 === 0, door: pick(["#3f6b63", "#a3412f", "#33507a", "#7b4a6b", "#c08a2d", "#4b6a3a"], 4) };
}
const CELL = 16;                      // size of one map square, in painting units
const SHARP = 2.5;                    // extra detail, so that zooming in stays crisp
const INK = "#38322c";

const PALETTES = {
  spring: { grass: "#a3b86c", fleck: "#8da558", green: "#b4c878", leaf: ["#8fb255", "#a6c168", "#7da04c"], field: "#a98a5e", furrow: "#8fa75a", flower: ["#f4d35e", "#f3b6c5", "#fff"] },
  summer: { grass: "#9caf5f", fleck: "#859a4b", green: "#aac16c", leaf: ["#64863d", "#769848", "#567535"], field: "#d9b75f", furrow: "#c29d48", flower: ["#d9534f", "#f4d35e", "#a079b8", "#fff"] },
  autumn: { grass: "#a9a65f", fleck: "#93904c", green: "#b3b069", leaf: ["#c4803a", "#b5602e", "#d3a546", "#8d8a42"], field: "#a07b52", furrow: "#86643f", flower: ["#c77a3b", "#8a4a5e"] },
  winter: { grass: "#a0a57a", fleck: "#8b9066", green: "#abb083", leaf: ["#7a6a58"], field: "#8d735a", furrow: "#775f49", flower: ["#8d9a70"] },
};

/* A repeatable random number for each square, so the grass never shimmers. */
function scatter(x, y, n = 0) {
  const v = Math.sin(x * 127.1 + y * 311.7 + n * 74.7) * 43758.5453;
  return v - Math.floor(v);
}

class Painter {
  constructor(world) {
    this.world = world;
    this.rows = world.map;
    this.w = this.rows[0].length;
    this.h = this.rows.length;
    this.windows = {};                // place id -> little rectangles that light up at night
    this.chimneys = {};
    this.sheet = document.createElement("canvas");
    this.sheet.width = this.w * CELL * SHARP;
    this.sheet.height = this.h * CELL * SHARP;
    this.key = "";
  }

  at(x, y) { return (this.rows[y] || "")[x]; }

  /* The pond is water too, but it is painted as one smooth shape of its own. */
  isPond(x, y) { const p = this.world.places.pond; return Math.abs(x - p.x) < 6 && Math.abs(y - p.y + 2) < 4; }

  /* Repaint only if the look of the land has changed. */
  refresh(state) {
    const key = [state.season, Math.round(state.snow / 2), state.frozen, state.month === 12, state.decor, state.veg, state.built].join();
    if (key === this.key) return;
    this.key = key;
    this.snow = state.snow;
    this.frozen = state.frozen;
    this.christmas = state.month === 12;
    this.veg = state.veg;
    const has = (k) => state.decor.includes(k);
    this.pal = PALETTES[state.season];
    const c = this.c = this.sheet.getContext("2d");
    c.setTransform(SHARP, 0, 0, SHARP, 0, 0);
    c.lineJoin = c.lineCap = "round";
    this.ground();
    this.water();
    this.roads();
    this.crops();
    // Upright things are painted from the back of the map to the front.
    const upright = [];
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      const t = this.at(x, y);
      if (t === "T") upright.push([y + scatter(x, y, 3) * .5, () => this.tree(x, y)]);
      if (t === "^") upright.push([y, () => this.flowers(x, y)]);
    }
    for (const p of Object.values(this.world.places)) {
      if (!p.outdoors) upright.push([p.y + p.h - .4, () => this.building(p)]);
    }
    const g = this.world.places.green, yard = this.world.places.churchyard, a = this.world.places.allotments;
    upright.push([g.y, () => this.bench(g.x * CELL + 22, g.y * CELL + 6)]);
    for (let i = 0; i < 6; i++) upright.push([yard.y + (i % 2), () => this.headstone(yard.x * CELL - 20 + (i % 3) * 15, yard.y * CELL - 4 + (i % 2) * 17)]);
    upright.push([a.y - 2, () => this.shed(43 * CELL + 6, 32 * CELL)]);
    upright.push([33, () => this.scarecrow(69.5 * CELL, 36 * CELL)]);
    for (const [key] of state.built) for (const [x, y] of builtSpots(key, this.world.places)) upright.push([y / CELL - .5, () => { this.c.save(); this.c.translate(x, y); BUILT[key](this); this.c.restore(); }]);
    if (this.christmas) upright.push([g.y + 1.1, () => this.christmasTree(g.x * CELL - 14, g.y * CELL + 26)]);
    // Decorations for whatever is on today.
    const gx = g.x * CELL, gy = g.y * CELL, dry = this.world.places.pond.x < g.x ? 46 : -46;   // away from the pond
    if (has("fete") || has("harvest")) {
      upright.push([g.y - 1, () => this.tent(gx - 62, gy + 6, 44, "#c4453a")], [g.y + .3, () => this.tent(gx + 48, gy + 18, 32, "#3d6690")], [g.y + 2, () => this.tent(gx + 8, gy + 48, 26, "#4d7a45")]);
      upright.push([g.y + 3.4, () => this.bunting(gx - 74, gy - 12, gx + 86, gy - 4)]);
    }
    if (has("concert")) upright.push([28.2, () => this.bandstand(...standSpot())]);
    if (has("mayday")) upright.push([g.y + 1.5, () => this.maypole(gx - 12, gy + 34)]);
    if (has("sport") || has("boxing")) upright.push([g.y - 1, () => state.month >= 5 && state.month <= 9 ? this.wickets(gx + dry, gy + 30) : this.goals(gx + dry, gy + 28)]);
    if (has("halloween")) for (const p of Object.values(this.world.places)) if (p.kind === "home" || p.kind === "hall") upright.push([p.y + p.h, () => this.pumpkin((p.door[0] + 1.1) * CELL, p.y * CELL + p.h * CELL + 4)]);
    if (has("wedding")) upright.push([this.world.places.church.y + 9, () => { const c = this.world.places.church; this.bunting(c.x * CELL + 26, (c.y + c.h) * CELL - 30, (c.x + c.w) * CELL, (c.y + c.h) * CELL - 30); }]);
    upright.sort((p, q) => p[0] - q[0]).forEach(u => u[1]());
  }

  ground() {
    const { c, pal } = this, W = this.w * CELL, H = this.h * CELL;
    c.fillStyle = pal.grass; c.fillRect(0, 0, W, H);
    // Broad washes of slightly different green, like watercolour.
    for (let i = 0; i < 90; i++) {
      const x = scatter(i, 1) * W, y = scatter(i, 2) * H, r = 40 + scatter(i, 3) * 110;
      const wash = c.createRadialGradient(x, y, 0, x, y, r);
      const tint = i % 2 ? "255,250,210" : "70,90,50";
      wash.addColorStop(0, `rgba(${tint},.11)`); wash.addColorStop(1, `rgba(${tint},0)`);
      c.fillStyle = wash; c.fillRect(x - r, y - r, r * 2, r * 2);
    }
    const g = this.world.places.green;
    c.fillStyle = pal.green; c.beginPath(); c.ellipse(27.5 * CELL, 28.5 * CELL, 10 * CELL, 5.1 * CELL, 0, 0, 7); c.fill();
    c.strokeStyle = pal.fleck; c.lineWidth = 1; c.globalAlpha = .5; c.stroke(); c.globalAlpha = 1;
    c.strokeStyle = pal.fleck; c.lineWidth = .9;
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      if (!".g^T".includes(this.at(x, y))) continue;
      for (let n = 0; n < 2; n++) if (scatter(x, y, n) > .55) {
        const px = (x + scatter(x, y, n + 5)) * CELL, py = (y + scatter(x, y, n + 9)) * CELL;
        c.beginPath(); c.moveTo(px - 1.6, py); c.lineTo(px - .6, py - 3); c.moveTo(px + 1, py); c.lineTo(px + 1.2, py - 3.6); c.stroke();
      }
    }
    if (this.snow > .5) {
      c.fillStyle = `rgba(244,247,250,${Math.min(.93, .3 + this.snow * .09)})`; c.fillRect(0, 0, W, H);
      c.fillStyle = "rgba(150,170,195,.16)";
      for (let i = 0; i < 260; i++) { c.beginPath(); c.ellipse(scatter(i, 8) * W, scatter(i, 9) * H, 9 + scatter(i, 7) * 16, 3, 0, 0, 7); c.fill(); }
    }
  }

  /* Fill every square of one kind as a single soft-edged shape. */
  region(kind, colour, soft, grow = 0, joins = kind) {
    const c = this.c;
    c.fillStyle = c.strokeStyle = colour; c.lineWidth = soft + grow;
    c.beginPath();
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      if (kind.includes(this.at(x, y))) c.rect(x * CELL + soft / 2, y * CELL + soft / 2, CELL - soft, CELL - soft);
    }
    c.fill(); c.stroke();
    // Close the gaps between neighbouring squares.
    c.lineWidth = CELL - 2 + grow; c.beginPath();
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      if (!kind.includes(this.at(x, y))) continue;
      const mx = (x + .5) * CELL, my = (y + .5) * CELL;
      for (const [dx, dy] of [[1, 0], [0, 1], [1, 1], [-1, 1], [-1, 0], [0, -1]]) {
        if (joins.includes(this.at(x + dx, y + dy) || "?")) { c.moveTo(mx, my); c.lineTo(mx + dx * CELL, my + dy * CELL); }
      }
    }
    c.stroke();
  }

  water() {
    const c = this.c;
    const shade = this.frozen ? ["#8fa3ad", "#c9d8de", "#dce7ea"] : ["#54727a", "#7fa8ad", "#93b9ba"];
    const bank = this.snow > 2 ? "#aebcc6" : "#7d8050";
    // The river follows the middle of each row of water, as one flowing curve.
    const middle = this.rows.map((row, y) => {
      const wet = [...row].map((t, x) => (t === "~" || t === "=") && !this.isPond(x, y) ? x : -1).filter(x => x >= 0);
      return [(wet.reduce((a, b) => a + b, 0) / wet.length + .5) * CELL, (y + .5) * CELL];
    });
    for (const [colour, width] of [[bank, 58], [shade[0], 53], [shade[1], 48]]) {
      c.strokeStyle = colour; c.lineWidth = width; c.lineCap = "butt"; c.beginPath(); c.moveTo(middle[0][0], -20);
      for (let i = 0; i < middle.length - 3; i += 3) { const [a, b] = middle[i], [d, e] = middle[i + 3]; c.quadraticCurveTo(a, b, (a + d) / 2, (b + e) / 2); }
      c.lineTo(middle.at(-1)[0], this.h * CELL + 20); c.stroke();
    }
    c.lineCap = "round";
    const p = this.world.places.pond, px = (p.x + .5) * CELL, py = (p.y - 1.5) * CELL;
    for (const [colour, grow] of [[bank, 5], [shade[0], 2.5], [shade[1], 0]]) {
      const a = 54 + grow, b = 26 + grow; c.fillStyle = colour; c.beginPath();
      c.moveTo(px - a, py + 3); c.bezierCurveTo(px - a, py - b, px - a * .3, py - b * 1.15, px + a * .15, py - b * .85);
      c.bezierCurveTo(px + a * .8, py - b * .8, px + a * 1.05, py - b * .2, px + a, py + 4);
      c.bezierCurveTo(px + a * .9, py + b, px + a * .3, py + b * .9, px, py + b); c.bezierCurveTo(px - a * .6, py + b * 1.1, px - a, py + b * .7, px - a, py + 3); c.fill();
    }
    c.strokeStyle = shade[2]; c.lineWidth = 1.3; c.beginPath();
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      if (this.at(x, y) !== "~" || scatter(x, y) < .5) continue;
      const px = x * CELL + 3, py = (y + .2 + scatter(x, y, 2) * .6) * CELL;
      if (this.frozen) { c.moveTo(px, py); c.lineTo(px + 6, py - 4); }
      else { c.moveTo(px, py); c.quadraticCurveTo(px + 3, py - 2, px + 5, py); c.quadraticCurveTo(px + 8, py + 2, px + 10, py); }
    }
    c.stroke();
    // Reeds along the banks.
    c.strokeStyle = this.pal === PALETTES.winter ? "#8f8259" : "#6c8045"; c.lineWidth = 1.2; c.beginPath();
    for (let y = 1; y < this.h; y++) for (let x = 1; x < this.w - 1; x++) {
      if (this.at(x, y) !== "." || (this.at(x + 1, y) !== "~" && this.at(x - 1, y) !== "~") || scatter(x, y, 4) < .5) continue;
      const px = (x + (this.at(x + 1, y) === "~" ? .85 : .15)) * CELL, py = (y + .8) * CELL;
      for (let i = -1; i < 2; i++) { c.moveTo(px + i * 2, py); c.lineTo(px + i * 3.2, py - 8 - scatter(x, i) * 4); }
    }
    c.stroke();
  }

  roads() {
    const c = this.c, snowy = this.snow > 1.5;
    this.region(",", snowy ? "#c9c6bd" : "#c2ab7e", 8, -5, ",#");
    this.region("#=", snowy ? "#a8a69f" : "#8f7f5f", 4, 0);
    this.region("#=", snowy ? "#dad8d1" : "#d2bf94", 4, -3);
    c.fillStyle = snowy ? "#b5b2aa" : "#b7a275";
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      if (this.at(x, y) === "#") for (let n = 0; n < 2; n++) {
        c.beginPath(); c.ellipse((x + scatter(x, y, n)) * CELL, (y + scatter(x, y, n + 3)) * CELL, 1.4, .9, 0, 0, 7); c.fill();
      }
    }
    // The bridge has a stone wall on either side.
    const deck = [];
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (this.at(x, y) === "=") deck.push([x, y]);
    const xs = deck.map(d => d[0]), left = Math.min(...xs) * CELL - 4, right = (Math.max(...xs) + 1) * CELL + 4;
    const top = Math.min(...deck.map(d => d[1])) * CELL, bottom = (Math.max(...deck.map(d => d[1])) + 1) * CELL;
    c.fillStyle = "#bdb29b"; c.strokeStyle = INK; c.lineWidth = 1;
    for (const y of [top - 4, bottom - 2]) {
      c.fillRect(left, y, right - left, 6); c.strokeRect(left, y, right - left, 6);
      for (let x = left + 8; x < right; x += 9) { c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + 6); c.stroke(); }
      if (snowy) { c.fillStyle = "#fff"; c.fillRect(left, y - 1.5, right - left, 2.5); c.fillStyle = "#bdb29b"; }
    }
  }

  crops() {
    const { c, pal } = this;
    const cover = this.snow > 3;
    this.region("f", cover ? "#dfe2e2" : pal.field, 1);
    this.region("a", cover ? "#dcdcd8" : "#94784f", 1);
    c.lineWidth = 2.4;
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      const t = this.at(x, y), px = x * CELL, py = y * CELL;
      if (t === "f") {
        c.strokeStyle = cover ? "#c3c6c4" : pal.furrow; c.beginPath();
        for (const d of [4, 12]) { c.moveTo(px, py + d); c.quadraticCurveTo(px + 8, py + d - 1.5, px + 16, py + d); }
        c.stroke();
      }
      if (t === "a" && (y === 32 || y === 36)) {
        const colours = pal === PALETTES.winter ? ["#6d8a5b", "#7c8f63"] : ["#5e8b42", "#84a84c", "#4d7a4d"];
        for (let i = 0; i < 2; i++) {
          c.fillStyle = colours[(y + i) % colours.length];
          c.beginPath(); c.arc(px + 4 + i * 8, py + 7, 3.4, 0, 7); c.fill();
          if (cover) { c.fillStyle = "#fff"; c.beginPath(); c.arc(px + 4 + i * 8, py + 5.6, 2.5, 0, 7); c.fill(); }
        }
      }
    }
    this.plots(cover);
  }

  /* Eight plots, with a path between, and in each of them one vegetable that matters. */
  plots(cover) {
    const c = this.c, [veg, sizes] = this.veg;
    c.strokeStyle = cover ? "#c9ccc8" : "#7a6140"; c.lineWidth = 1;
    sizes.forEach((size, n) => {
      const p = plotAt(n);
      if (this.at(p.x / CELL, p.y / CELL + 1) !== "a") return;
      c.strokeRect(p.x + 1.5, p.y + 1.5, p.w - 3, p.h - 3);
      if (!size) return;
      c.save(); c.translate(p.x + p.w / 2, p.y + p.h - 5); this.shadow(1, 0, 3 + size * .9, 2); VEG[veg](c, 7 + size * 1.5); c.restore();
    });
  }

  shadow(x, y, rx, ry) { this.c.fillStyle = "rgba(40,40,60,.2)"; this.c.beginPath(); this.c.ellipse(x, y, rx, ry, 0, 0, 7); this.c.fill(); }

  tree(x, y) {
    const c = this.c, s = (k) => scatter(x, y, k);
    const px = (x + .2 + s(1) * .6) * CELL, py = (y + .6 + s(2) * .4) * CELL, r = 8 + s(3) * 4;
    this.shadow(px + 3, py, r, 3.5);
    const fir = s(4) > .8;
    if (fir) {
      c.strokeStyle = "#4a3b2c"; c.lineWidth = 2.5; c.beginPath(); c.moveTo(px, py); c.lineTo(px, py - 5); c.stroke();
      for (let i = 0; i < 3; i++) {
        c.fillStyle = ["#3f5f47", "#49694c", "#547553"][i];
        const w = 9 - i * 2.4, b = py - 4 - i * 7;
        c.beginPath(); c.moveTo(px - w, b); c.lineTo(px, b - 12); c.lineTo(px + w, b); c.closePath(); c.fill();
        if (this.snow > 1) { c.fillStyle = "#f4f7f9"; c.beginPath(); c.moveTo(px - w * .5, b - 6); c.lineTo(px, b - 12); c.lineTo(px + w * .5, b - 6); c.quadraticCurveTo(px, b - 4, px - w * .5, b - 6); c.fill(); }
      }
      return;
    }
    c.strokeStyle = "#5b4736"; c.lineWidth = 2.4;
    c.beginPath(); c.moveTo(px, py); c.lineTo(px, py - r); c.stroke();
    if (this.pal === PALETTES.winter) {
      c.lineWidth = 1.2; c.beginPath();
      for (let i = 0; i < 7; i++) {
        const a = -2.7 + i * .38, len = r * (1 + s(i + 5) * .5), sx = px, sy = py - r * .7;
        const ex = sx + Math.cos(a) * len, ey = sy + Math.sin(a) * len;
        c.moveTo(sx, sy); c.lineTo(ex, ey);
        c.moveTo((sx + ex) / 2, (sy + ey) / 2); c.lineTo((sx + ex) / 2 + Math.cos(a + .7) * 4, (sy + ey) / 2 + Math.sin(a + .7) * 4);
      }
      c.stroke();
      if (this.snow > 1) { c.strokeStyle = "rgba(255,255,255,.85)"; c.lineWidth = 1; c.beginPath(); c.arc(px, py - r * .7, r * 1.05, -2.4, -.7); c.stroke(); }
      return;
    }
    const leaf = this.pal.leaf[Math.floor(s(6) * this.pal.leaf.length)], cy = py - r * 1.35;
    c.fillStyle = leaf;
    for (const [dx, dy, k] of [[-.5, .2, .7], [.5, .2, .7], [0, -.35, .8], [0, .15, .85]]) { c.beginPath(); c.arc(px + dx * r, cy + dy * r, r * k, 0, 7); c.fill(); }
    c.fillStyle = "rgba(255,250,200,.2)"; c.beginPath(); c.arc(px - r * .3, cy - r * .4, r * .5, 0, 7); c.fill();
    c.fillStyle = "rgba(30,40,30,.17)"; c.beginPath(); c.arc(px + r * .4, cy + r * .4, r * .6, 0, 7); c.fill();
    if (this.pal === PALETTES.spring && s(7) > .62) {
      c.fillStyle = "#f7dfe6"; for (let i = 0; i < 9; i++) { c.beginPath(); c.arc(px + (s(i + 20) - .5) * r * 1.7, cy + (s(i + 30) - .5) * r * 1.5, 1.6, 0, 7); c.fill(); }
    }
  }

  flowers(x, y) {
    const c = this.c;
    for (let i = 0; i < 6; i++) {
      const px = (x + .1 + scatter(x, y, i) * .8) * CELL, py = (y + .15 + scatter(x, y, i + 7) * .5) * CELL;
      c.fillStyle = "#6b8547"; c.beginPath(); c.arc(px, py + 1.5, 2.6, 0, 7); c.fill();
      c.fillStyle = this.snow > 1 ? "#fff" : this.pal.flower[i % this.pal.flower.length];
      c.beginPath(); c.arc(px, py, 1.5, 0, 7); c.fill();
    }
  }

  box(x, y, w, h, fill) {
    const c = this.c; c.fillStyle = fill; c.strokeStyle = INK; c.lineWidth = 1.1;
    c.beginPath(); c.rect(x, y, w, h); c.fill(); c.stroke();
  }

  shape(points, fill) {
    const c = this.c; c.fillStyle = fill; c.strokeStyle = INK; c.lineWidth = 1.1;
    c.beginPath(); points.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); c.fill(); c.stroke();
  }

  window(p, x, y, w = 7, h = 7) {
    this.box(x, y, w, h, "#5d7178");
    const c = this.c; c.strokeStyle = "#f3ecdc"; c.lineWidth = .8;
    c.beginPath(); c.moveTo(x + w / 2, y); c.lineTo(x + w / 2, y + h); c.moveTo(x, y + h / 2); c.lineTo(x + w, y + h / 2); c.stroke();
    this.windows[p.id].push([x, y, w, h]);
  }

  roof(x, y, w, h, inset, colour, kind) {
    const c = this.c;
    const pts = [[x - 4, y + h], [x + inset, y], [x + w - inset, y], [x + w + 4, y + h]];
    this.shape(pts, colour);
    c.save(); c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); c.clip();
    c.strokeStyle = "rgba(40,25,15,.24)"; c.lineWidth = .9; c.beginPath();
    if (kind === "thatch") for (let i = -4; i < w + 6; i += 3) { c.moveTo(x + i, y + h); c.lineTo(x + i + (w / 2 - i) * .16, y); }
    else for (let r = 0, yy = y + 5; yy < y + h; yy += 5, r++) {
      c.moveTo(x - 5, yy); c.lineTo(x + w + 5, yy);
      for (let i = r % 2 ? -4 : 0; i < w + 5; i += 8) { c.moveTo(x + i, yy - 5); c.lineTo(x + i, yy); }
    }
    c.stroke();
    if (this.snow > 1) {
      c.fillStyle = "rgba(248,250,252,.95)"; c.beginPath(); c.moveTo(x - 6, y - 2); c.lineTo(x + w + 6, y - 2);
      const edge = y + h * Math.min(.9, .35 + this.snow * .06);
      for (let i = w + 6; i >= -6; i -= 7) c.quadraticCurveTo(x + i + 3, edge + 4, x + i, edge - 1);
      c.fill();
    }
    c.restore();
  }

  chimney(p, x, y) {
    this.box(x, y, 7, 13, "#a9674a"); this.box(x - 1, y - 2, 9, 3, "#8d533b");
    if (this.snow > 1) { this.c.fillStyle = "#fff"; this.c.fillRect(x - 1, y - 4, 9, 2.4); }
    this.chimneys[p.id] = [x + 3.5, y - 3];
  }

  door(x, y, colour, w = 8, h = 13) {
    this.box(x - w / 2, y - h, w, h, colour);
    this.c.fillStyle = "#e0ae4d"; this.c.beginPath(); this.c.arc(x + w / 4, y - h / 2, .9, 0, 7); this.c.fill();
    if (this.christmas) {
      const c = this.c; c.strokeStyle = "#3d6b3f"; c.lineWidth = 1.7; c.beginPath(); c.arc(x, y - h * .68, 2.2, 0, 7); c.stroke();
      c.fillStyle = "#c4372f"; c.beginPath(); c.arc(x, y - h * .68 + 2.4, 1, 0, 7); c.fill();
    }
  }

  building(p) {
    this.windows[p.id] = [];
    const c = this.c, x = p.x * CELL, y = p.y * CELL, w = p.w * CELL, h = p.h * CELL, base = y + h, mid = x + (Math.floor(p.w / 2) + .5) * CELL;
    const s = p.style, pick = (list, n) => list[Math.floor(s / n) % list.length];
    c.fillStyle = "rgba(40,40,60,.22)"; c.beginPath(); c.moveTo(x, base); c.lineTo(x + w, base); c.lineTo(x + w + 11, base - 7); c.lineTo(x + w + 11, y + 16); c.lineTo(x + w, y + 8); c.fill();
    if (p.kind === "home") {
      const { wall, thatch, roof, beams, door } = homeLooks(p);
      this.chimney(p, s % 2 ? x + 6 : x + w - 13, y - 5);
      this.box(x + 1, base - 21, w - 2, 21, wall);
      if (beams) { c.strokeStyle = "#54412f"; c.lineWidth = 2; c.beginPath(); for (const d of [14, 34]) { c.moveTo(x + d, base - 21); c.lineTo(x + d, base); } c.moveTo(x + 1, base - 11); c.lineTo(x + w - 1, base - 11); c.stroke(); }
      this.roof(x, y + 1, w, h - 20, thatch ? 9 : 5, roof, thatch ? "thatch" : "tile");
      this.door(mid, base, door);
      this.window(p, x + 6, base - 14); this.window(p, x + w - 13, base - 14);
    } else if (p.kind === "church") {
      const stone = "#c9c2ae";
      this.box(x + 26, base - 28, w - 27, 28, stone);
      this.roof(x + 26, y + 6, w - 26, h - 32, 3, "#6f747c", "tile");
      for (let i = 0; i < 4; i++) {
        const wx = x + 34 + i * 18; if (Math.abs(wx + 3 - mid) < 9) continue;
        c.fillStyle = "#6a7f94"; c.strokeStyle = INK; c.beginPath(); c.moveTo(wx, base - 7); c.lineTo(wx, base - 17); c.quadraticCurveTo(wx + 3.5, base - 24, wx + 7, base - 17); c.lineTo(wx + 7, base - 7); c.closePath(); c.fill(); c.stroke();
        this.windows[p.id].push([wx, base - 19, 7, 12]);
      }
      this.door(mid, base, "#6a4a35", 11, 17);
      this.box(x + 1, y - 14, 25, h + 14, "#d3ccb9");
      c.fillStyle = "#6f747c"; this.shape([[x - 1, y - 14], [x + 13.5, y - 58], [x + 28, y - 14]], "#6f747c");
      if (this.snow > 1) this.shape([[x + 6, y - 35], [x + 13.5, y - 58], [x + 21, y - 35]], "#f5f8fa");
      c.strokeStyle = "#e0ae4d"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(x + 13.5, y - 68); c.lineTo(x + 13.5, y - 57); c.moveTo(x + 9.5, y - 65); c.lineTo(x + 17.5, y - 65); c.stroke();
      c.fillStyle = "#f7f2e4"; c.strokeStyle = INK; c.lineWidth = 1.1; c.beginPath(); c.arc(x + 13.5, y + 3, 7.5, 0, 7); c.fill(); c.stroke();
      this.clockFace = [x + 13.5, y + 3];
      this.window(p, x + 9, base - 26, 9, 13);
    } else if (p.kind === "pub") {
      this.chimney(p, x + 9, y - 6); this.box(x + 1, base - 22, w - 2, 22, "#f0e6cf");
      c.fillStyle = "#4b3a2c"; for (let i = 0; i <= 5; i++) c.fillRect(x + 2 + i * (w - 6) / 5, base - 22, 2.4, 22);
      c.fillRect(x + 1, base - 12, w - 2, 2.2);
      this.roof(x, y, w, h - 20, 7, "#8c4f3c", "tile");
      this.door(mid, base, "#3d5a45", 10, 15);
      for (const d of [7, 19, w - 26, w - 14]) this.window(p, x + d, base - 14);
      c.strokeStyle = INK; c.lineWidth = 1.8; c.beginPath(); c.moveTo(x - 9, base + 3); c.lineTo(x - 9, base - 27); c.lineTo(x - 1, base - 27); c.stroke();
      this.box(x - 8, base - 25, 11, 12, "#b8412f"); c.fillStyle = "#f1ead8"; c.beginPath(); c.arc(x - 2.5, base - 19, 3, 0, 7); c.fill();
    } else if (p.kind === "shop" || p.kind === "bakery") {
      const shop = p.kind === "shop";
      this.chimney(p, x + w - 15, y - 6); this.box(x + 1, base - 23, w - 2, 23, shop ? "#dcd3bf" : "#e9c7a6");
      this.roof(x, y, w, h - 21, 6, shop ? "#6d6f78" : "#a85d42", "tile");
      this.window(p, x + 5, base - 13, 19, 10); this.window(p, x + w - 17, base - 13, 12, 10);
      this.door(mid, base, shop ? "#a3412f" : "#6b4c7a");
      const stripe = shop ? "#3f6b63" : "#c9793a", n = 8, sw = (w - 2) / n;
      for (let i = 0; i < n; i++) { c.fillStyle = i % 2 ? "#f5efe0" : stripe; c.beginPath(); c.moveTo(x + 1 + i * sw, base - 22); c.lineTo(x + 1 + (i + 1) * sw, base - 22); c.lineTo(x + 1 + (i + 1) * sw, base - 15); c.arc(x + 1 + (i + .5) * sw, base - 15, sw / 2, 0, Math.PI); c.fill(); }
      c.strokeStyle = INK; c.lineWidth = 1; c.strokeRect(x + 1, base - 22, w - 2, 7);
    } else if (p.kind === "farm") {
      this.box(x + 1, base - 26, w - 40, 26, "#e4dac4"); this.chimney(p, x + 10, y);
      this.roof(x, y + 6, w - 38, h - 31, 6, "#8c5a48", "tile");
      this.door(mid - 8, base, "#4b6a3a"); this.window(p, x + 6, base - 16, 8, 8); this.window(p, x + 20, base - 16, 8, 8);
      this.box(x + w - 38, base - 34, 37, 34, "#9c4231");
      this.shape([[x + w - 42, base - 32], [x + w - 34, base - 52], [x + w - 19.5, base - 60], [x + w - 5, base - 52], [x + w + 3, base - 32]], this.snow > 1 ? "#eef2f4" : "#6b5b50");
      this.box(x + w - 30, base - 21, 21, 21, "#7d3225"); c.strokeStyle = "#e9d9bd"; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x + w - 30, base - 21); c.lineTo(x + w - 9, base); c.moveTo(x + w - 9, base - 21); c.lineTo(x + w - 30, base); c.stroke();
    } else {
      const look = { school: ["#b9694c", "#6d6f78"], hall: ["#e6ddc6", "#5f7d6b"], surgery: ["#eceae0", "#77706a"] }[p.kind];
      if (p.kind !== "hall") this.chimney(p, x + w - 14, y - 6);
      this.box(x + 1, base - 22, w - 2, 22, look[0]);
      this.roof(x, y, w, h - 20, 6, look[1], "tile");
      for (let i = 6; i < w - 10; i += 13) if (Math.abs(x + i + 3.5 - mid) > 9) this.window(p, x + i, base - 15, 7, 8);
      this.door(mid, base, p.kind === "surgery" ? "#33507a" : "#3f6b63", 10, 15);
      if (p.kind === "school") { this.box(x + w / 2 - 6, y - 9, 12, 11, "#efe3c8"); this.shape([[x + w / 2 - 9, y - 9], [x + w / 2, y - 19], [x + w / 2 + 9, y - 9]], "#6d6f78"); c.fillStyle = "#d9a441"; c.beginPath(); c.arc(x + w / 2, y - 3, 3, 0, 7); c.fill(); }
      if (p.kind === "hall") { ["#b8412f", "#e0ae4d", "#3d6690", "#f1ead8"].forEach((f, i, a) => { for (let k = i; k < 12; k += a.length) { const fx = x + 3 + k * (w - 6) / 12, d = Math.sin(k / 12 * Math.PI * 2 % Math.PI) * 3; c.fillStyle = f; c.beginPath(); c.moveTo(fx, base - 22 + d); c.lineTo(fx + 6, base - 22 + d); c.lineTo(fx + 3, base - 16 + d); c.fill(); } }); }
      if (p.kind === "surgery") { c.fillStyle = "#4b8a63"; c.fillRect(x + 8, base - 32, 9, 3); c.fillRect(x + 11, base - 35, 3, 9); }
    }
  }

  tent(x, y, w, colour) {
    const c = this.c, h = w * .5, n = 6; this.shadow(x + w / 2 + 4, y + h, w * .6, 5);
    this.box(x, y, w, h, "#f6f0e2"); c.fillStyle = colour;
    for (let i = 0; i < n; i += 2) c.fillRect(x + i * w / n, y, w / n, h);
    this.shape([[x - 4, y + 2], [x + w / 2, y - h * .85], [x + w + 4, y + 2]], colour);
    c.fillStyle = "#f6f0e2"; c.beginPath(); c.moveTo(x + w * .3, y + 1.4); c.lineTo(x + w / 2, y - h * .8); c.lineTo(x + w * .7, y + 1.4); c.fill();
    c.fillStyle = "#4a3b32"; c.beginPath(); c.moveTo(x + w * .38, y + h); c.lineTo(x + w / 2, y + 4); c.lineTo(x + w * .62, y + h); c.fill();
    c.strokeStyle = INK; c.beginPath(); c.moveTo(x + w / 2, y - h * .85); c.lineTo(x + w / 2, y - h * .85 - 9); c.stroke();
    this.shape([[x + w / 2, y - h * .85 - 9], [x + w / 2 + 8, y - h * .85 - 6.5], [x + w / 2, y - h * .85 - 4]], "#e0ae4d");
  }
  bunting(x, y, u, v) {
    const c = this.c, n = Math.round(Math.hypot(u - x, v - y) / 9), sag = 12, at = (t) => [x + (u - x) * t, y + (v - y) * t + Math.sin(t * Math.PI) * sag];
    c.strokeStyle = INK; c.lineWidth = .9; c.beginPath(); for (let i = 0; i <= 20; i++) c.lineTo(...at(i / 20)); c.stroke();
    for (let i = 0; i < n; i++) { const [a, b] = at((i + .2) / n), [d, e] = at((i + .8) / n); c.fillStyle = ["#c4453a", "#e0ae4d", "#3d6690", "#f6f0e2", "#4d7a45"][i % 5]; c.beginPath(); c.moveTo(a, b); c.lineTo(d, e); c.lineTo((a + d) / 2, (b + e) / 2 + 7); c.fill(); }
  }
  bandstand(x, y) {
    const c = this.c; this.shadow(x + 3, y + 7, 52, 5); this.box(x - 46, y - 4, 92, 11, "#a9713f"); c.fillStyle = "#c98f58"; c.fillRect(x - 45, y - 9, 90, 8); c.strokeStyle = INK; c.lineWidth = 1; c.strokeRect(x - 45, y - 9, 90, 8);
    c.fillStyle = "rgba(223,234,240,.55)"; c.fillRect(x - 41, y - 38, 82, 30); for (const s of [-42, -15, 13, 40]) { c.fillStyle = "#f1e8d2"; c.fillRect(x + s - 1, y - 40, 3, 34); c.strokeRect(x + s - 1, y - 40, 3, 34); }
    c.fillStyle = "#3f7a63"; c.beginPath(); c.moveTo(x - 51, y - 38); c.quadraticCurveTo(x - 20, y - 44, x - 10, y - 57); c.lineTo(x + 10, y - 57); c.quadraticCurveTo(x + 20, y - 44, x + 51, y - 38); c.closePath(); c.fill(); c.stroke(); for (let i = 0; i < 17; i++) { c.fillStyle = i % 2 ? "#f1e8d2" : "#b8412f"; c.beginPath(); c.arc(x - 48 + i * 6, y - 38, 3, 0, Math.PI); c.fill(); }
  }
  maypole(x, y) {
    const c = this.c; this.shadow(x + 3, y, 6, 2.5); c.strokeStyle = "#f6f0e2"; c.lineWidth = 3.4; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y - 58); c.stroke();
    ["#c4453a", "#e0ae4d", "#3d6690", "#79446b", "#4d7a45", "#d97d9a"].forEach((k, i) => { const a = i / 6 * Math.PI * 2; c.strokeStyle = k; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x, y - 56); c.quadraticCurveTo(x + Math.cos(a) * 18, y - 40, x + Math.cos(a) * 32, y - 6 + Math.sin(a) * 11); c.stroke(); });
    for (let i = 0; i < 9; i++) { c.fillStyle = ["#f3b6c5", "#fff", "#f4d35e"][i % 3]; c.beginPath(); c.arc(x + Math.cos(i * .7) * 5, y - 57 + Math.sin(i * .7) * 2.4, 2.1, 0, 7); c.fill(); }
  }
  goals(x, y) { const c = this.c; for (const [ink, wide] of [[INK, 3.6], ["#f8f5ec", 1.8]]) for (const s of [-1, 1]) { const g = x + s * 64; c.strokeStyle = ink; c.lineWidth = wide; c.beginPath(); c.moveTo(g, y + 12); c.lineTo(g, y - 6); c.lineTo(g + s * 7, y - 20); c.lineTo(g + s * 7, y - 2); c.stroke(); } c.lineWidth = 1; c.beginPath(); c.ellipse(x, y, 16, 8, 0, 0, 7); c.moveTo(x, y - 24); c.lineTo(x, y + 26); c.stroke(); }
  wickets(x, y) { const c = this.c; c.fillStyle = "#cbbd80"; c.fillRect(x - 32, y - 5, 64, 10); c.strokeStyle = "#7d5a36"; c.lineWidth = 1.2; c.beginPath(); for (const s of [-28, 28]) for (const d of [-2.4, 0, 2.4]) { c.moveTo(x + s + d, y + 2); c.lineTo(x + s + d, y - 9); } c.stroke(); }
  pumpkin(x, y) { const c = this.c; c.fillStyle = "#d9792b"; c.strokeStyle = INK; c.lineWidth = .8; c.beginPath(); c.ellipse(x, y, 5, 4, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#ffe07a"; c.fillRect(x - 2.6, y - 1.6, 1.6, 1.5); c.fillRect(x + 1, y - 1.6, 1.6, 1.5); c.fillRect(x - 2, y + 1.2, 4, 1); c.fillStyle = "#4d6b35"; c.fillRect(x - .7, y - 5.6, 1.5, 2); }
  bench(x, y) { this.shadow(x + 9, y + 9, 12, 2.5); this.box(x, y, 18, 3, "#8a6240"); this.box(x, y + 4, 18, 3, "#8a6240"); this.c.fillStyle = INK; this.c.fillRect(x + 2, y + 7, 1.5, 3); this.c.fillRect(x + 14, y + 7, 1.5, 3); }
  headstone(x, y) { const c = this.c; this.shadow(x + 5, y + 10, 6, 2); c.fillStyle = "#b9b6aa"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.moveTo(x, y + 10); c.lineTo(x, y + 3); c.arc(x + 4, y + 3, 4, Math.PI, 0); c.lineTo(x + 8, y + 10); c.closePath(); c.fill(); c.stroke(); if (this.snow > 1) { c.fillStyle = "#fff"; c.beginPath(); c.arc(x + 4, y + 2.4, 4, Math.PI, 0); c.fill(); } }
  shed(x, y) { this.box(x, y, 18, 15, "#8a6a4b"); this.shape([[x - 2, y + 1], [x + 9, y - 9], [x + 20, y + 1]], this.snow > 1 ? "#f3f6f8" : "#5e5148"); this.box(x + 6, y + 5, 6, 10, "#5a4632"); }
  scarecrow(x, y) {
    const c = this.c; c.strokeStyle = "#5b4736"; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y - 20); c.moveTo(x - 9, y - 13); c.lineTo(x + 9, y - 13); c.stroke();
    this.box(x - 4, y - 15, 8, 9, "#79446b"); c.fillStyle = "#e4c98c"; c.beginPath(); c.arc(x, y - 19, 3.6, 0, 7); c.fill(); this.shape([[x - 6, y - 21], [x + 6, y - 21], [x + 3, y - 22], [x, y - 28], [x - 3, y - 22]], "#4a3b2c");
  }
  christmasTree(x, y) {
    const c = this.c; this.shadow(x + 3, y, 14, 4); c.fillStyle = "#4a3b2c"; c.fillRect(x - 2, y - 7, 4, 7);
    for (let i = 0; i < 4; i++) { const w = 16 - i * 3.4, b = y - 6 - i * 10; this.c.fillStyle = ["#2f5a3d", "#356444", "#3c6e4b", "#447853"][i]; c.beginPath(); c.moveTo(x - w, b); c.lineTo(x, b - 17); c.lineTo(x + w, b); c.closePath(); c.fill(); }
    this.baubles = [];
    for (let i = 0; i < 16; i++) { const h = scatter(i, 40), w = (1 - h) * 12; this.baubles.push([x + (scatter(i, 41) - .5) * 2 * w, y - 9 - h * 42, ["#f4c74f", "#e2604a", "#8fc4e0", "#fff3c9"][i % 4]]); }
    this.star = [x, y - 54];
  }
}
