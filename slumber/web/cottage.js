/* Your own front room. What there is to choose from is in slumber/cottage.py, and the rest of the house is in inside.js. */
"use strict";

const DECOR = {
  paper: { tea: "#d9c9a3", mint: "#c3d0b4", salmon: "#dfb3a0", tuesday: "#b4c3cc", heather: "#cdb9cf", mustard: "#d8b45c", cupboard: "#e6dfcb", gravy: "#a87f5c" },
  curtains: { brick: "#a5533f", bottle: "#3f6b57", plum: "#79446b", gold: "#c08a2d", navy: "#344f73", net: "#f7f3e6" },
  floor: { oak: "#a87c50", dark: "#6f4c36", pine: "#c49a63", tiles: "#d9d2bf", carpet: "#8a3f4a" }, rug: { plum: "#79446b", navy: "#3d6690", brick: "#a5533f", moss: "#66804a", sheep: "#f2ecdc" },
};
/* One of whatever is on the wallpaper, about 14 across. */
const REPEATS = {
  plain() {}, stripes() {},
  dots(c, x, y) { c.beginPath(); c.arc(x, y, 2.4, 0, 7); c.fill(); },
  roses(c, x, y) { c.save(); c.globalAlpha *= 1.6; c.fillStyle = "#b8505a"; c.beginPath(); c.arc(x, y, 3.6, 0, 7); c.fill(); c.fillStyle = "#f3c9c4"; c.beginPath(); c.arc(x + .6, y - .6, 1.4, 0, 7); c.fill(); c.fillStyle = "#4d7a45"; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(x + s * 5, y + 2.4, 2.6, 1.3, s * .5, 0, 7); c.fill(); } c.restore(); },
  ducks(c, x, y) { c.beginPath(); c.ellipse(x, y, 5, 3, 0, 0, 7); c.fill(); c.beginPath(); c.arc(x + 4.6, y - 3.6, 2.2, 0, 7); c.fill(); c.fillRect(x + 6, y - 4, 3, 1.4); },
  marrows(c, x, y) { c.save(); c.globalAlpha *= 1.5; c.translate(x, y); c.rotate(-.5); c.fillStyle = "#5d7a3c"; c.beginPath(); c.ellipse(0, 0, 7, 3, 0, 0, 7); c.fill(); c.strokeStyle = "#dfe6b4"; c.lineWidth = .8; c.beginPath(); c.moveTo(-5, 0); c.lineTo(5, 0); c.stroke(); c.restore(); },
};
function wallpaper(c, room, x, y, w, h) {
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.fillStyle = DECOR.paper[room.paper]; c.fillRect(x, y, w, h); c.globalAlpha = .4; c.fillStyle = ["cupboard", "tea", "mint"].includes(room.paper) ? "#8d8468" : "#fffaf0";
  if (room.pattern === "stripes") for (let i = 0; i < w; i += 18) c.fillRect(x + i, y, 8, h); else for (let j = 0; j * 22 < h + 11; j++) for (let i = 0; i * 26 < w + 26; i++) REPEATS[room.pattern](c, x + 8 + i * 26 + (j % 2) * 13, y + 10 + j * 22);
  c.restore();
}
/* What is on the wall, in a frame 40 by 32 with its corner at x, y. The ducks don't have a frame. */
function onTheWall(c, r, which, x, y, me) {
  if (which === "duck") { for (let i = 0; i < 3; i++) { const k = 1 - i * .18, a = x + 34 - i * 15, b = y + 2 + i * 12; c.fillStyle = "#6d8a94"; c.beginPath(); c.ellipse(a, b, 8 * k, 3.4 * k, -.3, 0, 7); c.fill(); c.stroke(); r.poly("#f1e8d2", [a - 4 * k, b], [a - 7 * k, b - 10 * k], [a + 3 * k, b - 1]); r.disc(a + 9 * k, b - 4 * k, 3 * k, "#3f6b57"); } return; }
  r.box(x, y, 40, 32, "#7a5535"); c.save(); c.beginPath(); c.rect(x + 3, y + 3, 34, 26); c.clip(); c.fillStyle = { ship: "#93a9b5", you: "#d9c795", marrow: "#e9dfc4" }[which] || "#a9d3e6"; c.fillRect(x, y, 40, 32); c.lineWidth = 1;
  if (which === "pond" || which === "cow") { c.fillStyle = "#7f9a5c"; c.fillRect(x, y + 19, 40, 14); }
  if (which === "pond") { c.fillStyle = "#5f8fae"; c.beginPath(); c.ellipse(x + 20, y + 24, 12, 3.6, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#fff"; c.beginPath(); c.ellipse(x + 22, y + 22, 2.6, 1.5, 0, 0, 7); c.fill(); }
  if (which === "cow") { r.box(x + 13, y + 12, 16, 8, "#f4f0e2"); r.box(x + 7, y + 9, 7, 6, "#f4f0e2"); c.fillStyle = "#3b3532"; c.fillRect(x + 17, y + 13, 5, 4); c.fillRect(x + 25, y + 12, 3, 5); for (const a of [14, 26]) r.box(x + a, y + 20, 1.6, 5, "#3b3532"); }
  if (which === "ship") { c.save(); c.translate(x + 20, y + 21); c.rotate(.45); r.poly("#7a4632", [-11, 0], [11, 0], [7, 7], [-8, 7]); r.poly("#f4f0e2", [0, -14], [0, -1], [9, -1]); c.restore(); c.fillStyle = "#4b6f83"; c.fillRect(x, y + 23, 40, 10); }
  if (which === "marrow") { c.fillStyle = "#5d7a3c"; c.beginPath(); c.ellipse(x + 20, y + 17, 13, 6, -.15, 0, 7); c.fill(); c.stroke(); c.strokeStyle = "#cfdc9a"; c.beginPath(); c.moveTo(x + 9, y + 18); c.lineTo(x + 31, y + 15); c.stroke(); c.strokeStyle = INK; }
  if (which === "you") { c.translate(x + 20, y + 47); figureOn(c, { ...sitter({ ...me, activity: "", inside: "" }), dog: "" }, 1.9); const k = 1.9 * 1.15 * ({ short: .88, tall: 1.13 }[me.height] || 1), eyes = -13.8 * k; c.fillStyle = INK; for (const s of [-2, 2]) { c.beginPath(); c.arc(s, eyes + .5, .8, 0, 7); c.fill(); } c.strokeStyle = INK; c.beginPath(); c.arc(0, eyes + 1.6, 2.2, .3, 2.84); c.stroke(); }
  c.restore();
}
/* Whatever is in the corner, standing on the floor at x, and no more than 44 wide. */
const CORNERS = {
  none() {},
  armchair(r, c, x, f) { r.box(x + 2, f - 40, 40, 32, "#9c5b4a"); r.box(x - 1, f - 24, 9, 24, "#b06a56"); r.box(x + 36, f - 24, 9, 24, "#b06a56"); r.box(x + 8, f - 17, 28, 11, "#c27d67"); r.box(x + 13, f - 36, 18, 15, "#e9d9b8"); },
  clock(r, c, x, f) { r.box(x + 12, f - 74, 20, 74, "#6f4427"); r.box(x + 9, f - 76, 26, 24, "#7d4f30"); r.disc(x + 22, f - 64, 8.5, "#f4f0e2"); c.beginPath(); for (const [turn, len] of [[state.now / 720, 4], [state.now / 60, 6.6]]) { const a = turn * Math.PI * 2 - Math.PI / 2; c.moveTo(x + 22, f - 64); c.lineTo(x + 22 + Math.cos(a) * len, f - 64 + Math.sin(a) * len); } c.stroke(); r.box(x + 16, f - 46, 12, 32, "#3b2a20"); const s = calm || !state.speed ? 0 : Math.sin(performance.now() / 500) * 3; c.beginPath(); c.moveTo(x + 22, f - 45); c.lineTo(x + 22 + s, f - 24); c.stroke(); r.disc(x + 22 + s, f - 22, 3, "#d9b64a"); },
  piano(r, c, x, f) { r.box(x - 4, f - 46, 52, 46, "#4a2f22"); r.box(x - 7, f - 27, 58, 5, "#5d3c2b"); c.fillStyle = "#f7f3e6"; c.fillRect(x - 4, f - 27, 52, 3.4); c.fillStyle = INK; for (let i = 0; i < 12; i++) if (i % 7 !== 2 && i % 7 !== 6) c.fillRect(x - 1 + i * 4.2, f - 27, 1.8, 2); r.box(x + 13, f - 43, 18, 12, "#f4f0e2"); },
  plant(r, c, x, f) { r.poly("#b0613f", [x + 11, f - 17], [x + 33, f - 17], [x + 30, f], [x + 14, f]); for (let i = 0; i < 11; i++) { const a = -Math.PI / 2 + (i - 5) * .3, len = 34 + scatter(i, 60) * 24, sway = calm || !state.speed ? 0 : Math.sin(performance.now() / 1400 + i) * .02; c.save(); c.translate(x + 22, f - 17); c.rotate(a + sway); c.fillStyle = i % 2 ? "#4d7a45" : "#3f6b3c"; c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(len * .5, -8, len, 0); c.quadraticCurveTo(len * .5, 8, 0, 0); c.fill(); c.lineWidth = 1; c.stroke(); c.restore(); } c.lineWidth = 1.6; },
  pike(r, c, x, f) { r.box(x + 3, f - 26, 38, 26, "#7d5638"); r.box(x - 4, f - 52, 52, 26, "#cfe0dc"); c.fillStyle = "#6d7d4c"; c.beginPath(); c.moveTo(x + 1, f - 38); c.quadraticCurveTo(x + 20, f - 49, x + 36, f - 38); c.lineTo(x + 44, f - 45); c.lineTo(x + 44, f - 31); c.lineTo(x + 36, f - 37); c.quadraticCurveTo(x + 20, f - 28, x + 1, f - 38); c.fill(); c.stroke(); r.disc(x + 8, f - 40, 1.6, "#fff"); },
  ladder(r, c, x, f) { c.save(); c.lineWidth = 3.4; c.strokeStyle = "#a87447"; c.beginPath(); c.moveTo(x + 4, f); c.lineTo(x + 20, f - 80); c.moveTo(x + 24, f); c.lineTo(x + 38, f - 80); for (let i = 1; i < 7; i++) { c.moveTo(x + 4 + i * 2.3, f - i * 11.5); c.lineTo(x + 24 + i * 2, f - i * 11.5); } c.stroke(); c.restore(); },
};
/* Called from inside.js, in place of the usual walls and floor. */
function yourWalls(r) {
  const c = r.c, { room } = state.cottage, { w, h, floor: f } = ROOM, tiled = room.floor === "tiles"; r.shell(DECOR.paper[room.paper], DECOR.floor[room.floor], !tiled && room.floor !== "carpet"); wallpaper(c, room, 0, 0, w, f - 8); c.lineWidth = 1.6; r.box(-2, f - 7, w + 4, 7, "#f1e8d2");
  if (tiled) { c.save(); c.beginPath(); c.rect(0, f, w, h - f); c.clip(); c.strokeStyle = "rgba(70,80,80,.4)"; c.lineWidth = 1; c.beginPath(); for (let i = -14; i < 15; i++) { c.moveTo(w / 2 + i * 30, f); c.lineTo(w / 2 + i * 62, h); } for (const y of [12, 27, 46, 70]) { c.moveTo(0, f + y); c.lineTo(w, f + y); } c.stroke(); c.restore(); }
  if (room.floor === "carpet") { c.fillStyle = "#d9a84e88"; for (let j = 0; j < 5; j++) for (let i = 0; i < 14; i++) { const x = (i + (j % 2) / 2) * 29, y = f + 11 + j * 20; c.beginPath(); c.moveTo(x, y - 6); c.lineTo(x + 9, y); c.lineTo(x, y + 6); c.lineTo(x - 9, y); c.closePath(); c.fill(); } }
}
function yourThings(r) {
  const c = r.c, { room, gifts, me } = state.cottage, f = ROOM.floor; c.lineWidth = 1.6; c.strokeStyle = INK; r.curtains(40, 38, DECOR.curtains[room.curtains]); onTheWall(c, r, room.picture, 124, 26, me); c.lineWidth = 1.6; c.strokeStyle = INK; CORNERS[room.corner](r, c, 122, f);
  // As much of the mantelpiece as there is room for, on either side of the clock
  gifts.forEach((g, i) => { c.save(); c.translate([177, 190, 202, 225, 237, 250][i], f - 68); c.scale(.42, .42); giftOn(c, g, performance.now()); c.restore(); });
  if (room.rug !== "none") { c.fillStyle = DECOR.rug[room.rug]; if (room.rug === "sheep") { c.beginPath(); for (let i = 0; i <= 30; i++) { const a = i / 30 * Math.PI * 2, k = 1 + (i % 2) * .09; c.lineTo(186 + Math.cos(a) * 74 * k, 214 + Math.sin(a) * 19 * k); } c.fill(); c.lineWidth = 1; c.stroke(); } else { c.beginPath(); c.ellipse(186, 214, 130, 24, 0, 0, 7); c.fill(); c.strokeStyle = "#fffaf055"; c.lineWidth = 3; c.beginPath(); c.ellipse(186, 214, 116, 19, 0, 0, 7); c.stroke(); } } c.lineWidth = 1.6; c.strokeStyle = INK;
}

/* A square of it, for choosing by. */
function sampleOf(what, key, room) {
  const pic = el("canvas", { width: 112, height: 92, "aria-hidden": "true" }), c = pic.getContext("2d"), r = new Room(pic, null); c.scale(2, 2); c.lineWidth = 1.4; c.strokeStyle = INK; c.lineJoin = "round"; const flat = (k) => { c.fillStyle = k; c.fillRect(0, 0, 56, 46); };
  if (what === "paper" || what === "pattern") wallpaper(c, { ...room, [what]: key }, 0, 0, 56, 46); else if (what === "curtains") { flat("#a9d3e6"); r.curtains(14, 8, DECOR.curtains[key], 28, 24); } else if (what === "floor") { flat(DECOR.floor[key]); c.strokeStyle = "rgba(50,35,20,.35)"; c.beginPath(); if (key !== "carpet") for (let i = 1; i < 4; i++) { c.moveTo(i * 14, 0); c.lineTo(i * 14, 46); if (key === "tiles") { c.moveTo(0, i * 12); c.lineTo(56, i * 12); } } c.stroke(); if (key === "carpet") { c.fillStyle = "#d9a84e88"; for (const [x, y] of [[14, 12], [42, 12], [28, 24], [14, 36], [42, 36]]) { c.beginPath(); c.moveTo(x, y - 7); c.lineTo(x + 9, y); c.lineTo(x, y + 7); c.lineTo(x - 9, y); c.fill(); } } }
  else if (what === "rug") { flat("#a87c50"); if (key !== "none") { c.fillStyle = DECOR.rug[key]; c.beginPath(); c.ellipse(28, 24, 23, 13, 0, 0, 7); c.fill(); c.stroke(); } } else if (what === "picture") { flat("#e6dfcb"); onTheWall(c, r, key, 8, 7, state.cottage.me); } else { flat("#e6dfcb"); c.translate(10.5, 2); c.scale(.53, .53); CORNERS[key](r, c, 11, 79); }
  return pic;
}

let decorating = "paper";
async function drawCottage(said = "") {
  const d = await get("cottage"), entering = tab !== "cottage"; tab = "cottage"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Your cottage")];
  if (!d.here || !state.cottage) return fill(head, el("p", {}, d.away ? "You are away, staying in somebody else’s village. The curtains will have to wait." : "You would need to live here first. Nobody lets a stranger put up wallpaper."), d.away ? null : el("button", { className: "action", onclick: () => drawYou().catch(() => {}) }, "Move in"));
  state.cottage.room = d.room; const place = world.places[d.place], [pic] = lookInside(place), says = el("p", { className: "answer", role: "status", hidden: !said }, said), samples = el("div", { className: "samples" }), NAMES = { paper: "Wallpaper", pattern: "Pattern", curtains: "Curtains", floor: "Floor", rug: "Rug", picture: "Picture", corner: "The corner" };
  const tabs = el("div", { className: "row chapters" }, Object.entries(NAMES).map(([what, name]) => { const b = el("button", { className: "action plain small", onclick: () => { decorating = what; show(); } }, name); b.dataset.what = what; return b; }));
  const show = () => { for (const b of tabs.children) b.setAttribute("aria-pressed", String(b.dataset.what === decorating)); samples.replaceChildren(...d.choices[decorating].map(([key, name]) => { const what = decorating, b = el("button", { onclick: () => pick(what, key, b) }, sampleOf(what, key, d.room), el("span", {}, name)); b.setAttribute("aria-pressed", String(d.room[what] === key)); return b; })); };
  const pick = async (what, key, b) => { const got = await post("cottage", { what, to: key }).catch(() => ({ ok: false, said: "The paste has gone hard. Try again." })); if (tab !== "cottage" || !says.isConnected) return; if (got.ok) { d.room = { ...d.room, [what]: key }; if (state.cottage) state.cottage.room = d.room; if (sound.on && sound.audio) sound.clack(); for (const one of samples.children) one.setAttribute("aria-pressed", String(one === b)); } says.hidden = false; says.textContent = got.said; };
  fill(head, el("p", { className: "quiet" }, `The front room at ${d.name}${d.host ? `, which is really ${d.host}’s, but nobody has said anything yet` : ""}. It can be seen from the road, so people will have a view.`), pic, says, tabs, samples, el("p", { className: "quiet gap" }, "What is on the mantelpiece came from people whom you have ", el("button", { className: "link", onclick: () => drawFavours() }, "done something for"), ".")); show();
}
