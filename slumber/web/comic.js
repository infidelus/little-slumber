/* Somebody's day, as a comic. slumber/comic.py knows what happened, and this is only the pencil. */
"use strict";

const PANEL = { w: 356, h: 452, gap: 12, top: 96 };
/* Break something up into lines that fit. */
function linesOf(c, text, wide) { const out = [""]; for (const w of text.split(" ")) { const next = out[out.length - 1] ? `${out[out.length - 1]} ${w}` : w; if (c.measureText(next).width > wide && out[out.length - 1]) out.push(w); else out[out.length - 1] = next; } return out; }
function comicStrip(one) {
  const n = one.panels.length, rows = Math.ceil(n / 2), W = PANEL.w * 2 + PANEL.gap * 3, H = PANEL.top + rows * (PANEL.h + PANEL.gap) + 46, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench comic", role: "img" }), c = pic.getContext("2d"); c.scale(2, 2); c.lineJoin = c.lineCap = "round";
  c.fillStyle = "#fbf4e2"; c.fillRect(0, 0, W, H); c.fillStyle = INK; c.textAlign = "center"; const name = `${one.first}’s ${one.day}`; let size = 60; do { c.font = `${size}px Fell, Georgia, serif`; size -= 2; } while (c.measureText(name).width > W - 60); c.fillText(name, W / 2, 66);
  c.font = "italic 26px Alegreya, Georgia, serif"; c.fillText(`${one.date}. It all happened, apart from the talking.`, W / 2, H - 18);
  const was = { now: state.now, sky: state.sky, you: state.you }, look = (id, k) => ({ ...(figures.get(id) || faceOf(Number(id.slice(1)))), ...one.looks[id], ...coloursOf(Number(id.slice(1))), moving: false, seed: .5, ...k });
  try {
    state.you = null;
    one.panels.forEach((p, i) => {
      const wide = i === n - 1 && n % 2 ? W - PANEL.gap * 2 : PANEL.w, x = PANEL.gap + (i % 2) * (PANEL.w + PANEL.gap), y = PANEL.top + Math.floor(i / 2) * (PANEL.h + PANEL.gap); c.save(); c.translate(x, y); c.beginPath(); c.roundRect(0, 0, wide, PANEL.h, 4); c.clip();
      // The room, a bit bigger than it needs to be, so that there's always some of it behind them.
      state.now = p.at; state.sky = p.at < 780 ? one.am : one.pm; const k = PANEL.h / 300; c.save(); c.translate(wide / 2 - 372 * k, 0); c.scale(k, k); BACKDROPS(c, p.place); c.restore(); c.fillStyle = "#fff8"; c.globalAlpha = .22; c.fillRect(0, 0, wide, PANEL.h); c.globalAlpha = 1; c.strokeStyle = INK;
      // What it says along the top.
      c.font = "700 27px Alegreya, Georgia, serif"; const said = linesOf(c, `${p.clock}. ${p.caption}.`, wide - 28), top = said.length * 29 + 14; c.fillStyle = "#f5dc8c"; c.fillRect(0, 0, wide, top); c.lineWidth = 3; c.beginPath(); c.moveTo(0, top); c.lineTo(wide, top); c.stroke(); c.fillStyle = INK; c.textAlign = "left"; said.forEach((t, j) => c.fillText(t, 14, 29 + j * 29));
      const pair = p.says, spots = pair ? [wide * .27, wide * .73] : [wide / 2], who = pair ? pair.map(s => s.who) : [one.id], small = (id) => one.looks[id].age < 16, floor = 378;
      if (p.place === "bed") { c.fillStyle = "#f7f1e2"; c.lineWidth = 3; c.beginPath(); c.roundRect(wide / 2 - 104, 280, 208, 104, 28); c.fill(); c.stroke(); }
      who.forEach((id, j) => bustOf(c, look(id, { shut: p.shut, ...(p.place === "bed" ? { hat: "no hat at all" } : {}) }), spots[j], floor - (p.place === "bed" ? 34 : small(id) ? 34 : 50), 9.4, pair ? (j ? -.22 : .22) : 0, Boolean(p.glum)));
      if (p.place === "bed") { c.lineWidth = 3; c.fillStyle = "#6f8fae"; c.strokeStyle = INK; c.beginPath(); c.roundRect(-10, 398, wide + 20, 90, 10); c.fill(); c.stroke(); for (let a = 0; a * 38 < wide; a++) { c.fillStyle = ["#e9dfc2", "#c4604f", "#e0ae4d"][a % 3]; if (a % 2) c.fillRect(a * 38, 414, 38, 44); } c.fillStyle = "#f3ead2"; c.beginPath(); c.roundRect(-10, 386, wide + 20, 22, 8); c.fill(); c.stroke(); }
      if (p.shut) { c.fillStyle = "#1d2a5033"; c.fillRect(0, top, wide, PANEL.h); }
      // And what they say. The second one is lower down, so that they're read in the right order.
      const bubble = (text, at, upto, y0, width, thought, from = 10) => {
        c.font = "28px Alegreya, Georgia, serif"; const lines = linesOf(c, text, width), w = Math.max(...lines.map(t => c.measureText(t).width)) + 30, h = lines.length * 29 + 18, left = Math.max(from, Math.min(wide - w - 10, at - w / 2)); c.fillStyle = "#fffdf5"; c.strokeStyle = INK; c.lineWidth = 2.6;
        if (thought) { for (const [t, r] of [[.35, 7], [.72, 4.5]]) { c.beginPath(); c.arc(at + 6, y0 + h + (upto - y0 - h) * t, r, 0, 7); c.fill(); c.stroke(); } c.beginPath(); c.roundRect(left, y0, w, h, Math.min(h / 2.2, 28)); c.fill(); c.stroke(); }
        else { c.beginPath(); c.roundRect(left, y0, w, h, 16); c.fill(); c.stroke(); const m = Math.max(left + 24, Math.min(left + w - 24, at)), foot = Math.min(upto, y0 + h + 34); c.beginPath(); c.moveTo(m - 9, y0 + h - 2); c.lineTo(at, foot); c.lineTo(m + 9, y0 + h - 2); c.fill(); c.beginPath(); c.moveTo(m - 9, y0 + h); c.lineTo(at, foot); c.lineTo(m + 9, y0 + h); c.stroke(); }
        c.fillStyle = INK; c.textAlign = "center"; lines.forEach((t, j) => c.fillText(t, left + w / 2, y0 + 30 + j * 29)); return y0 + h;
      };
      if (pair) { const under = bubble(pair[0].text, spots[0], 278, top + 8, Math.min(wide - 90, 262)); bubble(pair[1].text, spots[1], 284, under + 6, wide - spots[0] - 56, false, spots[0] + 16); }
      else bubble(p.think, spots[0], 280, top + 10, Math.min(wide - 56, 330), true);
      c.restore(); c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.roundRect(x, y, wide, PANEL.h, 4); c.stroke();
    });
  } finally { Object.assign(state, was); }
  pic.setAttribute("aria-label", `${name}, as a comic. ${one.panels.map(p => `${p.clock}. ${p.caption}. ${p.says ? p.says.map(s => `${one.looks[s.who].first}: “${s.text}”`).join(" ") : `${one.first} thinks: “${p.think}”`}`).join(" ")}`); return pic;
}
let comicOf = "";
async function drawComic(who = comicOf) {
  const d = await get("comic" + (who ? "?id=" + who : "")), entering = tab !== "comic" || who !== comicOf; tab = "comic"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Yesterday, the comic")]; comicOf = who; if (!d.one) return fill(head, el("p", {}, "There hasn’t been a yesterday yet. Come back tomorrow, and there will have been."));
  await Promise.all(["40px Fell", "28px Alegreya", "700 27px Alegreya", "italic 26px Alegreya"].map(f => document.fonts.load(f))).catch(() => null); if (tab !== "comic" || chosen) return; const one = d.one, card = comicStrip(one);
  const pick = el("select", { "aria-label": "Whose day would you like?", onchange: () => { pick.blur(); drawComic(pick.value).catch(() => {}); } }, d.people.map(p => el("option", { value: p.id, selected: p.id === one.id }, p.name)));
  fill(head, el("p", { className: "quiet" }, d.missed ? `${d.missed} didn’t go out yesterday, so this is somebody else’s. ` : "", "It was drawn overnight, from where people really went."), el("div", { className: "word" }, pick), card,
    el("div", { className: "row gap" }, el("button", { className: "action", onclick: () => el("a", { download: `${one.first} ${one.day}.png`.toLowerCase().replaceAll(" ", "-"), href: card.toDataURL("image/png") }).click() }, "Save the picture"), el("button", { className: "action plain", onclick: () => { const all = d.people.filter(p => p.id !== one.id); if (all.length) drawComic(all[Math.floor(Math.random() * all.length)].id).catch(() => {}); } }, "Somebody else’s"), el("button", { className: "action plain", onclick: () => showPerson(one.id) }, `See ${one.first} now`)));
}
