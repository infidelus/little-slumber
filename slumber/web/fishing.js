/* Fishing from the bridge: a float, some patience, and whatever is down there. */
"use strict";

/* Each fish: length, depth, back, belly and fins, and any markings. Drawn facing left, with its middle at 0, 0. */
const FISHES = {
  minnow: [46, 11, "#8a9a62", "#e8e6c8", "#c9b98a", "line"], roach: [120, 46, "#7f9aa5", "#eef0ea", "#c4553f", "scales"], perch: [118, 48, "#7f8f45", "#f0e7c0", "#d0582f", "bars"], chub: [140, 44, "#7c7a58", "#e9ddb4", "#b0603f", "scales"],
  grayling: [132, 38, "#8792a0", "#e6e4dc", "#79446b", "sail"], trout: [136, 42, "#8f7a45", "#f1e3b0", "#c98a4a", "spots"], bream: [138, 74, "#8a7a55", "#d9c795", "#6b5a42", "scales"], eel: [190, 17, "#4f5a3c", "#c9c48e", "#4f5a3c", "none"],
  barbel: [168, 40, "#8c7446", "#ecdcae", "#c06a3c", "beard"], bishop: [262, 58, "#5f6f42", "#d9d6a4", "#8a5a36", "pike"],
};
function paintFish(c, kind, scale = 1) {
  const [len, deep, back, belly, fin, mark] = FISHES[kind], l = len / 2, d = deep / 2;
  c.save(); c.scale(scale, scale); c.lineWidth = 2; c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK;
  const shape = (colour, draw) => { c.fillStyle = colour; c.beginPath(); draw(); c.closePath(); c.fill(); c.stroke(); };
  const body = () => { c.moveTo(-l, 0); c.bezierCurveTo(-l * .6, -d * 1.3, l * .3, -d * 1.2, l * .8, -d * .22); c.lineTo(l * .8, d * .22); c.bezierCurveTo(l * .3, d * 1.2, -l * .6, d * 1.3, -l, 0); };
  shape(fin, () => { c.moveTo(l * .74, 0); c.lineTo(l * 1.1, -d * .8 - 3); c.lineTo(l * .98, 0); c.lineTo(l * 1.1, d * .8 + 3); });
  if (mark !== "none") {
    const tall = mark === "sail" ? 2 : 1.45, from = mark === "pike" ? l * .35 : -l * .3, to = mark === "pike" ? l * .7 : l * .3;
    shape(fin, () => { c.moveTo(from, -d * .6); c.lineTo(from + 6, -d * tall); c.lineTo(to, -d * (tall - .4)); c.lineTo(to + 4, -d * .4); });
    shape(fin, () => { c.moveTo(l * .28, d * .55); c.lineTo(l * .46, d * 1.35); c.lineTo(l * .56, d * .4); }); shape(fin, () => { c.moveTo(-l * .3, d * .7); c.lineTo(-l * .12, d * 1.45); c.lineTo(-l * .06, d * .7); });
  }
  c.fillStyle = back; c.beginPath(); body(); c.fill(); c.save(); c.clip(); c.fillStyle = belly; c.beginPath(); c.ellipse(-l * .1, d * 1.05, l * 1.1, d * .95, 0, 0, 7); c.fill();
  if (mark === "bars") { c.fillStyle = "rgba(45,55,30,.6)"; for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(-l * .45 + i * l * .24, -d * 1.2); c.lineTo(-l * .33 + i * l * .24, -d * 1.2); c.lineTo(-l * .39 + i * l * .24, d * .6); c.fill(); } }
  if (mark === "spots" || mark === "pike") for (let i = 0; i < 26; i++) { c.fillStyle = mark === "pike" ? "#cfd08c" : i % 3 ? "#4a3a24" : "#c4453a"; c.beginPath(); c.ellipse(-l * .5 + scatter(i, 7) * l * 1.2, -d * .75 + scatter(i, 8) * d * 1.05, mark === "pike" ? 4 : 2, 2, 0, 0, 7); c.fill(); }
  if (mark === "scales") { c.strokeStyle = "rgba(40,40,40,.2)"; c.lineWidth = 1; for (let x = -l * .45; x < l * .75; x += 9) for (let y = -d; y < d; y += 8) { c.beginPath(); c.arc(x + (Math.round(y / 8) % 2) * 4.5, y, 5, -1.2, 1.2); c.stroke(); } }
  c.restore(); c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); body(); c.stroke();
  const eye = -l * (mark === "none" ? .9 : mark === "pike" ? .62 : .72); c.beginPath(); c.moveTo(-l * .5, -d * .6); c.quadraticCurveTo(-l * .4, 0, -l * .5, d * .6); c.stroke();
  c.fillStyle = "#f4e7a0"; c.beginPath(); c.arc(eye, -d * .2, Math.max(2, d * .17), 0, 7); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(eye, -d * .2, Math.max(1, d * .08), 0, 7); c.fill();
  if (mark === "pike") { c.beginPath(); c.moveTo(-l, 1); c.lineTo(-l * .68, d * .24); c.stroke(); c.lineWidth = 1.6; c.beginPath(); c.moveTo(eye - 8, -d * .52); c.lineTo(eye + 7, -d * .34); c.stroke(); }
  if (mark === "beard") { c.beginPath(); for (const s of [0, 7]) { c.moveTo(-l + 5 + s, d * .15); c.quadraticCurveTo(-l + s, d * .6, -l - 3 + s, d * .75); } c.stroke(); }
  c.restore();
}

/* The things that are not fish. */
const DREDGED = {
  boot(c, s) { s("#5a4632", [[-16, -34], [8, -34], [8, 2], [34, 8], [36, 24], [-16, 24]]); s("#2d2620", [[-18, 24], [38, 24], [38, 31], [-18, 31]]); },
  teeth(c, s) { s("#d98a86", [[-32, -16], [32, -16], [36, 0], [-36, 0]]); s("#d98a86", [[-36, 8], [36, 8], [30, 26], [-30, 26]]); for (let i = 0; i < 6; i++) { s("#fff", [[-29 + i * 10, -4], [-21 + i * 10, -4], [-21 + i * 10, 5], [-29 + i * 10, 5]]); s("#fff", [[-29 + i * 10, 6], [-21 + i * 10, 6], [-21 + i * 10, 15], [-29 + i * 10, 15]]); } },
  kettle(c, s) { c.beginPath(); c.lineWidth = 5; c.arc(0, -12, 24, Math.PI, 0); c.stroke(); c.lineWidth = 2; s("#8d9698", [[26, 6], [50, -12], [54, -6], [28, 22]]); s("#aab3b4", [[-22, -14], [22, -14], [32, 28], [-32, 28]]); s("#5a4632", [[-6, -21], [6, -21], [8, -14], [-8, -14]]); },
  umbrella(c, s) { s("#79446b", [[-46, 6], [-34, -18], [0, -34], [34, -18], [46, 6], [30, 0], [15, 6], [0, 0], [-15, 6], [-30, 0]]); c.lineWidth = 3; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 32); c.arc(-7, 32, 7, 0, Math.PI); c.stroke(); c.lineWidth = 2; },
  bottle(c, s) { s("#5d8a6b", [[-44, -13], [14, -13], [24, -6], [44, -6], [44, 6], [24, 6], [14, 13], [-44, 13]]); s("#f1e6c8", [[-34, -7], [4, -7], [4, 7], [-34, 7]]); s("#a8794c", [[44, -5], [52, -5], [52, 5], [44, 5]]); },
  trombone(c, s) { c.lineWidth = 8; c.beginPath(); c.moveTo(34, -10); c.lineTo(-56, -10); c.arc(-56, 2, 12, -Math.PI / 2, Math.PI / 2, true); c.lineTo(30, 14); c.stroke(); c.strokeStyle = "#d9a940"; c.lineWidth = 4.5; c.stroke(); c.strokeStyle = INK; c.lineWidth = 2; s("#e0ae4d", [[32, -13], [58, -28], [58, 8], [32, -7]]); },
  crown(c, s) { s("#e0ae4d", [[-34, 20], [-40, -20], [-19, 0], [0, -28], [19, 0], [40, -20], [34, 20]]); for (const [x, k] of [[-20, "#c4453a"], [0, "#3d6690"], [20, "#4d7a45"]]) { c.fillStyle = k; c.beginPath(); c.arc(x, 11, 4.5, 0, 7); c.fill(); c.stroke(); } },
  sign(c, s) { s("#7a5535", [[-4, 16], [4, 16], [4, 46], [-4, 46]]); s("#f1ead6", [[-52, -24], [52, -24], [52, 18], [-52, 18]]); c.fillStyle = "#a83026"; c.font = "bold 19px serif"; c.textAlign = "center"; c.fillText("NO", 0, -5); c.fillText("FISHING", 0, 13); },
};

function dredge(c, thing) { c.strokeStyle = INK; c.lineWidth = 2; c.lineJoin = "round"; DREDGED[thing](c, (colour, points) => { c.fillStyle = colour; c.beginPath(); points.forEach(p => c.lineTo(...p)); c.closePath(); c.fill(); c.stroke(); }); }

let angler = null;                     // the cast that is going on now

/* Everything in the picture that doesn't move, once: the far bank, the water with the bank upside down in it, and the lilies. */
function riverStill(W, H) {
  const p = el("canvas", { width: W * 2, height: H * 2 }), c = p.getContext("2d"), season = state.season, frost = state.sky === "snow" || season === "winter", grass = PALETTES[season].grass; c.scale(2, 2); c.lineJoin = c.lineCap = "round";
  const grey = ["rain", "storm", "drizzle", "fog", "cloud", "snow"].includes(state.sky), sky = c.createLinearGradient(0, 0, 0, 34); sky.addColorStop(0, grey ? "#aebcc2" : "#9ccbe0"); sky.addColorStop(1, grey ? "#cfd6d6" : "#dcecea"); c.fillStyle = sky; c.fillRect(0, 0, W, 40);
  const leaves = { spring: ["#8db866", "#79a657", "#e9bccb"], summer: ["#4f8145", "#5f9150", "#46763f"], autumn: ["#c98a34", "#b5602f", "#d6ab45"], winter: null }[season];
  const trees = () => { for (let i = 0; i < 11; i++) { const x = i * 37 + scatter(i, 21) * 20 - 6, r = 11 + scatter(i, 22) * 8, y = 25 - r * .5; c.strokeStyle = "#5a4632"; c.lineWidth = 2.2; c.beginPath(); c.moveTo(x, 38); c.lineTo(x, y); if (!leaves) for (const s of [-1, 1]) { c.moveTo(x, y + 9); c.lineTo(x + s * r * .6, y - 3); c.moveTo(x, y + 4); c.lineTo(x + s * r * .4, y - 8); } c.stroke(); if (leaves) { c.fillStyle = leaves[Math.floor(scatter(i, 23) * 3)]; for (const [dx, dy, k] of [[-.5, .15, .7], [.5, .1, .7], [0, -.3, .85]]) { c.beginPath(); c.arc(x + dx * r, y + dy * r, r * k, 0, 7); c.fill(); } } } };
  const bank = () => { trees(); c.fillStyle = state.sky === "snow" ? "#eef2f2" : grass; c.beginPath(); c.moveTo(0, 32); for (let x = 0; x <= W; x += 12) c.lineTo(x, 32 - scatter(x, 24) * 3); c.lineTo(W, 32); for (let x = W; x >= 0; x -= 12) c.lineTo(x, 44 + scatter(x, 1) * 5); c.lineTo(0, 44); c.fill(); };
  const water = c.createLinearGradient(0, 40, 0, H); water.addColorStop(0, grey ? "#8fa9ad" : "#8fbcc6"); water.addColorStop(.4, grey ? "#64858c" : "#5f95a5"); water.addColorStop(1, grey ? "#40606a" : "#3a6f80"); c.fillStyle = water; c.fillRect(0, 40, W, H);
  c.save(); c.beginPath(); c.rect(0, 46, W, 60); c.clip(); c.globalAlpha = .28; c.translate(0, 92); c.scale(1, -1); bank(); c.restore(); const fade = c.createLinearGradient(0, 60, 0, 118); fade.addColorStop(0, "rgba(95,149,165,0)"); fade.addColorStop(1, grey ? "#64858c" : "#5f95a5"); c.fillStyle = fade; c.fillRect(0, 60, W, 58); bank();
  c.strokeStyle = "#4a3a24"; c.lineWidth = 1.2; c.beginPath(); for (let x = 0; x <= W; x += 12) c.lineTo(x, 44.500 + scatter(x, 1) * 5); c.stroke();
  if (!frost) for (const [x, y, r] of [[326, 82, 15], [350, 94, 12], [306, 96, 10], [338, 108, 9], [24, 84, 11], [44, 94, 9]]) { c.fillStyle = season === "autumn" ? "#9a9a4a" : "#5f9150"; c.strokeStyle = "#2f4a30"; c.lineWidth = 1; c.beginPath(); c.moveTo(x, y); c.ellipse(x, y, r, r * .42, 0, .5, 6.1); c.closePath(); c.fill(); c.stroke(); if (season === "summer" && r > 10) { c.fillStyle = "#fbf3f0"; for (let q = 0; q < 5; q++) { c.beginPath(); c.ellipse(x - 6 + q * 3, y - 4 - Math.sin(q / 4 * Math.PI) * 2.5, 2, 4.2, (q - 2) * .45, 0, 7); c.fill(); c.stroke(); } c.fillStyle = "#e9b93f"; c.beginPath(); c.arc(x, y - 3.500, 1.8, 0, 7); c.fill(); } }
  if (frost) { c.fillStyle = "rgba(240,248,250,.6)"; c.beginPath(); c.moveTo(0, 46); for (let x = 0; x <= W; x += 14) c.lineTo(x, 54 + scatter(x, 25) * 9 + (Math.abs(x - W / 2) > 120 ? 9 : 0)); c.lineTo(W, 46); c.fill(); }
  return p;
}
/* The top of the bridge, which is what you're leaning on, and what you've put down on it. */
function bridgeTop(c, W, H) {
  c.fillStyle = "#a59c88"; c.fillRect(0, H - 30, W, 30); c.strokeStyle = "#5d5646"; c.lineWidth = 1.6; c.strokeRect(-4, H - 30, W + 8, 40); c.fillStyle = "#c2baa5"; c.fillRect(0, H - 30, W, 9); c.beginPath(); c.moveTo(0, H - 21); c.lineTo(W, H - 21); for (let x = 30; x < W; x += 58) { c.moveTo(x, H - 30); c.lineTo(x, H - 21); c.moveTo(x + 22, H - 21); c.lineTo(x + 22, H); } c.stroke();
  c.fillStyle = state.sky === "snow" ? "#f4f7f7" : "#7f9a5a"; for (let i = 0; i < (state.sky === "snow" ? 26 : 9); i++) { c.beginPath(); c.ellipse(scatter(i, 31) * W, H - 29, 6 + scatter(i, 32) * 8, 2.4, 0, 0, 7); c.fill(); }
  c.strokeStyle = INK; c.lineWidth = 1.6; c.fillStyle = "#c0cacb"; c.beginPath(); c.rect(226, H - 42, 26, 13); c.fill(); c.stroke(); c.fillStyle = "#7a4f38"; c.beginPath(); c.ellipse(239, H - 42, 13, 3.6, 0, 0, 7); c.fill(); c.stroke(); c.strokeStyle = "#e39a8e"; c.lineWidth = 2; for (const x of [233, 240, 246]) { c.beginPath(); c.moveTo(x, H - 42); c.quadraticCurveTo(x + 4, H - 47, x + 1, H - 49); c.stroke(); }
  c.strokeStyle = INK; c.lineWidth = 1.6; c.fillStyle = "#c4453a"; c.beginPath(); c.rect(266, H - 46, 15, 17); c.fill(); c.stroke(); c.beginPath(); c.arc(283, H - 38, 4.500, -1.4, 1.5); c.stroke();
}
function riverbank(canvas) {
  const c = canvas.getContext("2d"), W = 372, H = 236, began = performance.now(), still = riverStill(W, H), wet = ["rain", "storm", "drizzle"].includes(state.sky);
  (function paint(now) {
    if (!canvas.isConnected && now - began > 1000) return;
    const time = calm ? 0 : now, a = angler, dark = darkness();
    c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = c.lineCap = "round"; c.drawImage(still, 0, 0, W, H);
    // Whatever's about. They're only shadows, but they're the right shape
    (canvas.about || []).forEach((kind, i) => { const [len, deep] = FISHES[kind], big = kind === "bishop", k = big ? .7 : .42, way = i % 2 ? 1 : -1, slow = big ? 150 : 62 + i * 17, run = W + 160, at = ((time / slow + scatter(i, 41) * run) % run + run) % run - 80, x = way > 0 ? at : W - at, y = (big ? 176 : 92 + i * 25) + Math.sin(time / 2300 + i * 2) * 5, l = len * k / 2, d = deep * k / 2; c.save(); c.translate(x, y); c.scale(way, 1); c.globalAlpha = big ? .34 : .26; c.fillStyle = "#0d2430"; c.beginPath(); c.ellipse(0, 0, l, Math.max(2, d * .8), 0, 0, 7); c.fill(); const flick = Math.sin(time / (big ? 700 : 260) + i) * d * .5; c.beginPath(); c.moveTo(-l * .8, 0); c.lineTo(-l * 1.35, -d * .8 + flick); c.lineTo(-l * 1.2, flick * .5); c.lineTo(-l * 1.35, d * .8 + flick); c.fill(); c.restore(); });
    c.strokeStyle = "#5d7a45"; c.lineWidth = 2; c.beginPath(); for (let i = 0; i < 18; i++) { const x = scatter(i, 3) * W, sway = Math.sin(time / 900 + i) * 2; c.moveTo(x, 52); c.quadraticCurveTo(x, 38, x + sway + 3, 26 + scatter(i, 4) * 10); } c.stroke(); c.strokeStyle = "#6b4526"; c.lineWidth = 3.4; c.beginPath(); for (let i = 0; i < 18; i += 3) { const x = scatter(i, 3) * W + Math.sin(time / 900 + i) * 2 + 3, y = 26 + scatter(i, 4) * 10; c.moveTo(x, y); c.lineTo(x, y + 5); } c.stroke();
    c.strokeStyle = "rgba(255,255,255,.28)"; c.lineWidth = 1.5; c.beginPath(); for (let i = 0; i < 20; i++) { const x = (scatter(i, 5) * W + time / 60) % (W + 40) - 20, y = 66 + scatter(i, 6) * 136; c.moveTo(x, y); c.quadraticCurveTo(x + 7, y - 3, x + 14, y); } c.stroke();
    if (wet) { c.strokeStyle = "rgba(255,255,255,.45)"; c.lineWidth = 1; for (let i = 0; i < 16; i++) { const age = (time / 900 + scatter(i, 51)) % 1, n = Math.floor(time / 900 + scatter(i, 51)), x = scatter(i, 52 + n % 40) * W, y = 60 + scatter(i, 93 + n % 40) * 142; c.globalAlpha = 1 - age; c.beginPath(); c.ellipse(x, y, 2 + age * 9, 1 + age * 3.6, 0, 0, 7); c.stroke(); } c.globalAlpha = 1; }
    // A duck, which has got somewhere to be
    if (!dark) { const at = (time / 95 + 250) % (W + 260) - 60, y = 70 + Math.sin(time / 700); c.save(); c.translate(at, y); c.strokeStyle = "rgba(255,255,255,.5)"; c.lineWidth = 1; c.beginPath(); c.moveTo(-10, 3); c.lineTo(-30, -1); c.moveTo(-10, 4); c.lineTo(-30, 9); c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.3; c.fillStyle = "#b8aa90"; c.beginPath(); c.moveTo(-13, -4); c.quadraticCurveTo(-10, 5, 0, 5); c.quadraticCurveTo(10, 5, 9, -2); c.quadraticCurveTo(0, -5, -13, -4); c.fill(); c.stroke(); c.fillStyle = "#e0ae4d"; c.beginPath(); c.moveTo(12, -8); c.lineTo(17, -6.500); c.lineTo(12, -5.500); c.fill(); c.stroke(); c.fillStyle = "#3d7a55"; c.beginPath(); c.arc(9, -7, 4, 0, 7); c.fill(); c.stroke(); c.restore(); }
    if (canvas.beside && figures.get(canvas.beside)) {        // whoever's fishing next to you
      const bobs = Math.sin(time / 620 + 1) * 1.2; c.strokeStyle = "rgba(255,255,255,.7)"; c.lineWidth = 1; c.beginPath(); c.moveTo(112, 104); c.quadraticCurveTo(104, 146, 96, 134 + bobs); c.stroke(); c.fillStyle = "#e0ae4d"; c.strokeStyle = INK; c.lineWidth = 1.2; c.beginPath(); c.ellipse(96, 138 + bobs, 3.6, 6, 0, 0, 7); c.fill(); c.stroke(); c.strokeStyle = "rgba(255,255,255,.6)"; c.lineWidth = 1; c.beginPath(); c.ellipse(96, 143, 8, 3, 0, 0, 7); c.stroke();
      c.strokeStyle = "#6d4830"; c.lineWidth = 2.6; c.beginPath(); c.moveTo(62, 212); c.quadraticCurveTo(84, 150, 112, 104); c.stroke(); const was = state.you; state.you = null; try { bustOf(c, { ...figures.get(canvas.beside), id: canvas.beside }, 42, 172, 4.6, .3); } finally { state.you = was; } c.beginPath();
    }
    const t = a && a.began ? (now - a.began) / 1000 : 0, bx = 190, by = 134, bent = a && a.began && t > a.wait && t < a.wait + a.window ? 1 : 0, tipx = 262 - bent * 8, tipy = 96 + bent * 22;
    c.strokeStyle = INK; c.lineWidth = 5; c.beginPath(); c.moveTo(336, H); c.quadraticCurveTo(302, 158, tipx, tipy); c.stroke(); c.strokeStyle = "#a8744a"; c.lineWidth = 2.6; c.stroke(); if (!a || a.got) { c.strokeStyle = "rgba(255,255,255,.75)"; c.lineWidth = 1; c.beginPath(); c.moveTo(tipx, tipy); c.quadraticCurveTo(tipx + 4, 130, tipx + 9, 150); c.stroke(); }
    bridgeTop(c, W, H); c.strokeStyle = INK; c.lineWidth = 9; c.beginPath(); c.moveTo(322, 200); c.lineTo(340, 242); c.stroke(); c.strokeStyle = "#c98a5a"; c.lineWidth = 6; c.stroke();
    if (a && a.got) {
      c.fillStyle = "rgba(240,235,215,.93)"; c.beginPath(); c.ellipse(W / 2, 134, 172, 84, 0, 0, 7); c.fill(); c.save(); c.translate(W / 2, 134);
      if (a.fish) paintFish(c, a.got, Math.min(a.got === "bishop" ? 1.15 : 1.7, .85 + a.size)); else { c.scale(1.25, 1.25); dredge(c, a.got); } c.restore();
    } else if (a && a.began) {
      const under = t > a.wait && t < a.wait + a.window, nibble = a.nibbles.some(n => t > n && t < n + .28), bob = Math.sin(time / 500) * 1.5 + (nibble ? 4 : 0);
      c.strokeStyle = "rgba(255,255,255,.8)"; c.lineWidth = 1; c.beginPath(); c.moveTo(tipx, tipy); c.quadraticCurveTo(under ? 226 : 232, under ? 126 : 150, bx, by + (under ? 4 : bob - 14)); c.stroke();
      const rings = under ? 4 : nibble ? 2 : 1; c.strokeStyle = "rgba(255,255,255,.65)"; for (let i = 0; i < rings; i++) { const r = under || nibble ? 10 + i * 13 + (calm ? 0 : (now / 40) % 13) : 9; c.beginPath(); c.ellipse(bx, by + 3, r, r * .4, 0, 0, 7); c.stroke(); }
      if (!under) { c.save(); c.beginPath(); c.rect(0, 0, W, by + 3); c.clip(); c.translate(bx, by); c.scale(1.7, 1.7); c.translate(-bx, -by); c.fillStyle = "#fff"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.ellipse(bx, by + bob, 5, 8, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#c4453a"; c.beginPath(); c.ellipse(bx, by + bob, 5, 8, 0, Math.PI, 0); c.fill(); c.stroke(); c.beginPath(); c.moveTo(bx, by + bob - 8); c.lineTo(bx, by + bob - 14); c.stroke(); c.restore(); }
      if (under !== a.under) { a.under = under; a.look(under ? "It has gone under. Pull!" : "It has gone quiet again."); if (under) sound.plop(); }
    }
    if (dark > 0 && !(a && a.got)) { c.fillStyle = `rgba(30,40,85,${dark * .5})`; c.fillRect(0, 0, W, H); }
    requestAnimationFrame(paint);
  })(began);
}

async function drawFishing() {
  const d = await get("fishing"), entering = tab !== "fishing"; tab = "fishing"; chosen = null; if (entering) { content.scrollTop = 0; angler = null; }
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const water = el("canvas", { width: 744, height: 472, className: "bench fromthebridge" }), says = el("p", { className: "answer", role: "status" }, "Choose some bait. When the float goes right under, and not before, pull."), book = el("div", { className: "record-book" }), row = el("div", { className: "row chores bait" });
  water.setAttribute("role", "img"); water.setAttribute("aria-label", "The river, from the bridge");
  const tip = el("div", { className: "anglertip" }), look = (d) => { water.about = d.about; water.beside = d.tip && d.tip.here ? d.tip.id : ""; tip.replaceChildren(...(d.tip ? [smallFace(d.tip), el("p", {}, d.tip.here ? [link(d.tip), " is leaning on the bridge. "] : ["There’s a note under a stone, from ", link(d.tip), ". "], `“${d.tip.says}”`)] : [])); }; let busy = false;
  const rest = () => row.replaceChildren(...d.bait.map(b => el("button", { className: "action plain", onclick: () => cast(b.key) }, `Try ${b.name}`)));
  const cast = async (bait) => {
    if (busy) return; busy = true;
    const r = await post("fishing", { do: "cast", bait }).catch(() => null); busy = false; if (!r || !r.ok) { says.textContent = r ? r.said : "The line is in a tangle. Try again."; return; }
    angler = { ...r, began: performance.now(), under: false, look: (text) => { says.textContent = text; } }; says.textContent = "Now wait. A nibble is not a bite.";
    const button = el("button", { className: "action pull", onclick: pull }, "Pull!"); row.replaceChildren(button); button.focus({ preventScroll: true });
    // If nobody pulls, it gets away on its own.
    const mine = angler; setTimeout(() => { if (angler === mine && !mine.got && water.isConnected) pull(); }, (r.wait + r.window + .9) * 1000);
  };
  const pull = async () => {
    if (busy || !angler || !angler.began) return; busy = true;
    const r = await post("fishing", { do: "pull" }).catch(() => ({ said: "The line has snapped." })); busy = false;
    angler = r.got ? { got: r.got, fish: r.fish, size: r.size } : null; says.textContent = r.said; rest(); row.firstChild.focus({ preventScroll: true });
    const fresh = await get("fishing").catch(() => null); if (fresh) { pages(fresh); look(fresh); }
  };
  water.onclick = () => { if (angler && angler.began) pull(); };
  const pages = (d) => { const caught = d.pages.filter(p => p.caught).length; book.replaceChildren(el("h3", {}, "The record book"), el("p", {}, `You have caught ${caught} of the ${d.pages.length} kinds.`),
    ...d.pages.map(p => { const pic = el("canvas", { width: 160, height: 76, className: "small-fish" + (p.caught ? "" : " unseen") }), c = pic.getContext("2d"); c.translate(80, 38); paintFish(c, p.kind, 140 / FISHES[p.kind][0] * (p.kind === "minnow" ? .5 : p.kind === "bream" ? .75 : 1)); pic.setAttribute("aria-hidden", "true");
      return el("div", { className: "catch" }, pic, el("div", {}, el("b", {}, p.name === "?" ? "Nobody knows" : p.name), p.caught ? `, ${p.caught} caught, best ${p.best}` : "", el("div", { className: "quiet" }, p.caught ? "" : p.hint + " ", p.record ? ["Record: ", p.record.weight, ", ", p.record.who ? link({ id: p.record.who, name: p.record.name }) : "you", `, ${p.record.year}.`] : ""))); }),
    el("h3", {}, "Also in the river"), el("div", { className: "riverbed" }, d.bed.map(one => { if (!one) return el("div", { className: "unfound" }, el("b", { "aria-hidden": "true" }, "?"), "Still down there"); const pic = el("canvas", { width: 144, height: 108, "aria-hidden": "true" }), c = pic.getContext("2d"); c.translate(72, 56); c.scale(1.05, 1.05); dredge(c, one.key); return el("div", {}, pic, cap1(one.name)); }))); };
  pages(d); look(d); rest();
  fill(el("button", { className: "link", onclick: () => { angler = null; goBack(); } }, "Back"), el("h2", { className: "gap" }, "Fishing from the bridge"), water, says, row, tip, book);
  riverbank(water);
}
