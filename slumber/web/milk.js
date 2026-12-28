/* The milk float that drives itself. slumber/milk.py reads the instructions, and sends back a film of what it did. */
"use strict";

let milkRound = null, milkMorning = 0; const milkDrafts = new Map();
/* Standing on x, y, and 5 wide to begin with. One that isn't full is only a promise. */
function milkBottle(c, x, y, k, full) {
  c.save(); c.translate(x, y); c.scale(k, k); c.beginPath(); c.moveTo(-2.4, 0); c.lineTo(-2.4, -6); c.quadraticCurveTo(-2.4, -8, -1.3, -9); c.lineTo(-1.3, -11); c.lineTo(1.3, -11); c.lineTo(1.3, -9); c.quadraticCurveTo(2.4, -8, 2.4, -6); c.lineTo(2.4, 0); c.closePath(); c.fillStyle = full ? "#fffdf4" : "#ffffff55"; c.fill(); c.lineWidth = .9; c.strokeStyle = full ? INK : "#4b453d99"; c.stroke(); if (full) { c.fillStyle = "#c4453a"; c.fillRect(-1.7, -12, 3.4, 1.6); } c.restore();
}
/* From above, pointing to the right, in a square that is 1 by 1. */
function milkFloat(c, x, y, size, turn, crashed) {
  c.save(); c.translate(x, y); c.scale(size, size); c.rotate(turn); if (crashed) c.rotate(.16); c.lineWidth = .045; c.strokeStyle = INK; c.lineJoin = "round"; const box = (k, a, b, w, h, r = .05) => { c.fillStyle = k; c.beginPath(); c.roundRect(a, b, w, h, r); c.fill(); c.stroke(); };
  c.fillStyle = "#0003"; c.fillRect(-.36, -.2, .8, .46); for (const a of [-.27, .2]) for (const b of [-.3, .22]) box("#2c2430", a, b, .14, .08, .02); box("#fffaf0", -.4, -.25, .56, .5); box("#5d86a8", .16, -.23, .24, .46, .09); box("#cfe3ea", .27, -.17, .07, .34, .03);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { c.fillStyle = "#c4453a"; c.beginPath(); c.arc(-.31 + i * .125, -.15 + j * .15, .035, 0, 7); c.fill(); } c.restore();
}
/* Each doorstep needs a cottage next to it, that isn't somebody else's. */
function milkHomes(grid) {
  const homes = new Map(), used = new Set(); grid.forEach((row, y) => [...row].forEach((what, x) => { if (!/\d/.test(what)) return; for (const [dx, dy] of [[0, -1], [-1, 0], [1, 0], [0, 1]]) { const a = x + dx, b = y + dy, key = `${a},${b}`; if (grid[b] && grid[b][a] === "#" && !used.has(key)) { used.add(key); homes.set(`${x},${y}`, [a, b]); return; } } })); return homes;
}
/* at is where the float is, in squares, and which way it points, in quarter turns. left is how many are wanted at each door. */
function drawDairy(c, grid, homes, at, left, crashed) {
  const across = grid[0].length, down = grid.length, s = 372 / across; c.setTransform(2, 0, 0, 2, 0, 0); c.lineJoin = c.lineCap = "round"; c.fillStyle = "#7f9f5b"; c.fillRect(0, 0, 372, down * s);
  for (let y = 0; y < down; y++) for (let x = 0; x < across; x++) if (grid[y][x] === "#") for (let i = 0; i < 3; i++) { c.fillStyle = ["#6d8f4d", "#8aab65", "#769a55"][i]; c.beginPath(); c.arc((x + .2 + scatter(x * 9 + i, y, 1) * .6) * s, (y + .2 + scatter(x * 9 + i, y, 2) * .6) * s, s * .15, 0, 7); c.fill(); }
  const road = (grow, colour) => { c.fillStyle = colour; for (let y = 0; y < down; y++) for (let x = 0; x < across; x++) if (grid[y][x] !== "#") c.fillRect(x * s - grow, y * s - grow, s + grow * 2, s + grow * 2); }; road(1.6, INK); road(0, "#d9c79e");
  c.fillStyle = "#c6b286"; for (let y = 0; y < down; y++) for (let x = 0; x < across; x++) if (grid[y][x] !== "#") { c.beginPath(); c.arc((x + .5) * s, (y + .5) * s, s * .05, 0, 7); c.fill(); }
  homes.forEach(([x, y], door) => { const n = x * 3 + y * 5, look = { wall: ["#efe3c8", "#e8c9b4", "#dfe0d0", "#ecd59a"][n % 4], roof: ["#a85d42", "#b99a5b", "#6d6f78"][n % 3], door: ["#3f6b63", "#a3412f", "#33507a"][(n + 1) % 3] }; c.save(); c.translate((x + .5) * s, (y + .5) * s); c.scale(s, s); c.lineWidth = .04; c.strokeStyle = INK; const poly = (k, ...p) => { c.fillStyle = k; c.beginPath(); p.forEach(([a, b], i) => c[i ? "lineTo" : "moveTo"](a, b)); c.closePath(); c.fill(); c.stroke(); };
    poly(look.wall, [-.34, -.05], [.34, -.05], [.34, .4], [-.34, .4]); poly(look.roof, [-.26, -.4], [.26, -.4], [.42, -.03], [-.42, -.03]); poly(look.door, [-.09, .1], [.09, .1], [.09, .4], [-.09, .4]); const lit = left[door] === 0; for (const a of [-.27, .15]) poly(lit ? "#ffd98a" : "#7b98a3", [a, .08], [a + .12, .08], [a + .12, .22], [a, .22]); c.restore(); });
  grid.forEach((row, y) => [...row].forEach((what, x) => { if (!/\d/.test(what)) return; const many = Number(what), still = left[`${x},${y}`]; for (let i = 0; i < many; i++) milkBottle(c, (x + .5 + (i - (many - 1) / 2) * .24) * s, (y + .93) * s, s / 34, i < many - still); if (!many) { c.fillStyle = "#4b453d99"; c.font = `${s * .24}px Alegreya, serif`; c.textAlign = "center"; c.fillText("away", (x + .5) * s, (y + .9) * s); } }));
  milkFloat(c, (at[0] + .5) * s, (at[1] + .42) * s, s, at[2] * Math.PI / 2, crashed);
}
const milkStart = (grid) => { for (let y = 0; y < grid.length; y++) for (let x = 0; x < grid[y].length; x++) { const way = ">v<^".indexOf(grid[y][x]); if (way >= 0) return [x, y, way]; } return [0, 0, 0]; };
const milkWanted = (grid) => Object.fromEntries(grid.flatMap((row, y) => [...row].map((what, x) => [`${x},${y}`, Number(what)]).filter(([, n]) => !Number.isNaN(n))));

/* Somewhere to write a program. It knows about pushing things in, and that’s all it knows. The drawing robot has one as well. */
function instructionBox(value, longest, label, kept, sent) {
  const box = el("textarea", { className: "instructions", spellcheck: false, maxLength: longest, rows: 7, value, oninput: () => keep() }); box.setAttribute("aria-label", label); box.setAttribute("autocapitalize", "off"); box.setAttribute("autocomplete", "off"); box.setAttribute("autocorrect", "off");
  const keep = () => { kept(box.value); box.rows = Math.max(7, Math.min(22, box.value.split("\n").length + 1)); }; keep();
  const lineAt = () => { const at = box.selectionStart, from = box.value.lastIndexOf("\n", at - 1) + 1, end = box.value.indexOf("\n", at); return { at, from, to: end < 0 ? box.value.length : end, get text() { return box.value.slice(this.from, this.to); } }; }, before = (text) => text.match(/^ */)[0];
  const put = (text, from, end) => { box.setRangeText(text, from, end, "end"); keep(); };
  // Return lines the next one up with this one, and pushes it in if this one ends with a colon
  box.onkeydown = (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); sent(); } else if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); const l = lineAt(), sofar = box.value.slice(l.from, l.at); put(`\n${before(sofar)}${/:\s*$/.test(sofar) ? "    " : ""}`, l.at, box.selectionEnd); } else if (e.key === "Backspace" && box.selectionStart === box.selectionEnd) { const l = lineAt(), sofar = box.value.slice(l.from, l.at); if (sofar && /^ +$/.test(sofar) && sofar.length % 4 === 0) { e.preventDefault(); put("", l.at - 4, l.at); } } };
  const add = (word) => { const l = lineAt(), text = l.text, inside = before(text) + (/:\s*$/.test(text) ? "    " : ""); if (word.key === "else") { const back = inside.slice(4); return text.trim() ? put(`\n${back}${word.write}`, l.to, l.to) : put(back + word.write, l.from, l.to); } text.trim() ? put(`\n${inside}${word.write}`, l.to, l.to) : put(before(text) + word.write, l.from, l.to); };
  const shift = (way) => { const l = lineAt(); way > 0 ? put(`    ${l.text}`, l.from, l.to) : put(l.text.replace(/^ {1,4}/, ""), l.from, l.to); };
  return { box, keep, add, shift };
}

async function drawMilk(said = null) {
  const d = await get("milk"), entering = tab !== "milk"; tab = "milk"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  if (milkRound === null) milkRound = Math.max(0, d.rounds.findIndex(one => one.done === null)); const n = milkRound, one = d.rounds[n], many = one.mornings.length, NTH = ["First", "Second", "Third"]; milkMorning = Math.min(milkMorning, many - 1);
  const to = (round) => { milkRound = round; milkMorning = 0; drawMilk().catch(() => {}); }, done = d.rounds.filter(r => r.done !== null).length, down = one.mornings[0].length, across = one.mornings[0][0].length, tall = Math.round(372 * down / across);
  const pic = el("canvas", { width: 744, height: tall * 2, className: "bench dairy", role: "img", "aria-label": `A map of the round, from above. ${one.mornings[milkMorning].join(" / ")}. Hashes are hedge, dots are road, numbers are doorsteps, and the arrow is the milk float.` }), c = pic.getContext("2d");
  const show = () => { const grid = one.mornings[milkMorning]; drawDairy(c, grid, milkHomes(grid), milkStart(grid), milkWanted(grid)); }; show(); if (document.fonts) document.fonts.ready.then(() => { if (!driving) show(); });
  const { box, keep, add, shift } = instructionBox(milkDrafts.has(n) ? milkDrafts.get(n) : one.code, d.longest, "Instructions for the milk float", (text) => milkDrafts.set(n, text), () => send.click());
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said || ""), send = el("button", { className: "action" }, "Send it out"), listing = el("pre", { className: "instructions reading" }); let driving = false;
  const mornings = many > 1 ? el("div", { className: "row chapters" }, one.mornings.map((_, i) => el("button", { className: "action plain small", "aria-pressed": String(i === milkMorning), onclick: () => { if (driving) return; milkMorning = i; for (const [j, b] of [...mornings.children].entries()) b.setAttribute("aria-pressed", String(j === i)); show(); } }, `${NTH[i]} morning`))) : null;
  const words = el("div", { className: "seedwords" }, one.words.map(word => el("button", { onclick: () => add(word) }, el("code", {}, word.write), el("span", {}, word.means))));
  const tools = el("div", {}, el("div", { className: "row" }, send, el("button", { className: "action plain small", onclick: () => shift(1) }, "Push in"), el("button", { className: "action plain small", onclick: () => shift(-1) }, "Pull out"), el("button", { className: "action plain small", onclick: () => { box.value = ""; keep(); box.focus(); } }, "Start again")), el("h3", { className: "gap" }, "What it understands"), words);
  const wait = (ms) => new Promise(go => setTimeout(go, ms)); let hurry = false;
  send.onclick = async () => {
    if (driving) return; driving = true; keep(); const code = box.value, got = await post("milk", { round: n, code }).catch(() => ({ ok: false, said: "The float isn’t answering. Try again." })); if (!pic.isConnected || tab !== "milk") return;
    if (!got.ok || !got.films.length) { driving = false; return tell(got, code); }
    says.hidden = true; const stop = el("button", { className: "action plain" }, "Skip to the end"); stop.onclick = () => { hurry = true; }; hurry = false;
    const lines = code.split("\n").map((text, i) => el("span", {}, `${String(i + 1).padStart(2)}  ${text}\n`)); listing.replaceChildren(...lines); box.replaceWith(listing); tools.hidden = true; const under = el("div", { className: "row" }, stop); listing.after(under); pic.scrollIntoView({ block: "nearest" });
    const steps = got.films.reduce((sum, film) => sum + film.length, 0), pace = Math.max(70, Math.min(330, 14000 / Math.max(1, steps)));
    for (const [i, film] of got.films.entries()) {
      milkMorning = i; if (mornings) [...mornings.children].forEach((b, j) => b.setAttribute("aria-pressed", String(j === i))); const grid = one.mornings[i], homes = milkHomes(grid), left = milkWanted(grid); let at = milkStart(grid), was = null; drawDairy(c, grid, homes, at, left); await wait(hurry ? 0 : 350);
      for (const [what, x, y, way, line] of film) {
        if (!pic.isConnected || tab !== "milk") return; if (was) was.classList.remove("now"); was = lines[line - 1]; if (was) { was.classList.add("now"); if (!hurry) listing.scrollTop = Math.max(0, was.offsetTop - listing.clientHeight / 2); }
        const turn = at[2] + ((way - at[2]) % 4 + 6) % 4 - 2, from = at, next = [x, y, turn]; if (what === "bottle") { left[`${x},${y}`] -= 1; if (!hurry && sound.on && sound.audio) sound.clack(); }
        const start = performance.now(); if (!hurry && !calm && (what === "go" || what === "turn")) while (pic.isConnected && !hurry) { const part = Math.min(1, (performance.now() - start) / pace); drawDairy(c, grid, homes, from.map((v, k) => v + (next[k] - v) * part), left); if (part >= 1) break; await new Promise(requestAnimationFrame); }
        at = next; drawDairy(c, grid, homes, what === "crash" ? [x + [.34, 0, -.34, 0][way], y + [0, .34, 0, -.34][way], turn] : at, left, what === "crash"); if (!hurry && (calm || (what !== "go" && what !== "turn"))) await wait(pace); if (what === "crash" && sound.on && sound.audio) sound.plop();
      }
      if (!hurry) await wait(500); if (!pic.isConnected || tab !== "milk") return;
    }
    driving = false; listing.replaceWith(box); under.remove(); tools.hidden = false; if (got.won) { if (sound.on && sound.audio) sound.crowd(); return drawMilk(got.said); } tell(got, code);
  };
  const tell = (got, code) => { const line = got.line && code.split("\n")[got.line - 1], text = line ? line.trim() : ""; says.replaceChildren(...(text ? [`Line ${got.line}, `, el("code", {}, text), ": "] : []), got.said); says.hidden = false; says.scrollIntoView({ block: "nearest" }); };
  const next = one.done !== null && n < d.rounds.length - 1;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The milk float"), el("p", {}, "It drives itself, and it does exactly what it’s told. ", el("b", {}, "You write the instructions."), " They are real Python, but only a small corner of it, and there is nothing that you need to know first."),
    el("div", { className: "row chapters", role: "group", "aria-label": "Which round" }, d.rounds.map((r, i) => el("button", { className: "action plain small", "aria-pressed": String(i === n), "aria-label": `Round ${i + 1}, ${r.name}${r.done === null ? "" : ", done"}`, onclick: () => { if (!driving) to(i); } }, r.done === null ? String(i + 1) : `${i + 1} ✓`))),
    el("h3", { className: "gap" }, `Round ${n + 1}: ${one.name}`), el("p", {}, one.text), mornings, pic, says, next && said ? el("div", { className: "row" }, el("button", { className: "action", onclick: () => to(n + 1) }, `On to round ${n + 2}`)) : null, box, tools,
    el("details", { className: "gap" }, el("summary", {}, "A hint"), el("p", {}, one.hint)), el("details", {}, el("summary", {}, "Show me one way of doing it"), el("pre", { className: "instructions reading" }, one.answer), el("button", { className: "action plain small", onclick: () => { box.value = one.answer; keep(); box.scrollIntoView({ block: "nearest" }); } }, "Copy it out")),
    one.done !== null ? el("p", { className: "quiet gap" }, `You have done this one in ${inInstructions(one.done)}. ${one.done <= one.best ? "Nobody has done it in fewer." : `It can be done in ${one.best}.`}`) : null, el("p", { className: "quiet gap" }, done === d.rounds.length ? "It can do every round in the parish, and it’s all your doing." : `It can do ${done} of its ${d.rounds.length} rounds. You can do them in any order, and all twelve get a gold star.`));
}
const inInstructions = (n) => n === 1 ? "one instruction" : `${n} instructions`;
