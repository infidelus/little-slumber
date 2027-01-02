/* Introductions. Who gets on with whom, and what they say about it, are in slumber/introduce.py. */
"use strict";

const introducing = { who: "", other: "" };
/* The two of them, on a bench wherever the first one would sooner be. They move up as it goes better. */
function introductionScene(now) {
  const near = now.over ? { friends: 1, warm: .7, polite: .3, awful: 0 }[now.how] : Math.max(0, Math.min(1, .3 + now.warm * .13)), left = now.over && now.how === "awful";
  const pic = el("canvas", { width: 1488, height: 600, className: "bench portrait", role: "img", "aria-label": left ? "An empty bench" : `${now.a.first} and ${now.b.first} on a bench, ${near > .75 ? "right next to each other" : near > .45 ? "not far apart" : "one at each end"}` }), c = pic.getContext("2d"); c.scale(2, 2);
  c.save(); BACKDROPS(c, now.where); c.restore(); c.strokeStyle = INK; c.lineWidth = 3; c.lineJoin = c.lineCap = "round";
  const plank = (y, h) => { c.fillStyle = "#9a6a3c"; c.beginPath(); c.roundRect(122, y, 500, h, 4); c.fill(); c.stroke(); };
  for (const x of [160, 584]) { c.fillStyle = "#7a5230"; c.fillRect(x - 7, 150, 14, 124); c.strokeRect(x - 7, 150, 14, 124); } plank(158, 16); plank(186, 16);
  const sit = (p, way) => { const f = figures.get(p.id); if (!f) return; const x = 372 + way * (190 - near * 142); c.save(); c.translate(x, 262); figureOn(c, { ...f, x: 0, y: 0, moving: false }, 6.6); c.restore(); return x; };
  const me = state.you; state.you = null; let at = []; try { if (!left) at = [sit(now.a, -1), sit(now.b, 1)]; } finally { state.you = me; }
  plank(228, 18);
  const last = now.said[now.said.length - 1]; at.forEach((x, i) => {
    if (x === undefined) return; const bx = x + (i ? 58 : -58), by = 52; c.fillStyle = "#fffaf0"; c.lineWidth = 2.6; c.beginPath(); c.ellipse(bx, by, 40, 28, 0, 0, 7); c.fill(); c.stroke();
    for (const [k, r] of [[.42, 6], [.62, 3.6]]) { c.beginPath(); c.arc(bx + (x - bx) * k, by + 34 + k * 14 - 6, r, 0, 7); c.fill(); c.stroke(); }
    const mood = !last ? 0 : i ? last.likes[1] : last.likes[0]; c.lineWidth = 3;
    if (mood > 0) { c.fillStyle = "#c4453a"; c.beginPath(); c.moveTo(bx, by + 15); c.bezierCurveTo(bx - 30, by - 4, bx - 15, by - 23, bx, by - 8); c.bezierCurveTo(bx + 15, by - 23, bx + 30, by - 4, bx, by + 15); c.fill(); c.stroke(); }
    else if (mood < 0) { c.beginPath(); for (let k = 0; k <= 26; k++) { const a = k * .55, r = 1 + k * .55; c.lineTo(bx + Math.cos(a) * r, by + Math.sin(a) * r); } c.stroke(); }
    else { c.fillStyle = INK; for (const d of [-13, 0, 13]) { c.beginPath(); c.arc(bx + d, by, 4, 0, 7); c.fill(); } }
  });
  return pic;
}

async function drawIntroduce(said = "") {
  const d = await get("introduce"), entering = tab !== "introduce"; tab = "introduce"; chosen = null; if (entering) content.scrollTop = 0; for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const now = d.now, head = [el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "Introductions")], told = said ? el("p", { className: "answer", role: "status" }, said) : null, num = (n) => NUMBERED[n] || String(n);
  const act = (body, find) => (async () => { const got = await post("introduce", body).catch(() => ({ ok: false, said: "Somebody walked in front of you. Try that again." })); if (tab !== "introduce") return; if (got.ok && body.do === "start") introducing.who = introducing.other = ""; if (got.ok && sound.on && sound.audio) sound.clack(); await drawIntroduce(got.said); content.scrollTop = 0; const first = content.querySelector(find); if (first) first.focus({ preventScroll: true }); })().catch(() => {});
  const like = (p) => el("span", { className: "quiet" }, `${cap1(p.ways.join(", and "))}. Likes ${p.hobby}.`);
  const met = d.met.length ? [el("h3", { className: "gap" }, "What became of them"), d.met.map(m => el("div", { className: "line withface" }, facesIn({ who: [m.a.id, m.b.id] }), el("div", {}, link(m.a), " and ", link(m.b), ". ", el("span", { className: "quiet" }, m.became))))] : null;
  const star = el("p", { className: "quiet gap" }, d.made >= d.enough ? `You’ve made ${num(d.made)} pairs of friends.` : `There’s a gold star for making four pairs of friends.${d.made ? ` You’ve made ${num(d.made)}.` : ""}`);

  if (!now) {
    const who = d.asking.find(p => p.id === introducing.who), choose = (id) => { introducing.who = id; drawIntroduce().then(() => { content.scrollTop = 0; const next = content.querySelector(".found .action:not(:disabled)"); if (next) next.focus({ preventScroll: true }); }).catch(() => {}); };
    const card = (p, note, button) => el("div", { className: "found" }, smallFace(p), el("p", {}, el("b", {}, link(p)), el("br"), note), el("div", { className: "row" }, button));
    if (who) return fill(head, told, el("p", {}, el("b", {}, `${who.first}: `), `“${who.wants}”`), el("p", {}, like(who)), el("h3", { className: "gap" }, `Who ought to meet ${who.first}?`),
      el("div", { className: "conkers" }, who.others.map(p => card(p, like(p), el("button", { className: "action small", disabled: p.tired, onclick: () => act({ do: "start", who: who.id, other: p.id }, ".bringup button") }, p.tired ? "Has met somebody today" : `Introduce ${p.first}`)))),
      theTrick("Look at what they’ve asked for. They do know what they like.", "People who like doing the same thing get on a bit better, too.", "There’s always something that you can’t see, and neither can they. You’ll only find out when they meet."), el("p", { className: "gap" }, el("button", { className: "link", onclick: () => choose("") }, "Somebody else")));
    return fill(head, told, el("p", {}, "Some people could do with a friend, and you know everybody. Decide who they ought to meet, and then sit between them until they get going."), el("h3", { className: "gap" }, "Who’d like to meet somebody?"),
      d.asking.length ? el("div", { className: "conkers" }, d.asking.map(p => card(p, `“${p.wants}”`, el("button", { className: "action small", disabled: p.tired, onclick: () => choose(p.id) }, p.tired ? "Has met somebody today" : `Find somebody for ${p.first}`)))) : el("p", { className: "quiet" }, "Everybody’s got as many friends as they can manage."), star, met);
  }

  const last = now.said[now.said.length - 1], spoke = (lines) => lines.map(([p, line]) => el("div", { className: "line" }, smallFace(p), el("span", {}, el("b", {}, `${p.first}: `), `“${line}”`))), talk = (s) => el("div", { className: "smalltalk" }, el("p", { className: "quiet" }, `You brought up ${s.about}.`), spoke([[now.a, s.a], [now.b, s.b]]));
  const before = now.said.slice(0, -1).reverse(), earlier = before.length ? [el("h3", { className: "gap" }, "Before that"), before.map(talk)] : null;
  if (now.over) return fill(head, told, introductionScene(now), el("p", { className: "answer", role: "status" }, el("b", {}, { friends: "They’re friends! ", warm: "That’s a good start. ", polite: "It could have been worse. ", awful: "Oh dear. " }[now.how]), now.end), el("p", {}, now.why), el("div", { className: "row" }, el("button", { className: "action", onclick: () => act({ do: "stop" }, ".found .action:not(:disabled)") }, "Who else wants to meet somebody?")), el("h3", { className: "gap" }, "What they said"), talk(last), earlier, star);
  fill(head, told, introductionScene(now), last ? talk(last) : el("div", { className: "smalltalk" }, el("p", {}, `${now.a.first}, this is ${now.b.first}. ${now.b.first}, this is ${now.a.first}.`), spoke([[now.a, "Hello."], [now.b, "Hello."]])),
    el("h3", { className: "gap" }, last ? "It’s gone quiet again. Bring something up" : "It’s gone quiet. Bring something up"), el("div", { className: "bringup" }, now.choices.map((text, i) => el("button", { className: "action plain", onclick: () => act({ do: "say", turn: now.turn, which: i }, ".bringup button, .row .action") }, cap1(text)))), el("p", { className: "quiet" }, `Silence ${num(now.turn + 1)} of ${num(now.silences)}.`),
    el("h3", { className: "gap" }, "What they’re like"), el("div", { className: "smalltalk" }, [now.a, now.b].map(p => el("div", { className: "line" }, smallFace(p), el("span", {}, el("b", {}, link(p)), el("br"), like(p))))),
    theTrick("One of the three will help, and one of them really won’t.", "You’ve got to please both of them, or at least not upset either.", "If one of them has got a hobby, they’d love to be asked."), earlier, el("p", { className: "gap" }, el("button", { className: "link", onclick: () => act({ do: "stop" }, ".found .action:not(:disabled)") }, "Leave them to it")), now.turn ? el("p", { className: "quiet" }, "If you leave now, one of them will remember something in the oven.") : null);
}
