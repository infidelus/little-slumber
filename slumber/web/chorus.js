/* The dawn chorus. The songs are made in slumber/chorus.py, as notes. This plays them, and draws them as a sonogram: time goes along, and pitch goes up. */
"use strict";

const TAPE = { w: 372, h: 92, low: 380, high: 8400 };
let birdsong = null;                                               // whatever is being played at the moment
function hushBirds() { if (!birdsong) return; for (const osc of birdsong.playing) try { osc.stop(); } catch { /* it had finished */ } birdsong = null; }
/* A bird holds a note, where a bell lets go of it, so these are not made in the same way as the other sounds. */
function singNotes(notes) {
  if (!sound.on || !sound.audio) return []; const start = sound.audio.currentTime + .12;
  return notes.map(([at, long, from, to, loud]) => { const osc = sound.audio.createOscillator(), gain = sound.audio.createGain(), t = start + at, v = loud * (from < 1200 ? .2 : .085), soft = Math.min(.04, long / 3); osc.type = "sine"; osc.frequency.setValueAtTime(from, t); osc.frequency.exponentialRampToValueAtTime(to, t + long); gain.gain.setValueAtTime(0, t); gain.gain.linearRampToValueAtTime(v, t + soft); gain.gain.setValueAtTime(v, t + long - soft); gain.gain.linearRampToValueAtTime(0, t + long); osc.connect(gain).connect(sound.master); osc.start(t); osc.stop(t + long + .02); return osc; });
}
const songLength = (notes) => Math.max(...notes.map(([at, long]) => at + long)) + .3;

function sonogram(notes, label, small = false) {
  const { w: W, low, high } = TAPE, H = small ? 60 : TAPE.h, pic = el("canvas", { width: W * 2, height: H * 2, className: "bench tape", role: "img", "aria-label": label }), c = pic.getContext("2d"), secs = Math.max(songLength(notes), 5), X = (t) => 8 + t / secs * (W - 16), Y = (f) => H - 8 - Math.log(f / low) / Math.log(high / low) * (H - 16);
  const draw = (now) => {
    c.setTransform(2, 0, 0, 2, 0, 0); c.fillStyle = "#f3ead2"; c.fillRect(0, 0, W, H); c.strokeStyle = "#dccfae"; c.lineWidth = 1; for (const f of [500, 1000, 2000, 4000, 8000]) { c.beginPath(); c.moveTo(0, Y(f)); c.lineTo(W, Y(f)); c.stroke(); } for (let s = 1; s < secs; s++) { c.beginPath(); c.moveTo(X(s), H); c.lineTo(X(s), H - 4); c.stroke(); }
    const at = birdsong && birdsong.pic === pic ? (now - birdsong.began) / 1000 : -1; c.lineCap = "butt";
    for (const [t, long, from, to, loud] of notes) { c.strokeStyle = at >= t ? "#b8412f" : INK; c.lineWidth = 2 + loud * 1.7; c.beginPath(); c.moveTo(X(t), Y(from)); c.lineTo(Math.max(X(t) + .5, X(t + long)), Y(to)); c.stroke(); }
    if (at >= 0) { c.strokeStyle = "#b8412f"; c.lineWidth = 1; c.beginPath(); c.moveTo(X(at), 0); c.lineTo(X(at), H); c.stroke(); }
  };
  const go = () => { const same = birdsong && birdsong.pic === pic; hushBirds(); if (same) return draw(0); birdsong = { pic, began: performance.now() + 120, playing: singNotes(notes) }; const mine = birdsong; (function run(now) { if (birdsong !== mine) return draw(0); if (!pic.isConnected || now - mine.began > songLength(notes) * 1000) { hushBirds(); return draw(0); } draw(now); requestAnimationFrame(run); })(performance.now()); };
  draw(0); return { pic, go };
}

async function drawChorus(said = "") {
  const d = await get("chorus"), entering = tab !== "chorus"; tab = "chorus"; chosen = null; hushBirds(); if (entering) content.scrollTop = 0;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const name = Object.fromEntries(d.guide.map(b => [b.key, b.name])), at = d.calls.findIndex(c => !c.guess), done = at < 0, says = el("p", { className: "answer", role: "status", hidden: !said }, said);
  const quiet = el("p", { hidden: sound.on }, "You can do it from the pictures, but it is better with the sound on: ", el("button", { className: "link", onclick: () => { $("#sound").click(); quiet.hidden = sound.on; } }, "turn the sound on"), ".");
  const listen = (tape, text = "Play it") => el("button", { className: "action plain small", onclick: tape.go }, text), tapes = d.calls.slice(0, done ? d.calls.length : at + 1).map((call, n) => {
    const now = n === at, tape = sonogram(call.notes, now ? `Bird number ${n + 1}, drawn as a picture` : `The song of a ${name[call.bird]}`, !now), right = call.guess === call.bird; if (!now) return el("div", { className: "lot" }, el("p", {}, el("b", {}, `${n + 1}. A ${name[call.bird]}`), right ? "" : `, and not a ${name[call.guess]}`), tape.pic, listen(tape, "Play it again"));
    const send = async (key) => { const got = await post("chorus", { day: d.day, call: n, bird: key }).catch(() => ({ ok: false, said: "A lorry went past just then. Try again." })); if (tab !== "chorus") return; if (!got.ok) { says.hidden = false; says.textContent = got.said; return; } await drawChorus(got.new ? `${got.said} That’s a new one for the guide.` : got.said); content.querySelector(".answer").scrollIntoView({ block: "nearest" }); };
    return el("div", { className: "lot gap" }, el("p", {}, el("b", {}, `${n + 1}. Who is this?`)), tape.pic, el("div", { className: "row" }, el("button", { className: "action", onclick: tape.go }, "Play it")), el("div", { className: "birds", role: "group", "aria-label": "Who is it?" }, d.choices.map(b => el("button", { className: "action plain small", onclick: () => send(b.key) }, b.name)))); });
  const tally = d.tapes ? el("p", { className: "quiet" }, `You have been through ${d.tapes === 1 ? "one tape" : `${d.tapes} tapes`}, and got ${d.right} of them right.${d.full ? ` You have had all five ${d.full === 1 ? "once" : `${d.full} times`}.` : ""}`.replace("of them right", d.right === 1 ? "bird right" : "birds right")) : null;
  const guide = d.guide.map(b => { const tape = b.notes.length ? sonogram(b.notes, `The song of a ${b.name}`, true) : null; return el("div", { className: "lot" }, el("p", {}, el("b", {}, `${b.name[0].toUpperCase()}${b.name.slice(1)}`), b.here ? "" : ", but not at this time of year"), el("p", {}, b.goes), el("p", { className: "quiet small" }, b.looks), tape ? [tape.pic, listen(tape)] : null); });
  fill(el("button", { className: "link", onclick: goBack }, "Back"), el("h2", { className: "gap" }, "The dawn chorus"), el("p", {}, done ? "That is the end of the tape. There will be another one in the morning." : "Somebody has left a tape recorder on the windowsill, and there are five birds on it. Say who each of them is. In the picture, time goes along and the high notes are at the top."), quiet, tapes[at] || null, says,
    done ? tapes : tapes.slice(0, -1).reverse(), tally, el("h3", { className: "gap" }, "The field guide"), el("p", { className: "quiet" }, `Once you have got a bird right, you can play it from here. You have ${d.known || "none"} out of ${d.of}.`), guide);
}
