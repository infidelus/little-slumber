/* The Gazette crossword. Whatever you write is kept, so it can be left on the arm of the chair until Thursday. */
"use strict";

let xword = { week: null, x: 0, y: 0, down: false, wrong: [] };

async function drawCrossword(said = "", force = false) {
  const entering = tab !== "crossword"; if (!entering && !force && content.querySelector(".xword")) return;
  const d = await get("crossword"); tab = "crossword"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "paper");
  const key = `${world.names.village} ${d.week}`; if (xword.week !== key) xword = { week: key, x: d.clues[0].x, y: d.clues[0].y, down: d.clues[0].down, wrong: [] };
  const W = d.across, letters = [...d.letters], open = (x, y) => x >= 0 && y >= 0 && x < W && y < d.down && d.squares[y * W + x] === "#", covers = (q, x, y) => q.down ? x === q.x && y >= q.y && y < q.y + q.long : y === q.y && x >= q.x && x < q.x + q.long;
  const clueAt = (x, y, down) => d.clues.find(q => q.down === down && covers(q, x, y)), current = () => clueAt(xword.x, xword.y, xword.down) || clueAt(xword.x, xword.y, !xword.down);
  const says = el("p", { className: "small", role: "status" }, said || "\u00a0"), now = el("p", { className: "now" }), grid = el("div", { className: "xword", role: "group", "aria-label": "The crossword" }), inputs = new Map(), lines = new Map(); grid.style.gridTemplateColumns = `repeat(${W}, 1fr)`;
  let waiting = null, sending = Promise.resolve();
  const save = (hurry = false) => { clearTimeout(waiting); const go = () => { waiting = null; sending = sending.then(async () => { const got = await post("crossword", { do: "fill", letters: letters.join(""), week: d.week }); if ((got.done || got.turned) && tab === "crossword" && grid.isConnected) await drawCrossword(got.said, true); }).catch(() => { says.textContent = "The pen has run out. What you wrote last may not have been kept."; }); return sending; }; if (hurry) return go(); waiting = setTimeout(go, 350); return sending; };
  const show = (focus = true) => {
    const q = current(); if (!q) return; xword.down = q.down; for (const [at, i] of inputs) { const x = at % W, y = Math.floor(at / W); i.className = `${covers(q, x, y) ? "on" : ""}${x === xword.x && y === xword.y ? " here" : ""}${xword.wrong.includes(at) ? " wrong" : ""}`; i.tabIndex = x === xword.x && y === xword.y ? 0 : -1; }
    for (const [other, line] of lines) line.setAttribute("aria-current", other === q); now.replaceChildren(el("b", {}, `${q.n} ${q.down ? "down" : "across"}. `), `${q.clue} (${q.long})`); if (focus) { const i = inputs.get(xword.y * W + xword.x); i.focus({ preventScroll: true }); i.select(); }
  };
  const step = (n) => { const x = xword.x + (xword.down ? 0 : n), y = xword.y + (xword.down ? n : 0); if (open(x, y) && covers(current(), x, y)) { xword.x = x; xword.y = y; return true; } return false; };
  const write = (letter) => { const at = xword.y * W + xword.x; letters[at] = letter || "."; inputs.get(at).value = letter; xword.wrong = xword.wrong.filter(w => w !== at); save(); };
  const next = (way) => { const q = current(), i = d.clues.indexOf(q), to = d.clues[(i + way + d.clues.length) % d.clues.length]; Object.assign(xword, { x: to.x, y: to.y, down: to.down }); show(); };
  const press = (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return; const arrow = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (arrow) { e.preventDefault(); let [x, y] = [xword.x, xword.y]; do { x += arrow[0]; y += arrow[1]; } while (x >= 0 && y >= 0 && x < W && y < d.down && !open(x, y)); if (open(x, y)) { xword.x = x; xword.y = y; if (clueAt(x, y, Boolean(arrow[1]))) xword.down = Boolean(arrow[1]); } show(); }
    else if (e.key === "Enter") { e.preventDefault(); next(e.shiftKey ? -1 : 1); }
    else if (e.key === " ") { e.preventDefault(); if (clueAt(xword.x, xword.y, !xword.down)) xword.down = !xword.down; show(); }
    else if (e.key === "Backspace") { e.preventDefault(); if (d.done) return; if (letters[xword.y * W + xword.x] === ".") step(-1); write(""); show(); }
  };
  for (let y = 0; y < d.down; y++) for (let x = 0; x < W; x++) {
    const at = y * W + x; if (!open(x, y)) { grid.append(el("i")); continue; }
    const start = d.clues.find(q => q.x === x && q.y === y), input = el("input", { type: "text", maxLength: 2, value: letters[at] === "." ? "" : letters[at], readOnly: d.done, autocomplete: "off", autocapitalize: "characters", spellcheck: false, "aria-label": `Row ${y + 1}, column ${x + 1}${start ? `, number ${start.n}` : ""}` }); inputs.set(at, input);
    let had = false; input.onpointerdown = () => { had = document.activeElement === input; }; input.onclick = () => { if (had && xword.x === x && xword.y === y && clueAt(x, y, !xword.down)) xword.down = !xword.down; xword.x = x; xword.y = y; show(); };
    input.onfocus = () => { if (xword.x !== x || xword.y !== y) { xword.x = x; xword.y = y; show(false); } }; input.onkeydown = press;
    input.oninput = () => { const letter = (input.value.toUpperCase().match(/[A-Z]/g) || []).pop() || ""; xword.x = x; xword.y = y; write(letter); if (letter) step(1); show(); };
    grid.append(el("label", {}, start ? el("span", {}, String(start.n)) : null, input));
  }
  const list = (down) => el("div", {}, el("h3", {}, down ? "Down" : "Across"), d.clues.filter(q => q.down === down).map(q => { const line = el("button", { className: "clue", onclick: () => { Object.assign(xword, { x: q.x, y: q.y, down }); show(); now.scrollIntoView({ block: "nearest" }); } }, el("b", {}, `${q.n} `), `${q.clue} (${q.long})`); lines.set(q, line); return line; }));
  const act = async (body) => { await save(true); if (!grid.isConnected) return; const got = await post("crossword", { ...body, week: d.week }); if (!grid.isConnected) return; if (got.wrong) { xword.wrong = got.wrong; says.textContent = got.said; show(false); return; } await drawCrossword(got.said, true); };
  const last = d.last && ((down) => d.last.clues.filter(q => q[1] === down).map(q => `${q[0]} ${q[2].toLowerCase()}`).join(", "));
  content.className = "newsprint"; content.replaceChildren(...[el("div", { className: "pager" }, el("button", { className: "link", onclick: () => fromTheBoard || backWay ? goBack() : openTab("paper") }, fromTheBoard ? "Back" : "Back to the Gazette")), el("div", { className: "masthead" }, el("h2", {}, "The Crossword"), el("p", {}, `Set by \u2018${d.setter}\u2019. There will be another on Saturday.`)),
    now, grid, says, d.done ? el("p", {}, d.helped ? `Finished, with help on ${d.helped === 1 ? "one clue" : `${d.helped} clues`}. ` : "Finished, without any help at all. ", d.many > 1 ? `That makes ${d.many}.` : "") : el("div", { className: "row" }, el("button", { className: "action", onclick: () => act({ do: "check" }).catch(() => {}) }, "Is it right so far?"), el("button", { className: "action", onclick: () => { const q = current(); act({ do: "ask", n: q.n, down: q.down }).catch(() => {}); } }, "Ask somebody this one")),
    d.rival ? el("p", {}, link(d.rival), ` finished it on ${d.rival.day}, and has told everybody.`) : null, el("div", { className: "cols" }, list(false), list(true)),
    last ? el("div", {}, el("h3", {}, "Last week's answers"), el("p", {}, el("b", {}, "Across: "), last(false), ". ", el("b", {}, "Down: "), last(true), ".")) : null].filter(Boolean));
  show(false);
}
