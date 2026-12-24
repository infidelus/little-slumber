/* A map to keep: the whole village on one sheet of A4, with everybody's name on it. */
"use strict";

const SHEET = { w: 2970, h: 2100, x: 165, y: 176, wide: 2640 };          // ten to the millimetre
const SURVEYED = { spring: "between showers", summer: "with a sandwich", autumn: "in wellingtons", winter: "by somebody with cold hands" };

/* "Gwen, Leonard and Pip Dimmock, and Walter Bramble" */
function household(folk) {
  const names = new Map(); for (const p of folk) names.set(p.last, [...(names.get(p.last) || []), p.first]);
  const and = (l) => l.length < 2 ? l.join("") : `${l.slice(0, -1).join(", ")} and ${l[l.length - 1]}`;
  return [...names].map(([last, first]) => `${and(first)} ${last}`).join("; ");
}

async function drawWallMap() {
  const folk = await get("people"); await document.fonts.ready; await Promise.all(["40px Fell", "italic 40px Fell", "700 24px Alegreya", "24px Alegreya", "italic 24px Alegreya"].map(f => document.fonts.load(f)));
  const page = el("canvas", { width: SHEET.w, height: SHEET.h, className: "wallmap", role: "img", "aria-label": `A map of ${world.names.village}, showing who lives where` }), c = page.getContext("2d");
  const k = SHEET.wide / (painter.w * CELL), high = painter.h * CELL * k, at = (x, y) => [SHEET.x + x * CELL * k, SHEET.y + y * CELL * k];
  // Paper, and a frame with a square in each corner.
  c.fillStyle = "#f3ecd9"; c.fillRect(0, 0, SHEET.w, SHEET.h);
  c.fillStyle = "#c9b98f22"; for (let i = 0; i < 900; i++) { c.beginPath(); c.arc(scatter(i, 1) * SHEET.w, scatter(i, 2) * SHEET.h, 3 + scatter(i, 3) * 26, 0, 7); c.fill(); }
  c.strokeStyle = INK; c.lineWidth = 7; c.strokeRect(48, 48, SHEET.w - 96, SHEET.h - 96); c.lineWidth = 2; c.strokeRect(64, 64, SHEET.w - 128, SHEET.h - 128);
  for (const x of [56, SHEET.w - 56]) for (const y of [56, SHEET.h - 56]) { c.fillStyle = "#c4453a"; c.fillRect(x - 15, y - 15, 30, 30); c.lineWidth = 3; c.strokeRect(x - 15, y - 15, 30, 30); }
  // The village, slightly faded.
  c.imageSmoothingQuality = "high"; c.drawImage(painter.sheet, SHEET.x, SHEET.y, SHEET.wide, high);
  c.fillStyle = "#f3ecd92e"; c.fillRect(SHEET.x, SHEET.y, SHEET.wide, high); c.strokeStyle = INK; c.lineWidth = 5; c.strokeRect(SHEET.x, SHEET.y, SHEET.wide, high);

  c.textBaseline = "alphabetic"; c.fillStyle = "#223f3a"; c.textAlign = "center"; c.font = "84px Fell, Georgia, serif"; c.fillText(world.names.village, SHEET.w / 2, 142);
  c.font = "italic 32px Alegreya, Georgia, serif"; c.fillStyle = "#6b6255"; const [, day, month, year] = state.date.split(" ");
  c.textAlign = "left"; c.fillText(`Surveyed on ${day} ${month} ${year}, ${SURVEYED[state.season]}`, SHEET.x, 148);
  c.textAlign = "right"; c.fillText(`${folk.length} people, ${state.cats.length} cat${state.cats.length === 1 ? "" : "s"}, and more ducks than that`, SHEET.x + SHEET.wide, 148);

  if (!state.frozen) for (const [x, y, size, way] of [[21.6, 29.2, 1.5, 1], [23.4, 28.7, 1.2, 1], [24.9, 29.6, 1.5, -1]]) { const [a, b] = at(x - 23 + world.places.pond.x, y - 31 + world.places.pond.y); c.save(); c.translate(a, b); c.scale(way, 1); duckOn(c, 0, 0, size); c.restore(); }

  // Names on ribbons, each put where it hides the least of anything else.
  const taken = [], walls = Object.values(world.places).filter(p => !p.outdoors).map(p => [p, ...at(p.x, p.y - .6), p.w * CELL * k, (p.h + .4) * CELL * k]);
  const over = (l, t, w, h, a, b, p, q) => Math.max(0, Math.min(l + w, a + p) - Math.max(l, a)) * Math.max(0, Math.min(t + h, b + q) - Math.max(t, b));
  const label = (text, x, y, note, own) => {
    c.font = "700 27px Alegreya, Georgia, serif"; const w = Math.max(c.measureText(text).width, note ? (c.font = "italic 23px Alegreya, Georgia, serif", c.measureText(note).width) : 0) + 26, h = note ? 62 : 38;
    let best = null;
    for (const dx of [0, -40, 40, -80, 80, -120, 120]) for (const dy of [0, 14, 42, -42, 70]) {
      const l = Math.max(SHEET.x + 8, Math.min(SHEET.x + SHEET.wide - w - 8, x - w / 2 + dx)), t = Math.max(SHEET.y + 8, Math.min(SHEET.y + high - h - 8, y + dy));
      let bad = Math.abs(dx) * 6 + Math.abs(dy) * 12; for (const [a, b, p, q] of taken) bad += over(l - 4, t - 4, w + 8, h + 8, a, b, p, q) * 9; for (const [p, a, b, m, n] of walls) bad += over(l, t, w, h, a, b, m, n) * (p === own ? 2 : 1.2);
      if (!best || bad < best[0]) best = [bad, l, t];
    }
    y = best[2]; x = best[1] + w / 2;
    taken.push([x - w / 2, y, w, h]); c.fillStyle = "#fbf6e8f2"; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.roundRect(x - w / 2, y, w, h, 5); c.fill(); c.stroke();
    c.textAlign = "center"; c.fillStyle = INK; c.font = "700 27px Alegreya, Georgia, serif"; c.fillText(text, x, y + 28); if (note) { c.font = "italic 23px Alegreya, Georgia, serif"; c.fillText(note, x, y + 53); }
  };
  const big = (t) => t.replace(/^the /, "").replace(/^./, l => l.toUpperCase()), places = Object.values(world.places), homes = places.filter(p => p.kind === "home");
  const NOTES = { pond: "Here be ducks", bridge: "Fish, in theory", wood: "Mostly trees", field: "Contains ring-pulls", allotments: "Do not touch the leeks" };
  if ((state.wild || []).length > 6) NOTES.wood = "Something is looking at you";
  for (const p of [...homes, ...places.filter(q => q.kind !== "home" && q.kind !== "churchyard")]) {
    const low = { pond: .6, bridge: 1.9, field: -1.4, wood: 0, green: -2.6, allotments: 4.4 }[p.kind], [x, y] = p.outdoors ? at(p.x + .5, p.y + low) : at(p.x + p.w / 2, p.y + p.h + .1);
    label(big(p.name), x, y, NOTES[p.kind] || "", p);
  }

  // North, roughly.
  const [nx, ny] = [SHEET.x + SHEET.wide - 100, SHEET.y + high - 110]; c.fillStyle = "#fbf6e8e6"; c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.arc(nx, ny, 74, 0, 7); c.fill(); c.stroke();
  for (let i = 0; i < 8; i++) { c.save(); c.translate(nx, ny); c.rotate(i * Math.PI / 4); const r = i % 2 ? 30 : 48; for (const s of [-1, 1]) { c.fillStyle = s > 0 ? INK : i ? "#fbf6e8" : "#c4453a"; c.beginPath(); c.moveTo(0, -r); c.lineTo(s * 9, -10); c.lineTo(0, 0); c.closePath(); c.fill(); c.lineWidth = 1.5; c.stroke(); } c.restore(); }
  c.fillStyle = INK; c.textAlign = "center"; c.font = "26px Fell, Georgia, serif"; c.fillText("N", nx, ny - 51);

  // Who lives where, in as large a type as will fit.
  const list = homes.map(p => [p.name, folk.filter(f => f.home === p.id)]).sort((a, b) => a[0].localeCompare(b[0])), top = SHEET.y + high + 44, room = SHEET.h - 74 - top, inPub = folk.filter(f => !homes.some(h => h.id === f.home));
  if (inPub.length) list.push(["Upstairs at " + world.places.pub.name.replace(/^The /, "the "), inPub]);
  const columns = 5, gap = 34, wide = (SHEET.wide - gap * (columns - 1)) / columns;
  const wrap = (text, font) => { c.font = font; const lines = [""]; for (const w of text.split(" ")) { const next = (lines[lines.length - 1] + " " + w).trim(); if (c.measureText(next).width > wide) lines.push(w); else lines[lines.length - 1] = next; } return lines; };
  for (let size = 30; size > 14; size -= 1) {
    const blocks = list.map(([name, who]) => [name, wrap(who.length ? household(who) : "To let. Slightly haunted.", `${who.length ? "" : "italic "}${size}px Alegreya, Georgia, serif`), who.length]);
    const spots = []; let col = 0, y = 0; for (const b of blocks) { const need = (b[1].length + 1) * size * 1.08; if (y + need > room) { col++; y = 0; } spots.push([col, y]); y += need + size * .42; }
    if (col >= columns) continue;
    c.textAlign = "left"; blocks.forEach(([name, lines, lived], i) => {
      const x = SHEET.x + spots[i][0] * (wide + gap); let v = top + spots[i][1] + size * .5; c.fillStyle = "#223f3a"; c.font = `700 ${size}px Alegreya, Georgia, serif`; c.fillText(name, x, v);
      c.fillStyle = INK; c.font = `${lived ? "" : "italic "}${size}px Alegreya, Georgia, serif`; for (const l of lines) { v += size * 1.08; c.fillText(l, x, v); }
    }); break;
  }
  return page;
}

async function openWallMap() {
  const page = await drawWallMap(), before = document.activeElement;
  const close = () => { reader.remove(); document.removeEventListener("keydown", key); if (before && before.isConnected) before.focus(); }, key = (e) => { if (e.key === "Escape") close(); };
  const print = el("button", { className: "action", onclick: () => window.print() }, "Print it");
  const save = el("button", { className: "action plain", onclick: () => { const a = el("a", { download: `A map of ${world.names.village}.png` }); a.href = page.toDataURL("image/png"); a.click(); save.textContent = "Saved in your Downloads folder"; } }, "Save it as a picture");
  const reader = el("div", { id: "reader", role: "dialog", "aria-modal": "true", "aria-label": `A map of ${world.names.village}` }, el("div", { className: "row tools" }, print, save, el("button", { className: "action plain", onclick: close }, "Roll it up")), page);
  document.body.append(reader); document.addEventListener("keydown", key); print.focus();
}
