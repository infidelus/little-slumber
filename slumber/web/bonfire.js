/* Bonfire Night: a guy made of other people's clothes, and eight milk bottles with a firework in each. */
"use strict";

/* The guy, sitting down, with his feet at 0, 0. About thirty units high. */
function guyOn(c, g) {
  c.save(); c.lineCap = c.lineJoin = "round"; c.strokeStyle = INK; c.lineWidth = 1;
  c.fillStyle = "rgba(30,30,50,.25)"; c.beginPath(); c.ellipse(1, 1, 12, 3.4, 0, 0, 7); c.fill();
  const straw = (x, y, a) => { c.strokeStyle = "#d9b24c"; c.lineWidth = 1; for (const k of [-.5, -.2, .1, .45]) { c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a + k) * 4.5, y + Math.sin(a + k) * 4.5); c.stroke(); } c.strokeStyle = INK; };
  // Trousers, which were somebody's best until about 1974.
  for (const s of [-1, 1]) { straw(s * 10, -1, s > 0 ? .1 : 3.04); c.fillStyle = "#6a5a48"; c.beginPath(); c.moveTo(0, -8); c.lineTo(s * 4, -8.5); c.lineTo(s * 10.5, -3.4); c.lineTo(s * 9, .6); c.lineTo(0, -2); c.closePath(); c.fill(); c.stroke(); }
  for (const s of [-1, 1]) { straw(s * 10.5, -8, s > 0 ? .7 : 2.44); c.fillStyle = world.coats[g.coat]; c.beginPath(); c.moveTo(s * 3, -18); c.lineTo(s * 11.4, -10); c.lineTo(s * 9, -6.5); c.lineTo(s * 3.5, -12); c.closePath(); c.fill(); c.stroke(); }
  c.fillStyle = world.coats[g.coat]; c.beginPath(); c.moveTo(-6.2, -4.6); c.lineTo(-4.6, -18.6); c.lineTo(4.6, -18.6); c.lineTo(6.2, -4.6); c.quadraticCurveTo(0, -2.8, -6.2, -4.6); c.fill(); c.stroke();
  c.fillStyle = "#f0dfae"; for (const y of [-7.5, -11, -14.5]) { c.beginPath(); c.arc(0, y, .8, 0, 7); c.fill(); }
  if (g.extra === "tie") { c.fillStyle = "#b8412f"; c.beginPath(); c.moveTo(-1.2, -18.4); c.lineTo(1.2, -18.4); c.lineTo(2, -11); c.lineTo(.2, -9); c.lineTo(-1.6, -11); c.closePath(); c.fill(); c.lineWidth = .7; c.stroke(); }
  c.translate(.6, -24); c.rotate(.1); c.lineWidth = 1; straw(0, 5, 1.57);
  const skin = { sack: "#cdb083", pumpkin: "#e0812e", football: "#f1ede0", pillow: "#f7f5ee" }[g.head]; c.fillStyle = skin; c.beginPath();
  if (g.head === "pumpkin") c.ellipse(0, 0, 7, 5.8, 0, 0, 7); else if (g.head === "pillow") { c.moveTo(-6, 5.5); c.quadraticCurveTo(-4.8, 0, -6.4, -5.6); c.quadraticCurveTo(0, -4.6, 6.4, -5.6); c.quadraticCurveTo(4.8, 0, 6, 5.5); c.quadraticCurveTo(0, 4.4, -6, 5.5); } else if (g.head === "football") c.ellipse(0, .6, 6.2, 5.2, 0, 0, 7); else { c.moveTo(-3, 5.6); c.quadraticCurveTo(-7, 0, -4.6, -5); c.quadraticCurveTo(0, -7, 4.6, -5); c.quadraticCurveTo(7, 0, 3, 5.6); c.closePath(); }
  c.fill(); c.stroke();
  if (g.head === "pumpkin") { c.strokeStyle = "#a9581a"; c.lineWidth = .7; for (const x of [-3.4, 0, 3.4]) { c.beginPath(); c.ellipse(0, 0, Math.abs(x) + .01, 5.6, 0, x < 0 ? 1.57 : -1.57, x < 0 ? 4.71 : 1.57); c.stroke(); } }
  if (g.head === "football") { c.fillStyle = "#39363a"; for (const [x, y] of [[-4.4, -2], [4.3, -1.8], [0, 4.4]]) { c.beginPath(); c.arc(x, y, 1.3, 0, 7); c.fill(); } }
  c.strokeStyle = c.fillStyle = "#2a2018"; c.lineWidth = .9;
  for (const s of [-2.3, 2.3]) { c.beginPath(); if (g.head === "pumpkin") { c.moveTo(s - 1.2, 0); c.lineTo(s, -2); c.lineTo(s + 1.2, 0); c.fill(); } else if (g.head === "sack") { c.moveTo(s - .9, -1.8); c.lineTo(s + .9, -.2); c.moveTo(s + .9, -1.8); c.lineTo(s - .9, -.2); c.stroke(); } else { c.arc(s, -1, .9, 0, 7); c.fill(); } }
  c.beginPath(); c.moveTo(-2.6, 2.6); c.quadraticCurveTo(0, 4.4, 2.8, 2.3); c.stroke();
  if (g.extra === "carrot") { c.fillStyle = "#ee8a34"; c.lineWidth = .7; c.beginPath(); c.moveTo(-.4, -.4); c.lineTo(6.6, 1.1); c.lineTo(-.4, 1.5); c.closePath(); c.fill(); c.stroke(); }
  if (g.extra === "moustache") { c.fillStyle = "#4a3324"; c.beginPath(); c.moveTo(0, .9); c.quadraticCurveTo(-3, -.2, -5, 2.4); c.quadraticCurveTo(-2, 3, 0, 1.9); c.quadraticCurveTo(2, 3, 5, 2.4); c.quadraticCurveTo(3, -.2, 0, .9); c.fill(); }
  if (g.extra === "spectacles") { c.lineWidth = .8; for (const s of [-2.4, 2.4]) { c.fillStyle = "#ffffff77"; c.beginPath(); c.arc(s, -1, 1.9, 0, 7); c.fill(); c.stroke(); } c.beginPath(); c.moveTo(-.5, -1); c.lineTo(.5, -1); c.stroke(); }
  if (g.extra === "scarf") { c.fillStyle = "#3d6690"; c.lineWidth = .8; c.beginPath(); c.roundRect(-4.6, 4.4, 9.4, 3, 1.4); c.fill(); c.stroke(); c.beginPath(); c.roundRect(1.6, 6, 2.8, 7.5, .8); c.fill(); c.stroke(); }
  c.strokeStyle = INK; c.lineWidth = .9;
  if (g.hat === "a bobble hat") { c.fillStyle = "#c4553f"; c.beginPath(); c.arc(0, -3.4, 5.6, Math.PI, 0); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#fff"; c.beginPath(); c.arc(0, -10, 2, 0, 7); c.fill(); c.stroke(); }
  else if (g.hat !== "no hat at all") { const flat = g.hat === "a flat cap"; c.fillStyle = flat ? "#5c5548" : "#dcb964"; c.beginPath(); c.rect(-4.6, -10, 9.2, 5.6); c.fill(); c.stroke(); c.beginPath(); c.rect(flat ? -5.8 : -9, -5.4, flat ? 13 : 18, 2.2); c.fill(); c.stroke(); }
  c.restore();
}

function deckchair(c) { c.save(); c.strokeStyle = "#8a6236"; c.lineWidth = 1.8; c.lineCap = "round"; c.fillStyle = "#c4453a"; c.beginPath(); c.moveTo(-9, -27); c.lineTo(9, -27); c.lineTo(11, -3); c.lineTo(-11, -3); c.closePath(); c.fill(); c.fillStyle = "#f3ead2"; for (const x of [-5.5, 0, 5.5]) c.fillRect(x - 1.2, -27, 2.4, 24); c.beginPath(); c.moveTo(-10, -29); c.lineTo(-12, 1); c.moveTo(10, -29); c.lineTo(12, 1); c.moveTo(-10, -28); c.lineTo(10, -28); c.stroke(); c.restore(); }

/* Where he is on the map: outside the shop, with a tin, until the night itself. */
function guySpot() { const at = state.guy.place; if (at === "shop") { const p = world.places.shop; return [(p.door[0] + 2) * CELL, (p.y + p.h) * CELL + 9]; } const f = world.places.field; return at === "fire" ? [f.x * CELL, f.y * CELL - 12] : [f.x * CELL - 44, f.y * CELL + 16]; }
function guyOnMap() { const [x, y] = guySpot(); pen.save(); pen.translate(x, y); if (state.guy.place === "chair") deckchair(pen); guyOn(pen, state.guy); if (state.guy.place === "shop") { pen.fillStyle = "#a9aeb2"; pen.strokeStyle = INK; pen.lineWidth = .8; pen.fillRect(14, -5, 5, 5.5); pen.strokeRect(14, -5, 5, 5.5); } pen.restore(); }

/* One firework, seen from the field. "u" goes from 0 to 1, and x and y are where its bottle is standing. */
const BANG = { length: 2.7 };
function setOff(c, kind, u, x, y, n, dud) {
  const spark = (X, Y, r, colour, alpha) => { if (alpha <= 0) return; c.globalAlpha = Math.min(1, alpha); c.fillStyle = colour; c.beginPath(); c.arc(X, Y, Math.max(.2, r), 0, 7); c.fill(); }, tau = Math.PI * 2, many = ["#ffc93c", "#ff6b57", "#5cc4ff", "#7ee06f", "#d58bff", "#ff9ed0"], tint = many[n % 6];
  const burst = (X, Y, b, size, colours, rings = 3) => { if (b <= 0 || b >= 1) return; const reach = size * (1 - (1 - b) ** 3), fade = 1 - b, g = c.createRadialGradient(X, Y, 2, X, Y, size * 1.25); g.addColorStop(0, colours[0]); g.addColorStop(1, `${colours[0]}00`); c.globalAlpha = .3 * fade; c.fillStyle = g; c.fillRect(X - size * 1.3, Y - size * 1.3, size * 2.6, size * 2.6);
    // Each spark leaves a little of itself behind.
    for (let ring = 1; ring <= rings; ring++) for (let i = 0; i < 8 * ring; i++) { const a = i / (8 * ring) * tau + ring * .3, far = reach * ring / rings, tint = colours[ring % colours.length]; for (let k = 3; k >= 0; k--) spark(X + Math.cos(a) * far * (1 - k * .07), Y + Math.sin(a) * far * (1 - k * .07) + b * b * (24 - k * 3), (2.7 * fade + .6) * (1 - k * .17), tint, fade * 1.5 * (1 - k * .24)); } };
  const rise = (X, top, t) => { if (t < 1) { const Y = y - (y - top) * (1 - (1 - t) ** 2); for (let i = 0; i < 6; i++) spark(X, Y + i * 5, 1.7 - i * .2, "#ffdf9a", 1 - i / 6); } };
  if (["rain", "rocket", "big"].includes(kind) && !dud) x = kind === "big" ? 186 : Math.max(120, Math.min(252, x));       // these lean towards the middle, so that everybody can see
  c.save();
  if (dud) { for (let i = 0; i < 7; i++) { const t = u * 1.6 - i * .1; if (t > 0 && t < 1) spark(x + Math.sin(i * 3 + t * 3) * 5, y - 8 - t * 26, 2 + t * 5, "#8d8c92", (1 - t) * .5); } spark(x, y - 8, 1.4, "#ff9a4a", 1 - u * 3); c.restore(); return; }
  if (kind === "fountain") for (let i = 0; i < 150; i++) { const t = (u * 3.4 + scatter(i, 9)) % 1, a = (scatter(i, 4) - .5) * 1.5, live = Math.min(1, (1 - u) * 5) * Math.min(1, u * 8); spark(x + a * t * 62, y - 10 - 150 * (t * 1.9 - t * t * 1.5) * (.7 + scatter(i, 6) * .3), 2.2 * (1 - t) + .5, i % 3 ? "#eef3ff" : "#cfe0ff", (1 - t) * live); }
  if (kind === "jack") { const hop = Math.min(5.99, u * 6.6), h = Math.floor(hop), f = hop - h, to = (k) => x + [0, 34, -20, 46, -46, 12, 30][k], X = to(h) + (to(h + 1) - to(h)) * f, Y = y - 6 - Math.sin(f * Math.PI) * 52; for (let i = 0; i < 34; i++) spark(X + (scatter(i, h) - .5) * (16 + f * 44), Y + (scatter(i, h, 3) - .5) * (16 + f * 40), 2.4, many[(i + h) % 6], (1 - f * .7) * Math.min(1, (1 - u) * 8)); }
  if (kind === "wheel") { const Y = y - 76; c.strokeStyle = "#5a4634"; c.lineWidth = 3; c.beginPath(); c.moveTo(x, y); c.lineTo(x, Y); c.stroke(); const live = Math.min(1, (1 - u) * 4) * Math.min(1, u * 6); for (let arm = 0; arm < 4; arm++) for (let i = 0; i < 26; i++) { const a = u * 34 + arm * tau / 4 - i * .1, r = 12 + i * 2; spark(x + Math.cos(a) * r, Y + Math.sin(a) * r + i * i * .03, 3 - i * .09, many[(arm + n) % 6], live * (1.1 - i / 26)); } }
  if (kind === "candle") for (let i = 0; i < 6; i++) { const t = u * 6.6 - i; if (t <= 0 || t > 1.6) continue; const X = x + (i % 2 ? 1 : -1) * t * 14, Y = y - 12 - 138 * (t * 1.25 - t * t * .42); for (let k = 5; k >= 0; k--) { const s = Math.max(0, t - k * .05); spark(x + (i % 2 ? 1 : -1) * s * 14, y - 12 - 138 * (s * 1.25 - s * s * .42), 6 - k * .8, many[i], (1.7 - t) * (1 - k * .16)); } spark(X, Y, 15, many[i], (1.6 - t) * .22); }
  if (kind === "rain") { const top = 62, t = u / .24; rise(x, top, t); if (t > 1) { const b = (u - .24) / .76; for (let i = 0; i < 110; i++) { const a = (i / 110 - .5) * 2.7, far = 118 * (1 - (1 - Math.min(1, b * 1.6)) ** 2); for (let k = 0; k < 3; k++) spark(x + Math.sin(a) * far * (.4 + scatter(i, 2) * .6), top - Math.cos(a) * far * .4 * (1 - b) + b * b * 120 + k * 4 - scatter(i, 5) * 22, 2.1 - k * .45, k ? "#e8a93a" : "#ffe08a", (1 - b) * 1.5 * (1 - k * .25)); } } }
  if (kind === "whistler") { const t = Math.min(1, u / .62), X = x + Math.sin(t * 15) * 26 * t, Y = y - 10 - t * 142; if (t < 1) for (let i = 0; i < 16; i++) { const s = Math.max(0, t - i * .014); spark(x + Math.sin(s * 15) * 26 * s, y - 10 - s * 142, 2.2 - i * .12, i % 2 ? "#ffd1f0" : "#ff8fd0", 1 - i / 16); } else burst(X, Y, (u - .62) / .38, 56, ["#ff8fd0", "#fff0fa"], 2); }
  if (kind === "rocket") { rise(x, 66, u / .3); burst(x, 66, (u - .3) / .7, 84, [tint, "#fff3cf", many[(n + 2) % 6]]); }
  if (kind === "big") { rise(x, 74, u / .2); burst(x, 74, (u - .2) / .62, 96, ["#ffd75a", "#ff6b57", "#fff3cf"], 4); burst(x - 74, 56, (u - .36) / .5, 48, ["#5cc4ff", "#eaf7ff"]); burst(x + 78, 62, (u - .44) / .5, 50, ["#7ee06f", "#f2ffe8"]); burst(x, 40, (u - .54) / .46, 60, ["#d58bff", "#ff9ed0"]); }
  c.globalAlpha = 1; c.restore();
}

const pounds = (p) => p < 100 ? `${p}p` : `£${(p / 100).toFixed(2)}`;

async function drawBonfire(said = "") {
  const d = await get("bonfire"), entering = tab !== "bonfire"; if (!entering && content.querySelector(".guy[data-busy]")) return; tab = "bonfire"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: () => openTab("news") }, "Back"), title = el("h2", { className: "gap" }, "Bonfire Night");
  const history = d.past.length ? [el("h3", { className: "gap" }, "Former guys"), d.past.map(p => el("div", { className: "line" }, `${p.year}: ${p.name}, who ${p.fate === "fire" ? "went on the top" : "had a deckchair"}. ${p.total === null ? "The fireworks looked after themselves." : `The fireworks got ${p.total} out of 24.`}`))] : null;
  if (!d.on) return fill(back, title, el("p", {}, "At the end of October the children make a guy, and sit outside the shop with him, and a tin. On the fifth of November there is a bonfire in the field, and fireworks, if anybody has bought any."), history);
  const field = d.open || d.over || Boolean(d.lit), W = 372, H = 290, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench guy", role: "img", "aria-label": field ? "The field in the dark, with a bonfire, a row of milk bottles, and people looking up" : `${d.name}, the guy, sitting outside the shop with a tin` }), c = pic.getContext("2d");
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said), crowd = [...figures.values()].filter(f => f.age >= 5).slice(0, 10); let show = null;
  const send = async (body) => { const top = content.scrollTop, got = await post("bonfire", body).catch(() => ({ ok: false, said: "Somebody has sat on the box. Try again." })); if (tab === "bonfire") { await drawBonfire(got.said || ""); content.scrollTop = top; } return got; };
  const perform = (list, verdict) => {
    pic.dataset.busy = "yes"; show = { began: performance.now() + 500, list, at: -1, verdict }; says.hidden = false; says.textContent = "Everybody stand back, please. Further than that."; content.scrollTop = 0; for (const b of content.querySelectorAll(".action")) b.disabled = true;
  };
  const light = async () => { const got = await post("bonfire", { do: "light" }).catch(() => ({ ok: false, said: "The match went out. Try again." })); if (!got.ok) { says.hidden = false; says.textContent = got.said; return; } const now = await get("bonfire"); if (pic.isConnected && now.lit) perform(now.lit.show, got.said); };
  const choice = (part, label, options) => el("label", { className: "part" }, label, el("select", { onchange: (e) => send({ do: "dress", part, thing: e.target.value }).catch(() => {}) }, options.map(([key, name]) => el("option", { value: key, selected: key === d.look[part] }, name))));
  const spent = d.plan.reduce((sum, k) => sum + d.fireworks[k].price, 0), left = d.money - spent, closed = d.lit || d.over;
  const about = d.like ? [link(d.like), d.like.seen ? " has already been done, and nobody will pay to see it twice. Try for somebody else." : " is who he looks like. People will pay extra for that, once."] : "He does not look like anybody. People like it better when he does. Whose coat, and whose hat?";
  fill(back, title, pic, says,
    closed ? [d.lit && said === d.lit.verdict ? null : el("p", {}, d.lit ? d.lit.verdict : "It is all over, and somebody is looking for the sticks."), d.lit ? [el("p", {}, `The crowd gave it ${d.lit.total} out of 24.`), el("ol", { className: "display" }, d.lit.show.map(s => el("li", {}, el("b", {}, d.fireworks[s.kind].name), ". ", s.said))), el("button", { className: "action plain", onclick: () => perform(d.lit.show, d.lit.verdict) }, "See them again")] : null] : [
      d.open ? null : [el("h3", { className: "gap" }, d.name), el("p", {}, about), el("div", { className: "wardrobe" }, choice("coat", "Coat", d.coats.map(k => [k, `a ${k} coat`])), choice("hat", "Hat", d.hats.map(h => [h, h])), choice("head", "Head", Object.entries(d.heads)), choice("extra", "And", Object.entries(d.extras))),
        d.last ? el("p", { className: "quiet" }, `The tin was last counted at noon. There was ${pounds(d.last.got)} in it${d.last.new ? `, because he looked like ${d.last.name}` : d.last.name ? `. Everybody had already seen him as ${d.last.name}` : ""}.`) : el("p", { className: "quiet" }, "The tin is counted every day at noon."),
        d.seen.length ? el("p", { className: "quiet" }, "So far he has been ", listed(d.seen), ".") : null,
        el("p", { className: "gap" }, "And on the night?"), el("div", { className: "row" }, [["chair", "Give him a deckchair"], ["fire", "Put him on the top"]].map(([k, name]) => el("button", { className: "action plain", "aria-pressed": d.fate === k, onclick: () => send({ do: "fate", fate: k }).catch(() => {}) }, name)))],
      el("h3", { className: "gap" }, "The fireworks"), el("p", {}, `There is ${pounds(d.money)} in the tin, and ${pounds(left)} of it is not spoken for. There are eight milk bottles. `, el("i", {}, `\u201c${d.advice.said}\u201d`), " says ", link(d.advice), "."),
      d.plan.length ? el("ol", { className: "display" }, d.plan.map((k, i) => el("li", {}, el("b", {}, d.fireworks[k].name), ": ", el("button", { className: "link", "aria-label": `Take out number ${i + 1}, the ${d.fireworks[k].name}`, onclick: () => send({ do: "plan", kinds: d.plan.filter((_, j) => j !== i) }).catch(() => {}) }, "take out"), i ? [", or ", el("button", { className: "link", "aria-label": `Move number ${i + 1}, the ${d.fireworks[k].name}, earlier`, onclick: () => { const p = [...d.plan]; [p[i - 1], p[i]] = [p[i], p[i - 1]]; send({ do: "plan", kinds: p }).catch(() => {}); } }, "earlier")] : null))) : el("p", { className: "quiet" }, "The bottles are all empty."),
      d.open ? el("button", { className: "action", disabled: !d.plan.length, onclick: (e) => { e.target.disabled = true; light().catch(() => {}); } }, "Light the first one") : el("p", { className: "quiet" }, d.night && d.start ? `They can be lit from ${d.start} tonight.` : "They can be lit on the evening of the fifth of November."), d.wet && d.night ? el("p", { className: "quiet" }, "It is wet, and one or two may not go off.") : null,
      el("div", { className: "stock gap" }, Object.entries(d.fireworks).map(([k, f]) => el("button", { className: "action plain", disabled: f.price > left || d.plan.length >= d.most, onclick: () => send({ do: "plan", kinds: [...d.plan, k] }).catch(() => {}) }, el("b", {}, f.name), ` ${pounds(f.price)}`, el("br"), el("span", { className: "small" }, f.note))))], history);
  const bottle = (i) => 78 + i * 31, began = performance.now(), many = show => show ? show.list.length : d.lit ? d.lit.show.length : d.plan.length, base = 214;
  const noise = (kind) => { if (!sound.on || !sound.audio) return; if (kind === "whistler") sound.tone(700, 0, 1.5, .05, 2300); if (["rocket", "rain", "big"].includes(kind)) sound.tone(300, 0, .6, .03, 1100); if (["rocket", "big", "whistler"].includes(kind)) setTimeout(() => sound.bang(), kind === "whistler" ? 1670 : kind === "big" ? 540 : 810); if (kind === "big") for (const t of [980, 1190, 1460]) setTimeout(() => sound.bang(), t); if (kind === "candle") for (let i = 0; i < 6; i++) sound.tone(240 + i * 30, i * .41, .12, .06, 120); };
  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const t = calm ? 0 : now;
    c.setTransform(2, 0, 0, 2, 0, 0);
    if (!field) {
      // The front of the shop, on a cold afternoon.
      c.fillStyle = "#d8c6a4"; c.fillRect(0, 0, W, 204); c.fillStyle = "#cdb992"; for (let y = 0; y < 9; y++) for (let x = 0; x < 14; x++) if (scatter(x, y, 4) > .6) c.fillRect(x * 28 + (y % 2) * 14, y * 23, 26, 21);
      c.fillStyle = "#4d6b58"; c.fillRect(16, 34, 150, 122); c.fillStyle = "#f6e3a6"; c.fillRect(24, 42, 134, 106); c.strokeStyle = "#4d6b58"; c.lineWidth = 4; c.beginPath(); c.moveTo(91, 42); c.lineTo(91, 148); c.stroke(); for (let i = 0; i < 9; i++) { c.fillStyle = ["#a8433a", "#3d6690", "#c99a2e", "#4d7a45"][i % 4]; c.fillRect(31 + i * 14, 128 - (i * 7) % 14, 9, 20 + (i * 7) % 14); } for (let i = 0; i < 9; i++) { c.fillStyle = i % 2 ? "#f3ead2" : "#4d7a45"; c.beginPath(); c.moveTo(10 + i * 18, 16); c.lineTo(28 + i * 18, 16); c.lineTo(28 + i * 18, 40); c.arc(19 + i * 18, 40, 9, 0, Math.PI); c.closePath(); c.fill(); }
      c.fillStyle = "#8d4a35"; c.fillRect(286, 48, 68, 156); c.fillStyle = "#f6e3a6"; c.fillRect(296, 60, 48, 50); c.fillStyle = "#e6c15c"; c.beginPath(); c.arc(342, 132, 3.2, 0, 7); c.fill(); c.fillStyle = "#b6ab98"; c.fillRect(0, 204, W, H); c.strokeStyle = "#9f9482"; c.lineWidth = 1.2; for (let i = 0; i < 8; i++) { c.beginPath(); c.moveTo(i * 58, 204); c.lineTo(i * 70 - 40, H); c.stroke(); }
      c.save(); c.translate(196, 254); c.scale(5, 5); guyOn(c, d.look); c.restore();
      c.save(); c.translate(292, 240); c.fillStyle = "#a9aeb2"; c.strokeStyle = INK; c.lineWidth = 2; c.fillRect(-15, -32, 30, 36); c.strokeRect(-15, -32, 30, 36); c.fillStyle = "#7f868b"; c.beginPath(); c.ellipse(0, -32, 15, 4, 0, 0, 7); c.fill(); c.stroke(); c.restore(); c.save(); c.translate(82, 226); c.rotate(-.08); c.fillStyle = "#caa873"; c.strokeStyle = INK; c.lineWidth = 1.5; c.fillRect(-56, -26, 104, 52); c.strokeRect(-56, -26, 104, 52); c.fillStyle = INK; c.textAlign = "center"; c.font = "16px Fell, Georgia, serif"; c.fillText("PENNY FOR", -4, -4); c.fillText("THE GUY", -4, 16); c.restore();
    } else {
      const sky = c.createLinearGradient(0, 0, 0, 220); sky.addColorStop(0, "#0e1530"); sky.addColorStop(1, "#33395c"); c.fillStyle = sky; c.fillRect(0, 0, W, H); c.fillStyle = "#e9e4cf"; for (let i = 0; i < 34; i++) { c.globalAlpha = .6; c.fillRect(scatter(i, 1) * W, scatter(i, 2) * 130, 1.3, 1.3); } c.globalAlpha = 1;
      c.fillStyle = "#1b2438"; c.beginPath(); c.moveTo(0, 186); c.quadraticCurveTo(90, 168, 190, 184); c.quadraticCurveTo(290, 196, W, 176); c.lineTo(W, H); c.lineTo(0, H); c.fill(); c.fillStyle = "#26352f"; c.fillRect(0, 205, W, H);
      const burning = !d.over, fx = 34, fy = 226; if (burning) { const g = c.createRadialGradient(fx, fy - 20, 6, fx, fy - 20, 120); g.addColorStop(0, "#ff9a3c70"); g.addColorStop(1, "#ff9a3c00"); c.fillStyle = g; c.fillRect(-90, 90, 260, 200); }
      c.strokeStyle = "#5a4030"; c.lineWidth = 5; c.lineCap = "round"; for (const x of [-26, -13, 0, 13, 26]) { c.beginPath(); c.moveTo(fx + x, fy); c.lineTo(fx - x * .25, fy - 38); c.stroke(); }
      if (d.fate === "fire" && burning && !d.lit) { c.save(); c.translate(fx, fy - 30); c.scale(1.5, 1.5); guyOn(c, d.look); c.restore(); }
      if (burning) for (let i = 0; i < 26; i++) { const u = (t / 1100 + i / 26) % 1; c.globalAlpha = (1 - u) * .85; c.fillStyle = ["#f6c945", "#ef8b32", "#d9532c"][i % 3]; c.beginPath(); c.arc(fx + Math.sin(i * 5 + u * 4) * 19 * (1 - u * .5), fy - 4 - u * 74, 11 * (1 - u) + 1.4, 0, 7); c.fill(); } c.globalAlpha = 1;
      if (d.fate !== "fire") { c.save(); c.translate(343, 258); c.scale(1.55, 1.55); deckchair(c); guyOn(c, d.look); c.restore(); }
      for (let i = 0; i < many(show); i++) { const gone = show ? i <= show.at : d.lit; c.fillStyle = "#dfe9ec66"; c.strokeStyle = "#dfe9ec"; c.lineWidth = 1; c.beginPath(); c.roundRect(bottle(i) - 4, base - 12, 8, 13, 2); c.fill(); c.stroke(); if (!gone) { c.fillStyle = ["#c4453a", "#3d6690", "#c99a2e", "#7ea35a"][i % 4]; c.fillRect(bottle(i) - 2, base - 24, 4, 14); } }
      if (show) {
        const u = (now - show.began) / 1000 / BANG.length, at = Math.floor(u);
        if (at >= 0 && at < show.list.length) { if (at !== show.at) { show.at = at; const s = show.list[at]; if (!s.dud) noise(s.kind); } const s = show.list[at], part = calm ? .55 : u - at; setOff(c, s.kind, part, bottle(at), base - 12, at, s.dud); if (u - at > .42 && says.dataset.n !== String(at)) { says.dataset.n = at; says.textContent = `${d.fireworks[s.kind].name}. ${s.said}`; } }
        if (u > show.list.length + .3) { const v = show.verdict; show = null; delete pic.dataset.busy; drawBonfire(v).catch(() => {}); return; }
      }
      const old = pen, wow = show && show.at >= 0 && !show.list[show.at].dud ? show.list[show.at].liked : 0; pen = c; try { crowd.forEach((f, i) => { const hop = wow > 1 && !calm ? Math.abs(Math.sin(now / 150 + i * 1.3)) * wow * 1.7 : 0; c.save(); c.translate(62 + i * 28, 280 - (i % 2) * 9 - hop); c.scale(1.65, 1.65); drawFigure({ ...f, x: 0, y: 0, moving: false, dog: "" }, now); c.restore(); }); } finally { pen = old; }
    }
    requestAnimationFrame(paint);
  })(began);
}
