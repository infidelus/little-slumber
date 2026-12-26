/* The telephone exchange. Who is really wanted is up to exchange.py: all that this end has is the wires. */
"use strict";

const SWITCH = { w: 372, h: 338, top: 60, down: 76, desk: 278 }, holeAt = (i) => ({ x: 50 + (i % 4) * 90.6, y: SWITCH.top + Math.floor(i / 4) * SWITCH.down });
let exchangeOn = "";             // which call has been answered, so that it stays answered if you go to look somebody up

function telephoneRing() { if (sound.on && sound.audio) for (const at of [0, .4]) for (let i = 0; i < 6; i++) { sound.tone(1320, at + i * .045, .05, .035, 1320, "triangle"); sound.tone(1660, at + i * .045 + .02, .05, .025, 1660, "triangle"); } }
/* A wire, which hangs as wires do. */
function cord(c, from, to, tint, slack = 46) {
  const low = Math.max(from.y, to.y) + slack, line = () => { c.beginPath(); c.moveTo(from.x, from.y); c.bezierCurveTo(from.x, from.y - 40, to.x, low, to.x, to.y + 13); c.stroke(); };
  c.lineCap = "round"; c.strokeStyle = "#0005"; c.lineWidth = 5; c.save(); c.translate(2, 4); line(); c.restore(); c.strokeStyle = INK; c.lineWidth = 6; line(); c.strokeStyle = tint; c.lineWidth = 3.6; line();
  c.fillStyle = INK; c.beginPath(); c.roundRect(to.x - 6.5, to.y - 1, 13, 19, 4); c.fill(); c.fillStyle = tint; c.beginPath(); c.roundRect(to.x - 4.5, to.y + 1, 9, 15, 3); c.fill(); c.fillStyle = "#d9b64a"; c.beginPath(); c.arc(to.x, to.y, 4.6, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = 1.2; c.stroke();
}

async function drawExchange(said = "") {
  const d = await get("exchange"), entering = tab !== "exchange"; tab = "exchange"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The telephone exchange")], tally = d.shifts ? el("p", { className: "quiet gap" }, `You have put ${d.put} ${d.put === 1 ? "caller" : "callers"} through to the right person. Your best morning is ${d.best}.`) : null;
  if (!d.calls.length) return fill(head, el("p", {}, "There are not enough people here to need one. They can all hear each other perfectly well."), tally);
  if (d.at >= d.many) return fill(head, el("p", { className: "answer", role: "status" }, `That is everybody. You scored ${d.score} out of ${d.most}. ${d.verdict}`), el("h3", { className: "gap" }, "Who it was that they wanted"),
    d.calls.map(call => el("p", {}, link({ id: call.who, name: call.name }), " wanted ", link(d.board.find(p => p.id === call.wanted)), call.tries[0] === call.wanted ? ", and got through." : call.tries[1] === call.wanted ? ", and got through in the end." : ", and went without.")), el("p", { className: "quiet gap" }, "There will be some more in the morning, from seven o’clock."), tally);

  const call = d.calls[d.at], key = `${call.who} ${call.asks}`, spot = (id) => holeAt(d.board.findIndex(p => p.id === id)), began = performance.now(), pic = el("canvas", { width: SWITCH.w * 2, height: SWITCH.h * 2, "aria-hidden": "true" }), c = pic.getContext("2d"), board = el("div", { className: "switchboard" }, pic);
  let answered = exchangeOn === key, plug = { x: 230, y: SWITCH.desk + 26 }, goal = plug, joined = "", busy = false, last = began; const rest = plug; let picked = answered ? 0 : null;
  const talk = el("div", { "aria-live": "polite" }), under = el("div"), name = (id) => d.board.find(p => p.id === id).first;
  const callersWords = () => talk.replaceChildren(el("p", { className: "speech" }, `“${call.hello} ${call.asks}”`));
  const answer = () => { if (answered || busy) return; answered = true; exchangeOn = key; picked = performance.now(); if (sound.on && sound.audio) sound.clack(); callersWords(); under.replaceChildren(el("p", { className: "quiet" }, `That is ${call.name}. Now put the red plug into whoever is wanted.`)); label(); };
  const overhear = (lines, who) => {
    const list = el("div", { className: "overheard" }), listen = el("button", { className: "action plain", onclick: async () => { listen.remove(); for (const [i, line] of lines.entries()) { if (!list.isConnected) return; const by = line.startsWith("(") ? "" : i % 2 ? name(who) : call.first; list.append(el("p", {}, by ? el("b", {}, `${by}: `) : null, line)); if (!calm) await new Promise(r => setTimeout(r, 1100)); } } }, "Listen in"); return [listen, list];
  };
  const put = async (id) => {
    if (!answered) { if (id === call.who) answer(); return; } if (busy || joined || id === call.who || call.tries.includes(id)) return; busy = true; goal = spot(id); joined = id; label();
    const got = await post("exchange", { call: d.at, person: id }).catch(() => ({ ok: false, said: "The line has gone dead. Try again." })); if (tab !== "exchange" || !board.isConnected) return; if (sound.on && sound.audio) sound.clack(); if (!got.ok) return drawExchange(got.said);
    const fresh = await get("exchange").catch(() => null); if (!fresh || tab !== "exchange" || !board.isConnected) return; const now = fresh.calls[d.at], heard = now.heard[now.heard.length - 1];
    talk.replaceChildren(el("p", { className: "answer" }, got.said)); under.replaceChildren(...overhear(heard.lines, id), el("div", { className: "row gap" }, el("button", { className: "action", onclick: () => { if (got.over) exchangeOn = ""; drawExchange().catch(() => {}); } }, got.over ? (d.at + 1 < d.many ? "Pull out the plugs, and answer the next one" : "Pull out the plugs") : `Pull out the red one, and try again for ${call.first}`)));
  };
  const holes = d.board.map((p, i) => { const at = holeAt(i), b = el("button", { className: "hole", onclick: () => put(p.id), onfocus: () => { if (answered && !joined && b.matches(":focus-visible")) goal = { x: at.x + 9, y: at.y + 20 }; } }); Object.assign(b.style, { left: `${(at.x - 44) / SWITCH.w * 100}%`, top: `${(at.y - 48) / SWITCH.h * 100}%`, width: `${88 / SWITCH.w * 100}%`, height: `${68 / SWITCH.h * 100}%` }); return b; });
  const label = () => holes.forEach((b, i) => { const p = d.board[i], ringing = p.id === call.who, tried = call.tries.includes(p.id); b.disabled = Boolean(joined) || tried || (answered ? ringing : !ringing); b.setAttribute("aria-label", ringing ? (answered ? `${p.name}, who is ringing` : `${p.name} is ringing. Answer`) : tried ? `${p.name}, who it wasn’t` : p.name); });
  board.append(...holes); label();
  board.onpointermove = (e) => { if (!answered || joined || e.pointerType === "touch") return; const r = pic.getBoundingClientRect(); goal = { x: (e.clientX - r.left) / r.width * SWITCH.w, y: Math.max(20, (e.clientY - r.top) / r.height * SWITCH.h) }; }; board.onpointerleave = () => { if (!joined) goal = rest; };
  if (answered) { callersWords(); if (call.tries.length) talk.append(el("p", { className: "answer" }, call.said)); under.replaceChildren(el("p", { className: "quiet" }, `That is ${call.name}. ${call.tries.length ? "One more try." : "Now put the red plug into whoever is wanted."}`)); }
  else { talk.append(el("p", {}, `A light has come on. ${call.name} is ringing.`)); under.append(el("button", { className: "action", onclick: answer }, "Answer it")); if (entering || !said) telephoneRing(); }
  if (said) talk.append(el("p", { className: "answer" }, said));
  const directory = el("details", { className: "gap" }, el("summary", {}, "Look somebody up"), el("p", { className: "quiet" }, "The caller will hold on for as long as you like."), el("p", {}, d.board.map((p, i) => [i ? ", " : "", link(p)]), "."));
  fill(head, el("p", {}, `Six people want putting through, and nobody can remember a name. Caller ${d.at + 1} of ${d.many}, and ${d.score} so far.`.replace("Six", ["", "One person", "Two", "Three", "Four", "Five", "Six"][d.many]).replace("One person people want", "One person wants")), board, talk, under, directory, el("p", { className: "quiet gap" }, "Two for getting it right, and one for getting it right in the end. The news, and people’s own pages, will tell you everything that you need."), tally);

  (function paint(now) {
    if (!pic.isConnected && now - began > 1000) return; const gone = Math.max(0, Math.min(60, now - last)); last = now; const ease = calm ? 1 : 1 - Math.pow(.985, gone); plug = { x: plug.x + (goal.x - plug.x) * ease, y: plug.y + (goal.y - plug.y) * ease };
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#5d3a24"; c.fillRect(0, 0, SWITCH.w, SWITCH.h); c.fillStyle = "#74492c"; c.fillRect(6, 6, SWITCH.w - 12, 246); c.strokeStyle = "#8a5a37"; c.lineWidth = 1; for (let y = 16; y < 250; y += 13) { c.beginPath(); c.moveTo(8, y); c.bezierCurveTo(120, y + scatter(y, 1, 98) * 6 - 3, 250, y + scatter(y, 2, 98) * 6 - 3, SWITCH.w - 8, y); c.stroke(); } c.strokeStyle = INK; c.lineWidth = 2; c.strokeRect(6, 6, SWITCH.w - 12, 246);
    c.fillStyle = "#8a5a37"; c.fillRect(0, 256, SWITCH.w, 84); c.fillStyle = "#a87447"; c.fillRect(0, 256, SWITCH.w, 7); c.strokeRect(-2, 256, SWITCH.w + 4, 90);
    d.board.forEach((p, i) => { const { x, y } = holeAt(i), ringing = p.id === call.who, lit = ringing || p.id === joined, tried = call.tries.includes(p.id);
      // A little lamp, the hole, and a card with the name on it
      const glow = lit ? (ringing && !answered && !calm ? .72 + Math.sin(now / 420) * .28 : 1) : 0; if (glow) { const g = c.createRadialGradient(x - 24, y, 1, x - 24, y, 20); g.addColorStop(0, `rgba(255,214,110,${.75 * glow})`); g.addColorStop(1, "rgba(255,214,110,0)"); c.fillStyle = g; c.fillRect(x - 44, y - 20, 40, 40); } c.fillStyle = glow ? "#ffe08a" : "#4a3325"; c.strokeStyle = INK; c.lineWidth = 1.4; c.beginPath(); c.arc(x - 24, y, 4.6, 0, 7); c.fill(); c.stroke();
      c.fillStyle = "#c9a23f"; c.beginPath(); c.arc(x, y, 10, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#1b120d"; c.beginPath(); c.arc(x, y, 5.6, 0, 7); c.fill(); c.fillStyle = tried ? "#cdbf9d" : "#f7efd9"; c.fillRect(x - 40, y - 46, 80, 30); c.lineWidth = 1; c.strokeRect(x - 40, y - 46, 80, 30);
      c.fillStyle = tried ? "#7d6f5c" : INK; c.textAlign = "center"; [p.first, p.name.slice(p.first.length + 1)].forEach((word, n) => { let size = 14; do { c.font = `${size}px Alegreya, Georgia, serif`; size -= .5; } while (c.measureText(word).width > 75 && size > 8); c.fillText(word, x, y - 33.5 + n * 13); }); if (tried && p.id !== joined) { c.strokeStyle = "#b3221a"; c.lineWidth = 1.6; c.beginPath(); c.moveTo(x - 36, y - 20); c.lineTo(x + 36, y - 42); c.stroke(); } });
    for (const [x, tint] of [[142, "#3d6690"], [230, "#c8402f"]]) { c.fillStyle = "#1b120d"; c.beginPath(); c.ellipse(x, SWITCH.desk + 44, 10, 5, 0, 0, 7); c.fill(); c.strokeStyle = tint; c.lineWidth = 2; c.stroke(); }
    const t = picked === null ? 0 : calm || !picked ? 1 : Math.max(0, Math.min(1, (now - picked) / 380)), on = spot(call.who), blue = { x: 142 + (on.x - 142) * t, y: SWITCH.desk + 26 + (on.y - SWITCH.desk - 26) * t }; cord(c, { x: 142, y: SWITCH.desk + 44 }, blue, "#3d6690", t ? 40 : 0); cord(c, { x: 230, y: SWITCH.desk + 44 }, plug, "#c8402f", 40 * Math.min(1, Math.abs(plug.y - rest.y) / 60));
    requestAnimationFrame(paint);
  })(began);
}
