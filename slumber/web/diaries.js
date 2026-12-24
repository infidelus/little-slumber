/* Private diaries. You really should not. */
"use strict";
let diaryBook = null;                   // whichever one is open in front of you

async function drawDiaries(id) {
  const entering = tab !== "diaries"; if (id) diaryBook = null;
  const d = await get("diaries"); let said = "";
  if (id) { const got = await post("diaries", { id }).catch(() => ({ said: "Somebody was coming, so you put it back." })); if (got.ok) diaryBook = got; else said = got.said; }
  else if (entering) diaryBook = null;
  tab = "diaries"; chosen = null; if (entering || id) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: () => openTab("news") }, "Back"), b = diaryBook;
  if (b) return fill(el("button", { className: "link", onclick: () => { diaryBook = null; drawDiaries().catch(() => {}); } }, "Put it back exactly where it was"), el("h2", { className: "gap" }, `${b.name}: private`), el("p", { className: "quiet" }, "Everything in here is true, or at least ", link({ id: b.id, name: b.first }), " thinks so."),
    el("article", { className: "letter-paper" }, b.pages.flatMap(p => [el("p", { className: "diary-date" }, p.date), el("p", {}, p.text)])));
  fill(back, el("h2", { className: "gap" }, "Other people's diaries"), el("p", {}, d.books.length ? "These are private. You happen to know where they are kept." : "Nobody has written anything yet. They do it last thing at night."),
    said ? el("p", { className: "answer", role: "status" }, said) : null,
    d.books.map(o => el("div", { className: "line" }, link(o), `, ${o.where}. `, o.hidden ? "It has been moved." : el("button", { className: "link", onclick: () => drawDiaries(o.id).catch(() => {}) }, "Have a look"), o.risky ? " They are getting suspicious." : "")),
    d.books.length ? el("p", { className: "quiet" }, "They will notice. Look at the same one on three days in a week, and it will be moved.") : null);
}
