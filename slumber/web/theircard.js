/* A postcard from somebody who lives here. You can change what it says, and save it as a picture (see slumber/theircard.py). */
"use strict";

const CARDW = 1500, CARDH = 1230;
/* As many lines as it needs, no wider than this. A new line in the writing is a new line on the card. */
function writtenLines(c, text, wide) {
  return text.split("\n").flatMap(part => { const lines = [""]; for (const word of part.split(/\s+/)) { const now = lines.at(-1), next = now ? `${now} ${word}` : word; if (c.measureText(next).width > wide && now) lines.push(word); else lines[lines.length - 1] = next; } return lines; });
}
function paintTheirCard(card, p, picture, { to, text, from }) {
  const c = card.getContext("2d"), edge = 44; c.setTransform(1, 0, 0, 1, 0, 0); c.textAlign = "left"; c.textBaseline = "alphabetic"; c.lineJoin = c.lineCap = "round"; c.fillStyle = "#f6f0df"; c.fillRect(0, 0, CARDW, CARDH);
  const tall = Math.round((CARDW - edge * 2) * 600 / 1488); c.imageSmoothingQuality = "high"; c.drawImage(picture, edge, edge, CARDW - edge * 2, tall); c.strokeStyle = INK; c.lineWidth = 4; c.strokeRect(edge, edge, CARDW - edge * 2, tall);
  c.font = "46px Fell, Georgia, serif"; c.fillStyle = "#233f3a"; const top = edge + tall; c.fillText(`Greetings from ${world.names.village}`, edge, top + 58);
  c.strokeStyle = "#cbbd98"; c.lineWidth = 3; c.beginPath(); c.moveTo(1010, top + 90); c.lineTo(1010, CARDH - 44); c.stroke();
  /* What they've got to say, in writing that gets smaller if there's a lot of it. */
  let size = 51, lines; const room = CARDH - 60 - (top + 92); do { size--; c.font = `italic ${size}px Fell, Georgia, serif`; lines = [...(to ? [`Dear ${to},`] : []), ...writtenLines(c, text, 930), from]; } while (lines.length * size * 1.16 > room && size > 17);
  c.fillStyle = "#2c3f6b"; lines.forEach((line, i) => c.fillText(line, edge + (i === lines.length - 1 ? 60 : 0), top + 92 + size + i * size * 1.16));
  /* The stamp has got the duck on it. They all have. */
  const x = 1286, y = top + 26; c.fillStyle = "#fffdf6"; c.strokeStyle = "#cbbd98"; c.lineWidth = 2; c.beginPath(); c.rect(x, y, 170, 196); c.fill(); c.stroke(); c.fillStyle = "#f6f0df"; for (let i = 0; i <= 8; i++) for (const [a, b] of [[x + i * 21.2, y], [x + i * 21.2, y + 196], [x, y + i * 24.5], [x + 170, y + i * 24.5]]) { c.beginPath(); c.arc(a, b, 6, 0, 7); c.fill(); }
  c.fillStyle = "#6f9fb0"; c.fillRect(x + 17, y + 17, 136, 162); c.save(); c.translate(x + 82, y + 138); c.scale(1.9, 1.9); c.strokeStyle = INK; c.lineWidth = 1.7; c.fillStyle = "#fffaf0"; c.beginPath(); c.moveTo(-28, -26); c.quadraticCurveTo(-26, -2, 0, -2); c.quadraticCurveTo(24, -2, 22, -22); c.quadraticCurveTo(10, -28, 0, -22); c.quadraticCurveTo(-14, -16, -28, -26); c.fill(); c.stroke(); c.beginPath(); c.arc(14, -34, 11, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#e08a2c"; c.beginPath(); c.moveTo(24, -36); c.lineTo(35, -31); c.lineTo(24, -28); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(17, -37, 1.8, 0, 7); c.fill(); c.restore();
  c.fillStyle = "#fffaf0"; c.font = "30px Fell, Georgia, serif"; c.fillText("2d", x + 26, y + 46);
  c.save(); c.translate(1218, y + 118); c.rotate(-.16); c.strokeStyle = c.fillStyle = "#3b3b46c0"; c.lineWidth = 4; c.beginPath(); c.arc(0, 0, 74, 0, 7); c.stroke(); c.beginPath(); c.arc(0, 0, 52, 0, 7); c.stroke(); c.textAlign = "center"; c.font = "24px Fell, Georgia, serif"; const [day, month, year] = state.date.replace(/^\w+ /, "").split(" "); c.fillText(`${day} ${month.slice(0, 3)}`, 0, -4); c.fillText(year, 0, 24); for (let i = 0; i < 4; i++) { c.beginPath(); for (let a = 78; a < 210; a += 6) c.lineTo(a, -36 + i * 24 + Math.sin(a / 13) * 6); c.stroke(); } c.restore();
  c.textAlign = "left"; c.strokeStyle = "#a99b78"; c.lineWidth = 2.4; for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(1048, y + 292 + i * 62); c.lineTo(1456, y + 292 + i * 62); c.stroke(); } if (to) { let big = 46; do c.font = `italic ${--big}px Fell, Georgia, serif`; while (c.measureText(to).width > 400 && big > 16); c.fillStyle = "#2c3f6b"; c.fillText(to, 1054, y + 282); }
}

/* The card that was being written, in case somebody goes to look at something and comes back. */
let halfWritten = null;
async function drawTheirCard(p, carryOn) {
  if (!p) { if (!halfWritten) return openTab("news"); p = halfWritten.p; carryOn = true; }
  let go = 0; const first = await get(`theircard?id=${p.id}&go=0`), back = () => p.id === state.you ? drawYou().catch(() => {}) : showPerson(p.id); tab = "theircard"; chosen = null; content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  try { await Promise.all([document.fonts.load("italic 40px Fell"), document.fonts.load("40px Fell")]); } catch { /* It'll be in another sort of writing. */ }
  const picture = likenessOf({ ...p, thinking: null }), card = el("canvas", { width: CARDW, height: CARDH, className: "bench theircard", role: "img", "aria-label": `A postcard, with a picture of ${p.first} on it` });
  const to = el("input", { type: "text", maxLength: 24, autocomplete: "off", placeholder: "Whoever it’s for" }), text = el("textarea", { rows: 7, maxLength: first.longest + 80, value: first.text }), from = el("input", { type: "text", maxLength: 40, autocomplete: "off", value: `${first.love} ${first.first}` });
  if (carryOn && halfWritten) { to.value = halfWritten.to; text.value = halfWritten.text; from.value = halfWritten.from; }
  const show = () => { halfWritten = { p, to: to.value, text: text.value, from: from.value }; paintTheirCard(card, p, picture, { to: to.value.trim(), text: text.value.trim(), from: from.value.trim() }); }; for (const one of [to, text, from]) one.oninput = show;
  const other = el("button", { className: "action plain", onclick: async () => { const got = await get(`theircard?id=${p.id}&go=${++go}`).catch(() => null); if (got && card.isConnected) { text.value = got.text; show(); } } }, "Say something else");
  const said = el("p", { className: "quiet", role: "status" }), save = el("button", { className: "action", onclick: () => { el("a", { download: `A postcard from ${p.name}.png`, href: card.toDataURL("image/png") }).click(); said.textContent = "It’s in your Downloads folder, and you can send it to anybody you like."; } }, "Save the postcard");
  show(); fill(el("button", { className: "link", onclick: back }, "Back"), el("h2", { className: "gap" }, first.you ? "A postcard from you" : `A postcard from ${p.first}`), card, el("p", {}, first.you ? "It’s about what you’ve been doing. You can change any of it." : `${p.first} has had a go at it, and it’s all about what’s really been happening. You can change any of it.`),
    el("div", { className: "movein cardform" }, formRow("To", to), formRow("What it says", text), formRow("From", from)), el("div", { className: "row gap" }, save, other), said);
}
