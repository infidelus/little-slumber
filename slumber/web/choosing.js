/* Choosing somebody. Anything on a page that's a list of people opens like this, with their faces, rather than as a long list of names. The list
   underneath is still a real one: the page that it's on doesn't know any different, and the arrow keys still go up and down it. */
"use strict";

const A_PERSON = /^p\d+$/, A_CROWD = 7;                      // any fewer than this, and you might as well have the ordinary list
const isCrowd = (box) => box && box.tagName === "SELECT" && !box.disabled && !box.multiple && [...box.options].filter(o => A_PERSON.test(o.value)).length >= A_CROWD;

async function chooseSomebody(box) {
  if (document.querySelector(".chooser")) return; const said = box.getAttribute("aria-label") || (box.closest("label") || {}).firstChild?.textContent || "Who?";
  const card = el("dialog", { className: "chooser", "aria-label": said }), find = el("input", { type: "search", placeholder: "Name, hobby, coat or what they’re like", "aria-label": "Search for somebody" }), list = el("div", { className: "crowd" }), none = el("p", { className: "quiet", role: "status" }), home = document.body.contains(box) ? box : null;
  let known = new Map(), done = false; const shut = () => { if (done) return; done = true; card.close(); card.remove(); if (home && home.isConnected) home.focus({ preventScroll: true }); };
  /* The page might have drawn itself again in the meantime, and then there's a new list where the old one was. */
  const choose = (value) => { const to = box.isConnected ? box : [...document.querySelectorAll("#content select")].find(s => s.getAttribute("aria-label") === box.getAttribute("aria-label") && [...s.options].some(o => o.value === value)); shut(); if (!to || to.value === value) return; to.value = value; to.dispatchEvent(new Event("input", { bubbles: true })); to.dispatchEvent(new Event("change", { bubbles: true })); };
  const row = (o) => {
    const p = known.get(o.value), text = o.textContent.trim(), extra = p && text !== p.name && text !== p.first ? text.replace(p.name, "").replace(/^[\s,:(]+|\)$/g, "") : "";
    const b = el("button", { type: "button", disabled: o.disabled, "aria-pressed": String(o.selected), onclick: () => choose(o.value) }, smallFace({ id: o.value }), el("span", {}, el("b", {}, p ? p.name : text), el("small", {}, extra || (p ? `${p.title}, ${p.hobby}` : ""))));
    return { b, words: `${text} ${p ? `${p.name} ${p.title} ${p.hobby} ${p.coat} ${p.house} ${p.height} ${p.traits.join(" ")}` : ""}`.toLowerCase() };
  };
  const draw = () => {
    const rows = [...box.options].filter(o => A_PERSON.test(o.value)).map(row), others = [...box.options].filter(o => !A_PERSON.test(o.value) && !o.disabled && !o.selected).map(o => el("button", { type: "button", className: "action plain small", onclick: () => choose(o.value) }, /\?|…/.test(o.textContent) || !o.value ? "Nobody" : o.textContent));
    const look = () => { const want = find.value.trim().toLowerCase().split(/\s+/); let n = 0; for (const r of rows) { r.b.hidden = !want.every(w => r.words.includes(w)); if (!r.b.hidden) n++; } none.textContent = n ? "" : "Nobody like that’s on the list."; };
    list.replaceChildren(...rows.map(r => r.b)); find.oninput = look; find.onkeydown = (e) => { const left = rows.filter(r => !r.b.hidden && !r.b.disabled); if (e.key === "Enter") { e.preventDefault(); if (left.length === 1) left[0].b.click(); } }; look(); return others;
  };
  const others = draw(); card.append(el("h2", {}, said), find, none, list, el("div", { className: "row" }, others, el("button", { type: "button", className: "action plain small", onclick: shut }, "Never mind")));
  card.addEventListener("cancel", (e) => { e.preventDefault(); shut(); }); card.addEventListener("click", (e) => { if (e.target !== card) return; const r = card.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) shut(); });
  document.body.append(card); card.showModal(); const now = list.querySelector('[aria-pressed="true"]'); if (now) { now.scrollIntoView({ block: "center" }); now.focus({ preventScroll: true }); } else find.focus();
  const all = await get("people").catch(() => []); if (done || !box.isConnected) return; known = new Map(all.map(p => [p.id, p])); const top = list.scrollTop, on = document.activeElement, at = [...list.children].indexOf(on); draw(); list.scrollTop = top; if (at >= 0) list.children[at].focus({ preventScroll: true });
}
document.addEventListener("mousedown", (e) => { if (e.button || !isCrowd(e.target)) return; e.preventDefault(); chooseSomebody(e.target).catch(() => {}); });
document.addEventListener("keydown", (e) => { if (e.ctrlKey || e.metaKey || !(e.key === "Enter" || e.key === " " || e.altKey && e.key === "ArrowDown") || !isCrowd(e.target)) return; e.preventDefault(); chooseSomebody(e.target).catch(() => {}); });
