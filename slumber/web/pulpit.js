/* The board outside the church. You type the word, and pulpit.py says how close it was, because this isn't told what it is. */
"use strict";

let halfWord = "";                    // what has been typed so far, so that it is still there if you go and look at something else
const LETTER_ROWS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"], HOW_CLOSE = ["not in it", "in it, but somewhere else", "in the right place"];

async function drawPulpit(said = "", fresh = false) {
  const d = await get("pulpit"), entering = tab !== "pulpit"; tab = "pulpit"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  if (d.done) halfWord = ""; let busy = false; const best = {}; for (const go of d.goes) [...go.word].forEach((l, i) => { best[l] = Math.max(best[l] ?? 0, go.marks[i]); });
  const says = el("p", { className: "answer", role: "status", hidden: !said }, said), tell = (text) => { says.textContent = text; says.hidden = !text; };
  const rows = Array.from({ length: d.most }, (_, n) => { const go = d.goes[n], late = fresh && n === d.goes.length - 1; return el("div", { className: `wordrow${late ? " turning" : ""}${n > d.goes.length ? " later" : ""}`, role: "img", "aria-label": go ? `${go.word}: ${[...go.word].map((l, i) => `${l} ${HOW_CLOSE[go.marks[i]]}`).join(", ")}` : `Go number ${n + 1}` }, Array.from({ length: 5 }, (_, i) => el("span", { className: go ? `close${go.marks[i]}` : "" }, go ? go.word[i] : ""))); });
  const show = () => { if (d.done) return; [...rows[d.goes.length].children].forEach((cell, i) => { cell.textContent = halfWord[i] || ""; cell.className = halfWord[i] ? "typed" : ""; }); rows[d.goes.length].setAttribute("aria-label", halfWord ? `You have typed ${[...halfWord].join(" ")}` : `Go number ${d.goes.length + 1}`); };
  const send = async () => {
    if (busy) return; if (halfWord.length < 5) return tell("It has to have five letters."); busy = true; const got = await post("pulpit", { n: d.goes.length, word: halfWord }).catch(() => ({ ok: false, said: "The wind has got hold of the board. Try that again." })); busy = false; if (tab !== "pulpit") return;
    if (!got.ok) return tell(got.said); halfWord = ""; if (sound.on && sound.audio) sound.clack(); await drawPulpit(got.said, true); const now = content.querySelector(".churchboard"); now?.focus({ preventScroll: true }); if (innerWidth <= 800) now?.scrollIntoView({ block: "end" });
  };
  const press = (key) => { if (busy || d.done) return; if (key === "Enter") return send(); if (key === "Backspace") halfWord = halfWord.slice(0, -1); else if (halfWord.length < 5) halfWord += key; if (!says.hidden) tell(""); show(); };
  const key = (l) => el("button", { className: `letterkey${best[l] === undefined ? "" : ` close${best[l]}`}`, "aria-label": best[l] === undefined ? l : `${l}, ${HOW_CLOSE[best[l]]}`, onclick: () => press(l) }, l);
  const board = el("div", { className: "churchboard", "data-keys": "", tabIndex: d.done ? -1 : 0, role: "group", "aria-label": "The board. Type a word of five letters, and press Enter", onkeydown: (e) => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (/^[a-z]$/i.test(e.key)) { e.preventDefault(); press(e.key.toUpperCase()); } else if (e.key === "Backspace" || e.key === "Enter" && e.target === board) { e.preventDefault(); if (!e.repeat || e.key === "Backspace") press(e.key); } } },
    el("div", { className: "boardhead" }, `${world.places.church.name[0].toUpperCase()}${world.places.church.name.slice(1)}`), rows,
    d.shown ? el("p", { className: "wayside" }, d.before, d.done ? el("b", {}, d.before ? d.word.toLowerCase() : d.word[0] + d.word.slice(1).toLowerCase()) : el("i", { "aria-label": "something" }, "\u2003\u2003\u2003"), d.after) : null,
    d.done ? null : el("div", { className: "letterkeys" }, LETTER_ROWS.map((row, n) => el("div", {}, n === 2 ? el("button", { className: "letterkey wide", onclick: () => press("Enter") }, "Enter") : null, [...row].map(key), n === 2 ? el("button", { className: "letterkey wide", "aria-label": "Rub out a letter", onclick: () => press("Backspace") }, "⌫") : null))));
  const most = Math.max(1, ...d.counts), played = d.won + d.lost;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The missing word"),
    d.done ? null : el("p", {}, `The vicar puts up a new notice every morning, and leaves a word out, so that people will stop and look. It has five letters, and you have ${NUMBERED[d.most]} goes.`, d.shown ? "" : ` After ${NUMBERED[d.help]}, you can see the rest of the notice.`),
    d.done && !said ? el("p", {}, d.got ? "You got it. " : "That one got away. ", "There will be another in the morning.") : null, says, board,
    d.done ? null : el("p", { className: "closekey", "aria-hidden": "true" }, el("span", { className: "close2" }, "A"), " in the right place ", el("span", { className: "close1" }, "A"), " somewhere else"),
    played ? [el("h3", { className: "gap" }, "So far"), el("p", {}, `You have found ${d.won} of ${played}. `, d.star ? "There is a gold star for it." : `${NUMBERED[d.need][0].toUpperCase()}${NUMBERED[d.need].slice(1)} would get you a gold star.`),
      el("div", { className: "howmany" }, d.counts.map((c, i) => el("div", {}, el("span", {}, i === 5 ? "With the last go" : `In ${NUMBERED[i + 1]}`), el("i", { style: `width:${Math.round(c / most * 100)}%` }), el("b", {}, String(c)))))] : null);
  show(); if (entering && !d.done) board.focus({ preventScroll: true });
}
