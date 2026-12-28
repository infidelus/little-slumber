/* The camera club: what's in the picture that you've just taken when you're down there on foot (see onfoot.js), and the album to stick
   it in. Which things there are pages for is in camera.py, and the easy ones are first. */
"use strict";

const SNAP = { w: 300, h: 200, tall: .07 };                // how big the ones in the album are, and how much of the picture something has to take up
/* What each of them is called in the middle of a sentence. The hard ones are last, and a picture goes in for the hardest thing that's in it. */
const SNAP_CALLED = { crowd: "a crowd", sign: "the village sign", duck: "a duck", sheep: "a sheep", clock: "the church clock", cat: "a cat", marrow: "the Flying Marrow", gnome: "a gnome", bench: "somebody on the bench", pub: "the pub", stick: "a dog with a stick", moon: "the Moon", above: "a view from the air", asleep: "somebody asleep", stars: "a picture in the stars", kite: "a kite", wild: "something wild", puddle: "somebody in a puddle", tree: "the Christmas tree", snowman: "the snowman", band: "the band", raft: "a raft", rocket: "a firework", rainbow: "a rainbow" };
const SNAP_ORDER = Object.fromEntries(Object.keys(SNAP_CALLED).map((k, i) => [k, i]));
/* The names that the cards have, and what they are. */
const SNAPPED = [[/^sign$/, "sign"], [/^duck /, "duck"], [/^(sheep|lamb) /, "sheep"], [/^cat /, "cat"], [/^gnome /, "gnome"], [/^marrow$/, "marrow"], [/^wild (?!butterfly|swallow|bat |robin|frog)/, "wild"], [/^kite p/, "kite"], [/^snowman$/, "snowman"], [/^raft /, "raft"], [/^burst /, "rocket"]];

/* Everything in the picture that there's a page for, as { key: [how much of the height it is, who it is] }. The ones that are there but too small are in "tiny". */
function inThePicture({ crowd, walk, room, fly, houses, stars, see, hidden, sun, H, W }) {
  const got = {}, tiny = new Set(), inside = (p, by = .04) => p && p[0] > W * by && p[0] < W * (1 - by) && p[1] > H * by && p[1] < H * (1 - by), add = (key, size, who = null, need = SNAP.tall) => { if (size < need) return void tiny.add(key); if (!got[key] || got[key][0] < size) got[key] = [size, who]; };
  /* How tall something is, if you can see it: where it's standing, and how high its feet and its head are. */
  const tall = (x, z, low, high) => { if (!fly && hidden(x, z)) return 0; const a = see(x, low, z), b = see(x, high, z); return a && b && inside([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) ? Math.abs(a[1] - b[1]) / H : 0; };
  if (room) {
    const seen = [...room.places.values()].filter(q => q.f.id !== state.you).map(q => [q.f, tall(q.x, q.z, q.up || 0, (q.up || 0) + .9)]).filter(q => q[1] > .04);
    for (const [f, size] of seen) if (f.activity === "asleep") add("asleep", size, f.id, .05); if (room.p.id === "pub" && seen.length > 2) add("pub", 1); else if (seen.length > 5) add("crowd", 1);
  } else {
    const people = []; for (const [q, x, z, up, size] of crowd) {
      const high = tall(x, z, up - (q.h - q.y) * size, up + q.y * size); if (!high) continue; const kind = SNAPPED.find(([k]) => k.test(q.key)); if (kind) add(kind[1], high, kind[1] === "wild" ? q.key.split(" ")[1] : null, kind[1] === "duck" || kind[1] === "cat" || kind[1] === "wild" ? .04 : SNAP.tall);
      if (/^fetched /.test(q.key) && walk.dog && Math.hypot(x - walk.dog.x, z - walk.dog.z) < 1) add("stick", tall(walk.dog.x, walk.dog.z, 0, .5)); const f = figures.get(q.key.split(" ")[0]); if (!f || f.id === state.you) continue; if (high > .045) people.push(f); if (f.activity === "sitting on the bench" && !f.moving) add("bench", high, f.id); if (f.activity === "jumping in puddles" && !f.moving) add("puddle", high, f.id);
    }
    if (people.length > 5) add("crowd", 1); const church = houses.find(h => h.p.kind === "church"), tower = church && church.model.pieces.find(q => q.name === "Tower"); if (tower && walk.z > church.z) { const x = church.x + (tower.to[0] + 13) * church.k, z = church.z + (tower.to[2] + .5) * church.k, p = see(x, 40.5 * church.k, z), q = see(x, 55.5 * church.k, z); if (inside(p) && inside(q) && !houses.some(h => h !== church && blockedBy(h, walk, x, z))) add("clock", Math.abs(p[1] - q[1]) / H, null, .035); }
    const g = world.places.green; if (state.month === 12 && darkness() > .4) add("tree", tall(g.x - .9, g.y + 1.6, .3, 4)); if (state.concert && state.concert.on) { const [x, y] = standSpot(); add("band", tall(x / CELL, y / CELL, 0, 3), null, .15); }
    if (fly && fly.y > 9 && walk.pitch < -.12) add("above", 1); const far = (v) => see(walk.x + v[0] * 60, FOOT.eye + (fly ? fly.y : 0) + v[1] * 60, walk.z + v[2] * 60), behind = (v) => !fly && houses.some(h => { for (let n = 1; n < 24; n++) if (Math.abs(walk.x + v[0] * n - h.x) < h.w / 2 && Math.abs(walk.z + v[2] * n - h.z) < h.d / 2) return FOOT.eye + v[1] * n < h.top; return false; });
    if (stars.out && stars.round) { const m = stars.moon; if (m && m[1] > .08 && inside(far(m)) && !behind(m)) add("moon", 1); for (const f of [...stars.d.found, ...stars.d.yours]) { const all = [...new Set(f.lines.flat())].map(i => stars.at(starList[i].at)); if (all.every(v => v[1] > .06 && inside(far(v), .01) && !behind(v))) add("stars", 1); } }
    if (state.rainbow && !fly) { const n = Math.hypot(sun[0], .12, sun[2]), b = [-sun[0] / n, -.12 / n, -sun[2] / n], side = [b[2], 0, -b[0]], long = Math.hypot(...side) || 1, up = [0, 1, 0]; let seen = 0; for (let i = 1; i < 12; i++) { const a = i / 12 * Math.PI, v = [0, 1, 2].map(k => b[k] * .766 + (Math.cos(a) * side[k] / long + Math.sin(a) * up[k]) * .643); if (v[1] > .06 && inside(far(v), 0) && !behind(v)) seen++; } if (seen > 2) add("rainbow", 1); }
  }
  for (const k of Object.keys(got)) tiny.delete(k); return { got, tiny: [...tiny] };
}
const blockedBy = (h, walk, x, z) => { for (let i = 1; i < 12; i++) { const a = walk.x + (x - walk.x) * i / 12, b = walk.z + (z - walk.z) * i / 12; if (Math.abs(a - h.x) < h.w / 2 && Math.abs(b - h.z) < h.d / 2) return true; } return false; };

/* The middle of the picture, made small enough to keep. */
function snapSmall(screen) {
  const { w, h } = SNAP, s = el("canvas", { width: w, height: h }), k = Math.max(w / screen.width, h / screen.height), c = s.getContext("2d"); c.imageSmoothingQuality = "high"; c.drawImage(screen, (w - screen.width * k) / 2, (h - screen.height * k) / 2, screen.width * k, screen.height * k);
  let good = .82, url; do url = s.toDataURL("image/jpeg", good); while (url.length > 29000 && (good -= .12) > .1); return url;
}

/* All of them in frames, on one sheet, for hanging on a wall in indoors.js. It gives back the sheet, and where each one is on it. */
async function framed(pages) {
  const w = 316, h = 216, across = 6, [s, c] = footCanvas(w * across, h * Math.max(1, Math.ceil(pages.length / across))), out = [];
  await Promise.all(pages.map(async (p, i) => { const x = i % across * w, y = Math.floor(i / across) * h, pic = new Image(); pic.src = p.picture; await pic.decode().catch(() => {}); c.fillStyle = "#4a3324"; c.fillRect(x, y, w, h); c.fillStyle = "#fbf6e8"; c.fillRect(x + 8, y + 8, w - 16, h - 16); if (pic.naturalWidth) c.drawImage(pic, x + 20, y + 18, w - 40, h - 36); out[i] = [(x + 1) / s.width, (y + 1) / s.height, (x + w - 1) / s.width, (y + h - 1) / s.height]; }));
  return [s, out];
}

async function drawCamera(d) {
  if (!d) d = await get("camera"); const entering = tab !== "camera"; tab = "camera"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const all = d.pages.length, who = d.secretary, link = who && el("button", { className: "link", onclick: () => { tab = "people"; showPerson(who.id); } }, who.name);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The camera club"),
    el("p", {}, `There’s an album with ${all} pages, and a different thing to photograph for each. Go down there, find one, and press “Take a picture”. `, link ? [link, " runs the club, and will have something to say."] : ""),
    el("div", { className: "row" }, el("button", { className: "action", onclick: () => goDownThere().catch(() => {}) }, "Go and take some"), d.many ? el("button", { className: "action plain", onclick: () => goDownThere("", Object.values(world.places).find(p => p.kind === "hall").id).catch(() => {}) }, "See them in the hall") : ""),
    el("p", { className: "quiet" }, d.many === all ? "That’s every page. There’s talk of an exhibition." : `${d.many ? `You’ve got ${d.many} of the ${all}.` : "You haven’t got any yet. The first few are easy."}${d.many < d.star ? ` There’s a gold star for ${d.star}.` : ""} Some of them only come round once a year.${d.many ? " They’re all hanging up in the village hall, where people have been saying things about them." : ""}`),
    el("div", { className: "snaps" }, d.pages.map(p => p.picture ? el("figure", {}, el("img", { src: p.picture, alt: p.who ? `${p.name}: ${p.who}` : p.name, width: SNAP.w, height: SNAP.h }), el("figcaption", {}, el("b", {}, p.name), p.who ? `. ${p.who}, ` : ", ", `${p.on}, at ${p.at}.`, el("span", { className: "quiet" }, ` “${p.says}”`), d.lives ? el("div", {}, el("button", { className: "link", "aria-label": p.home ? `Take ${p.name} down from your wall` : `Hang ${p.name} up at home`, onclick: async () => { const got = await post("camera", { do: "hang", key: p.key }).catch(() => null); if (got && got.ok && tab === "camera") { await drawCamera(got); const again = content.querySelectorAll(".snaps figure")[d.pages.indexOf(p)]; if (again) again.querySelector("button").focus({ preventScroll: true }); } } }, p.home ? "On your wall. Take it down" : "Hang it up at home")) : "")) : el("figure", { className: "nosnap" }, el("div", { "aria-hidden": "true" }, "?"), el("figcaption", {}, el("b", {}, p.name), ". ", el("span", { className: "quiet" }, p.hint))))));
}
