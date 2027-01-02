/* The paper round: eight front doors, a bicycle, and three people who have asked for something (see slumber/paperround.py). */
"use strict";

let paperBag = { key: "", order: [] };          // the round so far, as a list of doors
/* From the side, with the ground at 0, and pointing to the right. */
function drawBicycle(c, way, turned) {
  c.save(); c.scale(way < 0 ? -1 : 1, 1); c.lineCap = c.lineJoin = "round"; const line = (k, w, ...p) => { c.strokeStyle = k; c.lineWidth = w; c.beginPath(); p.forEach(([a, b], i) => c[i ? "lineTo" : "moveTo"](a, b)); c.stroke(); }, blob = (x, y, r, k) => { c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = k; c.fill(); c.strokeStyle = INK; c.lineWidth = 1; c.stroke(); };
  for (const x of [-6, 6]) { c.beginPath(); c.arc(x, -4, 4, 0, 7); c.fillStyle = "#fffaf0cc"; c.fill(); c.strokeStyle = INK; c.lineWidth = 1.5; c.stroke(); for (let i = 0; i < 2; i++) { const a = turned + i * Math.PI / 2; line("#6b6257", .6, [x - Math.cos(a) * 3.4, -4 - Math.sin(a) * 3.4], [x + Math.cos(a) * 3.4, -4 + Math.sin(a) * 3.4]); } }
  line("#b8412f", 1.6, [-6, -4], [-2.5, -10], [4, -10], [6, -4]); line("#b8412f", 1.6, [-2.5, -10], [0, -4], [4, -10]); line(INK, 1.2, [4, -10], [4.6, -13], [6, -13]);
  line("#33507a", 2.4, [-2, -12.5], [1.6, -8.5], [Math.cos(turned) * 1.8, -4 + Math.sin(turned) * 1.8]); line("#3f6b63", 4.6, [-2, -13], [.4, -18]); line("#3f6b63", 1.8, [.4, -17.4], [5, -13.4]); c.fillStyle = "#e0a93f"; c.strokeStyle = INK; c.lineWidth = .9; c.beginPath(); c.roundRect(-6.4, -15.5, 5.4, 5, 1); c.fill(); c.stroke(); blob(1.2, -21, 2.8, "#e9bd98"); c.fillStyle = "#7a5030"; c.beginPath(); c.arc(1.2, -21.6, 3, Math.PI, 0); c.lineTo(6, -21.3); c.closePath(); c.fill(); c.restore();
}
/* How somebody is doing for what they asked: 1 if they've got it, -1 if they can't have it now, and 0 if it's too soon to say. */
function paperWish(d, ask, order) {
  const a = order.indexOf(ask.a), b = order.indexOf(ask.b), n = d.doors.length;
  if (ask.how === "early") return a >= 0 ? (a < d.soon ? 1 : -1) : order.length >= d.soon ? -1 : 0; if (ask.how === "late") return a < 0 ? 0 : a >= n - d.late ? 1 : -1;
  if (ask.how === "before") return b < 0 ? 0 : a >= 0 && a < b ? 1 : -1; if (ask.how === "next") return a >= 0 && b === a + 1 ? 1 : b >= 0 || (a >= 0 && order.length > a + 1) ? -1 : 0;
  return a < 0 || b < 0 ? 0 : Math.abs(a - b) > 1 ? 1 : -1;
}

async function drawPaperRound(said = "") {
  const d = await get("paperround"), entering = tab !== "paperround"; tab = "paperround"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const key = `${world.seed} ${d.day} ${d.doors.map(one => one.id).join()}`, letter = (i) => "ABCDEFGH"[i]; if (paperBag.key !== key) paperBag = { key, order: [] }; const order = paperBag.order;
  const pic = el("canvas", { width: PLAN.wide * PLAN.size * 2, height: PLAN.tall * PLAN.size * 2, className: "bench rounds", role: "img", "aria-label": "A plan of the lanes, with a letter on each house that takes a paper. The same houses are on the buttons underneath." }), c = pic.getContext("2d"), under = document.createElement("canvas"); under.width = pic.width; under.height = pic.height; const uc = under.getContext("2d"); uc.scale(2, 2); drawPlan(uc, {});
  const middle = (id) => { const p = world.places[id]; return [(p.x + p.w / 2) * PLAN.size, (p.y - PLAN.top + p.h / 2) * PLAN.size]; }, stops = () => ["shop", ...order, ...(order.length === d.doors.length ? ["shop"] : [])], legs = () => stops().slice(1).map((to, i) => d.ways[`${stops()[i]} ${to}`]), yards = (all) => all.reduce((sum, leg) => sum + leg.length - 1, 0) * d.yards;
  let riding = null, over = "";
  const paint = () => {
    c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(under, 0, 0); c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = c.lineCap = "round";
    for (const [w, k] of [[4.6, "#fffaf0"], [2.6, "#c4453a"]]) { c.strokeStyle = k; c.lineWidth = w; c.beginPath(); for (const leg of legs()) leg.forEach((s, i) => c[i ? "lineTo" : "moveTo"](...planSpot(s))); c.stroke(); }
    const tag = (id, grow, text, back, ink) => { const p = world.places[id], [x, y] = middle(id), w = Math.max(16, p.w * PLAN.size) + grow, h = Math.max(16, p.h * PLAN.size) + grow; c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, 3); c.fillStyle = back; c.fill(); c.strokeStyle = INK; c.lineWidth = 1.5; c.stroke(); c.fillStyle = ink; c.font = `bold ${13 + grow / 3}px system-ui, sans-serif`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(text, x, y + .8); c.textBaseline = "alphabetic"; };
    const [sx, sy] = middle("shop"); c.fillStyle = "#33507a"; c.strokeStyle = INK; c.lineWidth = 1.2; c.beginPath(); c.roundRect(sx - 15, sy - 8, 30, 14, 3); c.fill(); c.stroke(); c.fillStyle = "#fffaf0"; c.font = "bold 10px system-ui, sans-serif"; c.textAlign = "center"; c.fillText("SHOP", sx, sy + 2.6);
    d.doors.forEach((one, i) => { const n = order.indexOf(one.id), done = riding && riding.done.has(one.id); tag(one.id, over === one.id ? 5 : 0, done ? "✓" : n < 0 ? letter(i) : String(n + 1), done ? "#4f7d4c" : n < 0 ? "#f3cf6a" : "#c4453a", n < 0 && !done ? INK : "#fffaf0"); });
    if (riding) { c.save(); c.translate(riding.at[0], riding.at[1] + 4); c.scale(1.25, 1.25); drawBicycle(c, riding.way, riding.turned); c.restore(); }
  };
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said), wishes = el("ul", { className: "wishes" }), houses = el("div", { className: "paperdoors" }), howfar = el("p", { className: "howfar", role: "status" }), buttons = el("div", { className: "row" }), controls = el("div", {}, houses, howfar, buttons);
  const press = (id, focus) => { if (riding) return; const at = order.indexOf(id); if (at < 0) order.push(id); else order.splice(at, 1); says.hidden = true; if (sound.on && sound.audio) sound.clack(); show(focus && id); };
  const show = (focus = "") => {
    const all = legs(), full = order.length === d.doors.length;
    wishes.replaceChildren(...d.asks.map(ask => { const how = paperWish(d, ask, order); return el("li", { className: how > 0 ? "yes" : how < 0 ? "no" : "" }, el("b", { role: "img", "aria-label": how > 0 ? "Yes" : how < 0 ? "Not like that" : "Not yet" }, how > 0 ? "✓" : how < 0 ? "✗" : "•"), el("span", {}, ask.said)); }));
    houses.replaceChildren(...d.doors.map((one, i) => { const n = order.indexOf(one.id), b = el("button", { "aria-pressed": String(n >= 0), onclick: () => press(one.id, true) }, el("b", {}, n < 0 ? letter(i) : String(n + 1)), smallFace({ id: one.person }), el("span", {}, one.who, el("small", {}, one.name))); b.dataset.id = one.id; b.onmouseenter = b.onfocus = () => { if (!riding) { over = one.id; paint(); } }; b.onmouseleave = b.onblur = () => { if (!riding) { over = ""; paint(); } }; return b; }));
    howfar.textContent = !order.length ? "You start at the shop, and the bicycle has to go back there." : full ? `That’s ${yards(all).toLocaleString("en-GB")} yards, and back to the shop.${d.best ? ` Your best today is ${(d.best * d.yards).toLocaleString("en-GB")}.` : ""}` : `${yards(all).toLocaleString("en-GB")} yards so far, and ${d.doors.length - order.length} to go.`;
    const small = (text, does) => el("button", { className: "action plain", disabled: !order.length, onclick: () => { does(); says.hidden = true; show(); (order.length ? buttons.children[text === "Start again" ? 0 : 1] : houses.firstChild).focus({ preventScroll: true }); } }, text);
    buttons.replaceChildren(el("button", { className: "action", disabled: !full, onclick: () => off().catch(() => {}) }, "Off you go"), small("Take one back", () => order.pop()), small("Start again", () => { order.length = 0; })); if (focus) { const b = [...houses.children].find(b => b.dataset.id === focus); if (b) b.focus({ preventScroll: true }); } paint();
  };
  pic.onclick = (e) => { const r = pic.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * PLAN.wide * PLAN.size, y = (e.clientY - r.top) / r.height * PLAN.tall * PLAN.size, near = d.doors.map(one => { const [a, b] = middle(one.id); return [Math.hypot(a - x, b - y), one.id]; }).sort((a, b) => a[0] - b[0])[0]; if (near && near[0] < 20) press(near[1]); };
  const off = async () => {
    if (riding) return; const squares = legs().flatMap((leg, i) => leg.slice(i ? 1 : 0)), ends = []; legs().reduce((sum, leg, i) => { if (i < order.length) ends.push([sum + leg.length - 1, order[i]]); return sum + leg.length - 1; }, 0); over = "";
    riding = { at: planSpot(squares[0]), way: 1, turned: 0, done: new Set() }; const got = await post("paperround", { order: [...order], day: d.day }).catch(() => ({ ok: false, said: "The bicycle has a puncture. Try again." })); if (!pic.isConnected || tab !== "paperround") return;
    if (!got.ok) { riding = null; await drawPaperRound(got.said); return; }
    controls.hidden = true; says.hidden = true; let hurry = calm; const stop = el("button", { className: "action plain" , onclick: () => { hurry = true; } }, "Skip to the end"), below = el("div", { className: "row" }, stop); controls.after(below); pic.scrollIntoView({ block: "nearest" }); const began = performance.now(), last = squares.length - 1;
    while (!hurry) {
      const now = await new Promise(requestAnimationFrame); if (!pic.isConnected || tab !== "paperround") return; const t = Math.max(0, now - began) / 9000 * last; if (t >= last) break; const i = Math.floor(t), a = planSpot(squares[i]), b = planSpot(squares[i + 1]), u = t - i;
      riding.at = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]; if (b[0] !== a[0]) riding.way = Math.sign(b[0] - a[0]); riding.turned = calm ? 0 : t * 1.4; for (const [when, id] of ends) if (t >= when && !riding.done.has(id)) { riding.done.add(id); if (sound.on && sound.audio) sound.rap(); } paint();
    }
    riding = null; if (got.perfect && sound.on && sound.audio) sound.crowd(); await drawPaperRound(got.said); const line = content.querySelector(".answer"); if (line) line.scrollIntoView({ block: "nearest" });
  };
  show();
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The paper round"), el("p", {}, `There are ${NUMBERED[d.doors.length] || d.doors.length} papers in the bag, and the shop has lent you its bicycle. Choose which door to go to first, and which next. `, el("b", {}, "The shorter the better,"), " but some people have asked for something, and pleasing them matters more."),
    wishes, pic, says, controls, d.perfect ? el("p", { className: "quiet gap" }, "You’ve done today’s as well as it can be done. There’ll be a different one tomorrow.") : null,
    el("details", { className: "gap" }, el("summary", {}, "How it works"), el("p", {}, "Press a house on the map, or its button, to put it next on the round. Press it again to take it out. The red line is the way that you’ll go. You can go round as often as you like, and only the shortest one counts."), el("p", {}, `With ${d.doors.length} doors there are ${[...Array(d.doors.length)].reduce((n, _, i) => n * (i + 1), 1).toLocaleString("en-GB")} different ways to do it. It’s a famous puzzle, and people with vans full of parcels still worry about it.`)),
    d.rounds ? el("p", { className: "quiet gap" }, `You’ve done the round on ${d.rounds === 1 ? "one day" : `${d.rounds} days`}, and ${d.rounds === 1 ? (d.stars ? "it was" : "it wasn’t") : d.stars === 0 ? "none of them was" : d.stars === 1 ? "one of them was" : `${d.stars} of them were`} the shortest there is. ${d.stars >= d.star ? "There’s a gold star for that." : `It takes ${NUMBERED[d.star]} for a gold star.`}`) : null);
}
