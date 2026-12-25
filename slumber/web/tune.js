/* The tune that nobody can get rid of. Who gave it to whom, and what went wrong with it on the way, are in slumber/tune.py. */
"use strict";

const HUM = [261.63, 293.66, 329.63, 349.23, 392, 440, 493.88, 523.25];          // eight notes, from C to C
/* Somebody's version. The notes that are different from the one it is being held up against are in red. */
function humLine(p, against, playing = -1, wide = 176) {
  const pic = el("canvas", { width: wide * 2, height: 88, className: "hum", "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.fillStyle = "#f7efd9"; c.beginPath(); c.roundRect(0, 0, wide, 44, 3); c.fill();
  c.strokeStyle = "#33241a55"; c.lineWidth = .8; for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(5, 9 + i * 6); c.lineTo(wide - 5, 9 + i * 6); c.stroke(); }
  p.notes.forEach((n, i) => { const x = 18 + i * (wide - 34) / 7, y = 39 - n * 3, odd = against && against.notes[i] !== n; c.fillStyle = c.strokeStyle = i === playing ? "#2f7d5b" : odd ? "#c0341f" : "#33241a"; c.lineWidth = 1.3; if (n === 0) { c.beginPath(); c.moveTo(x - 7, y); c.lineTo(x + 7, y); c.stroke(); } c.beginPath(); c.ellipse(x, y, 4, 3, -.3, 0, 7); c.fill(); c.beginPath(); const up = n < 4 ? 1 : -1; c.moveTo(x + up * 3.6, y); c.lineTo(x + up * 3.6, y - up * 15); c.stroke(); });
  return pic;
}
/* The words, in the same way. */
const humWords = (p, against) => p.words.map((w, i) => [i ? " " : "", against && against.words[i] !== w ? el("em", { className: "misheard" }, w) : w]);
const humApart = (a, b) => a.notes.filter((n, i) => n !== b.notes[i]).length + a.words.filter((w, i) => w !== b.words[i]).length;
function humAloud(p) { if (!sound.on || !sound.audio) return false; const long = [.3, .3, .3, .3, .3, .3, .3, .75]; let at = 0; p.notes.forEach((n, i) => { sound.tone(HUM[n], at, long[i] * 1.05, .13, HUM[n], "triangle"); sound.tone(HUM[n] / 2, at, long[i], .04); at += long[i]; }); return true; }

/* On the big map, a note goes up from whoever has got it. */
function humming(time) {
  if (!state.humming || !state.humming.length || state.speed > 12) return; const has = new Set(state.humming);
  pen.save(); pen.lineWidth = 1.2; for (const f of figures.values()) if (!f.inside && has.has(f.id)) {
    const part = calm ? .4 : (time / 2600 + f.seed * 7) % 1, x = f.x + 6 + Math.sin(part * 7) * 3, y = f.y - 20 - part * 17; pen.globalAlpha = Math.min(1, (1 - part) * 2.2); pen.fillStyle = "#fffdf5"; pen.strokeStyle = INK;
    pen.beginPath(); pen.ellipse(x, y, 2.6, 2, -.3, 0, 7); pen.fill(); pen.stroke(); pen.beginPath(); pen.moveTo(x + 2.4, y - .4); pen.lineTo(x + 2.4, y - 8.5); pen.quadraticCurveTo(x + 3, y - 6.5, x + 6, y - 5.4); pen.stroke();
  } pen.restore();
}

/* The whole of it, as a family tree, once you know where it began. */
function humTree(d) {
  const by = new Map(d.people.map(p => [p.id, p])), kids = new Map(d.tree.map(t => [t.id, []])), root = d.tree.find(t => !t.source); for (const t of d.tree) if (t.source) kids.get(t.source).push(t);
  const branch = (t) => el("li", {}, link(by.get(t.id)), " ", t.source ? (() => { const p = by.get(t.id), from = by.get(t.source), n = p.words.findIndex((w, i) => w !== from.words[i]); return el("i", {}, n >= 0 ? `sang \u201c${p.words[n].replace(/,$/, "")}\u201d` : humApart(p, from) ? "got a note wrong" : "got it exactly right"); })() : el("i", {}, "started it"), kids.get(t.id).length ? el("ul", {}, kids.get(t.id).map(branch)) : null);
  return el("ul", { className: "humtree" }, branch(root));
}

let holding = { key: "", id: "" };                         // whose version the others are being held up against
async function drawTune(said = "") {
  const d = await get("tune"), entering = tab !== "tune"; tab = "tune"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The tune")], says = el("p", { className: "answer", role: "status", hidden: !said }, said);
  const past = d.past.length ? [el("h3", { className: "gap" }, d.on ? "Other years" : "The last few"), d.past.map(p => el("div", { className: "line" }, el("b", {}, `${p.year}. `), `${p.many} ${p.many === 1 ? "person" : "people"}. At its worst it went \u201c${p.line}\u201d. ${p.first ? `It was ${p.first} who started it, and you asked ${p.asked} ${p.asked === 1 ? "person" : "people"} to find out.` : "Nobody ever found out who started it."}`))] : null;
  if (!d.on) return fill(head, says, el("p", {}, "Nobody is humming anything at the moment. It happens in March, when everybody has been indoors for too long with the wireless on."), past);
  const by = new Map(d.people.map(p => [p.id, p])), last = d.answers.at(-1), key = `${world.seed} ${state.date.slice(-4)}`; if (holding.key !== key || !by.has(holding.id)) holding = { key, id: last ? last.who : "" };
  const against = by.get(holding.id), quiet = el("p", { className: "quiet", role: "status" }), again = async (text = "") => { const was = content.scrollTop; await drawTune(text); content.scrollTop = was; };
  const hear = (p) => el("button", { className: "action plain small", "aria-label": `Hear how ${p.first} hums it`, onclick: () => { quiet.textContent = humAloud(p) ? "" : "You can’t hear anything, because the sound is turned off. There is a button for it under the map."; } }, "Hear it");
  const ask = async (id) => { for (const b of content.querySelectorAll(".asks")) b.disabled = true; const got = await post("tune", { who: id }).catch(() => ({ ok: false, said: "They were humming too loudly to hear you. Try again." })); if (tab !== "tune") return; if (got.ok) { holding.id = id; sound.clack(); } await drawTune(got.said); if (got.ok) content.scrollTop = 0; };
  const answered = new Map(d.answers.map(a => [a.who, a])), row = (p) => { const a = answered.get(p.id), n = against && against !== p ? humApart(p, against) : 0; return el("div", { className: `hummer${against === p ? " held" : ""}` }, el("div", { className: "top" }, el("b", {}, link(p)), against ? el("i", {}, against === p ? "held up against the rest" : n ? `${n} thing${n === 1 ? "" : "s"} different` : "exactly the same") : null), humLine(p, against), el("p", {}, "\u201c", humWords(p, against), "\u201d"), a ? el("p", { className: "quiet" }, a.said) : null, el("div", { className: "row" }, hear(p), !a && !d.found && p.here ? el("button", { className: "action small asks", onclick: () => ask(p.id).catch(() => {}) }, "Ask where they got it") : null, against === p ? null : el("button", { className: "action plain small", onclick: () => { holding.id = p.id; again().catch(() => {}); } }, "Compare"))); };
  // The closest ones to whoever you are comparing come first. Until then, it is alphabetical.
  const rest = against ? d.people.filter(p => p !== against).map((p, i) => [humApart(p, against), i, p]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(q => q[2]) : d.people;
  const first = d.found ? by.get(d.tree.find(t => !t.source).id) : null, worst = d.found ? by.get(d.worst) : null;
  fill(head, says, d.found ? [el("p", {}, `It was ${first.name}. This is how it was on the wireless:`), humLine(first, null, -1, 372), el("p", {}, "\u201c", humWords(first), "\u201d"), el("div", { className: "row" }, hear(first)), first === worst ? null : [el("p", { className: "gap" }, "And this is what it had turned into by the time that it got to ", link(worst), ":"), humLine(worst, first, -1, 372), el("p", {}, "\u201c", humWords(worst, first), "\u201d"), el("div", { className: "row" }, hear(worst))], quiet, el("h3", { className: "gap" }, "How it got about"), humTree(d)]
    : [el("p", {}, `${d.people.length === 1 ? "One person is" : `${d.people.length} people are`} humming a tune, and ${d.people.length === 1 ? "it is bound to spread" : "each of them got it from one of the others"}. Somebody started it. Ask people where they got it, and follow it back.`), el("p", {}, "Some of them won’t know. But only one thing goes wrong with it each time, one note or one word, so whoever they got it from has a version that is the same as theirs, or has one thing different."), answered.size ? el("p", { className: "quiet" }, `You have asked ${answered.size} so far.${against ? ` Whatever isn’t the same as ${against.first}’s version is in red, with the closest first.` : ""}`) : null, quiet, against ? row(against) : null, against ? el("h3", { className: "gap" }, "Everybody else") : null, rest.map(row)], past);
}
