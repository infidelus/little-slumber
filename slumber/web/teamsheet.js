/* The team sheet: eleven places, and a village to fill them from. What it's all worth is worked out in slumber/teamsheet.py. */
"use strict";

const TEAM = { ids: null, at: 0, sport: "", order: "name" };
const PITCHSIDE = { w: 372, h: 350 };

/* The pitch, looking down on it. The places are put on top of this, so that they can be buttons. */
function paintPitch(kind) {
  const pic = el("canvas", { width: PITCHSIDE.w * 2, height: PITCHSIDE.h * 2, "aria-hidden": "true" }), c = pic.getContext("2d"), { w, h } = PITCHSIDE; c.scale(2, 2);
  for (let i = 0; i < 10; i++) { c.fillStyle = i % 2 ? "#6f9d55" : "#7aa85e"; c.fillRect(0, i * h / 10, w, h / 10); }
  c.strokeStyle = "#f4f1e3cc"; c.lineWidth = 2;
  if (kind === "football") {
    c.strokeRect(12, 12, w - 24, h - 24); c.beginPath(); c.moveTo(12, 96); c.lineTo(w - 12, 96); c.stroke(); c.beginPath(); c.arc(w / 2, 96, 40, 0, 7); c.stroke(); c.strokeRect(w / 2 - 84, h - 88, 168, 76); c.strokeRect(w / 2 - 38, h - 44, 76, 32);
    c.fillStyle = "#6b4a2f"; c.strokeStyle = INK; c.lineWidth = 1.5; for (const [x, y] of [[72, 206], [262, 172]]) { c.beginPath(); c.ellipse(x, y, 7, 4.5, 0, 0, 7); c.fill(); c.stroke(); }      // molehills
  } else {
    c.beginPath(); c.ellipse(w / 2, h / 2 - 20, w / 2 - 12, h / 2 - 26, 0, 0, 7); c.stroke(); c.fillStyle = "#d8c58e"; c.fillRect(w / 2 - 24, 74, 48, 136); c.beginPath(); for (const y of [88, 196]) { c.moveTo(w / 2 - 24, y); c.lineTo(w / 2 + 24, y); } c.stroke();
    c.fillStyle = "#f0dfae"; c.strokeStyle = INK; c.lineWidth = 1; for (const y of [78, 199]) for (const x of [-7, -1.5, 4]) { c.fillRect(w / 2 + x, y, 3, 9); c.strokeRect(w / 2 + x, y, 3, 9); }
  }
  return pic;
}

async function drawTeamsheet(said = "") {
  const d = await get("teamsheet"), entering = tab !== "teamsheet"; tab = "teamsheet"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const who = new Map(d.people.map(p => [p.id, p])), cricket = d.sport === "cricket", when = d.today ? "today" : "on Saturday";
  if (!TEAM.ids || TEAM.sport !== d.sport || entering && d.side) { TEAM.ids = d.side ? [...d.side] : Array(11).fill(""); TEAM.sport = d.sport; } TEAM.ids = TEAM.ids.map(id => who.has(id) ? id : ""); if (entering) TEAM.at = Math.max(0, TEAM.ids.indexOf(""));
  const send = async (what) => { const got = await post("teamsheet", what).catch(() => ({ said: "Nobody can find the clipboard." })); if (got.ok && sound.on && sound.audio) sound.clack(0); await drawTeamsheet(got.said); };
  const pitch = el("div", { className: "teampitch", role: "group", "aria-label": "The eleven places" }), list = el("div", { className: "teamlist" }), asks = el("div", { className: "teamask" }), foot = el("div"), locked = !!d.side || d.started;
  const put = (id) => {
    const was = TEAM.ids.indexOf(id), here = TEAM.ids[TEAM.at]; if (was === TEAM.at) TEAM.ids[was] = ""; else { if (was >= 0) TEAM.ids[was] = here; TEAM.ids[TEAM.at] = id; const next = [...TEAM.ids.slice(TEAM.at), ...TEAM.ids.slice(0, TEAM.at)].indexOf(""); if (was < 0 && next >= 0) TEAM.at = (TEAM.at + next) % 11; }
    said = ""; show();
  };
  const show = () => {
    const top = list.scrollTop, focus = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.team : "";
    pitch.replaceChildren(paintPitch(d.sport), ...d.sheet.map((s, n) => {
      const p = who.get(TEAM.ids[n]), b = el("button", { className: "teamplace", disabled: false, "aria-pressed": String(!locked && n === TEAM.at), "aria-label": `${cap1(d.roles[s.role].name)}: ${p ? p.name : "nobody yet"}`, onclick: () => { if (locked) { if (p) showPerson(p.id); return; } TEAM.at = n; show(); } }, p ? smallFace(p) : el("i", {}, "?"), el("span", {}, p ? p.first : ""));
      b.dataset.team = "at" + n; b.style.left = s.x + "%"; b.style.top = s.y + "%"; return b;
    }));
    const role = d.roles[d.sheet[TEAM.at].role], picked = TEAM.ids.filter(Boolean), rows = d.cross.filter(two => two.every(id => picked.includes(id)));
    asks.replaceChildren(...(locked ? [] : [el("h3", {}, `Who’s ${role.name}?`), el("p", { className: "quiet" }, role.about)]));
    const order = [...d.people].sort((a, b) => TEAM.order === "age" ? a.age - b.age : TEAM.order === "score" ? b.score - a.score || a.name.localeCompare(b.name) : a.name.localeCompare(b.name));
    list.replaceChildren(...order.map(p => { const n = TEAM.ids.indexOf(p.id), b = el("button", { className: "teamone", "aria-pressed": String(n >= 0), onclick: () => put(p.id) }, smallFace(p), el("span", {}, el("b", {}, p.name), el("small", {}, `${p.age}, ${p.height === "middling" ? "" : p.height + ", "}${p.like.join(" and ")}${p.score ? `. ${p.score} ${cricket ? "run" : "goal"}${p.score === 1 ? "" : "s"}` : ""}`), el("small", { className: "teamsays" }, n >= 0 ? cap1(d.roles[d.sheet[n].role].name) + "." : `“${p.says}”`))); b.dataset.team = p.id; return b; })); list.hidden = locked;
    foot.replaceChildren(...[
      rows.length ? el("p", {}, rows.map(two => `${who.get(two[0]).first} and ${who.get(two[1]).first} aren’t speaking.`).join(" ")) : null,
      d.started ? el("p", { className: "answer" }, "They’ve started. Come back when it’s over.", d.side ? "" : " Nobody handed in a sheet, so it’s whoever turned up.") : d.side ? [el("p", { className: "answer", role: "status" }, said || `It’s been handed in. They’ll all be on the green ${when}.`), el("button", { className: "action plain", onclick: () => send({ do: "back" }) }, "Ask for it back")]
        : [el("div", { className: "row" }, el("button", { className: "action", disabled: picked.length < 11, onclick: () => send({ do: "in", side: TEAM.ids }) }, "Hand it in"), d.last.some(Boolean) ? el("button", { className: "action plain", onclick: () => { TEAM.ids = [...d.last]; TEAM.at = Math.max(0, TEAM.ids.indexOf("")); show(); } }, "The same as last time") : null, el("button", { className: "action plain", onclick: () => { TEAM.ids = Array(11).fill(""); TEAM.at = 0; show(); } }, "Rub it out")), el("p", { className: "quiet", role: "status" }, said || (picked.length < 11 ? `You need ${11 - picked.length} more.` : "That’s eleven."))]].flat().filter(Boolean));
    list.scrollTop = top; if (focus) { const again = content.querySelector(`[data-team="${focus}"]`); if (again) again.focus({ preventScroll: true }); }
  };
  const r = d.report, played = d.won + d.drawn + d.lost, sorts = el("div", { className: "row teamsort", role: "group", "aria-label": "Sort them by", hidden: locked }, [["name", "By name"], ["age", "By age"], ["score", cricket ? "By runs" : "By goals"]].map(([key, text]) => { const b = el("button", { "aria-pressed": String(TEAM.order === key), onclick: () => { TEAM.order = key; for (const o of sorts.children) o.setAttribute("aria-pressed", String(o === b)); show(); } }, text); return b; }));
  const report = r ? el("details", { className: "gap", open: !locked && played > 0 && entering }, el("summary", {}, `How the last lot got on, against ${r.opponent}`), el("p", {}, r.result), r.missing.length ? el("p", {}, `${r.missing.join(" and ")} didn’t come.`) : null, r.cross.map(t => el("p", {}, t)),
    r.rows.map(row => el("div", { className: "teammark" + (row.wrong ? " wrong" : row.right ? " right" : "") }, who.has(row.id) ? smallFace({ id: row.id }) : el("i"), el("div", {}, el("b", {}, row.name), el("small", {}, cap1(ROLESAID[row.role]) + ". ", row.said)), el("strong", { "aria-label": `${row.mark} out of ten` }, String(row.mark)))), el("p", { className: "quiet" }, "Marks are out of ten. A green one was in the right place, and a red one wasn’t.")) : null;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The team sheet"),
    el("p", {}, d.opponent ? `It’s ${d.sport} against ${d.opponent} ${when}. ` : `It’s ${d.sport} ${when}. `, "You choose who plays, and where. Everybody says that they can play anywhere, but it depends on what they’re like."), d.about && !locked ? el("p", { className: "quiet" }, d.about) : null, played ? el("p", { className: "quiet" }, `Your sides have won ${d.won}, drawn ${d.drawn} and lost ${d.lost}.`) : null,
    report, d.started && !d.side ? facesOf("On the green", d.out.map(id => who.get(id)).filter(Boolean)) : pitch, asks, sorts, list, foot, el("p", { className: "gap" }, el("button", { className: "link", onclick: () => drawLeague().catch(() => {}) }, "How the league is going")));
  show();
}
const ROLESAID = { front: "up front", middle: "in the middle", back: "at the back", goal: "in goal", open: "opened the batting", bat: "batted", keep: "kept wicket", bowl: "bowled" };
