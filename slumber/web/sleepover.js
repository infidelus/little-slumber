/* The sleepover: six sleeping bags on the floor of the hall, and who's only pretending. Who it is comes from slumber/sleepover.py. */
"use strict";

let dozing = { key: "", who: new Set(), words: false }, dozeRun = 0;
const DOZEBAGS = ["#b84f3c", "#3d6690", "#5c8a5a", "#c9973a", "#7d5487", "#3f8581"];
/* One of them, seen from above, with the middle of the head at 0, 0. Everybody does whatever it is for a moment, and then it's a while before they do it again. */
function dozer(c, one, n, t, over) {
  const k = { ...capKit(c), c }, f = { ...(one.id && figures.get(one.id) || { ...faceOf(one.look || 1), coat: "blue", age: 8, height: "short" }), hat: "no hat at all", bare: true }, how = calm && !over ? "" : one.doing, beat = (t / 1000 + scatter(n, 4, 21) * 6) % 5.5, now = beat < 1, part = Math.sin(Math.min(1, beat) * Math.PI);
  const quick = how === "scowl" ? 1.5 : 3.6, breath = how === "still" ? 0 : Math.sin(t / 1000 * Math.PI * 2 / quick + n) * (how === "scowl" ? 3 : 5), neat = how === "straight", lean = neat ? 0 : (scatter(n, 1, 9) - .5) * .5 + (how === "turn" ? Math.sin(t / 1000 * .9 + n) * .22 : 0);
  k.box("#e9e2cf", -46, -42, 92, 70, 20, 3);
  // The sleeping bag goes up and down.
  c.save(); c.translate(0, 44); c.rotate(neat ? 0 : (scatter(n, 2, 9) - .5) * .1); const w = 46 + breath * .6; k.go(DOZEBAGS[n], () => { c.moveTo(-w, 0); c.bezierCurveTo(-w - 6, 60, -40, 190, -30, 214); c.quadraticCurveTo(0, 234, 30, 214); c.bezierCurveTo(40, 190, w + 6, 60, w, 0); c.quadraticCurveTo(0, -12 - breath, -w, 0); c.closePath(); }, 3);
  c.strokeStyle = "#ffffff55"; c.lineWidth = 3; for (const y of [52, 96, 140]) { c.beginPath(); c.moveTo(-w + y * .06, y); c.quadraticCurveTo(0, y - 10 - breath, w - y * .06, y); c.stroke(); } k.go(neat ? "#fffdf5" : "#efe3c8", () => { c.moveTo(-w - 1, -4); c.quadraticCurveTo(0, -18 - breath, w + 1, -4); c.lineTo(w, 16); c.quadraticCurveTo(0, 4 - breath, -w, 16); c.closePath(); }, 3);
  if (neat) for (const s of [-1, 1]) k.oval(f.skin, s * 13, 12, 10, 8, 0, 2.5);
  if (how === "toes") { const wave = Math.sin(t / 110) * part * 7; for (const s of [-1, 1]) k.oval(DOZEBAGS[n], s * 13 + wave, 212 - (now ? 8 * part : 0), 13, 15 + (now ? 7 * part : 0), 0, 3); }
  if (how === "torch" && now) { const g = c.createRadialGradient(0, 90, 6, 0, 90, 74); g.addColorStop(0, `rgba(255,244,170,${.95 * part})`); g.addColorStop(1, "rgba(255,236,140,0)"); c.fillStyle = g; c.fillRect(-48, 10, 96, 170); } c.restore();
  if (how === "bear") { k.oval("#a87442", 44, 40, 15, 19, .2, 3); k.oval("#a87442", 48, 16, 14, 13, .2, 3); for (const s of [-10, 10]) k.oval("#a87442", 48 + s, 5, 5, 5, 0, 2.5); k.oval(INK, 44, 15, 2, 2, 0, 0); k.oval(INK, 53, 16, 2, 2, 0, 0); k.oval(f.skin, 32, 36, 10, 8, 0, 2.5); }
  c.rotate(lean); const open = how === "stare" ? now : how === "peek" && beat < .45, one_eye = how === "wink" && beat < .8; winkFace(c, f, 0, 0, how === "stare" ? [0, -.6] : [.2, .5], open ? 0 : one_eye ? 2 : 1, 0); k.oval(f.skin, 0, 20, 14, 8, 0, 0);
  // The mouth says a good deal.
  if (how === "smile") k.curve(-12, 15, 0, 30, 12, 15, 3); else if (how === "whisper" && now) k.oval("#7a2f24", 0, 20, 5, 1.5 + Math.abs(Math.sin(t / 90)) * 4, 0, 2); else if (how === "says" && now) k.oval("#7a2f24", 0, 20, 6, 2 + Math.abs(Math.sin(t / 120)) * 4, 0, 2); else if (how === "scowl") { k.curve(-9, 23, 0, 15, 9, 23, 3); k.line([[-22, -12], [-7, -6]], 3); k.line([[22, -12], [7, -6]], 3); } else if (how === "dribble" || how === "rumble" || how === "snore") { k.oval("#7a2f24", 0, 20, 5, 4 + Math.max(0, breath) * .5, 0, 2); if (how === "dribble") k.oval("#a9d3e4", 9, 27 + (beat % 3) * 2, 3, 4 + (beat % 3), 0, 1.5); } else k.line([[-5, 20], [5, 20]], 3); c.rotate(-lean);
  c.fillStyle = "#fffdf5"; c.textAlign = "center"; c.font = "700 27px Alegreya";
  if (how === "snore") { const tick = t / 1000 % 1.4; c.globalAlpha = tick < .9 ? 1 : 0; for (let i = 0; i < 3; i++) c.fillText("Z", 6 + i * 21, -46 - i * 13); c.globalAlpha = 1; } else if (how === "rumble") { const at = (t / 1000 + n) % 6.5; if (at < 2.2) { c.globalAlpha = 1 - at / 2.2; c.font = "700 22px Alegreya"; c.fillText("z", 20 + at * 12, -40 - at * 12); c.fillText("z", 8 + at * 9, -46 - at * 5); c.globalAlpha = 1; } }
  if (how === "says" && beat < 1.6) { k.box("#fffdf5", -58, -92, 116, 32, 12, 2.5); c.fillStyle = INK; c.font = "italic 23px Fell"; c.fillText("I’m asleep", 0, -69); }
}
const DOZEAT = (n) => 64 + n * 123;
function dozeScene(pic, beds, t, picked, last) {
  const c = pic.getContext("2d"); c.setTransform(2, 0, 0, 2, 0, 0); c.lineCap = c.lineJoin = "round"; c.fillStyle = "#7d6a55"; c.fillRect(0, 0, 744, 430); c.strokeStyle = "#6a5947"; c.lineWidth = 2; for (let y = 22; y < 430; y += 46) { c.beginPath(); c.moveTo(0, y); c.lineTo(744, y); c.stroke(); for (let x = (y * 7) % 190; x < 744; x += 190) { c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + 46); c.stroke(); } }
  // The light from the door, which is open about as far as you are wide.
  c.fillStyle = "#ffe7a51f"; c.beginPath(); c.moveTo(320, 430); c.lineTo(424, 430); c.lineTo(660, 0); c.lineTo(90, 0); c.closePath(); c.fill();
  beds.forEach((one, n) => { c.save(); c.translate(DOZEAT(n), 128 + (n % 2) * 26); dozer(c, one, n, t, false); c.restore(); }); c.fillStyle = "#16224438"; c.fillRect(0, 0, 744, 430);
  beds.forEach((one, n) => { if (!picked.has(n)) return; c.strokeStyle = "#f0c94e"; c.lineWidth = 5; c.beginPath(); c.ellipse(DOZEAT(n), 128 + (n % 2) * 26, 54, 56, 0, 0, 7); c.stroke(); });
}

async function drawSleepover(said = "") {
  const d = await get("sleepover"), entering = tab !== "sleepover"; tab = "sleepover"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const n = d.now, run = ++dozeRun, word = (k) => NUMBERED[k] || String(k), head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The sleepover")]; let busy = false;
  const act = async (body) => { if (busy) return; busy = true; const got = await post("sleepover", body).catch(() => ({ ok: false, said: "The door creaked. Try that again." })); busy = false; if (tab !== "sleepover" || run !== dozeRun) return; await drawSleepover(got.ok ? "" : got.said); content.scrollTop = 0; };
  const record = el("p", { className: "quiet gap" }, d.good ? `${cap1(word(d.good))} ${d.good === 1 ? "night has" : "nights have"} gone well. ` : "", d.star ? "There’s a gold star for it." : `There’s a gold star for ${word(d.need)} nights when you only had to look in ${d.quick === 2 ? "twice" : `${word(d.quick)} times`}, or once.`);
  const known = d.known.length ? [el("h3", { className: "gap" }, "How they pretend"), d.known.map(p => el("div", { className: "line withface" }, facesIn({ who: [p.id] }), el("div", {}, link({ id: p.id, name: p.first }), ` ${p.how.join(", and ")}.`)))] : null, trouble = said ? el("p", { className: "answer", role: "status" }, said) : null;
  const start = (words) => d.ready ? el("button", { className: "action", onclick: () => act({ do: "begin" }) }, words) : el("span", { className: "quiet" }, "Everybody has gone home for some sleep. There could be another one tomorrow.");
  if (!n) return fill(head, trouble, el("p", {}, "There are six sleeping bags on the floor of the hall, and you’re in charge. Every time that you open the door, they’re all asleep."), el("p", { className: "gap" }, el("b", {}, "They aren’t, though."), " Some of them are pretending. Watch for long enough, and you’ll be able to tell which."), el("p", { className: "gap" }, start("Open the door, quietly")), known, record);
  const key = `${world.seed} ${n.number} ${n.looks}`; if (dozing.key !== key) dozing = { key, who: new Set(), words: dozing.words }; const who = dozing.who;
  const pic = el("canvas", { width: 1488, height: 860, className: "dozepic", role: "img", "aria-label": `Six sleeping bags in a row: ${allOf(n.beds.map(b => b.first))}.` }), began = performance.now(), font = Promise.all(["italic 23px Fell", "700 27px Alegreya"].map(f => document.fonts.load(f))).catch(() => {});
  font.then(() => (function paint(t) { if (!pic.isConnected && t - began > 1000 || run !== dozeRun) return; dozeScene(pic, n.beds, calm ? 0 : t, who); if (!calm) requestAnimationFrame(paint); })(performance.now()));
  const so = n.said.length ? el("div", { className: "answer", role: "status" }, n.said.map(line => el("p", {}, line))) : null;
  if (n.over) return fill(head, pic, so, el("p", { className: "gap" }, start("Another night")), known, record);
  const names = el("div", { className: "dozenames", role: "group", "aria-label": "Who’s awake?" }, n.beds.map((b, i) => el("button", { onclick: () => pick(i) }, b.first))), go = el("button", { className: "action", onclick: () => act({ do: "point", number: n.number, looks: n.looks, who: [...who].sort() }) });
  const show = () => { [...names.children].forEach((b, i) => b.setAttribute("aria-pressed", String(who.has(i)))); go.disabled = !who.size; go.textContent = who.size ? `I can see you, ${allOf([...who].sort().map(i => n.beds[i].first))}` : "I can see you"; if (calm) dozeScene(pic, n.beds, 0, who); }, pick = (i) => { if (who.has(i)) who.delete(i); else who.add(i); if (sound.on && sound.audio) sound.tone(1200, 0, .04, .02, undefined, "triangle"); show(); };
  pic.onclick = (e) => { const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 744; pick(Math.max(0, Math.min(5, Math.round((x - 64) / 123)))); };
  const words = el("details", { className: "gap", open: calm || dozing.words }, el("summary", {}, "Describe what they’re doing"), n.beds.map(b => el("p", { className: "line" }, b.says))); words.ontoggle = () => { dozing.words = words.open; };
  show(); fill(head, trouble, so, pic, names, el("p", {}, "Who’s awake? ", el("span", { className: "quiet" }, n.looks ? `You’ve looked in ${n.looks === 1 ? "once" : n.looks === 2 ? "twice" : `${word(n.looks)} times`}.` : "Stand still for a bit, and watch.")), el("p", { className: "gap" }, go), words, theTrick("Count to ten before you decide. Most of them can only keep it up for about five seconds.", "People who are really asleep snore when they feel like it. Nobody really snores in time.", "Being asleep isn’t tidy, and it isn’t perfectly still."), known, record);
}
