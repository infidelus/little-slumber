/* The Gazette opened out: one sheet of A4, laid out like a newspaper, ready to print. */
"use strict";

/* A photograph, of the kind made entirely of dots. */
function halftone(place, wide = 960, high = 500) {
  const p = world.places[place], scale = painter.sheet.width / (painter.w * CELL), across = 21 * CELL, down = across * high / wide;
  const middle = [(p.x + (p.w || 1) / 2) * CELL, (p.y + (p.h || 1) / 2) * CELL];
  const x = Math.max(0, Math.min(painter.w * CELL - across, middle[0] - across / 2)), y = Math.max(0, Math.min(painter.h * CELL - down, middle[1] - down * .5));
  const small = el("canvas", { width: wide, height: high }), s = small.getContext("2d", { willReadFrequently: true });
  s.drawImage(painter.sheet, x * scale, y * scale, across * scale, down * scale, 0, 0, wide, high);
  const pixels = s.getImageData(0, 0, wide, high).data, grey = (i) => (pixels[i] * .3 + pixels[i + 1] * .59 + pixels[i + 2] * .11) / 255;
  const photo = el("canvas", { width: wide * 2, height: high * 2 }), c = photo.getContext("2d"), gap = 5, turn = Math.PI / 4, reach = wide + high;
  photo.setAttribute("role", "img"); photo.setAttribute("aria-label", `A grainy photograph of ${p.name}`);
  c.scale(2, 2); c.fillStyle = "#23211f";
  // The dots run diagonally, as they do in real newsprint.
  for (let u = -reach; u < reach; u += gap) for (let v = -reach; v < reach; v += gap) {
    const px = u * Math.cos(turn) - v * Math.sin(turn), py = u * Math.sin(turn) + v * Math.cos(turn);
    if (px < 0 || py < 0 || px >= wide || py >= high) continue;
    const dark = 1 - Math.min(1, Math.max(0, (grey(((py | 0) * wide + (px | 0)) * 4) - .16) * 1.35));
    c.beginPath(); c.arc(px, py, gap * .74 * Math.sqrt(dark), 0, 7); c.fill();
  }
  return photo;
}

const CAPTIONS = ["photographed this week. Nothing was happening at the time.", "as seen by our photographer, who was asked to move along.",
  "looking much as usual.", "in happier times (Tuesday).", "shortly before everybody arrived, or possibly afterwards.", "from an upstairs window. Our thanks to the window's owner."];

function choosePicture(p) {
  // If the front page mentions a place, picture it. Otherwise take each in turn.
  if (p.photo && world.places[p.photo]) return p.photo;            // somebody chose one
  const said = (p.articles[0] || { text: "" }).text.toLowerCase(), usual = ["church", "pub", "green", "bridge", "shop", "school", "pond", "bakery", "hall", "allotments"].filter(k => world.places[k]);
  if (said.includes("pub")) return "pub";
  return usual.find(k => said.includes(world.places[k].name.toLowerCase())) || usual[p.number % usual.length];
}

function openBroadsheet(p) {
  const block = (title, items, cls = "") => items && items.length ? el("section", { className: cls }, el("h3", {}, title), items.map(i => el("p", {}, i))) : null;
  const words = (a) => [el("h3", {}, a.head), el("p", {}, `${a.when}: ${a.text}`), a.quote ? el("p", { className: "said" }, `\u201c${a.quote[0]}${/[?!]$/.test(a.quote[0]) ? "" : ","}\u201d said ${a.quote[1]}.`) : null].filter(Boolean);
  const lead = p.articles[0] || { head: "NO NEWS", when: "All week", text: "Nothing happened." }, where = choosePicture(p), name = world.places[where].name;
  const page = el("article", { className: "broadsheet" },
    el("header", {}, el("p", { className: "ear" }, "All the news", el("br"), "that happened"), el("h1", {}, p.title), el("p", { className: "ear" }, "Please pass", el("br"), "to next door")),
    el("p", { className: "dateline" }, el("span", {}, `No. ${p.number}`), el("span", {}, p.date), el("span", {}, "Price: one biscuit")),
    el("div", { className: "front" },
      el("section", { className: "splash" }, el("h2", {}, lead.head), el("figure", {}, halftone(where), el("figcaption", {}, `${name[0].toUpperCase() + name.slice(1)}, ${CAPTIONS[p.number % CAPTIONS.length]}`)), ...words(lead).slice(1)),
      el("div", { className: "side" }, ...[block("Weather", [p.weather]), block("The week ahead", p.ahead), block("Overheard", p.overheard)].filter(Boolean))),
    el("div", { className: "columns" }, ...[...p.articles.slice(1).map(a => el("section", {}, ...words(a))),
      p.match ? el("section", { className: "sums" }, el("h3", {}, `${p.match.sport === "cricket" ? "Cricket" : "Football"}: ${p.match.opponent}`), ...matchCard(p.match).filter(Boolean)) : null,
      p.league && p.league.length ? el("section", { className: "sums" }, el("h3", {}, "The league"), leagueTable(p.league)) : null,
      block("Also in sport", p.sport), block("The stranger", p.stranger), block("Letters", p.letters), block("The problem page", p.problems), captionWinner(p.captions), block("Corrections", p.corrections), block("Nature notes", p.nature),
      block("Small ads", p.ads, "ads"), block("Thought for the week", [`\u201c${p.thought[0]}\u201d`, p.thought[1]])].filter(Boolean)));

  const before = document.activeElement;
  const close = () => { reader.remove(); document.removeEventListener("keydown", key); if (before && before.isConnected) before.focus(); };
  const key = (e) => { if (e.key === "Escape") close(); };
  const print = el("button", { className: "action", onclick: () => window.print() }, "Print it");
  const reader = el("div", { id: "reader", role: "dialog", "aria-modal": "true", "aria-label": p.title },
    el("div", { className: "row tools" }, print, el("button", { className: "action plain", onclick: close }, "Fold it up")), page);
  document.body.append(reader); document.addEventListener("keydown", key); print.focus();
  document.fonts.ready.then(() => fitToSheet(page));
}

/* Use the largest type that still gets the whole week on to one sheet. */
function fitToSheet(page) {
  const columns = page.querySelector(".columns");
  const fits = (size) => { page.style.fontSize = size + "px"; return page.scrollHeight <= page.clientHeight + 1 && columns.scrollWidth <= columns.clientWidth + 1 && columns.scrollHeight <= columns.clientHeight + 1; };
  const title = page.querySelector("h1"), room = page.querySelector("header").clientWidth - 200;
  if (title.scrollWidth > room) title.style.fontSize = Math.floor(45 * room / title.scrollWidth) + "px";
  // Try every size in turn, because a slightly smaller one does not always pack better.
  for (let size = 17; size > 6 && !fits(size); size -= .2);
}
