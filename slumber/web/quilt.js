/* The patchwork quilt. Which patches there are, and what to look at next, is worked out in slumber/quilt.py. */
"use strict";

/* The nine sorts of cloth, each on a square that is 40 across, with its corner at 0, 0. */
const PATCHES9 = [
  ["#c4453a", (c) => { c.fillStyle = "#fff4e2"; for (const [x, y] of [[10, 10], [30, 10], [20, 20], [10, 30], [30, 30]]) { c.beginPath(); c.arc(x, y, 4.4, 0, 7); c.fill(); } }],
  ["#f6ecd4", (c) => { c.fillStyle = "#3f78a8"; for (const x of [2, 14, 26]) c.fillRect(x + 2, 0, 7, 40); }],
  ["#2b3a5c", (c) => { c.fillStyle = "#ffd75e"; c.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, r = i % 2 ? 6 : 15; c.lineTo(20 + Math.cos(a) * r, 21 + Math.sin(a) * r); } c.closePath(); c.fill(); }],
  ["#f4c4cb", (c) => { c.fillStyle = "#b52f4a"; c.beginPath(); c.moveTo(20, 33); c.bezierCurveTo(2, 20, 6, 7, 14, 8); c.quadraticCurveTo(19, 9, 20, 14); c.quadraticCurveTo(21, 9, 26, 8); c.bezierCurveTo(34, 7, 38, 20, 20, 33); c.fill(); }],
  ["#e9efc9", (c) => { c.fillStyle = "#4b8a3f"; c.beginPath(); c.moveTo(7, 33); c.bezierCurveTo(4, 12, 18, 5, 34, 6); c.bezierCurveTo(36, 24, 26, 36, 7, 33); c.fill(); c.strokeStyle = "#e9efc9"; c.lineWidth = 2; c.beginPath(); c.moveTo(9, 31); c.lineTo(28, 12); c.stroke(); }],
  ["#e58a2f", (c) => { c.strokeStyle = "#fff1cf"; c.lineWidth = 4; c.lineJoin = "miter"; for (const y of [12, 23, 34]) { c.beginPath(); for (let i = 0; i <= 4; i++) c.lineTo(i * 10, y - (i % 2 ? 7 : 0)); c.stroke(); } }],
  ["#6d5191", (c) => { c.fillStyle = "#f7f0d0"; c.beginPath(); c.arc(20, 20, 14, .75, 5.53); c.bezierCurveTo(17, 14, 17, 26, 30.2, 29.5); c.fill(); }],
  ["#a9d6de", (c) => { c.fillStyle = "#f5c63c"; c.beginPath(); c.ellipse(18, 26, 13, 8, 0, 0, 7); c.fill(); c.beginPath(); c.moveTo(7, 25); c.lineTo(3, 16); c.lineTo(15, 21); c.fill(); c.beginPath(); c.arc(27, 14, 7, 0, 7); c.fill(); c.fillStyle = "#dd6b25"; c.beginPath(); c.moveTo(33, 11); c.lineTo(39.5, 15); c.lineTo(33, 17.5); c.fill(); c.fillStyle = "#26211d"; c.beginPath(); c.arc(28.5, 12.5, 1.6, 0, 7); c.fill(); }],
  ["#5a4636", (c) => { c.fillStyle = "#d9c7a4"; c.beginPath(); c.arc(20, 20, 14, 0, 7); c.fill(); c.strokeStyle = "#5a4636"; c.lineWidth = 1.6; c.beginPath(); c.arc(20, 20, 10.5, 0, 7); c.stroke(); c.fillStyle = "#5a4636"; for (const [x, y] of [[16, 16], [24, 16], [16, 24], [24, 24]]) { c.beginPath(); c.arc(x, y, 2.1, 0, 7); c.fill(); } }],
];
function clothOn(c, k, x, y, size) { const [plain, print] = PATCHES9[k - 1]; c.save(); c.translate(x, y); c.scale(size / 40, size / 40); c.beginPath(); c.rect(0, 0, 40, 40); c.clip(); c.fillStyle = plain; c.fillRect(0, 0, 40, 40); print(c); c.restore(); }
const sewnRound = (c, x, y, size, colour = "#ffffffb0") => { c.strokeStyle = "#00000038"; c.lineWidth = 1; c.strokeRect(x + .5, y + .5, size - 1, size - 1); c.save(); c.strokeStyle = colour; c.lineWidth = Math.max(.7, size / 30); c.setLineDash([size / 11, size / 11]); const i = size / 13; c.strokeRect(x + i, y + i, size - i * 2, size - i * 2); c.restore(); };
/* A finished one, from the top left hand corner, as big as you like, with a border. */
function quiltOn(c, cloth, n, x, y, size) {
  const edge = size * .055, one = (size - edge * 2) / n; c.fillStyle = "#8a3b3b"; c.beginPath(); c.roundRect(x, y, size, size, size * .03); c.fill(); c.strokeStyle = INK; c.lineWidth = 1.6; c.stroke();
  cloth.forEach((k, i) => { const a = x + edge + i % n * one, b = y + edge + Math.floor(i / n) * one; clothOn(c, k, a, b, one); if (one > 14) sewnRound(c, a, b, one); });
}
let quiltNumbers = false, quiltPins = false; try { quiltNumbers = localStorage.getItem("quiltnumbers") === "yes"; } catch { /* they stay off */ }

async function drawQuilt(said = "") {
  const d = await get("quilt"), entering = tab !== "quilt"; tab = "quilt"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const g = d.game, cap = (t) => t[0].toUpperCase() + t.slice(1), head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The patchwork quilt")], says = el("p", { className: "answer", role: "status", hidden: !said }, said), say = (t) => { says.hidden = !t; says.textContent = t; };
  const send = async (what) => { const got = await post("quilt", what).catch(() => ({ ok: false, said: "The thread has snapped. Try again." })); if (tab === "quilt") await drawQuilt(got.said); return got; };
  const drawer = d.made.length ? [el("h3", { className: "gap" }, "What you’ve made"), el("div", { className: "jumpers" }, d.made.map(m => { const pic = el("canvas", { width: 220, height: 220, role: "img", "aria-label": `A finished one, ${m.shape[0]} patches each way` }); quiltOn(pic.getContext("2d"), m.cloth, m.shape[0], 6, 6, 208); return el("div", {}, pic, el("div", {}, `${cap(m.what.split(" for ")[0])}, for `, link(m.who))); }))] : null;
  const record = el("p", { className: "quiet gap" }, d.many ? `You’ve finished ${d.many < 10 ? NUMBERED[d.many] : d.many} of them. ` : "", d.star ? "There’s a gold star, for one of every sort." : "Finish one of every sort, and there’s a gold star for it.");
  const rules = el("details", { className: "gap", open: !d.many && !g }, el("summary", {}, "How to make one"), el("p", {}, "Every row has one of each sort of cloth in it, and so does every column, and so does every block with a thick line round it. So there are never two the same in a line. It’s sudoku, in other words, only you can sleep under it."),
    el("p", {}, "Choose a gap, and then press a piece of cloth. Or use the arrow keys, and the numbers on the keyboard. Backspace takes one out."), el("p", {}, "If you aren’t sure, use pins. They remind you what could go somewhere, and nobody minds if they’re wrong. P turns them on and off."), el("p", {}, "You never have to guess. If you’re stuck, whoever’s on the other side of the frame will show you the next one that can be worked out, and tell you how they know."));
  if (!g) return fill(head, says, el("p", {}, "There’s a big wooden frame in the village hall, and two chairs. ", d.helper ? [link(d.helper), " is in one of them, with a mouthful of pins, and is pointing at the other."] : "Nobody’s in either of them."), el("h3", {}, "What would you like to make?"),
    el("div", { className: "sorts" }, d.sorts.map((s, i) => el("button", { className: i ? "action plain" : "action", onclick: () => send({ do: "start", sort: i }) }, cap(s.name), el("small", {}, `${s.n} patches each way${s.made ? `, ${s.made < 10 ? NUMBERED[s.made] : s.made} made` : ""}`)))), rules, record, drawer);
  const { n, wide, tall } = g, W = 372, M = 6, one = (W - M * 2) / n;
  if (g.done) {
    const pic = el("canvas", { width: W * 2, height: W * 2, className: "bench", role: "img", "aria-label": `${cap(g.what)}, finished` }), c = pic.getContext("2d"); c.scale(2, 2); c.fillStyle = "#cdb891"; c.fillRect(0, 0, W, W); quiltOn(c, g.now, n, 14, 14, W - 28);
    const pick = el("select", { "aria-label": "Who to give it to" }, el("option", { value: "" }, "Who is it for?"), g.people.map(p => el("option", { value: p.id }, p.name)));
    fill(head, says, pic, el("div", { className: "row gap" }, pick, el("button", { className: "action", onclick: async () => { if (!pick.value) return pick.focus(); await send({ do: "give", who: pick.value }); content.scrollTop = 0; } }, "Give it to them")), record, drawer); if (innerWidth <= 900) says.scrollIntoView({ block: "start" }); return;
  }
  const pic = el("canvas", { width: W * 2, height: W * 2, className: "bench pattern", tabIndex: 0, role: "application", "aria-label": `${cap(g.what)}, ${n} patches each way. The arrow keys move, and the numbers from 1 to ${n} put a patch in.` }), c = pic.getContext("2d"), where = el("p", { className: "quiet small", role: "status" });
  let now = [...g.now], pins = [...g.pins], at = now.indexOf(0), lit = [], here = -1, before = [], saving = false, again = false, over = false;
  const line = (i, j) => i !== j && (Math.floor(i / n) === Math.floor(j / n) || i % n === j % n || Math.floor(i / n / tall) === Math.floor(j / n / tall) && Math.floor(i % n / wide) === Math.floor(j % n / wide)), clash = (i) => now[i] && now.some((k, j) => k === now[i] && line(i, j));
  const number = (k, x, y, size) => { c.font = `600 ${size}px system-ui, sans-serif`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; c.strokeStyle = "#fffaf0"; c.lineWidth = size * .34; c.strokeText(k, x, y); c.fillStyle = "#26211d"; c.fillText(k, x, y); };
  const paint = () => {
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#8c6238"; c.fillRect(0, 0, W, W); const same = now[at];
    for (let i = 0; i < n * n; i++) {
      const x = M + i % n * one, y = M + Math.floor(i / n) * one, k = now[i];
      if (k) { clothOn(c, k, x, y, one); if (g.given[i]) sewnRound(c, x, y, one); else { c.strokeStyle = "#00000038"; c.lineWidth = 1; c.strokeRect(x + .5, y + .5, one - 1, one - 1); c.fillStyle = "#fffaf0"; c.strokeStyle = "#26211d"; c.lineWidth = .8; for (const [a, b] of [[.12, .12], [.88, .88]]) { c.beginPath(); c.arc(x + one * a, y + one * b, 2, 0, 7); c.fill(); c.stroke(); } } if (quiltNumbers) number(k, x + one * .78, y + one * .28, one * .36); }
      else { c.fillStyle = lit.includes(i) ? "#fff0b8" : line(i, at) || i === at ? "#efe2c2" : "#f8f1de"; c.fillRect(x, y, one, one); c.strokeStyle = "#cbb88f"; c.lineWidth = .8; c.strokeRect(x, y, one, one); const s = one / 3.5; for (let k = 0; k < n; k++) if (pins[i] >> k & 1) { const a = x + one * (k % 3 + .5) / 3, b = y + one * (Math.floor(k / 3) + .5) / 3; if (quiltNumbers) number(k + 1, a, b, s * .95); else clothOn(c, k + 1, a - s / 2, b - s / 2, s); } }
      if (k && lit.includes(i)) { c.fillStyle = "#ffe99a55"; c.fillRect(x, y, one, one); }
    }
    c.strokeStyle = "#5b3a24"; c.lineWidth = 3; c.beginPath(); for (let i = 0; i <= n; i += wide) { c.moveTo(M + i * one, M); c.lineTo(M + i * one, W - M); } for (let i = 0; i <= n; i += tall) { c.moveTo(M, M + i * one); c.lineTo(W - M, M + i * one); } c.stroke();
    const ring = (i, tint, w, inset = 0) => { const x = M + i % n * one + inset, y = M + Math.floor(i / n) * one + inset; c.strokeStyle = tint; c.lineWidth = w; c.strokeRect(x, y, one - inset * 2, one - inset * 2); };
    now.forEach((k, i) => { if (clash(i)) { ring(i, "#fffaf0", 5, 2); ring(i, "#b3201a", 3, 2); } else if (same && k === same && i !== at) { ring(i, "#26211d", 4.5, 2); ring(i, "#ffd75e", 2.6, 2); } }); if (here >= 0) { ring(here, "#26211d", 6, 1); ring(here, "#ffd75e", 3.6, 1); }
    if (at >= 0) { ring(at, "#26211d", 5.5, 1); ring(at, "#fffdf2", 3, 1); } const left = now.filter(k => !k).length; undo.disabled = !before.length; out.disabled = at < 0 || !!g.given[at] || !now[at] && !pins[at];
    cloths.forEach((b, k) => { const used = now.filter(x => x === k + 1).length; b.classList.toggle("done", used >= n); b.setAttribute("aria-label", `${cap(d.cloths[k])}, number ${k + 1}, ${used >= n ? "all used" : `${n - used} to go`}`); });
    where.textContent = at < 0 ? "" : `Row ${Math.floor(at / n) + 1}, column ${at % n + 1}: ${now[at] ? `${d.cloths[now[at] - 1]}${g.given[at] ? ", and sewn in" : clash(at) ? ", which is in line with another one" : ""}` : pins[at] ? `pins for ${d.cloths.filter((_, k) => pins[at] >> k & 1).join(", ")}` : "a gap"}. ${left} left.`;
  };
  const save = async () => { if (saving) { again = true; return; } saving = true; const got = await post("quilt", { do: "sew", number: g.number, now, pins }).catch(() => null); saving = false; if (!pic.isConnected || over) return; if (again) { again = false; return save(); } if (got && !got.ok) return drawQuilt(got.said); if (got && got.done) { over = true; if (sound.on && sound.audio) [262, 330, 392, 523].forEach((f, i) => sound.tone(f, i * .12, .5, .1)); return drawQuilt(got.said); } if (!got) say("Nobody saw you do that. It’ll be saved with the next one."); };
  const keep = () => { before.push([[...now], [...pins]]); if (before.length > 200) before.shift(); }, quiet = () => { lit = []; here = -1; };
  const put = (k) => {
    if (at < 0 || over) return; if (g.given[at]) return say("That one’s sewn in, and it’s right."); if (quiltPins && k && now[at]) return say("There’s a patch there already. Take it out first, or turn the pins off."); keep(); say(""); quiet();
    if (quiltPins && k) pins[at] ^= 1 << k - 1; else { now[at] = now[at] === k ? 0 : k; pins[at] = 0; if (now[at]) pins = pins.map((p, i) => line(i, at) ? p & ~(1 << k - 1) : p); } if (sound.on && sound.audio) sound.tone(k ? 520 + k * 40 : 300, 0, .05, .04); paint(); save().catch(() => {});
  };
  const spot = (e) => { const r = pic.getBoundingClientRect(), x = Math.floor(((e.clientX - r.left) / r.width * W - M) / one), y = Math.floor(((e.clientY - r.top) / r.height * W - M) / one); return x >= 0 && y >= 0 && x < n && y < n ? y * n + x : -1; };
  pic.onpointerdown = (e) => { const i = spot(e); if (i < 0) return; at = i; pic.focus({ preventScroll: true }); paint(); };
  const press = (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return; const move = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key], k = /^[0-9]$/.test(e.key) ? Number(e.key) : /^(Backspace|Delete)$/.test(e.key) ? 0 : -1;
    if (move) { at = at < 0 ? 0 : (Math.floor(at / n) + move[1] + n) % n * n + (at % n + move[0] + n) % n; paint(); } else if (k >= 0 && k <= n) put(k); else if (e.key === "p" || e.key === "P") pinning.click(); else return; e.preventDefault(); e.stopPropagation();
  };
  pic.onkeydown = press;
  const cloths = d.cloths.slice(0, n).map((name, k) => { const p = el("canvas", { width: 80, height: 80, "aria-hidden": "true" }), q = p.getContext("2d"); q.scale(2, 2); clothOn(q, k + 1, 0, 0, 40); return el("button", { className: "quiltbit", title: cap(name), onclick: () => put(k + 1) }, p, el("span", { "aria-hidden": "true" }, k + 1)); });
  const undo = el("button", { className: "action plain", onclick: () => { if (!before.length || over) return; [now, pins] = before.pop(); quiet(); paint(); save().catch(() => {}); } }, "Undo"), out = el("button", { className: "action plain", onclick: () => put(0) }, "Take it out");
  const pinning = el("button", { className: "action plain", "aria-pressed": String(quiltPins), onclick: () => { quiltPins = !quiltPins; pinning.setAttribute("aria-pressed", String(quiltPins)); } }, "Pins");
  const ask = d.helper ? el("button", { className: "action", onclick: async () => { ask.disabled = true; while (saving) await new Promise(r => setTimeout(r, 40)); const got = await post("quilt", { do: "ask" }).catch(() => ({ said: "They had gone to look for the scissors." })); ask.disabled = false; if (!pic.isConnected) return; say(got.said); if (Number.isInteger(got.place)) { at = here = got.place; lit = got.lines; paint(); pic.focus({ preventScroll: true }); } } }, `Ask ${d.helper.first}`) : null;
  const numbers = el("input", { type: "checkbox", id: "quiltnumbers", checked: quiltNumbers, onchange: () => { quiltNumbers = numbers.checked; try { localStorage.setItem("quiltnumbers", quiltNumbers ? "yes" : "no"); } catch { /* it will have to be ticked again */ } paint(); } });
  const stop = el("button", { className: "link", onclick: () => { if (before.length && !stop.dataset.sure) { stop.dataset.sure = "yes"; stop.textContent = "Press again, if you’re sure"; return; } over = true; send({ do: "stop" }); } }, "Put it away, and start another");
  fill(head, el("div", { onkeydown: press }, pic, el("div", { className: `quiltbits n${n}` }, cloths), el("div", { className: "row" }, ask, pinning, out, undo)), says, where, el("label", { className: "byitself" }, numbers, el("span", {}, "Put numbers on, as well")), rules, el("div", { className: "row gap" }, stop), record, drawer); paint(); if (entering && innerWidth <= 900) pic.scrollIntoView({ block: "start" });
}
