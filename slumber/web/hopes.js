/* The jar in the church porch. Nobody signs anything. */
"use strict";

async function drawHopes(last = null) {
  const d = await get("hopes"), entering = tab !== "hopes"; if (!entering && !last && content.querySelector(".slip select:focus")) return; tab = "hopes"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const W = 372, H = 150, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench", role: "img", "aria-label": `A jam jar on a stone shelf, with ${d.slips.length || "no"} slips of paper in it` }), c = pic.getContext("2d");
  const send = async (n, body) => { const got = await post("hopes", { n, ...body }).catch(() => ({ said: "The church is locked." })); if (tab === "hopes") await drawHopes({ n, said: got.said }); };
  const slip = (s) => {
    const pick = el("select", { "aria-label": "Who wrote it?" }, el("option", { value: "" }, "Who wrote it?"), d.people.map(([id, name]) => el("option", { value: id }, name)));
    const ask = el("button", { className: "action", disabled: true, onclick: () => { ask.disabled = true; send(s.n, { do: "guess", who: pick.value }).catch(() => {}); } }, "Ask them"); pick.onchange = () => { ask.disabled = !pick.value; };
    return el("section", { className: "slip" }, el("blockquote", {}, s.text), s.found ? null : [el("ul", {}, s.clues.map(t => el("li", {}, t))), s.more ? el("p", { className: "small" }, "Somebody may notice more in a day or two.") : null],
      last && last.n === s.n ? el("p", { role: "status" }, el("b", {}, last.said)) : null, s.wrong.length ? el("p", { className: "small" }, `It was not ${s.wrong.join(", or ")}.`) : null,
      s.found ? [el("p", {}, "This is ", link(s.who), "'s."), el("button", { className: "action", onclick: (e) => { e.target.disabled = true; send(s.n, { do: "grant" }).catch(() => {}); } }, s.favour)] : s.asked ? el("p", { className: "small" }, "You have asked one person about this today, and that is enough. Try again tomorrow.") : el("div", { className: "row" }, pick, ask));
  };
  const gone = last && !d.slips.some(s => s.n === last.n);
  fill(el("button", { className: "link", onclick: () => openTab("news") }, "Back"), el("h2", { className: "gap" }, "The jar in the porch"), pic,
    el("p", { className: "gap" }, "People leave slips in here about things that they would like, and would never ask for. Nobody signs them. If you can work out whose it is, you might be able to do something about it."),
    gone ? el("p", { className: "answer", role: "status" }, last.said) : null, d.slips.length ? d.slips.map(slip) : el("p", { className: "answer" }, "The jar is empty today. Somebody will be along in the morning, when they think that nobody is looking."),
    d.granted.length ? [el("h3", { className: "gap" }, "Seen to, quietly"), el("p", { className: "quiet" }, d.many === 1 ? "One so far. Nobody knows that it was you." : `${d.many} so far. Nobody knows that it was you.`), d.granted.map(g => el("div", { className: "line" }, link(g), el("br"), el("i", {}, g.text), el("br"), g.after))] : null);
  // The porch: a stone shelf, a window with the light coming in, a notice, and the jar.
  c.scale(2, 2); c.fillStyle = "#b9b1a0"; c.fillRect(0, 0, W, H); c.strokeStyle = "#a39b89"; c.lineWidth = 1; for (let y = 0; y < 5; y++) for (let x = -1; x < 8; x++) c.strokeRect(x * 56 + (y % 2) * 28, y * 26, 56, 26);
  c.fillStyle = "#f4e6b0"; c.strokeStyle = "#5d5547"; c.lineWidth = 4; c.beginPath(); c.moveTo(40, 100); c.lineTo(40, 48); c.quadraticCurveTo(44, 24, 66, 14); c.quadraticCurveTo(88, 24, 92, 48); c.lineTo(92, 100); c.closePath(); c.fill(); c.stroke(); c.lineWidth = 1.5; c.beginPath(); c.moveTo(66, 14); c.lineTo(66, 100); c.moveTo(40, 58); c.lineTo(92, 58); c.stroke();
  c.fillStyle = "#fff3c238"; c.beginPath(); c.moveTo(66, 14); c.lineTo(92, 60); c.lineTo(290, 128); c.lineTo(150, 128); c.closePath(); c.fill();
  c.save(); c.translate(268, 24); c.rotate(.03); c.fillStyle = "#f7f0dc"; c.fillRect(0, 0, 88, 74); c.strokeStyle = INK; c.lineWidth = 1; c.strokeRect(0, 0, 88, 74); c.fillStyle = INK; c.textAlign = "center"; c.font = "11px Fell, Georgia, serif"; ["FLOWERS", "Would whoever", "is taking the", "cushions please", "bring them", "back"].forEach((t, i) => c.fillText(t, 44, 14 + i * 11)); c.fillStyle = "#a8322a"; c.beginPath(); c.arc(44, 2, 2.5, 0, 7); c.fill(); c.restore();
  c.fillStyle = "#8d8573"; c.fillRect(0, 126, W, 24); c.fillStyle = "#cdc5b3"; c.fillRect(0, 120, W, 8);
  const slips = ["#f7f0dc", "#e9dcbb", "#f3e3d6"]; d.slips.forEach((s, i) => { c.save(); c.translate(180 + (i % 2) * 14, 106 - i * 17); c.rotate([-.4, .35, -.15][i % 3]); c.fillStyle = slips[i % 3]; c.strokeStyle = INK; c.lineWidth = 1; c.fillRect(-13, -9, 26, 18); c.strokeRect(-13, -9, 26, 18); c.beginPath(); for (const y of [-4, 0, 4]) { c.moveTo(-9, y); c.lineTo(9 - (y + 4), y); } c.stroke(); c.restore(); });
  c.fillStyle = "#dcecef55"; c.strokeStyle = "#4a5a60"; c.lineWidth = 2; c.beginPath(); c.roundRect(156, 48, 62, 73, 9); c.fill(); c.stroke(); c.fillStyle = "#a8433a"; c.strokeStyle = INK; c.lineWidth = 1.3; c.fillRect(160, 38, 54, 11); c.strokeRect(160, 38, 54, 11); c.fillStyle = "#2b2622"; c.fillRect(177, 36, 20, 3); c.strokeStyle = "#ffffffaa"; c.lineWidth = 3; c.beginPath(); c.moveTo(163, 60); c.lineTo(163, 104); c.stroke();
}
