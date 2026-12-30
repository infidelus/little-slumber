/* Who it was, next to what they did: in the news, in the gossip, and in the Gazette. */
"use strict";

/* If it wasn't anybody in particular, or if they've gone, then there's a picture of what sort of thing it was. */
const NEWS_PICTURES = { nature: "chorus", weather: "forecast", sport: "league", cat: "cats", council: "council", christmas: "presents", fete: "fete", beast: "beast", ghost: "ghostwalk", veg: "allotments", mystery: "case", stranger: "stranger", tune: "band", event: "supper", birthday: "breakfast" };
/* One face, or two if it took two of them. The names are links already, so nobody needs to stop at these with the Tab key. */
function facesIn(line) {
  const some = (line.who || []).filter(id => figures.has(id)).slice(0, 2), key = NEWS_PICTURES[line.kind];
  if (!some.length) return el("div", { className: "whoin", "aria-hidden": "true" }, EMBLEMS.draw(EMBLEMS.has(key) ? key : "board"));
  return el("div", { className: "whoin" + (some.length > 1 ? " both" : ""), "aria-hidden": "true" }, some.map(id => { const pic = smallFace({ id }); pic.onclick = () => showPerson(id); return pic; }));
}
/* The news, under the days that it happened on. */
function newsByDay(lines) {
  const out = []; let day = null;
  for (const l of lines) {
    const gone = Math.floor(state.t / 1440) - Math.floor(l.t / 1440); if (gone !== day) { day = gone; out.push(el("h3", { className: "newsday" }, ["Today", "Yesterday"][gone] || l.on)); }
    out.push(el("div", { className: "line withface" + (l.weight >= 6 ? " big" : "") }, facesIn(l), el("div", {}, el("time", {}, l.at), withNames(l))));
  }
  return out;
}

/* Which of the words weren't there the last time that somebody told it. It gives [words, new or not], in order. */
function whatChanged(before, after) {
  const a = before.split(" "), b = after.split(" "), long = Array.from({ length: a.length + 1 }, () => new Array(b.length + 1).fill(0)), out = [];
  for (let i = a.length - 1; i >= 0; i--) for (let j = b.length - 1; j >= 0; j--) long[i][j] = a[i] === b[j] ? long[i + 1][j + 1] + 1 : Math.max(long[i + 1][j], long[i][j + 1]);
  const add = (word, fresh) => { const last = out.at(-1); if (last && last[1] === fresh) last[0] += " " + word; else out.push([word, fresh]); };
  for (let i = 0, j = 0; j < b.length;) { if (i < a.length && a[i] === b[j]) { add(b[j], false); i++; j++; } else if (i < a.length && long[i + 1][j] >= long[i][j + 1]) i++; else add(b[j++], true); }
  return out;
}
/* One telling of it: who told who, and what they said that hadn't been said before. */
function tellingOf(s, c, i) {
  const face = (id, name) => id && figures.has(id) ? faceButton({ id, name }) : null, first = i ? null : figures.has(s.who[0]) ? faceButton({ id: s.who[0], name: figures.get(s.who[0]).full }) : null;
  const words = i ? whatChanged(s.chain[i - 1].text, c.text) : [[c.text, false]], from = face(c.teller, c.by), to = face(c.told, c.to);
  return el("li", {}, el("div", { className: "quiet" }, i ? `${c.by} told ${c.to}, ${c.when}` : s.invented ? `You made this up, ${c.when}` : `What happened, ${c.when}`),
    el("div", { className: "telling" }, first || from, el("p", {}, words.map(([w, fresh], n) => [n ? " " : "", fresh ? el("mark", {}, w) : w]), "."), i ? to : null));
}

/* The photograph on the front of the Gazette. It's the same one that you get if you open it out. */
function frontPhoto(p) {
  if (!painter) return null; const where = choosePicture(p), photo = halftone(where, 560, 270);
  return el("button", { className: "frontphoto", onclick: () => openBroadsheet(p), "aria-label": `A grainy photograph of ${world.places[where].name}. Open the paper out` }, photo, el("span", {}, `${cap1(world.places[where].name)}, ${CAPTIONS[p.number % CAPTIONS.length]}`));
}
/* What somebody had to say about it, and who they thought they were. */
function quotedBy([said, name]) {
  const f = [...figures.values()].find(q => q.full === name);
  return el("div", { className: "quotedby" + (f ? "" : " faceless") }, f ? smallFace(f) : null, el("p", {}, `\u201c${said}${/[?!]$/.test(said) ? "" : ","}\u201d said `, f ? link({ id: f.id, name }) : name, "."));
}
