/* The parts of somebody's own page: where they've been, what you can do about them, what they remember, and what's been said in the news. */
"use strict";

/* A ribbon for the last day and night, with a colour for each sort of place. */
const PLACETINT = { own: "#3b4a78", home: "#a97fb0", pub: "#b8762e", church: "#b9b4a4", shop: "#4d8a5a", bakery: "#e0b36a", school: "#3d6690", hall: "#b8412f", surgery: "#9fc6bd", farm: "#9d5644", green: "#8fb36a", pond: "#6fa3b8", field: "#c9ab72", allotments: "#6f8f3f", wood: "#3f6b3e", bridge: "#8d6f50", churchyard: "#77817a" };
const howLong = (m) => m < 50 ? `${Math.max(5, Math.round(m / 5) * 5)} minutes` : m < 75 ? "an hour" : m < 105 ? "an hour and a half" : `${NUMBERED[Math.round(m / 60)] || Math.round(m / 60)} hours`;
function lastDay(p) {
  if (!p.ribbon || p.ribbon.length < 2) return null; const pic = el("canvas", { width: 1488, height: 208, className: "dayribbon", role: "img", "aria-label": `Where ${p.first} has been since this time yesterday. ${p.ribbon.map(r => `${cap1(r.name)} from ${r.at}`).join(", ")}.` }), c = pic.getContext("2d"), W = 736, at = (m) => 4 + m / 1440 * W; c.scale(2, 2); c.lineJoin = c.lineCap = "round";
  // The sky goes along the top: the sun when it's up, and the moon when it isn't.
  const sky = c.createLinearGradient(4, 0, 4 + W, 0), dark = (m) => { const h = (p.now + m) / 60 % 24; return h < 5.5 || h > 21.5 ? 1 : h < 7.5 ? 1 - (h - 5.5) / 2 : h > 19 ? (h - 19) / 2.5 : 0; }; for (let i = 0; i <= 24; i++) { const k = dark(i * 60), mix = (a, b) => Math.round(a + (b - a) * k); sky.addColorStop(i / 24, `rgb(${mix(169, 38)},${mix(211, 50)},${mix(226, 92)})`); } c.fillStyle = sky; c.beginPath(); c.roundRect(4, 2, W, 30, 8); c.fill();
  for (let m = 0; m < 1440; m += 10) { const t = (p.now + m) % 1440; if (t < 10) { c.fillStyle = "#f4e3a0"; c.beginPath(); c.arc(at(m), 17, 9, 0, 7); c.fill(); c.fillStyle = "#26325c"; c.beginPath(); c.arc(at(m) + 5, 14, 8, 0, 7); c.fill(); } else if (t >= 720 && t < 730) { c.fillStyle = "#f5c84a"; c.beginPath(); c.arc(at(m), 17, 9, 0, 7); c.fill(); } }
  c.fillStyle = "#f3ead2"; c.fillRect(4, 32, W, 44); for (const r of p.ribbon) { c.fillStyle = PLACETINT[r.kind] || "#8a8f92"; c.fillRect(at(r.since), 32, Math.max(1.5, r.long / 1440 * W), 44); } c.strokeStyle = "#f3ead2"; c.lineWidth = 1.5; for (const r of p.ribbon.slice(1)) { c.beginPath(); c.moveTo(at(r.since), 32); c.lineTo(at(r.since), 76); c.stroke(); }
  c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.roundRect(4, 2, W, 74, 8); c.stroke(); c.fillStyle = "#cfdcd2"; c.font = "19px Alegreya, Georgia, serif"; c.textBaseline = "alphabetic"; for (let m = 0; m < 1440; m++) { const t = (p.now + m) % 1440; if (t % 180) continue; const x = at(m), h = t / 60; if (x < 24 || x > W - 24) continue; c.textAlign = "center"; c.fillText(h === 0 ? "midnight" : h === 12 ? "noon" : `${h % 12}${h < 12 ? "am" : "pm"}`, x, 99); c.fillRect(x - 1, 77, 2, 5); }
  const sums = new Map(); for (const r of p.ribbon) { const s = sums.get(r.place) || { ...r, long: 0, most: 0 }; s.long += r.long; s.most = Math.max(s.most, r.long); sums.set(r.place, s); } const list = [...sums.values()].sort((a, b) => b.long - a.long), rest = list.slice(6);
  return [el("h3", { className: "gap" }, "The last day and night"), pic, el("ul", { className: "daykey" }, list.slice(0, 6).map(r => { const spot = el("i"); spot.style.background = PLACETINT[r.kind] || "#8a8f92"; return el("li", {}, spot, el("span", {}, cap1(r.name), el("span", { className: "quiet" }, `, ${howLong(r.long)}${r.kind === "green" && r.most > 180 ? ". It’s where the bus goes from" : ""}`))); }), rest.length ? el("li", {}, el("i"), el("span", {}, rest.length === 1 ? "And one other place" : `And ${NUMBERED[rest.length] || rest.length} other places`, el("span", { className: "quiet" }, `, ${howLong(rest.reduce((a, r) => a + r.long, 0))}`))) : null)];
}
/* Everything that you could do next, with a picture on each. */
function thingsToDo(p) {
  const them = !p.you && !p.visiting && p.title !== "stranger", name = p.first || p.name.split(" ")[0], away = /seaside|somewhere in town/.test(p.place), tile = (show, key, words, open) => show ? el("button", { className: "hometile", onclick: () => Promise.resolve(open()).catch(() => {}) }, EMBLEMS.draw(key), el("span", {}, words)) : null;
  const back = () => { chosen = followed = null; backWay = () => showPerson(p.id); };                 // so that Back comes back here
  const all = [
    tile(/stars|get dark/.test(p.activity), "stars", "Lie down as well", () => { chosen = null; return drawStars(); }),
    tile(p.you, "you", "Your life here", () => drawYou()),
    tile(p.house && p.alive && !p.visiting, "dollshouse", "Look inside their house", () => { houseBack = [`Back to ${name}`, () => showPerson(p.id)]; return drawHouse(p.house); }),
    tile(p.alive && !p.you && p.age >= 5, "letters", `Write to ${name}`, () => { back(); return writeTo(p.id); }),
    tile(state.cottage && p.alive && !p.you && p.age >= 18 && !p.visiting, "company", "Ask them to tea", () => askToTea(p.id)),
    tile(p.bonds.some(b => b.kind === "feud") && !p.you, "gobetween", "Carry a message for them", () => { back(); return drawGobetween(); }),
    tile(p.alive && !p.visiting, "above", "See where they went yesterday", () => theirYesterday(p.id)),
    tile(them && p.age >= 4 && p.alive, "comic", "Yesterday, as a comic", () => { back(); return drawComic(p.id); }),
    tile(them, "lives", "The story of their life", () => drawLives(p.id)),
    tile(p.tree, "register", "Their family tree", () => { registerAt.view = "trees"; registerAt.who = p.id; back(); return drawRegister(); }),
    tile(p.diarist, "diaries", "Read their diary", () => { back(); return drawDiaries(p.id); }),
    tile(p.alive && !p.visiting && p.title !== "stranger" && !away, "poster", p.you ? "Send somebody a postcard" : `A postcard from ${name}`, () => drawTheirCard(p)),
    tile(p.dress, "neighbour", p.you ? "Change what you’re wearing" : `Change what ${name} looks like`, () => drawDress(p)),
  ].filter(Boolean);
  return all.length ? el("div", { className: "hometiles" }, all) : null;
}
/* What they haven't forgotten, and whose fault it was. */
const memoriesOf = (p) => p.memories.length ? [el("h3", {}, "Hasn’t forgotten"), p.memories.map(m => el("div", { className: "line withface" }, el("div", { className: "whoin recalled" }, smallFace(m), moodMark(m.good)), el("div", {}, el("time", {}, `${m.good ? "Fondly" : "Darkly"}, ${m.when}`), cap1(m.text), ".")))] : null;
function moodMark(good) {
  const pic = el("canvas", { width: 44, height: 44, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.strokeStyle = INK; c.lineWidth = 1.8; c.beginPath();
  if (good) { c.fillStyle = "#d9564a"; c.moveTo(11, 19); c.bezierCurveTo(-3, 9, 5, 0, 11, 7); c.bezierCurveTo(17, 0, 25, 9, 11, 19); c.fill(); c.stroke(); }
  else { c.fillStyle = "#77818c"; c.arc(7, 11, 4.5, 1.6, 4.7); c.arc(11, 8, 5, 3.5, 6); c.arc(16, 11, 4.5, 4.8, 1.5); c.closePath(); c.fill(); c.stroke(); c.strokeStyle = "#8fc0dc"; for (const x of [7, 12, 16]) { c.beginPath(); c.moveTo(x, 17); c.lineTo(x - 1.5, 21); c.stroke(); } } return pic;
}
/* The news that they've been in. There's only a little of it, unless you ask. */
let latelyOpen = "";
function latelyOf(p) {
  if (!p.diary.length) return null; const all = latelyOpen === p.id, box = el("section", { className: "latelynews" }, el("h3", {}, "Lately"), (all ? p.diary : p.diary.slice(0, 4)).map(d => el("div", { className: "line" }, el("time", {}, d.when), d.text)));
  if (p.diary.length > 4) box.append(el("button", { className: "link gap", onclick: () => { latelyOpen = all ? "" : p.id; const now = latelyOf(p); box.replaceWith(now); now.lastChild.focus({ preventScroll: true }); } }, all ? "That’s enough" : `${p.diary.length - 4} more`)); return box;
}
