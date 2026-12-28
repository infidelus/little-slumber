/* Side two of the tape, where the old computer will let you write a program. slumber/basic.py works out what the program does, and gives a list of things to show, and this shows them. */
"use strict";

let basicTape = "hello", basicRun = 0;        // which listing you're looking at, and which run of it is on the screen
const BASICINK = ["#000000", "#2b35c8", "#d8362c", "#c44fc4", "#2f9e44", "#48c7cf", "#ecd94a", "#f3f1e4"], BASICWORDS = [
  ["PRINT \"HELLO\"; N", "shows things on the screen. A ; joins them together, and a , puts a gap in."], ["LET N = 5", "gives something a name, so that you can use it later. If it’s words, the name needs a $ on the end, such as A$."], ["INPUT \"HOW OLD ARE YOU\"; N", "asks somebody a question."],
  ["IF N > 10 THEN PRINT \"BIG\" ELSE PRINT \"SMALL\"", "only does one of them."], ["FOR N = 1 TO 10 … NEXT N", "does everything in between ten times. You can put STEP 2 on the end of the FOR."], ["GOTO 20", "goes to line 20. GOSUB 20 does as well, but it comes back when it finds a RETURN."],
  ["PLOT X, Y, 6", "puts down one dot. The screen is 128 across and 64 down, and 0, 0 is the top left."], ["LINE 0, 0, 127, 63, 6", "goes from one place to another. BOX X, Y, 20, 10, 6 is a box, and CIRCLE X, Y, 10, 6 is a round one."], ["0 to 7", "are the colours: black, blue, red, purple, green, light blue, yellow and white."],
  ["BEEP 0, 2", "plays a note. 0 is middle C, and 12 is the C above it. PAUSE 10 waits for a second, and CLS wipes the screen."], ["RND(6)", "is a dice. INT, ABS, SQR, SIN, COS, MOD, LEN, LEFT$, RIGHT$, MID$, VAL, STR$, CHR$ and ASC all work too."], ["READ N … DATA 3, 1, 4", "takes things from a list, one at a time."], ["PERSON$(N) and VILLAGE$", "are the names of somebody who lives here, and of the village. They weren’t in the manual."],
];

async function drawBasic(said = "") {
  const d = await get("basic"), entering = tab !== "basic"; tab = "basic"; chosen = null; basicRun += 1; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const t = d.tapes.find(one => one.key === basicTape) || d.tapes[0], mine = t.key.startsWith("tape");
  const box = el("textarea", { className: "instructions basiclisting", rows: Math.min(16, Math.max(9, t.text.split("\n").length + 1)), maxLength: d.longest, spellcheck: false, autocomplete: "off", "aria-label": "The program" }); box.value = t.text; box.setAttribute("autocapitalize", "characters");
  const keep = () => post("basic", { do: "keep", tape: t.key, text: box.value }).catch(() => null); box.onchange = keep;
  const pic = el("canvas", { width: 128, height: 64, className: "tapepic", role: "img", "aria-label": "What the program has drawn.", hidden: true }), c = pic.getContext("2d"), words = el("div", { className: "tapelog basicout", role: "log", tabIndex: 0, "aria-label": "What the program says" }), asks = el("div"), learnt = el("div");
  const go = el("button", { className: "action", onclick: () => begin() }, "Run"), stop = el("button", { className: "action plain", onclick: () => { basicRun += 1; finish("Stopped."); } }, "Stop"), hint = el("p", { className: "answer", role: "status", hidden: true });
  let screen = "", printed = null; const wipe = () => { screen = ""; c.fillStyle = "#000"; c.fillRect(0, 0, 128, 64); }, show = () => { if (screen.length > 9000) screen = screen.slice(-6000); if (!printed || !printed.isConnected) words.replaceChildren(printed = el("pre")); printed.textContent = screen; words.scrollTop = words.scrollHeight; };
  const finish = (line) => { stop.hidden = true; go.disabled = false; asks.replaceChildren(); if (line) { words.append(el("p", { className: "typed" }, line)); words.scrollTop = words.scrollHeight; } };
  const teach = (one) => learnt.replaceChildren(...(one.done ? [el("h3", { className: "gap" }, "That’s right"), el("p", {}, "It does what it was supposed to now. This is how somebody would say the same thing in Python:"), el("pre", { className: "instructions inpython", tabIndex: 0 }, one.python), el("p", { className: "quiet" }, one.learnt)] : []));
  const begin = async () => {
    const run = ++basicRun, luck = Math.floor(Math.random() * 1e9), answers = [], text = box.value; let shown = 0, mended = false; wipe(); printed = null; show(); pic.hidden = true; go.disabled = true; stop.hidden = false; asks.replaceChildren(); hint.hidden = true; pic.closest(".oldcomputer").scrollIntoView({ block: "nearest" });
    const still = () => run === basicRun && pic.isConnected && tab === "basic", wait = (ms) => new Promise(q => setTimeout(q, ms));
    for (;;) {
      const got = await post("basic", { do: "run", tape: t.key, text, luck, answers }).catch(() => null); if (!still()) return; if (!got || !got.ok) return finish(got ? got.said : "The computer has gone very quiet. Try again."); mended = mended || got.mended;
      let left = 40; for (; shown < got.events.length; shown++) {
        const [what, a, b] = got.events[shown]; left -= what === "print" ? 8 : 1;
        if (what === "print") screen += a; else if (what === "cls") { wipe(); left = 60; } else if (what === "draw") { pic.hidden = false; c.fillStyle = BASICINK[a]; for (let i = 0; i < b.length; i += 4) c.fillRect(b[i], b[i + 1], b[i + 2], b[i + 3]); }
        else if (what === "beep") { if (sound.on && sound.audio) sound.tone(261.63 * 2 ** (a / 12), 0, b / 10 * .95, .12, 0, "square"); show(); await wait(b * 100); left = 40; } else { show(); await wait(a * 100); left = 40; }
        if (left <= 0) { show(); await new Promise(q => setTimeout(q, 16)); left = 40; } if (!still()) return;
      }
      show(); if (got.state !== "input") { finish(got.state === "mistake" ? `MISTAKE${got.line === null ? "" : ` IN LINE ${got.line}`}: ${got.said}.` : got.state === "endless" ? got.said : "READY"); break; }
      if (mended) { mended = false; await praise(run); if (!still()) return; }
      const answer = await new Promise(done => { const line = el("input", { type: "text", maxLength: 60, autocomplete: "off", spellcheck: false, "aria-label": got.prompt || "Your answer" }); asks.replaceChildren(el("form", { className: "tapetype", onsubmit: (e) => { e.preventDefault(); done(line.value); } }, el("span", {}, `${got.prompt}?`), line, el("button", { type: "submit", className: "action small" }, "Enter"))); line.focus({ preventScroll: true }); asks.scrollIntoView({ block: "nearest" }); });
      if (!still()) return; answers.push(answer); asks.replaceChildren();
    }
    if (mended) await praise(run);
  };
  const praise = async (run) => { const now = await get("basic"); if (run !== basicRun || tab !== "basic") return; const one = now.tapes.find(x => x.key === t.key); teach(one); doors.replaceChildren(...choices(now)); count.textContent = counted(now); if (sound.on && sound.audio) sound.crowd(); };
  const choices = (now) => now.tapes.map(one => el("button", { className: "action plain small", "aria-pressed": String(one.key === t.key), onclick: async () => { if (one.key === t.key) return; await keep(); basicTape = one.key; await drawBasic(); } }, `${one.name}${one.done ? " ✓" : ""}`));
  const counted = (now) => now.done === now.all ? "You’ve put all five of the magazine’s programs right, and there’s a gold star for that." : `You’ve put ${now.done ? NUMBERED[now.done] : "none"} of the magazine’s five programs right. There’s a gold star for all of them.`;
  const doors = el("div", { className: "row chapters", role: "group", "aria-label": "Which program" }, choices(d)), count = el("p", { className: "quiet gap" }, counted(d)); stop.hidden = true; teach(t); wipe(); words.append(el("p", {}, "READY"));
  box.onkeydown = (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); if (!go.disabled) begin(); } };
  const about = mine ? { tape1: "This tape is yours. There’s something on it to begin with, but you can wipe it off and write anything that you like.", tape2: "This one’s yours as well. It draws a ball, wipes the screen, and draws it again somewhere else. That’s how all of the games did it.", tape3: "And this one’s blank. Every line needs a number at the beginning, and they usually go up in tens, so that there’s room in between for what you forgot." }[t.key] : t.about;
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Side two of the tape"), said ? el("p", { className: "answer", role: "status" }, said) : null, el("p", {}, "The old computer will do what you tell it, if you tell it in BASIC. There are five programs out of a magazine, and ", el("b", {}, "every one of them has something wrong with it."), " Then there are three tapes for programs of your own."), doors, el("p", {}, about),
    box, el("div", { className: "row" }, go, stop, el("button", { className: "action plain", onclick: async () => { await post("basic", { do: "keep", tape: t.key, text: t.first }); await drawBasic(); } }, "Put it back as it was"), t.hint ? el("button", { className: "action plain", onclick: () => { hint.textContent = t.hint; hint.hidden = false; } }, "Hint") : null), hint,
    el("div", { className: "oldcomputer" }, el("div", { className: "tapescreen" }, pic, words, asks)), learnt, count,
    el("details", { className: "gap" }, el("summary", {}, "The words that it knows"), el("dl", { className: "basicwords" }, BASICWORDS.flatMap(([word, what]) => [el("dt", {}, word), el("dd", {}, what)]))));
}
