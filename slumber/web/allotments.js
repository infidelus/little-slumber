/* The allotments: the league of vegetables, your own plot, and catching the rotter. */
"use strict";

const VEG = {
  leek: (c, s) => { c.fillStyle = "#f3f1e2"; c.fillRect(-s * .16, -s * .55, s * .32, s * .6); c.fillStyle = "#4d7f45"; for (const a of [-.7, -.25, .25, .7]) { c.save(); c.translate(0, -s * .5); c.rotate(a); c.beginPath(); c.ellipse(0, -s * .32, s * .13, s * .42, 0, 0, 7); c.fill(); c.restore(); } },
  cabbage: (c, s) => { for (const [r, f, dx] of [[.55, "#4f8450", 0], [.44, "#73a765", -.05], [.3, "#9cc77f", .04], [.15, "#c4dfa2", 0]]) { c.fillStyle = f; c.beginPath(); c.arc(dx * s, -s * .42, r * s, 0, 7); c.fill(); } },
  swede: (c, s) => { leaves(c, s); c.fillStyle = "#e3c27e"; c.beginPath(); c.arc(0, -s * .38, s * .42, 0, 7); c.fill(); c.fillStyle = "#7d4a78"; c.beginPath(); c.arc(0, -s * .38, s * .42, Math.PI, 0); c.fill(); },
  marrow: (c, s) => { c.save(); c.translate(0, -s * .28); c.rotate(-.12); c.fillStyle = "#3f6f3a"; c.beginPath(); c.ellipse(0, 0, s * .72, s * .29, 0, 0, 7); c.fill(); c.strokeStyle = "#a9c878"; c.lineWidth = Math.max(.6, s * .05); for (const y of [-.14, 0, .14]) { c.beginPath(); c.ellipse(0, y * s, s * .6, s * .05, 0, Math.PI, 0); c.stroke(); } c.restore(); },
  pumpkin: (c, s) => { for (const [x, r, f] of [[-.34, .3, "#cf6f22"], [.34, .3, "#cf6f22"], [-.16, .34, "#e08430"], [.16, .34, "#e08430"], [0, .28, "#ee9a45"]]) { c.fillStyle = f; c.beginPath(); c.ellipse(x * s, -s * .36, r * s, s * .4, 0, 0, 7); c.fill(); } c.fillStyle = "#5a6f35"; c.fillRect(-s * .06, -s * .9, s * .12, s * .2); },
  onion: (c, s) => { c.strokeStyle = "#5f8f45"; c.lineWidth = Math.max(.8, s * .08); for (const a of [-.25, 0, .25]) { c.beginPath(); c.moveTo(0, -s * .7); c.lineTo(a * s, -s * 1.25); c.stroke(); } c.fillStyle = "#c98a3e"; c.beginPath(); c.moveTo(0, -s * .95); c.quadraticCurveTo(s * .1, -s * .75, s * .42, -s * .5); c.arc(0, -s * .38, s * .43, -.3, Math.PI + .3); c.quadraticCurveTo(-s * .1, -s * .75, 0, -s * .95); c.fill(); c.strokeStyle = "#a56a2a"; c.lineWidth = Math.max(.5, s * .03); c.beginPath(); c.ellipse(0, -s * .38, s * .2, s * .4, 0, 0, 7); c.stroke(); },
};
function leaves(c, s) { c.fillStyle = "#4d7f45"; for (const a of [-.6, 0, .6]) { c.save(); c.translate(0, -s * .7); c.rotate(a); c.beginPath(); c.ellipse(0, -s * .25, s * .12, s * .32, 0, 0, 7); c.fill(); c.restore(); } }

/* Four plots by two, inside the brown patch on the map. */
function plotAt(n) { return { x: (43 + (n % 4) * 2) * CELL, y: (n < 4 ? 32 : 36) * CELL, w: 2 * CELL, h: 3 * CELL }; }

/* Everybody's vegetables side by side, to the same scale. */
function vegetableBench(d) {
  const wide = 760, high = 230, pic = el("canvas", { width: wide * 2, height: high * 2, className: "bench" }), c = pic.getContext("2d"), most = Math.max(...d.rows.map(r => r.size)), step = wide / d.rows.length;
  pic.setAttribute("role", "img"); pic.setAttribute("aria-label", `The ${d.many} side by side. The biggest is ${d.rows[0].name}, at ${d.rows[0].weight}.`);
  c.scale(2, 2); c.fillStyle = "#b9c9b2"; c.fillRect(0, 0, wide, high); c.fillStyle = "#94784f"; c.fillRect(0, high - 62, wide, 62); c.fillStyle = "#7f653f"; c.fillRect(0, high - 62, wide, 5);
  d.rows.forEach((r, i) => {
    // The eye sees height, but the scales feel the whole of it.
    const s = Math.max(12, Math.min(step * .72, 122) * Math.cbrt(r.size / most) ** 1.6 * (d.veg === "leek" || d.veg === "onion" ? 1.25 : 1)), x = step * (i + .5);
    c.save(); c.translate(x, high - 56); c.fillStyle = "rgba(40,30,20,.25)"; c.beginPath(); c.ellipse(0, 1, s * .6, s * .12, 0, 0, 7); c.fill(); VEG[d.veg](c, s); c.restore();
    c.fillStyle = r.yours ? "#e3ae4a" : "#f0eee8"; c.fillRect(x - step * .42, high - 42, step * .84, 27);
    c.fillStyle = "#22312c"; c.textAlign = "center"; let size = 17; const label = r.yours ? (d.named || "Yours") : r.name.split(" ")[0]; do c.font = `${size}px "Alegreya", serif`; while (c.measureText(label).width > step * .78 && --size > 8); c.fillText(label, x, high - 23);
  });
  return pic;
}

async function drawAllotments(said, bad) {
  const d = await get("allotments"); tab = "allotments"; chosen = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const go = async (job, more = {}) => { const r = await post("allotments", { job, ...more }).catch(() => ({ ok: false, said: "That did not work." })); drawAllotments(r.said, !r.ok).catch(() => {}); };
  const button = (label, job) => el("button", { className: "action plain", disabled: !d.may, onclick: () => go(job) }, label);
  const mine = d.rows.find(r => r.yours), place = d.rows.indexOf(mine) + 1, others = d.rows.filter(r => !r.yours);
  const night = el("select", { "aria-label": "Which plot to watch" }, d.rows.map(r => el("option", { value: r.plot }, r.yours ? "Your own plot" : `${r.name}'s plot`)));
  const who = el("select", { "aria-label": "Who to accuse", className: "gap" }, others.filter(r => !r.accused && !r.away).map(r => el("option", { value: r.who }, `${r.name}: ${r.looks}`)));
  const name = el("input", { type: "text", maxLength: 20, placeholder: "Gerald", value: d.named, "aria-label": `A name for your ${d.veg}` });
  const rows = d.rows.map(r => el("div", { className: "weighin withface" + (r.yours ? " mine" : "") }, r.yours ? el("div", { className: "whoin" }, state.you ? smallFace({ id: state.you }) : EMBLEMS.draw("allotments")) : facesIn({ who: [r.who] }), el("span", {}, r.yours ? r.name : el("button", { className: "link", onclick: () => showPerson(r.who) }, r.name), r.pests ? el("i", {}, d.pest) : null), el("b", {}, r.weight)));
  const results = d.results.map((r, i) => el("div", { className: "weighin" + (r.yours ? " mine" : "") + (r.out ? " out" : "") }, el("span", {}, r.name, el("i", {}, r.say)), el("b", {}, r.weight)));
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The allotments"),
    said ? el("p", { className: "answer" + (bad ? " bad" : "") }, said) : null,
    d.done ? [el("p", {}, d.story || `This season's ${d.many} have been weighed and eaten.`), el("p", { className: "quiet" }, `Everybody is digging over. The next sowing is on ${d.next}.`), results.length ? [el("h3", {}, "The results"), results] : null]
      : [el("p", {}, `Everybody is growing one very large ${d.veg}. They are weighed at ${d.show} on ${d.when}, ${d.days === 0 ? "which is today" : d.days === 1 ? "which is tomorrow" : `in ${d.days} days`}.`),
        vegetableBench(d), rows,
        el("h3", {}, "Your plot"), el("p", {}, `Yours is number ${place} of ${d.rows.length}. ${mine.pests ? `There are ${d.pest} on it. ` : ""}`, el("span", { className: "quiet" }, d.may ? "You can do one thing a day down here." : "You have done your bit for today. Come back tomorrow, village time.")),
        el("div", { className: "row chores" }, button("Water it", "water"), button("Feed it", "feed"), button("Talk to it", "talk"), button(`Look for ${d.pest}`, "pests")),
        theTrick("Feeding does the most good, but only every fourth day. Any sooner, and it does harm.", `On the other days, water it if it’s dry. If it’s raining it doesn’t need it, so have a word with it instead. If there are ${d.pest}, see to them first, because they go on eating every day until you do.`, "The rotter doesn’t start until the last eight weeks. Sitting up all night is your one thing for that day."),
        el("form", { className: "row", onsubmit: e => { e.preventDefault(); if (name.value.trim()) go("name", { name: name.value }); } }, name, el("button", { className: "action plain" }, d.named ? "Rename it" : "Name it")),
        el("h3", {}, "After dark"),
        d.caught ? el("p", {}, "The rotter has been caught, and everybody is sleeping better.") : [
          el("p", {}, d.watching !== null ? "You are sitting up tonight." : "Somebody here cannot be trusted near other people's vegetables. If you sit by the right plot on the right night, you will catch them at it."),
          d.watching === null ? [night, el("button", { className: "action plain", disabled: !d.may, onclick: () => go("watch", { plot: Number(night.value) }) }, "Sit up tonight")] : null,
          d.clues.length ? [el("p", { className: "gap" }, "Found so far:"), el("ul", {}, d.clues.map(c => el("li", {}, c[0].toUpperCase() + c.slice(1)))), who, el("button", { className: "action plain", disabled: !d.may, onclick: () => go("accuse", { id: who.value }) }, "Accuse them")] : null]],
    d.notes.length ? [el("h3", {}, "Seen and heard"), d.notes.map(n => el("div", { className: "line" }, el("time", {}, n.when), n.text))] : null,
    d.champions.length ? [el("h3", {}, "Champions"), d.champions.map(c => el("div", { className: "line" }, el("time", {}, c.when), `${c.name}, with ${c.weight} of ${c.veg}`))] : null,
    d.records.length ? [el("h3", {}, "Village records"), d.records.map(r => el("div", { className: "weighin" }, el("span", {}, r.veg[0].toUpperCase() + r.veg.slice(1), el("i", {}, `${r.name}, ${r.year}`)), el("b", {}, r.weight)))] : null);
}
