/* Yesterday, from above: the whole village on one map, and you can run it backwards. Where everybody was comes from slumber/fromabove.py. */
"use strict";

const ABOVE = { k: 20, hold: null, follow: "", at: 0 };       // k is how many pixels there are to a square

/* Where somebody was at a certain minute: { x, y, place } if they were somewhere, or { x, y } if they were on the way to it. */
function whereAbove(d, p, at) {
  const stops = p.stops; let n = 0; while (n < stops.length - 1 && stops[n + 1][1] <= at) n++;
  const [place, , until] = stops[n], next = stops[n + 1];
  if (at <= until || !next) return { place };
  const way = d.ways[`${place}>${next[0]}`], lengths = way.slice(1).map((b, i) => Math.hypot(b[0] - way[i][0], b[1] - way[i][1])), all = lengths.reduce((a, b) => a + b, 0);
  let left = all * Math.min(1, (at - until) / Math.max(1, next[1] - until)), i = 0; while (i < lengths.length - 1 && left > lengths[i]) left -= lengths[i++];
  const f = lengths[i] ? Math.min(1, left / lengths[i]) : 0, a = way[i], b = way[i + 1] || a; return { x: a[0] + (b[0] - a[0]) * f + .5, y: a[1] + (b[1] - a[1]) * f + .5, from: place, to: next[0], done: way.slice(0, i + 1) };
}
/* The middle of a place, for a crowd to stand round. */
function middleAbove(key) { const p = world.places[key]; return p.outdoors ? [p.x + .5, p.y + .5] : [p.x + p.w / 2, p.y + p.h / 2]; }

function paintAbove(pic, d, at, follow) {
  const big = pic.clientWidth && pic.clientWidth < 700 ? 1.85 : 1, c = pic.getContext("2d"), k = ABOVE.k, size = painter.w * k, high = painter.h * k, crowds = new Map(), spots = new Map(); let mine = null;
  c.clearRect(0, 0, size, high); c.imageSmoothingQuality = "high"; c.drawImage(painter.sheet, 0, 0, size, high);
  const dark = Math.max(0, Math.min(1, at < 720 ? (state.rise + 25 - at) / 50 : (at - state.down + 25) / 50)); if (dark) { c.fillStyle = `rgba(16,24,58,${(dark * .55).toFixed(3)})`; c.fillRect(0, 0, size, high); }
  const them = d.people.find(p => p.id === follow);
  if (them) {                                                                    // the way that they'd come by then
    c.strokeStyle = "#fff6d8"; c.lineWidth = 5 * big; c.lineCap = c.lineJoin = "round"; c.setLineDash([2, 10 * big]); const draw = (way) => { if (way.length < 2) return; c.beginPath(); way.forEach(([x, y], i) => c[i ? "lineTo" : "moveTo"]((x + .5) * k, (y + .5) * k)); c.stroke(); };
    them.stops.forEach((s, i) => { const next = them.stops[i + 1]; if (next && next[1] <= at) draw(d.ways[`${s[0]}>${next[0]}`]); }); const now = whereAbove(d, them, at); if (now.done) draw([...now.done, [now.x - .5, now.y - .5]]); c.setLineDash([]);
  }
  for (const p of d.people) { const w = whereAbove(d, p, at); if (w.place) crowds.set(w.place, [...(crowds.get(w.place) || []), p.id]); else spots.set(p.id, [w.x * k, w.y * k]); }
  for (const [place, who] of crowds) { const [x, y] = middleAbove(place); who.forEach((id, i) => { const far = who.length === 1 ? 0 : 11.8 * big * Math.sqrt(i + .6), turn = i * 2.4; spots.set(id, [x * k + Math.cos(turn) * far, y * k + Math.sin(turn) * far * .8]); }); }
  for (const p of d.people) {
    const [x, y] = spots.get(p.id), indoors = [...crowds].some(([place, who]) => place === p.home && who.includes(p.id)); if (p.id === follow) { mine = [x, y]; continue; }
    c.globalAlpha = indoors ? .5 : 1; c.fillStyle = (figures.get(p.id) && COAT_DOTS[figures.get(p.id).coat]) || "#8a8f98"; c.strokeStyle = INK; c.lineWidth = 2.5 * big; c.beginPath(); c.arc(x, y, 9.5 * big, 0, 7); c.fill(); c.stroke();
  }
  c.globalAlpha = 1;
  if (mine) {
    const [x, y] = mine, face = smallFace({ id: follow }), r = 34 * big, cy = Math.max(r + 6, Math.min(high - r - 6, y - r * 1.55)), cx = Math.max(r + 6, Math.min(size - r - 6, x));
    c.fillStyle = "#fff6d8"; c.beginPath(); c.moveTo(cx - 11, cy + r - 6); c.lineTo(x, y); c.lineTo(cx + 11, cy + r - 6); c.fill(); c.beginPath(); c.arc(cx, cy, r + 5, 0, 7); c.fill(); c.save(); c.beginPath(); c.arc(cx, cy, r, 0, 7); c.clip(); c.drawImage(face, cx - r, cy - r, r * 2, r * 2); c.restore();
    c.fillStyle = "#e0ae4d"; c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 9 * big, 0, 7); c.fill(); c.stroke();
  }
  return { spots, crowds };
}
const COAT_DOTS = { red: "#c0432f", green: "#4c8a4a", blue: "#3f6ea6", mustard: "#d0a02c", plum: "#7d4470", grey: "#8a8f98" };
const clockAbove = (at) => { const h = Math.floor(at / 60) % 24, m = String(Math.floor(at) % 60).padStart(2, "0"); return `${h % 12 || 12}.${m}${h < 12 ? "am" : "pm"}`; };

async function drawAbove() {
  const d = await get("above"), entering = tab !== "above"; tab = "above"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Yesterday, from above")]; cancelAnimationFrame(ABOVE.hold); ABOVE.hold = null;
  if (!d.people.length) return fill(head, el("p", {}, "There hasn’t been a yesterday yet. Come back tomorrow, and there will have been."));
  if (ABOVE.day !== d.day) { ABOVE.day = d.day; ABOVE.at = 8 * 60; ABOVE.follow = ""; } if (!d.people.some(p => p.id === ABOVE.follow)) ABOVE.follow = "";
  const pic = el("canvas", { width: painter.w * ABOVE.k, height: painter.h * ABOVE.k, className: "abovepic", role: "img" }), time = el("b", { className: "aboveclock" }), says = el("p", { className: "abovesays" });
  const slide = el("input", { type: "range", min: d.start, max: 1439, step: 1, "aria-label": "What time it was", oninput: () => { stop(); at(Number(slide.value)); } });
  const who = el("select", { "aria-label": "Who to follow", onchange: () => { ABOVE.follow = who.value; paint(); } }, el("option", { value: "" }, "Everybody"), [...d.people].sort((a, b) => a.name.localeCompare(b.name)).map(p => el("option", { value: p.id }, p.name)));
  const play = el("button", { className: "action", onclick: () => ABOVE.hold ? stop() : start() }), first = (id) => d.people.find(p => p.id === id).first, and = (l) => l.length < 2 ? l.join("") : `${l.slice(0, -1).join(", ")} and ${l[l.length - 1]}`;
  let seen = null;
  const paint = () => {
    who.value = ABOVE.follow; slide.value = ABOVE.at; slide.setAttribute("aria-valuetext", clockAbove(ABOVE.at)); time.textContent = clockAbove(ABOVE.at); play.textContent = ABOVE.hold ? "Stop" : ABOVE.at >= 1439 ? "Watch it again" : "Let it run";
    seen = paintAbove(pic, d, ABOVE.at, ABOVE.follow); const p = d.people.find(q => q.id === ABOVE.follow), out = d.people.filter(q => { const w = whereAbove(d, q, ABOVE.at); return w.place !== q.home; }).length;
    const line = (() => {
      if (!p) return out ? `${out} ${out === 1 ? "person was" : "people were"} out and about, and ${d.people.length - out} ${d.people.length - out === 1 ? "was" : "were"} at home.` : "Everybody was at home.";
      const w = whereAbove(d, p, ABOVE.at), name = (key) => key === p.home ? "at home" : d.where[key]; if (!w.place) return `${p.first} had been ${name(w.from)}, and ${w.to === p.home ? "was on the way home" : `would soon be ${name(w.to)}`}.`;
      const others = seen.crowds.get(w.place).filter(id => id !== p.id).map(first); return `${p.first} was ${name(w.place)}${others.length ? `, with ${others.length > 4 ? `${and(others.slice(0, 3)).replace(" and ", ", ")} and ${others.length - 3} others` : and(others)}` : w.place === p.home ? "" : ", with nobody else"}.`;
    })();
    says.textContent = line; pic.setAttribute("aria-label", `The village from above, at ${clockAbove(ABOVE.at)}. ${line}`);
  };
  const at = (n) => { ABOVE.at = Math.max(d.start, Math.min(1439, Math.round(n))); paint(); }, stop = () => { if (!ABOVE.hold) return; cancelAnimationFrame(ABOVE.hold); ABOVE.hold = null; paint(); };
  const start = () => {
    if (ABOVE.at >= 1439) ABOVE.at = d.start; const began = performance.now(), from = ABOVE.at;
    const step = (now) => { if (!pic.isConnected) { ABOVE.hold = null; return; } const n = from + (now - began) / 1000 * 18; ABOVE.hold = requestAnimationFrame(step); if (n >= 1439) { at(1439); stop(); } else at(n); }; ABOVE.hold = requestAnimationFrame(step); paint();
  };
  pic.onclick = (e) => {                                                             // whoever is nearest
    const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) * pic.width / r.width, y = (e.clientY - r.top) * pic.height / r.height; let best = null;
    for (const [id, [a, b]] of seen.spots) { const far = Math.hypot(a - x, b - y); if (far < 70 && (!best || far < best[0])) best = [far, id]; } ABOVE.follow = best && best[1] !== ABOVE.follow ? best[1] : ""; paint();
  };
  const goTo = (when, id) => { stop(); ABOVE.follow = id || ""; at(when); box.scrollIntoView({ block: "nearest" }); };
  const nudge = (by, label, text) => el("button", { className: "action plain", "aria-label": label, onclick: () => { stop(); at(ABOVE.at + by); } }, text), whole = el("button", { className: "action plain" }, "Bigger");
  const box = el("div", { className: "above" }, pic, el("div", { className: "abovebar" }, time, slide), says, el("div", { className: "row" }, play, nudge(-15, "A quarter of an hour earlier", "−15 min"), nudge(15, "A quarter of an hour later", "+15 min"), whole), el("label", { className: "abovewho" }, el("span", {}, "Follow"), who));
  const place = el("div", {}, box);
  whole.onclick = () => {
    if (document.querySelector("#reader")) return; const shut = () => { place.append(box); whole.hidden = false; reader.remove(); paint(); document.removeEventListener("keydown", key); whole.focus({ preventScroll: true }); }, key = (e) => { if (e.key === "Escape" && !document.querySelector(".chooser")) shut(); };
    const back = el("button", { className: "action", onclick: shut }, "Put it back"), reader = el("div", { id: "reader", className: "bigabove", role: "dialog", "aria-modal": "true", "aria-label": "Yesterday, from above" }, el("div", { className: "row tools" }, back)); whole.hidden = true; reader.append(box); document.body.append(reader); paint(); document.addEventListener("keydown", key); back.focus();
  };
  fill(head, el("p", { className: "quiet" }, `This was ${d.day}. Every dot is somebody, in the colour of their coat. Slide it along to see where they went, or click on one to follow them.`), place,
    d.events.length ? [el("h3", { className: "gap" }, "What happened"), d.events.map(e => el("div", { className: "line aboveline" }, el("time", {}, e.clock), el("span", {}, e.text), el("button", { className: "link", "aria-label": `Show me ${e.clock}`, onclick: () => goTo(e.at, e.who) }, "Show me")))] : null,
    d.things.length ? [el("h3", { className: "gap" }, "What nobody noticed"), d.things.map(t => el("div", { className: "line aboveline" }, el("span", {}, t.text), el("button", { className: "link", "aria-label": `Show me: ${t.text}`, onclick: () => goTo(t.at, t.who) }, "Show me")))] : null);
  paint();
}
