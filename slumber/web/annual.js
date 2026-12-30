/* The Review of the Year. */
"use strict";

async function drawAnnual(year) {
  const shelf = await get("annual"), latest = shelf.old[0], fresh = year === undefined && latest && state.month === 1;
  const r = fresh ? latest : shelf.old.find(o => o.year === year) || shelf.now, sofar = r === shelf.now; tab = "annual"; chosen = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const cap = (t) => t[0].toUpperCase() + t.slice(1), person = (p) => names.has(p.id) ? link(p) : p.name, days = (n) => `${n} day${n === 1 ? "" : "s"}`;
  const others = [shelf.now, ...shelf.old].filter(o => o !== r);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, sofar ? `${r.year} so far` : `Review of the Year ${r.year}`),
    el("p", { className: "quiet" }, r.days ? `${world.names.village}, from ${r.since} to ${r.until}. Every figure has been counted, by somebody who was not asked to.` : "The year has only just started. Give it a chance."),
    r.rows && r.rows.length ? [yearScarf({ year: r.year, rows: r.rows.map(([n, t]) => ({ n, t })) }), el("button", { className: "action plain gap", onclick: () => drawBlanket(r.year).catch(() => {}) }, "See it as a blanket")] : null,
    el("div", { className: "figures" }, r.figures.map(f => el("div", {}, el("b", {}, f.n), el("span", {}, f.what)))),
    r.tale ? [el("h3", {}, "Tallest story"), el("p", {}, `People were saying that ${r.tale.told}.`), el("p", { className: "quiet" }, `What happened was that ${r.tale.truth}.`)] : null,
    r.prizes.length ? [el("h3", {}, "The prizes"), r.prizes.map(p => el("div", { className: "line" }, el("time", {}, p.prize), person(p), ", ", p.text))] : null,
    r.talked.length ? [el("h3", {}, "Most talked about"), r.talked.map(p => el("div", { className: "weighin" }, el("span", {}, person(p)), el("b", {}, `in the news ${p.n} time${p.n === 1 ? "" : "s"}`)))] : null,
    r.friends || r.feud ? [el("h3", {}, "Getting on, and not"), r.friends ? el("p", {}, `The friendship of the year is ${r.friends.names}${r.friends.cause ? `, going back to ${r.friends.cause}` : ""}.`) : null,
      r.feud ? el("p", {}, `The feud of the year is ${r.feud.names}${r.feud.cause ? `, over ${r.feud.cause}` : ""}.`) : null] : null,
    r.honours.length ? [el("h3", {}, "Honours"), r.honours.map(h => el("p", {}, h))] : null,
    r.hot ? [el("h3", {}, "The weather"), el("p", {}, `The warmest day was ${r.hot[1]}, at ${r.hot[0]}\u00b0. The coldest was ${r.cold[1]}, at ${r.cold[0]}\u00b0. It rained on ${days(r.wet)}${r.snow ? ` and snowed on ${days(r.snow)}` : ""}. ${cap("nobody was surprised.")}`)] : null,
    others.length ? [el("h3", {}, "Other years"), el("div", { className: "also" }, others.map(o => el("button", { className: "link", onclick: () => drawAnnual(o.year).catch(() => {}) }, o === shelf.now ? `${o.year} so far` : String(o.year))))] : null);
}
