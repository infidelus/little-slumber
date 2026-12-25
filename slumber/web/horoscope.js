/* Your Stars. horoscope.py finds out what is going to happen. The wheel is true too, for what that is worth. */

const SIGNMARKS = ["M4 9Q3 3 7 3Q12 3 12 21Q12 3 17 3Q21 3 20 9", "M4 3Q7 10 12 10Q17 10 20 3M12 10A5.5 5.5 0 1 0 12.1 10", "M4 3Q12 7 20 3M4 21Q12 17 20 21M9 5V19M15 5V19", "M3 9Q9 2 21 7M9 9A3 3 0 1 1 3 9A3 3 0 1 1 9 9M21 15Q15 22 3 17M21 15A3 3 0 1 1 15 15A3 3 0 1 1 21 15",
  "M9 14A3 3 0 1 1 3 14A3 3 0 1 1 9 14Q9 11 7 8Q7 3 12 3Q17 3 17 8Q14 15 14 18Q15 22 20 19", "M3 4Q6 4 6 8V18M6 8Q7 4 10 5V18M10 8Q11 4 14 5V17Q14 20 19 22M14 9Q20 6 19 12Q18 17 11 21", "M3 20H21M3 15H9Q5 11 8 7Q12 3 16 7Q19 11 15 15H21", "M3 4Q6 4 6 8V18M6 8Q7 4 10 5V18M10 8Q11 4 14 5V17Q15 21 20 19M17 16L21 19L18 22",
  "M4 20L20 4M12 4H20V12M6 11L13 18", "M3 4Q7 5 7 12V17M7 9Q9 4 12 5V16Q12 21 8 22M12 16A3.5 3.5 0 1 1 15 19Q12 19 12 16", "M3 10L7 6L11 10L15 6L19 10L21 8M3 17L7 13L11 17L15 13L19 17L21 15", "M5 3Q11 12 5 21M19 3Q13 12 19 21M4 12H20"];
const WANDERERS = { "The Sun": ["#f6c945", 11], "The Moon": ["#e9e6da", 9], Mercury: ["#b9a68c", 4.5], Venus: ["#fff3c9", 6.5], Mars: ["#e2683f", 5.5], Jupiter: ["#e3b98c", 8.5], Saturn: ["#e8d08a", 7] };

/* Aries starts on the left and they go round against the clock, because that is how it has always been done. */
function zodiac(wheel) {
  const W = 340, pic = el("canvas", { width: W * 2, height: W * 2, className: "bench zodiac", role: "img" }), c = pic.getContext("2d"), m = W / 2, spot = (at, r) => [m - Math.cos(at * Math.PI / 180) * r, m + Math.sin(at * Math.PI / 180) * r];
  pic.setAttribute("aria-label", `A wheel with the twelve signs round it. ${wheel.map(w => `${w.name} is in ${w.sign}`).join(". ")}.`);
  c.scale(2, 2); c.lineJoin = c.lineCap = "round"; c.fillStyle = "#101b38"; c.fillRect(0, 0, W, W);
  for (let i = 0; i < 90; i++) { c.fillStyle = `rgba(255,255,255,${.15 + scatter(i, 3) * .4})`; c.fillRect(scatter(i, 1) * W, scatter(i, 2) * W, 1.2, 1.2); }
  for (let n = 0; n < 12; n++) {
    c.beginPath(); c.arc(m, m, 162, Math.PI - n * Math.PI / 6, Math.PI - (n + 1) * Math.PI / 6, true); c.arc(m, m, 122, Math.PI - (n + 1) * Math.PI / 6, Math.PI - n * Math.PI / 6); c.closePath(); c.fillStyle = ["#a8442f", "#5f7a3c", "#c99a35", "#3d6f86"][n % 4]; c.fill(); c.strokeStyle = "#f1e6cc"; c.lineWidth = 1.2; c.stroke();
    const [x, y] = spot(n * 30 + 15, 142); c.save(); c.translate(x, y); c.scale(1.05, 1.05); c.translate(-12, -12); c.strokeStyle = "#f8efd8"; c.lineWidth = 2; c.stroke(new Path2D(SIGNMARKS[n])); c.restore();
  }
  c.strokeStyle = "rgba(241,230,204,.3)"; c.lineWidth = .8; for (let d = 0; d < 360; d += 10) { c.beginPath(); c.moveTo(...spot(d, 122)); c.lineTo(...spot(d, d % 30 ? 118 : 114)); c.stroke(); }
  // The Earth goes in the middle, whatever anybody says.
  c.fillStyle = "#3f77a8"; c.beginPath(); c.arc(m, m, 13, 0, 7); c.fill(); c.fillStyle = "#6f9a4c"; c.beginPath(); c.ellipse(m - 4, m - 3, 5, 6, .5, 0, 7); c.fill(); c.beginPath(); c.ellipse(m + 6, m + 4, 3.5, 5, -.4, 0, 7); c.fill();
  // Anything that would be on top of something else moves in a little.
  const put = []; c.font = "12px Alegreya, serif"; c.textAlign = "center";
  for (const w of wheel) {
    const [tint, size] = WANDERERS[w.name]; let x, y, best = -1; for (let r = 98; r > 34; r -= 7) { const at = spot(w.at, r), room = Math.min(1, ...put.map(([a, b]) => Math.max(Math.abs(a - at[0]) / 48, Math.abs(b - at[1]) / 32))); if (room > best) { best = room; [x, y] = at; } } put.push([x, y]);
    c.strokeStyle = "rgba(241,230,204,.4)"; c.lineWidth = .8; c.beginPath(); c.moveTo(...spot(w.at, 121)); c.lineTo(x, y); c.stroke();
    if (w.name === "The Sun") for (let k = 0; k < 12; k++) { c.strokeStyle = tint; c.lineWidth = 1.6; c.beginPath(); c.moveTo(x + Math.cos(k * Math.PI / 6) * 13, y + Math.sin(k * Math.PI / 6) * 13); c.lineTo(x + Math.cos(k * Math.PI / 6) * 16, y + Math.sin(k * Math.PI / 6) * 16); c.stroke(); }
    c.fillStyle = tint; c.beginPath(); c.arc(x, y, size, 0, 7); c.fill(); if (w.name === "Saturn") { c.strokeStyle = tint; c.lineWidth = 1.6; c.beginPath(); c.ellipse(x, y, 12.5, 3.5, -.3, 0, 7); c.stroke(); }
    c.lineWidth = 3; c.strokeStyle = "#101b38"; const below = y + size + (w.name === "The Sun" ? 16 : 12); c.strokeText(w.name.replace("The ", ""), x, below); c.fillStyle = "#f1e6cc"; c.fillText(w.name.replace("The ", ""), x, below);
  }
  return pic;
}

async function drawHoroscope(said = "") {
  const entering = tab !== "horoscope"; const d = await get("horoscope"); tab = "horoscope"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const says = el("p", { className: "answer bad", role: "status", hidden: !said }, said), backwards = d.wheel.filter(w => w.backwards).map(w => w.name), first = !d.cast, tried = d.right + d.wrong, snakes = d.signs.flatMap(s => s.snake);
  const ask = async (e) => { e.target.disabled = true; e.target.textContent = "They are looking into the future..."; const got = await post("horoscope", { do: "cast" }).catch(() => ({ ok: false, said: "The future is not available just now. Try again." })); await drawHoroscope(got.ok ? "" : got.said); };
  const sign = (s, n) => { const mark = el("canvas", { width: 48, height: 48, className: "signmark", "aria-hidden": "true" }), c = mark.getContext("2d"); c.scale(2, 2); c.strokeStyle = "#e0ae4d"; c.lineWidth = 2; c.lineCap = c.lineJoin = "round"; c.stroke(new Path2D(SIGNMARKS[n]));
    return el("section", { className: "sign" }, el("h3", {}, mark, s.name), el("p", { className: "small quiet" }, `${s.dates}. `, s.who.length ? s.who.flatMap((p, i) => [el("span", { className: "whole" }, link(p), i < s.who.length - 1 ? "," : "."), " "]) : null), s.text ? el("p", {}, s.text) : null, s.after ? el("p", { className: s.true ? "cametrue" : "didnot" }, s.after) : null); };
  fill(el("button", { className: "link", onclick: () => openTab("news") }, "Back"), el("h2", { className: "gap" }, "Your stars"),
    el("p", { className: "quiet" }, first ? "There is somebody in the village with a gift. They can see a whole week ahead, and are always right, as long as nobody interferes." : d.on ? `By ${d.by}. Good until ${d.until}. All of this will happen. If you do anything in the village before then, even something small, it might not.` : `By ${d.by}. This lot ran out on ${d.until}.`),
    zodiac(d.wheel), d.on ? null : el("div", { className: "row" }, el("button", { className: "action", onclick: ask }, first ? "Ask what is going to happen" : "Ask about the week to come")), says,
    tried ? el("div", { className: "weighin" }, el("span", {}, "The stars were right"), el("b", {}, String(d.right))) : null, tried ? el("div", { className: "weighin" }, el("span", {}, "Somebody had been meddling"), el("b", {}, String(d.wrong))) : null,
    first ? null : d.signs.map(sign),
    el("h3", {}, "The small print"),
    el("p", {}, "The Sun, the Moon and the planets on the wheel are where they really are today. ", backwards.length ? `${backwards.length > 1 ? `${backwards.slice(0, -1).join(", ")} and ${backwards.at(-1)}` : backwards[0]} ${backwards.length === 1 ? "is" : "are"} going backwards. ${backwards.length === 1 ? "It isn't really. It only looks" : "They aren't really. They only look"} like it from here, as a train does when another one passes it.` : "None of them is going backwards."),
    el("p", {}, `The signs were handed out more than two thousand years ago, and the sky has slid round since then. The Sun was not in the sign that ${d.moved} of the ${d.people} people here think it was on the day that they were born.`, snakes.length ? ` For ${snakes.length === 1 ? snakes[0] : `${snakes.slice(0, -1).join(", ")} and ${snakes.at(-1)}`} it was in Ophiuchus, the man holding a snake, who is not in the newspaper at all. Nobody has had the heart to tell them.` : ""));
  // Things come true while you are looking.
  const began = JSON.stringify([d.signs.map(s => s.true), d.on]), heading = content.querySelector("h2"), wait = setInterval(async () => { if (!heading.isConnected) return clearInterval(wait); const now = await get("horoscope").catch(() => null); if (now && heading.isConnected && tab === "horoscope" && JSON.stringify([now.signs.map(s => s.true), now.on]) !== began) { clearInterval(wait); drawHoroscope().catch(() => {}); } }, 3000);
}
