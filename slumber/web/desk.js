/* The editor's desk. Three stories, three headlines and a photograph, by Saturday (see slumber/desk.py). */
"use strict";

let layout = { key: "", picks: [], photo: "" };        // what is pinned up at the moment: [[story, headline], …], with the most important first
const prints = new Map();                              // photographs that have been developed already

function photographOf(place) {
  const key = `${world.seed} ${place}`;
  if (!prints.has(key)) prints.set(key, halftone(place, 640, 300));
  return prints.get(key);
}

/* How the last one sold. */
function howItSold(last) {
  const copies = (k) => `${k} ${k === 1 ? "copy" : "copies"}`;
  const verdict = last.sold >= last.most ? "Nobody could have done better." : `The most that anybody could have sold was ${last.most}.`;
  return el("div", {}, el("p", { className: "answer" }, `It sold ${copies(last.sold)}. The office cat, choosing by sitting down, would have sold ${last.cat}.`),
    el("p", {}, verdict, last.record ? " It is a record, though, for you." : ""), last.said.map(text => el("p", {}, text)));
}

async function drawDesk(said = "") {
  const d = await get("desk"), entering = tab !== "desk"; tab = "desk"; chosen = null; if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const back = el("button", { className: "link", onclick: goBack }, "Back"), title = el("h2", { className: "gap" }, "The editor’s desk");
  const tally = d.issues ? el("p", { className: "quiet gap" }, `You have edited ${d.issues === 1 ? "one Gazette" : `${d.issues} Gazettes`}, and ${d.beaten ? `beaten the cat ${["", "once", "twice"][d.beaten] || `${d.beaten} times`}` : "not beaten the cat yet"}. Your best sold ${d.best}.`) : null;
  const before = d.last ? [el("h3", { className: "gap" }, "The last one"), howItSold(d.last)] : null;
  if (!d.open) return fill(back, title, el("p", {}, "The editor is at the desk, and has a pencil behind each ear. Come back on Thursday, after nine, when it all gets too much."), before, tally);
  if (!d.stories.length) return fill(back, title, el("p", {}, "Nothing has happened all week, and the paper will have to say so."), before, tally);

  const key = `${world.seed} ${d.key}`, about = new Map(d.stories.map(s => [s.id, s])), room = Math.min(d.front, d.stories.length);
  if (layout.key !== key) layout = { key, picks: d.picks.map(p => [...p]), photo: d.photo || "green" };
  layout.picks = layout.picks.filter(([id]) => about.has(id));
  const front = el("article", { className: "proof", "aria-label": "The front page so far" }), pile = el("div", { className: "pile" }), says = el("p", { className: "answer", role: "status" }), send = el("button", { className: "action" }, d.sent ? "Send it again" : "Send it to the printer");
  let sent = d.sent;

  const pinUp = (id, on) => {
    if (on) { layout.picks.push([id, about.get(id).heads[0]]); sound.snap(); } else layout.picks = layout.picks.filter(([other]) => other !== id);
    sent = false; show();
  };
  const slot = ([id, head], i) => {
    const s = about.get(id), box = el("textarea", { value: head, rows: 1, spellcheck: false, maxLength: d.longest, "aria-label": `Headline ${i + 1}`, oninput: () => { layout.picks[i][1] = box.value; sent = false; tell(); }, onkeydown: (e) => { if (e.key === "Enter") e.preventDefault(); } });
    const another = () => { const at = s.heads.indexOf(layout.picks[i][1]); box.value = layout.picks[i][1] = s.heads[(at + 1) % s.heads.length]; sent = false; tell(); };
    const up = () => { [layout.picks[i - 1], layout.picks[i]] = [layout.picks[i], layout.picks[i - 1]]; sent = false; show(); };
    return el("section", { className: i ? "" : "splash" }, box, i ? null : photographOf(layout.photo), el("p", {}, `${s.when}: ${s.text}`),
      el("div", { className: "row" }, s.heads.length > 1 ? el("button", { className: "link", onclick: another }, "Another headline") : null, i ? el("button", { className: "link", onclick: up }, "Move it up") : null, el("button", { className: "link", onclick: () => pinUp(id, false) }, "Take it off")));
  };
  /* A long headline goes on to another line. */
  const fit = () => { for (const box of front.querySelectorAll("textarea")) { box.style.height = "0"; box.style.height = `${box.scrollHeight + 1}px`; } };
  const tell = (text = "") => {
    fit();
    const left = room - layout.picks.length;
    says.textContent = text || (left ? `There is room for ${["", "one more story", "two more stories", "three stories"][left]}. The one at the top counts for the most.` : sent ? "It is at the printer’s. You can change your mind until six o’clock on Saturday morning." : "The page is full. Is that really the headline?");
    send.disabled = left > 0 || sent;
  };
  const show = (text = "") => {
    front.replaceChildren(el("header", {}, d.title), ...layout.picks.map(slot), ...Array.from({ length: room - layout.picks.length }, () => el("p", { className: "blank" }, "Something here")));
    const up = new Set(layout.picks.map(([id]) => id)), full = up.size >= room;
    pile.replaceChildren(...d.stories.filter(s => !up.has(s.id)).map(s => el("div", { className: "cutting" }, el("small", {}, `${s.when}, ${s.sort}`), el("p", {}, withNames(s)), el("button", { className: "link", disabled: full, onclick: () => pinUp(s.id, true) }, "Put it on the front page"))));
    tell(text);
  };
  send.onclick = async () => {
    send.disabled = true; const got = await post("desk", { picks: layout.picks, photo: layout.photo }).catch(() => ({ ok: false, said: "The printer didn’t answer. Try that again." }));
    if (tab !== "desk" || !front.isConnected) return; if (got.ok) { sent = true; sound.clack(); } tell(got.said); send.disabled = got.ok;
  };
  const camera = el("select", { "aria-label": "The photograph", onchange: () => { layout.photo = camera.value; sent = false; show(); } }, d.photos.map(([k, name]) => el("option", { value: k, selected: k === layout.photo }, name[0].toUpperCase() + name.slice(1))));
  show(said);
  fill(back, title, el("p", {}, "The editor has gone to lie down. Choose three stories for the front page, and see how many copies it sells on Saturday."), front, says,
    el("div", { className: "row gap" }, el("label", {}, "The photograph ", camera), send),
    el("details", { className: "gap" }, el("summary", {}, "What sells a newspaper"),
      el("p", {}, "People who are in it buy three copies. After that, they like to read about their family and friends, and then about whatever it is that they are interested in."),
      el("p", {}, `This is what they say they like: ${d.taste.slice(0, 10).map(([what, n]) => `${what} (${n})`).join(", ")}.`), el("p", {}, "The top story counts for half as much again. Big news helps, but not as much as you would think.")),
    el("h3", { className: "gap" }, "The week’s news"), pile, before, tally);
  fit(); document.fonts.ready.then(fit);
}
