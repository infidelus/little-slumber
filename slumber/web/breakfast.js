/* The wedding breakfast: who sits where, what the cake is like, and what the speech says. The rest of it is in breakfast.py. */

const CRUMB = { fruit: "#5a3826", lemon: "#f2dc7a", chocolate: "#6b412a", coffee: "#b98a5a", ginger: "#c47f3a", carrot: "#d59a55", sponge: "#f3dfa8", seed: "#e6d3a3" }, ICING = { white: "#fffaf0", pink: "#f3bccb", blue: "#bcd9e6", green: "#c3dcae", yellow: "#f6e39a" };

/* A cake on a stand, with a slice out of the front so that you can see what it is made of. (x, y) is the middle of the bottom of it, and the first tier is the lowest. */
function drawCake(c, x, y, k, cake, fell = false) {
  c.save(); c.translate(x, y); c.scale(k, k); c.lineWidth = 1.2; c.strokeStyle = INK; c.lineJoin = "round"; const n = cake.tiers.length, H = 24;
  c.fillStyle = "#e8eef0"; c.beginPath(); c.ellipse(0, -1, 58, 9, 0, 0, 7); c.fill(); c.stroke();
  const icing = ICING[cake.icing], deep = { white: "#e9dcc4", pink: "#df97ab", blue: "#93bccf", green: "#9fc184", yellow: "#dfc45e" }[cake.icing], bright = { white: "#f3b6c5", pink: "#fffaf0", blue: "#fffaf0", green: "#fffaf0", yellow: "#c4453a" }[cake.icing];
  cake.tiers.forEach((flavour, i) => {
    const r = 48 - i * 10.5, h = H, e = r * .16; c.save();
    if (fell && i) { c.translate([0, 62, -60, 48][i], -4 + [0, 0, 2, 4][i]); c.rotate([0, 1.25, -1.1, 2.4][i]); c.scale(.85, .85); } else c.translate(0, -3 - i * H);
    c.fillStyle = icing; c.beginPath(); c.moveTo(-r, -h); c.lineTo(-r, 0); c.ellipse(0, 0, r, e, 0, Math.PI, 0, true); c.lineTo(r, -h); c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.ellipse(0, -h, r, e, 0, 0, 7); c.fill(); c.stroke();
    const s = r * .3, at = (t) => Math.sqrt(1 - (t / r) ** 2) * e; c.fillStyle = CRUMB[flavour]; c.beginPath(); c.moveTo(0, -h - e * .1); c.lineTo(-s, -h + at(s)); c.lineTo(-s, at(s)); c.lineTo(0, -e * .1 + 1); c.lineTo(s, at(s)); c.lineTo(s, -h + at(s)); c.closePath(); c.fill(); c.stroke();
    c.save(); c.clip(); c.strokeStyle = flavour === "chocolate" || flavour === "fruit" ? "#e9d3b0" : "#fffaf0"; c.lineWidth = 2.4; c.beginPath(); c.moveTo(-s, -h / 2 + at(s)); c.lineTo(0, -h / 2 - e * .1); c.lineTo(s, -h / 2 + at(s)); c.stroke(); c.fillStyle = { fruit: "#c98a4a", seed: "#5a4632", carrot: "#c4622d", coffee: "#6b412a", lemon: "#fff6cf", ginger: "#8a4f1e", chocolate: "#3a2217", sponge: "#e2c681" }[flavour]; for (let q = 0; q < 14; q++) c.fillRect((scatter(q + i * 20, 61) - .5) * s * 2, -h + scatter(q + i * 20, 62) * (h + e), 1.8, 1.8); c.restore();
    const rim = (count, draw) => { for (let q = 0; q <= count; q++) { const a = Math.PI * q / count, px = -Math.cos(a) * r; if (Math.abs(px) > s + 2) draw(px, Math.sin(a) * e, q); } }, dot = (px, py, size, tint) => { c.fillStyle = tint; c.beginPath(); c.arc(px, py, size, 0, 7); c.fill(); };
    if (cake.trim === "piping") { c.lineWidth = .7; rim(18, (px, py) => { c.fillStyle = "#fffdf6"; for (const up of [0, -h]) { c.beginPath(); c.arc(px, py + up, 2.7, 0, 7); c.fill(); c.stroke(); } }); }
    if (cake.trim === "ribbon") for (const side of [-1, 1]) { c.strokeStyle = bright; c.lineWidth = 5; c.beginPath(); for (let t = s + 1; t <= r - 1; t += 2) c.lineTo(side * t, -5 + at(t)); c.stroke(); }
    if (cake.trim === "flowers") { rim(7, (px, py, q) => { const cy = py - h + (q % 2) * 5; for (let a = 0; a < 5; a++) dot(px + Math.cos(a * 1.257) * 2.9, cy + Math.sin(a * 1.257) * 2.9, 2.3, q % 2 ? bright : "#c9a1d1"); dot(px, cy, 1.7, "#e0ae4d"); }); }
    if (cake.trim === "bees") rim(6, (px, py, q) => { const cy = py - h / 2 + (q % 2 ? 5 : -5); c.strokeStyle = INK; c.lineWidth = .7; c.fillStyle = "#ffffffcc"; for (const w of [-1.4, 1.6]) { c.beginPath(); c.ellipse(px + w, cy - 3, 1.6, 2.6, w * .3, 0, 7); c.fill(); c.stroke(); } c.fillStyle = "#e9b93a"; c.beginPath(); c.ellipse(px, cy, 4, 2.7, 0, 0, 7); c.fill(); c.stroke(); c.lineWidth = 1.1; for (const w of [-1.3, 1.1]) { c.beginPath(); c.moveTo(px + w, cy - 2.4); c.lineTo(px + w, cy + 2.4); c.stroke(); } });
    if (cake.trim === "none") { c.strokeStyle = deep; c.lineWidth = 1.6; c.beginPath(); for (let t = -r + 1; t <= -s - 1; t += 2) c.lineTo(t, -3 + at(t)); c.stroke(); c.beginPath(); for (let t = s + 1; t <= r - 1; t += 2) c.lineTo(t, -3 + at(t)); c.stroke(); }
    c.restore();
  });
  // Whatever goes on the top.
  if (cake.topper !== "none") {
    c.translate(fell && n > 1 ? -26 : 0, fell && n > 1 ? 2 : -3 - n * H); if (fell && n > 1) c.rotate(-1.4); c.lineWidth = 1; c.strokeStyle = INK; const blob = (px, py, a, b, tint) => { c.fillStyle = tint; c.beginPath(); c.ellipse(px, py, a, b, 0, 0, 7); c.fill(); c.stroke(); };
    if (cake.topper === "couple") for (const [px, tint, hair] of [[-5, "#3a4a63", "#5a3a22"], [5, "#fffaf0", "#8a4a22"]]) { c.fillStyle = tint; c.beginPath(); c.moveTo(px - 4.5, 0); c.lineTo(px - 2, -10); c.lineTo(px + 2, -10); c.lineTo(px + 4.5, 0); c.closePath(); c.fill(); c.stroke(); blob(px, -13, 3.4, 3.4, "#eec7a2"); c.fillStyle = hair; c.beginPath(); c.arc(px, -14, 3.5, Math.PI, 0); c.fill(); }
    if (cake.topper === "ducks") for (const side of [-1, 1]) { blob(side * 7, -4, 6, 4, "#f6d64a"); blob(side * 3.4, -10, 3.4, 3.4, "#f6d64a"); c.fillStyle = "#d9792b"; c.beginPath(); c.moveTo(side * .6, -11); c.lineTo(side * -1.6, -9.6); c.lineTo(side * .6, -8.6); c.fill(); c.fillStyle = INK; c.beginPath(); c.arc(side * 3, -11, .8, 0, 7); c.fill(); }
    if (cake.topper === "bell") { c.fillStyle = "#e0ae4d"; c.beginPath(); c.moveTo(-8, -1); c.quadraticCurveTo(-5, -4, -5, -9); c.quadraticCurveTo(-4, -15, 0, -15); c.quadraticCurveTo(4, -15, 5, -9); c.quadraticCurveTo(5, -4, 8, -1); c.closePath(); c.fill(); c.stroke(); blob(0, -16.5, 1.7, 1.7, "#e0ae4d"); }
    if (cake.topper === "cat") { blob(0, -5, 6.5, 5.5, "#d98a45"); blob(0, -13, 4.6, 4.2, "#d98a45"); c.fillStyle = "#d98a45"; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 4.3, -14.5); c.lineTo(s * 3.9, -19.5); c.lineTo(s * 1, -16.7); c.closePath(); c.fill(); c.stroke(); } c.fillStyle = INK; for (const s of [-1.7, 1.7]) { c.beginPath(); c.arc(s, -13.4, .7, 0, 7); c.fill(); } }
  }
  c.restore();
}

const cakePicture = (cake, w, h, k, fell = false, name = "") => { const pic = el("canvas", { width: w * 2, height: h * 2, ...(name ? { role: "img", "aria-label": name } : { "aria-hidden": "true" }) }), c = pic.getContext("2d"); c.scale(2, 2); drawCake(c, w / 2, h - 12 * k, k, cake, fell); return pic; };

/* The table of presents and paper chains behind the cake. */
function drawIced(pic, cake) {
  const c = pic.getContext("2d"), W = 372, H = 230; c.setTransform(2, 0, 0, 2, 0, 0); c.lineWidth = 1.4; c.fillStyle = "#d6cfa9"; c.fillRect(0, 0, W, H); const r = new Room(pic, world.places.hall || Object.values(world.places)[0]); r.flags(16, ["#fff", "#f3b6c5", "#f6e39a"]);
  for (const x of [22, 306]) r.window(x, 50, 44, 58); c.fillStyle = "#fbf7ea"; c.strokeStyle = INK; c.lineWidth = 1.5; c.beginPath(); c.moveTo(30, 176); c.lineTo(342, 176); c.lineTo(372, H + 4); c.lineTo(0, H + 4); c.closePath(); c.fill(); c.stroke(); c.strokeStyle = "#d9cfb6"; c.lineWidth = 1; for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(52 + i * 34, 178); c.lineTo(38 + i * 37, H); c.stroke(); }
  c.strokeStyle = INK; for (const [x, y, w, h, tint, bow] of [[48, 196, 34, 24, "#79446b", "#f6e39a"], [300, 194, 30, 28, "#4d7a45", "#fff"], [76, 208, 24, 15, "#c4453a", "#fff"]]) { c.lineWidth = 1.2; r.box(x, y - h, w, h, tint); r.box(x + w / 2 - 2, y - h, 4, h, bow, null); c.strokeStyle = bow; c.lineWidth = 2; c.beginPath(); c.ellipse(x + w / 2 - 5, y - h - 3, 5, 3, .4, 0, 7); c.ellipse(x + w / 2 + 5, y - h - 3, 5, 3, -.4, 0, 7); c.stroke(); c.strokeStyle = INK; }
  drawCake(c, W / 2, 208, 1.42, cake, false);
}

async function drawBreakfast() {
  const d = await get("breakfast"), entering = tab !== "breakfast"; tab = "breakfast"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const p = d.plan, open = !p || !p.begun, nice = (list) => list.length < 2 ? list.join("") : `${list.slice(0, -1).join(", ")} and ${list.at(-1)}`, name = (key, value) => d.choices[key].find(([k]) => k === value)[1];
  const send = async (body) => { const got = await post("breakfast", body).catch(() => ({ ok: false, said: "Somebody has dropped a tray. Try again." })); return got.ok ? { ok: true, now: got.plan, page: got } : got; };
  const heading = !p ? "Wedding breakfasts" : `${p.pair[0].first} and ${p.pair[1].first}’s wedding breakfast`, when = p && (["today", "tomorrow"][p.ahead] || `on ${p.day}`);
  const about = !p ? "Nobody is getting married at the moment. The bakery would like a cake for the window, in the meantime." : p.begun ? "They have all sat down, and somebody is tapping a glass with a spoon." : `The wedding is ${when}, and afterwards everybody goes to the hall. There is a table to arrange, a cake to order and a speech to write.`;

  // The cake.
  let cake = structuredClone((p ? p.cake : d.window) || d.plain); const pic = el("canvas", { width: 744, height: 460, className: "bench", role: "img" }), told = el("p", { className: "answer", role: "status" }), icing = el("div");
  const describe = () => `A ${name("icing", cake.icing)} cake with ${cake.tiers.length === 1 ? "one tier" : `${["", "", "two", "three", "four"][cake.tiers.length]} tiers`}: ${nice(cake.tiers.map(t => name("tiers", t)))}. It has ${name("trim", cake.trim) === "nothing else" ? "no trimmings" : name("trim", cake.trim)}, and ${name("topper", cake.topper)} on the top.`;
  const bakeryNote = () => cake.tiers.length > 3 ? cake.tiers[0] === "fruit" ? "The bakery says that this one will hold." : "The bakery has gone very quiet." : "The bakery says that three tiers is plenty. Four will only stay up on something solid.";
  let ordered = Boolean(p ? p.cake : d.window); const status = () => { told.textContent = `${ordered ? p ? "It has been ordered. " : "It is in the window. " : p ? "Nothing has been ordered yet. " : ""}${bakeryNote()}`; };
  const change = async (next, focus) => { const was = cake; cake = { ...cake, ...next }; const got = await send({ do: "bake", cake }); if (!got.ok) cake = was; else ordered = true; paint(); if (got.ok) status(); else told.textContent = got.said; const again = focus && icing.querySelector(`[data-at="${focus}"]`); if (again) again.focus({ preventScroll: true }); };
  const paint = () => {
    drawIced(pic, cake); pic.setAttribute("aria-label", describe()); const n = cake.tiers.length, which = (i) => n === 1 ? "The only tier" : i === 0 ? "The bottom" : i === n - 1 ? "The top" : n === 3 ? "The middle" : i === 1 ? "The second" : "The third";
    icing.replaceChildren(...[...cake.tiers.keys()].reverse().map(i => el("div", { className: "line row" }, el("label", {}, `${which(i)}: `, el("select", { "data-at": `tier${i}`, onchange: (e) => change({ tiers: cake.tiers.map((t, k) => k === i ? e.target.value : t) }, `tier${i}`) }, d.choices.tiers.map(([k, t]) => el("option", { value: k, selected: k === cake.tiers[i] }, t)))))),
      el("div", { className: "row" }, el("button", { className: "action plain", "data-at": "more", disabled: n >= d.most, onclick: () => change({ tiers: [...cake.tiers, "sponge"] }, "more") }, "Another tier on the top"), el("button", { className: "action plain", "data-at": "less", disabled: n < 2, onclick: () => change({ tiers: cake.tiers.slice(0, -1) }, "less") }, "One fewer")),
      ...[["icing", "Icing"], ["trim", "Round the outside"], ["topper", "On the top"]].flatMap(([key, title]) => [el("p", { className: "gap" }, title), el("div", { className: "asked cakeasks", role: "group", "aria-label": title }, d.choices[key].map(([k, t]) => el("button", { className: "action plain", "data-at": key + k, "aria-pressed": String(cake[key] === k), onclick: () => change({ [key]: k }, key + k) }, cakePicture({ ...cake, tiers: cake.tiers.slice(0, 1), [key]: k }, 60, 50, key === "topper" ? .88 : .5), t[0].toUpperCase() + t.slice(1))))]));
  };
  paint(); status();

  // The table, and the speech.
  const plan = p && p.guests.length ? layPlaces(p, { send, fixed: p.pair.map(x => x.id) }) : null, speech = el("div"), heard = el("p", { className: "answer", role: "status" }); let lines = p ? [...p.speech] : [];
  const rehearse = () => { heard.textContent = lines.length ? `The speech has ${["", "one thing", "two things", "three things", "four things"][lines.length]} in it.` : `${p.speaker} has written “Ladies and gentlemen”, and nothing else.`; };
  const say = () => speech.replaceChildren(...p.lines.map((text, n) => { const at = lines.indexOf(n); return el("button", { className: `spoken${at < 0 ? "" : " in"}`, "data-at": `line${n}`, "aria-pressed": String(at >= 0), disabled: !open, onclick: async () => {
    if (at < 0 && lines.length >= d.longest) { heard.textContent = `${p.speaker} can only remember four things. Take one out first.`; return; } const next = at < 0 ? [...lines, n] : lines.filter(l => l !== n), got = await send({ do: "write", lines: next }); if (got.ok) { lines = next; say(); rehearse(); } else heard.textContent = got.said; const again = speech.querySelector(`[data-at="line${n}"]`); if (again) again.focus({ preventScroll: true });
  } }, el("b", {}, at < 0 ? "" : String(at + 1)), el("span", {}, text)); })); if (p) { say(); rehearse(); }
  const room = plan ? p.guests.filter(g => g.first !== p.speaker) : [];

  const past = d.past.map((w) => el("details", {}, el("summary", {}, `${w.who}, ${w.day}`), el("div", { className: "wascake" }, cakePicture(w.cake, 190, w.fell ? 72 : 44 + 25 * w.cake.tiers.length, .95, w.fell, `The cake${w.fell ? ", on its side" : ""}`)), el("p", {}, w.verdict), el("p", { className: "gap" }, w.about.join(" ")),
    w.of ? el("p", { className: "gap" }, w.planned ? `${w.kept} of the ${w.of} things that people had asked for at the table were done.` : "Nobody had finished the seating plan, so people sat down where they could.", w.notes.length ? ` ${w.notes.join(" ")}` : "") : null,
    w.heard.length ? [el("p", { className: "gap" }, `What ${w.speaker} said:`), w.heard.map(h => el("div", { className: "line" }, h.text, " ", el("span", { className: "quiet" }, [h.moved.length ? `${nice(h.moved)} ${{ sweet: "had to find a handkerchief", risky: "had to hold on to the table" }[h.kind] || "laughed out loud"}.` : "", h.winced.length ? `${nice(h.winced)} did not.` : "", !h.moved.length && !h.winced.length ? "Somebody coughed." : ""].filter(Boolean).join(" "))))] : el("p", {}, `${w.speaker} said “Well,” and sat down again.`)));
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, heading), el("p", { className: "quiet" }, about),
    !p && d.courting.length ? el("p", { className: "gap" }, "People have noticed ", d.courting.map((two, i) => [i ? ", and " : "", link(two[0]), " and ", link(two[1])]), ". Nobody is saying anything.") : null,
    el("h3", { className: "gap" }, "The cake"), pic, p ? el("p", {}, p.order.join(" ")) : null, open ? [told, icing] : null,
    p ? [el("h3", { className: "gap" }, "The speech"), el("p", {}, `${p.speaker} is making it, and has lost all feeling in both hands. All of this is true. Choose up to four things, in the order that they should be said.`), speech, heard,
      open ? el("p", { className: "quiet" }, "The vicar, who has heard hundreds, says to begin with a joke and end with something kind, and never to do the same sort of thing twice running.") : null, room.length ? el("p", { className: "quiet gap" }, `Who will be listening: ${nice(room.map(g => `${g.first} (${g.traits.map(t => t === "nightowl" ? "up late" : t === "early" ? "up early" : t).join(", ")})`))}.`) : null] : null,
    plan ? [el("h3", { className: "gap" }, "The table"), plan.parts, el("h3", {}, "What they said"), plan.wants] : null,
    past.length ? [el("h3", { className: "gap" }, "The ones before"), past] : null);
  if (p) { const began = JSON.stringify([p.day, p.begun, p.ahead, p.guests.map(g => g.id)]), look = setInterval(async () => { if (!pic.isConnected || tab !== "breakfast") return clearInterval(look); if (plan && plan.busy()) return; const now = await get("breakfast").catch(() => null), q = now && now.plan; if (now && pic.isConnected && tab === "breakfast" && (!q || JSON.stringify([q.day, q.begun, q.ahead, q.guests.map(g => g.id)]) !== began)) { clearInterval(look); drawBreakfast().catch(() => {}); } }, 2500); }
}
