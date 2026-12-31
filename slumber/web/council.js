/* The parish council: what is being voted on, who thinks what, and what has been built. */
"use strict";

/* Everything the council can put up, drawn with its feet at 0, 0. */
const BUILT = {
  statue(p) { const c = p.c, s = "#a9aba4"; p.shadow(2, 0, 12, 3.5); p.box(-9, -11, 18, 11, "#c9c4b4"); p.box(-7, -14, 14, 3, "#c9c4b4"); p.shape([[-5, -14], [-4, -30], [4, -30], [5, -14]], s); c.fillStyle = s; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.arc(0, -34, 4, 0, 7); c.fill(); c.stroke(); c.lineWidth = 3.4; c.beginPath(); c.moveTo(4, -28); c.lineTo(11, -35); c.stroke(); c.strokeStyle = s; c.lineWidth = 1.8; c.stroke(); c.fillStyle = "#e0ae4d"; c.fillRect(-4, -8, 8, 4); },
  lamps(p) { const c = p.c; p.shadow(2, 0, 4, 1.6); c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -25); c.stroke(); p.box(-1.8, -2.5, 3.6, 2.5, INK); p.shape([[-3, -25], [-4, -33], [4, -33], [3, -25]], "#f3e2a4"); p.shape([[-5, -33], [0, -37], [5, -33]], INK); },
  library(p) { const c = p.c; p.shadow(3, 0, 9, 3); p.box(-7, -29, 14, 29, "#c0392f"); p.shape([[-8, -29], [-6, -33], [6, -33], [8, -29]], "#a83026"); p.box(-4.8, -25, 9.6, 21, "#dfe8e4"); for (let i = 0; i < 3; i++) { for (let k = 0; k < 4; k++) { c.fillStyle = ["#3d6690", "#4d7a45", "#e0ae4d", "#79446b"][(i + k) % 4]; c.fillRect(-4 + k * 2, -23 + i * 7, 1.7, 5); } } },
  swing(p) { const c = p.c; p.shadow(2, 0, 16, 3); c.strokeStyle = "#7a5535"; c.lineWidth = 2.6; c.beginPath(); for (const s of [-1, 1]) { c.moveTo(s * 18, 0); c.lineTo(s * 13, -28); c.lineTo(s * 9, 0); } c.moveTo(-14, -28); c.lineTo(14, -28); c.stroke(); c.strokeStyle = INK; c.lineWidth = .9; c.beginPath(); c.moveTo(-4, -28); c.lineTo(-4, -8); c.moveTo(4, -28); c.lineTo(4, -8); c.stroke(); p.box(-5.5, -8, 11, 2.2, "#c4453a"); },
  duckhouse(p) { const c = p.c; c.fillStyle = "#8aa05a"; c.strokeStyle = "#5f7340"; c.lineWidth = 1; c.beginPath(); c.ellipse(0, 1, 15, 5, 0, 0, 7); c.fill(); c.stroke(); p.box(-8, -11, 16, 11, "#f1ead6"); p.shape([[-11, -11], [0, -20], [11, -11]], p.snow > 1 ? "#f3f6f8" : "#4d7a6a"); c.fillStyle = INK; c.beginPath(); c.arc(0, -4, 3, Math.PI, 0); c.lineTo(3, 0); c.lineTo(-3, 0); c.fill(); p.box(-6.5, -9, 3, 3, "#ffd37a"); p.box(3.5, -9, 3, 3, "#ffd37a"); },
  hives(p) { for (const [x, y] of [[-13, 0], [0, 5], [13, 0]]) { p.shadow(x + 2, y, 7, 2); p.box(x - 5, y - 4, 10, 4, "#f1ead6"); p.box(x - 5, y - 8, 10, 4, "#e7dcbc"); p.box(x - 5, y - 12, 10, 4, "#f1ead6"); p.box(x - 6, y - 14, 12, 2.4, p.snow > 1 ? "#f3f6f8" : "#7f9aa5"); p.c.fillStyle = INK; p.c.fillRect(x - 2, y - 2, 4, 1.4); } },
  gnome(p) { const c = p.c; p.shadow(3, 0, 11, 3); p.box(-7, -4, 6, 4, INK); p.box(1, -4, 6, 4, INK); p.shape([[-9, -4], [-7, -20], [7, -20], [9, -4]], "#3d6690"); p.box(-8, -11, 16, 2.6, "#5a4632"); c.fillStyle = "#f0cfae"; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); c.arc(0, -23, 6, 0, 7); c.fill(); c.stroke(); p.shape([[-6, -23], [6, -23], [3, -14], [0, -10], [-3, -14]], "#fff"); p.shape([[-7, -26], [7, -26], [1, -44]], "#c4453a"); c.fillStyle = INK; c.beginPath(); c.arc(-2.2, -24.4, .8, 0, 7); c.arc(2.2, -24.4, .8, 0, 7); c.fill(); c.fillStyle = "#e29b80"; c.beginPath(); c.arc(0, -22.4, 1.6, 0, 7); c.fill(); },
  well(p) { const c = p.c; p.shadow(2, 1, 12, 3.5); p.box(-9, -9, 18, 9, "#a7a396"); c.fillStyle = "#2d3a40"; c.beginPath(); c.ellipse(0, -9, 8, 2.4, 0, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = .7; c.beginPath(); c.moveTo(-9, -4.5); c.lineTo(9, -4.5); c.moveTo(-4, -9); c.lineTo(-4, -4.5); c.moveTo(3, -4.5); c.lineTo(3, 0); c.stroke(); c.strokeStyle = "#7a5535"; c.lineWidth = 2; c.beginPath(); c.moveTo(-8, -9); c.lineTo(-8, -23); c.moveTo(8, -9); c.lineTo(8, -23); c.stroke(); p.shape([[-13, -21], [0, -31], [13, -21]], p.snow > 1 ? "#f3f6f8" : "#a5533f"); },
};

/* Where each of them goes: round the edge of the green, out of the way of the cricket. */
function builtSpots(key, places) {
  const pond = places.pond.x, far = pond < 27 ? 1 : -1;
  return { statue: [[27, 25.2]], lamps: [[20, 25.4], [34.6, 25.4], [21.2, 33], [33.8, 33]], library: [[27.5 + far * 8, 27.6]], swing: [[27.5 + far * 4.6, 32.2]], duckhouse: [[pond + .5, places.pond.y - 1.4]],
    hives: [[52.1, 37.6]], gnome: [[27.5 + far * 1.3, 32.6]], well: [[27.5 - far * 8.8, 28.8]] }[key].map(([x, y]) => [x * CELL, y * CELL]);
}

function builtAt(x, y) {
  for (const [key, name] of state.built) for (const [a, b] of builtSpots(key, world.places)) if (Math.abs(x - a) < 11 && y < b + 3 && y > b - 34) return name;
  return "";
}

/* What it would look like, by somebody with a pencil. Its feet are at x, y. */
function councilSketch(c, key, x, y, k, remove = false) {
  const p = { c, snow: 0, shadow(x, y, w, h) { c.fillStyle = "#0000001c"; c.beginPath(); c.ellipse(x, y, w, h, 0, 0, 7); c.fill(); }, shape(points, t) { c.fillStyle = t; c.strokeStyle = INK; c.lineWidth = 1; c.beginPath(); for (const [a, b] of points) c.lineTo(a, b); c.closePath(); c.fill(); c.stroke(); }, box(x, y, w, h, t) { p.shape([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], t); } };
  c.save(); c.lineJoin = c.lineCap = "round"; c.translate(x, y); c.scale(k, k); BUILT[key](p); if (remove) { c.strokeStyle = "#b8412f"; c.lineWidth = 3; c.beginPath(); c.moveTo(-19, -38); c.lineTo(19, 1); c.moveTo(19, -38); c.lineTo(-19, 1); c.stroke(); } c.restore();
}
function councilThumb(key, remove = false) { const pic = el("canvas", { width: 144, height: 144, className: "sketched", "aria-hidden": "true" }), c = pic.getContext("2d"); c.fillStyle = "#c9dcae"; c.fillRect(0, 0, 144, 144); councilSketch(c, key, 72, 126, 2.5, remove); return pic; }
/* The hall. Whoever's in favour sits on the left, and whoever isn't sits on the right, or else they've got their hands up. */
function councilHall({ key, remove, sides, up = "", chair = "", chosen: picked = "", score = null }) {
  const titles = sides.length === 3 ? ["In favour", "Wavering", "Against"] : ["For", "Against"], wide = 744 / sides.length, a_row = Math.max(4, Math.floor((wide - 24) / 40)), rows = Math.max(1, ...sides.map(s => Math.ceil(s.length / a_row))), H = 306 + rows * 58, pic = el("canvas", { width: 744, height: H, className: "councilhall", role: "img", "aria-label": up ? `The vote. ${sides[0].length} for, and ${sides[1].length} against.` : `The village hall, with a drawing of what’s been proposed. ${titles.map((t, i) => `${t}: ${sides[i].length}`).join(". ")}.` }), c = pic.getContext("2d"), put = (t, draw, w = 2.500) => { c.fillStyle = t; c.strokeStyle = INK; c.lineWidth = w; c.beginPath(); draw(); c.fill(); if (w) c.stroke(); }, box = (t, x, y, w, h, r = 0) => put(t, () => c.roundRect(x, y, w, h, r)), spots = [];
  c.lineCap = c.lineJoin = "round"; c.fillStyle = "#e2d6b8"; c.fillRect(0, 0, 744, H); c.fillStyle = "#a9794c"; c.fillRect(0, 158, 744, 56); c.strokeStyle = "#8a5f38"; c.lineWidth = 2; for (let x = 0; x < 744; x += 31) { c.beginPath(); c.moveTo(x, 158); c.lineTo(x, 214); c.stroke(); } box("#8a5f38", -5, 152, 754, 9); c.fillStyle = "#c9a878"; c.fillRect(0, 214, 744, H - 214); c.strokeStyle = "#b8935f"; for (let y = 240; y < H; y += 34) { c.beginPath(); c.moveTo(0, y); c.lineTo(744, y); c.stroke(); }
  // two windows, some bunting left over from something, and the drawing on its easel
  const night = darkness() > .4; for (const x of [58, 580]) { box("#8a5f38", x, 34, 106, 96, 3); box(night ? "#26314a" : "#a9cfdc", x + 8, 42, 90, 80); c.beginPath(); c.moveTo(x + 53, 42); c.lineTo(x + 53, 122); c.moveTo(x + 8, 82); c.lineTo(x + 98, 82); c.stroke(); } c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(0, 8); c.quadraticCurveTo(372, 34, 744, 8); c.stroke(); for (let i = 0; i < 16; i++) { const x = 24 + i * 46, y = 8 + 13 * (1 - ((x - 372) / 372) ** 2); put(["#b8412f", "#e0ae4d", "#3d6690", "#4c7a4a"][i % 4], () => { c.moveTo(x - 9, y); c.lineTo(x + 9, y); c.lineTo(x, y + 18); c.closePath(); }, 1.6); }
  c.strokeStyle = INK; for (const [t, w] of [[INK, 11], ["#8a6a45", 6]]) { c.strokeStyle = t; c.lineWidth = w; c.beginPath(); c.moveTo(322, 44); c.lineTo(300, 236); c.moveTo(422, 44); c.lineTo(444, 236); c.stroke(); } box("#fbf8ef", 288, 40, 168, 164, 2); c.fillStyle = "#dfead0"; c.fillRect(296, 158, 152, 38); councilSketch(c, key, 372, 186, 3.1, remove); box("#8a6a45", 282, 204, 180, 9, 2);
  const was = state.you; state.you = null; try {
    const one = (p, x, y, k) => { const f = figures.get(p.id); if (!f) return; if (up && p.id !== chair) for (const [t, w] of [[INK, 11], [world.coats?.[f.coat] || "#5f8fa3", 6.500]]) { c.strokeStyle = t; c.lineWidth = w; c.beginPath(); c.moveTo(x + 7, y + 14); c.lineTo(x + 17, y - 26); c.stroke(); } if (up && p.id !== chair) put(f.skin || "#e8bd95", () => c.arc(x + 18, y - 31, 5.500, 0, 7), 2); bustOf(c, { ...f, id: p.id }, x, y, k); };
    if (chair) one({ id: chair }, 484, 172, 5.6);
    for (let r = 0; r < rows; r++) sides.forEach((folk, s) => { const line = folk.slice(r * a_row, (r + 1) * a_row), mid = wide * (s + .5), y = 282 + r * 58; line.forEach((p, i) => { const x = mid + (i - (line.length - 1) / 2) * 40; one(p, x, y, 4.4); spots.push([p, x, y]); }); });
    c.textAlign = "center"; c.font = "21px Fell, Georgia, serif"; sides.forEach((folk, s) => { const x = wide * (s + .5), t = score ? `${titles[s]}: ${score[s]}` : titles[s], w = c.measureText(t).width + 26; put(["#4d7a45", ...(sides.length === 3 ? ["#5b7480"] : []), "#8f3d33"][s], () => c.roundRect(x - w / 2, 218, w, 28, 4), 2); c.fillStyle = "#fff"; c.fillText(t, x, 239); });
    const mark = spots.find(([p]) => p.id === picked); if (mark) { const [p, x, y] = mark; c.font = "19px Alegreya, Georgia, serif"; const w = c.measureText(p.first).width + 18, left = Math.max(4, Math.min(740 - w, x - w / 2)); box("#e0ae4d", left, y + 7, w, 22, 4); c.fillStyle = INK; c.fillText(p.first, left + w / 2, y + 24); }
  } finally { state.you = was; }
  return { pic, at: (e) => { const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) * 744 / r.width, y = (e.clientY - r.top) * 744 / r.width; return spots.map(([p, a, b]) => [p, Math.hypot(a - x, (b + 8 - y) * .7)]).filter(s => s[1] < 26).sort((a, b) => a[1] - b[1])[0]?.[0]; } };
}

let leaningOn = "";                               // whoever you were talking to last
async function drawCouncil(said) {
  const d = await get("council"), m = d.motion, cap = (t) => t[0].toUpperCase() + t.slice(1); if (tab !== "council") content.scrollTop = 0; tab = "council"; chosen = null;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const send = async (body) => { const r = await post("council", body).catch(() => ({ said: "Nobody seems to be in." })); drawCouncil(r.said).catch(() => {}); };
  const answer = said ? el("p", { className: "answer", role: "status" }, said) : null, when = d.away === 0 ? "this evening" : d.away === 1 ? "tomorrow evening" : `in ${d.away} days`;
  let middle;
  if (m) {
    const by = (side) => m.voters.filter(v => v.side === side), seat = el("div", { className: `bending${d.spoken ? " done" : ""}`, role: "group", "aria-label": "Who you’re talking to" }), side = el("select", { "aria-label": "Which side you are on" }), seats = new Map();
    side.append(el("option", { value: "1" }, "I’m in favour of it"), ...(m.mine ? [] : [el("option", { value: "-1" }, "I’m against it")]));
    let v = m.voters.find(one => one.id === leaningOn) || by("wavering").find(one => !one.asked) || m.voters.find(one => !one.asked) || m.voters[0];
    /* Whoever's been picked out: what they think, and whether they'll be there. The box stays the same size, or everything under it would jump about. */
    const hold = el("div"), order = ["for", "wavering", "against"].map(by), show = () => { const { pic, at } = councilHall({ key: m.key, remove: m.remove, sides: order, chosen: v ? v.id : "" }); pic.onclick = (e) => { const p = at(e); if (p) { sit(p); show(); seat.scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" }); } }; pic.onpointermove = (e) => { const p = at(e); pic.style.cursor = p ? "pointer" : ""; pic.title = p ? p.name : ""; }; hold.replaceChildren(pic); };
    const sit = (to) => {
      v = to; leaningOn = v.id; for (const [id, b] of seats) b.setAttribute("aria-pressed", String(id === v.id));
      const leans = v.side === "wavering" ? `Wavering, but leaning ${v.leans > 0 ? "towards it" : "against it"}.` : v.side === "for" ? "In favour." : "Against it.";
      seat.replaceChildren(el("div", { className: "bent" }, smallFace(v), el("div", {}, el("p", {}, link(v), ` is ${v.traits.join(" and ")}.`), el("p", {}, el("b", {}, leans), ` ${v.first} ${v.why}.`), el("p", { className: "quiet" }, ["Might not bother to come.", "Will probably come.", "Will certainly be there."][v.comes]))),
        d.spoken || v.asked ? el("p", {}, v.asked ? `You’ve had a word with ${v.first} about this already.` : "You’ve had your word for today. Try somebody else tomorrow.") : el("div", {}, el("div", { className: "word" }, side), el("div", { className: "row chores" }, m.arguments.map(a => el("button", { className: "action plain", onclick: () => send({ do: "speak", id: v.id, argument: a.key, side: Number(side.value) }) }, a.text)))));
    };
    const bench = (key, title) => by(key).length ? el("div", { className: `bench-of ${key}` }, el("b", {}, title), el("div", {}, by(key).map(one => { const b = el("button", { className: "faceof", onclick: () => { sit(one); show(); seat.scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" }); } }, smallFace(one), el("span", {}, one.first), one.asked ? el("small", {}, "asked") : null); seats.set(one.id, b); return b; }))) : null;
    const hall = [bench("wavering", "Wavering"), bench("for", "In favour"), bench("against", "Against")]; if (v) sit(v); show();
    middle = [hold, el("h3", {}, "The motion"), el("p", { className: "motion" }, `${cap(m.text)}.`), el("p", { className: "quiet" }, "Proposed by ", m.mine ? "you" : m.by ? link(m.by) : "somebody who has left", "."),
      el("div", { className: "tally" }, ["for", "wavering", "against"].map(key => { const n = by(key).length; return n ? el("div", { className: key, style: `flex-grow:${n}` }, el("b", {}, String(n)), ` ${key}`) : null; })),
      el("p", {}, el("b", {}, m.outlook.way), ` ${m.outlook.coming === 1 ? "One person ought" : `About ${NUMBERED[m.outlook.coming] || m.outlook.coming} people ought`} to turn up, and only those who do can vote. The surer they are, the more likely they are to come.`),
      m.said.length ? [el("h3", {}, "What people are saying"), m.said.map(s => el("div", { className: `bench-of saying ${s.way > 0 ? "for" : "against"}` }, smallFace(s), el("p", {}, `“${s.text}” `, link(s))))] : null,
      el("h3", {}, "Have a word with somebody"), v ? [el("p", { className: "quiet" }, "One a day, and once each. What works depends on who they are."), said ? answer : null, seat, el("p", { className: "gap" }, "Or choose somebody else:"), hall] : el("p", {}, "There’s nobody to talk to.")];
  } else {
    const what = el("select", { "aria-label": "What to propose" }, d.options.map(o => el("option", { value: o.key }, cap(o.text.replace("of somebody", "of..."))))), whom = el("select", { "aria-label": "Whose statue" }, d.people.map(p => el("option", { value: p.id }, p.name)));
    const row = el("div", {}, "The statue should be of ", whom), sketch = el("div", { className: "sketching" }), look = () => { const o = d.options.find(o => o.key === what.value); if (o) sketch.replaceChildren(councilThumb(o.key, o.remove)); row.hidden = what.value !== "statue" || d.options.find(o => o.key === "statue").remove; }; what.onchange = look; look();
    const last = d.minutes.find(n => n.hands), vote = last ? councilHall({ key: last.key, remove: last.remove, sides: [last.hands.ayes, last.hands.noes].map(ids => ids.map(id => ({ id }))), up: "yes", chair: last.hands.chair, score: [last.ayes, last.noes] }).pic : null;
    middle = [vote ? [vote, el("p", { className: "quiet" }, `The last vote, on ${last.on}: ${last.text}. ${last.verdict}.`)] : null, answer, el("h3", {}, "There is nothing to discuss"), d.options.length ? [el("p", {}, "So you may put down a motion yourself. If you don't, somebody else will, about ten days before the meeting."),
      el("div", { className: "word" }, what, row), sketch, el("button", { className: "action", onclick: () => send({ do: "propose", key: what.value, subject: row.hidden ? "" : whom.value }) }, "Put it down")] : el("p", {}, "Everything is either built or being built.")];
  }
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The parish council"), el("p", {}, `It next meets on ${d.meets}, ${when}, at seven in the village hall.`), middle,
    d.works.length ? [el("h3", {}, "Under way"), d.works.map(w => el("div", { className: "sketchline" }, councilThumb(w.key, w.remove), el("p", {}, `${cap(w.text)}: to be ${w.remove ? "taken away" : "finished"} in ${w.days} day${w.days === 1 ? "" : "s"}, weather permitting.`)))] : null,
    d.built.length ? [el("h3", {}, "What it has done so far"), d.built.map(b => el("div", { className: "sketchline" }, councilThumb(b.key), el("p", {}, el("b", {}, cap(b.text)), `, proposed by ${b.by}. `, el("small", {}, b.on))))] : null,
    d.minutes.length ? [el("h3", {}, "Minutes"), d.minutes.map(n => el("div", { className: "line" }, el("time", {}, n.on), `Motion, from ${n.by}: ${n.text}. ${n.verdict}.`, n.remarks.map(r => [" ", link({ id: r.who, name: r.name }), ` said, \u201c${r.text}\u201d`]), ` ${n.other}`))] : null);
}
