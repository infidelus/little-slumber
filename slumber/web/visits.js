/* Visits between villages, and looking inside somebody's head. */
"use strict";

function codeBox(code) {
  const box = el("textarea", { readOnly: true, rows: 4, value: code, "aria-label": "The code to send", onclick: () => box.select() });
  const copy = el("button", { className: "action", onclick: async () => {
    try { await navigator.clipboard.writeText(code); } catch { box.select(); document.execCommand("copy"); }
    copy.textContent = "Copied"; setTimeout(() => copy.textContent = "Copy the code", 2500);
  } }, "Copy the code");
  return el("div", { className: "code" }, box, copy);
}

async function drawVisits(said, bad) {
  const v = await get("visits"); tab = "visits"; chosen = null; content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const travel = async (body) => { const r = await post("travel", body).catch(() => ({ ok: false, said: "That did not work." })); await update().catch(() => {}); drawVisits(r.said, !r.ok).catch(() => {}); return r; };
  const who = el("select", { "aria-label": "Who should go" }, v.travellers.map(p => el("option", { value: p.id }, `${p.name}, ${p.title}`)));
  const paste = el("textarea", { rows: 4, placeholder: "Paste a code here: [slumber:...]", "aria-label": "A code from a friend" });
  const letter = (t) => el("details", { open: said && said.includes("letter") && t === v.sent.find(x => x.letter.length) }, el("summary", {}, el("div", { className: "say" }, `${t.name}, back from ${t.to}`), el("div", { className: "quiet" }, "Read the letter")), el("div", { className: "letter" }, t.letter.map(p => el("p", {}, p)), el("p", {}, `Yours, ${t.name.split(" ")[0]}`)));
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Other people's villages"),
    said ? el("p", { className: "answer" }, said) : el("p", { className: "quiet" }, "If you know somebody else with a village, your people can go and stay in it. They travel as a code, which you send in a message. After five days there, your friend gets another code to send back."),
    v.sent.filter(t => t.away).map(t => el("section", { className: "trip" }, el("h3", {}, `${t.name} is away`), el("p", {}, "Send this to your friend. They paste it into the same page in their own village."), codeBox(t.code),
      el("p", { className: "quiet" }, `Left on ${t.since}. When a code comes back, paste it below. `, el("button", { className: "link", onclick: () => travel({ home: t.key }) }, "Call them home without one")))),
    v.hosted.filter(t => t.here).map(t => el("section", { className: "trip" }, el("h3", {}, `Staying with you: ${t.name}`), el("p", {}, link(t), ` is here from ${t.village}, at ${world.names.pub}, for ${t.left ? `${t.left} more day${t.left === 1 ? "" : "s"}` : "one more morning"}. There will be a code to send back when they leave.`))),
    el("h3", {}, "A code has come"), paste, el("button", { className: "action", onclick: () => paste.value.trim() ? travel({ code: paste.value }) : paste.focus() }, "Open it"),
    el("h3", {}, "Send somebody to stay"), v.full ? el("p", {}, "Three people are away already. Somebody has to do the bins.") : v.travellers.length ? [who, el("button", { className: "action", onclick: () => travel({ id: who.value }) }, "Pack a bag")] : el("p", {}, "Nobody can get away just now."),
    v.hosted.some(t => t.code) ? el("h3", {}, "Codes to send back") : null,
    v.hosted.filter(t => t.code).map(t => el("details", {}, el("summary", {}, el("div", { className: "say" }, `${t.name}, home to ${t.village}`), el("div", { className: "quiet" }, "Send this to whoever sent them")), codeBox(t.code))),
    v.sent.some(t => t.letter.length) ? el("h3", {}, "Letters") : null, v.sent.filter(t => t.letter.length).map(letter),
    bad ? null : v.twins.length ? el("p", { className: "quiet gap" }, `Twinned with ${v.twins.join(", ")}.`) : null);
  if (bad) content.querySelector(".answer").classList.add("bad");
}

/* The real reasons, straight from Village._decide in sim.py. */
let whyOpen = null;
const QUESTIONS = [["event", "Is there something on, that they said they would go to?"], ["bed", "Is it bedtime?"], ["work", "Should they be at work, or at school?"], ["free", "Then they can please themselves."]];
function whyBox(p, w) {
  const toggle = el("button", { className: "link", "aria-expanded": Boolean(w), onclick: () => { whyOpen = w ? null : p.id; drawPerson().catch(() => {}); } }, w ? "Never mind why" : "Why?");
  if (!w) return toggle;
  const plain = { stars: "It is a clear night, and they would sooner look at that than go to bed.", small: "They are very small, and go where they are taken.", flowers: "It’s Sunday afternoon, and there’s somebody up there who they were fond of.", told: "Because you said so.", bus: "The bus will not wait. It has been known not to stop.", mine: "Because you wrote it in my_village.py.", secret: "They say they are just stretching their legs, and would rather not discuss it.", "": "They have not made up their mind about anything since you arrived. Give it a minute." }[w.rule];
  const stop = QUESTIONS.findIndex(q => q[0] === w.rule), most = Math.max(1, ...w.options.map(o => o[1]));
  return el("div", { className: "why" }, toggle, plain ? el("p", {}, plain) : [
    el("p", { className: "quiet" }, `At ${w.decided}, ${w.first} asked these questions, in this order, and stopped at the first yes.${w.until ? ` The next time will be about ${w.until}.` : ""}`),
    el("ol", {}, QUESTIONS.slice(0, stop + 1).map(([k, q], i) => el("li", { className: i === stop ? "yes" : "" }, q, k === "free" ? null : i === stop ? el("b", {}, " Yes.") : " No."))),
    w.options.length ? [el("p", { className: "quiet" }, `Then ${w.first} drew one of these out of a hat. The likelier ones have more tickets.${w.weather > 10 ? ` The weather, or the dark, has put them ${w.weather}% off going out.` : ""}`),
      w.options.map(([label, n]) => { const bar = el("i"); bar.style.width = n / most * 100 + "%"; return el("div", { className: "poll" + (label === w.chosen ? " drawn" : "") }, el("span", {}, label[0].toUpperCase() + label.slice(1)), el("b", {}, n < 1 ? "under 1%" : `${Math.round(n)}%`), bar); })] : null,
    el("p", { className: "quiet gap" }, "This is really how it works. The rules are in slumber/sim.py, under _decide and _leisure, and you can change them.")].flat());
}
