/* The village photograph album. Each picture is developed again whenever somebody turns to it. */
"use strict";

let albumAt = 0, albumPrint = { key: "" };
const PRINT = { w: 340, h: 238 };

/* A person as they were on the day, wearing whatever they had on. */
function sitter(p) { const n = Number(p.id.slice(1)); return { ...p, x: 0, y: 0, moving: false, dog: "", id: "sitter", seed: scatter(n, 3), skin: ["#f0cfae", "#e8bd95", "#c99266", "#9a6844", "#f3d9c0"][Math.floor(scatter(n, 5) * 5)], hair: ["#5b3a24", "#2f2622", "#b98a4a", "#8d4a2b"][Math.floor(scatter(n, 6) * 4)] }; }

/* Anybody who cannot walk yet is held by the first grown-up, unless there is not one. */
const carried = (p, photo) => p.age < 1 && photo.who.some(q => q.age >= 16);

/* Who stands where: tall people at the back, small ones at the front, and whoever it is all about in the middle. */
function lineUp(photo) {
  const size = (p) => p.age < 16 ? p.age * .04 : { short: .8, middling: 1, tall: 1.2 }[p.height], stars = photo.who.filter(p => photo.first.includes(p.id) && !carried(p, photo)), rest = photo.who.filter(p => !photo.first.includes(p.id) && !carried(p, photo)).sort((a, b) => size(b) - size(a));
  const behind = photo.who.length > 6 ? rest.splice(0, Math.floor(photo.who.length / 2)) : [], half = Math.floor(rest.length / 2); return [behind, [...rest.slice(0, half), ...stars, ...rest.slice(half)]].filter(row => row.length);
}

function develop(photo) {
  const key = `${world.names.village} ${photo.n}`; if (albumPrint.key === key) return albumPrint.sheet;
  const { w: W, h: H } = PRINT, sheet = el("canvas", { width: W * 3, height: H * 3 }), c = sheet.getContext("2d"), p = new Painter(world), at = world.places[photo.place], look = photo.look, dice = (a, b = 0) => scatter(photo.n, a, b);
  p.refresh({ ...state, decor: photo.key ? [photo.key] : [], built: [], ...look });
  // Stand back far enough to get in the front of the building, or a good piece of the ground.
  const wide = 11 * CELL, tall = wide * H / W, cx = (at.x + (at.outdoors ? 0 : at.w / 2)) * CELL, foot = at.outdoors ? (at.y + 2.2) * CELL : (at.y + at.h + 1.3) * CELL, X = Math.max(0, Math.min(p.w * CELL - wide, cx - wide / 2)), Y = Math.max(0, Math.min(p.h * CELL - tall, foot - tall * .9));
  c.scale(3, 3); c.fillStyle = "#ddd"; c.fillRect(0, 0, W, H); c.save();
  const tilt = photo.flaw === "crooked" ? dice(1) > .5 ? .085 : -.085 : 0, low = photo.flaw === "heads"; if (low) { c.scale(1.5, 1.5); c.translate(-W / 6, -194); } c.translate(W / 2, H / 2); c.rotate(tilt); c.scale(tilt ? 1.14 : 1, tilt ? 1.14 : 1); c.translate(-W / 2, -H / 2);
  c.imageSmoothingQuality = "high"; const more = low ? 125 : 0, k = W / wide; c.drawImage(p.sheet, X * SHARP, Y * SHARP, wide * SHARP, Math.min(tall + more / k, p.h * CELL - Y) * SHARP, 0, 0, W, Math.min(tall + more / k, p.h * CELL - Y) * k); p.sheet.width = p.sheet.height = 0;
  if (look.dark) { c.fillStyle = "#0f1838b0"; c.fillRect(-60, -60, W + 120, H + 170); }
  if (photo.key === "bonfire") { for (const [r, tint] of [[34, "#d9531e"], [23, "#f08a24"], [12, "#ffd75a"]]) { c.fillStyle = tint; c.beginPath(); c.moveTo(286 - r, 128); c.quadraticCurveTo(286 - r * .9, 128 - r, 286 - r * .2, 128 - r * 2.3); c.quadraticCurveTo(286 + r * .3, 128 - r * 1.4, 286 + r * .6, 128 - r * 1.7); c.quadraticCurveTo(286 + r, 128 - r * .6, 286 + r, 128); c.closePath(); c.fill(); } }
  if (look.dark) { const flash = c.createRadialGradient(W / 2, H * .7, 10, W / 2, H * .7, 190); flash.addColorStop(0, "#fff3cf70"); flash.addColorStop(1, "#fff3cf00"); c.fillStyle = flash; c.fillRect(-60, -60, W + 120, H + 170); }
  // Everybody say cheese.
  const rows = lineUp(photo), baby = photo.who.find(q => carried(q, photo)), arms = baby && rows.flat().find(q => q.age >= 16), old = pen, base = H - 16; pen = c;
  try {
    rows.forEach((row, r) => { const gap = Math.min(46, (W - 50) / row.length), front = r === rows.length - 1, y = base - (front ? 0 : 27), size = front ? 2.9 : 2.7; row.forEach((q, i) => {
      const x = W / 2 + (i - (row.length - 1) / 2) * gap + (scatter(i, r, photo.n) - .5) * 6, f = sitter(q), put = (dx, alpha) => { c.save(); c.globalAlpha = alpha; c.translate(x + dx, y + (scatter(i, r + 4) - .5) * 5); c.scale(size, size); drawFigure(f, 0); c.restore(); };
      if (photo.flaw === "blur" && q.id === photo.victim) { put(-7, .35); put(0, .45); put(8, .35); } else put(0, 1);
      if (q.age < 1) return; const child = q.age < 16, K = (child ? .55 + q.age * .02 : { short: .88, middling: 1, tall: 1.13 }[q.height]) * 1.15 * size, hx = x, hy = y + (scatter(i, r + 4) - .5) * 5 - 13.6 * K; if (photo.flaw === "blur" && q.id === photo.victim) return;
      c.strokeStyle = c.fillStyle = "#2b2220"; c.lineWidth = 1; const shut = photo.flaw === "blink" && q.id === photo.victim; for (const s of [-1.05, 1.05]) { c.beginPath(); if (shut) { c.moveTo(hx + s * K - 1.4, hy); c.lineTo(hx + s * K + 1.4, hy); c.stroke(); } else { c.arc(hx + s * K, hy, 1, 0, 7); c.fill(); } }
      c.beginPath(); scatter(Number(q.id.slice(1)), photo.n, 9) > .22 ? c.arc(hx, hy + .5 * K, 1.1 * K, .4, 2.74) : (c.moveTo(hx - .9 * K, hy + 1.4 * K), c.lineTo(hx + .9 * K, hy + 1.4 * K)); c.stroke();
      if (q === arms) { c.save(); c.translate(hx + 3, hy + 9 * K); c.rotate(-.35); c.fillStyle = "#f3ead2"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.ellipse(0, 0, 12, 6.5, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = sitter(baby).skin; c.beginPath(); c.arc(9, -1, 4.6, 0, 7); c.fill(); c.stroke(); c.restore(); }
      if (q.dog && front) animal(x + 17, y + 4, ["#8a5a35", "#e6dccb", "#3b3532"][Math.floor(f.seed * 3)], 2.3, 0, false);
    }); });
    if (photo.flaw === "dog") { c.save(); c.globalAlpha = .85; animal(W * (.25 + dice(3) * .5), H - 4, "#8a5a35", 4.2, 40, true); c.restore(); }
  } finally { pen = old; }
  if (photo.key === "wedding") for (let i = 0; i < 70; i++) { c.fillStyle = ["#f6d7e0", "#fffdf2", "#f2e29a", "#cfe3ee"][i % 4]; c.fillRect(dice(i, 1) * W, dice(i, 2) * H * .9, 3, 2.2); }
  if (look.sky === "snow") for (let i = 0; i < 90; i++) { c.fillStyle = "#ffffffd0"; c.beginPath(); c.arc(dice(i, 3) * W, dice(i, 4) * H, .8 + dice(i, 5) * 1.4, 0, 7); c.fill(); }
  if (["rain", "drizzle", "storm"].includes(look.sky)) { c.strokeStyle = "#e6eef266"; c.lineWidth = .8; c.beginPath(); for (let i = 0; i < 90; i++) { const x = dice(i, 3) * W, y = dice(i, 4) * H; c.moveTo(x, y); c.lineTo(x - 3, y + 10); } c.stroke(); }
  if (look.sky === "fog") { c.fillStyle = "#e4e6e366"; c.fillRect(-60, -60, W + 120, H + 120); }
  c.restore();
  if (photo.flaw === "bird") { c.fillStyle = "#4a4d55"; c.strokeStyle = "#2b2220"; c.lineWidth = 1.5; c.beginPath(); c.ellipse(W - 40, 34, 46, 34, .3, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#e0a63a"; c.beginPath(); c.moveTo(W - 84, 26); c.lineTo(W - 116, 38); c.lineTo(W - 82, 44); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#fff"; c.beginPath(); c.arc(W - 66, 24, 7, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#1a1a1a"; c.beginPath(); c.arc(W - 68, 25, 3, 0, 7); c.fill(); }
  if (photo.flaw === "thumb") { const g = c.createRadialGradient(W - 4, H + 6, 8, W - 4, H + 6, 66); g.addColorStop(0, "#d98d74"); g.addColorStop(.7, "#e0a088e8"); g.addColorStop(1, "#e0a08800"); c.fillStyle = g; c.fillRect(W - 80, H - 80, 80, 80); }
  // A little of the colour has gone, as it does.
  c.save(); c.globalCompositeOperation = "color"; c.fillStyle = "#a98a5c"; c.globalAlpha = .3; c.fillRect(0, 0, W, H); c.restore(); c.fillStyle = "#ffe6b01c"; c.fillRect(0, 0, W, H); const edge = c.createRadialGradient(W / 2, H / 2, 90, W / 2, H / 2, 215); edge.addColorStop(0, "#2a1a0a00"); edge.addColorStop(1, "#2a1a0a58"); c.fillStyle = edge; c.fillRect(0, 0, W, H);
  albumPrint = { key, sheet }; return sheet;
}

/* A page of the album: black paper, corners, and white ink. */
function albumPage(photo) {
  const W = 372, H = 306, pic = el("canvas", { width: W * 3, height: H * 3, className: "bench print", role: "img", "aria-label": `A photograph: ${photo.title}, ${photo.date}, with ${photo.who.map(p => p.name).join(", ")}` }), c = pic.getContext("2d"); c.scale(3, 3); c.fillStyle = "#2b2927"; c.fillRect(0, 0, W, H); c.fillStyle = "#ffffff07"; for (let i = 0; i < 160; i++) c.fillRect(scatter(i, 1) * W, scatter(i, 2) * H, 2, 1);
  const x = 16, y = 14, b = 6; c.fillStyle = "#00000066"; c.fillRect(x - b + 3, y - b + 4, PRINT.w + b * 2, PRINT.h + b * 2); c.fillStyle = "#f6f1e2"; c.fillRect(x - b, y - b, PRINT.w + b * 2, PRINT.h + b * 2); c.drawImage(develop(photo), x, y, PRINT.w, PRINT.h);
  c.fillStyle = "#4b4640"; for (const [X, Y, a, d] of [[x - b - 2, y - b - 2, 1, 1], [x + PRINT.w + b + 2, y - b - 2, -1, 1], [x - b - 2, y + PRINT.h + b + 2, 1, -1], [x + PRINT.w + b + 2, y + PRINT.h + b + 2, -1, -1]]) { c.beginPath(); c.moveTo(X, Y); c.lineTo(X + a * 19, Y); c.lineTo(X, Y + d * 19); c.closePath(); c.fill(); }
  c.fillStyle = "#f3eee0"; c.textAlign = "center"; let size = 18; do { c.font = `italic ${size}px Fell, Georgia, serif`; size -= .5; } while (c.measureText(photo.title).width > W - 24 && size > 9); c.fillText(photo.title, W / 2, 280); c.font = "13px Fell, Georgia, serif"; c.fillStyle = "#c9c2b0"; c.fillText(photo.date, W / 2, 297); return pic;
}

async function drawAlbum(said = "", show = null) {
  await document.fonts.load("italic 18px Fell").catch(() => {}); await document.fonts.load("13px Fell").catch(() => {});
  const d = await get("album"), entering = tab !== "album"; tab = "album"; chosen = null; if (entering) { content.scrollTop = 0; albumAt = d.photos.length - 1; } if (show !== null) albumAt = d.photos.findIndex(p => p.n === show); albumAt = Math.max(0, Math.min(d.photos.length - 1, albumAt));
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const photo = d.photos[albumAt], turn = (n) => { const way = n > albumAt ? ".later" : ".earlier"; albumAt = n; drawAlbum().then(() => { const same = content.querySelector(way); if (same && !same.disabled) same.focus({ preventScroll: true }); }).catch(() => {}); }, alive = (p) => figures.has(p.id);
  const where = el("select", { "aria-label": "Where to point the camera" }, d.places.map(([key, name, many]) => el("option", { value: key }, `${name[0].toUpperCase()}${name.slice(1)} (${many})`)));
  const act = async (body) => { const got = await post("album", body).catch(() => ({ said: "The camera is stuck." })); if (tab === "album") await drawAlbum(got.said, got.ok && got.n !== undefined ? got.n : null); };
  const held = photo && photo.who.find(p => carried(p, photo)), names = photo ? lineUp(photo).reverse().map((row, i, all) => [all.length > 1 ? i ? "Behind: " : "In front, from the left: " : "From the left: ", row.map((p, j) => [j ? ", " : "", alive(p) ? link(p) : p.name]).flat(), ". "]) : null;
  fill(el("button", { className: "link", onclick: () => openTab("news") }, "Back"), el("h2", { className: "gap" }, "The photograph album"),
    photo ? [albumPage(photo), el("div", { className: "row" }, el("button", { className: "action plain earlier", disabled: albumAt === 0, onclick: () => turn(albumAt - 1) }, "Earlier"), el("button", { className: "action plain later", disabled: albumAt === d.photos.length - 1, onclick: () => turn(albumAt + 1) }, "Later"), el("span", { className: "quiet" }, `${albumAt + 1} of ${d.photos.length}`)),
      said ? el("p", { className: "answer", role: "status" }, said) : null, photo.note ? el("p", {}, photo.note) : null, el("p", {}, names, held ? [alive(held) ? link(held) : held.name, " is the one being held."] : null), el("p", { className: "quiet" }, photo.mine ? "Taken by you." : photo.by ? ["Taken by ", link(photo.by), ", who is therefore not in it."] : null)]
      : el("p", { className: "answer" }, said || "It is empty. Somebody is bound to bring a camera the next time that there is an occasion."),
    el("h3", { className: "gap" }, "Take one yourself"), d.may ? d.places.length ? [el("p", {}, "There is one left on the film today. Whoever is there will be asked to stand outside, and smile."), el("div", { className: "row" }, where, el("button", { className: "action", onclick: (e) => { e.target.disabled = true; act({ do: "take", place: where.value }).catch(() => {}); } }, "Say cheese"))] : el("p", {}, "Everybody is asleep, and would not thank you.") : el("p", { className: "quiet" }, "You have taken one today. There will be more film tomorrow."),
    photo ? el("div", { className: "row gap" }, el("button", { className: "action plain", onclick: () => { const a = el("a", { href: content.querySelector(".print").toDataURL("image/png"), download: `${photo.title.replace(/[^\w ]+/g, "").trim().replace(/ +/g, "-").toLowerCase()}.png` }); a.click(); } }, "Save this one"), el("button", { className: "action plain", onclick: () => act({ do: "remove", n: photo.n }).catch(() => {}) }, "Take it out")) : null,
    d.photos.length > 1 ? [el("h3", { className: "gap" }, "All of them"), d.photos.map((p, i) => [p, i]).reverse().map(([p, i]) => el("div", { className: "line" }, el("time", {}, p.date), el("button", { className: "link", onclick: () => { albumAt = i; content.scrollTop = 0; drawAlbum().catch(() => {}); } }, p.title)))] : null);
}
