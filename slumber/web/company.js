/* Somebody to tea. Their eyes are the only thing in the room worth listening to. The rules are in slumber/company.py. */
"use strict";

const PARLOUR = { w: 372, h: 232, floor: 158 };
/* Where everything is, for looking at, with their head at 186, 92. */
const LOOKED_AT = { cake: [262, 176], pot: [104, 176], fire: [312, 138], window: [82, 62], picture: [246, 46], door: [16, 100], clock: [321, 72] };
const GLANCE = 1150, BREATHER = 1700;          // how long each look lasts, and how long before they start again

function teaTable(c, r, now) {
  c.fillStyle = "rgba(30,25,20,.2)"; c.beginPath(); c.ellipse(186, 226, 150, 7, 0, 0, 7); c.fill();
  c.beginPath(); c.ellipse(186, 197, 146, 17, 0, 0, 7); c.fillStyle = "#f7f1e0"; c.fill(); c.stroke(); r.poly("#efe6cf", [40, 197], [48, 236], [324, 236], [332, 197]); c.fillStyle = "#f7f1e0"; c.beginPath(); c.ellipse(186, 197, 146, 17, 0, 0, 7); c.fill(); c.stroke();
  c.strokeStyle = "#c4553f66"; c.lineWidth = 2; c.beginPath(); c.ellipse(186, 197, 134, 13, 0, 0, 7); c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.6;
  // The pot, in its cosy
  c.lineWidth = 5; c.beginPath(); c.moveTo(84, 188); c.quadraticCurveTo(70, 186, 68, 172); c.stroke(); c.strokeStyle = "#3d6690"; c.lineWidth = 2.6; c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.6; c.beginPath(); c.arc(127, 184, 8, -1.4, 1.5); c.stroke();
  c.fillStyle = "#3d6690"; c.beginPath(); c.ellipse(104, 185, 23, 15, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#e0ae4d"; c.fillRect(82.5, 181, 43, 5); r.disc(104, 168, 3.6, "#c4553f"); steam(c, 66, 168);
  // The cake, with what has gone from it
  r.box(256, 196, 12, 6, "#dfe8e4"); c.fillStyle = "#dfe8e4"; c.beginPath(); c.ellipse(262, 194, 32, 6, 0, 0, 7); c.fill(); c.stroke(); r.box(239, 175, 46, 9, "#dba55c"); r.box(239, 184, 46, 3.5, "#b8404a"); r.box(239, 187, 46, 6, "#dba55c"); c.fillStyle = "#fffaf0"; c.beginPath(); c.ellipse(262, 175, 23, 4.5, 0, 0, 7); c.fill(); c.stroke();
  // Their cup
  c.fillStyle = "#fffaf0"; c.beginPath(); c.ellipse(186, 205, 19, 4.6, 0, 0, 7); c.fill(); c.stroke(); c.beginPath(); c.moveTo(174, 190); c.quadraticCurveTo(176, 205, 186, 205); c.quadraticCurveTo(196, 205, 198, 190); c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.arc(199, 195, 4, -1.4, 1.6); c.stroke(); c.fillStyle = "#a9713f"; c.beginPath(); c.ellipse(186, 190, 12, 2.6, 0, 0, 7); c.fill(); c.stroke(); steam(c, 186 + (calm ? 0 : Math.sin(now / 900)), 186);
}
function frontDoor(c, r) {
  const f = PARLOUR.floor; r.box(-6, 48, 42, f - 48, "#f1e8d2"); r.box(-2, 53, 33, f - 53, "#3f6b57"); r.box(4, 60, 21, 34, "#4d7d67"); r.box(4, 102, 21, 44, "#4d7d67"); r.disc(26, 106, 2.4, "#e0ae4d");
  c.fillStyle = "#26201c"; c.fillRect(31, 54, 3.4, f - 54);               // it doesn't quite shut
}
/* The guest, from the table up. Which way the eyes go is a direction, not a place. */
function inTheChair(c, r, guest, toward) {
  const f = sitter({ ...guest, activity: "", inside: "" }), k = 5.4 * ({ short: .92, tall: 1.06 }[guest.height] || 1); f.dog = "";
  r.box(140, 84, 92, 112, "#8a6240"); r.box(146, 90, 80, 100, "#a87c50"); c.save(); c.translate(186, 92 + 13.8 * k); const was = f.height; f.height = "middling"; figureOn(c, f, k / 1.15); f.height = was; c.restore(); r.poly(world.coats[guest.coat], [164, 140], [208, 140], [216, 196], [156, 196]);
  const dx = toward ? toward[0] - 186 : 0, dy = toward ? toward[1] - 94 : 30, far = Math.hypot(dx, dy), turn = [dx / far, dy / far];
  c.save(); c.translate(186 + turn[0] * 1.6, 93.5); c.lineWidth = 1.2; for (const s of [-1, 1]) { r.disc(s * 5.8, 0, 4.4, "#fffdf6"); c.fillStyle = INK; c.beginPath(); c.arc(s * 5.8 + turn[0] * 2.2, turn[1] * 2.2, 2.1, 0, 7); c.fill(); } c.beginPath(); c.moveTo(-3.4, 8.6); c.quadraticCurveTo(0, 10.4, 3.4, 8.6); c.stroke(); c.restore();
  // Both hands round the cup, from which nothing can be learned
  for (const s of [-1, 1]) { c.strokeStyle = INK; c.lineWidth = 11; c.beginPath(); c.moveTo(186 + s * 17, 122); c.quadraticCurveTo(186 + s * 36, 158, 186 + s * 15, 190); c.stroke(); c.strokeStyle = world.coats[guest.coat]; c.lineWidth = 8; c.stroke(); c.strokeStyle = INK; c.lineWidth = 1.6; }
}
function parlour(d, looking) {
  const pic = el("canvas", { width: PARLOUR.w * 2, height: PARLOUR.h * 2, className: "bench parlour", role: "img", "aria-label": d.on ? `${d.guest.name}, in your front room, behind a cup of tea. Use the button for what they are looking at.` : "Your front room, with the table laid" }), c = pic.getContext("2d"), r = new Room(pic, null), began = performance.now(), look = state.cottage.room;
  const laid = d.on ? d.game.looks : [], round = laid.length * GLANCE + BREATHER;
  requestAnimationFrame(function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; if (!state.cottage) return;
    c.setTransform(2, 0, 0, 2, 0, 0); c.lineWidth = 1.6; c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK; const { w, h, floor: f } = PARLOUR;
    wallpaper(c, look, 0, 0, w, f); c.fillStyle = DECOR.floor[look.floor]; c.fillRect(0, f, w, h - f); r.box(-2, f - 7, w + 4, 7, "#f1e8d2"); frontDoor(c, r); r.window(58, 36, 48, 50); r.curtains(58, 36, DECOR.curtains[look.curtains], 48, 50); onTheWall(c, r, look.picture, 226, 30, state.cottage.me); c.lineWidth = 1.6; c.strokeStyle = INK;
    c.save(); c.translate(0, f - ROOM.floor); r.fire(288, true); c.restore();
    if (d.on) { const at = Math.max(0, now - began - 700) % round, i = Math.floor(at / GLANCE); looking.now = now - began < 700 ? "" : laid[i] || ""; inTheChair(c, r, d.guest, LOOKED_AT[looking.now]); } else { r.box(140, 84, 92, 112, "#8a6240"); r.box(146, 90, 80, 100, "#a87c50"); }
    teaTable(c, r, now); const dark = darkness(); if (dark > .1) { c.globalCompositeOperation = "multiply"; c.fillStyle = `rgba(255,214,150,${dark * .35})`; c.fillRect(0, 0, w, h); c.globalCompositeOperation = "source-over"; }
    requestAnimationFrame(paint);
  });
  return pic;
}

let glancesOut = false;
async function askToTea(id) { const got = await post("company", { do: "ask", who: id }).catch(() => ({ ok: false, said: "They didn’t hear you. Try again." })); if (got.ok && sound.on && sound.audio) sound.clack(); return drawCompany(got.said); }
async function drawCompany(said = "") {
  const d = await get("company"), entering = tab !== "company"; tab = "company"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Somebody to tea")];
  if (!d.here || !state.cottage) return fill(head, el("p", {}, d.away ? "You are away, staying in somebody else’s village. You are the one who has to be got rid of." : "If you lived here, you could ask people to tea, and then find out how to make them go home."), d.away ? null : el("button", { className: "action", onclick: () => drawYou().catch(() => {}) }, "Move in"));
  const words = said || d.said, says = el("p", { className: "answer", role: "status", hidden: !words }, words);
  const record = d.came ? el("p", { className: "quiet gap" }, `You have had company ${d.came === 1 ? "once" : d.came === 2 ? "twice" : `${d.came} times`}, and ${d.well === d.came ? "it went well" + (d.came > 1 ? " every time" : "") : d.well ? `it went well ${d.well === 1 ? "once" : d.well === 2 ? "twice" : `${d.well} times`}` : "it hasn’t gone well yet"}.`) : null;
  if (d.on) {
    const g = d.game, pic = parlour(d, {}), send = (what) => async () => { for (const b of content.querySelectorAll(".manners button")) b.disabled = true; const got = await post("company", { do: "it", what }).catch(() => ({ ok: false, said: "They didn’t notice. Try again." })); if (tab !== "company") return; if (got.ok && sound.on && sound.audio) sound.clack(); await drawCompany(got.said); };
    const list = el("p", { className: "gap", hidden: !glancesOut }, `${d.guest.first} looks at ${g.looks.map(l => g.names[l]).join(", then ")}. Then it starts again.`), tell = el("button", { className: "link", "aria-expanded": String(glancesOut), onclick: () => { glancesOut = !glancesOut; list.hidden = !glancesOut; tell.setAttribute("aria-expanded", String(glancesOut)); tell.textContent = glancesOut ? "Stop staring" : "Watch them more closely"; } }, glancesOut ? "Stop staring" : "Watch them more closely");
    return fill(head, pic, says, el("blockquote", { className: "noted" }, `“${g.says}”`), el("div", { className: "manners" }, g.things.map(([key, label]) => el("button", { className: "action plain", onclick: send(key) }, label))), el("p", {}, link(d.guest), d.guest.plain ? " generally says what is meant. It saves a good deal of time." : " wants something, and would sooner die than say so. Watch the eyes. They keep going back to it."), tell, list);
  }
  if (d.over) return fill(head, says, d.over === "left" ? el("p", {}, link(d.guest), d.wrong ? ` has gone home. You were wrong ${d.wrong === 1 ? "once" : d.wrong === 2 ? "twice" : `${d.wrong} times`}, and it won’t be mentioned to you.` : " has gone home happy. You got everything right, and nobody said a word about any of it.") : el("p", {}, link(d.guest), " has gone home."),
    d.tale ? [el("p", {}, "But not before saying what the visit was about, from the doorstep, with the coat on:"), el("blockquote", { className: "noted" }, d.tale.text)] : null, el("p", { className: "gap" }, "One of those a day is plenty. You can ask somebody else tomorrow."), record, el("button", { className: "action plain gap", onclick: () => drawYou().catch(() => {}) }, "Your life here"));
  fill(head, el("p", {}, "Nobody here will tell you what they want. They will say that they are quite all right, and look at it. See to whatever they keep looking at, and when it is the clock, let them go."), says, parlour(d, {}), d.why ? el("p", { className: "gap" }, d.why) : [el("h3", { className: "gap" }, "Who would come?"), d.who.map(p => el("div", { className: "line asked" }, facesIn({ who: [p.id] }), el("div", {}, link(p), el("div", { className: "quiet" }, `${p.traits.map(t => t === "nightowl" ? "night owl" : t).join(", ")}. ${p.been ? `Has been ${p.been === 1 ? "once" : p.been === 2 ? "twice" : `${p.been} times`}.` : "Has never been."}`)), el("button", { className: "action small", "aria-label": `Ask ${p.name} to tea`, onclick: () => askToTea(p.id).catch(() => {}) }, "Ask")))], record);
}
