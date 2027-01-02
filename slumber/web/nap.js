/* Having a nap: the page to choose from, the bedroom while you are asleep, and being woken up. The sleeping itself is done by server.py. */
"use strict";

const NAPS = { morning: "In the morning", evening: "When the pub fills up" };
let bedroom = null, napFor = "";
const lieDown = async (until) => { napFor = tab; const got = await post("nap", { do: "sleep", until }).catch(() => ({ ok: false })); if (got.ok) { await update().catch(() => {}); napping(); } };
const napDays = (n) => n === 1 ? "one day" : `${n} days`;

async function drawNap() {
  const d = await get("nap"), entering = tab !== "nap"; tab = "nap"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const row = ({ key, days, at, date }) => { const card = anyNotice(key), when = NAPS[key] ? `${at}${days ? ", tomorrow" : ", today"}` : days === null ? date : days === 0 ? `Later today, at ${at}` : days < 2 ? `Tomorrow, at ${at}` : `In ${days} days`;
    return el("div", { className: NAPS[key] ? "line dated" : "line napday" }, NAPS[key] ? null : EMBLEMS.has(key) ? EMBLEMS.draw(key) : el("i"), el("button", { className: "link", onclick: () => lieDown(key) }, NAPS[key] || card[1]), el("span", { className: "quiet" }, when)); };
  const soon = d.choices.filter(c => NAPS[c.key]), rest = d.choices.filter(c => !NAPS[c.key] && c.days !== null), secret = d.choices.filter(c => c.days === null);
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Have a nap"), el("p", {}, "Nobody expects you to sit up for the fete. Say when you would like to be woken, and somebody will see to it. The village will carry on without you, and you can get up early if you like."),
    el("h3", { className: "gap" }, "Wake me"), soon.map(row), el("h3", { className: "gap" }, "Wake me in time for"), rest.map(row), secret.length ? [el("h3", { className: "gap" }, "Wake me when it happens"), el("p", { className: "quiet" }, "Nobody knows what day these will be."), secret.map(row)] : null,
    d.shut.length ? [el("h3", { className: "gap" }, "Wake me when I can have a go at"), el("p", { className: "quiet" }, "These aren’t open at the moment. It says on the right when they might be."), d.shut.map(({ key, when }) => el("div", { className: "line napday" }, EMBLEMS.has(key) ? EMBLEMS.draw(key) : el("i"), el("button", { className: "link", onclick: () => lieDown(key) }, anyNotice(key)[1]), el("span", { className: "quiet" }, when)))] : null);
}

/* Some pages are about something that is months away, or shut until the morning. Offer to sleep until then. */
const YEARLY = () => ANNUALS.map(([key]) => key);
/* The same ones as in nap.py: some only shut at night, and some come and go. */
const SHUT_AT_NIGHT = ["hideseek", "marsh", "walling", "sheep", "darts", "dominoes", "crib", "hapenny", "forecast"], COME_AND_GO = ["conkers", "snails", "sweeping", "mole", "rainbow", "fog", "leaks", "kite", "sticks", "stars", "bells", "desk", "counter", "spy", "marking", "bees", "exchange"];
function putOffer(box) { const below = content.querySelector(".belownap, .meanwhile"); if (below) below.before(box); else content.append(box); }
function offerNap() {
  const here = tab, first = content.firstElementChild; if (chosen || !first || !(YEARLY().includes(here) || SHUT_AT_NIGHT.includes(here) || COME_AND_GO.includes(here))) return;
  get("nap").then(d => {
    if (tab !== here || content.firstElementChild !== first || content.querySelector(".cannotwait")) return;
    const until = YEARLY().includes(here) ? here : d.waiting[here], c = d.choices.find(one => one.key === until), back = d.shut.find(one => one.key === until);
    if (back) return putOffer(el("div", { className: "cannotwait" }, el("h3", {}, "If you can’t wait"), el("p", {}, "You could have a nap, and somebody will wake you as soon as there is something to do here. ", el("span", { className: "quiet" }, `The card on the noticeboard says “${back.when}”.`)), el("div", { className: "row gap" }, el("button", { className: "action", onclick: () => lieDown(until) }, "Have a nap until then"))));
    if (!c) return;
    // Anybody who would sooner sit and wait finds that the page changes by itself when the time comes.
    if (c.until) { const look = setInterval(() => { if (tab !== here || chosen || content.firstElementChild !== first) clearInterval(look); else if (state.t >= c.until && !state.nap) { clearInterval(look); render(); } }, 400); }
    const nap = (text) => el("button", { className: "action", onclick: () => lieDown(until) }, text), day = until === here && bigDays().find(b => b[3] === here), far = c.days === null || c.days > 14;
    const box = NAPS[until] ? el("div", { className: "row gap" }, nap(until === "morning" ? "Sleep until the morning" : `Have a nap until ${c.at}`))
      : el("div", { className: "cannotwait" }, el("h3", {}, c.days === null || c.days > 1 ? "If you can’t wait" : "In the meantime"), el("p", {}, c.days === null ? `It comes round ${c.date.replace("One", "one")}. You could have a nap, and wake up when it happens.` : c.days === 0 ? "You could have a nap until it is time." : `The next one is on ${c.date}. You could have a nap, and somebody will wake you in time. The village will carry on for ${napDays(c.days)} without you.`.replace("on Tomorrow", "tomorrow")),
        el("div", { className: "row gap" }, nap("Have a nap until then")), far && day ? el("p", { className: "quiet gap" }, `Or ${world.names.village} can be put away safely, and you can `, el("button", { className: "link", onclick: () => foundVillage(day[1], day[2], day[4]) }, "begin another village"), " just in time for it.") : null);
    putOffer(box);
  }).catch(() => {});
}

/* The bedroom. It is always night in here, however fast the days go by, because flickering is not good for anybody. */
const TREES = { spring: [122, 168, 92], summer: [84, 130, 74], autumn: [196, 120, 52], winter: [96, 92, 88] };
function drawBedroom(c, now, look) {
  const W = 372, H = 230, up = 138, still = calm ? 0 : now, breath = Math.sin(still / 900) * 1.6, box = (colour, x, y, w, h) => { c.fillStyle = colour; c.fillRect(x, y, w, h); }, shape = (colour, draw, line = true) => { c.fillStyle = colour; c.beginPath(); draw(); c.fill(); if (line) { c.strokeStyle = INK; c.lineWidth = 2; c.stroke(); } };
  c.setTransform(2, 0, 0, 2, 0, up * 2); c.lineJoin = c.lineCap = "round"; box("#38465e", 0, -up, W, H + up); c.fillStyle = "#41506a"; for (let x = 10; x < W; x += 24) c.fillRect(x, -up, 9, 180 + up); box("#5a4034", 0, 180, W, 50); box("#6d4f40", 0, 176, W, 6);
  // The window, where you can see what time of year it is
  const want = TREES[state.season]; look.tree = look.tree.map((v, i) => v + (want[i] - v) * .03); look.snow += ((state.snow > 1 ? 1 : 0) - look.snow) * .03;
  c.save(); c.beginPath(); c.rect(34, 26, 112, 92); c.clip(); box("#1d2c4c", 34, 26, 112, 92); c.fillStyle = "#f3ead2"; for (let n = 0; n < 16; n++) c.fillRect(36 + scatter(n, 3, 1) * 108, 28 + scatter(n, 5, 2) * 46, 1.4, 1.4); c.beginPath(); c.arc(120, 46, 10, 0, 7); c.fill(); c.fillStyle = "#1d2c4c"; c.beginPath(); c.arc(115, 43, 9, 0, 7); c.fill();
  const night = (rgb, k = .55) => `rgb(${rgb.map(v => Math.round(v * k)).join()})`, ground = [96, 128, 84].map((v, i) => v + ([225, 230, 240][i] - v) * look.snow); shape(night(ground, .6), () => { c.ellipse(90, 132, 90, 38, 0, 0, 7); }, false);
  for (const [x, y, r] of [[56, 88, 13], [82, 94, 10], [128, 92, 14]]) { box("#2a2320", x - 1.5, y, 3, 18); shape(night(look.tree), () => { c.arc(x, y - 3, r, 0, 7); }, false); if (look.snow > .05) { c.globalAlpha = look.snow; shape("#aeb9cc", () => { c.ellipse(x, y - 3 - r * .55, r * .75, r * .4, 0, 0, 7); }, false); c.globalAlpha = 1; } }
  if (look.snow > .3) { c.fillStyle = "#dfe6f2"; for (let n = 0; n < 24; n++) c.fillRect(34 + (scatter(n, 1, 4) * 112 + Math.sin(still / 1400 + n) * 4), 26 + (scatter(n, 2, 5) * 92 + still / 60) % 92, 1.8, 1.8); }
  c.restore(); c.strokeStyle = "#d9cdb0"; c.lineWidth = 5; c.strokeRect(34, 26, 112, 92); c.lineWidth = 3; c.beginPath(); c.moveTo(90, 26); c.lineTo(90, 118); c.moveTo(34, 72); c.lineTo(146, 72); c.stroke();
  for (const [x, way] of [[28, 1], [152, -1]]) shape("#8d4238", () => { c.moveTo(x - 8 * way, 18); c.lineTo(x + 18 * way, 18); c.quadraticCurveTo(x + 14 * way, 76, x + 2 * way, 126); c.lineTo(x - 8 * way, 126); c.closePath(); });
  // The calendar, with the pages going by
  const [, day, month] = state.date.split(" "); box("#f3ead2", 178, 30, 56, 64); box("#a5412f", 178, 30, 56, 15); c.strokeStyle = INK; c.lineWidth = 1.5; c.strokeRect(178, 30, 56, 64); c.textAlign = "center"; c.fillStyle = "#f3ead2"; c.font = "10px Alegreya"; c.fillText(month, 206, 41); c.fillStyle = INK; c.font = "31px Fell"; c.fillText(day, 206, 79);
  // The bed, with somebody in it, and a cat on the end
  shape("#7a5234", () => c.roundRect(262, 78, 92, 106, 12)); shape("#f1ead8", () => c.roundRect(268, 118, 76, 34, 12)); const me = look.me; c.save(); c.translate(306, 128); shape(me.skin, () => c.arc(0, 0, 17, 0, 7)); shape(me.hair, () => { c.arc(0, -2, 17, Math.PI, 0); c.quadraticCurveTo(8, -10, 0, -8); c.quadraticCurveTo(-10, -11, -17, -2); });
  c.strokeStyle = INK; c.lineWidth = 1.8; for (const x of [-6, 6]) { c.beginPath(); c.arc(x, 1, 3, .3, 2.8); c.stroke(); } c.beginPath(); c.arc(0, 9, 1.6 + breath * .5, 0, 7); c.stroke(); c.restore();
  shape("#4c7a68", () => { c.moveTo(118, 206); c.lineTo(118, 172); c.quadraticCurveTo(150, 146 - breath, 250, 142 - breath * 1.6); c.quadraticCurveTo(320, 138 - breath, 352, 150); c.lineTo(352, 206); c.closePath(); }); c.save(); c.clip(); const squares = ["#c98a3c", "#b9584a", "#5d86a8", "#d9cdb0", "#86a05a"]; for (let x = 0; x < 9; x++) for (let y = 0; y < 3; y++) if ((x + y) % 2) box(squares[(x * 2 + y) % 5], 118 + x * 26, 148 + y * 20 - breath * .5, 26, 20); c.restore(); box("#e9dfc6", 262, 146 - breath * .8, 90, 9);
  shape("#7a5234", () => c.roundRect(106, 160, 14, 58, 5)); box("#7a5234", 118, 204, 236, 9); c.strokeStyle = INK; c.lineWidth = 2; c.strokeRect(118, 204, 236, 9);
  c.save(); c.translate(150, 158); const cat = look.cat; shape(cat, () => c.ellipse(0, 0, 25, 13 + breath * .5, 0, 0, 7)); shape(cat, () => { c.moveTo(-26, -6); c.lineTo(-25, -17); c.lineTo(-18, -12); c.lineTo(-12, -17); c.lineTo(-10, -6); c.arc(-18, -3, 9, 0, Math.PI); c.closePath(); }); c.beginPath(); c.arc(-21, -3, 2, .3, 2.8); c.moveTo(-13, -2); c.arc(-15, -3, 2, .3, 2.8); c.stroke(); c.beginPath(); c.moveTo(22, 5); c.quadraticCurveTo(10, 17, -6, 11); c.lineWidth = 5; c.strokeStyle = INK; c.stroke(); c.lineWidth = 2.6; c.strokeStyle = cat; c.stroke(); c.restore();
  // What is going on in their head: sheep to begin with, and then the dream
  const puff = () => { c.beginPath(); c.roundRect(36, -120, 300, 106, 26); for (let n = 0; n < 30; n++) { const along = n < 11 ? [48 + n * 27.6, -118] : n < 15 ? [334, -106 + (n - 11) * 26] : n < 26 ? [324 - (n - 15) * 27.6, -16] : [38, -28 - (n - 26) * 26], r = 13 + (n * 7 % 4) * 1.3 + Math.sin(still / 1300 + n * 2) * 1.1; c.moveTo(along[0] + r, along[1]); c.arc(along[0], along[1], r, 0, 7); } };
  c.save(); c.strokeStyle = INK; for (const [x, y, r] of [[318, 88, 4], [326, 68, 6.5], [330, 40, 10]]) { c.beginPath(); c.arc(x, y + Math.sin(still / 900 + x) * 1.5, r, 0, 7); c.lineWidth = 2; c.stroke(); c.fillStyle = "#dfe6f2"; c.fill(); }
  c.lineWidth = 11; c.strokeStyle = INK; puff(); c.stroke(); c.lineWidth = 7; c.strokeStyle = "#dfe6f2"; c.stroke(); c.clip(); c.translate(20, -134); c.scale(332 / 330, 1.07); if (look.dream) paintDream(c, look.dream, now); if (look.sheep > 0) { c.globalAlpha = look.sheep; countingSheep(c, now - look.began); } c.restore(); c.globalAlpha = 1;
}

/* Shown by update() whenever the village says that you are asleep, even if the page has only just been opened. */
function napping() {
  if (!state.nap || bedroom) return; hushBirds();
  const pic = el("canvas", { width: 744, height: 736, role: "img", "aria-label": "A bedroom at night. Somebody is asleep, and counting sheep. So is the cat." }), c = pic.getContext("2d"), box = el("dialog", { className: "asleep", "aria-label": "Having a nap" }), says = el("p", { className: "news" }), date = el("p", { className: "when" }), bar = el("progress", { max: 1, "aria-label": "How far through the nap you are" }), up = el("button", { className: "action plain", onclick: () => { up.disabled = true; post("nap", { do: "wake" }).catch(() => { up.disabled = false; }); } }, "Get up early");
  const you = state.you && figures.get(state.you), me = you ? { skin: painter.skin ? painter.skin(you) : "#d9a878", hair: "#5b3d2a" } : { skin: "#d9a878", hair: "#5b3d2a" }, look = { began: performance.now(), sheep: 1, dream: null, tree: [...TREES[state.season]], snow: state.snow > 1 ? 1 : 0, me, cat: (state.cats[0] && state.cats[0][3]) || "#c9803c" };
  box.append(pic, date, bar, says, up); document.body.append(box); box.addEventListener("cancel", e => { e.preventDefault(); up.click(); }); bedroom = box; box.showModal(); up.focus(); let told = -1e9;
  (function paint(now) {
    if (bedroom !== box) return; if (!state.nap) return getUp(box);
    if (state.nap.dream && !look.dream) { look.dream = state.nap.dream; pic.setAttribute("aria-label", `A bedroom at night. Somebody is asleep, and dreaming. ${look.dream.text}`); } if (look.dream) look.sheep = Math.max(0, look.sheep - .03);
    drawBedroom(c, now, look); date.textContent = state.date; if (state.nap.part === null) bar.removeAttribute("value"); else bar.value = state.nap.part;
    // One piece of news at a time, and long enough to read it.
    if (now - told > 2600) { const line = news.filter(l => l.kind !== "paper" && l.t > state.t - 4320).sort((a, b) => b.weight - a.weight)[0]; told = now; says.textContent = line ? line.text : ""; }
    requestAnimationFrame(paint);
  })(performance.now());
}
async function getUp(box) {
  bedroom = null; box.close(); box.remove(); const away = await get("welcome").catch(() => null); if (away) return showWelcome(away); render();
}

/* What it says when you are woken. */
function wokenUp(away) {
  const box = $("#welcome"), { key, why, at } = away.nap, card = !NAPS[key] && anyNotice(key), page = card ? card[3] : tab === "nap" ? null : () => render(), go = () => { box.oncancel = null; box.close(); Promise.resolve(page ? page() : openTab("news")).catch(() => {}); };
  const dream = away.nap.dream, write = el("button", { className: "link", onclick: () => { box.oncancel = null; box.close(); drawDreams().catch(() => {}); } }, "It’s in the dream book");
  box.replaceChildren(...[el("h2", {}, "You wake up"), el("p", {}, `${why} It is ${at} on ${state.date}.`), dream ? [el("h3", { className: "gap" }, "What you dreamt"), el("div", { className: "dream" }, dreamPic(dream), el("p", {}, dream.text, " ", write, "."))] : null, away.lines.length ? el("h3", { className: "gap" }, "While you were asleep") : null, ...away.lines.map(l => el("div", { className: "line" }, el("time", {}, l.when), l.text)), away.more ? el("p", { className: "gap quiet" }, away.more === 1 ? "And one smaller matter." : `And ${away.more} smaller matters.`) : "", el("button", { className: "action", onclick: go }, "Get up")].flat().filter(Boolean));
  box.oncancel = (e) => { e.preventDefault(); go(); }; box.showModal(); box.scrollTop = 0; box.querySelector(".action").focus({ preventScroll: true });
}
