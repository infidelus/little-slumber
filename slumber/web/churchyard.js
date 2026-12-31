/* The churchyard: headstones to read, people to remember, and on Hallowe'en, some of their owners. See slumber/ghosts.py and slumber/resting.py. */
"use strict";

const POSIES = {
  snowdrops: ["#fffdf6", 5, (c, x, y) => { c.beginPath(); c.ellipse(x, y + 3, 3, 5, 0, 0, 7); c.fill(); c.stroke(); }], daffodils: ["#f4d23c", 4, (c, x, y) => { petalsRound(c, x, y, 6, 4.6, 2.8); knob(c, x, y, 2.8, "#e08a2c"); }], tulips: ["#d9536a", 4, (c, x, y) => { c.beginPath(); c.moveTo(x - 4, y - 5); c.lineTo(x - 1.6, y - 1.6); c.lineTo(x, y - 6); c.lineTo(x + 1.6, y - 1.6); c.lineTo(x + 4, y - 5); c.quadraticCurveTo(x + 5, y + 5, x, y + 5); c.quadraticCurveTo(x - 5, y + 5, x - 4, y - 5); c.fill(); c.stroke(); }],
  sweetpeas: ["#c98ac4", 5, (c, x, y) => { c.beginPath(); c.ellipse(x - 2.4, y, 3.6, 3, .4, 0, 7); c.ellipse(x + 2.4, y - 1, 3.6, 3, -.4, 0, 7); c.fill(); c.stroke(); }], roses: ["#b8344a", 4, (c, x, y) => { knob(c, x, y, 5, "#b8344a"); c.beginPath(); c.arc(x, y, 2.6, .4, 5.2); c.stroke(); }], sunflower: ["#f0b52c", 1, (c, x, y) => { petalsRound(c, x, y, 11, 8, 3); knob(c, x, y, 5.4, "#5b3a24"); }],
  dahlias: ["#c2486e", 3, (c, x, y) => { petalsRound(c, x, y, 9, 4.6, 2.4); knob(c, x, y, 2.6, "#f0c04c"); }], asters: ["#8f7cc4", 5, (c, x, y) => { petalsRound(c, x, y, 9, 3.6, 1.5); knob(c, x, y, 2, "#f0c04c"); }], holly: ["#2f6b3f", 3, (c, x, y) => { c.beginPath(); c.moveTo(x - 7, y); c.quadraticCurveTo(x - 4, y - 2, x - 3, y - 6); c.quadraticCurveTo(x, y - 2.6, x + 3, y - 6); c.quadraticCurveTo(x + 4, y - 2, x + 7, y); c.quadraticCurveTo(x + 2, y + 1, x, y + 5); c.quadraticCurveTo(x - 2, y + 1, x - 7, y); c.fill(); c.stroke(); knob(c, x, y + 4, 1.9, "#c4453a"); }],
  jar: ["#fffdf6", 4, (c, x, y) => { petalsRound(c, x, y, 7, 3.6, 1.7); knob(c, x, y, 1.9, "#f0c04c"); }],
};
const knob = (c, x, y, r, k) => { c.fillStyle = k; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.stroke(); };
const petalsRound = (c, x, y, n, far, r) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; c.beginPath(); c.arc(x + far * Math.cos(a), y + far * Math.sin(a), r, 0, 7); c.fill(); c.stroke(); } };
/* A bunch, standing on 0, 0, and about thirty across. They go over a bit towards the end. */
function posy(c, kind, days = 0) {
  const [k, n, head] = POSIES[kind], tired = Math.min(1, days / 12); c.save(); c.lineCap = "round"; c.globalAlpha = 1 - tired * .3;
  for (let i = 0; i < n; i++) { const a = (i - (n - 1) / 2) * .34, x = Math.sin(a) * 26, y = -9 - Math.cos(a) * 21 + tired * Math.abs(x) * .55; c.strokeStyle = "#4d7a45"; c.lineWidth = 1.8; c.beginPath(); c.moveTo(a * 4, -4); c.quadraticCurveTo(a * 6, -18, x, y); c.stroke(); c.fillStyle = k; c.strokeStyle = INK; c.lineWidth = .8; head(c, x, y); }
  c.strokeStyle = INK; c.lineWidth = 1; c.fillStyle = kind === "jar" ? "#d5e6e8cc" : "#8fa9b0"; c.beginPath(); c.roundRect(-7, -12, 14, 12, 2.4); c.fill(); c.stroke(); c.restore();
}
/* The bottom of a stone: grass, and whatever people have brought. */
function graveside(flowers) {
  const pic = el("canvas", { width: 340, height: 112, className: "graveside", "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2);
  c.strokeStyle = "#5f8a55"; c.lineWidth = 1.6; c.lineCap = "round"; for (let i = 0; i < 34; i++) { const x = 6 + i * 4.8; c.beginPath(); c.moveTo(x, 55); c.lineTo(x + (scatter(i, 2) - .5) * 5, 49 - scatter(i, 7) * 5); c.stroke(); }
  flowers.slice(-5).forEach((f, i, all) => { c.save(); c.translate(85 + (i - (all.length - 1) / 2) * 31, 54); posy(c, f.kind, f.days); c.restore(); }); return pic;
}
const headstone = (s, n) => el("div", { className: `headstone shape${n % 3}`, style: `rotate: ${(scatter(n, 4) - .5) * 3}deg` }, el("h3", {}, s.name), el("div", { className: "years" }, s.years || `${s.born} to ${s.died.split(" ").pop()}`), el("div", { className: "epitaph" }, `${s.words || s.epitaph}.`));
const stoneNumber = (id) => Number(id.replace(/\D/g, "")) || 0;
/* What they looked like, from a photograph. */
function rememberedAs(p) {
  const pic = el("canvas", { width: 240, height: 280, className: "remembered", role: "img", "aria-label": `A picture of ${p.name}` }), c = pic.getContext("2d"); c.scale(2, 2); c.fillStyle = "#5b4030"; c.fillRect(0, 0, 120, 140); c.fillStyle = "#efe4c8"; c.fillRect(7, 7, 106, 126); c.fillStyle = "#c9d3bd"; c.fillRect(15, 15, 90, 110); c.save(); c.beginPath(); c.rect(15, 15, 90, 110); c.clip();
  const mine = state.you; state.you = null; try { bustOf(c, { id: p.id, ...coloursOf(stoneNumber(p.id)), coat: p.coat, hat: p.hat, height: p.height, age: p.age, hobby: "", traits: [], activity: "", seed: .5, x: 0, y: 0, moving: false }, 60, 84, 9); } finally { state.you = mine; } c.restore(); return pic;
}

async function drawChurchyard(who, answer) {
  const yard = await get("churchyard"), one = yard.ours.find(s => s.id === who), up = one && yard.stones.some(s => s.id === who && s.up), entering = tab !== "churchyard" || !answer; tab = "churchyard"; chosen = null; followed = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  if (one && !up) return drawRemembered(one, yard, answer);
  const people = yard.tonight ? await get("people") : [], stones = [...yard.stones].sort((a, b) => (b.id === who) - (a.id === who) || b.up - a.up);
  const graves = stones.map(s => {
    const pick = s.up ? el("select", { "aria-label": `Somebody for ${s.name}` }, el("option", { value: "" }, "Who should come?"), people.filter(p => !p.guest).map(p => el("option", { value: p.id }, p.name))) : null;
    return el("div", { className: "grave" + (s.up ? " up" : "") }, headstone(s, stoneNumber(s.id)), s.rest ? el("div", { className: "quiet" }, s.rest) : null,
      s.up ? [el("p", { className: "says" }, `“${s.says}”`), pick, el("div", { className: "row" }, el("button", { className: "action", onclick: async () => {
        if (!pick.value) return pick.focus(); const r = await post("bring", { stone: s.id, id: pick.value }).catch(() => ({ text: "They had already gone." })); drawChurchyard(s.id, r.text).catch(() => {});
      } }, "Bring them"), el("span", { className: "quiet" }, `${s.tries} ${s.tries === 1 ? "try" : "tries"} left`))] : null);
  });
  const ours = yard.ours.length ? [el("h3", {}, "People you might have known"), el("p", { className: "quiet" }, "Whoever was fondest of them comes up on a Sunday afternoon, with some flowers."), el("div", { className: "graves" }, yard.ours.map(s => el("button", { className: "grave ourgrave", onclick: () => drawChurchyard(s.id).catch(() => {}), "aria-label": `${s.name}. ${s.words}` }, headstone(s, stoneNumber(s.id)), graveside(s.flowers)))), el("h3", {}, "From before anybody can remember")] : null;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The churchyard"),
    el("p", { className: "quiet" }, yard.tonight ? "Some of them are up. Each wants one sort of villager: look people up under People to see what they are like, then come back and bring somebody." : "Mostly quiet. They say it is different on Hallowe'en."),
    answer ? el("p", { className: "answer" }, answer) : null, yard.tonight ? [el("div", { className: "graves" }, graves), ours && ours.slice(0, 3)] : [ours, el("div", { className: "graves" }, graves)]);
}

/* One of them, on a page of their own. */
function drawRemembered(s, yard, answer = "") {
  const send = async (what) => { const got = await post("resting", { who: s.id, ...what }).catch(() => ({ said: "The gate’s stuck. Try it again." })); await drawChurchyard(s.id, got.said); };
  const own = el("input", { type: "text", maxLength: yard.longest, value: s.choices.includes(s.words) ? "" : s.words, "aria-label": "Your own words for the stone", onkeydown: (e) => { if (e.key === "Enter" && own.value.trim()) send({ do: "words", words: own.value }); } }), newest = [...s.flowers].reverse();
  fill(el("button", { className: "link", onclick: () => drawChurchyard().catch(() => {}) }, "The churchyard"), el("h2", { className: "gap" }, s.name), el("p", { className: "quiet" }, `Died on ${s.died}, aged ${s.age}.`),
    el("div", { className: "bystone" }, rememberedAs(s), el("div", { className: "grave" }, headstone(s, stoneNumber(s.id)), graveside(s.flowers))),
    newest.length ? el("p", { className: "quiet" }, newest.slice(0, 3).map(f => `${f.you ? "You" : f.name} came ${f.days === 0 ? "today" : f.days === 1 ? "yesterday" : f.days + " days ago"}.`).join(" ")) : null, answer ? el("p", { className: "answer", role: "status" }, answer) : null,
    yard.you && !s.been ? [el("h3", {}, "Leave some flowers"), el("div", { className: "posies" }, yard.flowers.map(f => { const pic = el("canvas", { width: 96, height: 96, "aria-hidden": "true" }), c = pic.getContext("2d"); c.scale(2, 2); c.translate(24, 45); posy(c, f.key); return el("button", { onclick: () => send({ do: "flowers", kind: f.key }) }, pic, el("span", {}, cap1(f.name))); }))] : null,
    s.said.length ? [el("h3", {}, "What people say"), s.said.map(q => el("div", { className: "line withface remembers" }, q.here ? smallFace({ id: q.who }) : el("i"), el("div", {}, el("p", {}, q.text), el("p", { className: "quiet" }, q.here ? link({ id: q.who, name: q.name }) : q.name))))] : null,
    yard.you ? el("details", { className: "gap" }, el("summary", {}, "What it says on the stone"), el("p", {}, "Nobody could agree, so they’ve asked you."), el("div", { className: "bcardwords" }, s.choices.map(t => el("button", { "aria-pressed": String(t === s.words), onclick: () => send({ do: "words", words: t }) }, t + "."))), el("p", {}, "Or something of your own:"), el("div", { className: "row" }, own, el("button", { className: "action", onclick: () => own.value.trim() ? send({ do: "words", words: own.value }) : own.focus() }, "Tell the mason"))) : null,
    el("p", { className: "gap" }, el("button", { className: "link", onclick: () => drawLives(s.id).catch(() => {}) }, "The story of their life")));
}
