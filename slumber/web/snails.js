/* The snail race, on the table outside the pub. slumber/snails.py runs it, and sends a film. */
"use strict";

let snailBet = { day: "", mine: null, leaf: null };
const CLOTH = { w: 372, h: 344, x: 186, y: 172, k: 1.42 }, HOURS = ["12 o’clock", "1 o’clock", "2 o’clock", "3 o’clock", "4 o’clock", "5 o’clock", "6 o’clock", "7 o’clock", "8 o’clock", "9 o’clock", "10 o’clock", "11 o’clock"];
const aroundCloth = (spot, r) => { const a = spot * Math.PI / 6 - Math.PI / 2; return [CLOTH.x + Math.cos(a) * r * CLOTH.k, CLOTH.y + Math.sin(a) * r * CLOTH.k]; };

/* From above, facing right. The number is always the right way up. */
function drawSnail(c, x, y, facing, shell, number, now, size = 1, chosen = false) {
  const inch = calm ? 0 : Math.sin(now / 260 + number) * 1.4; c.save(); c.translate(x, y); c.scale(size, size);
  if (chosen) { c.strokeStyle = "#e2b04a"; c.lineWidth = 3; c.beginPath(); c.arc(0, 0, 19, 0, 7); c.stroke(); }
  c.save(); c.rotate(facing); c.lineJoin = c.lineCap = "round"; c.strokeStyle = INK; c.lineWidth = 1.5;
  for (const s of [-1, 1]) { c.beginPath(); c.moveTo(13 + inch, s * 2); c.lineTo(20 + inch, s * 5); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(20 + inch, s * 5, 1.7, 0, 7); c.fill(); }
  c.fillStyle = "#cdb48c"; c.beginPath(); c.moveTo(-17 - inch, 0); c.quadraticCurveTo(-8, -7, 8, -5.5); c.quadraticCurveTo(17 + inch, -5, 17 + inch, 0); c.quadraticCurveTo(17 + inch, 5, 8, 5.5); c.quadraticCurveTo(-8, 7, -17 - inch, 0); c.fill(); c.stroke(); c.restore();
  c.fillStyle = shell; c.strokeStyle = INK; c.lineWidth = 1.6; c.beginPath(); c.arc(0, 0, 9.5, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#fffaf0"; c.beginPath(); c.arc(0, 0, 6, 0, 7); c.fill();
  c.fillStyle = INK; c.font = "700 11px Alegreya, serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(String(number + 1), 0, .5); c.restore();
}
function drawCloth(c, d, now, { frame, trails = [], leaf = null, mine = null }) {
  const { w, h, x, y, k } = CLOTH, ring = (r, colour, line) => { c.strokeStyle = colour; c.lineWidth = line; c.beginPath(); c.arc(x, y, r * k, 0, 7); c.stroke(); };
  c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#8b6242"; c.fillRect(0, 0, w, h); c.strokeStyle = "#74503a"; c.lineWidth = 2; for (let i = 0; i < w; i += 46) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); }
  c.fillStyle = "#0003"; c.beginPath(); c.arc(x + 3, y + 5, 114 * k, 0, 7); c.fill(); c.fillStyle = d.wet ? "#b9cbd0" : "#e8e3d3"; c.beginPath(); c.arc(x, y, 114 * k, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = 2; c.stroke();
  if (d.wet) for (let i = 0; i < 26; i++) { const a = scatter(i, 3) * 6.28, r = Math.sqrt(scatter(i, 8)) * 108 * k; c.fillStyle = "#ffffff80"; c.beginPath(); c.ellipse(x + Math.cos(a) * r, y + Math.sin(a) * r, 3 + scatter(i, 5) * 3, 2.2, 0, 0, 7); c.fill(); }
  ring(100, "#c4453a", 3); ring(20, "#c4453a", 2);
  c.lineCap = c.lineJoin = "round"; for (const path of trails) if (path.length > 1) { c.strokeStyle = "#ffffff"; c.lineWidth = 6; c.globalAlpha = .75; c.beginPath(); path.forEach(([a, b], i) => c[i ? "lineTo" : "moveTo"](x + a * k, y + b * k)); c.stroke(); c.strokeStyle = "#a9c3c4"; c.lineWidth = 1.6; c.stroke(); c.globalAlpha = 1; }
  if (leaf !== null) { const [a, b] = aroundCloth(leaf, 105); c.save(); c.translate(a, b); c.rotate(leaf * Math.PI / 6); c.fillStyle = "#7fae4e"; c.strokeStyle = INK; c.lineWidth = 1.6; c.beginPath(); c.moveTo(0, 12); c.bezierCurveTo(-18, 10, -17, -10, -7, -9); c.bezierCurveTo(-4, -16, 5, -15, 7, -9); c.bezierCurveTo(18, -10, 17, 10, 0, 12); c.fill(); c.stroke(); c.strokeStyle = "#dcebb8"; c.beginPath(); c.moveTo(0, 9); c.lineTo(0, -8); c.moveTo(0, 2); c.lineTo(-7, -3); c.moveTo(0, 2); c.lineTo(7, -3); c.stroke(); c.restore(); }
  frame.forEach(([a, b, facing], n) => drawSnail(c, x + a * k, y + b * k, facing, d.snails[n].shell, n, now, 1, mine === n));
}
async function drawSnails(said = "", fresh = false) {
  const d = await get("snails"), entering = tab !== "snails"; tab = "snails"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The snail race")], backed = d.raced ? el("p", { className: "gap" }, d.right ? `You have backed the winner ${d.right === 1 ? "once" : `${d.right} times`} in ${d.raced === 1 ? "one race" : `${d.raced} races`}.${d.right < 5 ? " Five would get you a gold star." : ""}` : `You have watched ${d.raced === 1 ? "one race" : `${d.raced} races`}, and haven’t backed the winner yet.`) : null;
  if (!d.up) return fill(head, el("p", {}, d.asleep ? "They are asleep, in a flowerpot, with a slate on top. There is a race every day from the middle of March until the end of October, on the table outside the pub." : "There is nobody at the table yet. They will be out after nine in the morning."), backed);
  if (snailBet.day !== state.date) snailBet = { day: state.date, mine: null, leaf: null }; const bet = snailBet; if (!d.open) { bet.mine = d.mine; bet.leaf = d.leaf; }
  const pic = el("canvas", { width: CLOTH.w * 2, height: CLOTH.h * 2, className: `bench${d.open ? " racing" : ""}`, role: "img", "aria-label": "A round cloth on a table, with six snails in the middle, pointing outwards" }), c = pic.getContext("2d");
  const start = d.snails.map(s => { const a = s.lane * Math.PI / 6 - Math.PI / 2; return [Math.cos(a) * d.start, Math.sin(a) * d.start, a]; });
  let film = d.film || null, from = film && !fresh ? -Infinity : null, running = false;
  const says = el("p", { className: "answer", role: "status", hidden: !(said || d.said) }, said || d.said), go = el("button", { className: "action", disabled: bet.mine === null }, "Let them go"), cards = el("div", { className: "stable" });
  const where = el("select", { "aria-label": "Where to put the leaf", onchange: () => { bet.leaf = where.value === "" ? null : Number(where.value); } }, el("option", { value: "" }, "No leaf"), HOURS.map((hour, n) => { const s = d.snails.find(one => one.lane === n); return el("option", { value: String(n) }, `${hour}${s ? `, in front of ${s.name}` : ""}`); })); where.value = bet.leaf === null ? "" : String(bet.leaf);
  const nth = (n) => ["1st", "2nd", "3rd", "4th", "5th", "6th"][n - 1], controls = el("div", { className: "making" }, el("label", {}, "The leaf goes at ", where));
  const list = () => { const order = d.order && !running ? d.order : null, rows = order ? order.map(n => d.snails[n]) : d.snails;
    cards.replaceChildren(...rows.map(s => { const face = el("canvas", { width: 92, height: 80, "aria-hidden": "true" }), k = face.getContext("2d"); k.scale(2, 2); drawSnail(k, 22, 20, 0, s.shell, s.n, 0); return el(d.open && !running ? "button" : "div", { className: `snail${bet.mine === s.n ? " mine" : ""}`, ...(d.open && !running ? { "aria-pressed": String(bet.mine === s.n), onclick: () => { bet.mine = s.n; go.disabled = false; list(); cards.children[s.n].focus({ preventScroll: true }); } } : {}) }, face, el("span", {}, el("b", {}, order ? `${nth(order.indexOf(s.n) + 1)}: ` : "", s.name), el("span", {}, s.says), el("small", {}, `Lately: ${s.form.map(nth).join(", ")}. ${s.wins ? `Has won ${s.wins} this year.` : "Hasn’t won this year."}`))); })); };
  list();
  if (d.open) pic.onclick = (e) => { if (running) return; const box = pic.getBoundingClientRect(), a = (e.clientX - box.left) / box.width * CLOTH.w - CLOTH.x, b = (e.clientY - box.top) / box.height * CLOTH.h - CLOTH.y; const near = start.map(([x, y], n) => [Math.hypot(x * CLOTH.k - a, y * CLOTH.k - b), n]).sort((one, two) => one[0] - two[0])[0]; if (near[0] < 26) { bet.mine = near[1]; go.disabled = false; list(); return; } if (Math.hypot(a, b) < 70) return; const spot = (Math.round((Math.atan2(b, a) + Math.PI / 2) / (Math.PI / 6)) + 12) % 12; bet.leaf = bet.leaf === spot ? null : spot; where.value = bet.leaf === null ? "" : String(spot); };
  go.onclick = async () => {
    if (running) return; running = true; go.disabled = where.disabled = true; const got = await post("snails", { mine: bet.mine, leaf: bet.leaf }).catch(() => ({ ok: false, said: "One of them wasn’t ready. Try it again." })); if (!pic.isConnected || tab !== "snails") return;
    if (!got.ok) { running = false; return drawSnails(got.said); }
    d.open = false; pic.classList.remove("racing"); film = got.film; from = performance.now(); list(); row.remove(); controls.remove(); intro.textContent = "They’re off."; says.hidden = true; pic.scrollIntoView({ block: "nearest" }); if (sound.on && sound.audio) sound.clack();
    await new Promise(r => setTimeout(r, calm ? 300 : (film.length - 1) * got.step * 1000 / PACE + 500)); if (pic.isConnected && tab === "snails") { if (sound.on && sound.audio) sound.crowd(); await drawSnails(); }
  };
  const PACE = 1.4, intro = el("p", {}), row = el("div", { className: "row gap" }, go);
  intro.replaceChildren(...(d.open ? ["The first to get from the small circle to the big one wins. ", el("b", {}, "Choose a snail, and then click on the edge to put a leaf down."), ` They can all smell it, so think about who is in front of it already. The cloth is ${d.wet ? "good and wet this morning" : "only a bit damp today"}.`] : ["That was today’s race. There will be another one tomorrow."]));
  fill(head, intro, pic, d.open ? null : says, d.open ? [controls, row, says] : null, cards, backed);
  const began = performance.now(), paint = (now) => {
    if (!pic.isConnected && now - began > 1000) return; let frame = start, trails = [];
    if (film) { const at = calm || from === -Infinity ? film.length - 1 : Math.max(0, Math.min(film.length - 1, (now - from) / 1000 * PACE / .25)), i = Math.floor(at), part = at - i, next = film[Math.min(i + 1, film.length - 1)]; frame = film[i].map(([x, y, a], n) => [x + (next[n][0] - x) * part, y + (next[n][1] - y) * part, a + (next[n][2] - a) * part]); trails = frame.map((f, n) => [...film.slice(0, i + 1).map(one => one[n]), f]); }
    drawCloth(c, d, film && !running ? 0 : now, { frame, trails, leaf: bet.leaf, mine: bet.mine }); if (film && !running) return; requestAnimationFrame(paint);
  }; requestAnimationFrame(paint);
}
