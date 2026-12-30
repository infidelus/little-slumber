/* Somebody that you know, and what everybody looks like (see slumber/neighbour.py). */
"use strict";

/* What colour people are. The first few are handed out by number. The others are only for anybody who has been given them. */
const SKIN_COLOURS = ["#f0cfae", "#e8bd95", "#c99266", "#9a6844", "#f3d9c0", "#6d4630"], SKIN_NAMES = ["Fair", "Light", "Tan", "Brown", "Pale", "Dark brown"];
const HAIR_COLOURS = ["#5b3a24", "#2f2622", "#b98a4a", "#8d4a2b", "#e3c26a", "#c2562a", "#a5a39d", "#eceae4"], HAIR_NAMES = ["Brown", "Black", "Light brown", "Chestnut", "Blonde", "Ginger", "Grey", "White"];
/* Somebody's colours, from the number in their id. "Own" is set if they were chosen, and then they don't go grey at 63 like everybody else. */
function coloursOf(n) {
  const own = state && state.looks && state.looks[`p${n}`]; if (own) return { skin: SKIN_COLOURS[own[0]], hair: HAIR_COLOURS[own[1]], own: true };
  return { skin: SKIN_COLOURS[Math.floor(scatter(n, 5) * 5)], hair: HAIR_COLOURS[Math.floor(scatter(n, 6) * 4)] };
}
const hairOf = (f, grey = "#dcdad4") => f.own ? (f.age < 30 && HAIR_COLOURS.indexOf(f.hair) > 5 ? HAIR_COLOURS[0] : f.hair) : f.age > 62 ? grey : f.hair;

/* The form for what somebody is like. It's the same one for you as it is for anybody that you know. */
const pickFrom = (name, list, first) => el("select", { name }, first ? el("option", { value: "" }, first) : null, list.map(o => Array.isArray(o) ? el("option", { value: o[0] }, o[1]) : el("option", { value: o }, cap1(o))));
const formRow = (label, input) => el("label", {}, label, input);
const traitsFrom = (list) => list.map(([t]) => [t, { early: "Early bird", nightowl: "Night owl" }[t] || cap1(t)]);
function swatches(name, label, colours, names, chosen) {
  return el("fieldset", { className: "swatches" }, el("legend", {}, label), el("div", {}, colours.map((colour, i) => { const one = el("input", { type: "radio", name, value: i, checked: i === chosen, "aria-label": names[i], title: names[i] }); one.style.backgroundColor = colour; return one; })));
}
const ownColours = () => [swatches("skin", "Skin", SKIN_COLOURS, SKIN_NAMES, 1), swatches("hair", "Hair", HAIR_COLOURS, HAIR_NAMES, 0)];
/* Pick everything at random, apart from their name. */
function anyOldHow(form, ages = [18, 87]) {
  for (const s of form.querySelectorAll("select")) if (!["pronoun", "home", "job"].includes(s.name)) s.selectedIndex = Math.floor(Math.random() * s.options.length);
  for (const name of ["skin", "hair"]) { const all = form.querySelectorAll(`[name=${name}]`); all[Math.floor(Math.random() * all.length)].checked = true; }
  const { one, two, age } = form.elements; if (one.value === two.value) two.selectedIndex = (one.selectedIndex + 1) % two.options.length; age.value = ages[0] + Math.floor(Math.random() * (ages[1] - ages[0] + 1));
}
/* Whoever it is, standing outside. The boxes haven't arrived yet. */
function onTheStep(form, about) {
  const glass = el("canvas", { width: 744, height: 260, className: "bench", role: "img", "aria-label": about }), c = glass.getContext("2d"), began = performance.now();
  requestAnimationFrame(function paint(now) {
    if (!glass.isConnected && now - began > 1000) return; const f = Object.fromEntries(new FormData(form)), old = pen, mine = state.you;
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#cfe0e4"; c.fillRect(0, 0, 372, 130); c.fillStyle = "#a9b96a"; c.fillRect(0, 98, 372, 32); c.fillStyle = "#dcc9a0"; c.fillRect(150, 98, 72, 32);
    c.strokeStyle = INK; c.lineWidth = 1.5; c.fillStyle = "#e9d9b8"; c.fillRect(120, -8, 132, 108); c.strokeRect(120, -8, 132, 108); c.fillStyle = "#3f6a99"; c.fillRect(170, 28, 32, 72); c.strokeRect(170, 28, 32, 72); c.fillStyle = "#e0a93f"; c.beginPath(); c.arc(196, 66, 2, 0, 7); c.fill();
    for (const x of [132, 216]) { c.fillStyle = "#fbf6e8"; c.fillRect(x, 30, 24, 28); c.strokeRect(x, 30, 24, 28); c.beginPath(); c.moveTo(x + 12, 30); c.lineTo(x + 12, 58); c.moveTo(x, 44); c.lineTo(x + 24, 44); c.stroke(); }
    for (const [x, y, w, h] of [[250, 84, 34, 28], [284, 92, 26, 20], [256, 64, 24, 20], [66, 88, 38, 24]]) { c.fillStyle = "#c79a62"; c.fillRect(x, y, w, h); c.strokeRect(x, y, w, h); c.fillStyle = "#e6cf9f"; c.fillRect(x + w / 2 - 3, y + .8, 6, h - 1.6); }
    c.save(); c.translate(186, 120); c.scale(3, 3); pen = c; state.you = null; try { drawFigure({ coat: f.coat, hat: f.hat, height: f.height, age: f.age === "" ? 45 : Number(f.age), skin: SKIN_COLOURS[f.skin], hair: HAIR_COLOURS[f.hair], own: true, seed: .5, id: "other", x: 0, y: 0, moving: false, dog: (f.dog || "").trim() }, now); } finally { pen = old; state.you = mine; } c.restore();
    requestAnimationFrame(paint);
  });
  return glass;
}

/* Something different to wear, for you, or for anybody that you've brought. */
async function drawDress(p) {
  const d = await get("neighbour"); tab = "neighbour"; chosen = null; content.scrollTop = 0; const n = Number(p.id.slice(1)), now = coloursOf(n), trouble = el("p", { className: "answer", role: "alert", hidden: true }), choose = (name, list, value) => { const box = pickFrom(name, list); box.value = value; return box; };
  const form = el("form", { className: "movein", onsubmit: async (e) => {
    e.preventDefault(); const got = await post("neighbour", { do: "looks", who: p.id, ...Object.fromEntries(new FormData(form)) }).catch(() => ({ ok: false, said: "That didn’t make sense to anybody." })); if (!form.isConnected) return; if (!got.ok) { trouble.hidden = false; trouble.textContent = got.said; return; }
    await update(); const f = figures.get(p.id); if (f) Object.assign(f, coloursOf(n)); if (p.id === state.you) drawYou(got.said).catch(() => {}); else showPerson(p.id);
  } }, swatches("skin", "Skin", SKIN_COLOURS, SKIN_NAMES, SKIN_COLOURS.indexOf(now.skin)), swatches("hair", "Hair", HAIR_COLOURS, HAIR_NAMES, !now.own && p.age > 62 ? 6 : HAIR_COLOURS.indexOf(now.hair)), formRow("Coat", choose("coat", d.coats, p.coat)), formRow("Hat", choose("hat", d.hats, p.hat)), formRow("Height", choose("height", d.heights, p.height)),
    el("input", { type: "hidden", name: "age", value: p.age }), el("input", { type: "hidden", name: "dog", value: p.dog || "" }), trouble, el("div", { className: "row" }, el("button", { className: "action", type: "submit" }, "Wear that"), el("button", { className: "action plain", type: "button", onclick: () => p.id === state.you ? drawYou().catch(() => {}) : showPerson(p.id) }, "Leave it")));
  fill(el("h2", {}, p.id === state.you ? "Something different to wear" : `What ${p.first} looks like`), onTheStep(form, `${p.first}, as they’ll look`), form);
}

async function drawNeighbour(said = "") {
  const d = await get("neighbour"), entering = tab !== "neighbour"; tab = "neighbour"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const send = async (body) => { const got = await post("neighbour", body).catch(() => ({ ok: false, said: "That didn’t make sense to anybody." })); if (tab !== "neighbour") return got; if (got.ok) await update(); return got; };
  const trouble = el("p", { className: "answer", role: "alert", hidden: true }), traits = traitsFrom(d.traits), two = pickFrom("two", traits); two.selectedIndex = 2;
  const parts = [...new Set(d.homes.map(h => h.part))], where = el("select", { name: "home" }, parts.map(part => el("optgroup", { label: part }, d.homes.filter(h => h.part === part).map(h => el("option", { value: h.value }, h.text)))));
  const name = (which) => el("input", { type: "text", name: which, maxLength: 20, required: true, autocomplete: "off" });
  const form = el("form", { className: "movein", onsubmit: async (e) => {
    e.preventDefault(); const f = Object.fromEntries(new FormData(form)); f.traits = [f.one, f.two];
    const got = f.one === f.two ? { ok: false, said: "Choose two different things about them." } : await send({ do: "bring", ...f });
    if (tab !== "neighbour" || chosen) return; if (!got.ok) { trouble.hidden = false; trouble.textContent = got.said; trouble.scrollIntoView({ block: "nearest" }); return; } content.scrollTop = 0; await drawNeighbour(got.said);
  } }, formRow("First name", name("first")), formRow("Surname", name("last")), formRow("Age", el("input", { type: "number", name: "age", min: 0, max: 105, value: 45, required: true })), formRow("People should say", pickFrom("pronoun", [["they", "They"], ["she", "She"], ["he", "He"]])),
    formRow("Where they’ll live", where), formRow("What they do", pickFrom("job", d.jobs.map(j => [j.value, j.text]), "Nothing in particular")),
    formRow("One thing about them", pickFrom("one", traits)), formRow("And another", two), formRow("Hobby", pickFrom("hobby", d.hobbies)), ownColours(), formRow("Coat", pickFrom("coat", d.coats)), formRow("Hat", pickFrom("hat", d.hats)), formRow("Height", pickFrom("height", d.heights)),
    formRow("Their dog", el("input", { type: "text", name: "dog", maxLength: 20, autocomplete: "off", placeholder: "Its name, if they’ve got one" })), trouble,
    el("div", { className: "row" }, el("button", { className: "action", type: "submit" }, "Bring them in"), el("button", { className: "action plain", type: "button", onclick: () => anyOldHow(form) }, "Choose for me")));
  const row = (p) => {
    const ask = el("button", { className: "action plain" }, "Send home"), line = el("div", { className: "line asked" }, facesIn({ who: [p.id] }), el("div", {}, link(p), el("span", { className: "quiet" }, `, ${p.title}, ${p.age}. ${cap1(p.home)}.`)), ask);
    ask.setAttribute("aria-label", `Send ${p.first} home`);
    ask.onclick = async () => { if (!ask.dataset.sure) { ask.dataset.sure = "1"; ask.textContent = "Really?"; ask.setAttribute("aria-label", `Really send ${p.first} home?`); return; } const got = await send({ do: "home", who: p.id }); if (tab === "neighbour" && !chosen) await drawNeighbour(got.said); };
    return line;
  };
  const big = el("input", { type: "checkbox", id: "bigthings", checked: d.big, onchange: async () => { const got = await send({ do: "big", big: big.checked }); if (tab !== "neighbour" || chosen) return; await drawNeighbour(got.said); const box = $("#bigthings"); if (box) box.focus({ preventScroll: true }); } });
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Somebody you know"), el("p", { className: "answer", role: "status", hidden: !said }, said),
    d.people.length ? [el("h3", {}, "Who you’ve brought"), d.people.map(row), el("p", { className: "quiet" }, "If you’d like to tell somebody how they’re getting on, there’s a postcard on each of their pages. You can save it as a picture, and send it to the real one."),
      el("label", { className: "byitself bigthings" }, big, el("span", {}, "Big things can happen to them", el("small", {}, "Weddings, babies, moving away, and dying. If you leave this alone, then none of it will."))), el("h3", {}, "And somebody else")]
      : el("p", {}, "Bring in your friends, or your family, or anybody else that you’d like to see here. They’ll have a job, and opinions, and people will talk about them."),
    d.full ? el("p", {}, "The village is full. People are standing in the pond.") : [onTheStep(form, "Whoever it is, as they’ll look"), form],
    el("p", { className: "quiet gap" }, "Their names stay on this computer, with the rest of the village. If you send somebody to visit a friend’s village, then the gossip goes with them, and it might be about anybody."));
}
