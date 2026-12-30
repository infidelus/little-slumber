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
    const sit = (to) => {
      v = to; leaningOn = v.id; for (const [id, b] of seats) b.setAttribute("aria-pressed", String(id === v.id));
      const leans = v.side === "wavering" ? `Wavering, but leaning ${v.leans > 0 ? "towards it" : "against it"}.` : v.side === "for" ? "In favour." : "Against it.";
      seat.replaceChildren(el("div", { className: "bent" }, smallFace(v), el("div", {}, el("p", {}, link(v), ` is ${v.traits.join(" and ")}.`), el("p", {}, el("b", {}, leans), ` ${v.first} ${v.why}.`), el("p", { className: "quiet" }, ["Might not bother to come.", "Will probably come.", "Will certainly be there."][v.comes]))),
        d.spoken || v.asked ? el("p", {}, v.asked ? `You’ve had a word with ${v.first} about this already.` : "You’ve had your word for today. Try somebody else tomorrow.") : el("div", {}, el("div", { className: "word" }, side), el("div", { className: "row chores" }, m.arguments.map(a => el("button", { className: "action plain", onclick: () => send({ do: "speak", id: v.id, argument: a.key, side: Number(side.value) }) }, a.text)))));
    };
    const bench = (key, title) => by(key).length ? el("div", { className: `bench-of ${key}` }, el("b", {}, title), el("div", {}, by(key).map(one => { const b = el("button", { className: "faceof", onclick: () => { sit(one); seat.scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" }); } }, smallFace(one), el("span", {}, one.first), one.asked ? el("small", {}, "asked") : null); seats.set(one.id, b); return b; }))) : null;
    const hall = [bench("wavering", "Wavering"), bench("for", "In favour"), bench("against", "Against")]; if (v) sit(v);
    middle = [el("h3", {}, "The motion"), el("p", { className: "motion" }, `${cap(m.text)}.`), el("p", { className: "quiet" }, "Proposed by ", m.mine ? "you" : m.by ? link(m.by) : "somebody who has left", "."),
      el("div", { className: "tally" }, ["for", "wavering", "against"].map(key => { const n = by(key).length; return n ? el("div", { className: key, style: `flex-grow:${n}` }, el("b", {}, String(n)), ` ${key}`) : null; })),
      el("p", {}, el("b", {}, m.outlook.way), ` ${m.outlook.coming === 1 ? "One person ought" : `About ${NUMBERED[m.outlook.coming] || m.outlook.coming} people ought`} to turn up, and only those who do can vote. The surer they are, the more likely they are to come.`),
      el("h3", {}, "Have a word with somebody"), v ? [el("p", { className: "quiet" }, "One a day, and once each. What works depends on who they are."), said ? answer : null, seat, el("p", { className: "gap" }, "Or choose somebody else:"), hall] : el("p", {}, "There’s nobody to talk to.")];
  } else {
    const what = el("select", { "aria-label": "What to propose" }, d.options.map(o => el("option", { value: o.key }, cap(o.text.replace("of somebody", "of..."))))), whom = el("select", { "aria-label": "Whose statue" }, d.people.map(p => el("option", { value: p.id }, p.name)));
    const row = el("div", {}, "The statue should be of ", whom), look = () => { row.hidden = what.value !== "statue" || d.options.find(o => o.key === "statue").remove; }; what.onchange = look; look();
    middle = [answer, el("h3", {}, "There is nothing to discuss"), d.options.length ? [el("p", {}, "So you may put down a motion yourself. If you don't, somebody else will, about ten days before the meeting."),
      el("div", { className: "word" }, what, row), el("button", { className: "action", onclick: () => send({ do: "propose", key: what.value, subject: row.hidden ? "" : whom.value }) }, "Put it down")] : el("p", {}, "Everything is either built or being built.")];
  }
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The parish council"), el("p", {}, `It next meets on ${d.meets}, ${when}, at seven in the village hall.`), middle,
    d.works.length ? [el("h3", {}, "Under way"), d.works.map(w => el("p", {}, `${cap(w.text)}: to be ${w.remove ? "taken away" : "finished"} in ${w.days} day${w.days === 1 ? "" : "s"}, weather permitting.`))] : null,
    d.built.length ? [el("h3", {}, "What it has done so far"), d.built.map(b => el("div", { className: "line" }, el("time", {}, b.on), `${cap(b.text)}, proposed by ${b.by}`))] : null,
    d.minutes.length ? [el("h3", {}, "Minutes"), d.minutes.map(n => el("div", { className: "line" }, el("time", {}, n.on), `Motion, from ${n.by}: ${n.text}. ${n.verdict}.`, n.remarks.map(r => [" ", link({ id: r.who, name: r.name }), ` said, \u201c${r.text}\u201d`]), ` ${n.other}`))] : null);
}
